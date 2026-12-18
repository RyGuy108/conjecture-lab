# Result: Smallest planar graph that is not 4-choosable (beat Mirzakhani's 63)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No graph below 63 vertices was found; the record 27 <= N <= 63 stands. Two things are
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
  all four blocks), gadgets where two apex colours share one disk, and a full enumeration of
  near-triangulated disks with up to 16 vertices. plantri (not available on this machine)
  would make that enumeration practical.
