# Session: verify-speedup (2026-12-21)

Problem: [Existence proofs for numerically found three-body periodic orbits](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** Can we speed up `problems/three_body_orbit_proofs/verify.py` (exact fixed-point integer Taylor and variational integration) with byte-for-byte identical output and zero changes to `result.json`, proof parameters, or any good/bad control?
- **Hypotheses:** Every certified orbit in `result.json` and every control in `controls/verify*/{good,bad}/` keeps the exact same inputs, precision `bits`, `order`, `var_order`, `step_tol_bits`, radii, step sequence, and rounded integer interval enclosures at every step.
- **Why it matters:** Reducing CPU demand in `three_body_orbit_proofs/verify.py` cuts CI runtime and avoids starving concurrent verify scripts on 4-core runners without weakening any check.
- **First experiment:** Record exact baseline outputs, exit codes, and per-invocation timings across all 8 part scripts and all 40 good/bad control runs (48 invocations total), and profile `fundamental`, `taylor`, `_conv`, `_self_conv`, `_wconv`, and `force`.
- **Falsified if:** Any optimization alters even a single integer endpoint, step count, distance bound, inclusion ratio, stdout character, or good/bad control exit code, or fails to reduce CPU time on interleaved benchmarks.
- **Stop when:** All 48 invocations and `pytest problems/three_body_orbit_proofs` produce byte-identical outputs/verdicts with documented before/after interleaved speedups.
- **Changed since earlier attempts:** Earlier Round 1 inlined `_conv`, `_self_conv`, and `_wconv` sign branches; profiling showed unused high-order variational slices (`H_w[K+1]`, `H_x[K]`, and force terms `k >= max(order, var_order - 1)`), repeated `k = 0` and `_self_conv` work in `Bser`, list-allocating `force(y) -> taylor(y, 1)`, 192-bit `poly_eval` on dyadic steps, dense `matmul(Pw, Mb)`, and repeated column sign-testing in `fundamental`.

## Outcome

Implemented exact-equivalent optimizations in `verify.py` with zero changes to `result.json` or any control:
1. Pruned dead variational Taylor coefficients (`fundamental(H, m)` only reads `H[0..m-1]`, so `taylor(W, N + 1, K)` replaces `K + 1` and `taylor(X, 0, K - 1)` replaces `K`, and force convolutions `pgx, pgy` stop at `need_f = max(order, var_order - 1)` when `var_order >= 0`).
2. Reused `W`'s `k = 0` pair evaluations across step-size acceptance (`H0`), `min_sq_dist(W)`, and `taylor(W)`, and reused `xx, yy` self-convolutions from the primary loop inside `Bser`.
3. Replaced `force(y) -> taylor(y, 1)` with direct 3-pair evaluation (eliminating 31 list allocations and 3 unused 384-bit `recip(s)` divisions per `force` call).
4. Added fused reversed-tag convolutions (`_conv2_rev`, `_conv3_rev`, `_self_conv2`, `_wconv_rev`), pre-classified `(qpos, qneg, qstrad)` rows in `fundamental` (plus `_last_only=True` for `Pw`), dyadic-shift `_poly_eval_h`, and zero-centred block `_matmul_pw_mb`.

Verification and timings:
- All 48 invocations (`8` recorded part scripts + `40` good/bad control runs) produce **byte-for-byte identical exit codes, stdout, and stderr** before and after.
- Interleaved single-core timings (immune to concurrent machine load):
  - `selfdual_1` (2x idle interleaved): `23.32 s -> 20.30 s` (**1.15x**; 3x under concurrent load: `47.06 s -> 42.41 s`, **1.11x**)
  - `table1_ic4`: `61.03 s -> 49.97 s` (**1.22x**)
  - `selfdual_4`: `70.43 s -> 62.77 s` (**1.12x**)
  - `selfdual_6` (idle interleaved): `42.74 s -> 38.73 s` (**1.10x**)
- Tested and rejected as dead ends for bit-identical speedup: Kronecker big-int polynomial packing (`0.62x`, slower due to multi-kilobyte `PyLong` allocations above `KARATSUBA_CUTOFF`), 8-48 bit shifted midpoint-radius series (`1.03x`, widened `selfdual_1` inclusion ratio from `2766e-7` to `3355e-7`, violating identical output), and 32-tuple unrolling in `fundamental` (`1.00x` end-to-end due to tuple unpacking overhead).

## Next question

Implement Levi-Civita or Sundman time-regularization for the tighter close-encounter seeds (`sol_10`, `sol_12`, `selfdual_14`, `selfdual_44`, `selfdual_45`).
