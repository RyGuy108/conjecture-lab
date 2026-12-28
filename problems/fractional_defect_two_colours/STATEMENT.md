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

## The Lean statement (added 2026-12-28)

`ConjectureLab/Challenges/FractionalDefectTwoColours.lean` states both targets in Lean 4 as `Claim`. It was written from the source's definitions (section 2, p. 3, and the two conjectures as printed) and frozen before any Lean proof. Mathlib has simple graphs, complete graphs and the Cartesian product, but no colourings with fractional usage, no defect and no outerplanar graphs, so the file defines these itself:

| Lean | What it is | Why it is the statement above |
| --- | --- | --- |
| `V`, `G` | a finite type `V` and a simple graph `G` on it (Mathlib's `SimpleGraph V`) | the finite simple graph G |
| `Colouring V k` | for each vertex v and each colour j in `Fin k` a real number `usage v j`, with every `usage v j` at least 0 and the sum of `usage v j` over j equal to 1 | the source, p. 3: "colorings such that f_j(v) is nonnegative and sum_{j=1}^k f_j(v) = 1 for all vertices v". For k = 2 these are the shares above |
| `defect G f v` | the sum over all vertices w of: the sum over j of `min (usage v j) (usage w j)` if w is adjacent to v, and 0 if not | equation (1) of the source: df(v) = sum over w in N(v) and j of min(f_j(v), f_j(w)) |
| `D G k` | the infimum, over all `f : Colouring V k`, of the supremum over the vertices v of `defect G f v` | D(G, k): "minimize max_v df(v) over all colorings". For a graph with at least one vertex the supremum over the finitely many vertices is the largest defect. The source's minimum exists (p. 3), so it is this infimum. For a graph with no vertex Lean's conventions give 0 |
| `Outerplanar G` | there are n and a bijection e from V to `Fin n` (a numbering of the vertices by 0, ..., n - 1) such that no a, b, c, d have a adjacent to b, c adjacent to d and e a < e c < e b < e d | the vertices on a circle in the order of e, the edges as chords, no two of which cross: two chords cross exactly when their four ends alternate round the circle. The source does not define "outerplanar". That this is the same as "has a drawing in the plane with every vertex on the outer face" is a standard fact, which is not proved in Lean; PROOF.md uses the same form |
| `completeGraph (Fin m) □ completeGraph (Fin n)` | Mathlib's Cartesian product of the complete graphs on m and on n vertices: (i, j) and (i', j') are adjacent exactly if i ≠ i' and j = j', or j ≠ j' and i = i' (`boxProd_adj`) | the rook's graph K_m [] K_n, with the source's definition of the Cartesian product (p. 13-14) |
| `Claim`, first part | for every finite type V and every graph G on it: `Outerplanar G → D G 2 < 2` | target 1, Conjecture 1 of the source |
| `Claim`, second part | for all m, n with 3 ≤ m, 3 ≤ n, `Odd (m * n)` and 9 < m * n: `D (completeGraph (Fin m) □ completeGraph (Fin n)) 2 < ⌈m/2⌉₊ + ⌈n/2⌉₊ - 2`, the ceilings taken of the real numbers m/2 and n/2 | target 2 in the wording of the source, Conjecture 3(b): "If m >= 3, n >= 3, and mn is odd and greater than 9, then D(K_m [] K_n, 2) < ceil(m/2) + ceil(n/2) - 2" |

`Claim` is Theorem 1 and Theorem 2 of PROOF.md, both in full. It says nothing on Conjectures 3(a) and 4 of the source, which PROOF.md does not treat either. That the infimum in `D` is attained is not part of `Claim`.

The definitions were tested before the freeze: `lean_definitions_check.py` writes them out in Python and compares what they give with the source (the example on p. 1, K_3, the colourings of fans and wheels in Propositions 2 and 3, the parity colouring of Lemma 8, the three matrices on p. 15-16 with defects 38/13, 42/11 and 14/3, and eleven printed values of D(G, k) as the least value over colourings on a grid), and `Outerplanar` with "planar after adding a vertex joined to all others" (networkx) on all 208 graphs with 1 to 6 vertices. 25 comparisons, 0 failures, 5 s; two wrong variants of the definitions (nested chords counted as crossing; max in place of min) fail 3 and 20 of them.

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
- **What is known:** every outerplanar graph has an ordinary two-colouring with defect at most 2 (the source cites this), so D(G, 2) <= 2. The source proves D(G, 2) < 2 for fans. For rook's graphs it has D(K_3 [] K_3, 2) = 2 and colourings of the 3 x 5, 3 x 7 and 3 x 9 boards with largest defect 38/13, 42/11 and 14/3, which are upper bounds. After its Lemma 10 (p. 15) it says without a proof that the first of these can be extended to give D(K_3 [] K_n, 2) <= n/2 + 11/26 for odd n >= 5; this would be the case m = 3 of Conjecture 3(b).
- **Verdict:** stated as open in the source; no solution found in the places above. This folder adds a written proof of both targets. No claim that they are first.

## Target screen

- **Why this target:** two of the four conjectures of the source, with short statements.
- **Best known and the gap:** the bound 2 for outerplanar graphs, attained by ordinary colourings; the question is whether shares always help.
- **What would count:** a proof for all outerplanar graphs, or a graph with value 2; the same for the boards.
- **First attack:** colour the layers of a breadth-first search alternately and perturb each vertex by a tiny amount, chosen so that each vertex with defect 2 has a neighbour that is perturbed much more. For the boards, an induction that adds two complementary columns.

## Plan

verify.py applies the colouring to all triangulated polygons with few vertices and checks explicit boards. check_lemmas.py tests each lemma from the definitions.
