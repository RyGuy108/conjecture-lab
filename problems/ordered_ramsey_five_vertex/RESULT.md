# Result: Ordered Ramsey numbers of two 5-vertex ordered graphs (Table 7 of arXiv:2511.04364)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **R_ord(G5) = 19** (row 5 of Table 7, published 19 <= R_ord(G5) <= 30). The lower bound
  19 is reproduced by a recorded 2-colouring of ordered K_18 (`result.json`). The upper
  bound 19 is new: the CNF "ordered K_19 has a 2-colouring with no monochromatic increasing
  copy of G5" is unsatisfiable, with an LRAT proof checked by three checkers (`unsat.json`).
- **R_ord(G6) >= 26** (row 6, published 24 <= R_ord(G6) <= 33). New lower bound: a recorded
  2-colouring of ordered K_25 with no monochromatic increasing copy of G6 (`result.json`).
  The upper bound 33 is not improved.

G5 is C5 placed on 1 < ... < 5 by the permutation [1,3,5,4,2], edges {12, 13, 24, 35, 45};
G6 is the house (C5 plus the chord 25) under [1,2,5,4,3], edges {12, 13, 23, 25, 34, 45}
(STATEMENT.md has the derivation from the authors' code).

## How it was checked

- `uv run python problems/ordered_ramsey_five_vertex/verify.py` (under 1 s) does not use
  search.py. It rebuilds both patterns from the base graphs and permutations, reads each
  colouring of ordered K_n with exact integers (floats rejected), and checks all C(n,5)
  increasing 5-subsets in both colours. Entries: G5 at n = 18, G6 at n = 25.
- `uv run python problems/ordered_ramsey_five_vertex/verify_unsat.py` rebuilds the DIMACS
  CNF with its own code (one variable per pair, the pair (1,2) fixed red by colour
  symmetry, two clauses per increasing 5-subset) and checks its variable count, clause
  count and SHA-256 against `unsat.json`. With `ORD5_LRAT_DIR` set to a folder holding
  `G5_N19.lrat` it also checks the proof's size and SHA-256.
- Proof (not committed; 406,761,257 bytes): `uv run python
  problems/ordered_ramsey_five_vertex/prove_unsat.py 5 19 OUTDIR` (python-sat with CaDiCaL
  1.9.5, text LRAT; UNSAT in 120 s on one core) writes `G5_N19.cnf` (171 variables, 23,257
  clauses, SHA-256 5bb59b27...) and `G5_N19.lrat` (SHA-256 42f1ae70...). Two independent runs
  gave byte-identical files.
- LRAT checks of that proof: drat-trim's `lrat-check` (github.com/marijnheule/drat-trim,
  commit 2e3b2dc, an established checker; `c VERIFIED`, 5.7 s); `lrat_check.c` in this
  folder (`s VERIFIED`, 4.4 s); `check_lrat.py` in this folder (`VERIFIED`, 79 s).
- Controls: `controls/verify/good` (the record; the published rows 1 and 7 at n = 13 and
  12) and `controls/verify/bad` (claim too strong, n = 19 with the n = 18 colouring, the G6
  colouring labelled G5, one edge of the G6 colouring flipped, duplicate edge, reversed
  pair, edge out of range, float n, truncated file, empty list).
  `controls/verify_unsat/good` (the record; rows 1 and 7 at n = 14 and 13, whose proofs were
  also checked by all three checkers) and `controls/verify_unsat/bad` (claim n off, n off
  with the same hash, row off with the same hash, hash off by one digit, clause count off,
  no checker named, float byte count, row 1 claimed at n = 13).
- `uv run pytest problems/ordered_ramsey_five_vertex`: patterns match the source's
  construction; search.py reproduces the exact values 14 (row 1) and 13 (row 7); the two
  CNF builders agree byte for byte on four cases; both verify scripts accept the record.

## Review

Not reviewed.

## Dead ends

- WalkSAT-style local search on row 6 stalls at 17 monochromatic copies for n = 24; plain
  CaDiCaL with phases from a smaller colouring found n = 24 and n = 25 colourings quickly.
- Row 6 at n = 26: two CaDiCaL runs seeded with the n = 25 colouring (new vertex at either
  end) gave no answer after about 15 CPU-minutes each when this record was written.
