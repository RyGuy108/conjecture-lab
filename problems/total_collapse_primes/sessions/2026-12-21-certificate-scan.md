# Session: certificate-scan (2026-12-21)

Problem: [Total-collapse primes: complete lists beyond 10^6](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Are the lists of A401667, A400024, A400025 complete up to N = 10^8 (aim; smaller N if the budget runs out), with a checkable certificate for every excluded prime?
- **Hypotheses:** Definitions exactly as in STATEMENT.md: p is a term iff every x in GF(p) reaches A under f; equivalently every periodic point lies in A (A invariant).
- **Why it matters:** Settles completeness on (10^6, N], which the entries leave open; a missing term would be new.
- **First experiment:** C scan over primes 5..10^6 for each family; compare with the OEIS data below 10^6 (which is exhaustive there), and time it to extrapolate to 10^8.
- **Falsified if:** Disagreement with the exhaustive OEIS data below 10^6, or the orbit-start method needing full traversals for a large share of primes (cost too high to reach 10^7).
- **Stop when:** Certified lists to 10^8 for the three families, or about 50 minutes of compute.
- **Changed since earlier attempts:** first attempt

## Outcome

The 10^6 scan reproduced the exhaustive OEIS data for all three families in about 1 s each, so
the orbit-start method with distinguished points does not hit the feared heavy tail (only
13 to 30 full traversals per family up to 10^8). Full runs (tc.c, one process, nice 10):
A401667 to 10^8 in 484 s, A400024 to 10^8 in 998 s, A400025 to 10^8 in 555 s, and, added in
this session with a root-count lemma, A402158 to 5 * 10^7 in 635 s. No new terms; lists equal
the OEIS data up to each bound. `python3 problems/total_collapse_primes/search.py --assemble
/tmp/tcw/full` then `verify.py` (21 s) and `verify.py --all-lemmas --families=A401667,A400024,A400025`
(25 s) pass; pytest passes. V_5^2 and V_7^2 families (A402659, A400026) are about 50 times more
expensive per prime for this method (long cycles): dead end recorded in RESULT.md.

## Next question

Can A402659 and A400026 be certified by short-period points instead (deg gcd(T^k(x) - x, x^p - x)
for k <= 4 minus the target's roots), and what share of primes does that cover? Also: extend
A401667/A400025 to 10^9 with a multi-lane (interleaved) walk, about 30x the current cost.
