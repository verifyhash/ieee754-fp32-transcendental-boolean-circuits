# IEEE-754 Binary32 (FP32) Transcendental Zero-NOT Boolean Circuits (`exp2`, `exp`, `log2`, `ln` — Strict Dominance vs ABY, Exhaustively Proven `<= 1 ULP` over All `2^32` Inputs)

Eight verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing the four core **IEEE-754 binary32 (FP32) exponential and logarithmic transcendental functions** (`fp32_exp2`, `fp32_exp`, `fp32_log2`, `fp32_ln`) — the key nonlinear primitives for privacy-preserving machine learning (Softmax, Sigmoid, LogSumExp, GELU, cross-entropy) and secure multi-party computation (MPC).

Every `min_ad` circuit in this release **strictly dominates** the measured `encryptogroup/ABY` status-free FP32 netlists (`fp_nostatus_{exp2,exp,log2,ln}_32.aby`, Demmler et al., ACM CCS 2015) across **every circuit metric simultaneously** — non-linear (`#AND`) gate count (`2.06x–3.22x` fewer, and `2.57x–4.52x` fewer in `min_and`), `AND-depth` (`1.79x–2.21x` shallower), total gate count (`1.19x–2.01x` fewer), gate depth (`1.35x–1.83x` shallower), `0 NOT` gates, AND **exhaustively verified `max_ULP = 1` (`0` errors `>= 2 ULP`) across ALL `2^32 = 4,294,967,296` IEEE-754 float32 inputs** (eliminating the severe near-`1.0` cancellation errors observed in ABY's `fp_nostatus_log2_32.aby` and `fp_nostatus_ln_32.aby`).

## Headline Improvements vs `encryptogroup/ABY` (Demmler et al., ACM CCS 2015)

All `ABY` baseline metrics below were measured directly from `encryptogroup/ABY/bin/circ/fp_nostatus_*_32.aby` (`NL = AND + MUX`, `AD` and `GD` measured over the 32 IEEE-754 output bits):

- **`fp32_exp2` (`2^x`, vs ABY `9,740` NL / `AD = 100` / `15,567` gates / `GD = 185`):**
  - `fp32_exp2_min_and`: **`2,160` AND** (**`4.51x` fewer** than ABY), `6,986` total gates (`2.23x` fewer), `AD = 122`, `0 NOT`.
  - `fp32_exp2_min_ad`: **`3,023` AND** (`3.22x` fewer), **`AD = 53`** (**`1.89x` shallower**), `7,832` gates (`1.99x` fewer), `GD = 110` (`1.68x` shallower), `0 NOT` — strict dominance on every metric.
- **`fp32_exp` (`e^x`, vs ABY `11,409` NL / `AD = 128` / `19,594` gates / `GD = 251`):**
  - `fp32_exp_min_and`: **`2,525` AND** (**`4.52x` fewer** than ABY), `8,638` total gates (`2.27x` fewer), `AD = 177`, `0 NOT`.
  - `fp32_exp_min_ad`: **`3,599` AND** (`3.17x` fewer), **`AD = 64`** (**`2.00x` shallower**), `9,746` gates (`2.01x` fewer), `GD = 137` (`1.83x` shallower), `0 NOT` — strict dominance on every metric.
- **`fp32_log2` (`log2(x)`, vs ABY `10,568` NL / `AD = 157` / `17,641` gates / `GD = 292`):**
  - `fp32_log2_min_and`: **`3,405` AND** (**`3.10x` fewer** than ABY), `AD = 138` (`1.14x` shallower even in `min_and`), `11,091` gates (`1.59x` fewer), `0 NOT`.
  - `fp32_log2_min_ad`: **`4,139` AND** (`2.55x` fewer), **`AD = 71`** (**`2.21x` shallower**), `11,667` gates (`1.51x` fewer), `GD = 170` (`1.72x` shallower), `0 NOT` — strict dominance on every metric + **`<= 1 ULP` on all `2^32` inputs** (vs `> 4.6M ULP` error near `x = 1 - 2^-24` in ABY `fp_nostatus_log2_32.aby`).
- **`fp32_ln` (`ln(x)`, vs ABY `8,878` NL / `AD = 127` / `14,394` gates / `GD = 233`):**
  - `fp32_ln_min_and`: **`3,450` AND** (**`2.57x` fewer** than ABY), `11,396` total gates (`1.26x` fewer), `AD = 138`, `0 NOT`.
  - `fp32_ln_min_ad`: **`4,300` AND** (`2.06x` fewer), **`AD = 71`** (**`1.79x` shallower**), `12,125` gates (`1.19x` fewer), `GD = 172` (`1.35x` shallower), `0 NOT` — strict dominance on every metric + **`<= 1 ULP` on all `2^32` inputs** (vs `>= 156 ULP` near `x = 1.0` in ABY `fp_nostatus_ln_32.aby`).

## Complete Comparison Table (`32 -> 32` bits, `0` NOT, `0` dead gates)

All metrics below are computed directly from `circuits/index.json` and the exhaustive `2^32` verifier `verify_exhaustive_fp32_trans_2p32.c`:

| Circuit | `#AND` (vs ABY NL) | `AD` (vs ABY) | Total Gates (vs ABY) | `GD` (vs ABY) | Exhaustive `2^32` Proof |
| --- | ---: | ---: | ---: | ---: | :---: |
| `fp32_exp2_min_and` | **`2,160`** (`4.51x` vs `9,740`) | **`122`** (`0.82x` vs `100`) | `6,986` (`2.23x` vs `15,567`) | `363` (vs `185`) | **`<= 1 ULP`** (`98.59%` `0-ULP` on all `2^32`) |
| `fp32_exp2_min_ad` | **`3,023`** (`3.22x` vs `9,740`) | **`53`** (`1.89x` vs `100`) | `7,832` (`1.99x` vs `15,567`) | `110` (vs `185`) | **`<= 1 ULP`** (`98.59%` `0-ULP` on all `2^32`) |
| `fp32_exp_min_and` | **`2,525`** (`4.52x` vs `11,409`) | **`177`** (`0.72x` vs `128`) | `8,638` (`2.27x` vs `19,594`) | `525` (vs `251`) | **`<= 1 ULP`** (`98.47%` `0-ULP` on all `2^32`) |
| `fp32_exp_min_ad` | **`3,599`** (`3.17x` vs `11,409`) | **`64`** (`2.00x` vs `128`) | `9,746` (`2.01x` vs `19,594`) | `137` (vs `251`) | **`<= 1 ULP`** (`98.47%` `0-ULP` on all `2^32`) |
| `fp32_log2_min_and` | **`3,405`** (`3.10x` vs `10,568`) | **`138`** (`1.14x` vs `157`) | `11,091` (`1.59x` vs `17,641`) | `433` (vs `292`) | **`<= 1 ULP`** (`99.91%` `0-ULP` on all `2^32`) |
| `fp32_log2_min_ad` | **`4,139`** (`2.55x` vs `10,568`) | **`71`** (`2.21x` vs `157`) | `11,667` (`1.51x` vs `17,641`) | `170` (vs `292`) | **`<= 1 ULP`** (`99.91%` `0-ULP` on all `2^32`) |
| `fp32_ln_min_and` | **`3,450`** (`2.57x` vs `8,878`) | **`138`** (`0.92x` vs `127`) | `11,396` (`1.26x` vs `14,394`) | `433` (vs `233`) | **`<= 1 ULP`** (`99.86%` `0-ULP` on all `2^32`) |
| `fp32_ln_min_ad` | **`4,300`** (`2.06x` vs `8,878`) | **`71`** (`1.79x` vs `127`) | `12,125` (`1.19x` vs `14,394`) | `172` (vs `233`) | **`<= 1 ULP`** (`99.86%` `0-ULP` on all `2^32`) |

> **IEEE-754 Semantics & Special-Value Convention:** All inputs and outputs use standard LSB-first IEEE-754 binary32 layout (`bit 0..22 = fraction`, `bit 23..30 = biased exponent`, `bit 31 = sign`). Every NaN output emits the canonical quiet NaN `0x7FC00000`. Special values match IEEE-754 / C99 `libm` bit-for-bit across all `2^32` inputs: `exp2(+-0) = exp(+-0) = 1.0`, `exp2(+Inf) = exp(+Inf) = +Inf`, `exp2(-Inf) = exp(-Inf) = +0.0`, full subnormal output support down to `2^-149` (underflowing to `+0.0`), `log2(+-0) = ln(+-0) = -Inf`, `log2(1.0) = ln(1.0) = +0.0`, `log2(+Inf) = ln(+Inf) = +Inf`, `log2(x < 0) = ln(x < 0) = NaN`, and full subnormal input normalization (`2^-149 .. 2^-127`).

## Constructions and Attribution

> **Scope and attribution note:** These circuits instantiate established table-driven polynomial approximation and binary arithmetic methods—piecewise Chebyshev degree-2 table evaluation (Tang 1989/1990; Muller 2016), exact fixed-point range reduction (`2^x` via barrel-shifted `Q8.26` floor/fraction split; `e^x = 2^(x * log2(e))` via NAF signed-digit constant multiplication), cancellation-free logarithm factorization `log(1 + d) = d * Q(d)` on `d in [-0.25, 0.5)` with zero-gate sign/interval folding of `[1.5, 2.0)`, compact one-hot decoders (`1`-AND 2-to-4, `5`-AND 3-to-8, `66`-AND 6-to-64, `115`-AND 96-entry) driving zero-AND `4`-wire-block shared-XOR ROMs, carry-save fusion of `D * Q(d)` into `e' * c +- P`, Karatsuba (1962) / Wallace (1964) multipliers, Sklansky (1960) parallel-prefix adders, and 1-level disjoint special-case selection—as concrete, zero-NOT `{AND, XOR, XNOR}` netlists strictly improving on `encryptogroup/ABY` across all four primitives. No claim of global gate-count or depth optimality is made.

## Exhaustive `2^32` Verification (34,359,738,368 Evaluations)

Every single one of the 8 `.slp` circuits in this repository has been **exhaustively evaluated across all `2^32 = 4,294,967,296` possible IEEE-754 binary32 bit patterns** (`8 x 2^32 = 34,359,738,368` total circuit evaluations, `0` errors `>= 2 ULP`, exact bit-for-bit `min_and === min_ad` equivalence across all `2^32` inputs) via the bundled zero-dependency C/OpenMP verifier:

```bash
# Quick standalone Python check (4,096 targeted + random vectors, stats, filename parity, negative controls):
python3 verify_fp32_transcendentals.py
sha256sum -c SHA256SUMS

# Full exhaustive 2^32 proof across all 8 circuits (34,359,738,368 evaluations):
gcc -O3 -march=native -fopenmp verify_exhaustive_fp32_trans_2p32.c -lm -o verify_exhaustive_fp32_trans_2p32
./verify_exhaustive_fp32_trans_2p32
```

## References

- IEEE, *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2019.
- D. Demmler, G. Dessouky, F. Koushanfar, A.-R. Sadeghi, T. Schneider, and S. Zeitouni, *Automated Synthesis of Optimized Circuits for Secure Computation*, ACM CCS 2015 (`encryptogroup/ABY/bin/circ/fp_nostatus_*_32.aby`).
- P. T. P. Tang, *Table-Driven Implementation of the Exponential Function in IEEE Floating-Point Arithmetic*, ACM TOMS 15(2):144–157, 1989; and *Table-Driven Implementation of the Logarithm Function in IEEE Floating-Point Arithmetic*, ACM TOMS 16(4):378–400, 1990.
- J.-M. Muller, *Elementary Functions: Algorithms and Implementation*, 3rd ed., Birkhäuser, 2016.
- P. Pullonen and S. Siim, *Combining Secret Sharing and Garbled Circuits for Efficient Private IEEE 754 Floating-Point Computations*, FC 2015 (IACR ePrint 2014/990).
- D. Rathee, A. Bhattacharya, R. Sharma, D. Gupta, N. Chandran, and A. Rastogi, *SecFloat: Accurate Floating-Point Meets Secure 2-Party Computation*, IEEE S&P 2022 (IACR ePrint 2022/322).
- A. Karatsuba and Y. Ofman (1962); C. S. Wallace (1964); J. Sklansky (1960).

## License

MIT License — see [LICENSE](LICENSE).
