# Result: Distance to the normal matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): there is a constant c > 0 with dist(A)^2 <= (1 - c) dep(A)^2 for every n and every complex n x n matrix A. The known gain was of the order 1/n: n/(n(n - 1) + 2), which is more than 1/n, for every n >= 3, and about 1.27/n for large n (both Laszlo 2003). The proof is self-contained up to textbook facts.
- **The size of c:** it was not worked out. The proof gives a very small number, at most 1/81000, so for small and medium n the known bounds are better.
- **The best constant is at most 3/8** (Proposition 2): by a matrix of order 5, the cyclic one with the entries 1, 1, 1, 1, 4. The reduction is a written proof. **By program, in CI, with whole numbers:** the inequality that it leads to.
- **For n = 2** dist(A)^2 = dep(A)^2/2 for every A (Proposition 2, written proof).

Every claim is at novelty level `none`: papers of Gabriel and Friedland on the same problem were not opened (two of Dazord were, on 2027-01-01, and do not answer it), and the usual review databases were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, one core, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The certificate for 3/8, in whole numbers | `uv run python problems/normal_matrix_distance/verify.py` | under 1 s |
| The steps of the proofs on examples, floating point | `uv run python problems/normal_matrix_distance/check_lemmas.py` | 13 s |
| 14 wrong variants, all noticed | `... check_lemmas.py --self-test` | 10 s |
| Writes result.json again | `uv run python problems/normal_matrix_distance/search.py` | 1 s |
| Controls: 3 good, 30 bad | `uv run conjecture-lab check` | |

No program checks Theorem 1 itself. The proof was written by account A and reread line by line on the same model; the repairs of that reading are part of the text.

## Review

**PROOF.md changed after the reviews below (2027-01-01, account A, a second time on that day), and this change was reviewed by account D on the same day (next paragraph):** 4.2 has the reason for the bound of the singular values of a product, and section 8 names the min-max formula. No theorem changed.

**Review of this change by account D, 2027-01-01** (model `claude-fable-5-2`; no helper; correctness only, novelty not judged). Read: the change to the proof file on the branch `fm/a-proof-wording-5`, commit 4e8b1bdfd7bc62a9e4ccac92630df995e0ce3890, which is the `reviewed_commit`; the rest of the file is as it was read before. **The change holds.** Derived again: from s_k(C) = min over subspaces W of codimension k - 1 of max over unit v in W of |Cv| one gets s_k(BC) <= ||B||_oo s_k(C), and with the adjoint s_k(BC) = s_k(C*B*) <= ||C||_oo s_k(B); so s_k((X - 1)*TX) <= 2 s_k(TX) <= 2 s_k(T) and s_k(T(X - 1)) <= 2 s_k(T), as 4.2 says. Section 8 names the formula. Nothing computed.

**PROOF.md changed after the reviews below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** in 4.2 the bound of the singular values is stated for each of the two terms, and the inequality for the sum of the first singular values of Q has a short proof in place of a quotation. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence himself and ran the helper's program again (it is not in the repository, imports nothing from `problems/`, and ended with OK). The review is for correctness only and does not judge novelty. Commit read: `cdc7c246d4a3258862146c3862dd983fba371e82`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the text of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand. 4.2, first change: s_k(ABC) <= ||A|| s_k(B) ||C||, so (X - 1)*TX has k-th singular value at most 2 * s_k(T) * 1 and T(X - 1) at most s_k(T) * 2; the old product of the two norms fitted only the first term. Second change: <Y_h,Q>/h is the real part of the sum over j of <Q b_j, a_j>, and <Q b_j, a_j> is the sum over i of s_i(Q) <b_j, y_i> <x_i, a_j>; c_i <= 1 by the Cauchy-Schwarz inequality over j and Bessel's inequality for the orthonormal b_j and a_j; the sum of the c_i is at most n_h by the Cauchy-Schwarz inequality over i and Bessel's inequality for the y_i and x_i; and for numbers 0 <= c_i <= 1 with sum at most n and s_i that do not grow, the sum of s_i c_i is at most s_1 + ... + s_n, because the sum over i <= n of s_i (1 - c_i) is at least s_n times the sum over i > n of c_i. The next display uses only this inequality, and von Neumann's trace inequality is used nowhere else in the file (searched), so section 8 is right to drop it. Computed (helper's program, run again): the last step exactly on 20,000 cases; the other steps on random matrices in floating point, which is evidence only. Point for account A, wording only: s_k(AB) <= ||A|| s_k(B) is used without a reason and is not in the list of section 8; it is standard.

**PROOF.md changed after the reviews below (2026-12-31, account A), and the change was reviewed by account D on 2027-01-01 (next paragraph):** 4.2 has the reason for the bound of the trace norm and names the trace inequality of von Neumann, 1.1 says that the least distance is attained, and the start says what Laszlo 2003 already has. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence before the helper's report came in, and ran the helper's program again. The review is for correctness only and does not judge novelty. Commit read: `58dbbe103a130ca412ee44f3ffe78632e108702a`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the text of the review below, and the text around each changed place; the rest was not read a second time. **The change holds.** Derived again by hand. 1.1: U -> ||diag(U*AU)||^2 is continuous on a compact group, so the largest value and with it the least distance are attained. 4.2: rank(X - 1) <= 6N; the k-th singular value of each of the two terms is at most 2 s_k(T); a matrix of rank at most 6N has as trace norm the sum of its first 6N singular values, which gives 14 t(Lh); von Neumann's inequality |tr(Q*Y)| <= sum s_i(Q) s_i(Y), with both lists in falling order, gives h (s_1(Q) + ... + s_(n_h)(Q)) >= <Y_h, Q>, and the sign is right because the real part is at most the modulus. Compared with the source by the helper (L. László, Math. Inequal. Appl. 6 (2003) 223-228, all six pages, in the copy that an earlier review had saved): x_n^(1) = n/(n(n - 1) + 2) for n >= 3 and the constant 1.27 are there as the new sentences say. By the helper's program (`docs/review-d/normal_matrix_distance_fable_change3.py`, 6,256 checks; **floating point** with numpy, so evidence only, and fractions for László's formula): 128 cases of X = VP of the orders 6 to 40 for the rank, the singular values (largest ratio 1.81 against the bound 2) and the trace norm; von Neumann's inequality on 1,200 pairs. Two remarks on wording, neither touches a theorem. (1) 4.2: the printed bound "||X - 1||_oo ||X||_oo s_k(T)" fits the first term, (X - 1)* T X. The second term, T(X - 1), has no factor X, and its bound is ||X - 1||_oo s_k(T). The two agree when P is not 0; if P = 0 the printed product is 0 and the sentence is false as printed (32 such cases in the program). The bound 2 s_k(T), which is all that is used, holds for both terms in every case. (2) 4.2: von Neumann's inequality is stated with the letter X, which is VP a few lines above. Limits: von Neumann's inequality was stated from memory and tested in floating point; no source was opened for it. Barrlund 1998 and Friedland 2002 were not opened.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that worked from the files on its own; the reviewer checked each of its findings against the text and ran its program and a sample of its records again. The author is account A on another model. The reviewer re-derived every step of sections 1 to 7 by hand, read the two sources, read `verify.py` line by line, wrote a program and fed `verify.py` 19 records. This is a review of correctness, not of novelty.

Commit read: 22fec59447d02bb167b8b730801339713cb01700, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found in Theorem 1, the Corollary, Proposition 2 or Lemmas 1 to 3, and every printed constant is right. Three short reasons are not written out (points 4 to 6), and three sentences of the record on what was known say less than the source does (points 1 to 3). No program checks Theorem 1 for all n; the verdict on it rests on the reading by hand.

| Statement | By hand | By program (R: the reviewer's, floating point unless said; H: the helper's, with fractions unless said) |
| --- | --- | --- |
| 1.1: (1.1), the Schur form, the scaling to norm 1 | yes | H: orders 1 to 4, with equal eigenvalues, nilpotent and normal matrices |
| 1.2: (1.2), products, the dilation | yes | R: (1.2) for gamma, k, g and (1 - g(lambda z)) gamma with the norms 1, K_0, 1, K_1 lambda, six Schatten norms, random and structured matrices of the orders 12 and 40 |
| 1.2 (a), (b): the density of k, K_0 = (pi/2)^(1/2), the exchange of the integrals | yes | R: the integral at four points, and the total variation |
| 1.2 (c): (1.3) with K_1 = 7/2 | yes: 1/2, 11/4, 3.394 < 3.4 | R: the two integrals for four lambda, and the norm itself from the Fourier transform, which is about 2.0 lambda |
| 1.3: (1.5), h_4 <= 1 + 2^(1/2), h_8 < 5.1, C_p = 1 + 2 h_p, p = 4/3 by duality | yes | R: (1.5) for orders 20 to 400; the ratio is at most 1.54 (p = 4) and 2.32 (p = 8) on the examples; (1.4) for the four p. H: orders up to 24 |
| 1.4: the integral 4z/\|z\|, the renumbering, (1.6) | yes | R: the norms 2 C_p and pi C_p of the two multipliers and (1.6), four p, eigenvalues in general position, on a circle and repeated |
| Section 2: (2.1) to (2.3), Lemmas 1 and 2 | yes | R: 618 lists of singular values, the least mu met is 0.0022 against 1/1350; Lemma 2 on 40 matrices. H: 69 lists, with fractions |
| Section 3: the middle term, (N) or (F) | yes | R: 8 matrices with one good scale, (F) in 6 of them |
| 4.1: the shift of the grid, G' | yes | H: the probability tau(x) tau(y) |
| 4.2: the construction, (i) to (iii), (4.1) | yes, with the reasons of points 4 and 5 | R: carried out for one good scale on 2 matrices in case (N): U_1 is unitary, keeps the cells, and the sums of singular values and (4.1) hold |
| 4.3 to 4.5: (4.2) to (4.6) | yes | R: (4.2) to (4.5) and the gain on the same matrices. R, H: 27/1024 - 185/16000000 - 9/1000 >= 1/60 and the other numbers, with fractions |
| 5.1, 5.2: (5.1) to (5.3) | yes | R: the identity [D, R_h] = Delta(f_h o Y_h), (5.1) and (5.2) with the constants of section 1, (5.3) |
| Lemma 3, steps 1 to 4 | yes; the constants do not depend on n, see below | R: (5.4) for three factors, the double integral of step 1, the powers in (5.5) and (5.6), and the sums of the weights over 15 scales and 131 values of l, each at most 3.37. The inequality of the lemma itself was not run on matrices |
| 5.4, section 6, the Corollary | yes | R, H: the arithmetic, with fractions |
| Proposition 2 (a) | yes | R: the formulas for 60 matrices of order 2, and a search for the best basis for 12 of them. H: a normal matrix at dep^2/2 for 40 matrices |
| Proposition 2 (b), 7.2 | yes | R: A^5 = 4, dep(A)^2 = 11.29; the best basis that a search found has the sum 12.80, below Y = 12.9012. H: the certificate again with its own code, and (7.1) at 3002 points |

Why the constants of Lemma 3 do not depend on n: they are built from K_0, 1/kappa, the C_p of (1.4), pi^2 C_p^2 of (1.6), and geometric sums over the scales and over l. The reviewer went through steps 2 and 3 for each of the two weights and each of the three indices held fixed, and found each sum bounded by an absolute number.

Errors and gaps:

1. A remark on the record, not on the proof. STATEMENT.md, Verdict: "the bounds above already have x_n > 1/n for n = 3, 5, 6, 7 and for large n"; RESULT.md: "somewhat more for n = 3, 5, 6, 7 (Barrlund 1998), and about 1.27/n for large n"; `status.toml`: "Known before: larger gains for n = 3, 5, 6, 7 (Barrlund 1998) and about 1.27/n for large n (Laszlo 2003)". The source gives more: the Theorem on p. 226 of Laszlo 2003 with k = 1 gives x_n = n/(n(n - 1) + 2), which is larger than 1/n for every n >= 3, and the table on p. 227 has 3/8, 2/7, 10/43, 15/76, 21/124, 84/559, 42/313 for n = 3 to 9, which is above Barrlund's values for n = 5, 6, 7. All of these are of the order 1/n, so "the known gain was of order 1/n" stands. The sentence quoted from p. 223 is the question that the paper itself then answers by this formula. Whether one constant serves for all n is asked in neither source; STATEMENT.md says that the target is a remark and not a numbered conjecture.
2. A remark on STATEMENT.md, Sources opened: "the abstract gives liminf n x_n >= 1.2707". The abstract holds no number. "c_1 ≈ 1.27" is in the introduction (p. 223) and the lower limit is the Corollary on p. 228.
3. A remark on `claims.toml`, claim `order_two`: "elementary and probably known; no source was looked for". Laszlo 2003, p. 225, prints the equality for upper triangular matrices of order 2, without a proof, and that is the statement by Schur's form. Barrlund 1998, p. 306, gives a normal matrix at the distance dep(A)^2/2 and calls the case n = 2 well known.
4. A small gap, 4.2: "Each of the two terms has trace norm at most 2 (sum of the 6N largest singular values of T)". The reason is not written: the term has rank at most 6N, and its k-th singular value is at most ||X - 1||_oo ||X||_oo s_k(T) <= 2 s_k(T). With it the sentence holds.
5. A small gap, 4.2: "The matrix Y_h/h is a partial isometry of rank n_h, so h (s_1(Q) + ... + s_{n_h}(Q)) >= <Y_h,Q>". This is the trace inequality of von Neumann (or Ky Fan's maximum principle). It is not named, and section 8 does not list it among the standard facts.
6. A small gap, the first display: "dist(A) = min". That the least distance is attained is not said. It follows from (1.1), as the unitary group is compact.
7. Remarks. In 1.2 (c), "For 0 < lambda <= 1": the condition lambda <= 1 is not used. In 5.1, "Let 0 < beta <= 1": beta <= 1 is not used either. In 1.3 the recursion needs h_p to be finite, which holds as it is the norm of a linear map on a space of finite dimension for each n, and the inequality is then one for a single number; C_2 = 3 is not the best value (H has norm 1 for p = 2), which does no harm.
8. A remark on what the programs cover. With the constants of the text, a matrix with two good scales has an order above 50,000 in the reviewer's count, so neither program of this review carries out 4.2 for two scales or the inequality of Lemma 3. The author's `check_lemmas.py` does both (order 472 with the scales o L^m, and order 62 with L = 3); the reviewer ran it (exit 0) and did not read it.
9. For the matrix of order 5, 8/5 times the cyclic shift is normal and at the squared distance 36/5. So 7.0988 <= dist(A)^2 <= 7.2, and this matrix cannot give less than 0.3625 for c, as RESULT.md says under Dead ends.

`verify.py`: read line by line. The record holds 3 to 7 positive whole weights, not all equal, a bound p/q between 0 and 1, a scale s, whole numbers y_i and a symmetric whole matrix G, each at most 10^9 and each key once. The script asks that G is positive definite (by an elimination without fractions), that (sum y_i x_i^2)(sum x_j^2) - s (sum w_i x_i x_(i+1))^2 - m^T G m has no negative coefficient, and that S - Y >= (1 - b)(S - n P^(1/n)), by raising both sides of the equivalent inequality to the power n. Sound for the line it prints, given 7.2. It asks for positive definite where semidefinite would do, which only refuses more. It prints the bound of the record, so that the bound is 3/8 is a matter of result.json. It says nothing about Theorem 1.

Sources. The reviewer read L. Laszlo, Math. Inequal. Appl. 6 (2003) 223-228, in full, and of A. Barrlund, Math. Inequal. Appl. 1 (1998) 305-318, the pages 305 to 309 and the statements of Theorems 2 to 6, both in the journal's own copies. The sentence quoted from p. 223, the inequality (1') that defines x_n, the conjecture on p. 306 and the numbers 3/8, 71/342, 217/1184, 9393/64921 are as STATEMENT.md gives them. **Not opened:** the papers of Gabriel, Dazord and Friedland, Laszlo's papers of 1991, 1998 and 2004, Elsner and Paardekooper 1987, Ikramov's papers, Davies 2007, the book of Gohberg and Krein, and the arXiv papers that STATEMENT.md lists.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program (numpy, floating point; the constants with fractions) | `uv run python docs/review-d/normal_matrix_distance_fable_own.py` | 34 checks, 0 failures, 3 s |
| The helper's program, with 33 wrong variants | `uv run python docs/review-d/normal_matrix_distance_fable_check.py` | 87 checks, 0 failures, 2 s |
| `verify.py` on 16 wrong records of the reviewer: the bound 3714/10000 and 1/3; the last weight 5; y_0 or y_2 less by 100; one entry of G more by 100, two more by 700; G with the signs turned; G = 0; the scale 9000; the weights turned; the weights alone doubled; a float in the bound; the bound 0; every y_i more by 3000; a weight `true` | `uv run python problems/normal_matrix_distance/verify.py <record>` | exit 1 each |
| `verify.py` on 3 true records of the reviewer (the bound 3715/10000; the bound 1/2; weights times 2 with y and G times 4) | the same | exit 0 each |
| `verify.py` on the helper's 75 records (55 wrong, 19 true, one path that does not exist); the reviewer ran 9 of them again | the same | exit 1, 0, 1 as expected |
| The folder's programs | `uv run python problems/normal_matrix_distance/check_lemmas.py`; `... verify.py` | exit 0 each |

Read in part: STATEMENT.md (down to the Verdict), `claims.toml`. Not read: `check_lemmas.py` and `search.py` (the helper read both, after its own program was done), `test_problem.py`, the controls. Not checked: Theorem 1 by any program for a matrix with two or more good scales under the constants of the text; the norms of the multipliers and (1.3) other than by hand and in floating point; a value for C_0 or c; whether the papers that were not opened hold the result.

## Dead ends and open points

- The best constant c is open. Local searches found matrices whose best known normal approximation has the gain 0.3957 (n = 3), 0.3689 (n = 4), 0.3472 (n = 5), 0.3495 (n = 6), 0.3375 (n = 7), which suggests that c is below 0.338. A proof of such a bound needs a lower bound for the distance, and only the 3/8 above has one. The certificate of verify.py cannot give much less for this matrix: a search found a unitary matrix with the
  gain 0.3625.
- An explicit c could be read off from sections 1 to 5 of PROOF.md, since K_0, K_1 and C_p are explicit there. It was not done.
- A short argument by compactness fails. If dist(A)^2/dep(A)^2 were close to 1, first-order conditions would hold only against rotations that are bounded in operator norm, and these do not determine T in the Frobenius norm. This is why the proof goes scale by scale.
- Rotations of two coordinates at a time give only a gain of order 1/n when T is spread out.
