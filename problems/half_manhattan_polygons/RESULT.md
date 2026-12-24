# Result: Self-avoiding polygons on the half-Manhattan lattice (OEIS A336742)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Fourteen terms of OEIS A336742, a(23)..a(36), with no earlier source found (searches of
2026-12-21), each counted by two independently written finite-lattice transfer-matrix programs that agree on every n and reproduce all
published terms a(0..22) (OEIS re-read 2026-12-21: data and b-file to n = 22, no
"Extended by" line):

| n | a(n) |
|---|---|
| 23 | 51894886362 |
| 24 | 205420633520 |
| 25 | 816624163018 |
| 26 | 3259225963170 |
| 27 | 13055466213540 |
| 28 | 52473638492982 |
| 29 | 211571974053146 |
| 30 | 855561120573610 |
| 31 | 3469258526739618 |
| 32 | 14103914152082999 |
| 33 | 57476669428988291 |
| 34 | 234763278378049541 |
| 35 | 960944812779609853 |
| 36 | 3941343653030845464 |

Program A alone also gives a(37) = 16196451288839722524 and a(38) = 66677773780974912970
(recorded under `program_a_only` in result.json; not claimed). Not submitted to OEIS
(that needs Ryan's yes).

## How it was checked

- `uv run python problems/half_manhattan_polygons/verify.py` (exit 0, about 2 s): shape,
  counts are ints (positive for n >= 2), the two programs agree on every n, a(0..22) equal
  OEIS, every new term has two values, and a(0..13) equal a recount by a third method
  (plain Python depth-first search on the directed lattice itself, cycles followed in their
  street direction from the lowest-then-leftmost vertex). Controls: 1 good, 9 bad. A wrong
  new term on which both programs agree cannot be caught by verify.py; the separate
  checker below recounted a(23..35).
- Program A, `program_a_tm.cpp`: vertex-by-vertex column sweep, parenthesis states, touch
  flags for the strip's top and bottom rows, the parity form of the rule (STATEMENT.md),
  a sweep along x for w >= h and along y for h > w, pruning by a completion bound, 128-bit
  counts (-DWIDE). N = 38, one strip at a time: 1061 s CPU in total, slowest strip 310 s
  (data/program_a_N38/; times.txt).
- Program B, `program_b_tm.cpp` (written separately): the directed form of the rule (each
  open end stores whether the traversal leaves or enters through it), arc labels with
  canonical relabelling, exact strip size by inclusion-exclusion over strip heights
  (G(s) - 2G(s-1) + G(s-2)) instead of touch flags, a different wide/tall split (height <= N/2
  versus taller), a weaker bound, 128-bit counts. N = 36: 104 min user CPU on 3 cores,
  61 min wall (data/program_b_N36/).
- Both programs reproduce the square-lattice polygon counts OEIS A002931 with the rule
  switched off, and `brute_force.c` (square-lattice polygons by depth-first search, rule
  checked on each) reproduces A002931 and A336742 for small n; `test_problem.py` runs all
  three at small sizes.
- `uv run python problems/half_manhattan_polygons/search.py --record` rebuilds result.json
  from data/; `search.py --run 18` builds both programs and compares them to 2n = 36 (a few
  seconds).
- Both programs were written by the same author (this session); their logic shares only
  the general finite-lattice method.

## Review

No review receipt (status `partial`). A separate checker session (Claude, same model
family, 2026-12-21) wrote its own column-sweep transfer matrix and a brute-force search from
the definition before reading this folder, validated them on OEIS a(0..22) and on
A002931, and computed a(23..35), all equal to the values above
(data/independent_check_N35.txt). It also reviewed the reformulation in STATEMENT.md, the
pruning bounds of both programs, the inclusion-exclusion in search.py, and verify.py's
independence, and found no error.

## Dead ends

- A first version of program A pruned with the sum of |a - b| over the arcs of the current
  state. That bound is wrong (the remaining part of a polygon pairs the open ends by a
  different matching than the arcs on the left), and it undercounted from 2n = 22 on; it
  was replaced by the consecutive-gap bound before any recorded run.
- Program B at N = 38 with 4 jobs in parallel ran out of memory (about 6 GB for the
  largest mode-1 strip); N = 36 with 3 jobs fitted. Program B is the limit here; a(37) and
  a(38) need program B at N = 38 (estimated a few hours on this machine).
