# Smallest claw-free subcubic graphs with no (1,1,3,3,4)-packing colouring

- **Field:** graph theory (packing colourings)
- **Source:** F. Romaniello, "Packing colourings of claw-free subcubic graphs", arXiv:2610.33803v1 (24 Oct 2026), Section 6 (p. 12): "It
  remains to determine the minimum order of a connected claw-free subcubic graph, distinct from T(K_4), that admits no (1,1,3,3,4)-packing colouring."
- **Added:** 2026-12-24

## Statement

Graphs are finite, simple and undirected. Subcubic: maximum degree at most 3 (smaller degrees are allowed). Claw-free: no induced K_{1,3}. A (1,1,3,3,4)-packing colouring of G is a
partition of V(G) into five sets, empty ones allowed, V_1, ..., V_5, such that any two distinct vertices of the same V_i are at distance greater than s_i, where
(s_1, ..., s_5) = (1,1,3,3,4); the distance is infinite between components. T(H), for a cubic multigraph H without loops, is H with each vertex replaced by a triangle; T(K_4) has 12 vertices.

**Target.** Find the least order of a connected claw-free subcubic graph, not isomorphic to T(K_4), without such a colouring, and all graphs of that order.

"Connected" is needed: T(K_4) with an isolated vertex has no colouring and 13 vertices. K_4 has a colouring. There is no Lean statement.

A second question of the same section, on gated independent odd-cycle transversals in cyclically 4-edge-connected cubic graphs, gave the folder its name. Nothing is claimed about it here.

## Literature check

- **Searches** (all 2026-12-24):
  - alphaXiv discover_papers, "(1,1,3,3,4)-packing colouring", "claw-free subcubic graph", "gated independent odd-cycle transversal", newest first: the source, 2608.02566,
    2607.25198, 2612.28970, 2409.15455, 2502.16962, 2612.18762, 2603.25113; by title and abstract only the first two touch the question.
  - alphaXiv discover_papers from 2026-10-24, "packing coloring", "subcubic graph", "claw-free": the source and papers on other questions.
  - Web search: `"claw-free" subcubic graph "(1,1,3,3,4)-packing" colouring smallest counterexample 36 vertices`; `leapsinbounds.org OR zerothesis.com OR zenodo packing coloring
    claw-free subcubic graphs smallest graph computer search 2026`: the source and older packing papers.
  - GitHub code search (`gh api -X GET search/code`): `2610.33803` (4 hits: feeds of new arXiv papers and one accidental match), `"packing coloring" "claw-free" subcubic` (24 hits, the first 8 looked at: problem statements in
    the lean4human repositories on (1,1,2,3) and seven 2-packings, and calderrussell/math-results on (1,1,2,3); cloned and searched for "3, 3, 4", nothing), `"(1,1,3,3,4)" packing` (3 hits, unrelated),
    `gated transversal cubic` (unrelated word lists), `"triangle expansion" "packing colouring"` (2 hits, the same feeds). Repository search: `2610.33803`, `packing coloring claw-free subcubic` (none), `packing coloring subcubic`,
    `S-packing coloring`, `gated transversal` (nothing on this question).
  - The alphaXiv search and the first three GitHub searches were repeated at the end of the day with the same result. An earlier pass by another agent of this account (alphaXiv, web) also gave only the source and older packing papers.
  - By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): Google Scholar ("1,1,3,3,4" "claw-free" packing 36, and others), Zenodo, MathSciNet, zbMATH, GitHub, House of Graphs. It found the preprint of Zhang below, and nothing on the least order or on the number of graphs.
  - Not searched: OEIS, DataCite, Leaps in Bounds and zerothesis.com themselves (hosts not reachable from the machine used), the arXiv listing of the last twelve months in full.
- **Sources:**
  - Romaniello, arXiv:2610.33803v1, opened 2026-12-24 (full text through alphaXiv). Theorem 1.2: for odd k >= 3 the graph T(R_k), R_k the ring of k diamonds, is connected, claw-free and cubic, has 12k vertices and has no
    such colouring; the smallest, T(R_3), has 36. Theorem 4.2: for a simple cubic G, T(G) has a colouring iff G has a gated independent odd-cycle transversal.
  - R. Zhang, "A structural obstruction to (1,1,3,3,4)-packing colorings", preprint, version 0.3, 15 Oct 2026, doi:10.5281/zenodo.23384102, nine days before Romaniello. Record page and abstract read 2026-12-26: for every odd k >= 3 a connected cubic
    claw-free graph on 12k vertices with no such colouring, the triangle expansion of a ring of k diamonds, so by this description Romaniello's T(R_k); the smallest has 36 vertices and is also checked in Lean. The manuscript was read by Ryan's browser agent only (all eight pages,
    2026-12-26; its report, not checked again here): the graph is T(R_3) (p. 3, (1), Theorem 2.3, Corollary 2.4), there is no enumeration by order, and p. 6 says "We do not claim a classification of all admissible cores, the smallest
    counterexample, or a solution to other packing coloring problems." The GitHub repository it names could not be opened.
  - M. Mortada, A. El Zein, S. Al Hajjar, "On (1,1,2,3)- and (1,1,3,3,3)-packing colorings of claw-free subcubic graphs", arXiv:2608.02566v1 (3 Aug 2026), opened 2026-12-24 (full text through alphaXiv). Theorem 4: every connected
    claw-free subcubic graph except H = T(K_4) has a (1,1,3,3,3)-packing colouring. Problem 1 asks the same for (1,1,3,3,4); "we were unable to find a counterexample". The split into
    triangles, diamonds and paths (PROOF.md, Lemma 1) is their skeleton, and is also in Oum (2011) and in Gutierrez and Ugarte (arXiv:2610.09565) for cubic graphs, as cited by Romaniello; these two were not opened.
  - Not read: the other papers of Romaniello from Oct-Nov 2026 beyond their abstracts (2610.41950, 2611.16649; the second was read by the other agent and does not treat this question).
- **What is known:** the least order is at most 36 (Zhang, 15 Oct 2026; Romaniello, 24 Oct 2026). No lower bound beyond "not T(K_4)" was found.
- **Verdict:** stated as open on 24 Oct 2026. This problem adds the matching lower bound and the list of graphs of order 36. Not found elsewhere in the places listed.

## Target screen

- **Why this target:** an explicit open question of a recent paper, with a finite answer.
- **Best known and the gap:** at most 36; orders 13 to 35 open.
- **What would count:** the exact value; or a smaller graph; the list of all graphs of the least order as an addition. A check of cubic graphs only would be partial.
- **First attack:** strings of path vertices, triangles and diamonds between branching triangles can be shortened without making a colouring easier, so only finitely many short strings on cubic multigraphs with at most 12 vertices need a colouring.

## Plan

PROOF.md: exchange of strings by comparing profiles of colourings, reduction to six short words on the edges of connected cubic multigraphs with at most 12 vertices, one stored colouring for each case. verify.py recomputes the exchange
tables, proves the list of multigraphs complete by a mass formula, checks each stored colouring and shows by exhaustive search that the exceptions have none. A counterexample to the lower bound would be a graph with fewer than 36 vertices and no colouring;
direct.cpp looks for one without using the exchanges.
