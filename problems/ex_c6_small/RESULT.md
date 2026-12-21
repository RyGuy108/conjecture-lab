# Result: Turán numbers ex(n, C6) for n = 38..41: beat the known lower bounds

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproduction, not new: C6-free graphs with 95, 98, 101, 105 and 108 edges on 37, 38, 39, 40
and 41 vertices (result.json), matching the Afzaly-McKay values (exact at n = 37, best known
lower bounds at n = 38..41). No graph beating any of the four lower bounds was found in about
5 CPU-hours of local search (see Dead ends). The target question stays open.

## How it was checked

- `uv run python problems/ex_c6_small/verify.py` re-checks every graph in result.json: simple,
  vertices in range, exact edge count, and no 6-cycle by a brute-force search for a path of
  length 5 between the ends of each edge. Exit 0. It accepts the two good controls (two K5
  sharing a vertex, ex(9, C6) = 20; the 41-vertex witness) and rejects the eight bad ones
  (wrong count, a 109th edge that makes a C6, repeated edge, vertex out of range, loop, float
  n, truncated JSON, the hexagon itself).
- The 41-vertex graph was also checked with networkx 3.7 `simple_cycles(G, length_bound=6)`
  (no cycle of length 6) during the session; that check is not part of the repo.
- `test_problem.py` checks that search.py's own C6 test agrees on small cases and that the
  vertex re-insertion search (`c6_lns.c`) reaches the exact values ex(n, C6) = 20, 30, 37, 48
  at n = 9, 13, 16, 20 in 5 seconds each.
- The witnesses came from these runs (gcc -O3, one core each, 4-core cloud machine shared by
  up to 8 processes, 2026-12-18):
  - n = 37 (95) and n = 38 (98): `c6_anneal.c` at n = 37 with cyclic cooling (period 3e8
    moves, T0 = 2, penalty 1.5 per 6-cycle); the 98-edge 38-vertex graph is the best
    one-vertex extension of a 94-edge 37-vertex graph (4 new edges), found within a few minutes.
  - n = 39 (101): one-vertex extension (3 new edges) of a 98-edge 38-vertex graph found by
    `c6_anneal.c` at n = 38.
  - n = 40 (105): one-vertex extension (4 new edges) of a 101-edge 39-vertex graph, `c6_anneal.c`
    at n = 39, within a few minutes.
  - n = 41 (108): one-vertex extension (3 new edges) of a 105-edge 40-vertex graph, `c6_anneal.c`
    at n = 40, within a few minutes.

## Review

None yet (status open).

## Dead ends

All on 2026-12-18, one core per process on a 4-core machine (often 6 to 8 processes at once),
about 5 CPU-hours in total. "Best" is the most edges in a C6-free graph the run found.

- Plain simulated annealing (`c6_anneal.c`, no extension, linear cooling, T0 = 2, penalty
  1.5): reaches the exact values at n = 20, 25, 30, 35, 37 in 60 s each (n = 33 gave 83, one
  short of 84). At n = 38..41, 2e9 moves (about 4 min): best 98, 97, 101, 104. Longer runs
  (2e10 moves planned, stopped after 20 to 30 min, still at high temperature) gave nothing better.
- Annealing with cyclic cooling and exact one-vertex extension, started from scratch:
  n = 37 (about 40 min; best 95, best extension to 38 vertices 98), n = 38 (about 70 min; best
  98, extension 101), n = 39 (about 75 min; best 101, extension 105), n = 40 (about 70 min;
  best 105, extension 108). Every run reached the known values within minutes and never passed
  them.
- Iterated vertex re-insertion (`c6_lns.c`, kick probability 0.05, max drop 3) from scratch:
  n = 40 best 104 and n = 41 best 100 after 4 min (weaker than annealing from scratch).
  Started from the recorded 105-edge (n = 40, about 30 min in two runs) and 108-edge (n = 41,
  30 min) graphs with kick probability 0.02 and max drop 2: no improvement.
- Graphs invariant under a cyclic permutation of order m (vertices split into floor(n/m)
  m-cycles plus fixed points; annealing on edge orbits, T0 = 2 sqrt(m), 3 seeds x 120 s each):
  n = 40: m = 2 best 104, m = 4 best 102, m = 5, 8, 10 best 100, m = 20 best 90;
  n = 41: m = 2 best 108, m = 4 best 108, m = 5 best 105, m = 8 best 104, m = 10, 20 best 100;
  n = 39: m = 3 best 96, m = 13 best 78; n = 38: m = 2 best 98, m = 19 best 57.
  With m = 1, 2, 4 the searches reach the known values; larger m falls further short.
- Not tried: exhaustive or SAT search, two-vertex extensions done exactly, structured
  constructions from the K4 and K5 blocks that make up the graphs found (in the 37- and
  38-vertex graphs, all edges but at most one lie in a triangle), the Afzaly-McKay graph files themselves
  (not downloadable from this machine).
- 2026-12-20, tabu search at a fixed edge count (`c6_tabu.c`: keep exactly E edges, delete an
  edge on a 6-cycle and add the non-edge closing the fewest 6-cycles in G - e, exact counts of
  length-5 paths, tenure 10, 1,000 candidates per move). Control: from random starts it
  reaches ex(20) = 48; short first runs from random starts at n = 30 and 37 stopped at 72 and
  90 edges (below the known values), so it is weaker than annealing from scratch. At the targets, one core, 10 minutes each from the recorded graphs plus greedy edges:
  n = 38 with 99 edges, n = 39 with 102 and n = 40 with 106 never got below 2 six-cycles;
  n = 41 with 109 never below 4 (about 90,000 to 130,000 moves each).
- Not run (planned, stopped by the machine restart): SAT large-neighbourhood search freeing
  all pairs at 3 or 4 vertices with lazy 6-cycle cuts.
