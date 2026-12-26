# Session: three-halves-ratio (2026-12-26)

Problem: [Isolation number, domination number and packing number in 2-trees and outerplanar graphs](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Written down after the first count had run, not before it.

- **Question:** What is the least order of a MOP other than the sun with gamma > (3/2) rho? Is there an earlier refutation of gamma <= (3/2) rho for MOPs?
- **Hypotheses:** every maximal outerplanar graph (triangulated polygon) of the order in question; gamma and rho as in STATEMENT.md.
- **Why it matters:** Ryan's browser agent reports that inequality as Conjecture 3 of the journal version of Gómez and Gutiérrez, tested through 14 vertices. Family B of PROOF.md (18 vertices for k = 3) contradicts it.
- **First experiment:** all MOPs with 15, 16, 17 and 18 vertices, gamma and rho from the definitions; the same count by tables along the triangulation.
- **Falsified if:** the two programs differ, or family B fails when it is computed with separate code.
- **Stop when:** the least order is found by both programs, or 20 vertices are reached.
- **Changed since earlier attempts:** `census.py mop 15` looked at gamma = 2 rho and iota > rho only.

## Outcome

- Least order 17, with exactly 15 graphs, all with gamma = 5 and rho = 3: `verify_ratio.py` and `ratio_census.cpp 18`. Both programs give the same number of labelled triangulations for all 72 pairs (rho, gamma) that occur
  with 3 to 18 vertices.
- A 17-vertex example by hand: family B with its last vertex c(k-1) left out (RATIO.md, section 1), 7k - 4 vertices for every k >= 2.
- The tables, run to 26 vertices, give 10, 17, 24 as the least orders with gamma = 2 rho - 1 for rho = 2, 3, 4.
- Search for earlier work: nothing on the 3/2 inequality. For Theorems A (MOPs) and B it turned up the abstract of a removed Zenodo preprint of 30 Nov 2026 (STATEMENT.md, "Prior announcement").

- Later the same day the text of Conjecture 3 came in (p. 8 of the journal version, RATIO.md): it is the 3/2 inequality for all MOPs but the sun, so it is false.
- A wider search the same day found github.com/FlareZ123/sniper (30 Nov 2026), with Theorems A and B and a family that contains one of the 15 graphs (RATIO.md, section 3).

## Next question

Is 7k - 4 the least order with rho = k and gamma = 2k - 1 for every k >= 2?
