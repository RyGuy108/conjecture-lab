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

**Added on 2027-01-01.** Three written proofs, reviewed for correctness by account D on another model (Review below). None of them changes PROOF.md or PROOF_CONVEX.md.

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

**2027-01-01, later: PROOF_TOP_PAIR.md and PROOF_BROWNIAN.md were changed after the review below, and the new text waits for a reading by account D.** New are six sentences that the last review asked for (TOP_PAIR: Lemma 4, Step 1, and Case 1 of section 5; BROWNIAN: section 2 on q, Lemma 5 on almost sure convergence, Proposition 7 on the fourth moment between the rounds and on the weights); and, from a second reading by account D, that whole t are enough in Theorem 1 of TOP_PAIR, that P_k is defined for all k, and the martingale property for the filtration made continuous from the right (BROWNIAN, Proposition 7). No theorem is changed.

**PROOF_TOP_PAIR.md, PROOF_BROWNIAN.md and PROOF_CONSTRAINED.md (2027-01-01) are reviewed in the last subsection of this section.** `reviewed_commit` in status.toml is 2165a3c8935995b00dd7aa7fc78f8a8abac43a31 and covers all five proof files. The places that the author asked to have looked at first:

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

### Review by account D, 2027-01-01 (PROOF_TOP_PAIR.md, PROOF_BROWNIAN.md and PROOF_CONSTRAINED.md, every section)

Reviewer: account D on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. No helper. The review is for correctness only. It does not judge novelty, and nothing here is called new.

Commit read: the checkout was at 134a467c4d76506431042016bcc1b78da4793209. The folder `problems/ruin_time_least_variance` there is the same as at 2165a3c8935995b00dd7aa7fc78f8a8abac43a31 (`git diff` between the two is empty for the folder). The three new proof files were last changed in 6e3059600704d8b54ed94857a33e1e1b5b20dd12. Nothing was changed in the checkout.

**Verdict, file by file.**

- **PROOF_TOP_PAIR.md: holds.** Theorems 1 and 2, Lemmas 1 to 6 and Proposition 2. No error found.
- **PROOF_BROWNIAN.md: holds.** Theorems 1 and 2, Propositions 3, 6 and 7, Lemmas 4 and 5. No error found. It rests on Theorem 1, Theorem 2 and Corollary 6 of PROOF_CONVEX.md and on PROOF_TOP_PAIR.md. The analytic steps were checked by hand only; no program reaches them.
- **PROOF_CONSTRAINED.md: holds**, given the strong NP-completeness of 3-PARTITION, which is quoted from Garey and Johnson and was not opened by me. Lemma 1, Proposition 2, Proposition 4 and the reduction were re-derived. No error found.

All points below are wording points. None of them is a false or an unproved step.

**What was re-derived, place by place.** "By hand" means that I worked through the step myself. "By program" means my own programs, which import nothing from `problems/`.

PROOF_TOP_PAIR.md

| Place in the proof | By hand | By program |
| --- | --- | --- |
| Theorem 1, second sentence: moments of T, the mean, the formula for convex phi | yes | no |
| Section 1: (1), (2), r_(-1), r_0, r_(-2), hitting times, (a), (b) | yes | (1), (2), (a), (b) for h up to 13, with r_h taken from the walk |
| Section 2: Phi, Lemma 1 (also h = -1), Proposition 2, (3), Theorem 2, the example | yes | law of T from the chain against the product: 183 states with N <= 11 and 485 with N = 12 to 15, up to z^44; Lemma 1 in 1,020 cases; the example for K <= 11 |
| Lemma 3 | yes | 727 cases, N <= 8, up to 4 units moved |
| Lemma 4, Steps 1 (all four cases), 2, 3 | yes | all 3,144 pairs y maj x with N <= 11 |
| Section 4: f_t, (4), (5), the induction over all strategies | yes | dynamic programming over all strategies: all states with N <= 18, t <= 140, every top pair attains the smallest mean of min(T, t) (220,920 comparisons) |
| Section 5, the case distinction and **the order Case 2, then 3, then 1** | yes: Case 2 uses Lemma 4 and Case 2 at a larger Q; Case 3 uses Case 2 and Lemmas 3, 4, 6; Case 1 uses all three at a larger Q. No circle. | every pair of every state with N <= 11 is in exactly one case; Lemma 5 for 1,693 pairs |
| Case 1 | yes | 228 pairs |
| Case 2, (6), **the bracket when a third player has x_2** (h = g, h' = g + 1 or g + 2) | yes, also when j itself has x_2 in y - p | 118 pairs with N <= 11 and 338 with N = 12 to 15: (6), h, h', both forms of the bracket, the majorizations |
| Case 3a, (7) | yes | 372 pairs |
| Case 3b, (8), **the two ends of the walk** | yes: end 1 is in Case 3c or 3d with player 2 still second; end 2 has the difference -1 or -2 and is in Case 2 with player 2 the only richest | 93 + 226 pairs: (8), the case of each end, and G_p(x) = u G_p(end 1) + v G_p(end 2) with u, v from the walk |
| Case 3c, (9), (10) | yes, also g = 0 | 267 pairs, with P built from the heights |
| Case 3d, **(11) at g = 0**, (12) | yes: for g = 0 the three products are r_0...r_n Phi(v), r_1...r_(n+1) Phi(v + p') and r_0...r_(n-1) Phi(v - p') | 11 + 48 pairs, g = 0 among them |
| **Lemma 6, the sign argument**, (13), J, both cases g >= 1 and g = 0 | yes | 63 pairs (g, e) with g <= 8, e <= 11: X in P_2, (13), J in P_1, each term of the sum in P_2 |
| Section 6, third remark (G_p often not in P_1) | no | 152 cases with N <= 8, the first at (2, 1, 1) |

PROOF_BROWNIAN.md

| Place in the proof | By hand | By program |
| --- | --- | --- |
| Section 1: dead players, (1), tails of T, the remark "it is enough to compare E min(T, t)" | yes | no |
| K = 2 (remark 1) | yes, both exponents | yes |
| Proposition 3, two largest: Taylor error, q, inverse functions, Riemann sum | yes | error constant 2.000 for a_h; limit for 9 starts, 2 values of lambda, scales 8 to 512 |
| Proposition 3, closest pair: C_M >= 0 and C_M = 0 for M >= N, **(4) and its errors** | yes: coefficients of C_0, C_1, C_h; third difference is 2 theta^3 L''' + O(theta^4) (in fact O(theta^5)); errors add up to O(delta) | (4) exact at 259 states with N <= 12 with arbitrary a_h; the same limit test |
| Integer against real maximum, homogeneity | yes | exact, 636 cases, by a quadratic program of my own |
| Lemma 4 | yes | no |
| End of the proof of Proposition 3, F and G, (5), players at 0 | yes | starts with a zero fortune and starts that are not multiples |
| Lemma 5: the strategy, R, Donsker, the levels, the use of (5) | yes | no |
| **Proposition 6, Step 1**: averaging (6), Ito on F_eps, division by E rho | yes: for a point with t > eta/2 and x_i > eta/2, any r, a below min(t, x_i, x_j) - eps give one rho for all shifted points; the averaged inequality and Ito's formula give (7) | no |
| **Step 2, the limit at a death**; Step 3 | yes: eps -> 0 with eta fixed, then eta -> 0; sigma_eta rises to sigma'; F is continuous on the closed set D by Proposition 3, which is what the limit needs | no |
| Proposition 7: tightness, X is a control, **L = T**, dead players | yes: X_L is a vertex, so T <= L; X is constant from T on, so the trace 2 min(s, L) of V is constant from T on, so L <= T | no |
| Proof of Theorem 1 | yes | consequences only: for exp(-lambda T), 462 comparisons with explicit controls (all merging trees of duels for 3 and 4 players; one pair alone until \|B\| = r, also r = min(x_i, x_j)) |
| Theorem 2, (9), C_M'', the two integrations by parts | yes | (9) exact; Theorem 2 against (2) and (3) for K = 2, 3, 4 |
| Remarks: mean and variances for equal fortunes, K to infinity | yes | mean and variances for K = 2, 3, 4 |

PROOF_CONSTRAINED.md

| Place in the proof | By hand | By program |
| --- | --- | --- |
| (1) | yes | from the first-step equations, all duels with at most 30 units |
| Lemma 1 | yes | the game round by round as a chain, 60 strategies that look at the winner and at the parity of the length of a duel: mean and variance of T against the mixture of tree sums |
| Proposition 2, (2), (3), (4) | yes | every merging tree of every start with at most 11 units |
| Theorem 3: in NP; equal split from 3-PARTITION; the reduction is one for strong NP-hardness | yes | no |
| Proposition 4, "if there is an equal split" | yes | least D over all merging trees against equal split, 420 lists: m = 2 (B <= 7), m = 4 (B <= 3), m = 8 (B = 1) |
| (5), case (a) | yes | random trees (548) and the inequality for S = 2 to 399 |
| **Case (b), small numbers that join several parts** | yes: each part b costs at least hHb(hH - S)^2, the parts add up to S, one unit at least is of the second kind | 1,003 random trees, each duel and the sum |
| Case (c): (6), (7), **(8)**, (9), Theta written with R_0 | yes | 4,449 random trees; (9) for q = 1 to 8 |
| R > R_0 | yes | 2,211 trees |
| **R = R_0, also q = 1**, (10), the end | yes: for q = 1 the sums over i are empty, R = 7 sigma - S^2, and R = R_0 exactly if each big fortune gets at most one part | 2,238 trees, m = 2 among them; (10) as an identity |

**What I only read.** RESULT.md (the parts on the three new proofs), claims.toml, STATEMENT.md, `verify_top_pair.py` and `verify_constrained.py` (both in full). Of PROOF.md and PROOF_CONVEX.md only the statements that the new files quote.

**Quotes from the two reviewed files.** PROOF_BROWNIAN.md quotes Theorem 1 of PROOF_CONVEX.md in the form E min(T, n) <= E min(T_cl, n), Theorem 2 there (the product), and Corollary 6 with C_M as the maximum over integer vectors and C_0 = N^2 - sum x_i^2. These are the statements of that file. My program confirms them from the rules: closest pair against all strategies for N <= 18 and t <= 140 (314,020 comparisons), Theorem 2 and Corollary 6 at 183 states with N <= 11, Corollary 6 again at 259 states with N <= 12. PROOF_TOP_PAIR.md uses nothing from the other files.

**What I did not check.**

- The strong NP-completeness of 3-PARTITION. The book was not opened.
- The standard theorems that PROOF_BROWNIAN.md uses were not proved again: Donsker, Skorokhod's representation, the continuity theorem for Laplace transforms, Burkholder-Davis-Gundy, Ito's formula, the tightness criterion, the continuity of hitting times at a Brownian path. I checked that each is used within its hypotheses.
- Lemma 5 and Propositions 6 and 7 of PROOF_BROWNIAN.md by program. The program tests consequences for exp(-lambda T) only, in floating point.
- Memberships in P_1 and P_2 beyond z^44. The limits of Proposition 3 beyond 9 starts.
- `check_top_pair.py`, `check_brownian.py` and `check_constrained.py` were run, not read line by line. `make check` was not run.
- The printed version of the source. No Lean.

**Sources opened.** The authors' copy of Grigorescu and Yao, math.miami.edu/~igrigore/pp/vo.pdf (2027-01-01): the abstract, (1.7), (1.8), (1.9), Theorem 1, the start of section 8 and section 9. The three sentences quoted in STATEMENT.md and PROOF_CONSTRAINED.md are there word for word, on pages 32 and 33 of that copy. (1.7) is the variance in (1) of PROOF_CONSTRAINED.md. Theorem 1 there says what PROOF_TOP_PAIR.md says it does. My program also confirms four statements of section 9 of the source on the constrained game (870 cases): the two formulas for four players, the two smallest first for three players, and S_2 in the case named there. No other source was opened.

**Wrong records of my own** (`docs/review-d/ruin_time_least_variance_fable_wrong_records.py`, which writes them to a temporary folder).

- `verify_top_pair.py`: 13 wrong records, all refused. Among them: the path richest against poorest; the same number of differences with the same sum; the two largest differences of sixteen equal fortunes changed; the list of another state; a state in another order; a state with a zero; NaN; strings; `true` as a total. Two sound partial records were accepted, without a CLAIM line.
- `verify_constrained.py`: 14 wrong records, all refused. Among them: the value of the rule "closest duel first" at (2, 2, 1), 28 against 24; the value of "two smallest first" at (2, 2, 1, 1), 56 against 52; the value of the game round by round at (5, 4, 1), 410 against 420; one less at (3, 3, 3); (4, 2) added to the lists for two sets of sum 3; (2, 2, 1, 1) taken out; (3, 3, 1, 1) added for four sets of sum 2; the lists of (2, 4) offered as (4, 2). One sound partial record was accepted.
- No wrong record was accepted. One record of mine was, by my mistake, equal to the recorded one; the script accepted it rightly, and I replaced it.

**Errors, gaps and wording points.** No error and no gap. Wording points:

1. PROOF_TOP_PAIR.md, Case 1: "G_p(x + c) is in P_2, or 0". The pair p is never a top pair of x + c, because player 1 is the only richest there and is not in p. So "or 0" is not needed.
2. PROOF_TOP_PAIR.md, Lemma 4, Step 1, case 1: the factor is 1 - r_g because x_i - x_j = g there. The text does not say so.
3. PROOF_BROWNIAN.md, section 2: "q(-1) means infinity" is never needed, since m_s >= 1. For s = 0 the number m with q(m) = s is not unique; the least one is meant.
4. PROOF_BROWNIAN.md, section 2: the error of the third difference is O(theta^5). O(theta^4) is true and enough.
5. PROOF_BROWNIAN.md, Lemma 5: (5) is used at random states and times. This needs the convergence "along every sequence", which the file has, together with almost sure convergence (Skorokhod) and the bound. The proof names the bound only.
6. PROOF_BROWNIAN.md, Proposition 7, dead players: "we change the weights" does not say how. Before T the weights must still add up to 1, so the weight goes to a pair of alive players. V does not change.
7. PROOF_BROWNIAN.md, Proposition 7: the bound for the fourth moment is stated at the times that are multiples of delta^2. Between them the path is linear, and the same bound holds.
8. PROOF_CONSTRAINED.md, Theorem 3: the strong NP-completeness of 3-PARTITION was opened neither by the author nor by me. The file and claims.toml say that it is quoted.
9. claims.toml and RESULT.md said "not yet reviewed by a different model" for the three files; changed with this review.

**Commands, outcome and run time.** My programs ran with Python 3.14.7 from a folder outside the repository; they are now in `docs/review-d/`, the folder's programs with `uv run --no-sync python` (Python 3.13.18) from the checkout. The machine was shared, so wall times are long.

| Command | Outcome | Time |
| --- | --- | --- |
| `python3 docs/review-d/ruin_time_least_variance_fable_top_pair_own.py` | ALL PASS, 24,715 checks, 12 wrong variants caught | 9 s (3 s of processor time) |
| `python3 docs/review-d/ruin_time_least_variance_fable_brownian_own.py` | ALL PASS, 3,612 checks; caught: the two laws exchanged, four wrong formulas, (4) with another a_(-2) | 216 s (35 s of processor time) |
| `python3 docs/review-d/ruin_time_least_variance_fable_constrained_own.py` | ALL PASS, 235,426 checks, 5 wrong variants caught | 5 s |
| `uv run python docs/review-d/ruin_time_least_variance_fable_wrong_records.py problems/ruin_time_least_variance` | 30 records, all as expected | 14 s |
| `verify_top_pair.py` | exit 0, CLAIM line, 914 states | 6 s |
| `verify_constrained.py` | exit 0, both CLAIM lines, 2,713 states and 882 lists | 22 s |
| `check_top_pair.py`, `check_brownian.py`, `check_constrained.py` | exit 0 each | 6 s, 10 s, 7 s |
| the same three with `--self-test` | exit 0 each, every wrong variant noticed | 1 s, 0 s, 1 s |

**How this review was run.** The session of account D that kept the branch ran on Claude Opus 5.6 (`claude-opus-5-6`), the author's model family, when this review was ordered, so it did not review. It gave the folder to a separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files, and wrote everything above. The coordinating session ran the top-pair and the constrained program and the wrong records again (same counts, no failure), changed the paths in the text above to `docs/review-d/`, and set `reviewed_commit` to 2165a3c8935995b00dd7aa7fc78f8a8abac43a31, the last commit that changed a proof file of this folder. In the Brownian program the least slack of the 462 floating-point comparisons is -1.4e-10, which is rounding at an equality case; that part is evidence only.

## Dead ends

- Two smallest fortunes, and smallest against largest: ruled out by the example in the source.
