# Session: sat-extend (2026-12-21)

Problem: [Largest subsets of Z/nZ that split into two or three sum-free sets (OEIS A396815, A396816)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** What are S_2(n) for even n >= 42 and S_3(n) for n >= 41 (definitions in STATEMENT.md), as far as CaDiCaL refutes the next size with an LRAT proof in minutes?
- **Hypotheses:** Definitions as in STATEMENT.md (x = y allowed, empty parts allowed, 0 never used). The CNF (y_i -> some colour of i; per colour, no Schur triple; sequential counter sum y_i >= m; value precedence on colours) is satisfiable iff some m-subset has a good k-colouring (argument in verify_upper.py). The pipeline must reproduce every published term in the range it recomputes.
- **Why it matters:** Each refutation plus witness pins a new OEIS term; the published terms have no checkable certificates.
- **First experiment:** Recompute S_2(n), S_3(n) for n = 2..41 and compare with OEIS; then ladder n upward (k = 3 from 41, k = 2 even n from 42), starting m at the lifting bound, with a 10-minute cap per solver call.
- **Falsified if:** Any recomputed term disagrees with OEIS, a witness fails verify.py, or lrat-check rejects a proof.
- **Stop when:** Solver calls pass the cap, or about 90 minutes of compute, whichever first.
- **Changed since earlier attempts:** First attempt.

## Outcome

The pipeline reproduced every published term (A396815 n = 2..41, A396816 n = 2..40). New exact
values, each with a verify.py-checked witness and an lrat-check-accepted refutation of the
next size: S_3(n) for n = 41..70 (a(41) = 36) and S_2(n) for even n = 42..72; odd n = 43..61
for k = 2 match the published formula. Tables and commands in RESULT.md. Hardest runs: k = 3,
n = 61, 62, 67, 68, 69 (75-120 s to refute). Stopped at k = 2, n = 74 (m = 50 did not finish in
about 4 minutes) for time.

## Next question

Does unit-multiplier symmetry breaking (fix 1 in A when A contains a unit) make k = 2,
n = 74..100 and k = 3, n = 71..90 refutable within minutes?
