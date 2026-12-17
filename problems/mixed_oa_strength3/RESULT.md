# Result: Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

An OA(80; 5 · 2^11; 3) exists: one five-level factor and 11 two-level factors in 80 runs,
strength 3. The published best is 10 two-level factors (Pang, Wang, Lin and Liu, Ann.
Statist. 49(5), 2021), so the open range for this row moves from 11..15 to 12..15. The array
is the second entry of `result.json` (80 rows, 12 columns, first column the five-level
factor); it is the expansion of the five signed 16-run regular blocks in the second entry of
`blocks.json`:

| block (level of the 5-level factor) | column vectors v in F_2^4 (as integers) and signs |
|---|---|
| 0 | 5+ 6+ 7+ 8+ 9+ 10+ 11+ 12+ 13+ 14+ 15+ |
| 1 | 14+ 3− 9− 8+ 6− 7− 12+ 4− 13− 2− 1+ |
| 2 | 1− 12+ 5− 2− 3+ 11− 4+ 13+ 8− 6+ 10− |
| 3 | 2+ 5− 10+ 9− 3− 13− 8− 1+ 7+ 12− 14− |
| 4 | 12+ 9+ 14+ 6+ 8− 2− 11− 5+ 10− 13− 1+ |

Row u (0..15) of block b has two-level entry <u, v> + (1 if the sign is − else 0) mod 2 in
each column. Within each block the 11 vectors are distinct, so each block is an
OA(16; 2^11; 2); for three two-level columns whose vectors sum to 0 in some block, the signed
occurrences cancel across the five blocks, which is exactly strength 3.

The earlier best known value, OA(80; 5 · 2^10; 3), is also reproduced (first entry of
`result.json`, flagged `"reproduction": true`).

Not claimed: anything about 12 or more two-level factors at 80 runs, or about the 96- and
72-run rows.

## How it was checked

- `uv run python problems/mixed_oa_strength3/verify.py problems/mixed_oa_strength3/result.json`
  takes nothing from `search.py`: it reads each explicit array, checks shape and symbol
  ranges, and counts every 3-subset of columns with `collections.Counter` (220 triples for the
  12-column array), requiring each level combination to appear exactly N / (product of levels)
  times, and that 11 > best_known = 10. Output: `ok: OA(80; 5*2^10; 3) (reproduction)` and
  `ok: OA(80; 5*2^11; 3)`, exit 0.
- Two more checks outside the repo, written separately, agreed: a pure-Python brute-force
  strength checker, and a NumPy check with `np.unique` over every column triple (it also
  found 80 distinct rows, 12 distinct columns, and that 160 of the 495 column 4-sets are not
  balanced, so the array has strength exactly 3).
- Controls: `controls/verify/good/oa80_5_2x11.json` passes; the near misses
  `a11_one_bit_flipped`, `a11_column_negated_in_one_block` (still strength 2, fails strength
  3), `a11_block_label_swapped` and `a11_best_known_claimed_11` all exit 1, as do the eleven
  earlier bad controls.
- `uv run pytest -q problems/mixed_oa_strength3` (66 tests) checks that `result.json` is
  exactly what `search.py record` rebuilds from `blocks.json`, that verify.py agrees with the
  block criterion on 60 random inputs, and that the only non-reproduction entry is
  (80 runs, 11 two-level factors, best known 10).
- Search: `uv run --with python-sat python problems/mixed_oa_strength3/search.py sat 5 4 11
  --fix 5,6,7,8,9,10,11,12,13,14,15` (python-sat 1.9.dev27, CaDiCaL 1.9.5) returned the
  blocks after about 77 minutes on one core. Block 0's point set is fixed to the complement
  of {1, 2, 3, 4} (a 4-set of PG(3, 2) containing a line), one of the three GL(4, 2) types of
  4-set; the other two types ({1,2,4,7}, {1,2,4,8}) were stopped unfinished once this one
  returned.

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
