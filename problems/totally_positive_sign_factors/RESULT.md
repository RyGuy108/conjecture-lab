# Result: Products of totally positive matrices with changed signs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, with whole numbers:** eight matrices of the orders 2 to 4, among them permutation matrices, a singular matrix and a Hadamard matrix, are written as products of three totally positive sign equivalent matrices. All minors of the factors are checked.
- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): this is possible for every real square matrix, singular or not, and three is the least number for every order n >= 2. That two do not suffice is due to Hershkowitz and Pinkus (their Example 3.3, for n = 2). In the products A = (S P_1)(S P_2)(S P_3 E) only the last sign matrix E depends on A.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and a book by one of the authors of the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The eight products | `uv run python problems/totally_positive_sign_factors/verify.py` | under 1 s |
| The construction on 279 matrices of the orders 2 to 5 (every rank from 1 on for the orders 2 to 4, only the ranks 1 and 5 for order 5), the facts (ii), (iii) and (v), Lemma 1, and the case of two factors on random examples, with fractions | `uv run python problems/totally_positive_sign_factors/check_lemmas.py` | 11 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls | `uv run conjecture-lab check` | |

The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** the proof of (iii) has the start of the induction and says what the minors of the direct sum are. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence himself and ran the helper's program again (it is not in the repository, imports nothing from `problems/`, and ended with OK). The review is for correctness only and does not judge novelty. Commit read: `dcc44d275b58b2cb0f9090dc2dee6eac3e18f24b`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the text of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: B_1 = (1) has the property in (iii), so the induction starts; for the direct sum, if exactly one of a and c contains 1 the minor has a row or a column of zeros, if both do it is 1 (for a = c = {1}) or, by expanding along the first row, the minor of B_(n-1) on the other rows and columns, and if neither does it is a minor of B_(n-1). So under the hypothesis no term in the formula of Cauchy and Binet is negative. Computed (helper's program, run again, whole numbers, n <= 7): the product formula, the sentence on the minors of the direct sum, and all 4,698 minors.

**PROOF.md changed after the reviews below (2026-12-31, account A), and the change was reviewed by account D on 2027-01-01 (next paragraph):** section 1 has proofs of (iii) and (v), and (v) is now only for the diagonal and the leading principal minors, which is all that is used; the brackets in section 2 are right one by one; Lemma 2 says why X exists. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence before the helper's report came in, and ran the helper's program again. The review is for correctness only and does not judge novelty. Commit read: `a259f3ff94e418cf3a778826400aade884fdf948`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand. (iii): a minor of I + N on the rows b and the columns c is 1 if each c_i is b_i or b_i + 1, and 0 otherwise; B_n = (1 ⊕ B_(n-1))(I + N) entry by entry, the first row and the first and last columns included, and the factors in this order; by Cauchy and Binet no term is negative and one is positive in each of the three cases, with c increasing, c_i in {b_i, b_i + 1} and c within 1, ..., n because a_1 > 1 there. (v): if a diagonal entry of a totally positive M is 0, the two minors of order 2 and the four zero patterns give a block of zeros in the rows i, ..., n and the columns 1, ..., i, so M is singular; for invertible M the Schur complement of m_11 is totally positive and invertible, and the induction gives positive diagonal entries and positive leading principal minors. **The weaker (v) is all that the rest of the proof uses:** the reviewer read every line of PROOF.md for it, and (v) is used only in section 3, for c_11, c_22, b'_11, b'_22 > 0 (diagonal entries of invertible totally positive matrices) and for the leading principal minor of order 2 of B'. "X." is right (a product of polynomials that are not 0 does not vanish on an open set), "Y." is right by (i) and (ii), and the three brackets of section 2 multiply out to A = (S P_1)(S P_2)(S P_3 E). By the helper's program, with exact arithmetic (`docs/review-d/totally_positive_sign_factors_fable_change3.py`): all 4,699 minors for n <= 7, the third case 804 times; with c = b in the third case the first factor is 0 every time, so the shift is needed; (v) on 4,995 totally positive matrices, 931 of them invertible; the other order of the factors is not B_n for n >= 3. One remark on wording: the proof of (iii) leaves the start B_1 = (1) and the sentence that a minor of 1 ⊕ B_(n-1) is a minor of B_(n-1) or 0 to the reader. Limits: that P_1, P_2, P_3 are totally positive was checked by hand only. The sentence that (iii) and (v) are known was not compared with a source; no step rests on one, since both are now proved in the file.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that worked from the files on its own; the reviewer checked each of its findings against the text and ran its program and a sample of its records again. The author is account A on another model. The reviewer re-derived every step by hand, read the source in full, read `verify.py` line by line, wrote a program and fed `verify.py` 17 records. This is a review of correctness, not of novelty.

Commit read: 405d3ccf275802e77b19b706e900c4ae0dcae794, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found. Two facts of section 1 are given without a proof and without a source that was opened (points 1 and 2); both are true, and what the proof needs of them was proved again for this review.

| Statement | By hand | By program (R: the reviewer's, H: the helper's), with fractions |
| --- | --- | --- |
| The minors of S M S | yes | R, H: random matrices of the orders 2 to 4 |
| (i), (ii) | yes; (ii) needs det M > 0, which follows from det M >= 0 and M invertible | R: 300 invertible TP matrices of the orders 2 to 4, and M^(-1) without the signs is TP for none of them. H: 1,066 matrices |
| (iii) | yes, by the induction of point 2 | R, H: every minor of the matrix of the binomial coefficients, orders 1 to 6 |
| (iv) | yes | R: the matrix of the C(i + j, i) is strictly TP, orders 1 to 6. H: two other examples, orders 1 to 5 |
| (v) | what section 3 uses of it, see point 1 | R: 300 matrices. H: all 29,317 invertible TP matrices with entries up to 12, 3, 2 of the orders 2, 3, 4 |
| Lemma 1: the minors of L_2, the expansion of L_1[a\|b], the zero minors | yes | R: 252 matrices L of the orders 1 to 5; with t = 1/1000 the statement fails for 151 of them. H: 274 |
| Lemma 2, (1) | yes | R: 2,960 sets of independent columns. H |
| Lemma 2: X, then E, then Y; the sum for Z[K\|K]; the leading term | yes; the order of the three choices is right, and no limit of matrices is taken | R: Z[K\|K] > 0 for 166 matrices; with E = I it cannot be reached for 30 of 40. H: both sides of each displayed formula, 137 matrices |
| Section 2: Z = L D U, the three factors, the product | yes | R: 10 named and 166 random matrices of the orders 2 to 5 and of every rank from 1; the product is A exactly and the three factors are TP. H: 137 matrices of the orders 1 to 5, and the matrix 0 |
| Section 3: the four equations, the four signs, the minor of order 2 | yes, for every n >= 2 | R: for 400, 120, 12 invertible TP matrices B of the orders 2, 3, 4 and all sign matrices, the second factor D_2 B^(-1) D_1 A D_3 is never TP; the same test finds a TP factor when A is replaced by I. H: the same for all B with small entries |
| The three factors of Example 3.3 of the source | yes | R |

Errors and gaps:

1. A gap of citation, section 1, "(v) The principal minors of an invertible TP matrix are positive." No proof and no source is given, and section 3 rests on it (c_11, c_22 > 0, b'_11, b'_22 > 0 and B'[12|12] > 0). The fact is true. Section 3 uses only diagonal entries and one leading principal minor, and for these a short proof is: (a) if m_ii = 0 in a TP matrix M, the minors of order 2 on the rows p, i and the columns q, i with p, q < i give m_pi m_iq = 0, and those with p, q > i give m_iq m_pi = 0; in each of the four cases row i is 0, or column i is 0, or M has a block of zeros with i rows and n - i + 1 columns or the other way round, so M is singular; (b) for m_11 > 0 the Schur complement of m_11 has the minors M[1, a | 1, b]/m_11, so it is TP and invertible, and induction gives all leading principal minors > 0.
2. A gap of citation, section 1, (iii): "for example the matrix of the binomial coefficients (Cryer 1973)". STATEMENT.md lists Cryer's papers as not read, and the reviewer did not open them either. In the source that paper is cited on p. 164 for another fact (a criterion with minors of rows and columns that follow each other). The fact is true: with N the matrix with ones just below the diagonal, B_n = (1 ⊕ B_(n-1))(I + N), and in the formula of Cauchy and Binet for B_n[a|b] every term is >= 0 and one is > 0 for b <= a (c = b if a_1 = 1 or b_1 > 1; else c is b with its first run 1, ..., p moved to 2, ..., p + 1). The helper wrote this proof and the reviewer went through it.
3. A remark, section 2, the display "A = X^(-1) S Z Y E = (X^(-1) S L_1)(L_2^(-1) D U_3^(-1))(U_4 Y E) = (S P_1)(S P_2)(S P_3 E)". The brackets of the middle are not the brackets of the right one by one: L_2^(-1) D U_3^(-1) = S P_2 S and U_4 Y E = P_3 E. The two products are equal, so nothing is lost.
4. A remark, Lemma 2. "So the open set of the strictly TP matrices contains an X for which these r minors are not 0" uses, without saying it, that the set is not empty and that a polynomial that is not 0 does not vanish on a non-empty open set (take the product of the r polynomials). "Y is TP by (ii)" uses (i) as well, for the product with the diagonal matrix.
5. A remark on STATEMENT.md, not on the proof. "where the number grows with n" (What is known) and "to a number that grows with n" (Target screen) are not in the source: Proposition 3.2 gives no number, and of its reference [7] the source says only that it has "a discussion on the minimal number of required factors". In the Verdict, "so the number is 3" holds for n >= 2; for n = 1 one factor is enough. PROOF.md and the claim say n >= 2.
6. A remark on RESULT.md. "The construction on 280 matrices of the orders 2 to 5 and of every rank": the reviewer replayed the random draws of `check_lemmas.py`; 279 of the 284 matrices are not 0, and for order 5 only the ranks 1 and 5 occur (two matrices each). For the orders 2, 3, 4 every rank from 1 occurs.
7. A remark on `check_lemmas.py`. It imports `search.py`, so it tests the construction with the code that makes the record. It tests the product, the three factors, (ii), (v), (1) and two factors on 300 random B; it does not compute (iii), the minors of L_1 and L_2 in Lemma 1 or the sum for Z[K|K]. The two programs of this review do.

`verify.py`: read line by line. For each of at most 50 entries it asks for a square matrix a of whole numbers of an order from 2 to 5, three matrices of that order of whole numbers, signs 1 or -1 and a scale [u, v] of positive whole numbers; it computes every minor of the three matrices by the sum over permutations and asks that none is negative, and that v (S P_1)(S P_2)(S P_3 E) = u a. No matrix may occur twice and [[0, 1], [1, 0]] must be there. Sound for the line it prints. It says nothing on two factors or on the theorem. A file that does not exist ends in a traceback, with exit 1.

Sources. The reviewer read the source, D. Hershkowitz, A. Pinkus, Electron. J. Linear Algebra 16 (2007) 162-170, in the journal's copy, in full: Definitions 1.2 and 3.1, the sentence of the abstract, the paragraph on p. 168, Proposition 3.2 and Example 3.3 are as STATEMENT.md and PROOF.md give them. Section 3 of PROOF.md carries the argument of Example 3.3 over to every order, as it says. **Not opened:** Cryer's papers of 1973 and 1976, Pinkus's book of 2010, the book of Fallat and Johnson, and the references [4] and [7] of the source.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program, with wrong variants that must fail | `uv run python docs/review-d/totally_positive_sign_factors_fable_own.py` | 25 checks, 0 failures, 13 s |
| The helper's program, with 43 wrong variants | `uv run python docs/review-d/totally_positive_sign_factors_fable_check.py` | 278 checks, 0 failures, 34 s |
| `verify.py` on 14 wrong records of the reviewer: one entry of a factor changed; the same product with two factors that are not TP; a wrong scale; one sign turned; [[0, 1], [1, 0]] left out; a float; one matrix twice; a negative scale; two factors only; a sign 0; the factors in the reverse order; the matrix itself as third factor; a matrix that is not square; a cut file | `uv run python problems/totally_positive_sign_factors/verify.py <record>` | exit 1 each |
| `verify.py` on 3 true records of the reviewer (the first entry alone; all scales times 3; four more matrices with factors from the reviewer's program, one of them 0 and one of rank 1) | the same | exit 0 each |
| `verify.py` on the helper's 57 records (42 wrong, 10 true, 5 true but outside what the script admits); the reviewer ran 8 of them again | the same | exit 1, 0, 1 as expected |

Read in part: `check_lemmas.py` (the sampling and the list of its tests). Not read: `search.py` (the helper read two of its functions), `test_problem.py`, the controls. Not checked: (v) for all principal minors by hand, only what section 3 uses of it; that two factors do not suffice rests on the hand proof, the programs try matrices with small entries only.

## Dead ends

- Not studied: the number of factors of the form D Q D with one diagonal sign matrix D on both sides (totally positive sign similar matrices).
