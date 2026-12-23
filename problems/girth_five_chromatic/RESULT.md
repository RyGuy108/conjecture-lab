# Result: Upper bounds for the smallest 5-chromatic graphs of girth 6 and 7 from LPS Ramanujan graphs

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

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: 78ab5cb43e4c464701bc0bb4132a22dbff047638
(this folder is the same on main at c75a3d3). Written by another account; the author's model is not
recorded in this folder. No receipt: the status stays `partial`.

Who did what. A helper session of the same model re-ran the repository's checks, wrote the separate
checker in `docs/review-d/` and drafted findings. The lead reviewer re-derived every lemma below by
hand, ran short programs of their own (not in the repository), fed the verify script near misses of
their own, opened the sources marked "read by the reviewer", and decided the verdict. Runs are marked
"helper" or "reviewer".

**Verdict: HOLDS WITH CORRECTIONS.** n_6(5) <= 721,392 and n_7(5) <= 6,004,380 hold, given one cited
theorem (LPS Theorem 4.1). The correction: they are not the "first" explicit bounds.

Re-derived (reviewer).
- From chromatic number >= 5 to n_g(5): delete vertices one at a time; some induced subgraph is
  exactly 5-chromatic and its girth is at least that of the graph.
- Hoffman's ratio bound, regular case, proved from the Rayleigh quotient with f = 1_S - (a/n)1:
  f'Af = -k a^2/n, |f|^2 = a - a^2/n, so a/n <= -m/(k - m) and chi >= 1 + k/(-m). No connectivity
  needed.
- Integer form: with -m <= 2 sqrt p and k = p + 1, chi >= 5 iff (p+1)^2 > 36p: 1764 > 1476 (p = 41),
  1444 > 1332 (p = 37).
- Which eigenvalue statement is needed: the Ramanujan property bounds every eigenvalue other than
  +k and -k, so the least eigenvalue is >= -2 sqrt p only if -k is not an eigenvalue, that is, the
  graph is not bipartite. That is the case (p/q) = 1.
- LPS's own chromatic inequality, chi >= (p+1)/(2 sqrt p), gives only 4 here. The claim needs
  Hoffman's bound, which the record does use.
- The girth is computed, not cited: LPS's girth theorem gives only 2 log_p q, about 2.6 and 3.0.

Cited theorems, hypotheses checked (read by the reviewer from saved copies).
- Lubotzky, Phillips, Sarnak, Ramanujan graphs, Combinatorica 8 (1988): "Let p and q be unequal
  primes congruent to 1 mod 4"; case (p/q) = 1: n = q(q^2-1)/2 and the graph "is not bipartite";
  "Theorem 4.1. X^{p,q} is a Ramanujan graph." Here 41, 113, 37, 229 are primes, all 1 mod 4, and
  41^56 = 1 mod 113, 37^114 = 1 mod 229 (Euler's criterion, computed by the reviewer). The scan is
  OCR text; formulas were read from the words around them. Its proof (Eichler, Igusa) is not checked
  by anyone here.
- Brouwer, Haemers, Spectra of Graphs, Theorem 3.6.2 (Hoffman): chi >= 1 - theta_1/theta_n.
  Hoffman's 1970 paper was not opened; the bound is proved above.
- Exoo, Goedgebeur, arXiv:1805.06713v4, Table 1, row k = 5: 22; 29 and 80; 33; 66. One entry each
  for g = 6 and g = 7, the lower bounds.

Runs.
- Helper: `verify.py` exit 0; controls 2 good accepted, 8 bad rejected; pytest 28 passed;
  `search.py full 41 113`: 721,392 vertices, connected, girth 6; `full 37 229`: 6,004,380 vertices,
  connected, girth 7.
- Helper, separate code: `docs/review-d/girth_five_chromatic_check.py` (quaternions over F_q, girth
  by the norm equation, e.g. 41^6 = 7693^2 + 4*113^2*(1 + 65^2 + 296^2)) and
  `girth_five_chromatic_full.c` (whole-graph walk: connected, edges inside a layer exist).
- Reviewer, own program (2x2 matrices modulo q up to scalars, breadth-first search from the identity
  with every vertex of depth <= 3 expanded): X^{41,113}: 42 generators, layers 1, 42, 1722, 67410,
  shortest cycle through the identity 6, edges inside a layer present; X^{37,229}: 38 generators,
  layers 1, 38, 1406, 52022, shortest cycle 7. A Cayley graph is vertex-transitive, so these are the
  girths.

Near misses (reviewer): X^{41,113} with girth 7 claimed: exit 1 ("found a cycle of length 6");
p = 29 (fails (p+1)^2 > 36p): exit 1; X^{41,113} with girth 5 claimed (true as "at least"): exit 0.
The helper's thirteen are all rejected. Finding: `verify.py` accepts any non-empty list of valid
witnesses, so a record with one of the two witnesses passes; the two orders are not pinned.

Prior art.
- Read by the reviewer: Romero, Tuncel, arXiv:2212.05365v1, eq. (1.3): n(g, k) <= 9 g k^(6g+1),
  credited to S. Marshall, Amer. Math. Monthly 115 (2008). That is about 3.9*10^27 for (6, 5) and
  7.2*10^31 for (7, 5): far larger, but a numeric bound in print. Marshall's paper was not opened
  (whether it is for girth at least g and chromatic number exactly k is unchecked).
- Helper only: Rampone, arXiv:2608.23652 (n_6(4) >= 29), which with Exoo-Goedgebeur's Lemma 1 would
  give n_6(5) >= 35; an inference from a preprint, not checked.
- Not opened: Davidoff, Sarnak, Valette (2003), Chapter 4; Marshall 2008; Hoffman 1970. House of
  Graphs, MathSciNet, zbMATH, Google Scholar not searched.

Claim and title changed: "First explicit upper bounds" is gone; the claim says the bounds are given
LPS Theorem 4.1, that LPS's own inequality gives only 4, and names the formula in print.

Not established, for a later session: the helper finds LPS-type graphs with q = 3 mod 4 (outside the
1988 paper) that are smaller, e.g. X^{37,83} with 285,852 vertices and girth 6. Whether the Ramanujan
property is proved for them needs Davidoff-Sarnak-Valette, which nobody here has read.

Least sure: LPS Theorem 4.1 itself (deep, cited), and the reading of an OCR scan.

What could become `proved`: the two inequalities only as "given LPS Theorem 4.1", with a frozen
statement that takes the eigenvalue bound as a hypothesis; missing: the challenge file, and a Lean
proof (the finite graph facts for 6 million vertices are not practical in the kernel). Needs a review
by a different model: both programs in `docs/review-d/`, the reworded claim.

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
