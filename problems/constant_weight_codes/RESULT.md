# Result: Constant-weight codes: lower bounds in Brouwer's table

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No table cell was raised. This round (2026-12-21) built a prescribed-automorphism search
(orbit conflict graph plus simulated annealing for a maximum-weight independent set) and ran
it on d = 8, n = 27 and 28, w = 6, 7, 13, 14 (the cells under Dead ends) against Brouwer's table as read on 2026-12-20. Every
code it found is at or below the table value. What it establishes is reproductions:

| cell | code found | group | table (2026-12-20) | status of the cell |
| --- | --- | --- | --- | --- |
| A(23,8,7) | 253 | x -> a x + b on Z_23, a a square (order 253) | 253 | exact, known |
| A(24,8,8) | 759 | PSL(2,23) on PG(1,23) (Golay octads) | 759 | exact, known |
| A(26,8,6) | 130 | PSL(2,25) on PG(1,25) (S(3,6,26)) | 130 | exact, known |
| A(27,8,6) | 130 | Z_13 on two 13-cycles, 1 fixed point | 130-135 | reproduces the lower bound |
| A(28,8,7) | 273 | Z_13 x| Z_3 on two copies of Z_13, 2 fixed | 321-540 | below the table |

All five codes are in `result.json` (words as bitmasks, bit i = coordinate i) and are
re-checked by `verify.py`. None is new; the A(28,8,7) code is recorded only as the best this
method reached for that cell.

## How it was checked

- `python3 problems/constant_weight_codes/verify.py` re-reads `result.json` and checks every
  word's weight and every pairwise distance by comparing 0/1 strings (integers only, no code
  from this folder). OK for all five codes, under a second.
- Controls: `controls/verify/good/known_exact_values.json` (A(24,8,8) = 759, A(26,8,6) = 130,
  A(12,6,5) = 12, A(10,4,3) = 13) is accepted; the 13 files in `controls/verify/bad/` (wrong
  claim, a word removed, a word at distance 2, the S(3,6,26) code claimed with d = 10, wrong
  weight, duplicate word, word outside the length, extra key, negative word, float, empty,
  truncated, repeated entry) are all rejected.
- `python3 -m pytest -q problems/constant_weight_codes`: 18 tests pass (field arithmetic,
  generators are permutations, the search reproduces the four exact values above, verify.py
  agrees with an XOR popcount check on random codes).
- Reproduce a code: `python3 problems/constant_weight_codes/search.py N D W SPEC SECONDS SEED
  OUT.json`, for example `... 28 8 7 diag:13:3:2 15 1 out.json` (273, about 36 s) or
  `... 27 8 6 diag:13:1:2 6 1 out.json` (130, about 22 s). orbit_mwis.c checks the code
  pairwise itself before writing it.
- Tools: gcc 13.3.0 (`-O2`), Python 3.13 standard library. All runs single-process under
  `nice -n 10`, `ulimit -v 3500000`, with `timeout`; about 35 minutes of search in total on a
  shared 4-core machine.

## Review

None yet. Nothing is claimed beyond reproductions, so no review is needed for the current
status.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/second_checks.py`. It checks that no (w - d/2 + 1)-set of
positions lies in two words, instead of comparing words. It also refuses a damaged copy of each.
This is not a review of the statement or of the literature check.

## Dead ends

Brouwer's table (aeb.win.tue.nl/codes/Andw.html) could only be read through a fetch tool's
stored copy of 2026-12-20, cut at 120,000 characters, so the A(n,10,w) table for n >= 19 was
not read and d = 10 cells were not targeted. All runs below: d = 8, seed 1; spec syntax in
search.py; "0" means no orbit survived, the orbit count exceeded the cap, or the run hit the
memory limit.

- **A(28,8,7) (table 321), 15 s of annealing per group:** Z_13 x| Z_m diagonal on two copies
  of Z_13 plus 2 fixed points: m = 2: 273, m = 3: 273, m = 4: 234, m = 6: 247; with the two
  copies swapped as well: m = 3: 208, m = 2: 182, m = 1: 0; with the 2 fixed points swapped:
  m = 3: 208, m = 2: 208. Z_7 x| Z_3 on four copies with the copies cycled: 200; m = 3
  without cycling hit the memory limit (an earlier unlimited 8 s run gave 207). Cyclic Z_27
  plus 1 fixed point: 189. AGL(1,23) index-2 subgroup plus 5 fixed: 253 (the A(23,8,7)
  code). Large groups leave no orbit with internal distance >= 8: PSL(2,27), PGL(2,27),
  PSL(2,23), PGL(2,23), AGL(1,23), the Borel subgroups of PGL(2,27); PSL(2,25) and its
  relatives give only the 130 words of S(3,6,26).
- **A(28,8,14) (table 6398), 20 s each:** PSL(2,27) 2160, PGL(2,27) 702, PSL(2,27) with
  Frobenius 2160, PGaL(2,27) 702, AGaL(1,27) (fixing infinity) 3510; AGaL(1,27) with a of
  order 13 did not finish. Far below the table.
- **A(28,8,13) (table 6848, a group code "g"):** 4 random subgroups of PGaL(2,27) (orders
  9828 to 58968, all transitive on 28 points): 756 each.
- **A(27,8,6) (table 130-135), 6 s each:** 130 (never more) from PSL(2,25) plus a fixed
  point, AGL(1,25)-type groups with a of order 3, 4, 6 or 8, Z_13 or Z_13 x| Z_2 or Z_4 on
  two 13-cycles, Z_5 x| Z_2 on five copies of Z_5, cyclic Z_26; less from Z_27 (81), Z_13 x|
  Z_3 or Z_6 (78), Z_7 x| Z_3 on three copies (78), AGL(1,19)-type (20 or less), AGL(1,23)
  type (46 or less). 131 never appeared.
- **A(28,8,6) (table 132), 6 s each:** 130 at most (Z_13 x| Z_m on two copies, with or
  without swaps; Z_5 x| Z_2 on five copies; AGL(1,25)-type; cyclic Z_26); the others 54 to
  105.
- **A bug fixed mid-round:** before the fix, `agl:Q:M` for a prime power Q generated only the
  translations by the span of the powers of a, not all of GF(Q). Runs above with
  `agl:27:1`, `agl:27:2` and `agl:25:2` used the old, smaller groups; the fixed spec was not
  rerun for those.
- **Why the method falls short here:** at w = 7 and w = 14 the unstructured tabu codes of
  Rosin and Echols (arXiv:2603.00174, arXiv:2608.13906) and the table's group codes are
  15 to 50% larger than anything a group of order 26 to 60000 gave in seconds of annealing.
  Groups small enough to leave many good orbits (order 13 or less at w = 7) make conflict
  graphs too large for this machine's memory.
