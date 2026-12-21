# Session: more-free-fall-orbits (2026-12-20)

Problem: [Existence proofs for numerically found three-body periodic orbits](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** Can we certify additional uncertified equal-mass free-fall periodic orbits from Hristov, Hristova, Dmitrašinović, and Tanikawa (arXiv:2308.16159 and its companion database `db2.fmi.uni-sofia.bg/3bodyfree`, `sol_80.txt` and `sd_80.txt`)—specifically asymmetric orbits beyond Table 1 and reflection-type self-dual orbits beyond Table 2—and speed up `verify.py` (in pure exact integer arithmetic) so that ALL recorded orbits in `result.json` re-verify in <= 4-5 minutes wall time on 4 cores?
- **Hypotheses:** As in STATEMENT.md (planar Newtonian three-body problem, G = 1, unit masses, free fall in Agekyan-Anosova coordinates from (x, y), (-1/2, 0), (1/2, 0); seeds read as exact decimals from `sol_80.txt` / `sd_80.txt` truncated or verbatim; existence only, no uniqueness or least period). Reflection-type self-dual orbits with permutation (12) and even N/2 satisfy an isosceles reversing symmetry at T/4 with body 3 on the symmetry axis (analogous to the existing `isosceles` test for permutation (23) with body 1 on the axis); asymmetric orbits use the brake test at T/2, and reflection-type self-dual orbits with permutation `e` use the syzygy test at T/4.
- **Why it matters:** Only 7 free-fall orbits are certified by Takimoto (2026) (all centrally symmetric Euler orbits) and 6 new orbits (Table 1 i.c. 2 & 4, self-dual 4-7) were proved here previously. Accessing `sol_80.txt` and `sd_80.txt` opens the full 12,409-orbit catalogue; optimizing `verify.py` without weakening rigor lets us certify many more distinct orbits comfortably inside the 10-minute CI verify budget.
- **First experiment:** Run a single-core floating-point scan over the candidate asymmetric orbits from `sol_80.txt` (rows 6-29, 12 distinct orbits) and reflection-type self-dual orbits from `sd_80.txt` (orbits 10-17, 20-26, 29-30) to measure minimum pair distances, verify T/4 reversing symmetries (syzygy, isosceles swapping 2&3, isosceles swapping 1&2), and estimate `verify.py` step counts; simultaneously profile `verify.py` on `selfdual_1` to identify exact-arithmetic speedups.
- **Falsified if:** The candidate orbits all have close encounters too severe for `verify.py` to certify within the 4-5 minute total wall-time budget, or `verify.py` cannot be accelerated cleanly without changing its exact-integer guarantees.
- **Stop when:** We have certified a substantial batch of genuinely new orbits (and added tests + good/bad controls for any new symmetry test) such that `verify.py` verifies every orbit in `result.json` cleanly in <= 4-5 minutes total on 4 cores and `pytest` passes.
- **Changed since earlier attempts:** Previously `db2.fmi.uni-sofia.bg/3bodyfree/sol_80.txt` and `sd_80.txt` were unreachable (HTTP 403), limiting seeds to the 6 uncertified orbits in paper Tables 1 and 2; we now have verbatim 80-digit seeds from `sol_80.txt` and `sd_80.txt`, can add the body-3-on-axis isosceles symmetry for `(12)` reflection orbits, and can optimize the pure-integer inner loops of `verify.py`.

## Outcome

- Obtained verbatim 80-digit initial conditions from `sol_80.txt` and `sd_80.txt` (`db2.fmi.uni-sofia.bg/3bodyfree`, arXiv:2308.16159), accelerated `verify.py`'s exact-integer Taylor convolution inner loops (with exact-rational enclosure unit tests in `test_problem.py`), and added the `isosceles_12` symmetry test (body 3 on the symmetry axis).
- Certified **10 brand-new equal-mass free-fall periodic orbits** at 192-bit precision (`radius_exp = radius_T_exp = 90`):
  - Asymmetric brake at `T/2`: `sol_15` (66.9 s, `min_sq_dist >= 1/125000000`), `sol_17` (55.3 s, `>= 9/100000000`), `sol_19` (55.0 s, `>= 7/100000000`).
  - Reflection-type self-dual syzygy at `T/4`: `selfdual_15` (17.8 s, `>= 9/1000000`), `selfdual_23` (31.7 s, `>= 1/100000`), `selfdual_24` (50.5 s, `>= 1/100000000`), `selfdual_29` (35.0 s, `>= 1/100000`), `selfdual_33` (51.2 s, `>= 9/1000000000`), `selfdual_43` (23.9 s, `>= 1/100000`), `selfdual_47` (50.0 s, `>= 3/500000000`).
- Merged all 17 orbits (control `selfdual_1` + 16 new orbits) into `result.json`, added good control `selfdual_15_syzygy.json` and bad control `selfdual_1_isosceles_12.json`.
- Dead ends at 192 bits (`order=28`, `tol=2^-140/-150`): `sol_10`, `sol_12`, `selfdual_14`, `selfdual_44`, `selfdual_45`.

## Next question

Does Levi-Civita / Sundman time regularization in `verify.py` make `sol_10`, `sol_12`, `selfdual_14`, `selfdual_44`, `selfdual_45` and dozens more `sol_80.txt`/`sd_80.txt` orbits certify in a few seconds each?
