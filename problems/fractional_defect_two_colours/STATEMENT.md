# Two-colourings with fractional defect: outerplanar graphs and rook's graphs

- **Field:** graph theory (defective and fractional colouring)
- **Source:** W. Goddard, H. Xu, "Colorings with fractional defect", arXiv:1702.01442v2 (7 Nov 2019), Conjecture 1 (p. 6) and Conjecture 3(b) (p. 16):
  "D(G, 2) < 2 for any outerplanar graph G." and "If m >= 3, n >= 3, and mn is odd and greater than 9, then D(Km [] Kn, 2) < ceil(m/2) + ceil(n/2) - 2."
- **Added:** 2026-12-27
- **Other AI projects on this source:** the-omega-institute/trureturing and lean4human refute Conjecture 2 of the same paper (17 and 18 December 2026). Conjectures 1 and 3 are not treated there.

## Statement

G is a finite simple graph. A colouring with two colours gives each vertex v non-negative shares of colours 1 and 2 with sum 1. The defect of v is the sum, over its neighbours w and both colours, of the smaller of the two shares that v and w have of that colour. D(G, 2) is the least
possible value of the largest defect.

**Target 1.** D(G, 2) < 2 for every outerplanar graph G.

**Target 2.** D(K_m [] K_n, 2) < (m + n)/2 - 1 for all odd m, n >= 3 with mn > 9. (For odd m, n this is the bound in the source.)

There is no Lean statement.

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 26 repositories of prior-repos.toml, fetched the same day (one, lefttosolve2/open-math-agents, could not be updated; its earlier copy was searched): arXiv number, "fractional defect", "defective coloring outerplanar", "rook's graph". Only the work on Conjecture 2.
  - GitHub code search for the arXiv number (18 hits): trureturing, lean4human (Conjecture 2), two repositories of T. Hoogendijk on a "fashion game", which could not be opened, and data files. For "fractional defect" with outerplanar: nothing on these conjectures.
  - OpenAlex, works citing the source: by title, none on these conjectures. alphaXiv and web search, several wordings: the paper, H. Xu's thesis and papers on ordinary defective colouring.
  - Not searched: Google Scholar, MathSciNet, zbMATH, the full arXiv listing of the last twelve months. Zenodo and DataCite could not be reached from the machine used.
  - **Not read:** mathdb.com has a page on Conjecture 1 (problem 335229), which refused the tools used here. Its status is unknown.
- **Sources:**
  - arXiv:1702.01442v2, opened 2026-12-26, read in full.
  - H. Xu, "Generalized colorings of graphs", dissertation, Clemson University 2016: contains Conjecture 1 (seen in a search result only, not opened).
- **What is known:** every outerplanar graph has an ordinary two-colouring with defect at most 2 (the source cites this), so D(G, 2) <= 2. The source proves D(G, 2) < 2 for fans and gives values for small rook's graphs.
- **Verdict:** stated as open in the source; no solution found in the places above. This folder adds a written proof of both targets. No claim that they are first.

## Target screen

- **Why this target:** two of the four conjectures of the source, with short statements.
- **Best known and the gap:** the bound 2 for outerplanar graphs, attained by ordinary colourings; the question is whether shares always help.
- **What would count:** a proof for all outerplanar graphs, or a graph with value 2; the same for the boards.
- **First attack:** colour the layers of a breadth-first search alternately and perturb each vertex by a tiny amount, chosen so that each vertex with defect 2 has a neighbour that is perturbed much more. For the boards, an induction that adds two complementary columns.

## Plan

verify.py applies the colouring to all triangulated polygons with few vertices and checks explicit boards. check_lemmas.py tests each lemma from the definitions.
