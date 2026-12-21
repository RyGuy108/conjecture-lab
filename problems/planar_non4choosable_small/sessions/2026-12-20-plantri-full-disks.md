# Session: plantri-full-disks (2026-12-20)

Problem: [Smallest planar graph that is not 4-choosable (beat Mirzakhani's 63)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** In the palette model of the apex scheme, is there a forcing disk with at most 16
  vertices whose boundary is a cycle and whose inner faces are all triangles (a near-triangulated
  disk), with no restriction on how interior vertices are joined?
- **Hypotheses:** Palette {0,1,2,3}; each boundary vertex v forbids one colour f(v); interior
  vertices take the whole palette; the disk Q plus the apex z is a triangulation of the sphere.
  A minimal gadget has no boundary vertex of degree <= 2 and no interior vertex of degree <= 3 in
  Q (such a vertex can be coloured last and deleted, leaving a smaller near-triangulated disk), so
  Q + z has minimum degree 4 unless deg z = 3; deg z = 3 never gives a gadget (see Outcome).
- **Why it matters:** RESULT.md shows that beating 63 inside the apex scheme needs a gadget with at
  most 16 vertices. Session 1 settled only the polygon-with-hubs family and sampled the rest.
- **First experiment:** plantri -m4 N for N = 5..17 (every sphere triangulation with minimum
  degree 4), every vertex as apex, exact gadget test (gadget_search/tri_gadget.c); positive
  control on Mirzakhani's block plus apex (N = 18).
- **Falsified if:** the control fails, or a gadget turns up (then verify it and build the graph).
- **Stop when:** N = 17 is done, or about 2 core-hours.
- **Changed since earlier attempts:** session 1 had no plantri and searched one narrow family plus
  a non-canonical sample. plantri 4.5 is now built (public mirror), so the enumeration is complete
  and canonical.

## Outcome

No gadget. Every vertex of every sphere triangulation with minimum degree 4 on 6 to 17 vertices
(plantri 4.5 -m4; 357,504 graphs and 6,077,568 disks at 17 vertices) was tested as an apex; none
gives a forcing disk. With the degree reduction and the length-3 argument in RESULT.md (item 3)
this rules out every near-triangulated forcing disk with at most 16 vertices in the palette model,
so the apex scheme with near-triangulated palette-model blocks cannot go below 63.
Reproduce: `cd gadget_search && PLANTRI=/path/to/plantri sh run_plantri.sh 17`.
Controls: `uv run pytest problems/planar_non4choosable_small` (block plus apex found, octahedron
not); `plantri -m4 18 r/30 | ./tri_gadget 12` re-found the block (isomorphic) in part 9.
The first search routine (dfs) stalled on two parts with 14-vertex boundaries; the clause-driven
routine (dpll) finished them. plantri came from the public GitHub mirror mishun/plantri; McKay's
site and deb.debian.org are not reachable from the lab machine, and Ubuntu has no package.

## Next question

Do lists outside the palette model help: is there a near-triangulated disk with at most 16
vertices, boundary 3-lists and interior 4-lists from any colours, that has no colouring?
