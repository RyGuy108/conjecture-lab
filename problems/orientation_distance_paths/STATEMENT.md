# Colouring the orientation distance graphs of paths

- **Field:** graph theory (colouring)
- **Source:** W. Goddard, K. Kanakadandi, "Orientation distance graphs revisited", Discuss. Math. Graph Theory 27 (2007) 125-136, doi:10.7151/dmgt.1349, section 6, p. 136, items 2 and 3:
  "What is the chromatic number of Do(Pm) for m even ... we conjecture that the chromatic number of Do(Pn) is 3 when n is odd."
  "Chartrand et al. claim in [1] (Theorem 2.5) that if D is an orientation of G that is isomorphic to no other orientation of G, then D lies on no odd cycle in Do(G). The proof they provided is incomplete. But we were unable to provide a complete proof or a counter-example."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

The orientation distance graph D_o(G) of a finite simple graph G has as vertices the orientations of G up to isomorphism. Two different vertices are joined if reversing one edge of an orientation in the one class gives an orientation in the other. P_n is the path with n vertices.

**Target.**

1. The chromatic number of D_o(P_n) for even n, and whether it is always 3. The source prints "n is odd" in the conjecture. This must be a slip for "even": by Corollary 1.1 of the same paper D_o(P_n) is bipartite for odd n, and its clique number is 3 for even n. As printed the conjecture is false already for n = 3.
2. Is it true that an orientation D of G that is isomorphic to no other orientation of G lies on no odd cycle of D_o(G)?

## The Lean statement (added 2026-12-27)

`ConjectureLab/Challenges/OrientationDistancePaths.lean` states two results in Lean 4 as `Claim`. It was written from the source's definitions (p. 126) and frozen before any Lean proof. Mathlib has simple graphs, the path graph, colourings and the chromatic number, but no orientations of a graph and no orientation distance graph, so the file defines these itself:

| Lean | What it is | Why it is the statement above |
| --- | --- | --- |
| `V`, `G` | a type `V` and a simple graph `G` on it (Mathlib's `SimpleGraph V`) | the graph G; `V` is finite where the statement needs it |
| `IsOrientation G D` | `D u v` reads "there is an arc from u to v". For all u, v: (`D u v` or `D v u`) exactly when u, v are adjacent in G, and never both `D u v` and `D v u` | every edge of G gets exactly one of its two directions, and there are no other arcs |
| `Orientation G` | the relations D with `IsOrientation G D` | all orientations of G; isomorphic ones with different arcs are different here (the source's "labeled" orientations, p. 127) |
| `Iso D D'` | some bijection s of V has `D u v` exactly when `D' (s u) (s v)`, for all u, v | isomorphism of digraphs. Such an s is an automorphism of G, as both are orientations of G |
| `Reversal D D'` | there are u, v with `D u v` such that the arcs of D' are those of D other than (u, v), and (v, u) | "the reversal of one arc" |
| `isoSetoid G`, `iso_equivalence` | `Iso` as an equivalence relation, with the proof that it is one | "pair-wise non-isomorphic orientations": the classes are the vertices of D_o(G) |
| `Do G` | the graph on the classes: a and b are adjacent when a ≠ b and some D in a and D' in b have `Reversal D D'` or `Reversal D' D` | the source, p. 126: "Adjacency is defined between two orientations iff the reversal of one arc in one orientation generates (an orientation isomorphic to) the other", and its Theorem 3. A class is not adjacent to itself, as in every simple graph |
| `pathGraph (2 * k)` | Mathlib's path on the vertices 0, ..., 2k − 1, with i and i + 1 adjacent | P_2k |
| `chromaticNumber`, `IsBipartite` | Mathlib's chromatic number (the least number of colours of a proper colouring), and "has a proper colouring with two colours" | the chromatic number; bipartite |
| `Claim`, first part | for every k ≥ 3: `(Do (pathGraph (2 * k))).chromaticNumber = 4` | target 1 for even n ≥ 6: the chromatic number of D_o(P_2k) is 4, so the conjecture (read for even n) fails |
| `Claim`, second part | for every finite type V and every graph G on it: if there is an orientation D with `D' = D` for every D' with `Iso D D'`, then `(Do G).IsBipartite` | target 2: an orientation that is isomorphic to no other orientation of G lies on no odd cycle of D_o(G), because then D_o(G) has no odd cycle at all |

`Claim` is Theorem A of PROOF.md for k ≥ 3 and Theorem B. It leaves out the cases k = 1 and k = 2 of Theorem A (chromatic numbers 1 and 3) and the "more general form" at the end of section 4 of PROOF.md.

The definitions were tested before the freeze: `lean_definitions_check.py` writes the four definitions out in Python and compares what they give on small graphs with facts printed in the source (numbers of orientations, D_o(P_4), the numbers of vertices of D_o(P_n), stars, cycles, complete graphs, K_3,3).

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml, fetched on 2026-12-27: the source, "orientation distance graph": nothing.
  - OpenAlex: one paper is listed as citing the source (below); full-text search for "orientation distance graph" gives 9 works, seen by title. Two web search engines, alphaXiv: nothing on the two questions. GitHub code search: bibliography files only.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened 2026-12-26, read.
  - Not read: J. Jacob, "Variations on Graph Products and Vertex Partitions", thesis, Clemson University 2009, the one paper that cites the source (the site refused); K. Kanakadandi's thesis of 2006; G. Chartrand, D. Erwin, M. Raines, P. Zhang, "Orientation distance graphs", J. Graph Theory 36 (2001) 230-241 (no free copy); two papers of 2005 and 2007 on
    the graphs of cycles in a Chinese journal (no text found).
- **What is known:** D_o(P_n) is bipartite for odd n; its clique number is 3 for even n >= 4 (source).
- **Verdict:** open in the source; no solution found in the places above, but a thesis that cites it was not read. This folder adds written proofs that settle both questions.

## Target screen

- **Why this target:** two small, precise questions left at the end of a paper with one known follow-up.
- **Best known and the gap:** 3 is a lower bound for even n >= 4; no upper bound is stated.
- **What would count:** the chromatic number for all even n, or a path that breaks the conjecture; a proof or a counterexample for item 2.
- **First attack:** compute small paths; the graph is a cube with extra edges between opposite points.

## Plan

Name each orientation by its digits with the middle edge fixed. Then find a small subgraph that needs four colours, and a colouring with four colours for all lengths. verify.py builds the graphs up to 14 vertices from the definition.
