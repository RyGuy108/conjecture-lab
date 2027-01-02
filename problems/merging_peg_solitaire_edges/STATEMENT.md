# Merging peg solitaire: how many edges make every connected graph solvable

- **Field:** graph theory (games on graphs)
- **Source:** J. Engbers, R. Weber, "Merging peg solitaire on graphs", Involve 11 (2018) 53-66, doi:10.2140/involve.2018.11.53, p. 66:
  "Another interesting question is the following. Let G_{n,k} denote the set of all simple connected graphs on n vertices with k edges. Note that the only graph in G_{n,n(n-1)/2} is solvable, while the star shows that not every graph in G_{n,n-1} is solvable. For fixed n, what is the minimum value of k so that every graph in G_{n,k} is solvable?"
- **Added:** 2026-12-28
- **Other AI projects on this source:** no work on this question in the 34 repositories searched with `conjecture-lab prior` (2026-12-27, 2026-12-28 and 2026-12-31). One of them, 6/clank-lab, treats products of graphs in the game with jumps.

## Statement

G is a finite simple connected graph. At the start every vertex but one holds a peg. If y is empty and x, z are two different neighbours of y that hold pegs, the pegs on x and z may be merged into one peg on y. G is solvable if for some first empty vertex one can end with exactly one peg.

**Target.** For each n find the least k >= n - 1 such that every connected graph with n vertices and k edges is solvable.

**Answer given here.** C(n-6,2) + 7 for every n >= 10, and 4, 5, 6, 7, 9, 11 for n = 4, ..., 9. For n = 7 and for n >= 10 a graph with one edge less that is not solvable is X_n (X_8 and X_9 have fewer edges): a clique on n - 6 vertices, a path v0 w1 w2 w3 w4 with v0 in the clique, and two leaves at w4.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27 and 2026-12-28):
  - Citing works of the source in OpenAlex (5; titles and abstracts): Davis et al. 2020 (three colours), Akyar et al. 2021 (Sierpinski graphs), Beeler and Gray 2022 (edge critical graphs, jumps), de Wiljes and Kreh 2022 (survey), Beeler and Kilby 2022 (jumping and merging). None has the number of edges for merging in its title or abstract.
  - OpenAlex, "peg solitaire" and graph since 2017 (22 works, all titles); alphaXiv; web searches for "merging peg solitaire" with the authors' names, thesis, Kilby, extremal, edges, trees, caterpillars; the same limited to Hexagon, Clank Lab, Zenodo, viXra and MathOverflow: nothing on this question.
  - GitHub code search: "merging peg solitaire" (0 files), "peg solitaire" with Engbers and Weber (1, on another question).
  - Google Scholar (13 citing works, all titles) and MathSciNet (3: MR4522856, MR4190438, MR3619677; also the summary MR4560581 of the survey below), 2026-12-28: jumps and merges together, three colours, caterpillars; no number of edges.
  - Repeated on 2026-12-31: the citing works in OpenAlex (the same 5), a web search for papers since June 2026, alphaXiv and `conjecture-lab prior` (29 repositories; two could not be updated and were searched as older copies): nothing new on this question. A paper of P. Graham (Clank Lab, 10 December 2026) settles products of graphs for the game with jumps.
  - Not searched: Google Scholar and MathSciNet by words, zbMATH.
  - A separate check through a browser, 2027-01-01: the question was read in the source (p. 66). Searches for merging peg solitaire and for extremal peg solitaire: no formula for the number of edges found. Not read: the survey of de Wiljes and Kreh and the two papers of Beeler. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources:**
  - The source, read in full. The authors give no bound on k. The proof of Theorem 2.10 there, which is on K_(m,n), begins with the count modulo 3, which holds for all bipartite graphs.
  - R. A. Beeler, A. D. Gray, "Peg duotaire on graphs: jump versus merge", Bull. ICA 101 (2024) 83-113: introduction and open problems read. No number of edges for merging.
  - A. L. McKinney, honors thesis, East Tennessee State University 2021, dc.etsu.edu/honors/629: opened through a page tool that answers questions on the text. It repeats three results of Engbers and Weber and has no number of edges.
  - The review of Beeler and Kilby 2022 (MR4522856, jonathannewton.net): stars, caterpillars and trees of diameter 4 and 5, both moves allowed.
  - The same question for ordinary jumps: A. D. Gray's thesis (2013) and R. A. Beeler, A. D. Gray, "Extremal results for peg solitaire on graphs", Bull. ICA 77 (2016) 30-42. They ask for the most edges of a connected graph that is not solvable with jumps, and conjecture n(n + 2)/8 for even n. This is taken from slides of Beeler's (faculty.etsu.edu/beelerr/pegsol-talk-wcu.pdf, pp. 51-54); the paper was not read. It is another move with another answer.
  - Not read: de Wiljes and Kreh, the survey (Asian-Eur. J. Math. 16 (2023) 2350059), which has a section on extremal results and treats variants of the game, so it is the first paper to open; the full texts of Beeler and Kilby 2022 and of Beeler and Gray 2016 and 2022; a thesis of about 2023 at Harvard on peg solitaire, whose page could not be opened.
- **What is known** (from the source): the complete graph is solvable, stars are not, and bipartite graphs have a start count modulo 3. No value of k is given.
- **Verdict:** open in the source; no answer found in the places above. This folder adds a proof for all n >= 10 that rests in part on computations.

## Target screen

- **Why this target:** a precise question with a number as its answer, stated by the authors of the game, and small enough to compute for the first n.
- **Best known and the gap:** no bound on k in the sources read, except that k is larger than n - 1.
- **What would count:** the exact k for all n; or for all large n; or good bounds.
- **First attack:** compute all graphs that are not solvable for small n, guess the extremal graph, and look for a way from n - 2 to n.

## Plan

Keep the hole at one vertex y and delete two vertices at a time: one neighbour of y and one other vertex. Show that a pair can always be found such that the rest is connected and has enough edges. Do the cases up to n = 15 by computer. A graph that is not solvable stays so when edges are taken away, so all of them can be grown from trees.
