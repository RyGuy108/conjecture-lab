# Result: Small dense Kuramoto networks with a stable unsynchronized state

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Main target (mu > 11/16 with N < 80,002): **not reached** this session.

Side thresholds, exactly verified (finite examples; minimal only within the homomorphic Cayley family, see session 3):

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
clique blow-ups, as in Canale and O'Keeffe) is classical; we first
found no published table of smallest orders for these thresholds. The review below did find these
orders and ratios (Yoneda, Tatsukawa, Teramae, Theorem 1), so they are not new examples.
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

**Session 3 (2026-12-13): least orders in the homomorphic Cayley family F.** F = all Cay(A, C)
with A any finite abelian group of order N (any rank), C = -C, 0 not in C, and phases
theta_x = 2 pi chi(x) for a homomorphism chi of order k >= 2 (includes the blow-ups
C_n(S)[K_m] with twist q). Exact result (verify.py, nonexistence specs in `result.json`):

| threshold | no witness in F for | witness in F at | so least N in F |
|---|---|---|---:|
| mu > 2/3 | 2 <= N <= 43 | 44 | 44 |
| mu > 17/25 | 2 <= N <= 194 | 195 | **195** |
| mu > 681/1000 | 2 <= N <= 207 | 208 | 208 |

Proof: only the characters chi^j (j = 1..k/2) are used. Their Hessian eigenvalues
lambda_j = sum_t n_t c_t (1 - c_jt) depend on C only through class counts n_t (t in Z_k,
n_t = n_-t, n_t <= N/k, n_0 <= N/k - 1, sum n_t = delta), so the question becomes a small
integer system per (N, k | N), independent of A. Classes with c_t >= 0 go to their maximum
(raises every lambda_j); a DFS over the c_t < 0 classes closes every branch with an upper
bound on lambda_j minus a fractional-knapsack lower bound on the remaining penalty. verify.py
redoes it in fixed-point integers with rigorous cosine enclosures (872 nodes, 0.6 s for 17/25).
The relaxation first fails exactly at the known witnesses (N = 195, k = 13; N = 44, k = 22;
N = 208, k = 13), so it is tight at these thresholds. This minimality is only for F; general
graphs and non-homomorphic phases (split states, unequal classes) are not covered.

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
- `search.py --cayley-exact 4 43 2/3` (0.3 s): float branch and bound over every abelian
  group of order N <= 43 (rank <= 3), every chi (up to sign) of order k >= 3, k != 4, every
  symmetric D, gap > 1e-4: none. So N = 44 is least among homomorphic Cayley states at 2/3.
- `search.py --cayley-sweep 44 197 17/25` (14 s): greedy with restarts, not exhaustive; the only
  hit below 198 is N = 195.
- Nonexistence specs (third kind: `family`, `N_min`, `N_max`, `threshold`): verify.py checks
  all three ranges in about 1.5 s. Controls: good = 17/25 on 2..194, 2/3 on 2..43; bad = 17/25 on
  2..195 (survives at 195), 2/3 on 2..44, 169/250 on 2..194 (survives at N = 66), N_min = 1,
  unknown family, float threshold, missing threshold.
- `search.py --count-bound 17/25 2 200` (0.3 s, floats): prints [(195, 13), (198, 22)].
  test_problem.py checks the float DFS against brute force over all count vectors, N <= 40.
- `python3 -m pytest -q problems/kuramoto_small_witness` (about 16 s).
- Python 3.13, numpy; run 2026-12-12.

## Review

Review of account C's round-1 work, 2026-12-22, by account A (Claude Opus), at commit 8876f634704a6ae6f9cee62f6f8861bacaee5971 (main). C's round-1 commit 0153b6a (PR #104, 2026-12-21) was written while C ran Gemini (COLLAB.md at that commit), so this is a review by a different model under COLLAB.md's rule; work by A or B in the same claim is not covered here (same model). Status stays `partial`: the problem's target is one row (cell, orbit) at a time, so no single result settles it.

C's only change here is a literature refresh in STATEMENT.md; the claim is unchanged. `verify.py`
re-run, exit 0. The refresh itself was not re-searched. Nothing to promote.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then claude-fable-5-2 re-ran verify.py and the checker (exit 0) and opened the two arXiv abstracts; the theorem in arXiv:2104.05954 was not re-read. Neither is the authors' model.

Model note: account D is registered as Claude Fable, but the reviewer agent that did this review reports its model as claude-sonnet-5-6. It still differs from the author's model (Claude Opus).

Commit reviewed: 349484c22784202192c005b74be4779e941fcaca. Author of the claim: account A (Claude Opus; commits 3603dd5, 1f605c4, 5749c21, COLLAB.md entry of 2026-12-13). Account C only refreshed the literature check (0153b6a).

**Verdicts.**

| item | verdict |
|---|---|
| N = 44, mu = 29/43 > 2/3 witness (equilibrium, not synchronized, strictly stable) | holds; already published |
| N = 195, mu = 66/97 > 17/25 witness | holds; follows from a published theorem |
| N = 208, mu = 47/69 > 0.681 witness | holds; ratio and order follow from a published theorem |
| least orders 44, 195, 208 among strictly stable homomorphic Cayley states | holds; the circulant case follows from the same theorem |
| no witness with mu > 11/16 below N = 80,002 found | holds as a "not found" report only |

**Prior art the claim and the Novelty paragraph miss.** Townsend, Stillman, Strogatz (arXiv:1906.10627v4, Sec. III B) report that among circulants with 5 <= n <= 50 and a stable twisted state the densest is at n = 44, mu ~ 0.6744: this is the N = 44 row. Yoneda, Tatsukawa, Teramae (arXiv:2104.05954, Theorem 1) give the maximum mu of a circulant with a stable p-twisted state in closed form for every (N, p). Evaluated exactly (in the checker), the least circulant orders are N = 44 (29/43), N = 195 (66/97, N/gcd = 13) and N = 208 (47/69, N/gcd = 13), the three claimed values. The paper does not print these as a table of least orders, but they are instances of its theorem, so the sentence "we found no published table ... recorded as new finite examples only" should be replaced by a statement that this is a reproduction. The only addition is the extension of the lower bound from circulants to every finite abelian group, which is short (only the class counts matter).

Proposed claim: "Reproduction, checked exactly (verify.py): strictly stable twisted states with mu > 2/3 at N = 44 (mu = 29/43, the n = 44 circulant of Townsend-Stillman-Strogatz 2020), mu > 17/25 at N = 195 (mu = 66/97) and mu > 0.681 at N = 208 (mu = 47/69). These orders and ratios follow from Theorem 1 of Yoneda-Tatsukawa-Teramae (arXiv:2104.05954). verify.py also certifies that they are least among all strictly stable homomorphic Cayley states (Cay(A, C), A finite abelian, phases 2 pi chi(x)): none with mu > 2/3 for N <= 43, > 17/25 for N <= 194, > 0.681 for N <= 207. Not minimal over all graphs. No witness with mu > 11/16 below the public record N = 80,002 found."

**Re-run.** `uv run conjecture-lab review-prep kuramoto_small_witness`; `python3 problems/kuramoto_small_witness/verify.py` exit 0 (4.8 s, loaded machine, Python 3.14.7); 6 good controls exit 0, 19 bad controls exit 1; `uv run python -m pytest -q problems/kuramoto_small_witness` 9 passed (53 s); `search.py --cayley-exact 4 43 2/3` (none), `--count-bound 17/25 2 200` ([(195, 13), (198, 22)]), `--knapsack` (matches the lemma's values).

**Reading of verify.py.** Stability is exact: characters diagonalize the Cayley Hessian, each nontrivial eigenvalue gets a positive lower bound from fixed-point cosine enclosures (error bounds are generous and hold), so ker H = span(1). The nonexistence proof is sound: k divides N, the eigenvalue at chi^j depends only on the class counts, classes with cos >= 0 may be taken full, and each pruned branch uses a valid upper bound.

**Own checker** `docs/review-d/kuramoto_small_witness_check.py` (exit 0; `--brute 20` also run). It does not use verify.py. Graphs for N = 44 and 195 are built from the prose description (195 also equals result.json), N = 198 and 208 from result.json; torque is zero exactly in Z[x]/Phi_L; strict stability by interval LDL^T of the Laplacian with one vertex deleted (no characters). Least orders: the chi eigenvalue alone, with a greedy fill of the negative classes, excludes every (N, k) below 44, 195, 208. Brute force over all abelian groups, characters and symmetric connection sets for N <= 20 found no strictly stable set above that bound (a consistency check of the reduction; tiny positive values below 2^-280 are treated as zero).

**Near misses against verify.py** (kept outside the repo). Rejected: pair +-17 swapped for +-18, chi = 2x/13, one extra pair, group Z_194, 208 with truncated conn, chi perturbed, threshold equal to mu (44 and 208), offset 22 in S, boolean m, q = 11, nonexistence 44..44 at 2/3, nonexistence to 208 at 0.681, truncated JSON. Accepted correctly: a conn entry shifted by 195 (same graph). **Accepted wrongly:** `{"witnesses": []}` and `{"witnesses": [], "nonexistence": []}` exit 0 with no output, so an emptied record passes; verify.py also does not tie the claim's N, mu or ranges to result.json.

**Statement check.** The witnesses and ranges match the claim. The claim should say "strictly stable"; the family and the 0.681 threshold are defined in the claim and RESULT.md, not in STATEMENT.md. The RESULT bullet calling `--cayley-exact` exhaustive over every abelian group is wrong as written (rank <= 3, floats with a 1e-4 gap); the claim does not depend on it. STATEMENT.md's interval mu_c in [0.6929, 0.717] is out of date: arXiv:2612.25900 and 2612.29420 (preprints, not checked here) claim mu_c = 0.6929077....

**Searches, 2026-12-22.** Web: circulant/twisted-state lower bounds and Yoneda et al.; Canale-Monzon 15/22; smallest witness above 11/16 below 80,002; smallest circulant above 2/3; "Kuramoto" restricted to leapsinbounds.org and zerothesis.com (nothing on this problem; both home pages also have no mention). Record repo README and records/ table: smallest N there is 80,002. GitHub repository search "kuramoto witness": only that repo. OEIS "kuramoto twisted state": no results. Zenodo (11/16; critical connectivity; title search) and DataCite "kuramoto twisted circulant": no finite-order record (one DataCite query returned 503). Read: arXiv 1906.10627, 2104.05954, 2610.21271v2, 2612.25900v2 (no smaller finite witness above 11/16).

**Not verified.** `make check` / `conjecture-lab check` for the whole repo and the Lean audit (not completed; the problem has no Lean). Canale-Monzon 2015 and Canale 2209.06362 were not read, only as cited by others. Absence of a smaller witness above 11/16 cannot be checked beyond these searches. Minimality over general graphs or non-homomorphic phases is not claimed and was not examined.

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
  44 <= N <= 197 at 17/25 was heuristic only (closed exactly in session 3). Greedy found nothing at mu > 0.682 for N <= ~400
  (stopped after 190 s), below the lemma's 0.6839. Beating these needs non-homomorphic phases
  (unequal classes or non-uniform angles), i.e. the split-state route of session 1.
- **Ranges searched:** exhaustive symmetric S and q for n <= 30 at r = 17/25 and 11/16, n <= 25 at
  r = 2/3; k-NN rings n < 400.
