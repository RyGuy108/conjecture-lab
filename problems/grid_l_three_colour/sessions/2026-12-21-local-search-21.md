# Session: local-search-21 (2026-12-21)

Problem: [Three-colour L-problem: colour the n x n grid with no monochromatic L](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does an L-free 3-colouring of G_21 exist that an incremental min-conflicts/tabu local search, or CaDiCaL with phases from its near misses, can find within about 60 core-minutes?
- **Hypotheses:** Shape {(i,j),(i,j+t),(i+t,j+t)}, t >= 1, inside {0..20}^2; any colouring c: G_21 -> {0,1,2}.
- **Why it matters:** A witness gives R_3(L) >= 22 (new). A failure is only evidence, recorded as near misses (least number of monochromatic L's reached).
- **First experiment:** Rewrite the screening tabu search with O(n) incremental conflict tables, reproduce n = 19, 20 quickly, then run n = 21 with restarts, some seeded from the published 20 x 20 grid (transposed) extended by a row and column.
- **Falsified if:** The search cannot reproduce 20 x 20 in minutes, or plateaus at >= 1 monochromatic L at n = 21 over all restarts.
- **Stop when:** A verified 21 x 21 witness, or about 60 core-minutes spent.
- **Changed since earlier attempts:** Screening tabu (s9b/scratch/L/ls.c) recomputed every cell each move and stuck at one L for n = 19, 20; this one is incremental and adds restarts, plateau moves and seeding.

## Outcome

No 21 x 21 witness. lsw.c (weighted local search with smoothing) finds 20 x 20 L-free colourings
in about 2 s median (15 of 16 seeds within 30 s) but reached only 2 monochromatic L's at n = 21
in about 16 core-minutes (seeds 101, 102, 201, 202, 203; table in RESULT.md). CaDiCaL repair of
the near misses was UNSAT even with 340 of 441 cells free; extending 12 fresh 20 x 20 colourings
at all 4 offsets (185 free cells) gave 0 of 48. Side result: anti-diagonal-symmetric L-free
colourings exist exactly for n <= 11 (verify_sym.py, exhaustive at n = 12). All recorded in
RESULT.md, including Dead ends.

## Next question

Does cube-and-conquer (split on the colours of the first two rows up to colour symmetry, CaDiCaL per cube) settle the 21 x 21 formula, or at least the cubes where row 0 is fixed to one of a few patterns seen in 20 x 20 solutions?
