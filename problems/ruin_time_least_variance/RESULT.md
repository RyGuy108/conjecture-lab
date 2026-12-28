# Result: Several gamblers: least variance of the time to ruin

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): for any number of players and any start, a strategy that always plays two players with the least difference of fortunes has the least variance of T. This answers problem (7) of doi:10.1017/apr.2016.17.
- **Same standing:** the least variance is sum_{M >= 1} M C_M(a), where C_M(a) is the largest value of N^2 - sum x_i^2 - 2M sum (i - 1) x_i over the partitions x of N that majorize the start a.
- **Same standing** (Theorem 2): the closest pair also makes the mean number of rounds with a difference of at least M, plus that with a difference of at least M + 1, as small as possible, for every M at once.
- **By program, in CI:** the least variances for all 914 states with at most 16 units, found from the formula and checked against the rules of the game alone. For (2, 2, 1) the value is 22, as in the source.

- **Second written proof, added on 2026-12-28, waiting for a review by a different model** (PROOF_CONVEX.md, Theorem 1): always playing a closest pair makes T smallest in the convex order. For every start, every strategy and every t it has the largest mean of min(T, t), so it has the least mean of phi(T) for every convex phi. This contains the statement on the variance.
- **Same standing as the second proof** (PROOF_CONVEX.md, Theorem 2 and Corollary 6): the law of T under this rule. Let the richer player of a closest pair win every round, and let g_1, g_2, ... be the differences played. Then the mean of z^T is the product of cosh(g theta)/cosh((g + 2) theta) over these g, where cosh(2 theta) = 1/z, and T has the law of a sum of independent hitting times. The number of times that each difference occurs is a second difference of the numbers C_M(a).
- **By program, in CI:** for all 914 states with at most 16 units and all t up to 101, a closest pair attains the largest mean of min(T, t) over all strategies, and the law is the one of Theorem 2 up to round 100.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Mean and least second moment of T for all states with N <= 16, from the rules | `uv run python problems/ruin_time_least_variance/verify.py` | 1 s |
| Every part of Lemmas 1 to 3, with the sets and sequences that the proof uses, and both theorems for all 84 stationary strategies with N <= 6 | `uv run python problems/ruin_time_least_variance/check_lemmas.py` | 2 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Largest mean of min(T, t) for all states with N <= 16 and t <= 101, from the rules, and the law of T | `uv run python problems/ruin_time_least_variance/verify_convex.py` | 2 s |
| Every numbered statement of PROOF_CONVEX.md on small cases, Lemma 5 case by case on both sides of the mirror image | `uv run python problems/ruin_time_least_variance/check_convex.py` | 25 s |
| Six wrong variants of it, all noticed | `... check_convex.py --self-test` | 15 s |
| Controls: 3 good and 20 bad for verify.py, 3 good and 22 bad for verify_convex.py | `uv run conjecture-lab check` | |

Before the folder was made, two other programs agreed with the formula: value iteration over all strategies for 823 starts with up to 6 players, and a test of Lemmas 2 and 3 on 3,125 states. Both proofs were written and re-derived by account A, on one model. For PROOF_CONVEX.md a separate program, not in this folder, also compared the product formula with the law for 183 states.

## Observations without a proof

- For four or more players other pairs can be as good as a closest one. From (4, 3, 1, 1), where the value is 270, playing 4 against 3 also attains it.
- The two largest fortunes make the mean of min(T, t) as small as possible in every case computed: 3 players with N <= 30 and t <= 200, 4 with N <= 20 and t <= 120, 5 with N <= 16 and t <= 80, 6 with N <= 13 and t <= 60 (`horizon.py`, 3 s). For all t this would say that T is the largest in the convex order. The same runs agree with PROOF_CONVEX.md for the closest pair.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change has not been reviewed:** section 1 gives the reason for formula (1) and says what (3) and (4) of the source are. No statement changed. Section 6 now points to PROOF_CONVEX.md.

**PROOF_CONVEX.md is new (2026-12-28, account A) and has not been reviewed by a different model.** The reviews below are about PROOF.md only.

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test program; I then re-derived every step myself, reran the program and read `verify.py` line by line. Author: account A on another model (COLLAB.md), so this is a review by a different model for
correctness. It is not a novelty review, and nothing here is called new.

Commit read: c60526313e608834b9034756590a305f239705e3, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorem 1 and Theorem 2 hold, for strategies that use the past and extra randomness too. No error found. Two remarks on wording are listed below.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Section 1: the game ends, moments of T, the martingale Q_t - 2t, formula (1), d^2 = sum of M s_M(d) | re-derived. (1) needs that the stopped martingale is bounded by N^2 + 2T, which is square-integrable, so the squares of its steps add up | all 4,692 stationary strategies for N <= 7: the variance from the first-step equations equals the mean of the sum of d^2 |
| Section 2: H is the expression in C_M, (2), (3) | re-derived, with the two changed steps of each run | 130,326 cases, sequences that are not monotone included |
| Lemma 1 (i) to (iv) | re-derived. **(ii), why every maximizer is a partition:** by (i) all bends are >= 0, so the steps decrease, and the last step N - x_(K-1) is >= 0 | 5,651 maximizers over the whole set X(b), players with fortune 0 included |
| Section 3: b^+, b^-, I, I' | re-derived, with d = 0, 1 and >= 2 | by playing and sorting |
| Lemma 2 (a) | re-derived | 7,188 pairs, with D, J, J' built as in the proof |
| **Lemma 2 (b), the set J' with equal fortunes** | re-derived. A contact inside a block of equal fortunes has bend 0 in b, so M - 1 <= 0: it forces M = 1 and x = b on the whole block and on the two places beside it. Then step_i = step_(i') (or step_(j') = step_j), q > i' (or q = j), J' is not empty and lies in J, and x - 1_{J'} is in X(b^-). The bends over J and J' are the same number, so the sum is 2M(\|J\| - \|J'\|) - 4 | 23 cases with a contact at i and 64 at j; with p' = i in every case the test fails, first at (3, 3, 1), M = 1 |
| **Lemma 3 (a), rounding the midpoint** | re-derived. (y + y')/2 >= b and b is integral, so both roundings are in X(b); z + w = y + y' at every place; the steps of z and w differ by at most 1, so their squares are the least for this sum | all 2,131 pairs of maximizers, 855 of them with a half to round |
| **Lemma 3 (b): (4), c(b) = H(b), the three bounds for R, g = M, g = M = 1, a loser with one unit** | re-derived. The bound "bend >= M" is used only where h_l > 0, that is where b*_l < N; at the place m it is not needed. For g = M >= 2 the bound is 2, and it is reached. When the loser had one unit, b^+_k = N and h_k = 0, and the bound holds as written | each displayed bound for 7,400 sequences h; 143 cases where b^- is not a maximizer; 291 cases where the loser had one unit |
| Section 5: the submartingale, stopping at T, C_M = 0 at the end | re-derived. The pair is fixed before the flip, so the step holds for every strategy; the process is at most N^2 + 2T, which has a finite mean | strategies that use the time and the past for N <= 8, by dynamic programming for the second moment |
| Theorem 1, the formula V(a) | follows from Theorem 2 and (1) | all 914 values of result.json equal the formula; V(2, 2, 1) = 22 and the two smallest give 24 |

**Errors and gaps.** No error. Nothing was changed in PROOF.md or in the record.

1. PROOF.md, section 1, formula (1): the step from "a martingale with steps 2 d_t or -2 d_t" to the variance is given without its reason. The reason is in the first row of the table; one sentence would close it.
2. PROOF.md, section 1, "(This is in the source, (3) and (4).)": by the helper's reading of the source, its (3) is the identity for one round and its (4) is the mean of T; formula (1) itself is not displayed there. I did not open the source, so I pass this on unchecked.

**`verify.py`.** It proves the claim `table_16` without a formula from PROOF.md. With E the sum of a_i a_j and S = V + E^2 it checks, in integers, for every state and every pair, that E is one more than the mean of E after the round, that S is at most the mean of 1 + 2E' + S', and that every closest pair has equality. I re-derived the argument
of its header: S + 2tE + t^2 then grows in the mean for every strategy and equals T^2 at the end, so S is the least second moment.

Source: the authors' copy of I. Grigorescu, Y.-C. Yao, Adv. Appl. Probab. 48 (2016), was opened by the helper only (pp. 610-615). By its report problem (7) on p. 612 is the infimum over all adapted strategies, the two quotations in STATEMENT.md are word for word, and the example (1, 2, 2) has 24 and 22 there. Not opened: the
publisher's file, and Ross 2009.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/ruin_time_least_variance_fable_check.py problems/ruin_time_least_variance/result.json` | no failure | 12 s |
| `verify.py` on eight wrong records of mine: (2, 2, 1) with 24 and with 20, (6, 5, 3, 2) + 2, (4, 4, 4) - 2, a state missing, a float, a final state with 2, two values swapped | all refused | |
| `verify.py` on an unchanged copy and on the totals 1 to 8 alone | accepted, the second with its own shorter claim | |

The program imports nothing from the repository and uses integers and fractions.

Only read: `check_lemmas.py`, `search.py`, `horizon.py`, `test_problem.py`. Not checked: the observation on the convex order in section 6 and RESULT.md, which the proof does not use; strategies that use the past by program beyond N = 8 (the stopping argument covers them).

## Dead ends

- Two smallest fortunes, and smallest against largest: ruled out by the example in the source.
