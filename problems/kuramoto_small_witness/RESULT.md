# Result: Small dense Kuramoto networks with a stable unsynchronized state

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Main target (mu > 11/16 with N < 80,002): **not reached** this session.

Side thresholds, exactly verified (finite examples, not claimed minimal):

| threshold | N | graph | mu | min nontrivial Hessian eigenvalue |
|---|---:|---|---|---|
| mu > 2/3 | 44 | C_22(+-{1..7})[K_2] | 29/43 = 0.6744 | >= 0.0511 |
| mu > 17/25 | 198 | C_22(+-{1..7})[K_9] | 134/197 = 0.6802 | >= 0.2301 |
| mu > 17/25 | **195** | Cay(Z_195, C), 13 phase classes | 66/97 = 0.6804 | >= 0.1341 |
| mu > 0.681 | 208 | Cay(Z_2 x Z_2 x Z_52, C), 13 phase classes | 47/69 = 0.6812 | >= 0.0790 |

Graph: vertices (j,i), j in Z_22, i in Z_m; (j,i) ~ (j',i') iff j = j', i != i', or
j'-j in +-{1..7} mod 22. State: theta_(j,i) = 2 pi j/22 (the 1-twisted state of the ring,
each vertex blown up to a clique). Data: `result.json` (also `controls/verify/good/`).
Novelty: the construction (twisted states on nearest-neighbour rings, Wiley-Strogatz-Girvan;
clique blow-ups, as in Canale and O'Keeffe) is classical; we found no published table of
smallest orders for these thresholds, so the N values are recorded as new finite examples only.
Within this family (uniform blow-ups C_n(S)[K_m], any q), an exhaustive float search finds no
mu > 2/3 witness with n <= 21; that is evidence, not a lower bound on the minimum order.

Session 2 (2026-12-13), Cayley states with few phase classes: G = Cay(A, C) on an abelian
group A, phases theta_x = 2 pi chi(x) for a homomorphism chi of order k (k phase classes;
blocks between classes may be partial). N = 195: C = Z_195 minus {0} minus D, chi(x) = x/13,
D = the four classes x = 5..8 mod 13 (all of them) plus the pair +-17: i.e. C_13(+-{1..4})[K_15]
with one extra perfect matching (offsets +-17) between classes at distance 4 removed. The extra
matching is what makes it stable (without it the chi-eigenvalue is < 0, see bad control).
N = 208 is the same pattern on Z_13 x (Z_2 x Z_2 x Z_4). Both beat the earlier rows (smaller N at
17/25; higher mu than 134/197), but use 13 classes, not 6-8. Data: `result.json`.

**Lemma (6-8 classes cannot reach 17/25 in this family).** At the character chi itself the
Hessian eigenvalue is sum_{g in C} c_g(1 - c_g), c_g = cos 2 pi chi(g). Over all of A this sum is
sum c - sum c^2 = -N/2 (k >= 3). So the removed set D = A - 0 - C needs
sum_{g in D} (-c_g)(1 - c_g) >= N/2, with at most N/k elements per class; the fractional
knapsack gives |D| >= N beta_k / k and mu < 1 - beta_k/k. Values (`search.py --knapsack`):
k = 6: 0.6111, 7: 0.6751, 8: 0.6679, 13: 0.6835, 16: 0.6839, 19: 0.6839 (the maximum over
k <= 200), continuum 0.6809. k = 4 is always flat (eigenvalue at chi^2 is 0); k = 2 forces D =
a whole class and eigenvalue 0. So no homomorphic Cayley state beats 11/16, and 6-8 classes
stay below 0.6752.

## How it was checked

- `python3 problems/kuramoto_small_witness/verify.py` (about 0.4 s): rebuilds each graph
  explicitly, counts delta, checks mu > r with Fractions, checks equilibrium exactly (offsets
  t and -t occur equally often at every vertex; sin is odd), nonsynchrony, and certifies every
  nontrivial character eigenvalue of the Hessian H = sum_g c_g (I - P_g) on the Cayley graph of
  Z_n x Z_m positive using fixed-point (2^-160) cosine enclosures with explicit error bounds
  (pi by Machin's formula). Positive on all nontrivial characters means H >= 0, ker H = span(1).
- verify.py's second spec kind (`group`, `chi`, `conn`) rebuilds Cay(A, C), checks mu, torque
  (pairing d with -d), nonsynchrony, and certifies every nontrivial character eigenvalue > 0
  with the same enclosures (about 0.4 s each). Cayley controls: good = N 195, N 208; bad = the
  195 graph without the +-17 pair (unstable), one-sided pair (asymmetric), mu exactly 66/97,
  chi = 0 (synchronized), a k = 4 state on Z_8 (eigenvalue exactly 0), a JSON float.
- Controls: good = the two witnesses; bad = mu exactly 2/3 (plain C_22, mu = 14/21),
  the C4 razor-edge state (all nontrivial eigenvalues 0, semidefinite), k = 8 (unstable),
  asymmetric S, q = 0 (synchronized), a JSON float. All rejected.
- `python3 problems/kuramoto_small_witness/search.py` (about 30 s, numpy) regenerates result.json.
- `search.py --cayley-exact 4 43 2/3` (0.3 s): exhaustive branch and bound over every abelian
  group of order N <= 43 (rank <= 3), every chi (up to sign) of order k >= 3, k != 4, every
  symmetric D, gap > 1e-4: none. So N = 44 is least among homomorphic Cayley states at 2/3.
- `search.py --cayley-sweep 44 197 17/25` (14 s): greedy with restarts, not exhaustive; the only
  hit below 198 is N = 195.
- `python3 -m pytest -q problems/kuramoto_small_witness`.
- Python 3.13, numpy; run 2026-12-12.

## Review

None yet.

## Dead ends

- **Rational-point blow-up of O'Keeffe's split state S7.** Float model (scratch, not committed
  as a claim): with O'Keeffe's first-order density corrections (kappa = 1.9, w ~ 1.4) at
  q = 0.64, the normalized quotient gap is ~0.017 s^2 while the degree falls by ~0.7 s; keeping
  mu > 11/16 forces s <~ 0.004, so the gap is ~1e-7. Integer degrees perturb densities by ~7/N,
  so such a witness needs N >~ 1e6, worse than the record (80,002, gap 5e-6). Random search over
  all reflection-symmetric density corrections (q = 0.64, s in {0.05, 0.1, 0.2}) found no
  stable state with mu >= 0.6885.
- **Exact pi/2 cluster states are never strict:** with all phases in (pi/2)Z, rotating the
  even-phase classes against the odd-phase ones changes E only through cos(pi/2 + t) terms,
  whose total is the (zero) torque, so E is flat along that direction. So the four-cluster
  route needs other phases (rational points or algebraic angles).
- **Circulant twisted states and uniform blow-ups for mu > 11/16:** none with n <= 30
  (exhaustive over S, q) and none among k-nearest-neighbour rings with n < 400 (any m).
  Expected: circulant states stay below about 0.683 (TSS), and blow-ups add only 1/n.
- **6-8 phase classes on Cayley graphs (session 2):** ruled out above 0.6752 by the lemma; the
  branch-and-bound scan for N <= 90, k in {6,7,8} (one chi per group and order) found mu > 2/3 nowhere (best 2/3 exactly at
  N = 49, Z_7 x Z_7, k = 7). Exhaustive branch and bound stalls near N = 190 (k = 13, 16, 22), so
  44 <= N <= 197 at 17/25 is heuristic only. Greedy found nothing at mu > 0.682 for N <= ~400
  (stopped after 190 s), below the lemma's 0.6839. Beating these needs non-homomorphic phases
  (unequal classes or non-uniform angles), i.e. the split-state route of session 1.
- **Ranges searched:** exhaustive symmetric S and q for n <= 30 at r = 17/25 and 11/16, n <= 25 at
  r = 2/3; k-NN rings n < 400.
