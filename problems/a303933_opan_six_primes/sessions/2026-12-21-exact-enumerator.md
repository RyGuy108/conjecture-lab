# Session: exact-enumerator (2026-12-21)

Problem: [OEIS A303933: odd primitive abundant numbers with 6 distinct prime factors](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Can an exact DFS enumerator reproduce a(3)=8, a(4)=576, a(5)=3913172 and the published squarefree / Omega-indexed odd PAN counts, and how far toward a(6) does it get in about 60 CPU minutes?
- **Hypotheses:** Odd N, omega(N)=k, primitive abundant as in STATEMENT.md; restricted classes are finite (squarefree, fixed Omega, exponent cap E).
- **Why it matters:** Reproductions validate the program; restricted six-prime counts are exact partial results; a full a(6) would check Liddy's unverified 59687996404445.
- **First experiment:** opan.c with k=3,4 and caps, compare to 8 and 576; then squarefree k=5,6 vs 87, 14172.
- **Falsified if:** any mismatch with a published count, or disagreement with the brute-force Python verifier on small classes.
- **Stop when:** about 60 CPU minutes total, or when the six-prime prefix count / prime-count arguments show a(6) is out of reach here.
- **Changed since earlier attempts:** The screening prototype (long double, pi table only to 5e7, no primitivity at intermediate levels, no exponent termination) stalled; this one is exact and uses exponent caps / Omega classes so every loop is finite.

## Outcome

Exact enumerator works and is cross-checked: a(3) = 8, a(4) = 576, a(5) = 3913172 under
exponent caps (60, 60, 30/45); squarefree 87, 14172, 101053625; Omega = 5..8 totals of
Amato et al. reproduced from omega-splits (Omega = 8 needs pi up to 1.02e12). New exact
six-prime capped counts for E = 2..6 (403420620395 at E = 6) and the lower bound
a(6) >= 25643213398757. Full E = 7, 8 counts and a(6) itself were out of this budget
(details and commands in RESULT.md).

## Next question

Finish the exact E = 7 and E = 8 counts with a batched sieve sweep to ~1e11 plus a faster pi (LMO), and find a stop rule for the exponent loops above level k-2 so the caps can be removed.
