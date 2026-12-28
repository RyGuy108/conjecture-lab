# Graphs with symmetric hitting times that are not regular

- **Field:** graph theory (random walks, Laplacian matrices)
- **Source:** A. Georgakopoulos, "On walk-regular graphs and graphs with symmetric hitting times", arXiv:1211.5689 (24 Nov 2012), p. 2: "Problem 2.1. Is every reversible graph regular? If yes, is it even walk-regular? I suspect that the answer is no." Before it: "Let us call a graph G reversible if hitting times are symmetric, that is, if H_xy = H_yx holds for every x, y in V(G)."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

G is a finite, simple, connected graph. H_xy is the expected number of steps of the simple random walk from x to the first visit of y. G is reversible if H_xy = H_yx for all vertices x and y, and walk-regular if for every length the number of closed walks of this length from a vertex is the same for all vertices.

**Target.** Is every reversible graph regular? Is every reversible graph walk-regular? (The source asks the second question only for the case that the answer to the first is yes; Palacios and Markowsky, below, ask both.)

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source: nothing. One repository (FlareZ123/sniper) works on another question on hitting times, for trees.
  - OpenAlex: 12 works citing the source, 13 citing Palacios and Markowsky, 23 citing Chang and Xu, by title; "symmetric hitting times" in title or abstract: 6 works. No example of a reversible graph that is not regular.
  - A web search engine, alphaXiv, GitHub code search: nothing.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened and read 2026-12-27.
  - J. L. Palacios, G. Markowsky, "Kemeny's constant and the Kirchhoff index for the cluster of highly symmetric graphs", arXiv:2007.07348v2, p. 8, read 2026-12-27. They ask the same two questions and guess that a reversible graph must be regular but need not be walk-regular: "A highly symmetric graph which is not regular would be a fascinating object indeed."
  - S. Tamura, "On the regularity of graphs with symmetric hitting times", Math. Moravica 30(2) (2026) 69-81, read 2026-12-27, p. 80: "The general question of whether every reversible graph is regular remains open. It would be natural to investigate, for example, reversible graphs with at most two distinct vertex degrees or reversible graphs of diameter two."
  - S. Tamura, J. L. Palacios, J. Petojevic, arXiv:2610.05663 and arXiv:2612.03860, opened 2026-12-27: no such example.
  - Not read (the sites refused): X. Sun, thesis, University of Pittsburgh 2020, http://d-scholarship.pitt.edu/39670/, whose abstract names properties of graphs with symmetric hitting times as one of its four subjects; H. Chang, H. Xu, "Chung-Yau invariants and graphs with symmetric hitting times", J. Graph Theory 85 (2017) 691-705. Tamura cites the second and calls the question open.
- **What is known:** walk-regular graphs are reversible (source); a necessary condition (Tamura, Theorem 2), which is one half of Theorem 1 here.
- **Verdict:** open in a paper of November 2026; no answer found in the places above, but the thesis was not read. This folder adds graphs that answer both questions with no, and a written proof for an infinite family.

## Target screen

- **Why this target:** a yes-or-no question asked in three papers, where one graph is enough.
- **Best known and the gap:** no example and no proof.
- **What would count:** one reversible graph that is not regular, or a proof that there is none.
- **First attack:** turn the condition into one equation for each vertex (Theorem 1), then look at graphs with two orbits of vertices.

## Plan

search.py builds four graphs and their hitting times; verify.py checks the equations that define the hitting times with whole numbers. PROOF.md shows that a family with one member for every difference of the degrees has the property.
