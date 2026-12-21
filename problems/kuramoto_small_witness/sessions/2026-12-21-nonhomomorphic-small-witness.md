# Session: nonhomomorphic-small-witness (2026-12-21)

Problem: [Small dense Kuramoto networks with a stable unsynchronized state](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Leaving the homomorphic Cayley family F (whose ceiling is mu < 0.6839 and whose least orders are N = 44 for mu > 2/3, N = 195 for mu > 17/25, and N = 208 for mu > 0.681), can non-homomorphic Kuramoto witnesses—specifically (A) unequal-size clique blow-ups of small graphs with non-uniform phases (0/1 blocks or weighted blocks) and (B) general dense graphs obtained by local-minimum-preserving edge additions/swaps—achieve strictly smaller N for mu > 2/3 (N < 44), mu > 17/25 (N < 195), mu > 0.681 (N < 208), exceed the family-F ceiling mu > 0.6839, or reach the main target mu > 11/16 = 0.6875 with N < 80,002?
- **Hypotheses:** Witness exactly as in STATEMENT.md: finite simple graph G on N >= 2 vertices, minimum degree delta, mu = delta/(N-1) > r strictly, phases theta in R^V with exact equilibrium grad E(theta) = 0, nonsynchronous, and Hessian H(theta) positive semidefinite with kernel exactly span(1). Any non-homomorphic witness must be certified in `verify.py` using 100% exact integer/Fraction arithmetic (exact rational trig or exact fixed-point interval Krawczyk/Newton + exact interval LDL^T certification of the reduced Hessian).
- **Why it matters:** Breaks past the provable limitations of homomorphic Cayley states (Session 3), potentially beating every current finite-order record (N < 44 at 2/3, N < 195 at 17/25, N < 208 at 0.681), surpassing the 0.6839 Cayley ceiling, and attacking the main open finite-record target mu > 11/16 with N < 80,002.
- **First experiment:** Run two fast float/C explorations in parallel (1-2 cores max): (1) continuous + discrete optimization of unequal-weight 0/1 clique blow-ups on K = 5..16 clusters (searching for high mu > 2/3, 17/25, 0.6839, 11/16 and rounding to small integer cluster sizes n_0..n_{K-1}), and (2) local-minimum-tracking greedy/simulated-annealing edge-addition search on general small graphs N = 15..60 starting from circulants/blow-ups/random dense graphs to beat N = 44 at mu > 2/3 and N = 195 at mu > 17/25.
- **Falsified if:** Neither unequal-weight blow-ups (with 0/1 or partial blocks) nor general graph edge-addition/SA produces any strictly stable non-synchronous equilibrium improving N < 44 (2/3), N < 195 (17/25), N < 208 (0.681), or mu > 0.6839 / 11/16 within our search budget.
- **Stop when:** All promising improvements found are independently certified in `verify.py` with exact integer/Fraction arithmetic, good and bad controls are added, and `verify.py` + `pytest` pass cleanly (within ~60 minutes).
- **Changed since earlier attempts:** Sessions 1-3 restricted to homomorphic Cayley states (equal cluster sizes and uniformly spaced angles 2 pi j/k) or a single first-order S7 split ansatz. New: unequal cluster sizes, non-uniform phases, general 0/1 blow-up base graphs, and unconstrained general-graph edge optimization with Newton equilibrium tracking, paired with exact fixed-point Krawczyk + LDL^T certification.

## Outcome

- Refreshed the literature check on 2026-12-21 (confirmed O'Keeffe `arXiv:2610.21271` and late-2026 upper-bound preprints `hexagon:2612.00700v1` / `2612.00800v1` on `mu_c`; no smaller finite witness below `N = 80,002` at `11/16` or below `N = 44` / `195` / `208`).
- The numerical search phase (unequal-size blow-ups and general-graph edge additions) did not complete before the session's model quota was exhausted; `result.json`, `verify.py`, and `RESULT.md` are unchanged.

## Next question

Can unequal-size clique blow-ups with non-uniform phases (certified by exact fixed-point Krawczyk + interval `LDL^T`) beat `N = 44` at `mu > 2/3` or `N = 195` at `mu > 17/25`?
