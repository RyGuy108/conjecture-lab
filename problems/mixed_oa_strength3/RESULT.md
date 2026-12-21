# Result: Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

An OA(80; 5 · 2^12; 3) exists: one five-level factor and 12 two-level factors in 80 runs,
strength 3. The published best is 10 two-level factors (Pang, Wang, Lin and Liu, Ann.
Statist. 49(5), 2021), so the open range for this row moves from 11..15 to 13..15. The array
is the third entry of `result.json` (80 rows, 13 columns, first column the five-level
factor); it is the expansion of the five signed 16-run regular blocks in the third entry of
`blocks.json`:

| block (level of the 5-level factor) | column vectors v in F_2^4 (as integers) and signs |
|---|---|
| 0 | 5+ 6+ 7+ 8+ 9+ 10+ 11+ 12+ 13+ 14+ 15+ 4+ |
| 1 | 14+ 3− 9− 8+ 6− 7− 12+ 4− 13− 2− 1+ 11− |
| 2 | 1− 12+ 5− 2− 3+ 11− 4+ 13+ 8− 6+ 10− 15+ |
| 3 | 2+ 5− 10+ 9− 3− 13− 8− 1+ 7+ 12− 14− 6− |
| 4 | 12+ 9+ 14+ 6+ 8− 2− 11− 5+ 10− 13− 1+ 15− |

Row u (0..15) of block b has two-level entry <u, v> + (1 if the sign is − else 0) mod 2 in
each column. Within each block the 12 vectors are distinct, so each block is an
OA(16; 2^12; 2); for three two-level columns whose vectors sum to 0 in some block, the signed
occurrences cancel across the five blocks, which is exactly strength 3. Block 0 misses the
line {1, 2, 3} of PG(3, 2); the 80 rows are distinct and 195 of the 495 sets of four
two-level columns are unbalanced, so the strength is exactly 3.

The first eleven columns are the earlier OA(80; 5 · 2^11; 3) of this repo (second entry,
kept): the twelfth column was found by an exhaustive search over the 8^5 choices of one
unused vector and one sign per block (`tabu/extend.py`); exactly two choices work, and they
differ only by complementing the new column, so up to that they are one extension. Neither
extends to 13 columns (exhaustive, checked in `test_problem.py`).

The earlier best known value, OA(80; 5 · 2^10; 3), is also reproduced (first entry of
`result.json`, flagged `"reproduction": true`).

**Regular-block class settled (2026-12-21, session `regular-sat-a13`): no OA(80; 5 · 2^13; 3)
has all five 16-run blocks regular**, so within that class 12 is the maximum and the array above
is optimal. Proof (`regular_bound.py`): fix two two-level columns i, j. In block b the point
v_bi + v_bj equals v_bk for at most one column k, so sum over k of L_b(ijk) is 1 or 0 according
as v_bi + v_bj is a column point of block b or not (L_b(ijk) = 1 if {i, j, k} is a line in
block b). Cancellation of ±1 terms makes sum over b of L_b(ijk) even for every k, so the number
of blocks in which v_bi + v_bj is a column point is even, at most 4 of the 5; hence every one of
the C(13, 2) = 78 pairs has its third point missing from some block. A block with 13 columns
misses 2 points p, q of PG(3, 2), and exactly 12 column pairs sum to p or q (6 on each of the
lines through p, resp. q, other than pq), so the five blocks supply at most 60 < 78 such pairs.
Deleting columns keeps blocks regular, so a = 14 and 15 are ruled out too. The script checks the
finite part by enumerating every 13-subset (and more generally prints the bound
C(a, 2) <= g · max P(A) for other (g, m)). Independently, CaDiCaL 1.7.3 refutes the symmetry-broken
CNF for a = 13 (`sat/regular_sat.py`, 214 s), with a text LRAT proof accepted by drat-trim's
`lrat-check` (an established checker; `drat_trim_lrat_check.log`) and by this repo's own LRAT
checker, so the SAT cross-check is also a checked certificate for the a = 13 case, given the
encoder's symmetry-breaking argument.

The same lemma gives, for OA(96; 3 · 2^a; 3) with three regular 32-run blocks, a <= 23 (the
general upper bound is 31; the best known is 16), but nothing about the general row.

Not claimed: anything about 13 or more two-level factors at 80 runs with non-regular blocks
(any of the five blocks a non-regular OA(16; 2^13; 2)), or about the 96- and 72-run rows in
general.

## How it was checked

- `uv run python problems/mixed_oa_strength3/verify.py problems/mixed_oa_strength3/result.json`
  takes nothing from `search.py`: it reads each explicit array, checks shape and symbol
  ranges, and counts every 3-subset of columns with `collections.Counter` (286 triples for the
  13-column array), requiring each level combination to appear exactly N / (product of levels)
  times, and that 12 > best_known = 10. Output: `ok: OA(80; 5*2^10; 3) (reproduction)`,
  `ok: OA(80; 5*2^11; 3)` and `ok: OA(80; 5*2^12; 3)`, exit 0.
- Two more checks outside the repo, written separately, agreed: a pure-Python brute-force
  strength checker, and a NumPy check with `np.unique` over every column triple (it also
  found 80 distinct rows, 12 distinct columns, and that 160 of the 495 column 4-sets are not
  balanced, so the array has strength exactly 3).
- Controls: `controls/verify/good/oa80_5_2x11.json` and `oa80_5_2x12.json` pass; the near
  misses `a12_one_bit_flipped`, `a12_new_column_negated_in_block0` (still strength 2, fails
  strength 3), `a12_new_column_wrong_vector` (block 0's new column read as <u, 2>),
  `a12_best_known_claimed_12`, `a11_one_bit_flipped`, `a11_column_negated_in_one_block`,
  `a11_block_label_swapped` and `a11_best_known_claimed_11` all exit 1, as do the eleven
  earlier bad controls (`make_controls.py` rebuilds them all).
- The 12-column array was also checked directly in Python on 2026-12-21: verify.check_entry
  on the expansion returned no error, all 80 rows distinct, 195 of 495 two-level 4-sets
  unbalanced.
- `PYTHONPATH=src python3 -m pytest -q problems/mixed_oa_strength3` (67 tests, 2 SAT tests
  skipped without python-sat) checks that `result.json` is exactly what `search.py record`
  rebuilds from `blocks.json`, that verify.py agrees with the block criterion on 60 random
  inputs, that the non-reproduction entries are (80, 11, best 10) and (80, 12, best 10), and
  that `tabu/extend.py` finds exactly two one-column extensions of the 11-column entry, the
  12-column entry among them, and none of size 13.
- Search for a = 12: `python3 problems/mixed_oa_strength3/tabu/extend.py
  problems/mixed_oa_strength3/blocks.json 1 2` (pure Python, about 30 s): "a = 12: 2
  extensions", then "a = 13: 0 extensions". The search for a = 11 is below.
- Search for a = 11: `uv run --with python-sat python problems/mixed_oa_strength3/search.py sat 5 4 11
  --fix 5,6,7,8,9,10,11,12,13,14,15` (python-sat 1.9.dev27, CaDiCaL 1.9.5) returned the
  blocks after about 77 minutes on one core. Block 0's point set is fixed to the complement
  of {1, 2, 3, 4} (a 4-set of PG(3, 2) containing a line), one of the three GL(4, 2) types of
  4-set; the other two types ({1,2,4,7}, {1,2,4,8}) were stopped unfinished once this one
  returned.

- Regular-block class, a = 13 (2026-12-21): `python3 problems/mixed_oa_strength3/regular_bound.py`
  (pure Python, under 1 s) prints `g=5 m=4 a=13: C(a,2)=78, 5*maxP=60 (ruled out)` (and the same
  for a = 14, 15), and exits 0; `test_problem.py` also checks the identity
  P(A) = k (2^(m-1) - k) + 3 l(M) on every small subset and the lemma's parity statement on
  random solutions of a small case.
- Solver cross-check: `python3 problems/mixed_oa_strength3/sat/regular_sat.py encode 5 4 13 1,2
  a13.cnf` (9,156 variables, 46,405 clauses, SHA-256 ca3a3af9...e95d89c), then
  `cadical a13.cnf` (CaDiCaL 1.7.3, one core, nice 10): `s UNSATISFIABLE` in 214 s (2,186,271
  conflicts). With `--lrat=true --binary=false a13.cnf a13.lrat`: UNSATISFIABLE in 236 s, text
  LRAT proof of 1,563,592,976 bytes (SHA-256 52fb9fe2...918adb3, kept outside the repo), accepted
  by `sat/lrat_check.c` (a verbatim copy of problems/ordered_ramsey_alt_paths/lrat_check.c, this
  repo's own checker; `gcc -O2`) in 25 s: `s VERIFIED: empty clause 2760160 derived (46405
  formula clauses, 2713755 additions, 0 RAT, 2693995 deletions)`. On 2026-12-21 the CNF was
  rebuilt with the command above (same SHA-256, ca3a3af91c85...e95d89c), the proof's full
  SHA-256 checked (52fb9fe20bc0...918adb3, 1,563,592,976 bytes), and drat-trim's `lrat-check`
  (github.com/marijnheule/drat-trim, commit 2e3b2dc, built by its Makefile; an established
  checker) run on both: `nice -n 10 timeout 7200 lrat-check a13.cnf a13.lrat` printed
  `c VERIFIED` in 31.5 s (`drat_trim_lrat_check.log`). cake_lpr was not run. The CNF encodes the
  block criterion with symmetry breaking (block 0 the complement of {1, 2}, all signs +; blocks 1..4
  in first-appearance echelon form with unit-vector columns positive; blocks 1..4 in lex order;
  each step justified in the encoder's docstring). The checked certificate shows this CNF is
  unsatisfiable; that it rules out every regular-block OA(80; 5^1 2^13; 3) rests on the
  encoder's reductions (reviewed nowhere yet), so it is a second route to the statement of the
  counting proof, which stays the primary argument.
- Encoder controls (same encoder, same solver): a = 12 with block 0 the complement of the line
  {1, 2, 3} is SAT in 5 s and the decoded array passes `verify.py` (round 4's encoding needed
  40 minutes per case without an answer); the recorded 12-column array, put in the canonical
  form, satisfies the CNF by unit propagation alone (test); flipping one of its signs does not
  (test); small cases agree with the counting bound (40 runs, 5 · 2^6 SAT and 5 · 2^7 UNSAT;
  24 runs 3 · 2^6 UNSAT; 48 runs 3 · 2^12 UNSAT for both 3-point types), see `test_problem.py`
  (skipped where cadical is not installed).

## Review

None yet. The status is `partial`, which needs no review receipt; a reviewer re-running
`verify.py` on `result.json` is all the claim needs.

## Dead ends

- Plain SAT on the full 80 × 11 array (no block structure) did not finish OA(80; 5·2^9; 3) in
  600 s, and simulated annealing on the raw array stalled at 6 two-level columns.
- Regular-block SAT with only the unit-vector symmetry breaking did not finish a = 11 in
  about 20 minutes; fixing block 0's point set by orbit type made it finish.
- 96 runs, 3 · 2^17 with regular 32-run blocks: a local search over signed point sets
  (minimising the sum of squared triple sums) reached the known a = 16 in 13 s but, for
  a = 17, stalled at error 2 (not 0) after 25 minutes; nothing recorded yet. Two more runs
  of 60 minutes each stalled at error 2 as well.
- 80 runs, 5 · 2^12 with regular 16-run blocks: the same SAT encoding with block 0 fixed to
  the complement of {1,2,3,4} and, separately, of {1,2,4,7} ran about 40 minutes each with no
  answer; the third orbit type ({1,2,4,8}) and a = 12 local search (5 minutes, no zero) were
  not pursued further. Undecided, not UNSAT.
- 2026-12-21 (session `nonregular-blocks`, all runs under `nice -n 10`, one process; about
  37 minutes of search in total):
  - `tabu/tabu.c` (tabu search over pool designs, column choices and signs; pools from
    `tabu/gen_pool.py`: 400 random greedy OA(16; 2^15; 2) and all their renormalisations fell into 4 classes by a
    J3/J4 invariant): reproduces a = 10 at 80 runs in about 4 s
    with regular blocks only, but with the mixed pool (non-regular 16-run blocks, J3 = ±8)
    found no a = 10 in 60 s, no a = 11 (regular) in 120 s, and no a = 12 (regular) in 240 s
    (best cost 64). Random a = 10 solutions (about 20) never extended to 11.
  - `tabu/lns.c` (delete r columns of a solution, re-extend exhaustively, queue every
    solution of the same size): from the 12-column array, r = 2, 3, 4 met no other
    12-column solution (up to column order and complementation) and no 13; r = 5 met 144
    other 12-column solutions in 240 s, none extending to 13; r = 4 from 25 of those (300 s):
    no 13. So OA(80; 5 · 2^13; 3) is undecided, not ruled out, even for regular blocks.
  - 96 runs, 3 · 2^17, regular 32-run blocks: `lns` from three copies of the 16 odd-weight
    vectors of F_2^5 (the known a = 16), r = 1 (180 s, 154 solutions explored, 77110 queued)
    and r = 2 (80 s): no 17. (A first run of `lns` printed a 17-column "solution" that
    verify.py rejected; it came from a state-sharing bug in the recursion, fixed before the
    runs above; every queued solution is now re-checked triple by triple.)
  - 72 runs, 3 · 2^13: not searched this session (the 24-run pool held only the Paley and
    H2 x Paley(12) classes).
- 2026-12-21 (session `regular-sat-a13`): 96 runs, 3 · 2^17 with three regular 32-run blocks,
  `sat/regular_sat.py encode 3 5 17 contains:1,2,3,4,8,16 --pairparity` (17,024 variables,
  83,064 clauses; block 0 any sorted 17-set containing the line {1, 2, 3} and the unit vectors,
  blocks 1, 2 in echelon form and lex order, plus the implied pair-parity clauses):
  CaDiCaL 1.7.3 default ran 1,800 s wall (7.84 M conflicts) and `--sat --seed=2` 1,500 s
  (7.64 M conflicts), both under nice 10, both stopped by timeout without an answer. Undecided,
  not UNSAT. The counting lemma alone allows a <= 23 for this class.
- The round-4 note that a = 13 at 80 runs needs a SAT run is answered by the counting proof in
  Outcome; the SAT run agrees (UNSAT). A first LRAT run was stopped after about 90 s to free a
  core and rerun later; it is not counted.

