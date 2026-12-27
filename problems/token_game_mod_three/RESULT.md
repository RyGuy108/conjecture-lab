# Result: Taking one token from one or two piles: when 3 | T decides

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof with a finite computation in CI, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): with no odd pile the player to move loses, with one or two odd piles the player to move wins, and for each n all but finitely many positions with at least three odd piles and all piles at most n are lost for the player to move
  exactly when 3 divides the number of tokens T.
- **Same standing** (Theorem 2): there is a polynomial f, for example f(n) = 16 n^10 + 3, such that a_i >= f(n) for i = 1, ..., n makes the rule right. This answers the question in Remark 3.1 of hexagon:2612.01254v1 with yes.
- **By program, in CI, complete by the lemmas of PROOF.md:** no exceptions for n = 1 and 2; 15 for n = 3, the largest with 18 tokens; 49 for n = 4, the largest with 24; 557 for n = 5, the largest with 54.

For n = 3 the only exception with all a_i >= 2 is (2, 2, 3), the one that arXiv:2605.23213 names.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| All outcomes for n <= 5 up to the totals that the proof needs (at most 96) | `uv run python problems/token_game_mod_three/verify.py` | 3 s |
| Parts (a) to (e) of Lemma 1, Lemma 2 and the bounds, on outcomes from a third program that plays on lists of piles | `uv run python problems/token_game_mod_three/check_lemmas.py` | 12 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 12 s |
| Controls: 2 good, 14 bad | `uv run conjecture-lab check` | |

Before the folder was made, other code gave the same lists for n = 3 and n = 4. The proof was written and re-derived by account A, on one model.

## Review

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, no helper. Author: account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a novelty review: the literature
search was not repeated, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorems 1 and 2 and Lemmas 1 to 3 hold. No error and no gap found.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Theorem 1 (i), (ii) | re-derived | every computed position: 1046 with all piles even, 6874 with one or two odd piles |
| Lemma 1 (a) to (e) | re-derived, each with its threshold: (a) needs T > t + 2 for the five piles, (b) T > t + 1, (c) T > t + 3 because its options use (a) and (b), (d) T > t + 4 because it uses (c) and 3n < T, (e) T > t + c because for odd n it uses (d) at T - 2 | on all outcomes for n = 3, 4, 5 (and 6 with `--six`), with the least t >= 4n for which the hypothesis holds in the layers below: no failure in 705,000 cases (4.5 million with n = 6) |
| Lemma 2 | re-derived: for odd n the two uses of T are replaced by j >= 5 piles of size n, which are odd; for even n neither occurs | on the range: after two layers without exception no later layer has one |
| Section 3: (1), (2) | re-derived; (1) is Lemma 1 with t = B + c(j - 1) | (1) for every layer with an exception; (2) for n = 4 and n = 6 |
| Section 3, stopping rule for n = 3 and n = 5 | re-derived: J >= 3 is what Lemma 2 needs for layer J + 2 | layers 6, 7 and 11, 12 are the first two empty ones, and the ranges 54 and 96 reach B + 6(J + 1) |
| Section 3, table | | 0, 0, 15, 49, 557 exceptions; largest totals 18, 24, 54; B = 12, 18, 24 |
| Lemma 3 and Theorem 2 | re-derived: the six numbers, Bernoulli's inequality, and 12(n - 6) >= 6(n - 1) for n >= 11 | the numbers 108 to 11398 with fractions; the three inequalities for 12 <= n <= 5000; f(n) n(n + 1)/2 > 8 n^12 for n <= 5000 |

The statement was compared with both sources, which I opened on 2026-12-27: the rules are those of Version C of arXiv:2605.23213v1 (one token from one pile, or one from each of two piles), its Lemma 1.1 and
Corollary 1.1 are Theorem 1 (i) and (ii), and Remark 3.1 of hexagon:2612.01254v1 asks for a threshold f(n), "e.g., linear in n". Theorem 2 gives a polynomial one; that a linear one is not shown is said in section 5.

The program is `docs/review-d/token_game_mod_three_fable_check.py`. It imports nothing from the folder and uses integers only. It stores a position as the tuple (a_1, ..., a_n) and makes the moves on the
tuple, where `verify.py` uses numbers in base 256, and it has a second solver on sorted lists of piles.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/token_game_mod_three_fable_check.py` | 1,440,290 cases, 0 failures | 9 s |
| the same with `--six` | n = 6 up to 108 tokens: 9424 exceptions, the largest with 99 tokens; 0 failures | 72 s |
| `verify.py` on six wrong records of my own (one exception dropped, a regular position added, a wrong largest total, the bound too small for n = 3, 4, 5) | each refused with the right reason | |

Three things the program checks that the folder's programs do not:

- The 15 exceptions for n = 3 are exactly the 15 positions with at least three odd piles that Lemma 3.3 of arXiv:2605.23213v1 lists as irregular.
- The three outcomes for n = 7 in Theorem 1.3 of hexagon:2612.01254v1, (2,2,2,2,2,2,3) won, (0,2,2,2,2,2,3) lost and (2,2,2,2,2,2,4) lost, come out the same. They are exceptions with 63, 61 and 70 tokens, which fits
  A_7 <= 756.
- For n = 6 all outcomes up to 108 tokens: by (2) the list is complete, so A_6 = 99 by my program alone; the proof only uses A_6 <= 108.

Only read, not re-derived: nothing in PROOF.md. Not checked: the folder's `check_lemmas.py` and `search.py` (read in part only); the literature search; whether a smaller f works. One remark, not an error:
`verify.py` accepts any bound for n = 1 and 2, which is right, because A_1 = A_2 = 0 is proved in section 3 without a computation.

## Dead ends

- For n = 3 and n = 5 the induction alone does not stop, because each layer may add up to 6 tokens while a pile has only n. Two consecutive layers without exceptions, found by computation, close these cases.
