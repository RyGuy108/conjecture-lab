# Result: How to lose as little as possible: the best number of tosses

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Everything in this list is about questions 4 and 5 of section 11, and the number n_0(j), of Addona, Wagon and Wilf (Ars Math. Contemp. 4 (2011) 29-62).

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem A): for p + q < 1, d = p - q <= v/100 and v = q(1 - q), the best number of tosses is N = ceil(1/(2d) - 3/2 + 1/(4v) - kappa d + mu d^2 + eps) with |eps| <= 26 d^3/v^4. The numbers kappa and mu are given there.
- **Same standing** (Corollary B): both parts of question 5 are true in this reading: among all pairs with N <= M, the proportion of exceptions is O(M^(-1/2)). The reading is discussed in STATEMENT.md.
- **Same standing** (Theorem C): both limits of question 4 are as conjectured, for every n >= 1.
- **Same standing** (Theorem D): |n_0(j) - 2j^2| <= 1600j for j >= 3000, so n_0(j) = 2j^2 + O(j), and n_0(j) < 3j^2 for j >= 3000.
- **By program, in CI:** the best number of tosses for 191 pairs (q, p); the limits of question 4 for n = 1 to 12; and n_0(j) >= 16, 31, 48 for j = 2, 3, 4. As 3j^2 = 12, 27, 48, the guess n_0(j) < 3j^2 is false for these three j.

Every claim is at novelty level `none`: Google Scholar and MathSciNet were searched for citing works only, and zbMATH not at all (STATEMENT.md).

## What is not settled

- The other reading of question 5, with the points where N is exactly M.
- Whether n_0(j) < 3j^2 for all j from 5 to 2999. The numbers in the table below say so for j <= 12, as far as they go.
- The exact values of n_0(j). For j <= 8 the programs cover n up to 6j^2 + 20, not all n.

| j | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| least n_0 that works for all n from n_0 to 6j^2 + 20 | 1 | 16 | 31 | 48 | 69 | 93 | 121 | 153 | 190 | 230 | 275 | 323 |
| 3j^2 | 3 | 12 | 27 | 48 | 75 | 108 | 147 | 192 | 243 | 300 | 363 | 432 |

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| Best n for 191 pairs, limits of question 4 for n <= 12, and the line of n_0(j) for j <= 8 and n <= 3j^2 + 10, from the binomial sums with integers and fractions | `uv run python problems/lose_little_best_tosses/verify.py` | 3 s |
| Every numbered formula and bound of PROOF.md on examples; the coefficient of t^3 as an identity | `uv run python problems/lose_little_best_tosses/check_lemmas.py` | 5 s |
| Eleven wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| The table above, 50 digits, not exact | `uv run python problems/lose_little_best_tosses/search.py --line 12` | 7 s |
| How often the formulas of question 5 hold, random points, 50 digits | `... search.py --sample` | 8 s |
| Controls: 3 good, 39 bad | `uv run conjecture-lab check` | |

The random points have X uniform in (0, 1) and Y uniform in (M/2, M):

| M | points | N is not the formula of 5(b) | N is not N^- |
| --- | --- | --- | --- |
| 10 | 2000 | 686 | 127 |
| 30 | 2000 | 506 | 166 |
| 100 | 2000 | 259 | 96 |
| 300 | 1000 | 93 | 23 |
| 1000 | 300 | 17 | 4 |

The proofs were written and re-derived by account A, on one model. Before the folder was made, a separate program compared the rule of Lemma 1 with the binomial sums, the limits of question 4 for n = 1 to 4, and n_0(j) for j <= 8, with the same results.
The bounds in the proofs are not sharp: in the examples the error in Theorem A is below d^3/v^4 (the proof gives 26 d^3/v^4), and n_0(j) - 2j^2 is about 3j for j = 12.

The coefficient of t^3 in the expansion (it gives mu, and Theorem D needs it) was first found by computer algebra. PROOF.md derives it by hand, and check_lemmas.py compares both sides at enough points to prove the identity.

## Review

None yet by a different model.

## Dead ends

- Comparing the logarithmic derivative with an upper and a lower solution of the Riccati equation: it works, but the constants are then in the tens of thousands or not explicit. The linear equation for the difference gives small ones.
