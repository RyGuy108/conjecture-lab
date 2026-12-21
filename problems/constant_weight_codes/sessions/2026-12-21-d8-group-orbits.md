# Session: d8-group-orbits (2026-12-21)

Problem: [Constant-weight codes: new lower bounds in Brouwer's table](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a binary code of length n, weight w, minimum distance >= 8, invariant
  under some permutation group of order about 20 to 300, larger than Brouwer's table value
  (2026-12-20 copy) for one of (n, w) in {25..28} x {6, 7, 8}? First target A(28,8,7) > 321.
- **Hypotheses:** codes are unions of G-orbits on weight-w words; G is one of the groups that
  search.py builds (affine maps on copies of Z_p or GF(q) with fixed points, cyclic groups
  with a given cycle type, PSL/PGL(2,q)); the annealer gives lower bounds only.
- **Why it matters:** one verified larger code raises a table cell; matching a table value
  by a group code is a reproduction.
- **First experiment:** A(28,8,7) with Z_13 x| Z_3 acting diagonally on two copies of Z_13
  plus 2 fixed points (got 273 in 8 s in a feasibility run), then a sweep of groups of order
  20 to 300 at 30 to 60 s each.
- **Falsified if:** no group in the sweep comes within 5% of the table value for any target.
- **Stop when:** a cell is raised and verified, or about 40 minutes of search compute is used.
- **Changed since earlier attempts:** first attempt here; the table's w = 7 values came from
  unstructured tabu search (Rosin, Echols).

## Outcome

- No cell raised. Best per target (d = 8): A(28,8,7) 273 (table 321), A(28,8,14) 3510 (table
  6398), A(28,8,13) 756 (table 6848), A(27,8,6) 130 (table 130), A(28,8,6) 130 (table 132).
  The "falsified if" condition held for w = 7 and w = 14 (more than 5% below the table).
- Reproduced exact or table values: A(23,8,7) = 253, A(24,8,8) = 759, A(26,8,6) = 130,
  A(27,8,6) >= 130; all in result.json and checked by verify.py. Commands and every group
  tried are in RESULT.md (How it was checked, Dead ends).

## Next question

Does a seeded local search (tabu or annealing on single words, started from the orbit code
A(28,8,7) >= 273 or from the table's codes) give a different route than pure group codes, or
is a d = 10 cell with a readable table entry looser than these d = 8 cells?
