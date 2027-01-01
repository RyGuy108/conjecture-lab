# Strong orientations with different degree pairs

- **Field:** graph theory (orientations)
- **Source:** M. Harminc, "On strongly connected orientations of graphs" (Problems Column), Discuss. Math. Graph Theory 19 (1999) 249, doi:10.7151/dmgt.1100:
  "Conjecture. Let G be an undirected graph and let n_d < d for every positive integer d: Then there exists a strongly connected orientation D of G with pairwise different degree pairs of vertices."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-27 and 2026-12-31; two of the 29 copies could not be updated on the second day).

## Statement

Graphs are finite and simple. n_d is the number of vertices of degree d, and the degree pair of a vertex of a digraph is [outdegree, indegree].

**Target.** Decide whether every connected graph without a bridge and with n_d < d for all d has a strongly connected orientation in which all degree pairs are different; and whether a higher connectivity helps. (Graphs that are not connected or have a bridge have no strongly connected orientation, so the conjecture as printed fails for them.)

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, the first three again 2026-12-31):
  - The AI repositories of prior-repos.toml: the DOI, "Harminc", "degree pairs", "strongly connected orientation": nothing on the conjecture.
  - OpenAlex: no work cites the source.
  - alphaXiv, GitHub code search, two web search engines: nothing on the conjecture.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
  - A separate check through a browser, 2027-01-01: **nothing was settled for this folder.** The source could not be opened there through its DOI, searches for irregular digraphs and orientations did not lead to the conjecture, and the paper of Gargano, Kennedy and Quintas could not be opened. So whether the conjecture was answered earlier is still unchecked beyond the searches above. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources:**
  - The source, one page, opened 2026-12-27, read.
  - Digraphs in which all degree pairs are different are called irregular (M. Gargano, J. W. Kennedy, L. V. Quintas, Congr. Numer. 72 (1990) 223-231, not read) or fully irregular. Z. Skupien, Discuss. Math. Graph Theory 19 (1999) 253-255, and J. Gorska, Z. Skupien, Z. Dziechcinska-Halamoda, Z. Majcher, J. Michael, same journal 38 (2018) 791-800, both read 2026-12-31: on sizes and on digraphs that contain a given one, nothing on orientations of a given graph.
- **What is known:** the condition n_d < d is necessary, as the source says.
- **Verdict:** open in the source; no answer found in the places above. This folder adds a written proof that the conjecture is false for b-connected graphs, for every b.

## Target screen

- **Why this target:** a one-line conjecture without any later work.
- **Best known and the gap:** nothing.
- **What would count:** a bridgeless graph with n_d < d without such an orientation, checked by a counting argument.
- **First attack:** if there are d - 1 vertices of degree d, their outdegrees are known; so use many full degrees and a small cut.

## Plan

Build a graph from parts in which all degrees but one are full. The edge cuts then leave too few outdegrees for the last vertex in each part.
