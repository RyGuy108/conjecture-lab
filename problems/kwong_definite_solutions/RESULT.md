# Result: Kwong's constants for definite solutions of A^2 X + X A^2 + t A X A = B

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Written proof with two certificates, reviewed for correctness by account D on another model (PROOF.md; Review below). s_n is the least positive zero of the polynomial A_n(-s) that counts the alternating sign matrices of order n by their entries -1.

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

### Review by account D, 2027-01-01 (correctness of PROOF.md; no false step found; two cited theorems not opened in the original)

**Reviewer's model:** Claude Fable 5.2, `claude-fable-5-2`. No helper was used. This review is about correctness only. It says nothing about novelty.

**Commit read:** `ef32c36d5602a0b6a21e0ba68623dca17b16b9d9`. PROOF.md there has git hash `ce2207a6a1e5a702df1230188b15b8a5dbbcf0de`. The file in the checkout has the same hash. `git diff --stat ef32c36d -- problems/kwong_definite_solutions` is empty. The head of the checkout was 134a467c when I began and 1fe02865 when I ended (moved by others, the folder is the same at both). I changed nothing in the checkout; `git status --short` was empty after every run.

**Verdict.**

| Proof | Verdict | Rests on |
| --- | --- | --- |
| Theorem 1 (t_n = 2 + s_n for n >= 3; s_n falls strictly) | HOLDS | the formula of Izergin and Korepin (cited, not opened by me); Schoenberg's theorem (read in Khare); verify.py and verify_chain.py |
| Theorem 2 (n^2 (t_n - 2) tends to pi^2) | HOLDS | Theorem 1 and the recursion of section 12 |
| Theorem 3 (criterion for X positive definite, -2 < t <= t_n) | HOLDS | the Proposition of section 13 and (6.1) |
| Theorem 4 (order of total positivity of 1/(x^2 + 2c xy + y^2), c >= 1) | HOLDS | Theorem 1, the Proposition and (6.1) |

I found no false step and no step that the theorems need and that is not proved. The points below are about the record and the wording. Point 1 should be repaired before the status changes.

**The boundary case t = t_n.** The proof gives (P_n) at t = 2 + s_n with W_n(0) = 0 and W_n(x) > 0 for x != 0 (Lemma 2 with W_n(0) >= 0, then Lemma A with one exceptional point). So the kernel matrix is positive definite for distinct nodes also at t = t_n, X is positive semidefinite there, and t_n is attained. I derived this by hand. For n = 3 (t = 8) and n = 4 (t = 4) my program proves it exactly from the matrix itself, by a certificate with whole numbers (part D).

**Is the argument of sections 10 to 12 circular?** No. At the stage l the bounds are known for k <= K_l = n + l - 1, and W_k > 0 is known for k <= K_l + 1. Each step uses the stage l only and gives the stage l - 1 with one index fewer. Lemma 3 supplies k <= 2l + 2 at every stage without any bound on r. The lower bound for r_n comes from a contradiction at x = 0 and uses only what is proved before it.

#### What I derived again, place by place

"By hand" means that I worked through the step myself. The programs are mine and import nothing from `problems/` (the cross-check is the one exception and loads verify.py as the thing under test).

| Place in the proof | By hand | By program |
| --- | --- | --- |
| 1, reduction to the kernel K_t(x), f = 1/(cosh x + c), t = 2c | yes, also for A not diagonal | own C: the equation solved as a 9 x 9 linear system with fractions for a non-diagonal A, against the entrywise formula |
| 2, the good t form an interval | yes | none (F uses it) |
| 3, merged nodes, (1) and (3.1): t_n <= 2 + s_n | yes | own F, n = 3..8: thresholds of the kernel matrix for the nodes 1 + i/40, 1 + i/400, 1 + i/4000 lie above the claimed t_n and fall to it (n = 5: 3.02130493, 3.02049400, 3.02048515 against 3.02048507); own G the same for n = 15, 16, 20 with nodes 1 + i/20000 (within 10^-5) |
| 4, formula (2): the substitution in the formula of Izergin and Korepin | the algebra of the substitution, yes. The formula itself is cited | own A, B: all ASMs of order <= 6 from the definition (1, 2, 7, 42, 429, 7436), A_3, A_4, A_5 as printed, and (2) with fractions at rational points, also for c < 1 and at x = 0; cross-check: the author's E_n against W_n from derivatives at 5 random rational points for each n = 3..14 |
| (4.1), (7.4) at c = 1 | yes. (7.4) is the recurrence of the Meixner-Pollaczek polynomials, so it does not need Izergin and Korepin | own E: (4.1) for k <= 20; num P |
| 5, the certificate for n <= 14, (5.1) | yes; verify.py read line by line (`positive`, `coefficients`, the brackets) | own E: the zeros s_n, n <= 14, to 8 decimals from the matrices M_n(t) alone, and their strict decrease; cross-check: `positive` on 14 polynomials of known sign and 300 random ones (it never accepted a polynomial that is not positive), and the certificate done again with Sturm sequences of sympy for all n <= 14 |
| 6, Lemma A (Polya) and (6.1) (i), (ii) | yes, with the Wronskian identity and the case of one exceptional point | num N: (6.1) exactly at t_3 = 8 and t_4 = 4; own D |
| t_3 = 8, t_4 = 4 from the definition | the argument why such a certificate proves positivity, yes. The polynomials themselves only by program | own D: after a_i = u + v_1 + ... + v_i, det * (product of the denominators) / (product of (a_i - a_j)^2) has only coefficients >= 0 and no term in u alone at t = 8 and t = 4; for n = 3 also in the symmetric form, where the only negative term is -2166 (abc)^2 and the arithmetic-geometric mean covers it; at t = 8.01 and 4.01 the coefficient of the pure power of u is negative |
| 7, f_0, (7.1), (7.2), (7.3), real and even | yes | num O, P: my series for f_l against direct integration of (7.1); f_0 = (sinh a / a) f_t; (7.2); (7.3) |
| 8, Lemma 1: Christoffel's formula, W^new, (8.0), (a), (b), (c) | yes | num P, at random points, 45 to 80 digits |
| 8, Lemma 2 and (8.1) | yes | num P |
| 9, Lemma 3: Cauchy-Binet, the sign of the determinant of derivatives, the passage to merged nodes | yes. The inequalities for distinct nodes are closed conditions and pass to the limit as ">= 0". Strictness comes after, from W W'' - W'^2 = -W_(k+1) W_(k-1), abs(W') <= C W and the expansion for large x | num Q: stages 1 to 3, r in {1.5225, 2.5, 6, 20}, 7 points each |
| 9, Schoenberg's theorem as quoted | read in Khare, Theorem 1.5 (see sources). Only the direction "alpha >= p - 2 gives order p" is used, with alpha = 2l and p = 2l + 2, the equality case | num R: all sampled minors of cos^(2l)(theta/2) of order <= 2l + 2 are >= 0, and a minor of order 2l + 3 is negative, l = 1, 2 |
| 10, (10.1) to (10.4), the ranges of the indices | yes | chain K: the start for every order 15..99 |
| 11, the start M >= n + 7, one step, (11.2), monotone in r, the lower bound for r | yes; `chain`, `form_is_negative`, `moments`, `below_cosh`, `exp_up` of verify_chain.py read line by line | chain K, L with `--all`: all 85 orders 15..99 with fractions rounded outward. The recorded radius R gives bounds that stay positive down to the stage 1, and R < r_n by a negative leading minor of M_n(2c), c <= cosh(pi/R), by exact elimination. n = 14 fails, as the proof says |
| 11, bounds against the true numbers | - | num T: the true alpha_k and b_k lie inside (11.1) for n = 15, r = 12.0333 and r = 40, at the stages 25, 3, 1 |
| 12, (12.2), the start at n + 6, the sums Q and Q', B <= 6/5, the recursion for E_k, (12.3), the bounds beta+ and beta- | yes, every estimate, the ones between the stages n + 6 and N + 6 too | chain J: the constants computed again. At the stage N + 6 for all n >= N: lambda >= 0.918113, Lambda <= 1.082960, beta <= 1.023484, gamma <= 0.098825. At the stage 1: lambda = 0.142065 (> 0.14), beta- = 0.959673 (> 0.959), beta+ = 1.029968 (< 1.031). chain J2: n = 101, 103, 137, 200, 272, 500, 1000, 3000 step by step, each inside the closed bounds |
| 12, J, Perron-Frobenius, r_n > eta n | yes; `uniform` of verify_chain.py read line by line | chain J: the factor 0.86646 > 0.866 > 0.84 = eta. num S: at n = 100, 4 b_k/(k(k+1)) in [0.98927, 0.99987] at r = 84, and the largest eigenvalue of J is 92.98 (r = 84), 93.09 (r = 95), 93.27 (r = 130); at n = 15 it crosses r exactly at r_15 = 12.0334302946 |
| 13, Proposition, also at t = 2 + s_n | yes | own G: W_k(x) > 0 for k <= n on a grid just below 2 + s_n, and just above only W_n fails, at x = 0; n <= 10 and 15, 16, 20. Kernel matrices positive definite for random nodes just below 2 + s_n, n = 3..8 (F) and 15, 16, 20 (G) |
| 13, Theorems 1, 3, 4 | yes | Theorem 3 and total positivity at t_3, t_4: num N, own D |
| 13, Theorem 2 | yes, as an argument with O(1/n). I did not compute a constant C | num S only (numbers at n = 100). This is evidence, not a check of the limit |

Floating point appears only in `..._fable_num.py` (mpmath, 45 to 80 digits). What it shows is evidence. The other programs use whole numbers and fractions.

#### The constants of sections 11 and 12, computed again

- With N = 100 and eta = 21/25 the computation closes. With N = 70 it fails, with N = 80 it works. With eta = 9/10 and with eta = 3/5 it fails. So the pair (100, 21/25) is not tight, and a wrong pair is noticed.
- The least lambda at the stage 1: n = 15: 0.0514, 16: 0.0917, 17: 0.1266, 18: 0.1563, 24: 0.2755, 40: 0.4057, 99: 0.4912. All positive. The margin at n = 15 is the smallest.
- The recorded radii are true lower bounds: for every n in 15..99 a leading principal minor of M_n(2c) is negative at c = cosh(pi/R) rounded up, with exact arithmetic.

#### What I only read

- check_lemmas.py: the docstring and the list of functions. I ran it and its self-test.
- search.py and test_problem.py: run through pytest only.
- The controls of the folder: the list of files only.
- STATEMENT.md, RESULT.md, claims.toml, result.json, chain.json, the entry in status.toml, account A's note in COLLAB.md.

#### What I did not check

- Kwong and Dever (1990): the publisher answered 403. So I did not compare the definition of t_n, Theorem 2 of p. 89, or the question and the conjecture of p. 89 with the paper. I read only the abstract of the report ANL-87-31 at OSTI. It agrees with t_2 = infinity, t_3 = 8, t_4 = 4, t_5 < 3.02048507, t_6 < 2.62120330.
- Kwong (1988), Schoenberg (1955) in the original, Izergin, Coker and Korepin (1992), Bhatia and Drissi (2005), Simon (2014, 2016), Bondesson and Simon (2018), Eriksson (2026): not opened.
- Formula (2) for n >= 7 against alternating sign matrices that I listed myself. For 7 <= n <= 14 I compared the author's polynomials with my determinants of derivatives at 5 points each; the author's way of counting I read and tested for n <= 6 only.
- The statement of RESULT.md that the certificate of section 5 also holds for n = 15.
- The bounds of section 12 against true numbers for n >= 100 away from x = 0, and for any n > 100.
- Lemma A and the limit steps of Lemma 3 by a program (by hand only; numbers for l <= 3).
- The closing remark of section 14 (alpha_k <= (k+1) T and b_k <= k(k+1)/4). It is marked as unproved and is not used.
- `make check`, `conjecture-lab check`, CI, Lean. No Lean proof exists and none was started.
- Novelty.

#### Sources I opened

- A. Khare, "Multiply positive functions, critical exponent phenomena, and the Jain-Karlin-Schoenberg kernel", arXiv:2008.05121v2, pages 1 to 6, 13, 18, 19, 22, as extracted text, 2027-01-01. Theorem 1.5 (Schoenberg 1955, Theorems 4 and 5): W = cos on (-pi/2, pi/2) and 0 elsewhere; for alpha >= 0 and a whole number p >= 2, W^alpha is totally nonnegative of order p if and only if alpha >= p - 2. The extracted text does not let me tell ">=" from ">" with certainty. The abstract says that order p fails for alpha < p - 2. The equality case, which the proof uses, also follows from the case alpha > p - 2 by continuity of the minors in alpha (my argument).
- OSTI, record 6197025, the abstract of Kwong and Dever, ANL-87-31, https://www.osti.gov/biblio/6197025, 2027-01-01.

#### Wrong records

`..._fable_wrong_records.py` runs the author's two verify scripts on 62 records of mine, none of them in `controls/`. All 55 wrong records were rejected (exit 1). All 7 true variants were accepted (exit 0).

- verify.py, rejected: the zero of order 5 moved by one unit up or down; a bracket whose lower end is the zero itself (n = 3); the second zero 6 in place of the first (n = 4); 9, 8.0 or 21 digits; a zero as a string; a bracket of three numbers; two orders exchanged; a wrong label; the zero of order 6 set to that of order 5; NaN; a repeated key inside a record; a "failing" t below t_5 (3.0204 and 3.02048506); t exactly 8 for n = 3 and exactly 4 for n = 4; t with an exponent, negative, with a space at the end, with full-width digits, as a fraction string; a node 0; a node as a float; orders that fall; wide nodes at 8.001; a repeated node; 15 nodes; a list in place of the record; the full record with the zero of order 14 moved up and that of order 13 moved down.
- verify_chain.py, rejected: radius 12.0335 for n = 15, 12.9405 for n = 16, 16.6 for n = 20 (each just above r_n); radius 10 for n = 15 and 60 for n = 99 (too small for the chain); a radius as a string; three numbers; a wrong label; one order too many; 5 or 13 digits; the ratio 87/100, 22/25, [21, 25.0], a negative pair, 21/2500, three numbers; "from" 1001, 60, 16, and as a string; a repeated key; an extra key.
- Accepted, and rightly: a short record; other nodes for n = 5 at 3.0205; nodes in falling order; the recorded chain; radius 12.0334 for n = 15 and 83.16 for n = 99; the ratio written 42/50.

#### Errors, gaps and wording points

None of these is a false step of the proof.

1. **Record, to repair.** Section 4 rests on the determinant formula of Izergin and Korepin. PROOF.md names "Izergin, Coker and Korepin 1992" without journal, and STATEMENT.md does not list it under Sources and does not say whether it was opened. AGENTS.md asks for both. From memory it is J. Phys. A 25 (1992) 4315-4334; I did not open it, so account A must check this. What rests on it: that E_n is the polynomial of alternating sign matrices. I confirmed (2) exactly for n <= 6 from my own list of matrices. The chain for n >= 15 uses (2) only at x = 0, to name the zero, and at c = 1.
2. **Wording, section 9.** The theorem is quoted "for alpha > 0". The proof uses the equality case alpha = p - 2 = 2l. One sentence saying so, and that only the "if" direction is used, would help. The theorem is known to the author and to me only through Khare.
3. **Wording, Theorem 4.** "Totally positive of order n" does not say whether minors are > 0 or >= 0. The proof covers both readings: nonnegative minors give 2c <= 2 + s_n, and 2c <= 2 + s_n gives positive minors. Say so in the statement.
4. **Wording, section 12.** "beta- <= 1" is used only in the sum between the stages n + 6 and N + 6. It holds there. A reader may look for it elsewhere.
5. **Section 14** says that the estimates of section 12 between the stages n + 6 and N + 6 are not checked by a program. They are correct: I checked them by hand and, for eight values of n, step by step with fractions.
6. **Run times in RESULT.md** (15 s, 5 s, 7 s, 3 s) are from another machine. Here, with two other reviews running, they were 126 s, 37 s, 46 s and 33 s of wall time.
7. **The claim in status.toml** says "not yet reviewed". It and `reviewed_commit` are for account A to update; I changed no file of the repository.

#### Commands, outcome, run time

Run in the checkout, 2027-01-01, Python 3.13 through `uv run --no-sync`, on a machine shared with two other reviews (wall times).

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python problems/kwong_definite_solutions/verify.py` | exit 0, 2 CLAIM lines | 126 s |
| `uv run --no-sync python problems/kwong_definite_solutions/verify_chain.py` | exit 0, 2 CLAIM lines | 37 s |
| `uv run --no-sync python problems/kwong_definite_solutions/check_lemmas.py` | 9 times "ok" | 46 s |
| `uv run --no-sync python problems/kwong_definite_solutions/check_lemmas.py --self-test` | 10 wrong variants noticed | 33 s |
| `PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest -p no:cacheprovider -q problems/kwong_definite_solutions` | 59 passed | 70 s |
| `uv run --no-sync python <out>/kwong_definite_solutions_fable_own.py` | 256 checks, 0 failed | 52 s |
| `uv run --no-sync python <out>/kwong_definite_solutions_fable_chain.py` | 73 checks, 0 failed | 5 s |
| `uv run --no-sync python <out>/kwong_definite_solutions_fable_chain.py --all` | 304 checks, 0 failed | 10 min 51 s |
| `uv run --no-sync python <out>/kwong_definite_solutions_fable_num.py` | 171 checks, 0 failed | 3 min 34 s |
| `uv run --no-sync python <out>/kwong_definite_solutions_fable_wrong_records.py problems/kwong_definite_solutions` | 62 records, 0 with a wrong outcome | 83 s |
| `PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python <out>/kwong_definite_solutions_fable_crosscheck.py problems/kwong_definite_solutions/verify.py` | 117 checks, 0 failed | 8 min 7 s |

`<out>` is the folder of this review. Each of my programs has wrong variants of its own that must fail, and they do (for example t = 8.01 for n = 3, the order n = 14 in the chain, N = 70, eta = 9/10, a minor of order 2l + 3).

Three mistakes of my own came up on the way and were repaired in my programs, not in the proof: a rounding loop that did not end, a wrong variant that was in fact true at T = 1/2, and an eigenvalue count on the wrong side that first gave a false alarm at r_15.

Not run: `make check`, `uv run conjecture-lab check`.

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran two of the reviewer's four programs again (`_fable_own.py`: 256 checks, and `_fable_chain.py` without `--all`: 73 checks, both exit code 0; the long runs `--all`, `_fable_num.py` and `_fable_crosscheck.py` were not run again), copied all four to `docs/review-d/`, copied the reviewer's program to `docs/review-d/kwong_definite_solutions_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to ef32c36d5602a0b6a21e0ba68623dca17b16b9d9, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- To show that all polynomials e_(n,k) with k >= 1 are positive on [0, s_n] for every n: no proof found. The proof for n >= 15 does not use them.
- To show α_k <= (k+1)T and b_k <= k(k+1)/4 at every stage of the chain (PROOF.md, section 14), which would shorten section 11: true in all tests. It would follow if e_k and α_k did not decrease in k. That is open.
- The bounds of section 11 fail for n <= 14, and those of section 12 with η = 21/25 fail for N = 70 (they still work for N = 80).
