# Result: Four-colour quadratic polynomial van der Waerden numbers W(x^2 + jx; 4)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Partial (not reviewed). With W(P; 4) as in Definition 1.3 of arXiv:2611.14913 (d over all
integers, so D(x^2 + jx) also holds m(j - m) for 0 < m < j):

| P | W(P; 4) | D(P) up to W - 1 | status |
| --- | --- | --- | --- |
| x^2 + 2x | 82 | 1, 3, 8, 15, 24, 35, 48, 63, 80 | new |
| x^2 + 3x | 81 | 2, 4, 10, 18, 28, 40, 54, 70 | new |
| x^2 + 4x | 75 | 3, 4, 5, 12, 21, 32, 45, 60 | new |
| x^2 + 5x | 89 | 4, 6, 14, 24, 36, 50, 66, 84 | new |
| x^2 + 6x | 73 | 5, 7, 8, 9, 16, 27, 40, 55, 72 | new |
| x^2 + 8x | 53 | 7, 9, 12, 15, 16, 20, 33, 48 | new |

"New" means: arXiv:2611.14913 (Table 1, Lemma 4.2) gives only W <= 97 for these six, and no
other source opened (STATEMENT.md) has exact values. One possible earlier source,
github.com/zaprice/polyvdw (2020), could not be opened (STATEMENT.md, Searches).

Each value rests on a recorded 4-colouring of [W - 1] with no two integers of one colour at a
distance in D(P) (lower bound) and on verify.py's own exhaustive search showing [W] has no such
colouring (upper bound). The same code and record reproduce all nine exact values of
arXiv:2611.14913 Table 1 (97, 49, 33, 25, 49, 29, 57, 41, 17), which checks that the
definition is read as the paper reads it. Data: `result.json`.

## How it was checked

- `uv run python problems/quadratic_vdw_four_colour/search.py` (python-sat 1.9.dev25,
  CaDiCaL 1.9.5, Python 3.13.18; about 1.5 s) tries n = 1, 2, ... for each polynomial with a
  direct 4-colouring CNF (vertex 1 fixed to colour 0) until UNSAT, and writes W and the last
  satisfying colouring (colours renamed in first-use order) to `result.json`.
- `uv run python problems/quadratic_vdw_four_colour/verify.py` (about 2 s for all 15 entries,
  well under the 600 s limit) does not use SAT or search.py. It rebuilds D(P) by solving
  e d^2 + f d = +-g with exact integer square roots, checks every pair of each colouring of
  [W - 1], and runs an exhaustive DSatur backtracking search (forward checking; colours tried
  in first-use order, which is complete because unused colours are interchangeable) on [W].
  Search nodes for the six new upper bounds: 130,169 (j = 2), 346 (3), 59,200 (4), 2,612 (5),
  1,092 (6), 598 (8).
- Controls: `controls/verify/good/` (the nine Table 1 entries alone; x^2 + 8x with colours
  renamed) and `controls/verify/bad/` (W one low for x^2 + 2x, so [81] is colourable; W one
  high, so the colouring of [82] must have a monochromatic pair; colouring one short; the
  "d >= 1 only" reading for x^2 + 8x, whose W would be 347 and whose colouring has
  monochromatic pairs at distances m(8 - m); a monochromatic pair 1, 10; a colour 4;
  colours = 3; no entries; a missing colouring; e = true; a duplicate entry; a float W).
- `uv run pytest problems/quadratic_vdw_four_colour`: the record equals a fresh search; the
  two distance-set constructions agree; verify.py's backtracking agrees with brute force (2
  and 3 colours, n <= 10) and with the SAT solver (4 colours, 10 <= n <= 60) on random cases.
- Cross-check, evidence only (not committed; /home/claude/runs/qvdw/lrat/ on the machine
  used): CaDiCaL 1.9.5 through python-sat with `lrat = 1`, `binary = 0` refuted all 15
  instances [W] (vertex 1 fixed to colour 0), and `problems/rado_three_colour_b11/check_lrat.py`
  (this repo's own checker, not an established one) verified every proof. Largest proof:
  3.2 MB (x^2 + 4x). This agrees with verify.py; the upper bounds rest on verify.py, not on
  these proofs.
- Lean: none; the Lean build is not available on the machine used.

## Review

None yet.

## Dead ends

- None for these six values: the first encoding and the first backtracking order were enough.
- Reading the definition with d >= 1 only (differences P(d) > 0) does not reproduce Table 1
  (screening probe on fm/b-litsweep); it would give, for example, W(x^2 + 8x; 4) = 347
  instead of 53 (SAT, this session, evidence only). Recorded so nobody uses that reading.
