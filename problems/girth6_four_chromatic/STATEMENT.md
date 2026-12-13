# Smallest 4-chromatic graph of girth 6

- **Field:** math (graph theory)
- **Source:** G. Rampone, "Improved bounds for the smallest 4-chromatic graph of girth six",
  arXiv:2608.23652 (Aug 2026); G. Exoo and J. Goedgebeur, "Bounds for the smallest
  k-chromatic graphs of given girth", arXiv:1805.06713.
- **Added:** 2026-12-13

## Statement

A graph is finite, simple and undirected. Its girth is the length of its shortest cycle; its
chromatic number is the fewest colours in a proper vertex colouring. n_6(4) is the least
number of vertices of a graph with girth at least 6 and chromatic number at least 4.
**Target:** an explicit graph with girth ≥ 6 and chromatic number ≥ 4 on at most 63 vertices
(a new upper bound), or a certified proof that n_6(4) ≥ 30 (a new lower bound).

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "smallest triangle-free 6-chromatic graph order bounds 32 40 Goedgebeur": found
    arXiv:1707.07581, arXiv:1805.06713 and arXiv:2608.23652.
  - WebSearch "smallest 4-chromatic graph girth six 63 vertices new 2026": found only
    arXiv:2608.23652 and older work; no later improvement.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - G. Rampone (ETH Zurich), arXiv:2608.23652, Aug 2026. Bounds 29 ≤ n_6(4) ≤ 64, from
    26 ≤ n_6(4) ≤ 66 (Exoo and Goedgebeur 2019). Upper bound: a 64-vertex, 152-edge graph
    with a semiregular cyclic automorphism of order 8, found by randomized search over graphs
    with a semiregular cyclic action; its 4-chromaticity is certified in Lean 4 by a verified
    checker for a 219,532-node refutation. Lower bound: exhaustive SAT modulo symmetries with
    co-certificate learning over 4-critical graphs, orders 14 to 28, about 113 single-core
    hours on consumer hardware (order 28 about 361,700 s on an Apple M4).
- **What is known:** 29 ≤ n_6(4) ≤ 64. The paper leaves open: the semiregular types (Z_9, 7)
  and (Z_3^2, 7) at 63 vertices (undecided after about 7.4 and 2.6 million candidates); the
  types (Z_7, 9) and (Z_3, 21) at 63 (not attempted); order 29 for the lower bound
  ("feasible in weeks on modest hardware"); certified proofs for the SAT runs at orders 26
  to 28.
- **Verdict:** open.

## Target screen

- **Why this target:** a one-author 2026 result with named searches left undone, a cheap
  exact check for any witness, and no sign of other groups on it.
- **Best known and the gap:** 29 ≤ n_6(4) ≤ 64.
- **What would count:** a girth-6 4-chromatic graph on ≤ 63 vertices; or n_6(4) ≥ 30 with
  checked certificates. Partial: certified (DRAT/LRAT) proofs of the paper's orders 26 to 28,
  recorded as a check of a published result; recorded negative searches by group type.
- **First attack:** random search over 63-vertex graphs with a semiregular Z_7 (9 orbits) or
  Z_3 (21 orbits) action, as the paper did for Z_8 on 64 vertices, keeping girth ≥ 6 and
  testing 3-colourability with a SAT solver.

## Plan

search.py builds candidate graphs from a group, orbit count and voltage-style connection
set, rejects any with a cycle shorter than 6, and asks a SAT solver for a 3-colouring. A
witness goes to result.json as an edge list. verify.py checks the girth by BFS from every
vertex with integers, and checks non-3-colourability from a DRAT or LRAT certificate (or a
Lean check, as the paper did), never from the solver's word.
