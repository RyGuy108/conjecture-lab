# Boxes tiled by integer cubes of side at least 2

- **Field:** discrete geometry
- **Source:** MIT CompGeom Group (Z. Abel, H. A. Akitaya, E. D. Demaine, A. C. Hesterberg, J. Lynch), "When Can You Tile an Integer Rectangle with Integer Squares?", arXiv:2308.15317v1 (29 Aug 2023), section 3, last open problem, p. 4.
- **Added:** 2026-12-26

## Statement

The source asks: "in 3D, what x × y × z integer boxes can be tiled by k × k × k integer cubes with k ≥ 2? Such tilings are known to exist if x, y, and z are all sufficiently large, but what about when one or more
dimensions are small?"

Here x, y, z are integers ≥ 1 and a tiling is a partition of the unit cells of the box into axis-parallel cubes of whole cells, each of side at least 2; different sides may be used together. A box with a side 1 has no tiling. The task is to describe the set T of
boxes that have one. This is a question and not a conjecture, so there is no challenge file. Partial answers are recorded for: T for a fixed thickness h; the thicknesses for which all large faces work; a bound above which every box is in T.

## Literature check

- **Searches** (2026-12-26, this session, unless another date is given): arXiv and alphaXiv full-text search ("tile an integer rectangle with integer squares", "packing boxes with bricks", "tiling boxes with cubes", "Frobenius number tiling"): the source, arXiv:2612.02855, and no paper on boxes.
  OpenAlex, by meaning ("tiling boxes with cubes integer side lengths at least 2", first 25 results) and in full text ("integer cubes" or "cubes of side" or "cubic bricks", with tile and box, since 2023, first 25 of 526): nothing on this question. OpenAlex, works that cite the source: three (arXiv:2612.02855, arXiv:2609.21453, PackIt! at FUN 2024), none about cubes.
  GitHub code search for 2308.15317 (11 files, all lists of papers or chance matches of digits), "tiled by" "integer cubes" with box, "MIT CompGeom" cubes box tiling, and repository search: nothing. Web search for the question and for work by O. Tal: the press report below. Zenodo and OEIS refuse the fetch tool, and the DataCite call failed; Google Scholar, zbMATH and MathSciNet were not opened.
  By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): Bower and Michael in full, the source, and Tal. No three-dimensional classification for boxes with a small side.
- **Sources read:** arXiv:2308.15317v1 (in full, 2026-12-26). O. Tal, "Which Integer Rectangles Require a Square of Side Length 7?", arXiv:2612.02855v1 (1 Dec 2026; in full, 2026-12-26). D. Labrousse and J. L. Ramírez Alfonsín, "A tiling problem and the Frobenius number", in Additive Number Theory, Springer 2010, 203–220 (author's copy, imag.umontpellier.fr, 2026-12-26, through a page-reading tool that listed its theorems; not read line by line).
  A news report, theprimary.com, 25 Dec 2026, on Tal's paper (2026-12-26, through the same tool). Read by the browser agent only: R. J. Bower and T. S. Michael, "Packing boxes with bricks", Math. Mag. 79 (2006) 14–30; p. 27, Theorem 4: in d dimensions all sufficiently large boxes can be packed by any d + 1 cubes with pairwise relatively prime edges.
- **What is known:** The two-dimensional question is settled in the source: 2 × n and 4 × n need n even, 3 × n needs 3 | n, and all m × n with m, n ≥ 10 work, with a table for the rest. In every dimension d, all boxes with large sides are tiled by d + 1 given cubes with pairwise coprime sides
  (Labrousse and Ramírez Alfonsín, Theorem 6, there quoted from earlier work); with their formula the cubes 2, 3, 5, 7 tile every x × y × z with all sides above 3·210 − (105 + 70 + 42 + 30) = 383. Tal shows that only seven rectangles need a square of side 7.
  The press report says that Tal has partial results on boxes in higher dimensions, not published, and quotes: "I have not resolved the general case." So somebody else is working on this question.
- **Verdict:** open as far as found. This folder adds a complete answer for thickness 2, 3, 4, 5, 6 and 8, bounds for large boxes, and exact lists for some thin cross-sections. The search is not complete, so nothing here is called new.

## Target screen

- **Why this target:** an open question at the end of a short paper with a complete answer in two dimensions, and the natural next case.
- **Best known and the gap:** boxes with all sides above 383 (from the formula above). Nothing was found for a box with a small side.
- **What would count:** full: a description of T. Partial: T for one thickness, for all faces; the thicknesses for which all large faces work; a smaller bound; exact lists for thin cross-sections, for every length.
- **First attack:** for a small thickness few sums of primes equal h, so the face splits into few regions, each tiled by squares; roots of unity then give divisibility conditions. For larger thickness: gluing, pinwheels and a finite graph of slices.

## Plan

`closure.cpp` builds boxes from cubes by gluing and pinwheels and records the pinwheels. `strip.cpp` finds, for one cross-section, all lengths. `verify.py` checks both kinds of records with separate code (the thin lists only up to a size), `verify_strips.py` proves all lists with a third program, and `check_lemmas.py` tests the
written proof against a SAT solver that knows only the definition. No Lean part yet.
