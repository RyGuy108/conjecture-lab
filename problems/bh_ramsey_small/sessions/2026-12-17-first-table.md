# Session: first-table (2026-12-17)

Problem: [Small B_h-Ramsey numbers BR_3(k) and BR_4(k)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** what are BR_3(k) and BR_4(k) for k <= 6, and how far can explicit partitions
  push lower bounds for 7 <= k <= 10?
- **Hypotheses:** BR_h(k) as in STATEMENT.md: least n with no partition of {1..n} into k B_h
  sets, empty parts allowed. Lower bound BR_h(k) > m: one explicit partition of [1, m].
  Upper bound BR_h(k) <= v: no partition of [1, v], by exhaustive search (classes unlabelled,
  so a number goes into a non-empty class or the first empty one) or by UNSAT with a checked proof.
- **Why it matters:** no values for h >= 3 were found in the literature; a checked table is the claim.
- **First experiment:** controls SR(1..4) = 3, 8, 15, 25 (arXiv:2309.08553) with the same code
  (h = 2), then h = 3 and h = 4 for k = 1, 2, ...
- **Falsified if:** a control does not reproduce, or the SAT route and the search disagree.
- **Stop when:** about 3 hours of compute, or k = 6 needs more than one core-hour per check.
- **Changed since earlier attempts:** first attempt. (Note: the scouting run computed
  BR_3(1..4) with a naive SAT encoding earlier the same day, before this record existed.)
## Outcome

Controls reproduced: SR(1..4) = 3, 8, 15, 25 with all three programs (search_dfs.c, search.py,
verify.py) and with the SAT encoding. Results (result.json, commands in RESULT.md):
- BR_3(1..5) = 3, 7, 10, 17, 21 and BR_4(1..5) = 3, 5, 10, 13, 18: verify.py re-derives each by
  exhaustive search; LRAT-checked UNSAT for k = 4, 5 (sat_runs.json).
- BR_4(6) = 25 by two independent exhaustive searches; BR_3(6) = 28 by search_dfs.c only (a second program confirmed it later the same day, see 2026-12-17-second-run.md). Both are
  computational evidence.
- Lower bounds for k = 7..10 by explicit partitions.
SAT was slower than the C search for k = 6 (no answer for h = 4, n = 25 in 500 s).

## Next question

Can BR_3(6) = 28 get a second method or a certificate (cube-and-conquer with LRAT per cube), and
can local search lift the k = 7..10 lower bounds?
