# Result: Small Folkman numbers for arrowing K2 and K3

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproductions only; no table entry of arXiv:2605.16542 was tightened.

- **Fv(3,3;C4) ≤ 63 reproduced.** `result.json` is the paper's graph G8 (vertices
  F_8^2 minus 0, (x1,y1) ~ (x2,y2) iff x1 y2 + x2 y1 = 1 over GF(8) = GF(2)[x]/(x^3+x+1)):
  63 vertices, 84 triangles, C4-free, and every 2-colouring of its vertices has a
  monochromatic triangle. Checked exhaustively by verify.py.
- **Fv(3,3;J4) ≤ 45 reproduced by an independent search.**
  `controls/verify/good/j4_45_z15_three_blocks.json` is a J4-free graph on 45 vertices
  (60 triangles, each vertex in exactly 4 of them, so the graph is 8-regular and locally
  linear), invariant under Z_15 acting on three blocks of 15. It was found by this repo's orbit
  search, not copied from the paper. It matches the paper's bound (HoG 51236, found there with
  blocks [15,15,15]) but was not compared with that graph for isomorphism. Checked
  exhaustively by verify.py.

## How it was checked

- `uv run python problems/small_folkman_numbers/verify.py` (the recorded G8), and the same with
  each control path. verify.py reads an edge list and checks forbidden-freeness by brute force
  over all 4-sets of vertices (C4: the three 4-cycles on the set; J4: at most 4 of the 6 pairs
  are edges). It lists all triangles by brute force and decides vertex arrowing by exhaustive
  depth-first search over 2-colourings with forced moves. Vertex 0 is fixed to colour 0 by
  colour symmetry, and a vertex is forced only when the other two vertices of a triangle
  through it share a colour. No SAT solver is used, so arrowing is proved by exhaustion, not
  only evidenced. It uses integers only and does not import search.py. Times: G8 about 5 s
  (806,555 nodes), the 45-vertex J4 graph under 1 s (28,619 nodes).
- Controls. Good: G8 as a C4 witness, G8 as a J4 witness, the 45-vertex J4 graph. Bad: G8
  minus a vertex (2-colourable, as the paper says of every vertex-deleted subgraph), G8 plus
  one edge (contains C4, and J4 in the J4 version), G8 with its last 3 edges dropped
  (2-colourable), a claim string with the wrong n, a float vertex, an out-of-range vertex, a
  repeated edge, and three colours.
- `uv run pytest problems/small_folkman_numbers`: verify.py on the record and on all controls;
  the G8 construction in search.py reproduces `result.json` exactly; the SAT path agrees on G8
  and on G8 minus a vertex; search.py's forbidden-freeness test agrees with verify.py on small
  triple systems.
- Tools: Python 3.13.18; python-sat 1.9.dev25 (CaDiCaL 1.5.3) in search.py only.

## Search method (search.py)

Only triangles matter for →v (3,3), so search.py works with triple systems and takes G to be
the union of the triangles. G is J4-free iff adjacent vertices have at most one common
neighbour, and C4-free iff any two vertices do. Arrowing inside the search is decided by SAT,
which is only a heuristic there: every "2-colourable" model is checked against the triples,
and every hit is re-checked by verify.py.

- `circulant LO HI`: every union of one or two full Z_n-orbits {0,a,b}, plus optionally the
  short orbit {0,n/3,2n/3}.
- `poly`: random greedy maximal unions of Z_m-orbits on b blocks.
- `repair`: G8 minus k vertices, then random triples added with all their pairs at distance at
  least 4 (this keeps C4-freeness).
- `cegar`: SAT over orbit-choice variables with an exact encoding of forbidden-freeness,
  refined by one clause per 2-colouring found (plus random symmetric images of it). An outer
  UNSAT means "no union of these orbits arrows". It has no certificate, so it is computational
  evidence only.
- `clique --m M --b B --dmin D --dmax E`: exhaustive depth-first search over unions of
  Z_M-orbits on B blocks in which every vertex lies in D to E triples, kept forbidden-free at
  every step. Symmetry is broken by the classes of orbits under multipliers, block
  permutations and independent block shifts. Every complete union is tested for arrowing.

The 45-vertex J4 witness came from
`search.py clique --m 15 --b 3 --forbidden J4 --stop` (106 s, 240,302 nodes; the first
arrowing union found).

## Review

None yet.

## Dead ends

Every range below found **no** forbidden-free arrowing graph. "Exhausted" means the stated
search space finished; "timeout" means only part of it was searched. The SAT answers used
inside these searches carry no certificate, so these negatives are computational evidence.
Run logs were kept outside the repository and are not committed.

- **Circulant, C4-free, n = 30..62** (`circulant 30 62`): no union of one or two full orbits
  {0,a,b} of Z_n, with or without the short orbit, is C4-free for any of these n, so nothing
  was tested. (The paper already checked all vertex-transitive graphs up to order 47 for J4,
  which includes the C4-free circulants.)
- **Two blocks, Z_m × 2, `cegar` (outer SAT exhausted):** C4-free, m = 15..31 (n = 30..62): no
  union of orbits arrows. J4-free, m = 12..22 (n = 24..44): none.
- **One block (circulant), J4-free, n = 24..47, `cegar` (outer SAT exhausted):** none. Only
  the short orbit {0,n/3,2n/3} survives as J4-free on its own: a full orbit {0,a,b} of Z_n
  always brings the second triangle orbit {0, b-a, b} with it, so two triangles share an edge.
  This agrees with the paper's check of all vertex-transitive graphs up to order 47.
- **Three or more blocks, `cegar` (timeouts, not exhausted):** C4 Z_7 × 9 (n = 63), 400 s and
  600 s runs, with and without a minimum degree of 3 (the 600 s one stopped at 291 s); C4
  Z_21 × 3, 300 s and 120 s; C4 Z_20 × 3 part of a run; J4 Z_15 × 3 (n = 45), 500 s, with and
  without a minimum degree of 4. The colouring clauses are too weak; `clique` replaced this
  route.
- **`clique`, every vertex in exactly 4 triples:**
  - C4, Z_20 × 3 (n = 60): exhausted; no C4-free orbit union with all degrees 4 exists (15 s).
  - C4, Z_19 × 3 (n = 57): exhausted; none exists (10 s).
  - C4, Z_15 × 4 (n = 60): timeout 300 s, 52,982 nodes, no complete union reached.
  - C4, Z_12 × 5 (n = 60): timeout 300 s, 158,085 nodes, no complete union reached.
  - J4, Z_14 × 3 (n = 42): exhausted; 90,696 J4-free unions with all degrees 4, none arrows
    (38 s).
  - J4, Z_11 × 4 (n = 44): timeout 300 s, 1,463,160 nodes, no complete union reached.
  - J4, Z_10 × 4 (n = 40): timeout 300 s, 1,915,061 nodes, no complete union reached.
  - J4, Z_7 × 6 (n = 42): timeout 300 s, 503,402 complete unions tested, none arrows.
  - C4, Z_10 × 6 (n = 60): timeout 300 s, 60,108 nodes, no complete union reached.
- **`clique`, every vertex in 3 or 4 triples (all exhausted):** C4 Z_20 × 3 (n = 60): 3,800
  complete unions, none arrows; C4 Z_19 × 3 (n = 57): 2,952, none; C4 Z_21 × 3 (n = 63):
  20,640, none (so the Z_21 × 3 family does not even contain an alternative to G8); J4
  Z_14 × 3 (n = 42): 106,780, none; J4 Z_13 × 3 (n = 39): 42,860, none.
- **Random greedy polycirculants (`poly`):** C4 Z_20 × 3 (5 trials) and Z_9 × 7 (3 trials):
  the 2-cores of maximal unions have about 60 to 66 triples and are all 2-colourable. A smoke
  test only.
- **Repairs of G8 (`repair`):** deleting 1 to 5 vertices (30 trials each), no triple can be
  added while keeping C4-freeness (all remaining pairs are within distance 3), so these stay
  2-colourable (G8 minus one vertex already is). Deleting 6 or 8 vertices, at most 1 or 4
  triples could be added; none of the 30 trials each arrows.
