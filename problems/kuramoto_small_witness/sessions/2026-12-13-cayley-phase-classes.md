# Session: cayley-phase-classes (2026-12-13)

Problem: [Small dense Kuramoto networks with a stable unsynchronized state](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a Cayley graph Cay(A, C) on a finite abelian group A with phases theta(x) = 2 pi chi(x) for a homomorphism chi: A -> Z_k of order k in {6,7,8} (k phase classes, blocks between classes partial in general) that is a witness with either mu > 2/3 at N < 44, mu > 17/25 at N < 198, or a higher mu than 134/197 at modest N (N <= ~200)?
- **Hypotheses:** Witness exactly as STATEMENT.md (exact equilibrium, nonsync, H >= 0 with ker H = span(1)); mu = delta/(N-1) > r strictly. For homomorphic phases the equilibrium holds for every symmetric C and H is diagonalized by the characters of A, so stability is linear in the indicator of C; strict gap required numerically (min nontrivial eigenvalue > 1e-4), then certified exactly.
- **Why it matters:** A yes improves a recorded finite example with an exact certificate; a no records a searched range for few-class Cayley states (the family closest to Canale's 8-cluster 11/16 state that verify.py can certify exactly).
- **First experiment:** Exhaustive search over abelian groups of order N <= 43, chi of order k = 3..8, and symmetric removed sets D = A minus ({0} union C) (only elements with cos(2 pi chi) < 0 can help), for mu > 2/3; then heuristic (local search) for Z_k x Z_m and Z_N, N <= 200, at 17/25 and above.
- **Falsified if:** No few-class Cayley witness beats N = 44 at 2/3 or N = 198 at 17/25, and the best mu in the family for N <= 200 stays at or below 134/197.
- **Stop when:** An exact verify.py pass for an improvement, or about 60 minutes of work.
- **Changed since earlier attempts:** Previous session: uniform clique blow-ups of circulants with 22 phase classes (all blocks complete or empty) and the S7 split state. New: 6-8 phase classes on general abelian Cayley graphs with partial blocks.

## Outcome

6-8 classes: negative. A knapsack bound at the character chi caps homomorphic Cayley states
with k classes at mu < 1 - beta_k/k (k = 7: 0.6752; k = 6, 8 lower), so 17/25 is out of reach;
no k reaches 11/16 (max 0.6839 at k = 16, 19). Exhaustive: no Cayley witness with mu > 2/3 for
N <= 43 (`search.py --cayley-exact 4 43 2/3`). With 13 classes the greedy sweep found two new
exact witnesses (verify.py): N = 195, mu = 66/97 > 17/25 (beats N = 198) and N = 208,
mu = 47/69 > 0.681. See RESULT.md.

## Next question

Is 195 least among homomorphic Cayley states at 17/25? Needs an LP-bounded exact search for
44 <= N <= 194 (plain branch and bound stalls at k = 13, 16).
