# Site animals on the rhombille and kisrhombille node graphs (OEIS A378416, A379178)

- **Field:** math (lattice statistics / enumerative combinatorics)
- **Source:** OEIS A378416 and A379178 (Johann Peters, Nov 25 and Dec 17 2024), both with
  keyword `more`; the entries note that a transfer-matrix method "may give more terms".
- **Added:** 2026-12-17

## Statement

Let G_dice be the node graph of the rhombille tiling (its nodes are the vertices of the
tiling; this is the dice lattice: the vertices of a unit triangular lattice, of degree 6,
together with the centres of all its triangles, of degree 3, each centre joined to the three
corners of its triangle). Let G_kis be the node graph of the kisrhombille tiling: the
vertices of a unit triangular lattice (degree 12), the midpoints of its edges (degree 4) and
the centres of its triangles (degree 6); a vertex is joined to the midpoints of its six
incident edges and to the centres of its six incident triangles, and each midpoint is joined
to the centres of the two triangles that share its edge.

A **fixed site animal** with n nodes is a finite set S of n nodes that induces a connected
subgraph. Two animals are the same if one is a translate of the other by a translation that
maps the tiling to itself (the triangular lattice translations). Let a(n) be the number of
fixed site animals with n nodes: A378416(n) for G_dice and A379178(n) for G_kis.

**Target:** compute A378416(n) for n = 17..20 and A379178(n) for n = 14..16, the first terms
beyond the published ones (16 and 13 terms respectively).

## Literature check

- **Searches:**
  - 2026-12-17, OEIS pages A378416, A379178 and their b-files (via WebFetch): data end at
    a(16) = 1434319849 and a(13) = 6248109573; no "Extended by" line; keyword `more`.
  - 2026-12-17, web search `"rhombille" OR "kisrhombille" site animals enumeration 2026 Zenodo
    OR github OR arXiv`: nothing relevant.
  - 2026-12-17, GitHub `search/repositories` for `rhombille`, `kisrhombille`,
    `polyforms dice lattice`: only drawing tools and an unrelated Zenodo-paper repo on
    coordination sequences of the kisrhombille tiling (mathesis-papers/10.5281-zenodo.24673308-...).
  - 2026-12-17, agent trackers: elder-plinius/V3R1T4S and daniel-munro/leaps-in-bounds have
    no entry for these sequences (checked by a helper session; V3R1T4S lists only plain
    lattice animals in d >= 4 and SAWs on cubic lattices).
  - 2026-12-17 (literature recheck, prompted by a second independent check): OEIS A343398
    and A344213 opened. They count the same node sets up to rotation and reflection (as
    "generalized polyforms" on the dual tilings: the trihexagonal tiling is dual to the
    rhombille, the truncated trihexagonal tiling to the kisrhombille). The first search
    missed them because they are indexed under the dual tilings.
- **Sources:**
  - P. Kagey, OEIS A343398, "Number of generalized polyforms on the trihexagonal tiling
    with n cells", https://oeis.org/A343398 (opened 2026-12-17): free, holes allowed,
    a(0..20); a(12)-a(15) by John Mason (Mar 2022), a(16)-a(20) by Bert Dobbelaere
    (Jun 2025).
  - P. Kagey, OEIS A344213, "Number of generalized polyforms on the truncated trihexagonal
    tiling with n cells", https://oeis.org/A344213 (opened 2026-12-17): free, holes allowed,
    a(0..16); a(10)-a(16) by Bert Dobbelaere (Jun 2025).
  - J. Peters, OEIS A378416, "Number of fixed site animals with n nodes on the nodes of the
    rhombille tiling", https://oeis.org/A378416 (opened 2026-12-17).
  - J. Peters, OEIS A379178, "Number of fixed site animals with n nodes on the nodes of the
    kisrhombille tiling", https://oeis.org/A379178 (opened 2026-12-17).
  - D. H. Redelmeier, "Counting polyominoes: yet another attack", Discrete Math. 36 (1981)
    191-203 (method; cited from the OEIS entries, not opened).
- **What is known:** a(1..16) for A378416 and a(1..13) for A379178, by Peters with a
  generalization of Redelmeier's algorithm. The free counts of the same animals are known
  to n = 20 (A343398) and n = 16 (A344213). By Burnside's lemma over the tiling's symmetry
  group, fixed(n) = 12 free(n) minus the counts of animals with a non-trivial symmetry,
  and those symmetric counts are cheap (burnside.py, 28 s for all n). So the fixed counts
  to n = 20 and 16 were derivable from published data before this problem.
- **Verdict:** new to A378416 and A379178, but not a new enumeration. The terms added here
  were not in those OEIS entries; they follow from the published free counts, which
  burnside.py confirms for every n.

## Target screen

- **Why this target:** a finite, exactly defined table extension in lattice statistics that
  a 4-core CPU can reach in hours; untouched since 2024 and not on any agent target list.
- **Best known and the gap:** 16 and 13 published terms; every further term is open.
- **What would count:** any new term confirmed by two independent implementations that both
  reproduce every published term.
- **First attack:** Redelmeier's algorithm on the periodic graph, split across processes,
  plus a second program written separately with a different node construction and a
  different root rule.

## Plan

Program A (program_a_redelmeier.c): Redelmeier on a periodic incidence table over the
triangular lattice, root = minimum cell in lattice order (y, x, type); also run on the
reflected lattice (`SWAP=1`), which changes the root order and search tree.
Program B (program_b_geometric.c): written separately; nodes from Euclidean coordinates
(a/12, b*sqrt(3)/12), adjacency by integer squared distance and node kind, root = maximum
node in Euclidean order (y, x). verify.py recounts small terms by a third method
(canonical-form breadth-first growth in Python) and checks that the recorded programs agree.
