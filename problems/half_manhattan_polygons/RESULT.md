# Result: Self-avoiding polygons on the half-Manhattan lattice (OEIS A336742)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Sixteen terms of OEIS A336742, a(23)..a(38), with no earlier source found (searches of
2026-12-21 and 2026-12-24), a(23)..a(36) counted by three separately written transfer-matrix programs and a(37), a(38) by two, which agree on every n and reproduce all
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
| 37 | 16196451288839722524 |
| 38 | 66677773780974912970 |

Program C ran twice at N = 38, modulo 2^64 and modulo 2^62 - 57 (2026-12-24 and 25). Each count is at most 3^(2n-1), which for n <= 38 is less than
the product of the two moduli, so the two residues give a(37) and a(38) exactly (`search.load_c`, a test). They equal program A's 128-bit counts. A
prediction from a(2..36) by differential approximants, made before the comparison, had given both to within 1e8 and 3e9.

Numerical only (37 terms, a(2..38), differential approximants, data/program_c_N38/notes.md): growth constant 2.097433(3) per step (so a(n) grows like 4.39923^n), exponent -2.5000(3), that is, the
usual exponent of two-dimensional polygons. The quoted errors are judged from the spread and are not bounds. Not submitted to OEIS (that needs Ryan's yes).

## How it was checked

- `uv run python problems/half_manhattan_polygons/verify.py` (exit 0, about 1 minute; since 2026-12-24 it recounts a(2..25) in full by its own transfer
  matrix in Python, cut half way along the polygon, which shares no code with the C++ programs; it also equals a(28) in 4 minutes): shape,
  counts are ints (positive for n >= 2), the recorded programs agree on every n, a(0..22) equal
  OEIS, every new term has two or three values, and a(0..13) equal a recount by a third method
  (plain Python depth-first search on the directed lattice itself, cycles followed in their
  street direction from the lowest-then-leftmost vertex). Controls: 1 good, 10 bad. A wrong
  term after a(25) on which the programs agree cannot be caught by verify.py.
- Program A, `program_a_tm.cpp`: vertex-by-vertex column sweep, parenthesis states, touch
  flags for the strip's top and bottom rows, the parity form of the rule (STATEMENT.md),
  a sweep along x for w >= h and along y for h > w, pruning by a completion bound, 128-bit
  counts (-DWIDE). N = 38, one strip at a time: 1061 s in total, slowest strip 310 s
  (data/program_a_N38/; times.txt).
- Program B, `program_b_tm.cpp` (written separately): the directed form of the rule (each
  open end stores whether the traversal leaves or enters through it), arc labels with
  canonical relabelling, exact strip size by inclusion-exclusion over strip heights
  (G(s) - 2G(s-1) + G(s-2)) instead of touch flags, a different wide/tall split (height <= N/2
  versus taller), a weaker bound, 128-bit counts. N = 36: 104 min user CPU on 3 cores,
  61 min wall (data/program_b_N36/).
- Program C, `program_c_rowsweep.cpp` (account B, 2026-12-24, written from the definition by a helper that saw neither this folder nor the values): sweeps
  whole rows from top to bottom, states are cut columns with a matching, no bounding box, no strip sizes and no inclusion-exclusion; its pruning bounds are proved in
  data/program_c_N38/notes.md. N = 36 modulo the prime 2^62 - 57 in 51 min; N = 38 modulo 2^64 in about
  2 h 40 min and modulo that prime in about 1 h 45 min (3 workers), both in resumed pieces. Build: g++ -O3 -march=native.
- Programs A and B reproduce the square-lattice polygon counts OEIS A002931 with the rule
  switched off, and `brute_force.c` (square-lattice polygons by depth-first search, rule
  checked on each) reproduces A002931 and A336742 for small n; `test_problem.py` runs
  these three at small sizes; program C's stored outputs are compared, not rerun.
- `uv run python problems/half_manhattan_polygons/search.py --record` rebuilds result.json
  from data/; `search.py --run 18` builds both programs and compares them to 2n = 36 (a few
  seconds).
- Programs A and B were written by the same author (one session); their logic shares only
  the general finite-lattice method.

## Review

### Review by account D, 2026-12-25 (correctness, not novelty)

Model: `claude-fable-5-2`, for all of it (no helper). Authors: accounts A and B on Claude Opus, so this is a review by a
different model for correctness. It is not a novelty review: no source was opened except the OEIS data already copied into
verify.py, no search was repeated, and nothing here is called new. No person has reviewed the folder.
Commit reviewed: db67f59a294d16d133dfd9265066d52a4266dfd3.

**Verdict: a(23), ..., a(38) hold.** (When this Review was first written the recount had reached a(36); the run to a(38) ended later the
same day and is recorded below.)

**A fourth program** (`docs/review-d/half_manhattan_fable_check.py` with `half_manhattan_fable_count.c`; it loads nothing from
this folder). It was written from the definition in STATEMENT.md and does not use the reformulation: every edge carries
its street direction, and the cycles with highest row y = 0 are counted up to horizontal translation. A cycle of width w
and height h is counted by a sweep over the rows of a strip of width w when w <= h, and over the columns of a strip of
height h otherwise, so the strips are at most n/2 wide; the state is the pairing of the open ends with a head or a tail
at each; counts are 128-bit integers.
- `small` (1 s): a depth-first search from the definition gives a(2..13) of OEIS; the sweep gives a(2..15) of OEIS
  both with its pruning and without it.
- `count 36 3` (2,689 s, three processes, Apple M1 Pro): a(2..22) equal OEIS A336742, and **a(23..36) equal the fourteen
  values claimed here**, digit for digit: a(36) = 3941343653030845464.
- `count 38 3` (9,189 s, three processes, the same machine; added on 2026-12-25 after the first version of this Review):
  a(2..22) equal OEIS A336742 and **a(23..38) equal the sixteen values claimed here**, digit for digit:
  a(37) = 16196451288839722524 and a(38) = 66677773780974912970. A first run of `count 38` had been stopped by the
  reviewer after two hours on a loaded machine. So a(37) and a(38) no longer rest on programs A and C of this folder alone.

**By hand.** The reformulation in STATEMENT.md (counterclockwise, east exactly where the interior is above, the parities
0, 1, 0, 1, ... on every vertical line, one placement per shape): holds. The three arguments in the docstring of verify.py,
on which the recount to a(25) rests: what is counted; the cut after the n-th vertex and the half turn
(x, y) -> (-x, -1 - y), which keeps the rule because every list has even length; and the bound for the vertices still to
come (2 #vertices = 2 #inner edges + #cut edges; one more crossing of a level with an odd number of ends below, two when
the number is even and no finished path joins the two sides; the same for the line x + 1/2): hold.

**The folder's checks, run at the commit reviewed.** `uv run python problems/half_manhattan_polygons/verify.py` exit 0
(40 s); the controls, 1 good accepted and 10 bad rejected; `uv run pytest problems/half_manhattan_polygons` 18 passed
(156 s).

**Near misses** (18 altered records, given to verify.py). Rejected, 13: a(24) + 1 and a(25) + 2 in every list; a(38)
with one value only; a(38) with two different values; a(22) with one value changed; a negative value, a string, a float
and `false`; a(30) twice; a(30) left out; a(30) labelled 31; the record cut after a(24). Accepted and true, 2: the record
cut after a(26), and a changed description. **Accepted although false, 3: a(26) + 2 in every list, a(38) + 2 in every
list, and a(38) without its last digit in every list.** This is the limit that verify.py prints and the claim states:
it recounts a(2..25), and beyond that it only tests that the recorded lists agree. A record with the same wrong value in
every list after a(25) passes CI. It is not a defect of the proof, but it means that the terms after a(25) are held by
the logs in `data/` and by this review's recount to a(38), not by CI.

**Not checked.** program_a_tm.cpp, program_b_tm.cpp, program_c_rowsweep.cpp, search.py and brute_force.c (not read, not
run); the logs in `data/`; the code of verify.py line by line (its arguments were reworked, its recount agrees with
mine); OEIS itself beyond the 23 terms in verify.py; every source and every search of the Literature
check; novelty.toml.

### Before this review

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
- Program B at N = 38 with 4 jobs in parallel ran out of memory; N = 36 with 3 jobs fitted (about 6 GB for
  the largest mode-1 strip).

## Could this be a paper?

Not on the terms alone. The finite-lattice transfer matrix for polygons on one-way lattices goes back, by its title and later citations, to Enting and Guttmann (1985); this is the same method on a
variant that they did not treat, as far as we could read. A short note would need more: the half-Manhattan lattice next to the Manhattan and L lattices, with walks as
well as polygons, and an analysis of the exponent. The natural use of the terms is an OEIS extension.

## Sources not read

Enting-Guttmann 1985 (full text), Malakis 1975, Guttmann 1983, Lin-Kao 1999; the OEIS value search and history page; Google Scholar, zbMATH, MathSciNet; the
twelve-month arXiv listings in full. Of the 61 papers that OpenAlex lists as citing Enting-Guttmann 1985, only the newest 15 were
looked at (titles), with 43 titles in Semantic Scholar.
