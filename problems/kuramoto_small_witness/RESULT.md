# Result: Small dense Kuramoto networks with a stable unsynchronized state

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Main target (mu > 11/16 with N < 80,002): **not reached** this session.

Side thresholds, exactly verified (finite examples, not claimed minimal):

| threshold | N | graph | mu | min nontrivial Hessian eigenvalue |
|---|---:|---|---|---|
| mu > 2/3 | 44 | C_22(+-{1..7})[K_2] | 29/43 = 0.6744 | >= 0.0511 |
| mu > 17/25 | 198 | C_22(+-{1..7})[K_9] | 134/197 = 0.6802 | >= 0.2301 |

Graph: vertices (j,i), j in Z_22, i in Z_m; (j,i) ~ (j',i') iff j = j', i != i', or
j'-j in +-{1..7} mod 22. State: theta_(j,i) = 2 pi j/22 (the 1-twisted state of the ring,
each vertex blown up to a clique). Data: `result.json` (also `controls/verify/good/`).
Novelty: the construction (twisted states on nearest-neighbour rings, Wiley-Strogatz-Girvan;
clique blow-ups, as in Canale and O'Keeffe) is classical; we found no published table of
smallest orders for these thresholds, so the N values are recorded as new finite examples only.
Within this family (uniform blow-ups C_n(S)[K_m], any q), an exhaustive float search finds no
mu > 2/3 witness with n <= 21; that is evidence, not a lower bound on the minimum order.

## How it was checked

- `python3 problems/kuramoto_small_witness/verify.py` (about 0.4 s): rebuilds each graph
  explicitly, counts delta, checks mu > r with Fractions, checks equilibrium exactly (offsets
  t and -t occur equally often at every vertex; sin is odd), nonsynchrony, and certifies every
  nontrivial character eigenvalue of the Hessian H = sum_g c_g (I - P_g) on the Cayley graph of
  Z_n x Z_m positive using fixed-point (2^-160) cosine enclosures with explicit error bounds
  (pi by Machin's formula). Positive on all nontrivial characters means H >= 0, ker H = span(1).
- Controls: good = the two witnesses; bad = mu exactly 2/3 (plain C_22, mu = 14/21),
  the C4 razor-edge state (all nontrivial eigenvalues 0, semidefinite), k = 8 (unstable),
  asymmetric S, q = 0 (synchronized), a JSON float. All rejected.
- `python3 problems/kuramoto_small_witness/search.py` (about 30 s, numpy) regenerates result.json.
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
- **Ranges searched:** exhaustive symmetric S and q for n <= 30 at r = 17/25 and 11/16, n <= 25 at
  r = 2/3; k-NN rings n < 400.
