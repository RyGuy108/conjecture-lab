# Result: OEIS A240443: largest square-free subsets of the n x n grid

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Explicit square-free sets (no four points forming a square in any orientation), re-checked by
verify.py, give

| n | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
| a(n) >= | 58 | 67 | 76 | 86 | 95 | 106 | 116 | 127 | 139 | 150 | 163 | 174 | 187 | 199 |
| prior | 58 | 67 | 76 | 86 | 95 | 106 | none | none | none | none | none | none | none | none |

For n = 11..16 these only **reproduce** the published lower bounds (R. Israel 2016, P. Karpov
2016, OEIS A240443 comments); nothing was beaten. For n = 17..24 no earlier explicit
lower bound was found (searches of 2026-12-21: OEIS, Karpov's page, arXiv, GitHub; Zenodo/DataCite
not reachable and the williampotato/square-free-binary-grids page not read). They are easy farming with the same search, one minute per
n, not hard records, and are very likely not optimal. The sets are in `data/tabu_n<n>_k<k>.txt`
and `result.json`.

## How it was checked

- `python3 problems/grid_no_square_any_orientation/verify.py` (exit 0, about 0.1 s): reads every
  grid in result.json, checks shape, characters and point count, and checks squares twice with
  plain ints: every ordered pair of points as a directed side (both remaining corners present?)
  and every pair as a diagonal (other corners (p + r -/+ rot(r - p)) / 2 when integral). A
  self-test first confirms the side test counts n^2 (n^2 - 1) / 12 squares in the full grid for
  n = 1..8. Controls: `controls/verify/good/` (exact-size sets for n = 9, 10 with 42 and 50
  points, matching the known a(9), a(10)) are accepted; `controls/verify/bad/` (a lone tilted
  square, a 2 x 2 block, the n = 10 set plus one point that completes only tilted squares, a
  wrong or float claim_size, truncated rows, a bad character, an empty list, a good witness
  followed by a bad one) are all rejected.
- `python3 -m pytest -q problems/grid_no_square_any_orientation` (18 tests, about 4 s) also
  re-checks every recorded set against the search side's own enumeration of all squares.
- Search: `python3 problems/grid_no_square_any_orientation/search.py --tabu N K SECONDS SEED OUT`
  compiles and runs sqw.c (gcc 13.3 -O2; Python 3.13); `--build` regenerates result.json from data/. Runs
  (2026-12-21, shared 4-core machine at load about 4, `nice -n 10`): published bounds n = 11..16
  reached in 0.01 to 3.9 s from K = bound - 3 (seed 21), e.g. `--tabu 16 103 60 21 out.txt`;
  n = 17..23 in one 60 s run each from K = 0.36 n^2 or 0.35 n^2 (seeds 31 and 41; times to the
  recorded size 2.8, 0.2, 60.0, 27.4, 14.8, 32.1, 2.6 s), n = 24 from K = 192 (seed 42, 37 s).
  Tabu is randomized, so other seeds give other sets; verify.py checks the recorded ones.

## Review

None yet. The claim is a list of explicit lower bounds; it stays `partial`.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/second_checks.py`. It turns every side vector by 90 degrees
and looks the other two corners up. It also refuses a damaged copy of each. This is not a review of
the statement or of the literature check.

## Dead ends

- **Symmetric sets (exact SAT, search.py --symsat, CaDiCaL 1.7.3, sequential-counter encoding):**
  sets invariant under rotation by 90 degrees (C4) or the full dihedral group D4 are UNSAT
  already at K = floor(0.4 n^2) = 48, 57, 67, 78, 90, 102 for n = 11..16, since every C4 orbit of
  four points is a square. At n = 10: D4 and C4 UNSAT at 50; C2 (180 degrees) and the
  vertical mirror UNSAT at 47, 48, 49, 50 (3 to 15 s each); the diagonal mirror SAT at 47, UNSAT
  at 50 (30 s), 48 and 49 unknown at 60 s. So the known optimum a(10) = 50 has none of these
  symmetries and symmetric search loses several points; not pursued for n >= 11.
- **Square weighting** (raise the weight of each violated square every step, halve weights
  periodically): slower than plain tabu at n = 13 (75 instead of 76 in 20 s, all settings tried).
- **Long tabu tenures:** removed 7..16 / added 2..4 iterations found 76 at n = 13 on 0 of 5
  seeds in 8 s; removed 3..7 / added 1..2 found it on 6 of 6 (adopted). Tenures 1..2, 2..4,
  4..4 or added 0 also failed on all 5 seeds.
- **Simulated annealing** (single flips, objective |S| - lambda (#squares), geometric cooling,
  greedy repair): lambda 1.0, T 0.6 -> 0.1, 300000 sweeps reached 76 at n = 13 in 27 s but only
  85, 94, 105 for n = 14, 15, 16 in 60 s; worse than tabu.
- **Beating n = 11..16:** tabu at K = published + 1, six 10 s runs per n (seeds 101..106) for
  n = 13..16, one 55 to 60 s run for each n = 11..16, two 85 s runs for n = 14 and 15: never
  feasible; fewest violated squares seen 1 (n = 13..15; not recorded for n = 11, 12) and 2
  (n = 16; one of the six runs stopped at 106 with 1 square left at K = 106). n = 17..24, one
  30 s run each: 1 square left at one above the size that run reached (the recorded size,
  except n = 19 and 24, where the run reached one less).
- **Subgrids:** no (n-1)-, (n-2)-, ... subgrid of any recorded set beats the recorded value for
  the smaller n.
