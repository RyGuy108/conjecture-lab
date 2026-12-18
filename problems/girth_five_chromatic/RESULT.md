# Result: First explicit upper bounds for the smallest 5-chromatic graphs of girth 6 and 7

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

n_6(5) <= 721,392 and n_7(5) <= 6,004,380, witnessed by the LPS Ramanujan graphs X^{41,113}
(Cayley graph of PSL(2,113), 42-regular, girth exactly 6) and X^{37,229} (Cayley graph of
PSL(2,229), 38-regular, girth exactly 7). Both have chromatic number at least 5 by the LPS
eigenvalue theorem (every eigenvalue other than p+1 lies in [-2 sqrt p, 2 sqrt p]; the graphs
are non-bipartite since (p/q) = 1) and Hoffman's bound chi >= 1 + (p+1)/(2 sqrt p), which is
4.28 for p = 41 and 4.12 for p = 37. These are the first numeric upper bounds for these two
cells that we found (Exoo-Goedgebeur 2019, Table 1, lists none), but they are a direct
evaluation of known theory, not a new method, and they are very far from the lower bounds
33 and 66. X^{61,113} (62-regular, girth 6, Hoffman 4.97) gives the same order for girth 6.

The chromatic bound is not checked by computer: it rests on the two cited theorems.
The repo checks the construction, its hypotheses, the order, the degree, the girth and the
integer form (p+1)^2 > 36p of the Hoffman inequality.

## How it was checked

- `python3 problems/girth_five_chromatic/verify.py` (well under a second): rebuilds the p+1
  generators from the four-squares solutions, checks the LPS hypotheses (p, q distinct primes
  1 mod 4, q > 2 sqrt p, (p/q) = 1), order q(q^2-1)/2, degree p+1, that the generators are
  distinct, non-identity and closed under inverses, girth >= g by a BFS ball from the identity
  deep enough to meet every shorter cycle (Cayley graphs are vertex-transitive), and
  (p+1)^2 > 36p. Integer arithmetic only. Controls: 2 good, 8 bad (wrong order, girth claimed
  too high, small q with girth 3, Hoffman too weak at p = 29, bipartite case (41/109) = -1,
  p = 3 mod 4, float, truncated record).
- `python3 problems/girth_five_chromatic/search.py full 41 113` (52 s) and
  `... full 37 229` (7.5 min, about 2 GB): BFS over the whole graph; both connected with
  721,392 and 6,004,380 vertices, exact girth 6 and 7.
- `search.py scan 6 120 300` (5 min): smallest order with girth >= 6 over primes 37 <= p <= 120
  and q <= 300 is 721,392 at q = 113 (p = 41 and p = 61); next is 1,285,608 (p = 37, q = 137).
  An earlier scan with a separate script (p <= 149) gave the same girth-6 answer and
  first reached girth 7 at q = 229 (p = 37).
- Spectral sanity check of the construction (scipy eigsh, floating point, not part of the
  record): X^{41,37} has lambda_2 = 12.275, lambda_min = -12.461, 2 sqrt 41 = 12.806;
  X^{37,41} has 11.471, -11.776 vs 12.166; X^{61,13} has 11.375, -13.976 vs 15.620. So the
  generator set built here does give Ramanujan, non-bipartite graphs as LPS state.
- Tests: `python3 -m pytest problems/girth_five_chromatic` compares the girth check with
  networkx on five small LPS graphs and runs the controls.
- Tools: Python 3.13, networkx 3.x, on the cloud machine (4 cores, 15 GB).

## Review

None yet. Status is `partial`, which needs no receipt.

## Dead ends

Done in the same session (2026-12-18), on this machine, for the neighbouring cells; recorded as
computational evidence only (no certificates):

- n_5(5) <= 79 (record 80, Royle's 8-regular Cayley graph): the 80-vertex graph is
  vertex-critical (each G - v is 4-colourable, found by CaDiCaL in 0.1 s; 4-colourability of G
  refuted by CaDiCaL in 504 s, no proof kept), so no 79-vertex subgraph works. Adding
  girth-5-preserving edges after deleting a vertex: all 4-colourable (10 tries). A semiregular
  (LCF) sampler on types 13x6, 26x3, 11x7, 19x4, 7x11, 6x13 with a girth-5 filter and
  4-core/DSATUR screen produced 139 distinct DSATUR-hard graphs on 78 vertices or fewer: all
  4-colourable by CaDiCaL. Circulants and abelian Cayley graphs are useless here (girth <= 4
  at degree >= 4).
- n_7(4) <= 170 (record 171, LCF(9,19)): the sampler did not reproduce the 171 graph (it
  reached 399 of the 418 edges on type 19x9). Types 17x10, 34x5, 24x7, 21x8, 28x6, 13x13,
  10x17, 85x2 with girth >= 7: 5,355 distinct DSATUR-hard graphs, all 3-colourable. Deleting a
  vertex of the 171 graph leaves no room for a girth-7-preserving edge.
- n_6(5), small witnesses: types 48x8, 60x6, 40x10, 56x8, 64x7, 45x10, 36x12, 50x9 (384 to 450
  vertices, girth >= 6, up to about 1,950 edges): 2,284 distinct hard graphs, all 4-colourable;
  192 to 240 vertices: all easily 4-colourable. The sampler is in
  conjecture-lab-scouting/kg-girth-tools on the lab's shared drive (not in this repo).
- LPS with p < 37 cannot work: Hoffman gives chi >= 1 + (p+1)/(2 sqrt p) <= 4 for p <= 29.
