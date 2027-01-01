# Result: Kwong's constants for definite solutions of A^2 X + X A^2 + t A X A = B

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Written proof with two certificates, reviewed for correctness by account D on another model; Review below (PROOF.md). s_n is the least positive zero of the polynomial A_n(-s) that counts the alternating sign matrices of order n by their entries -1.

- **Theorem 1:** t_n = 2 + s_n for every n >= 3, and s_n is strictly decreasing. For n <= 14 it rests on the certificate of verify.py, for n >= 15 on the one of verify_chain.py.
- **Theorem 2:** n^2 (t_n - 2) tends to pi^2. That t_n tends to 2 also follows from a result of Bhatia and Drissi (2005), as it is described to us.
- **Theorem 3:** for -2 < t <= t_n, X is positive definite if and only if no eigenvector of A is in the null space of B. Kwong and Dever (1990) call this open for t > 2 and n > 3. But a theorem that they cite from Kwong (1988) implies it as printed, and that paper was not read.
- **Theorem 4:** for c >= 1 and n >= 3 the kernel 1/(x^2 + 2c xy + y^2) is totally positive of order n if and only if 2c <= 2 + s_n. For |c| <= 1 the order was known (T. Simon 2014 and 2016).

| n | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- |
| t_n | 8 | 4 | 3.02048506 | 2.62120329 | 2.41771664 | 2.29972482 |

| n | 9 | 10 | 11 | 12 | 13 | 14 |
| --- | --- | --- | --- | --- | --- | --- |
| t_n | 2.22520692 | 2.17517232 | 2.13998364 | 2.11431831 | 2.09503984 | 2.08020232 |

From n = 5 on the last digit is cut off, not rounded. t_3 and t_4 are Kwong's and Dever's. Their upper bounds for n = 5 to 8 (1990), 3.02048507, 2.62120330, 2.41771665 and 2.29972483, are these values rounded up to eight decimals. So the upper bounds for n <= 8 were known, and this folder adds that they are sharp.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and two papers that matter were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2027-01-01.

| What | Command | Time |
| --- | --- | --- |
| The certificate for 3 <= n <= 14 from the alternating sign matrices, and the matrices for n <= 8 | `uv run python problems/kwong_definite_solutions/verify.py` | 15 s |
| The bounds for 15 <= n <= 99 and for all n >= 100 | `uv run python problems/kwong_definite_solutions/verify_chain.py` | 5 s |
| The lemmas against the definitions, with fractions or 80 digits (list in PROOF.md, section 14) | `uv run python problems/kwong_definite_solutions/check_lemmas.py` | 7 s |
| Ten wrong variants, all noticed | `... check_lemmas.py --self-test` | 3 s |
| Controls | `uv run conjecture-lab check` | |

Both verify scripts use whole numbers and fractions only, and both run in CI. search.py finds the same 12 zeros in another way, from determinants of derivatives and not from alternating sign matrices.

Outside CI, 2027-01-01: the certificate of section 5 also holds for n = 15 (71 s, with the functions of verify.py). So the two methods agree at one order where both work.

The proof was written by account A. On 2026-12-31 a second reader of the same account derived every step again and repeated both computations with own programs. This is not the review that the lab asks for.

The places to attack first: the indices in PROOF.md, sections 10 to 12 (which k are known at which stage); Lemma 3, where determinants for distinct points go over to merged points, and the exact form of Schoenberg's theorem (order 2l + 2 for cos^(2l)); the estimates in section 12 between the stages n + 6 and N + 6; and the step at t = t_n in section 13.

## Review

**2027-01-01, later: PROOF.md was changed after the review below, and the new text waits for a reading by account D.** New are the points that the review lists: the full citation of Izergin, Coker and Korepin and the pages of Schoenberg's paper, the factor in section 3, the words on (2.16) in section 4, the case k = K in the proof of Lemma 1 (a), the hypotheses of Lemma 1 in section 10, the reason for the continuity of J in section 12, and that Theorem 2 has no certificate. No theorem is changed.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (`claude-fable-5-2`) that read the folder on its own and wrote its own programs. The author is account A on another model. The review is for correctness only; it judges no novelty and calls nothing new.

Commit read: ef32c36d5602a0b6a21e0ba68623dca17b16b9d9, the commit that added PROOF.md; it is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`. The folder was claimed for the review and is released with it.

**Verdict: the proof holds**, given two quoted theorems that neither the reviewer nor the helper read in the original (the formula of Izergin and Korepin behind formula (2), and Schoenberg's theorem behind Lemma 3) and given the two computations of verify.py and verify_chain.py. No error was found. The reviewer derived sections 1 to 13 again by hand, starting with the places that the author's hand-off note names; the helper did the same independently, and the two readings agree. Six places where a true step is not shown or not cited as the lab's rules ask, and four points of wording, are listed below. None of them changes a theorem.

**What rests on what.** Theorem 1 for n <= 14 rests on the certificate of verify.py; the helper reproduced it for every order 3 to 14 by an exact route that uses neither alternating sign matrices nor formula (2). Theorem 1 for n >= 15 rests on the written chain of sections 7 to 13, on Schoenberg's theorem, and on the numbers of verify_chain.py. Formula (2) is needed only to name the zero s_n as a zero of the polynomial that counts alternating sign matrices: sections 1 to 3 and 6 to 13 work with "the first zero above 0 of det M_n(2 + s)". For n >= 8 that name rests on the citation alone, apart from the values at x = 0.

| Place in PROOF.md | By hand (reviewer) | By program |
| --- | --- | --- |
| Sections 1 and 2: the solution X through the kernel, the good t form an interval, f_t' = f_t/(1 - delta f_t) | derived again | reviewer: the solution in the equation and the derivative, exact, on small matrices |
| Section 3: (1), (3.1), t_n <= 2 + s_n, s_n <= s_(n-1) | derived again | reviewer: M_3 and M_4 positive definite just below 2 + s_n and not just above (exact). Helper: exact matrices that fail just above t_n for n = 3 to 8 and n = 14, 15, 16, 20, 26 |
| Section 4: formula (2), (4.1), the remark on common factors | the matching of the parameters was derived again; the formula of Izergin and Korepin itself was only read as quoted | reviewer: alternating sign matrices of order at most 5 by complete search, A_3, A_4, A_5 as printed, s_3 = 6, s_4 = 2, and (2) exact at 20 rational points for n <= 4. Helper: (2) exact at 48 points for n <= 6; at x = 0 the polynomial from det M_n equals the count for n <= 7 |
| Section 5: the certificate for n <= 14, (5.1) | derived again | helper: the three conditions for n = 3 to 14 from determinants of derivatives, exact, without alternating sign matrices |
| Section 6: Lemma A, (6.1) | derived again: Sylvester's identity, the count by Rolle's theorem, both limits with their signs | |
| Sections 7 and 8: (7.1) to (7.4), (8.0), Lemma 1 (a) to (c), Lemma 2, (8.1) | derived again | reviewer: Lemma 1 (a), (b), (c), (7.4) and (8.0) exact with F = 1/(1 + cosh x) for k <= 3. Helper: the same against quadrature, floating point |
| Section 9: Lemma 3 | derived again given Schoenberg's theorem: the sign in the Cauchy-Binet formula, the passage from distinct to merged nodes, both inequalities | helper: random minors of cos^(2l) of order 2l + 2 are not negative and one of order 2l + 3 is, for l = 1, 2 (floating point) |
| Sections 10 and 11: which index k is known at which stage, (10.1) to (10.4), (11.1) to (11.3) | derived again: k <= 2M at the start, one index lost in each of the eight rounds, K_l = n + l - 1 at every use, K_1 = n | reviewer and helper, each with an own recursion in floating point: the least lambda at the stage 1 is 0.0514 for n = 15, 0.0917 for n = 16, 0.1266 for n = 17, as the text reports (0.05, 0.09, 0.12) |
| Section 12: (12.1) to (12.4), one computation for all n >= 100 | derived again: every constant, and that each quantity is largest at n = N and r = eta N | reviewer and helper, floating point: lambda = 0.1421, beta- = 0.9597, beta+ = 1.0300 at the stage 1 |
| Section 13: the Proposition, Theorems 1, 3 and 4, the step at t = t_n | derived again: P_(j+2) = -b_(j+1) P_j < 0 needs j + 2 <= n + 1 and b_(j+1) > 0 at the stage 1, which (H) gives | reviewer: for n = 15, 16, 20 the recorded radius R has M_n not positive semidefinite at a rational c <= cosh(pi/R), so R < r_n, and M_n is positive definite at 1.01 R (exact) |
| Theorem 2 (the limit pi^2) | the outline was completed by hand: the difference beta+ - beta- stays O(1/n) down to the stage 1, uniformly in r >= eta n | helper: n^2 (t_n - 2)/pi^2 is 1.154, 1.098, 1.076, 1.063 for n = 100, 200, 300, 400 (floating point, evidence only) |

The reviewer's program is `docs/review-d/kwong_definite_solutions_fable_own.py` (run as `uv run python docs/review-d/kwong_definite_solutions_fable_own.py problems/kwong_definite_solutions/chain.json`; 47,110 checks, exit 0, 44 s). It imports nothing from `problems/` and reads chain.json as data. Its parts on sections 10 to 12 are floating point and are evidence that the recursions give the reported numbers, not a proof; verify_chain.py does that with whole numbers. The helper's nine programs were not copied into the repository; of the helper's findings the reviewer checked three directly (the pages in Khare's list of references, the least root of (2.16) above 2, and that STATEMENT.md has no entry for Izergin, Coker and Korepin) and the rest against the reviewer's own reading.

**Steps that are true but not shown or not cited.**

1. Section 4. The formula of Izergin and Korepin is cited as "Izergin, Coker and Korepin 1992" with no title, journal or theorem number, and the paper is not in the Sources of STATEMENT.md. The lab's rule is that every dependency is cited or proved.
2. Section 9. Schoenberg's theorem is used as quoted by Khare (arXiv:2008.05121, Theorem 1.5). The helper opened Khare and compared: hypotheses and direction are as the proof uses them, and only the "if" half is needed. Schoenberg's paper was not opened. The folder gives its pages as 447-460; Khare's list of references has 447-471.
3. Theorem 2 is an outline with "a constant C", "O(1/n)" and "o(1)"; the author says that no program checks it. Written out it is correct (table above), but the record should say that this theorem has no certificate.
4. Section 13 uses that J and the P_k depend continuously on r, without a reason. It is true: f_1 and its derivatives are continuous in r by (7.1), and W_k is positive at the stage 1 for the r in question.
5. Lemma 1 (a) for k = K, and (8.1) for k = n, use dp_(K+1)/dx = -i b_(K+1) p_K, and b_(K+1) contains W_(K+2), which Lemma 1 does not assume to be non-zero. The formula holds all the same, because the derivation of (7.3) for p_(K+1) needs W_1 to W_(K+1) only and the term is purely imaginary where it is used. One sentence would close it.
6. Section 10, "So Lemma 1 can be used" at the stage i with K = 2M: this needs W_k > 0 for k <= 2M + 1 and b_k > 0 for k <= 2M. Both are in Lemma 3, since 2M + 1 <= 2i + 1, but the text quotes only the bound for b_k.

**Wording.**

- Section 3: the limit of matrices S K_t(x) S^T with plain divided differences is D M_n D with D = diag(1/i!), not M_n itself. The conclusion is the same.
- Theorem 1: that t = 2 + s_n is itself good needs no argument at the boundary, because the set of good t is closed. Section 13 at t = t_n is needed only for the strict statements (Theorem 3 at t = t_n, positive minors in Theorem 4, s_n < s_(n-1)).
- Section 4, the remark: the polynomial (2.16) quoted from Kwong and Dever has 2.29972 as its least root above 2, which is t_8; a reader may take "for n = 9" to mean t_9.
- "How it was checked" gives 15 s, 5 s and 7 s; on the reviewer's machine the three scripts took 27 s, 6 s and 8 s.

**The folder's programs, run by the reviewer at this commit:** verify.py exit 0, verify_chain.py exit 0, check_lemmas.py exit 0. The helper also ran `check_lemmas.py --self-test` (exit 0) and read both verify scripts line by line against sections 5 and 10 to 12: every rounding goes to the safe side, and no check is weaker than the text.

**Wrong records.** The reviewer gave verify.py 19 wrong records (a zero moved up or down, the zero of another order, the second root of A_4, a float, NaN, a boolean, a skipped order, a truncated file, t at or below t_3, equal nodes): all 19 refused, the unchanged record accepted. verify_chain.py got 11 changed records: 8 refused (a radius above r_15, a missing order, NaN, a float ratio, ratio 22/25, fewer digits), 3 accepted. Two of the three are true records: the radius of order 58 given for order 57 is still below r_57, and the ratio 83/100 is a different true statement whose computation passes. The third is the ratio 42/50, the same number not in lowest terms; the script does not ask for lowest terms. That is a small point and not a wrong statement. The helper's 60 wrong records of its own were all refused.

**Not checked.** Kwong and Dever (1990), Kwong (1988), Bhatia and Drissi (2005), Schoenberg (1955) and Izergin, Coker and Korepin (1992) were not opened, so nothing that STATEMENT.md reports from them was compared with the sources. Formula (2) for n >= 8 was not tested other than at x = 0. verify_chain.py was read and matched by floating-point recursions, not written a second time with directed rounding. check_lemmas.py was run, not read line by line. Sections 7 to 13 are a long written chain with no formal proof: this review is a second and a third reading of it, not a machine check.

## Dead ends

- To show that all polynomials e_(n,k) with k >= 1 are positive on [0, s_n] for every n: no proof found. The proof for n >= 15 does not use them.
- To show α_k <= (k+1)T and b_k <= k(k+1)/4 at every stage of the chain (PROOF.md, section 14), which would shorten section 11: true in all tests. It would follow if e_k and α_k did not decrease in k. That is open.
- The bounds of section 11 fail for n <= 14, and those of section 12 with η = 21/25 fail for N = 70 (they still work for N = 80).
