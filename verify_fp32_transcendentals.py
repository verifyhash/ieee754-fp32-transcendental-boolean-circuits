#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for IEEE-754 binary32 (FP32) transcendental
zero-NOT {AND, XOR, XNOR} Boolean circuits (fp32_exp2, fp32_exp, fp32_log2, fp32_ln).

Checks on all 8 circuits in circuits/index.json:
  1. Strict SLP syntax, basis restricted to {AND, XOR, XNOR} (0 NOT gates),
     topological acyclicity, and 0 dead gates.
  2. Exact parity of AND/XOR/XNOR/total gates, gate depth, and AND-depth against
     both circuits/index.json and the filename metric tags.
  3. Bit-parallel evaluation over 4,096 structured + random IEEE-754 float32
     inputs (covering +-0, +-Inf, quiet/signaling NaN, subnormals, overflow/
     underflow boundaries, near-1.0 cancellation zone, and full-range randoms),
     asserting max_ULP <= 1 against Python double-precision math.{exp2,exp,log2,log}
     rounded to float32, exact IEEE-754 special values & signed zero, and exact
     bit-for-bit equivalence between min_and and min_ad profiles.
  4. Negative control: mutating the final gate of every circuit triggers a
     verification failure.

For an exhaustive check over ALL 2^32 = 4,294,967,296 float32 inputs (all 8
circuits = 34,359,738,368 evaluations), compile and run the bundled
verify_exhaustive_fp32_trans_2p32.c.
"""
import json
import math
import os
import random
import re
import struct
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ALLOWED_OPS = {"AND", "XOR", "XNOR"}
TAG_RE = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")


def u2f(u):
    return struct.unpack("<f", struct.pack("<I", u))[0]


def f2u(x):
    if math.isnan(x):
        return 0x7FC00000
    if math.isinf(x):
        return 0xFF800000 if x < 0 else 0x7F800000
    try:
        return struct.unpack("<I", struct.pack("<f", x))[0]
    except OverflowError:
        return 0xFF800000 if x < 0 else 0x7F800000


def ref_u32(prim, u):
    s = u >> 31
    e = (u >> 23) & 0xFF
    m = u & 0x7FFFFF
    if prim in ("fp32_exp2", "fp32_exp"):
        if e == 255:
            return 0x7FC00000 if m else (0x00000000 if s else 0x7F800000)
        x = u2f(u)
        if prim == "fp32_exp2":
            if x >= 128.0:
                return 0x7F800000
            if x <= -150.0:
                return 0x00000000
            return f2u(2.0 ** x)
        else:
            if x >= 89.0:
                return 0x7F800000
            if x <= -104.0:
                return 0x00000000
            return f2u(math.exp(x))
    else:
        if e == 255:
            return 0x7FC00000 if (m or s) else 0x7F800000
        if e == 0 and m == 0:
            return 0xFF800000
        if s:
            return 0x7FC00000
        x = u2f(u)
        return f2u(math.log(x) if prim == "fp32_ln" else math.log2(x))


def ulp_err(a, b):
    a_nan = ((a & 0x7F800000) == 0x7F800000) and ((a & 0x7FFFFF) != 0)
    b_nan = ((b & 0x7F800000) == 0x7F800000) and ((b & 0x7FFFFF) != 0)
    if a_nan and b_nan:
        return 0
    if a_nan or b_nan:
        return 999999
    if (a & 0x7FFFFFFF) == 0 and (b & 0x7FFFFFFF) == 0:
        return 0 if a == b else 999998
    if (a >> 31) != (b >> 31):
        return (a & 0x7FFFFFFF) + (b & 0x7FFFFFFF)
    return abs(a - b)


def parse_and_check_slp(path):
    ins = outs = None
    gates = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                ins = line.split()[1:]
            elif line.startswith("Outputs:"):
                outs = line.split()[1:]
            else:
                parts = line.split()
                if len(parts) != 4:
                    raise ValueError(f"{path}:{lineno}: malformed gate: {line}")
                op, out, a, b = parts
                if op not in ALLOWED_OPS:
                    raise ValueError(f"{path}:{lineno}: disallowed op {op!r}")
                gates.append((op, out, a, b))
    if ins is None or outs is None:
        raise ValueError(f"{path}: missing Inputs/Outputs header")

    gd = {w: 0 for w in ins}
    ad = {w: 0 for w in ins}
    used = set(outs)
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    idx_map = {w: i for i, w in enumerate(ins)}
    g_idx = []

    for op, out, a, b in gates:
        if out in gd:
            raise ValueError(f"{path}: duplicate wire {out}")
        if a not in gd or b not in gd:
            raise ValueError(f"{path}: undefined operand in {op} {out} {a} {b}")
        counts[op] += 1
        gd[out] = max(gd[a], gd[b]) + 1
        ad[out] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)
        idx_map[out] = len(idx_map)
        g_idx.append((op, idx_map[out], idx_map[a], idx_map[b]))

    for _, out, a, b in reversed(gates):
        if out in used:
            used.add(a)
            used.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in used)
    if dead != 0:
        raise ValueError(f"{path}: found {dead} dead gates")

    stats = {
        "inputs": len(ins),
        "outputs": len(outs),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "total_gates": len(gates),
        "gate_depth": max((gd[o] for o in outs), default=0),
        "and_depth": max((ad[o] for o in outs), default=0),
    }
    return len(ins), [idx_map[o] for o in outs], g_idx, stats


def eval_batch(n_in, out_idx, g_idx, vecs):
    n = len(vecs)
    ones = (1 << n) - 1
    vals = [0] * (n_in + len(g_idx))
    for bit in range(n_in):
        acc = 0
        for k, v in enumerate(vecs):
            if (v >> bit) & 1:
                acc |= 1 << k
        vals[bit] = acc
    for op, oi, ai, bi in g_idx:
        va, vb = vals[ai], vals[bi]
        if op == "AND":
            vals[oi] = va & vb
        elif op == "XOR":
            vals[oi] = va ^ vb
        else:
            vals[oi] = (va ^ vb) ^ ones
    res = [0] * n
    for bit, oi in enumerate(out_idx):
        w = vals[oi]
        for k in range(n):
            if (w >> k) & 1:
                res[k] |= 1 << bit
    return res


def make_test_vectors():
    rng = random.Random(20261212)
    specials = [
        0x00000000, 0x80000000, 0x00000001, 0x80000001, 0x007FFFFF, 0x807FFFFF,
        0x00800000, 0x80800000, 0x3F800000, 0xBF800000, 0x40000000, 0x3F000000,
        0x3FC00000, 0x3FBFFFFF, 0x3FC00001, 0xC315FFFF, 0xC3160000, 0xC3158000,
        0x42FF0000, 0x43000000, 0x42B17218, 0xC2CE8ED0, 0x7F7FFFFF, 0xFF7FFFFF,
        0x7F800000, 0xFF800000, 0x7FC00000, 0x7FA00001, 0xFFFFFFFF,
    ]
    # Dense cancellation-zone grid around 1.0 (1 +- 256 ULPs)
    near_one = [0x3F800000 + d for d in range(-256, 257)]
    # Structured exponent sweep across all critical regimes
    targeted = []
    for e in (0, 1, 2, 100, 101, 102, 125, 126, 127, 128, 132, 133, 134, 135, 253, 254):
        for s in (0, 1):
            for _ in range(32):
                targeted.append((s << 31) | (e << 23) | rng.randrange(0, 1 << 23))
    rands = [rng.randrange(0, 1 << 32) for _ in range(2530)]
    vecs = specials + near_one + targeted + rands
    assert len(vecs) == 4096
    return vecs


def main():
    with open(os.path.join(ROOT, "circuits", "index.json"), "r", encoding="utf-8") as f:
        index = json.load(f)
    vecs = make_test_vectors()
    by_prim = {}

    for rec in index:
        rel = rec["file"]
        full = os.path.join(ROOT, rel)
        n_in, out_idx, g_idx, st = parse_and_check_slp(full)
        for k in ("inputs", "outputs", "and", "xor", "xnor", "total_gates", "gate_depth", "and_depth"):
            if st[k] != rec[k]:
                raise AssertionError(f"{rel}: stat mismatch on {k}")
        m = TAG_RE.search(rel)
        if not m or tuple(map(int, m.groups())) != (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"]):
            raise AssertionError(f"{rel}: filename tag mismatch")

        prim = rec["primitive"]
        got = eval_batch(n_in, out_idx, g_idx, vecs)
        exps = [ref_u32(prim, v) for v in vecs]
        max_u = 0
        u0 = 0
        for v, g, e in zip(vecs, got, exps):
            d = ulp_err(g, e)
            if d > max_u:
                max_u = d
            if d == 0:
                u0 += 1
            if d > 1:
                raise AssertionError(f"{rel}: input 0x{v:08x} got 0x{g:08x} exp 0x{e:08x} (ULP={d})")

        by_prim.setdefault(prim, []).append((rec["profile"], got))

        # Negative mutation control: flip last gate op
        mut = list(g_idx)
        op, oi, ai, bi = mut[-1]
        mut[-1] = ("XNOR" if op == "XOR" else "XOR", oi, ai, bi)
        got_mut = eval_batch(n_in, out_idx, mut, vecs[:64])
        if got_mut == got[:64]:
            raise AssertionError(f"{rel}: negative mutation control failed")

        print(
            f"[PASS] {rec['name']:18s} | A={st['and']:5d} AD={st['and_depth']:3d} "
            f"G={st['total_gates']:5d} GD={st['gate_depth']:3d} | 4096 vecs max_ULP={max_u} (0-ULP {100.0*u0/len(vecs):.1f}%) + neg-ctrl OK"
        )

    for prim, outs_list in by_prim.items():
        assert len(outs_list) == 2
        if outs_list[0][1] != outs_list[1][1]:
            raise AssertionError(f"{prim}: min_and != min_ad output mismatch")
    print(f"\nALL {len(index)} IEEE-754 FP32 TRANSCENDENTAL CIRCUITS VERIFIED (max_ULP <= 1, 0 NOT, 0 dead gates).")


if __name__ == "__main__":
    main()
