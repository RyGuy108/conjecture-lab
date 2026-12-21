# Result: Smallest planar graph that is not 4-choosable (beat Mirzakhani's 63)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No graph below 63 vertices was found; the record 27 <= N <= 63 stands. Three things are
recorded:

1. **Reproduction (exact).** Mirzakhani's 63-vertex planar graph with its 4-list assignment,
   rebuilt from scratch in `result.json` (63 vertices, 183 edges, a sphere triangulation), with
   an independent checker. Apex 0 has list {1,2,3,4}; for each apex colour c the 17-vertex block
   `scenario_blocks[c]` has no list colouring once the apex's neighbours lose c.
2. **Negative result in one family (computational, exhaustive).** In Mirzakhani's apex scheme
   (four forcing disks round the apex, consecutive disks sharing at most one edge of the apex's
   link, n >= 1 + sum of disk sizes - 6), beating 63 needs a forcing disk ("gadget") with at
   most 16 vertices. No gadget with at most 16 vertices exists among polygon dissections with
   one hub (a vertex joined to every corner) in each face of size >= 4, boundary lists = the
   4-colour palette minus one colour, hub lists = the whole palette: all 2,143 such disks up to
   symmetry (boundary sizes 4 to 15) were rejected. The same search at 17 vertices finds exactly
   one gadget, Mirzakhani's block (boundary 12-cycle, a central hub in a square, four side hubs).
3. **Negative result for all near-triangulated disks (computational, exhaustive; 2026-12-20).**
   No forcing disk with at most 16 vertices exists among disks whose boundary is a cycle (every
   boundary vertex adjacent to the apex) and whose inner faces are all triangles, in the same
   palette model (boundary lists = palette minus one colour, interior lists = the whole palette),
   with no restriction on how interior vertices are joined. This contains the family of item 2.
   Every such disk Q is G - z for a sphere triangulation G = Q + z; a smallest gadget has no
   boundary vertex of degree <= 2 and no interior vertex of degree <= 3 in Q (that vertex can be
   coloured last and deleted, leaving a smaller near-triangulated disk), so G has minimum degree
   >= 4 apart from z. A boundary of length 3 never works: Q has a 4-colouring (four colour
   theorem), it gives the boundary triangle three distinct colours, and some permutation of the palette (Hall's theorem, lists of
   size 3 on 3 vertices) moves all three off their forbidden colours. So it suffices to test every
   vertex of every triangulation with minimum degree 4 on at most 17 vertices (plantri -m4):
   6 to 15 vertices: 1 + 1 + 2 + 5 + 12 + 34 + 130 + 525 + 2,472 + 12,400 graphs; 16 vertices:
   65,619 graphs (1,049,904 disks); 17 vertices: 357,504 graphs (6,077,568 disks). None is a gadget.
   Positive controls: the same program finds Mirzakhani's block when given it, with its
   forbidding pattern up to symmetry, and finds the same block (checked isomorphic) among
   plantri's 18-vertex triangulations when only apexes of degree 12 are tested (that run was
   stopped after 10 of its 30 parts, once the block was found).

The block (local labels, `search.py`): boundary 12-cycle 0..11, central hub 12 joined to
0, 3, 6, 9; side hubs 13..16 in the quadrilaterals (0,1,2,3), (3,4,5,6), (6,7,8,9), (9,10,11,0).
With palette {a,b,c,d} indexed 0..3, boundary vertex i forbids colour f(i) for
f = 0 2 3 1 3 0 2 0 1 3 1 2. This forbidding pattern is the only one up to permuting the
palette (all 24 solutions found by `gadget_search/gadget2all.c`).

## How it was checked

- `uv run python problems/planar_non4choosable_small/verify.py` (exit 0, under 1 s). It checks
  that every list has 4 distinct integers; that the faces form a triangulation of the sphere
  (each directed edge in exactly one face and its reverse in another, the faces round every
  vertex form one cycle, V - E + F = 2), so the graph is planar; and, for each apex colour c,
  that the block has no proper list colouring with c removed from the apex's neighbours, by
  exhaustive backtracking. It shares no code with search.py.
- Controls in `controls/verify/`: the recorded graph and a relabelled copy (good); a list
  changed, a 3-list, a non-integer colour, a face missing, a face flipped, a block truncated, a
  block containing the apex, a scenario missing (bad, all rejected).
- `uv run python problems/planar_non4choosable_small/search.py` rebuilds result.json byte for
  byte.
- Family search: `cd gadget_search && sh run_family1.sh` (dissect.py enumerates the disks up
  to dihedral symmetry, dropping disks with a boundary vertex of degree 2, which can always be
  coloured last; gadget.c enumerates the boundary colourings of each disk that extend to the
  hubs and searches for a forbidding pattern f hit by all of them, with palette symmetry
  breaking and a counting bound). Counts by boundary size m, all rejected: m = 4: 1, 5: 1,
  6: 2, 7: 3, 8: 8, 9: 18, 10: 57, 11: 173, 12: 603, 13: 1004, 14: 272, 15: 1, 16: 0
  (2,143 in all; about 2 CPU-hours, most of it m = 13 and 14). `sh run_family1.sh 17` finds
  Mirzakhani's block at m = 12, a positive control.

- Full disk search (session `sessions/2026-12-20-plantri-full-disks.md`):
  `cd gadget_search && PLANTRI=/path/to/plantri sh run_plantri.sh 17` (plantri 4.5, built with
  `gcc -O3 -o plantri plantri.c` from the public mirror github.com/mishun/plantri, commit
  09745ae; its counts 233, 1249 and 7595 for 10 to 12 vertices match the published ones).
  `tri_gadget.c` enumerates all proper 4-colourings of Q (one per palette orbit), then searches
  the forbidding pattern f lazily: it solves the hitting-set problem on a few colouring orbits,
  tests the f it finds against every colouring (f misses a palette image of a colouring exactly
  when some permutation sends each colour class off the colours f gives it), adds the orbit of a
  missed colouring and repeats. Two exact hitting-set routines are in the file: `dfs()` (vertex by
  vertex with a counting bound; used for N <= 16 and for 58 of the 60 parts at N = 17) and
  `dpll()` (clause-driven with unit propagation, the default; used for parts 13 and 27 at N = 17,
  where dfs() stalled on disks with 14 boundary vertices). Both give the same answers on N <= 16
  (N = 16 was run with each: 65,619 graphs, no gadget) and on the controls. Run time: about 8 core-minutes up to N = 16, about 1.5 core-hours for
  N = 17 (60 parts, `plantri -m4 17 r/60`). `test_problem.py::test_tri_gadget_controls` runs the positive
  control (Mirzakhani's block plus apex, written by `faces2planarcode.py`) and a negative one
  (octahedron) without plantri.

## Review

None yet; `partial` needs no receipt.

## Dead ends

- The family above is narrow: interior vertices are only the hubs, one per face, so no two
  interior vertices are adjacent. Wider disks (a small triangulated patch inside a face) were
  sampled with a local variant of `gadget_search/compose.py` ( fillings from the sphere
  triangulations of `trigen.py`, which reproduces the counts 1, 2, 5, 14, 50, 233, 1249, 7595
  for 4 to 12 vertices): 28,050 candidate disks with a 6-vertex boundary and at most 16 vertices,
  none a gadget (`gadget2.c`). That enumeration was cut off by a time limit and its
  deduplication is not canonical, so it is a sample, not a proof. Larger boundaries not run.
- CP-SAT counterexample-guided search for list assignments on general disks (OR-Tools 9.15):
  too slow, timed out at 300 s without re-finding the known 17-vertex block. Not committed.
- Not tried: schemes other than the apex construction (for example graphs where no vertex sees
  all four blocks), gadgets where two apex colours share one disk, and lists outside the palette
  model (boundary 3-lists and interior 4-lists drawn from more than four colours). The full
  near-triangulated disk enumeration with up to 16 vertices was done on 2026-12-20 (Outcome,
  item 3): no gadget.
