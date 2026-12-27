# House-saturated graphs with the fewest edges on an even number of vertices

- **Field:** graph theory (extremal graph theory, saturation)
- **Source:** X. Hua, Y. Peng, "Saturation numbers of some joins of graphs", arXiv:2606.22006v2 (24 Jun 2026),
  Problem 5.2, p. 24: "Determine the saturation number for the house graph." The question of this folder, which graphs attain the
  number when n is even, is our wording; the source does not ask it.
- **Added:** 2026-12-26
- **Not the same as house_saturation:** that folder has the value of sat(n, house) and the extremal graphs for odd n, with a reviewed proof; this one asks for the extremal graphs for even n and is kept apart so that the reviewed record does not change.

## Statement

All graphs are finite and simple. The house is the 5-cycle with one chord (5 vertices, 6 edges). A graph
G, connected or not, is house-saturated if it has no subgraph, induced or not, isomorphic to the house, and
G + uv has one for every pair uv of distinct non-adjacent vertices. sat(n, house) is the least number of edges of a
house-saturated graph on n vertices, for n >= 5.

By `problems/house_saturation` (PROOF.md there, Theorem A; reviewed for correctness by a different model), sat(n, house) = (3n - 2)/2 for even n >= 10
and for n = 6, and sat(8, house) = 10 with one extremal graph, K_4 with a leaf at each vertex.

**Question.** For even n >= 10, which house-saturated graphs on n vertices have (3n - 2)/2 edges?

**Target.** They are exactly the graphs of four families D(i, j), Q(i, j), R(i, j) (i >= j >= 0, i + j = (n - 6)/2) and B'((n - 8)/2),
defined in PROOF.md, Section 1: each is one of four small graphs with triangles hung on one or two vertices. So their number would be
3(floor((n - 6)/4) + 1) + 1.

What this folder establishes is less than the target; `claim` in `status.toml` and RESULT.md say exactly what. There is no Lean statement.

Edge cases: n = 6 has three such graphs (the three base graphs on 6 vertices), and for n = 8 the graphs with (3n - 2)/2 = 11 edges are not
extremal. Both are covered by enumeration. Isomorphic graphs are counted once.

## Literature check

The literature record of `problems/house_saturation/STATEMENT.md` (searches of 2026-12-24 to 26, by account A, account B and Ryan's browser agent) applies to this
question as well: every search there was for any result on the saturation number of the house, and none found a value for general n or a
description of extremal graphs. It is not repeated here. What was done again for this folder:

- **Searches (2026-12-26 and 27, by account D):**
  - `uv run conjecture-lab prior house_saturation --term "house-saturated" --term "saturation number of the house"`: 22 of 26 repositories searched, 592788 files, matches in 0.
    Again when this folder was made (`conjecture-lab new`, source arXiv:2606.22006): 25 of 26 repositories, 822312 files, matches in 0. Not searched: eliottcassidy2000/math (no copy could be made).
  - GitHub code search, "2606.22006" and "house-saturated": this repository, and two data files that list arXiv numbers.
  - Web search (TinyFish), `"house-saturated" graphs extremal saturation number house graph`: nothing on the house's extremal graphs.
    Again restricted to arxiv.org and zenodo.org, from June 2026, `"house-saturated" OR "house graph" "saturation number" extremal graphs`: ten results, by title and
    snippet none on the house's saturation number (arXiv:2612.09089 is on critical exponents of the house; the others are on other graphs).
  - Research-paper search (TinyFish), `saturation number "house" graph sat(n, house) extremal graphs even n`, 2024 on: the source and papers on other graphs.
  - alphaXiv discover_papers, house-saturated / saturation number / house graph, newest first, twice (once only from November 2026): arXiv:2608.16069 (kite), 2610.34990 (K_3 ∨ P_k),
    2510.10458 ({K_3, P_k} and K_1 ∨ linear forest; abstract read), 2611.19835 (joins with complete graphs), 2612.41430 (a counterexample to Tuza's conjecture) and others, by title none on the house.
  - Not searched for this folder: Google Scholar, MathSciNet, zbMATH, Zenodo's own search, Chinese-language journals. arXiv:2612.41430 and 2611.19835 were not opened.
- **Sources:**
  - arXiv:2606.22006v2, as cited in `problems/house_saturation/STATEMENT.md` (opened there on 2026-12-24); not opened again.
  - `problems/house_saturation/PROOF.md` of this repository, read in full on 2026-12-26: Theorem A (the value), Theorem B (the extremal graphs for odd n), and Section 7.5, which shows one family
    with (3n - 2)/2 edges for even n (the graphs D(i, 0) here) and says that it is not claimed to be all.
  - `problems/house_saturation/RESULT.md` and `result.json`: the lists of extremal graphs for n = 6, 8, 10, 12, 14 (3, 1, 7, 7, 10 graphs), found there by enumeration with nauty's geng off CI for n >= 10.
- **What is known:** the value of sat(n, house) for every n and the extremal graphs for odd n >= 7 (this repository, written proof; values for n = 5..9 in a 2014 table of Jambulapati and Faudree,
  see the other folder). For even n: the lists for n <= 14 by enumeration, and one family for every even n. No description of the extremal graphs for even n was found anywhere.
- **Verdict:** open in the places searched; the search is incomplete (list above). This folder adds four families that contain every extremal graph found so far, a proof that they are all extremal graphs with a vertex of degree 1, and a
  reduction of the rest to graphs without a pendant triangle. Nothing here is called new.

## Target screen

- **Why this target:** the second half of a characterisation whose first half (odd n) is in this repository; a special case, obscure, but with complete data for n <= 14 to test against.
- **Best known and the gap:** lists for n <= 14 and one family; no statement for all even n.
- **What would count:** the full list for all even n >= 10 (full); the list for graphs with a vertex of degree 1, or a reduction to a finite or bounded problem (partial); which blocks can occur (partial).
- **First attack:** every recorded extremal graph has a pendant triangle (two adjacent vertices of degree 2 with a common neighbour) once n >= 10. Removing one keeps a graph house-saturated and keeps 2e - 3(n - 1).
  So describe exactly when a pendant triangle can be added, and find the graphs without one.

## Plan

- `search.py`: enumerate all house-saturated graphs with 2e - 3(n - 1) <= x for n <= 10 by adding one vertex at a time; build the families; write `result.json`.
- `verify.py`: independent code (sets of neighbours, the house as a triangle plus a path) repeats the enumeration for n = 6, 8 and tests every recorded graph and family member from the definition.
- `check_lemmas.py`: every lemma of PROOF.md on every enumerated graph, from the definitions.
- A counterexample to the target would be a house-saturated graph with (3n - 2)/2 edges outside the four families; by PROOF.md it would have minimum degree 2 and at least 16 vertices.
- No Lean statement: the result is partial.
