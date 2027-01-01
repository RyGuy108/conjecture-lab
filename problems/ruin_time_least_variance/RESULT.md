# Result: Several gamblers: least variance of the time to ruin

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): for any number of players and any start, a strategy that always plays two players with the least difference of fortunes has the least variance of T. This answers problem (7) of doi:10.1017/apr.2016.17.
- **Same standing:** the least variance is sum_{M >= 1} M C_M(a), where C_M(a) is the largest value of N^2 - sum x_i^2 - 2M sum (i - 1) x_i over the partitions x of N that majorize the start a.
- **Same standing** (Theorem 2): the closest pair also makes the mean number of rounds with a difference of at least M, plus that with a difference of at least M + 1, as small as possible, for every M at once.
- **By program, in CI:** the least variances for all 914 states with at most 16 units, found from the formula and checked against the rules of the game alone. For (2, 2, 1) the value is 22, as in the source.

- **Second written proof, added on 2026-12-28, reviewed for correctness by account D on another model (Review below)** (PROOF_CONVEX.md, Theorem 1): always playing a closest pair makes T smallest in the convex order. For every start, every strategy and every t it has the largest mean of min(T, t), so it has the least mean of phi(T) for every convex phi. This contains the statement on the variance.
- **Same standing as the second proof** (PROOF_CONVEX.md, Theorem 2 and Corollary 6): the law of T under this rule. Let the richer player of a closest pair win every round, and let g_1, g_2, ... be the differences played. Then the mean of z^T is the product of cosh(g theta)/cosh((g + 2) theta) over these g, where cosh(2 theta) = 1/z, and T has the law of a sum of independent hitting times. The number of times that each difference occurs is a second difference of the numbers C_M(a).
- **By program, in CI:** for all 914 states with at most 16 units and all t up to 101, a closest pair attains the largest mean of min(T, t) over all strategies, and the law is the one of Theorem 2 up to round 100.

**Added on 2027-01-01.** Three written proofs that wait for a review by a different model. None of them changes PROOF.md or PROOF_CONVEX.md.

- **The largest T** (PROOF_TOP_PAIR.md, Theorems 1 and 2): for every start and every strategy, always playing the two largest fortunes makes the mean of min(T, t) as small as possible for every t, with any treatment of ties. So T is then largest in the convex order. This extends the optimality part of Theorem 1 of the source from the variance to all convex functions; that no other rule is optimal is their result for the variance and is not shown here for anything else. The mean of z^T is the product of cosh(g theta)/cosh((g + 2) theta) over the differences g that are played while the richest player always wins.
- **Brownian motion** (PROOF_BROWNIAN.md): the two rules give the two ends of the convex order for all strategies that divide the time among the pairs, and both ends are attained. For K equal fortunes N/K and u = sqrt(lambda/2) the two Laplace transforms are the product over k = 2, ..., K of cosh(uN/C(k, 2))^(-C(k, 2)), and cosh(uN)^(-(2 - 2/K)). This proof uses PROOF_CONVEX.md, Theorem 1 and Corollary 6, and PROOF_TOP_PAIR.md.
- **The constrained game** (PROOF_CONSTRAINED.md): a strategy is a merging tree; its variance is a number that depends on the start only, plus one seventh of the sum of ab(a - b)^2 over the duels; and to decide whether the variance can be at most a given number is strongly NP-complete. So the remark of the source, that this problem "does not seem to admit a simple solution", holds in the sense of complexity.
- **By program, in CI:** for all 914 states with at most 16 units and all t up to 101 the two largest fortunes attain the smallest mean of min(T, t), with the law of Theorem 2. The least variance of the constrained game for all 2,713 states with at most 20 units; for example 24 for (2, 2, 1), against 22 in the game round by round. The reduction behind the hardness for all 882 lists with the sum mB, for m = 2 (B up to 8), m = 4 (B up to 4) and m = 8 (B = 1).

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
| Smallest mean of min(T, t) for all states with N <= 16 and t <= 101, from the rules, and the law of T (2027-01-01) | `uv run python problems/ruin_time_least_variance/verify_top_pair.py` | 1 s |
| Least variance of the constrained game for N <= 20, and the reduction for 882 lists (2027-01-01) | `uv run python problems/ruin_time_least_variance/verify_constrained.py` | 3 s |
| Every numbered statement of PROOF_TOP_PAIR.md on small cases; Lemma 5 for 4,268 pairs, each case at least 68 times; power series up to z^43 (2027-01-01) | `uv run python problems/ruin_time_least_variance/check_top_pair.py` | 1 s |
| The finite statements and formulas of PROOF_BROWNIAN.md, partly in floating point (2027-01-01) | `uv run python problems/ruin_time_least_variance/check_brownian.py` | 3 s |
| Every numbered statement of PROOF_CONSTRAINED.md but membership in NP (2027-01-01) | `uv run python problems/ruin_time_least_variance/check_constrained.py` | 2 s |
| Ten, five and five wrong variants of these three, all noticed | `... --self-test` | 1 s |
| Controls: 3 good and 20 bad for verify.py, 3 good and 22 bad for verify_convex.py, 3 good and 21 bad for verify_top_pair.py, 4 good and 27 bad for verify_constrained.py | `uv run conjecture-lab check` | |

Before the folder was made, two other programs agreed with the formula: value iteration over all strategies for 823 starts with up to 6 players, and a test of Lemmas 2 and 3 on 3,125 states. Both proofs were written and re-derived by account A, on one model. For PROOF_CONVEX.md a separate program, not in this folder, also compared the product formula with the law for 183 states.

## Observations without a proof

- For four or more players other pairs can be as good as a closest one. From (4, 3, 1, 1), where the value is 270, playing 4 against 3 also attains it.
- The two largest fortunes stood here as an observation until 2027-01-01; PROOF_TOP_PAIR.md now has the proof. The computations of 2026-12-28 went further than the ones in CI: 3 players with N <= 30 and t <= 200, 4 with N <= 20 and t <= 120, 5 with N <= 16 and t <= 80, 6 with N <= 13 and t <= 60 (`horizon.py`, 3 s). Section 9 of PROOF_CONVEX.md still calls it open, because that file was not touched.

**What was done outside this folder for the proofs of 2027-01-01.** An earlier version of them was read line by line by a second reader on the same model as the author's. That reading found one error: a step of Lemma 6 in PROOF_TOP_PAIR.md had called a product of three members of P_1 a member of P_2, which is false in general; the proof in the file is the repaired one, and `check_top_pair.py --self-test` shows the false step. Separate programs of that reader, not in this folder, compared the two largest fortunes with all strategies for 3 players (N <= 20), 4 (15), 5 (13), 6 and 7 (12), and the reduction on 400 random lists with m = 2 and 4. After that reading the proofs were written out in more detail for this folder, and one argument was replaced: Proposition 6 of PROOF_BROWNIAN.md now uses a smooth approximation of F and Ito's formula, where the earlier version cut the time into steps and averaged the weights. This new argument is later than that reading and waits for a review by a different model, like the rest.

## Review

**PROOF_TOP_PAIR.md, PROOF_BROWNIAN.md and PROOF_CONSTRAINED.md are new (2027-01-01) and wait for a review by a different model.** The reviews below are about PROOF.md and PROOF_CONVEX.md only. `reviewed_commit` is out of status.toml until the three new files are read; the commit named in the newest review below is the one to compare those two files with.

Places to look at first:

- PROOF_TOP_PAIR.md, section 5: the order of the three cases (Case 2, then 3, then 1); in Case 2 the bracket in (6) when a third player has the fortune x_2; in Case 3b the two ends of the walk; in Case 3d the three equations (11) for g = 0 and the sign argument of Lemma 6.
- PROOF_BROWNIAN.md: section 2, whether the errors in (4) are small enough; section 4, Step 1, the averaging of (6), and Step 2, the passage to the limit at a death; section 5, that the limit L is the time T of the limit process.
- PROOF_CONSTRAINED.md, section 4: case (b), where small numbers join several parts; formula (8); and the equality case R = R_0 with q = 1.

**PROOF_CONVEX.md changed after the reviews below (2027-01-01, account A, a second time on that day), and this change was reviewed by account D on the same day (next paragraph):** section 4 says that both sides are 0 at a final state. PROOF.md is unchanged. No theorem changed.

**Review of this change by account D, 2027-01-01** (model `claude-fable-5-2`; no helper; correctness only, novelty not judged). Read: the change to the proof file on the branch `fm/a-proof-wording-5`, commit b475af758827625e890d399847db96144f18250d, which is the `reviewed_commit`; the rest of the file is as it was read before. **The change holds.** Read: the one new clause in section 4 of PROOF_CONVEX.md; PROOF.md is unchanged since 69b5f5f. Derived again: at a final state T = 0 for every strategy and f_t = 0 (stated two lines above), so E_x min(T, t) <= f_t(x) holds there with both sides 0, and the induction step is needed only at states that are not final. Nothing computed.

**PROOF_CONVEX.md changed after the reviews below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** section 4 says that the formula for f_(t+1) is for states that are not final, and why one round of any strategy gives at most f_(t+1). No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence himself and ran the helper's program again (it is not in the repository, imports nothing from `problems/`, and ended with OK). The review is for correctness only and does not judge novelty. Commit read: `82ea5357580bf664b668a21136ea511fdf0a2243`, which is the `reviewed_commit` again. Read: the difference between PROOF_CONVEX.md at that commit and the text of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: at a state x that is not final, f_(t+1)(x) = 1 + D_c f_t(x)/2 for a closest pair c, and (6) makes this the largest D_p f_t(x); at a final state there is no pair, which is why the words "not final" are needed. The step of the induction: at such an x, T >= 1 and min(T, t + 1) = 1 + min(T - 1, t); given the pair p, the extra randomness and the flip, what is left is a strategy from x + p or x - p, so its mean is at most f_t of that state; the flip is fair and independent of p, so the mean over it is at most 1 + D_p f_t(x)/2 <= f_(t+1)(x), and a mean over a random p keeps this. Computed (helper's program, run again, fractions): (6) in 29,808 cases, and all 17,976 strategies with memory for t <= 4 on small games, none above f_t. Point for account A, wording only: the induction does not say that at a final start both sides are 0. PROOF.md of this folder is unchanged since the commit that was the `reviewed_commit` before.

**PROOF_CONVEX.md and one sentence of PROOF.md changed after the reviews below (2026-12-31, account A), and the change was reviewed by account D on 2027-01-01 (next paragraph):** in PROOF_CONVEX.md, Lemma 1 says why Phi is symmetric at the states with a larger Q, section 4 writes out the induction over all strategies, and Case E2 says what is needed below j; in PROOF.md, section 1 says what (3) of the source is. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence before the helper's report came in, and ran the helper's program again. The review is for correctness only and does not judge novelty. Commit read: `69b5f5f421c6ef8e5e767d0c9c8505e7d9a7c206`, which is the `reviewed_commit` again. Read: the difference between PROOF_CONVEX.md and PROOF.md at that commit and the text of the review below, and the text around each changed place; the rest was not read a second time. **The change holds.** Derived again by hand. PROOF_CONVEX.md, Lemma 1: the set of the states with a larger Q is kept by every renumbering of the players, closest pairs go to closest pairs with the same g, so Phi after a renumbering satisfies (4) and the end values on that set and is Phi by the uniqueness argument, which works on that set alone; the symmetry is used only in the case g = 0 with one fortune. Section 4: the induction over t for every start and every strategy; at a state that is not final, min(T, t + 1) = 1 + min(T - 1, t), the rest after the first round is a strategy from the new state with fair and independent flips, and the flip does not depend on the chosen pair, which gives E min(T, t + 1) <= f_(t+1) by (6); the remark on t that is not whole is right. Case E2: j has lost one unit, so the difference below j is at least (g + 1) - 1 = g, which is what E2 needs, and the parenthesis points to Case E3 rightly. PROOF.md, section 1: compared with the source by the helper (I. Grigorescu and Y.-C. Yao, Adv. Appl. Probab. 48 (2016), the authors' offprint, pp. 610 to 613, in the copy that an earlier review had saved): its (3) is the conditional mean of the square of q_1 = sum of eta_i^2 - 2t, and its (4) the mean of T, as the new sentence says. By the helper's program, with fractions (`docs/review-d/ruin_time_least_variance_fable_change3.py`, 28 checks): Lemma 1 on 1,002 states with numbered players, with 5,338 pairs of pairs where the symmetry is used; E min(T, t) <= f_t for seven strategies and through all coin sequences of the lengths 3, 6 and 10; Case E2 on every state with 3 to 20 units and every pair (258 cases and 230 mirrored). One remark on wording, PROOF_CONVEX.md, section 4: "f_(t+1) = 1 + (1/2) max_p D_p f_t" holds at the states that are not final, and the last line of the step, that the flip does not depend on the chosen pair, is not written. Limits: Case E2 with m >= 2 and g >= 1 needs at least 15 units and occurs three times up to 20, so there the derivation by hand carries the claim; section 4 is an argument about all strategies, and the program has seven. Pages 614 to 630 of the source were not opened.

**PROOF.md changed after the review of 2026-12-27 below (2026-12-28, account A), and the change was reviewed by account D on the same day (the review of 2026-12-28 below):** section 1 gives the reason for formula (1) and says what (3) and (4) of the source are. No statement changed. Section 6 now points to PROOF_CONVEX.md.

**PROOF_CONVEX.md is new (2026-12-28, account A) and was reviewed by account D on the same day (the review of 2026-12-28 below).** The review of 2026-12-27 is about PROOF.md only.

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

### Review by account D, 2026-12-28 (PROOF_CONVEX.md, every section, and the change in PROOF.md, section 1)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every section of PROOF_CONVEX.md and the new reason for formula (1) in PROOF.md by hand, read `verify_convex.py` line by line, wrote a program of his own and fed `verify_convex.py` fifteen records of his own. The helper re-derived the proof separately, wrote out every case of Lemma 5 on the other side of the mirror image, wrote a second program and made 43 records; the reviewer ran that program again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: 931d76147add831e171002a233a97f84ffea35d9, which is the `reviewed_commit`. PROOF.md and PROOF_CONVEX.md are unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorems 1 and 2 of PROOF_CONVEX.md and Corollary 6 hold, and the new reason for formula (1) in PROOF.md holds.** No error was found. The points below are places where a reason is short or a sentence is loose.

| Statement | By hand | By program, nothing taken from this folder (R: the reviewer's, H: the helper's) |
| --- | --- | --- |
| Theorem 1, second sentence: the moments of T, the mean of T, the formula for a convex phi | yes | R: sum of g + 1 is (N^2 - sum x_i^2)/2, 194 states. H: the mean of (T - k)^+ for at most 12 units |
| Section 1: (1), (2), (3); r_(-1), r_0, r_(-2) | yes | R: with fractions at three rational values of e^theta, h from -6 to 13. H: at 8 values |
| Section 1: C(A)/C(B) is the generating function of the hitting time; (a) and (b); (U) and (W) | yes | H: linear equations with fractions for B <= 11, series up to degree 96 |
| Lemma 1: g = 0; neighbouring pairs of one run; two different runs | yes | R: the list of differences does not depend on which closest pairs are taken, 194 states with at most 11 units. H: (4) for every closest pair of 3,348 states, and 82 pairs of runs |
| Lemma 2, Proposition 3 with (5), Theorem 2 | yes | R: the product satisfies the equation of one round for every closest pair, with fractions at three values; the law of T up to round 70 under three rules for ties is that of the sum of the hitting times, 96 states. H: 3,348 states |
| Lemma 4, steps 1 to 3; step 1, case 4 | yes | H: 79,121 pairs of states of which one majorizes the other; the four cases of step 1 occur 3,932, 1,351, 2,573 and 1,017 times |
| Section 4: (6), (7), and Theorem 1 from Lemma 5 | yes | R: every closest pair attains the largest mean of min(T, t) over all strategies for t up to 70, 194 states; a round of another pair never makes the mean of z^T smaller, with fractions at three values. H: 914 states and t up to 150; five strategies that use the past, the number of the round or a coin |
| Lemma 5: (8) to (11); Cases A and B; Cases C, D, E1, E2, E3; the choice of the side; the mirror image; players at 0 | yes; the helper also wrote out every mirrored case | H: 12,254 cases of a state and a pair (A 1,862, B 2,185, C 1,091, D 730, E1 316, E2 456, E3 1,873), each of C to E3 on both sides of the mirror image and with g = 0 and g >= 1; every step asserted to be tight, every end state, every majorization and the final formula |
| Corollary 6 | yes | H: 914 states |
| PROOF.md, section 1: the reason for (1) | yes | H: Var T is the mean of the sum of d_t^2, with fractions, for five rules and at most 9 units |

Errors and gaps:

1. Lemma 1, case g = 0: "x + c and x + c' are the same multiset". That Phi has the same value there uses that Phi is symmetric at the states with a larger Q. This is true, because (4) and the value at final states are symmetric and Phi is unique there, but it is not said; it belongs to what the induction assumes.
2. Section 6, Case E2: "the difference below j is >= g + 1 (R2 is empty if m >= 2)". True by the choice of the side. Only >= g is needed for the steps to be g-tight, and that holds whether R2 is empty or not. The fact that R2 is empty is needed in Case E3.
3. Section 6, "Choice of the side": no gap. The case where R1 is empty and R2 has one player is the mirror image, as the paragraph "The mirror image" says; there the group below is empty and nothing has to be assumed. On the side that is not chosen the argument of Case E2 does fail (13 cases in the helper's run), so the choice is needed.
4. Section 4: "by induction on t, when the first round is taken as a condition". The induction has to be over all strategies and all starts at once, because what is left of a strategy after the first round is again a strategy that uses the past and extra randomness. This is the usual argument; it is not spelled out.
5. Theorem 1 says "every t >= 0" and the proof is for whole t. For other t the two sides are linear between whole numbers, since T is a whole number, so nothing is lost.
6. PROOF.md, section 1: "(The source has the change of Q_t in one round and the mean of T, as (3) and (4).)" (3) of the source is the mean of the square of Q_(t+1) - 2(t+1), given the past: it is the square of Q_t - 2t plus 4 d_t^2. So it is the mean square of one step of the martingale, which is what the new reason uses, and not "the change of Q_t". (4) is the mean of T. Loose wording; the new reason is right: the martingale stopped at T is bounded by N^2 + 2T, which has a second moment, so its variance is the sum of the mean squares of its steps.
7. The places named for this review were each worked through: Lemma 1 with two different runs (also when the two runs are g + 1 apart, and when the lowest player of a run goes to 0); Lemma 4, step 1, case 4; the sentence on neighbours in Case E with g = 0; the choice of the side and Case E2 with m >= 2; the mirror image with players at 0. All hold.

`verify_convex.py`: read line by line. For each total it asks for exactly the states with that many units, finds 2^t times the largest mean of min(T, t) by going from t to t + 1 over all pairs that may play, asks that every closest pair attains the largest value, and asks that the increase is the chance that the sum of the recorded hitting times is larger than t. The hitting times are counted by going through the walk. Sound for the claim it prints. Three remarks: it checks the law of a recorded list up to round 100 and not that the list is the path of Theorem 2; the line CLAIM names convex.json whatever file was read; and a record with only some totals leaves with exit 0 and a CLAIM for fewer units, or without the line CLAIM (the reviewer's record with total 7 alone), so the exit code alone does not carry the statement on all 914 states.

Sources. The reviewer read, in the copy of the authors' offprint that the helper saved, pp. 610 to 614 of I. Grigorescu, Y.-C. Yao, Adv. Appl. Probab. 48 (2016) 610-630: (3), (4), the problems (6) and (7) on p. 612, the sentence on p. 614 that a strategy with the minimum variance has yet to be found, and the example (1, 2, 2) with 24 and 22, are as STATEMENT.md and PROOF.md give them. **Not opened:** the rest of that paper, and Ross's paper of 2009.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program, with five wrong variants that must fail | `uv run python docs/review-d/ruin_time_least_variance_fable_convex_own.py` | 18 checks, 0 failures, 3 s |
| The helper's program, with 38 wrong variants that must fail | `uv run python docs/review-d/ruin_time_least_variance_fable_convex.py` | 541,273 checks, 0 failures, 20 s |
| `verify_convex.py` on 12 wrong records of the reviewer: one difference changed; one state missing; the time 1 for a finished game; the lists of two states exchanged; a list with the same mean and another law; one round more; a float; a total given twice; a state with a player at 0; a state that is not sorted; the list of the two largest fortunes; a file that is cut off | `uv run python problems/ruin_time_least_variance/verify_convex.py <record>` | exit 1 each |
| `verify_convex.py` on 3 true records of the reviewer (the totals up to 5; the totals up to 8 with every order turned round; the total 7 alone) | the same | exit 0 each |
| `verify_convex.py` on the helper's 43 records | the same | 38 wrong ones exit 1; 5 true ones exit 0 (the helper's run; the reviewer ran seven of them again) |

Not read: `check_convex.py`, `search_convex.py`, `horizon.py`, `test_problem.py`, the controls. Not checked: the identities between power series by program beyond degree 96, and the statements by program beyond the sizes named in the table; there they rest on the hand derivation.

## Dead ends

- Two smallest fortunes, and smallest against largest: ruled out by the example in the source.
