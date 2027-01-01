# Result: Stratified against simple random sampling in the stochastic precedence order

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

X is the number of items found by stratified sampling, Y the number found by simple random sampling with the arithmetic mean of the rates. The rates are counted once for each sampled item.

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): if the greatest rate + 2 times the mean rate is at most 3/2, then P(X > Y) >= P(X < Y), with equality only if all rates are equal. If the least rate + 2 times the mean rate is at least 3/2, the reverse holds.
- **What follows** (corollary, same standing): the conjecture of the source holds whenever the mean rate is at most 1/4, whatever the single rates are, and whenever all rates are at most 1/2. Both numbers are the largest ones with this property.
- **Same standing** (Theorem 2): a condition of the form "greatest rate + 2 mean rate <= A" is not enough for any A > 3/2, and "mean rate <= B" is not enough for any B > 1/4.
- **Same standing, and mostly due to others** (Proposition 3 and section 6): for small rates, namely greatest rate + mean rate <= 1/2, the conjecture has a short proof from Darroch's theorem of 1964 and an identity in I. Kleiner, arXiv:2610.10664 (October 2026). Kleiner's own theorem gives a slightly weaker condition. So Theorem 1 goes further from there up to the border 3/2.

Every claim is at novelty level `none`: a chapter of 2006 by two authors of the source was not read (STATEMENT.md).

**Changed on 2026-12-28:** Theorem 1 now has the condition greatest + 2 mean <= 3/2, which the version of 2026-12-27 knew only numerically. It contains the earlier condition greatest + mean <= 1, so the earlier proof was taken out; it is in the history of this folder at commit cefc866. The numbers of Theorem 1, Theorem 2 and Proposition 3 are the same. The earlier Lemmas 4 and 5 are gone, the earlier Lemma 6 is now Lemma 10, and the formulas are numbered afresh.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| Theorem 1 on seven grids; five examples just above 3/2; all with integers | `uv run python problems/stratified_sampling_precedence/verify.py` | 1 s |
| Every numbered formula and lemma of the proof, from the definitions | `uv run python problems/stratified_sampling_precedence/check_lemmas.py` | 3 s |
| Fourteen wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 3 good, 25 bad | `uv run conjecture-lab check` | |

In check_lemmas.py the integrals and the functions with arctan are computed with floating-point numbers, the rest with fractions. The proof was written by account A and read line by line again on the same model when it was put into this folder. That reading corrected two rounded constants (1.4327 in case I and 1.2049 in case II of the proof of Lemma 9); the inequalities they serve have room to spare.

## Review

**PROOF.md changed after the review below (2026-12-28, account A), and the change was reviewed by account D on 2026-12-31 (next paragraph):** the limit in the proof of Theorem 2 has a reason that proves it, and two slips of wording in section 6 are corrected. No theorem changed.

**Review of this change by account D, 2026-12-31.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read every changed sentence as well, wrote a check of the limit, ran the helper's program again and looked up its quotations in Kleiner's paper. The review is for correctness only and does not judge novelty. Commit read: `25b9a66c4f3967861a87992efc809dcf0934c0d7`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: the new reason for the limit in section 5. With u = v/sqrt(n), each of the 2n trials gives log(1 - 2p(1-p)(1 - cos u)) = -p(1-p) v^2/n + O(v^4/n^2), uniformly in p, and the sum of p(1-p) over the n - 1 trials with rate t, the one with rate c and the n trials with the mean rate is 2nt(1-t) + c(1-c) - t(1-t) + (1-2t)(c-t) - (c-t)^2/n, so log |f(v/sqrt(n))|^2 tends to -2t(1-t) v^2. This is a proof; the old reason, the variance alone, was not one. Section 6: "greatest" is right and "least" was wrong, because the numbers Delta with "every such F has E F > r + Delta" form a set that is closed downwards, and by Theorem 1.1 of Kleiner (arXiv:2610.10664v1, p. 2: "P(S = k + r) > P(S = k) implies E S > T_{k,r}; the infimum in (1.1) is not attained by a strict reversal") its greatest element is Delta_r; for the rates 0, 1/2, 1/2, 1/2 the sum of the least and the greatest rate is 1/2 and after one step 3/4, while max t_i + m stays 7/8. By program: the limit for four pairs (t, c) and four values of v, n up to 10^6, in floating point, and the four rates with fractions (the reviewer's `docs/review-d/proof_wording_2_fable_checks.py`, part 5); the same limit, formula (14) against it at n = 10^5, and 4,000 random lists of rates with max t_i + m <= Delta_(n-2), in floating point (the helper's `docs/review-d/stratified_sampling_precedence_fable_change.py`). One remark on wording: "up to O(v^4/n)" has a constant free of v only while v^2/n stays bounded, which is the case here, as v is fixed. Not checked again: the dominated convergence that follows, which did not change. Of Kleiner's paper only pp. 1 to 3 were read, by the helper; a bracket in its formula (1.2) is lost in the text of the PDF and was read as a floor.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every lemma, both theorems, the corollary and section 6 by hand, with every rounded constant, read the source and two of the three papers of section 6, read `verify.py` line by line, wrote a program for the table of Lemma 9 and fed `verify.py` 12 records of his own. The helper re-derived the proof separately, wrote a second program and made 44 records; the reviewer ran that program and those records again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: 1293cda93570d29a815048e7898540077a5f8796, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No false statement and no constant that is wrong or too tight was found in Lemmas 4 to 10, Theorems 1 and 2, the Corollary or Proposition 3. The points below are three slips of wording, one reason that is too short, and a small defect of `verify.py` that does not touch the recorded result.

| Statement | By hand | By program, nothing taken from this folder (R: the reviewer's, H: the helper's) |
| --- | --- | --- |
| Lemma 4, the change of variable; (1), (2), (3) | yes | H: the kernel identity exactly for j <= 15; (1) and (2) against the definition of g on 26 lists, floating point |
| Lemma 5 and (4), both closed forms | yes | H: (4) exactly; psi > 0 at 5,568 points, rounded outward |
| Lemma 6, both parts: G', G(2a) with (6), G(x_0) with U and V; every rounded constant | yes; for example the least value of 0.4534x - x/(1 + x^2) is about -0.17355 > -0.174, arctan 2.16 - aq is about 0.7560 > 0.755, and q > 0.375 | H: (5), (6), w and k exactly; nu <= k psi at 13,400 points, rounded outward; each constant exactly or rounded outward |
| Lemma 7, that P/k does not increase | yes | H: T Phi' <= k Phi at 1,196 points of 92 lists, rounded outward; the integral in floating point |
| Lemma 8: concave in s; the bound for (1 - exp(-y))/y; (7) | yes | H: (7), E = 2s(1-s)sig and the concavity exactly; the bound rounded outward |
| (8), (9), and from (10) to E >= lam pi | yes | H: (9) exactly; the rest in floating point on 12 lists with lam > 0 |
| Lemma 9: x <= -a; the form with angles; xi < 0, both bullets; xi >= 0, cases I and II | yes | H: (10) and (11) at 9,603 points, rounded outward |
| Lemma 9, the table of case I | two columns by hand ([0, .5] and [1.6, 2.1]) | R: all twelve columns with fractions, pi and arctan enclosed: every product is at most the printed bound, the largest is 3.97666 against the printed 3.98; a table with one interval longer and one with a bound lowered by 0.01 are refused. H: the same result with its own code |
| Lemma 9, the constants of case I (0.913) and of case II (0.821, 1.1212, 2.0121, 0.7611, 0.7, 1.2049, 1.7633, 0.32, 1.577) | yes | R: each with fractions |
| Theorem 1 and the Corollary | yes | H: exactly, every vector of nine grids (n, d) from (2, 60) to (10, 4), 400 random lists exactly on the border max + 2m = 3/2 with their mirror images, lists (c, t, ..., t) up to n = 400 |
| Theorem 2: (13) L = (c - t)^2 (2c + 4t - 3), the bounds, (14), the error terms and the dominated convergence | yes; see point 4 | H: (13) exactly; g < 0 exactly at n = 1600; the ratio to the limit 1.042, 1.011, 1.003 in floating point |
| Section 6: (D) as it is used, Lemma 10 with (15), Proposition 3 with (16), and what follows from Kleiner's theorem | yes | H: exactly on grids: 2,979 sums for (D), 11,990 cases for Kleiner's theorem; Delta_k for k <= 5000 rounded outward |

Errors and gaps:

1. Section 6, "determines for each r >= 0 the least number Delta_r such that every sum F ... with P(F = r+2) > P(F = r) has E F > r + Delta_r". It is the greatest such number: with Delta_r every smaller number has this property too. What is made of it afterwards is right.
2. Section 6, "A caution about the averaging step": "For the rates 0, 1/2, 1/2, 1/2 the first sum is 1/2 at the start and 3/4 after one step." The sum meant is min t_i + max t_i, the second one named in the sentence before; max t_i + m is 7/8 before and after the step.
3. STATEMENT.md, in the entry for Kleiner's paper: "(PROOF.md, section 5)". It is section 6; section 5 is the proof of Theorem 2.
4. Section 5: "|f(v/sqrt(n))| converges to exp(-t(1-t)v^2), because X - Y has variance 2nt(1-t) + O(1)". The variance alone does not give the limit. With the formula for one trial, printed in the same paragraph, it does: the logarithm of |f(v/sqrt(n))|^2 is the sum of log(1 - 2p(1-p)(1 - cos(v/sqrt(n)))) over the 2n trials, which is -(v^2/n) times the sum of p(1-p), up to O(v^4/n).
5. `verify.py`, second claim: it prints "for N values of max" with N the number of entries of `losing`, and it does not ask that their first numbers differ. A record with the same entry twice, and one with two entries with the same greatest rate, are accepted with "for 2 values of max", which is not true of them (the helper's records w34 and w35; run again by the reviewer). The five entries of result.json have five different greatest rates, so the claim it prints for the recorded result is right.
6. `verify.py` takes the constant from the record. With 151/100 in place of 3/2 the recorded grids pass, and 38/25 passes on the grid (2, 40) alone: these grids have no list between. The claim printed names the constant and the grids and is true as printed; 8/5 is refused. A record nested very deeply ends with an error of Python and exit 1, without the line REJECTED.
7. A remark, no error: for "no A > 3/2" two rates 1/2 and 1/2 + e are enough (g = -e^3/4, max + 2m = 3/2 + 2e); Theorem 2 is needed for "no B > 1/4".

`verify.py`: read line by line. It computes the sign of P(X > Y) - P(X < Y) from the definition with whole numbers, for every non-decreasing vector of each grid, and asks for a strict sign unless all rates are equal, in both halves of Theorem 1; for each entry of `losing` it checks the range, the distance from the border and the sign. Sound for what it prints, apart from point 5.

Sources. The reviewer read in full: the source, P. J. Boland, H. Singh, B. Cukic 2004, in the free copy named in STATEMENT.md (Remark 3 on p. 80, "We conjecture that ... for small values of θ_i", Theorem 2 and Example 3 are as STATEMENT.md gives them); I. Kleiner, arXiv:2610.10664v1 (Theorem 1.1, the identity on p. 2, Corollary 1.3; that Delta_r is above 1/2 for every r is not said in Theorem 1.1 and follows from a bound in the discussion at its end); W. Tang, F. Tang, arXiv:1908.10024v1, formulas (2.2) and (4.2), which agree with (D). **Darroch's paper of 1964 was not opened**: Project Euclid refused the reviewer's and the helper's tools. Its theorem is compared only through Tang and Tang and, by the helper, through a second restatement (J. Pitman's lecture notes, formula (13)), as PROOF.md and STATEMENT.md say for the author too. The consequence of (D) that is used was checked exactly on grids by the helper's program.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program for the table and the constants of Lemma 9, with two wrong tables that must fail | `uv run python docs/review-d/stratified_sampling_precedence_fable_table.py` | exit 0, 0 failures, under 1 s |
| The helper's program, with 45 wrong variants that must fail | `uv run python docs/review-d/stratified_sampling_precedence_fable_check.py` | 202 checks, 0 failures, 19 s; all 45 noticed |
| `verify.py` on 9 wrong records of the reviewer: the constant 8/5; the margin 1/1000; a losing list with t lowered to 0.240; one with n = 10; one with c = t; a float scale; no losing list; a grid with one rate; a record cut short | `uv run python problems/stratified_sampling_precedence/verify.py <record>` | exit 1 each |
| `verify.py` on 2 true records of the reviewer (an unchanged copy; the grid (9, 6) added) | the same | exit 0 each |
| `verify.py` on the reviewer's record with the constant 151/100 | the same | exit 0, see point 6 |
| `verify.py` on the helper's 44 records | the same | 36 exit 1; 4 true ones exit 0; 4 others exit 0, see points 5 and 6 |

Read in part: `check_lemmas.py` (the helper ran it and its self-test: exit 0). Not read: `search.py`, `test_problem.py`, the controls. Not checked: the integrals in Lemmas 7 and 8 and inequality (8) along lists are checked by program in floating point only, and rest on the hand derivation; so do the limit and the dominated convergence in Theorem 2; Darroch's own text and hypotheses.

## Dead ends

- An earlier note for this folder said that Kleiner's theorem gives the conjecture when the least and the greatest rate add up to at most 1/2. That does not follow: averaging the least and the greatest rate can raise this sum (rates 0, 1/2, 1/2, 1/2). The condition that is kept is greatest rate + mean rate <= 1/2, and the text now says this.
- The averaging step does not prove Theorem 1, because it can make P(X > Y) - P(X < Y) larger: this happens for six rates 1/5 and one rate 9/10.
