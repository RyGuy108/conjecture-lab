# Session: count-relaxation-min-n (2026-12-13)

Problem: [Small dense Kuramoto networks with a stable unsynchronized state](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is N = 195 the least order of a homomorphic Cayley witness with mu > 17/25? Family F: G = Cay(A, C), A any finite abelian group of order N (any rank), C = -C, 0 not in C, phases theta_x = 2 pi chi(x) for a homomorphism chi: A -> R/Z of order k >= 2 (contains the twisted blow-ups C_n(S)[K_m] of session 1).
- **Hypotheses:** Witness as in STATEMENT.md (exact equilibrium, nonsynchronous, H >= 0 with ker H = span(1)); mu = |C|/(N-1) > 17/25 strictly. Only the k-1 Hessian eigenvalues at the characters chi^j are used; they depend on C only through the class counts n_t = |C cap chi^{-1}(t/k)|, n_t = n_{-t}, n_t <= N/k (n_0 <= N/k - 1).
- **Why it matters:** Turns the heuristic range 44..197 of session 2 into an exact minimum within F (or finds a smaller witness).
- **First experiment:** For every N <= 194 and k | N, decide integer feasibility of the count system {lambda_j(n) > 0 for all j, sum n_t >= floor(17(N-1)/25) + 1} by DFS with a per-character fractional knapsack bound (classes with cos >= 0 fixed at their maximum, which only raises every lambda_j); then re-check the infeasibility exactly in verify.py with rigorous fixed-point cosine enclosures. (A 0.1 s float probe of this DFS was run while writing this contract.)
- **Falsified if:** Some N < 195 is count-feasible (then the relaxation is too weak there and a group-level search is needed), or verify.py cannot refute a branch exactly.
- **Stop when:** An exact verify.py pass for the nonexistence range, or 60 minutes.
- **Changed since earlier attempts:** Session 2 searched D in A directly (float branch and bound, rank <= 3, stalled near N = 190). New: project to class counts via the characters chi^j only, which is group-independent and tiny.

## Outcome

Yes, within F. The class-count relaxation over the characters chi^j is infeasible for every
N <= 194 and every k | N at mu > 17/25, and first becomes feasible at N = 195 (k = 13), where the
known witness lives; so 195 is least in F. Same method: 44 least at 2/3, 208 least at 0.681.
Exact check: `python3 problems/kuramoto_small_witness/verify.py` (nonexistence specs, 1.5 s);
float preview: `search.py --count-bound 17/25 2 200`. No group-level search was needed.

## Next question

Leaving F: is there a witness with mu > 17/25 and N < 195 using non-homomorphic phases
(e.g. unequal class sizes, or two-orbit vertex-transitive graphs)? The count relaxation does not apply there.
