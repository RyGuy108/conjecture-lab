# Three-colour L-problem: colour the n x n grid with no monochromatic L

- **Field:** combinatorics (Ramsey theory on the integer grid, Gallai-Witt corners)
- **Source:** Canakci, Christenson, Fleischman, Gasarch, McNabb, Smolyak, arXiv:2312.01159;
  Mammel, Smith, Yerger, "Ramsey theory on the integer grid: the "L" problem", arXiv:2502.05162
  (Integers 25 (2025)), whose open problems ask for a 3-colouring of the 22 x 22 grid.
- **Added:** 2026-12-21

## Statement

For n >= 1 let G_n = {0, ..., n-1}^2 (row index i, column index j). An **L** in G_n is a set
{(i, j), (i, j+t), (i+t, j+t)} with t >= 1 and all three points in G_n (this is the shape in the
abstract of arXiv:2502.05162 and in arXiv:2312.01159; it is the top-left, top-right and
bottom-right corners of a square). A 3-colouring c : G_n -> {0, 1, 2} is **L-free** if no L is
monochromatic. R_3(L) is the least n such that no L-free 3-colouring of G_n exists.

The body of arXiv:2502.05162 writes the L as {(x, y), (x+d, y), (x+d, y+d)}; that is the
transpose of the shape above, and transposing a colouring maps L-free colourings of one shape
onto L-free colourings of the other, so both conventions give the same R_3(L). The published
20 x 20 colouring (their Figure 3) is L-free in the transposed convention; its transpose is
L-free in ours (checked here, see controls).

Questions: is there an L-free 3-colouring of G_21 (so R_3(L) >= 22)? Of G_22?

No Lean statement: the target is an explicit finite witness, checked exactly by `verify.py`.

## Literature check

- **Searches:** 2026-12-21. arXiv full texts of 2312.01159 and 2502.05162 (opened via
  alphaXiv). Web search `"monochromatic L" grid 3-coloring 21x21 R_3(L) lower bound`: only
  these two papers, their HTML versions, Gasarch's REU write-ups on cs.umd.edu, and the
  Integers volume page. OpenAlex citing works of 2502.05162 (W4407310651): 0 results.
  Later rechecks are listed in RESULT.md.
- **Sources:**
  - B. Canakci, H. Christenson, R. Fleischman, W. Gasarch, N. McNabb, D. Smolyak, "On SAT
    solvers and Ramsey-type numbers", arXiv:2312.01159 (2023). Opened 2026-12-21.
  - I. Mammel, W. Smith, C. Yerger, "Ramsey theory on the integer grid: the "L" problem",
    arXiv:2502.05162 (2025), Integers 25 (2025). Opened 2026-12-21 (arXiv v1).
  - Repeating citations from 2502.05162: R_2(L) = 5 (Manske 2010, thesis; Axenovich-Manske,
    Integers 8 (2008) A21); Graham-Solymosi (2006) for the corner theorem bounds.
- **What is known:** R_2(L) = 5. For three colours, 21 <= R_3(L) (a 20 x 20 colouring found by
  parallel local search, 2312.01159) and R_3(L) <= 493 (2502.05162, improving 2593 -> 1804 ->
  1573 -> 772 -> 493 with interval counting and Golomb rulers). 2502.05162 also reports
  R_3(L) >= floor(W(3,3)/2 + 1) = 14 from anti-diagonal colourings, that ParKissat-RS ran about
  a month on 21 x 21 without an answer, that fixing a triangle half or a reverse diagonal was
  UNSAT, and speculates that a 3-colouring of 22 x 22 exists.
- **Verdict:** open. The lower bound 21 has not moved since 2023 as far as these searches
  show. This problem adds a new lower bound if an L-free colouring of G_21 is found; otherwise
  it records computational dead ends (local search near misses, symmetric classes exhausted).

## Target screen

- **Why this target:** a small, explicitly invited finite case (open problem list of
  2502.05162), checkable by an O(n^3) loop.
- **Best known and the gap:** 21 <= R_3(L) <= 493; nothing is known about 21 x 21.
- **What would count:** an L-free 3-colouring of G_21 (R_3(L) >= 22), or of G_22. Partial:
  exhausting a structured class (for example anti-diagonal-reflection-symmetric colourings,
  which are UNSAT at n = 19, 20 in the screen) and recording local-search near misses.
- **First attack:** a fast incremental min-conflicts / tabu search with restarts seeded from
  the published 20 x 20 colouring extended by one row and column, then CaDiCaL on the full
  formula with phases taken from the best near miss.

## Plan

Encoding: variable x[i][j][c], exactly-one per cell, one clause per (L, colour). Symmetries of
the L-family inside G_n: only the identity and the anti-diagonal reflection
(i, j) -> (n-1-j, n-1-i) map L's to L's; colours can be permuted freely. verify.py reads a
colouring and loops over all (i, j, t) in plain Python with ints; good controls are the
transposed published 20 x 20 grid and small colourings; bad controls are a one-cell change
that makes an L, wrong sizes, entries outside {0, 1, 2}.
