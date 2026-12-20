# Planar hypohamiltonian graph on 35 vertices (and planar almost hypohamiltonian on 32)

- **Field:** graph theory (Hamiltonian cycles, planar graphs)
- **Source:** C.-C. Tsai, Small planar hypohamiltonian graphs, J. Graph Theory 108 (2025)
  799-807 (arXiv:2403.18384), closing remark; S. Durias et al., Local modifications in
  planar hypohamiltonian graphs, arXiv:2610.21210 (Oct 2026).
- **Added:** 2026-12-20

## Statement

A graph G is *hypohamiltonian* if G has no Hamiltonian cycle but G - v has one for every
vertex v. G is *almost hypohamiltonian* if G has no Hamiltonian cycle and there is exactly
one vertex w (the exceptional vertex) with G - w non-Hamiltonian; G - v is Hamiltonian for
every v != w.

**Question A.** Is there a planar hypohamiltonian graph on exactly 35 vertices?

**Question B.** Is there a planar almost hypohamiltonian graph on exactly 32 vertices?

Planar hypohamiltonian graphs exist on 34 vertices and on every n >= 36 (Tsai 2025,
Durias et al. 2026); 35 is the one order from 34 up that is open. Planar almost
hypohamiltonian graphs exist on 31 and on every n >= 33 (Durias et al., Cor. 2.24); 32 is
open. No Lean challenge: the problem is a finite search question, recorded as
computational evidence only.

## Literature check

- **Searches:** 2026-12-20: web search "planar hypohamiltonian graph 35 vertices"
  (found Tsai 2025, Durias et al. 2026, Jooyandeh et al. 2017, MathWorld, Goedgebeur and
  Zamfirescu 2017; nothing that settles 35); alphaXiv full-text search "planar
  hypohamiltonian", "almost hypohamiltonian", newest first (nothing after Oct 2026 on
  planar orders; arXiv:2612.27081, 16 Dec 2026, is about connectivity, not small planar
  orders). 2026-12-17 (earlier scout, see the codes-and-designs task notes): House of
  Graphs entries 51071, 51073 (Tsai's 34-vertex graphs) and 51072 (Wiener's 31-vertex almost
  hypohamiltonian graph), copied by Ryan; arxiv.org and houseofgraphs.org are not reachable
  from the lab machine, so papers were read through alphaXiv.
- **Sources:**
  - S. Durias, S. Guerrero, B. Jaiyen, D. Kaplan, A. Lapine, C. Peralta, A. Shrivastav,
    Local modifications in planar hypohamiltonian graphs, arXiv:2610.21210 (15 Oct 2026).
    Read 2026-12-20 (alphaXiv full text): Theorem 1.2, Cor. 2.24, Sections 3-4, Prop. 4.1,
    Conjecture 4.3.
  - C.-C. Tsai, Small planar hypohamiltonian graphs, J. Graph Theory 108 (2025) 799-807,
    arXiv:2403.18384. Read 2026-12-17 (alphaXiv).
  - Repeated from Durias et al., not opened here: M. Jooyandeh, B. D. McKay, P. R. J.
    Östergård, V. H. Pettersson, C. T. Zamfirescu, Planar hypohamiltonian graphs on 40
    vertices, J. Graph Theory 84 (2017) 121-133; J. Goedgebeur, C. T. Zamfirescu, Improved
    bounds for hypohamiltonian graphs, Ars Math. Contemp. 13 (2017) 235-257; G. Wiener, New
    constructions of hypohamiltonian and hypotraceable graphs, J. Graph Theory 87 (2018)
    526-535.
- **What is known:** smallest planar hypohamiltonian graph has order between 23
  (Goedgebeur-Zamfirescu, as cited by Durias et al.) and 34 (Tsai). Orders 34 and all
  n >= 36 exist; 35 is open (Tsai's closing question for 35, 36, 39; Durias et al. settle 36
  and 39). Durias et al. conjecture 34 is the smallest. Their only exhaustive search: plantri
  pentagulations around Tsai's five-4-gon configuration with all its attaching vertices of
  degree 4, at 28 and 31 vertices, which returned only Wiener's graph. Almost
  hypohamiltonian planar graphs: orders 31 and n >= 33 exist (Durias et al., Cor. 2.24);
  32 is not covered. Heuristics in Durias et al. Section 4: a small example likely has only
  4-gons and 5-gons, an odd number f4 of 4-gons forming one configuration, and
  f4 = n - 2 (mod 3) (their text prints v - 1; the table and Euler's formula
  2 f4 + 3 f5 = 2n - 4 give n - 2). For n = 35 this leaves f4 in {3, 9, 15}, and f4 = 3 is
  ruled out (their Section 4.1).
- **Verdict:** open. This problem adds exhaustive searches in the heuristic class
  (computational evidence, not a proof of non-existence) and a reproduction of the known
  34- and 31-vertex graphs.

## Target screen

- **Why this target:** 35 is the last open order for planar hypohamiltonian graphs from 34
  up, and a 35-vertex example would also give a planar hypotraceable graph on 131 vertices,
  the one order missing from 130 up. 32 is the one open order for planar almost
  hypohamiltonian graphs from 31 up.
- **Best known and the gap:** 34 and n >= 36 exist; 35 unknown. Almost: 31 and n >= 33
  exist; 32 unknown. No exhaustive search at 35 or 32 has been published.
- **What would count:** a graph (full answer, checked by verify.py); or a precisely scoped
  exhaustive negative search, e.g. "no example whose faces are 4- and 5-gons with the
  4-gons forming one disk of a given kind".
- **First attack:** generate, without plantri (not reachable from the lab machine), every
  4/5-face plane graph whose 4-gons form one disk patch: list the patches, keep those that
  block a Hamiltonian cycle by Grinberg's theorem, and fill the rest of the sphere with
  pentagons in every way.

## Plan

Search space: plane graphs G on n vertices, all faces 4-gons and 5-gons, f4 4-gons forming
one disk-shaped patch H (the core; interior vertices of H of degree >= 3), the rest 5-gons;
minimum degree 3 and 3-connected. `gen/patches.py` lists the cores up to plane isomorphism;
`gen/gfilter.py` keeps cores that force any Hamiltonian cycle to put a number of 4-gons
inside that Grinberg's theorem forbids; `gen/fill.c` generates every pentagon filling of the
outside of each kept core and tests each completed graph. Controls: at 31 and 34 vertices
with five 4-gons (all 31 cores, no filter) the search must return Wiener's and Tsai's
graphs. verify.py re-checks the recorded graphs (planar map, face sizes, 3-connectivity,
non-Hamiltonicity and the G - v cycles) with separate, plain exhaustive code; it cannot
re-check that a search was exhaustive, which rests on the search code and its controls.
