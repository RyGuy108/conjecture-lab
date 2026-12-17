# Result: Ramsey number of the Petersen graph: lower bound R(P,P) >= 23?

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Reproduction only: R(P,P) >= 22.** The red/blue colouring of K_21 given by the Sachs graph S
of order 21 and its complement (McCarthy, arXiv:2612.06228) has no monochromatic Petersen
subgraph; result.json holds it and verify.py re-checks it. This is McCarthy's published bound
(also rechecked on 2026-12-08 by the cert-machine project on GitHub), not a new result.
**No colouring of K_22 without a monochromatic Petersen subgraph was found** in the families
listed under Dead ends, so R(P,P) >= 23 stays open.

Side observations (computational, from the C tools): every one of the 210 single-edge recolourings
of S creates a monochromatic Petersen subgraph (105 red, 105 blue), and S has no one-vertex
extension to K_22. Consequence worth testing next: if S were the only Petersen-free colouring
of K_21 up to isomorphism and colour swap, then R(P,P) = 22 exactly, since every 21 vertices of a
Petersen-free K_22 colouring would carry a copy of S. We did not establish uniqueness.

## How it was checked

- `python3 problems/petersen_ramsey_lower/verify.py` (exit 0, under 1 s): checks that result.json
  is a symmetric 0/1 matrix with zero diagonal and `lower_bound = n + 1`, then searches the red
  graph and the blue graph for a Petersen subgraph by enumerating outer 5-cycles
  a0..a4 (a0 smallest, a1 < a4, which loses no copy because rotations and the reflection of the
  labels are automorphisms of P) and then the inner pentagram b_i ~ a_i, b_i ~ b_{i+2}. Pure
  Python sets and integers.
- Controls: 4 good (S; S with colours swapped; Si's K_{9,9,2} colouring of K_20; two disjoint K_9
  on 18 vertices) and 11 bad (S with one non-edge flipped to red and with one edge flipped to blue,
  each creating a Petersen copy; K_{9,9,3} on 21 vertices, which Si notes contains P; red K_10
  inside K_21; S plus a vertex joined in red to everything; claimed bound 23 for 21 vertices; float
  bound; asymmetric matrix; nonzero diagonal; 20 rows for n = 21; n as a string).
- test_problem.py also checks verify.find_petersen against networkx subgraph monomorphism on 60
  random graphs with 10..12 vertices, and the C checker (c/check.c) against result.json and a bad
  control. Outside the repo the C checker and verify.find_petersen agreed on 400 random graphs with
  10..22 vertices (630 of 800 colour classes contained P), and c/check.c counts 10! embeddings in
  K_10 as it should.
- `python3 problems/petersen_ramsey_lower/search.py build --out PATH` rebuilds result.json exactly
  from McCarthy's description.
- Tools for the screens below: gcc 13.3.0 (-O2), python-sat 1.9.dev27 (CaDiCaL 1.5.3 via
  `Cadical153`), networkx graph atlas. One core of a shared 4-core machine.

## Review

None yet.

## Dead ends

All searches below are on K_22 unless stated. "UNSAT" from the lazy SAT loop is computational
evidence only (each added clause blocks a real monochromatic Petersen copy, so UNSAT means no
colouring of that kind exists, but no proof certificate was produced or checked).

- **One-vertex extension of S** (`search.py extend`): the colours of the edges from a new vertex
  must avoid 775 red and 775 blue triples (images of the three neighbours of a deleted vertex
  in copies of P minus a vertex in S and in its complement). UNSAT (pysat CaDiCaL, 21 variables,
  1550 clauses).
- **Blow-ups of quotient graphs** (`search.py quotient K THRESH`, c/quot.c): every graph Q on
  k <= 7 vertices (networkx atlas), every choice of each part being a red clique or a red
  independent set, and every part size 1..9 (a part of size 10 is a monochromatic K_10). Petersen
  containment in a blow-up is decided exactly from the set of minimal "load vectors" (how many
  Petersen vertices each part receives under maps of P into Q that respect the part types).
  Maximum Petersen-free order: at most 20 for k <= 4, 21 for k = 5 (only from Q = C_5 with parts
  K_5, I_5, I_5, K_5 and a single vertex, which is S itself), 21 for k = 6 (24 type patterns) and 21 for k = 7 (20 type patterns, symmetry
  reduced to 39632 (Q, type) pairs; 31 CPU-minutes); never 22. The k <= 5 run rediscovered S, which
  serves as a control of the screen. The k = 6, 7 optima at 21 are S with a part split up.
- **Circulant colourings** (c/circ.c): all 2^floor(n/2) circulant colourings of K_n for
  17 <= n <= 30. Petersen-free ones exist only at n = 18 (red 2K_9 or its complement), none for
  19 <= n <= 30. Circulants are far from the bound.
- **Colourings invariant under a cyclic permutation** (`search.py lazysat`): every cycle type
  of a permutation of 22 points with at most two fixed points and at most 121 edge orbits (512
  types; this includes Cayley colourings of Z_22 and D_11 via type 11,11). Lazy SAT over orbit
  variables, 30 s per type, then 120 s for those still open: 485 UNSAT (482 of the 492 types with at
  most 70 orbits, plus 3 larger ones), 27 undecided (10 with 61..69 orbits, 17 with 71..121
  orbits, including the involutions 2^11 and 2^10 1^2). No Petersen-free colouring found. Per-type
  outcomes: cyclic_lazysat.txt. Control: the same loop on K_21 (315 cycle types with at most 40
  orbits, 10 s each) found colourings for 15 types, and all 15 are isomorphic to S or its
  complement (networkx isomorphism test); none of them has a one-vertex extension.
- **Unrestricted lazy SAT** (no symmetry): on K_21 it did not find any Petersen-free colouring in
  about 300 s (over 7200 rounds, 280k blocking clauses), although S exists, so this route is too weak and was
  not run on K_22.
- **Tabu search** over edge flips minimising the number of monochromatic Petersen embeddings
  (scratch program, not in the repo), started from S plus a random 22nd vertex: about 5.9 million
  embeddings at the start and roughly one move per second, so it was stopped after a few dozen
  moves; not a meaningful search.
