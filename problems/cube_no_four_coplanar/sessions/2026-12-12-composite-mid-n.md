# Session: composite-mid-n (2026-12-12)

Problem: [Cube no-four-coplanar: large point sets in the n×n×n grid](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an explicit S in {0..n-1}^3 with no four coplanar and |S| > best known, for some n in {20,24,25,26,28} (best known 46,54,54,54,56)?
- **Hypotheses:** Statement as in STATEMENT.md; all points integer, distinct, in range; every 4-subset has nonzero determinant.
- **Why it matters:** A witness gives a new lower bound b(n) >= k; failure only records search evidence.
- **First experiment:** C min-conflicts local search, n = 28, K from 57 upward, 1 core, <= 10 min; then n = 26, 25, 24, 20.
- **Falsified if:** Search cannot reach a conflict-free set with K = best known + 1 at any target n within the time cap.
- **Stop when:** About 60 minutes total, or once a verified new bound is recorded for some n.
- **Changed since earlier attempts:** first attempt

## Outcome

New explicit bound b(28) >= 58 (best found in literature: 56), checked by verify.py; n = 26
reproduces 54. n = 25, 27 and all algorithm variants fell short (RESULT.md, Dead ends).

## Next question

Do longer tabu runs (several seeds, 20 min each) push b(28) to 59+ and beat the inherited 54 at n = 24 or 25?
