# Turán densities of small 3-graphs by flag-algebra certificates

- **Field:** math (extremal combinatorics)
- **Source:** G. Jeong, S. Park, S. Im, J. Lee and H. Yang, "A New Upper Bound for the Turán
  Density of the Tetrahedron", arXiv:2609.27495 (Oct 2026).
- **Added:** 2026-12-13

## Statement

For a 3-uniform hypergraph F, ex(n, F) is the most edges of an F-free 3-uniform hypergraph
on n vertices, and the Turán density is π(F) = lim ex(n, F) / C(n, 3). K_4^(3) is the
tetrahedron (all four triples on four points); Turán conjectured π(K_4^(3)) = 5/9.
**Target:** a flag-algebra certificate, checked in exact rational arithmetic, proving
π(K_4^(3)) < 14993367693127837/26880000000000000, or an upper bound below the best published
one for another 3-graph F whose Turán density is open.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "flag algebra Turán density hypergraph open small problem computational 2026
    arXiv new upper bound": found arXiv:2609.27495 and other Turán papers.
  - WebSearch "tetrahedron Turán density flag algebra LP code github KAIST 2026 other
    3-graphs K4- Turán density open": found arXiv:2610.33850 (large flag-algebra SDPs) and
    arXiv:2607.23500 (flag algebras in Lean); not opened.
  - WebSearch "Turán density tetrahedron upper bound November December 2026 improvement
    0.5577": nothing beyond arXiv:2609.27495 (uniform Turán density papers are a different
    problem).
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - Jeong, Park, Im, Lee, Yang, arXiv:2609.27495 (5 Oct 2026):
    π(K_4^(3)) ≤ 14993367693127837/26880000000000000 ≈ 0.557789, from Baber's 0.5615. Exact
    seven-vertex flag-algebra certificate with a degree-stationarity constraint, found by
    cutting planes and column generation over LPs instead of the full SDP; rational
    certificate checked exactly; Lean 4 formalization. Hardware: i7-14700K, 64 GB RAM, 40 GiB
    cap; the LP method peaked near 2.1 GiB, the full SDP near 28.7 GiB; final runs 6 hours;
    1,295,600 seven-vertex 3-graphs; some variants need 17 to 20 GB of precomputed data;
    exact checks took 74 to 113 s.
- **What is known:** 5/9 ≤ π(K_4^(3)) ≤ 0.557789.
- **Verdict:** open. Before working another F, open its current best bounds and record
  them here.

## Target screen

- **Why this target:** a 2026 method that fits a 15 GB machine and ends in an exact
  rational certificate, which suits this lab's rules.
- **Best known and the gap:** about 0.0022 between 5/9 and the bound above for the
  tetrahedron.
- **What would count:** any lower upper bound with an exactly checked certificate. Partial:
  a reproduction of the published certificate checked by this lab's own verify.py.
- **First attack:** reproduce the seven-vertex tetrahedron certificate with the LP method
  under a 12 GB memory cap, then try the same pipeline on another open 3-graph density.

## Plan

search.py builds the flag-algebra LP or SDP and rounds a solution to rationals. The
certificate goes to result.json as rational multipliers and positive semidefinite matrices
in exact form (for example LDL^T with rational entries). verify.py recomputes every flag
density from the vertex-labelled 3-graphs with integers and Fractions and checks the
certificate inequality exactly. Expect the gain, if any, in the fourth or fifth decimal.
