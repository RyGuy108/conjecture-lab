# Session: insertion-certificates (2026-12-13)

Problem: [Cycles of 1..n with every 2ab-1 (or 2ab+1) prime, finite check](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does every n in [2, N] (minus) and [1, N] \ {4} (plus) have a cycle with all 2ab -/+ 1 prime, with N >= 3000 (aim 10^5), certified by insertion chains? And how many valid insertion slots does C(n-1) offer n compared with an independence heuristic?
- **Hypotheses:** Statement as in STATEMENT.md and OeisA229232.conjecture_2/3: for each n, there exists a permutation of 1..n, read cyclically, with every adjacent 2ab -/+ 1 prime (n = 1, 2 use the pairs (1,1), (1,2) twice).
- **Why it matters:** Extends the known range from n <= 16 (unreviewed) to N; a failure of both insertion and Posa search at some n would be a counterexample candidate.
- **First experiment:** C helper: for n = 1..3000 each version, insert n after least valid a; Posa rotation search when insertion fails; print the failures and slot counts.
- **Falsified if:** Insertion keeps failing for growing n (slot counts not growing like n/log^2 n), or some n has no cycle found by Posa search.
- **Stop when:** Certified N >= 10^5 for both versions with verify.py under a few minutes, or ~60 minutes.
- **Changed since earlier attempts:** first attempt

## Outcome

Both versions certified for n <= 10^6 (search 92 s, verify.py 78 s). Greedy least-a insertion never
failed for minus (from the cycle (1, 2)); for plus only at 5, 12, 13, 22 (Posa search there). A
small-prime-weighted Cramer heuristic predicts the slot counts within 10%; naive deg^2/n is off by up
to 27% (mod-3 correlations). Noted that a proof for all n implies a least-prime-in-progression bound
(prime = -/+1 mod 2n below 2n^2), so it is out of reach. Commands and table in RESULT.md.

## Next question

Can the weighted heuristic be made rigorous for almost all n (all but o(N) values n <= N have an insertion slot), e.g. via Bombieri-Vinogradov over the moduli 2n, giving a density-one version of the conjecture?
