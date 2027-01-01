# Result: Maps on symmetric matrices that keep det(A + tB)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, for all pairs of matrices:** over the field with 4 elements there is such a map on the symmetric 3 x 3 matrices that is not additive. So the theorem of Cao and Tang does not extend to characteristic 2 as it stands.
- **By program, in CI, without assuming linear maps:** for 2 x 2 matrices over 2, 3 and 4 elements and 3 x 3 matrices over 3 elements all these maps are counted, and all are of the known form.
- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): in characteristic 2 with n >= 2 and |F| >= n the theorem holds exactly if n is even or F is not perfect; for odd n and perfect F there is one more family, written out in Theorem 2.
- **Not first:** for |F| = 3 and n = 2 or 3 the maps were found by Y. Yang in 2005 (J. Shenyang Univ. Technol. 27, 593-595; seen 2026-12-28, abstract only). Theorem 1 is a second proof of that case.
- **Not first for linear maps:** W. C. Waterhouse (Proc. Amer. Math. Soc. 93 (1985) 583-589, read 2026-12-31) found all linear maps in characteristic 2, over every commutative ring; over a field they are the known maps (2). Theorem 2 agrees with this. What it adds are maps that are not assumed to be linear. This answers point 8 of the Review.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and the book by the authors of the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 with numpy on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The counts and the example | `uv run python problems/symmetric_determinant_preservers/verify.py` | 15 s |
| The formulas (5) and (6) and the second family at random matrices over 4, 8 and 16 elements | `uv run python problems/symmetric_determinant_preservers/check_lemmas.py` | under 1 s |
| Two wrong variants, both noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

An earlier program, with other code, also counted 504 maps for 8 elements and n = 2, and 181,440 for 4 elements and n = 3, as Theorem 2 predicts.

The proof was written by account A and read twice line by line on the same model. The places to attack first are steps 2 and 3 of section 5.

## Review

**PROOF.md changed after the reviews below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** (5) has the two missing reasons for adj(X) = p p^T, and section 6 says that there is only a count for |F| < n. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence himself and ran the helper's program again (it is not in the repository, imports nothing from `problems/`, and ended with OK). The review is for correctness only and does not judge novelty. Commit read: `9dcd10a9ae8c65568e0c19603d4bdc0246d45f08`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the text of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand. For odd n and alternate X, det X = 0, so X adj(X) = 0; if X has rank n - 1, every column of adj(X) lies in the kernel of X, of dimension 1, and if the rank is smaller, every minor of order n - 1 is 0; so adj(X) has rank at most 1. A symmetric matrix M of rank at most 1 has M_ii M_jj = M_ij^2, so M_ij^2 = p_i^2 p_j^2, and in characteristic 2, a^2 = b^2 gives (a + b)^2 = 0 and a = b. Section 6 now says what it is: a count with no proof. Computed (helper's program, run again): adj(X) = p p^T for every alternate X over GF(2) with n = 3 and 5 and over GF(4) and GF(8) with n = 3, and on samples for n = 5; the count of section 6, 40,320 maps with (1) and 168 maps (2).

**PROOF.md changed after the reviews below (2026-12-31, account A), and the change was reviewed by account D on 2027-01-01 (next paragraph):** section 5 has the reasons why r is in F and not 0, why a square can be taken away and why k^((n-1)/2) det P = 1; section 2 and (5) have short reasons too; section 6 says that nothing is shown for odd n with |F| < n either. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence before the helper's report came in, and ran the helper's program again. The review is for correctness only and does not judge novelty. Commit read: `7ffb6a419588fe003a1bac082c260206a201f3b3`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the text of the review below, and the text around each changed place; the rest was not read a second time. **The change holds.** Derived again by hand. (5): for even n the diagonal of adj(X) holds determinants of alternate matrices of the odd order n - 1, which are 0, and adj(X) is symmetric, so it is alternate; for odd n, det X = 0 gives rank adj(X) <= 1, the minors of order 2 on the rows and columns i, j vanish, so the entry at (i, j) has the square p_i^2 p_j^2 and adj(X) = p p^T. In section 2, "By (4)" needs |F| >= n, which holds there; B' is not 0 because phi is linear and bijective; UP in place of P and e_1 a in place of a are right, since det(U)^2 = 1. Step 3 for odd n: n - 1 >= 4 in place of n for n >= 5; r is not 0 because T is bijective, and r is in F because T maps Alt_n(F) into itself. Step 4, r != 1: the value of (8) at E_kk + u E_ll, the first two terms are squares, sums of squares are squares in characteristic 2, (1 + r) M is not 0 for some M, every u is a square because F is perfect there, and k^((n-1)/2) det P = 1 follows from its square. By the helper's program, with exact arithmetic in GF(2^m) and in GF(2)[x] (`docs/review-d/symmetric_determinant_preservers_fable_change3.py`, 59 checks): (5) for all symmetric matrices with (q, n) = (2, 2 to 4), (4, 2 to 3), (8, 2) and random ones up to n = 5 and GF(16), split by the rank of X; (8) and the map of Step 4 for n = 3, 5; the numbers 40320 and 168 of section 6 by a count that assumes nothing about the map. Two remarks on wording, neither touches a theorem. (1) (5), odd n: "has the square p_i^2 p_j^2" stops half a step short of adj(X) = p p^T; the missing words are that an element is determined by its square in characteristic 2, and that rank adj(X) <= 1 because X adj(X) = 0. (2) Section 6: "nothing is shown" for |F| < n is followed by a count for |F| = 2 and n = 3; "apart from this count" is meant. Limits: Step 3 for an infinite field and Step 4 for a field that is not perfect rest on the derivation by hand; the program has finite fields and polynomials over GF(2). No source was opened for this change.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that worked from the files on its own; the reviewer checked each of its findings against the text and ran its program and a sample of its records again. The author is account A on another model. The reviewer re-derived every step by hand, read the source in full, read `verify.py` line by line, wrote a program and fed `verify.py` 18 records. This is a review of correctness, not of novelty.

Commit read: 405d3ccf275802e77b19b706e900c4ae0dcae794, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found in Theorem 1, Theorem 2 or the facts (4) to (8). A few reasons are not written out (the points below); each was supplied and holds. One paper that bears on the linear maps in characteristic 2 could not be opened (point 8).

| Statement | By hand | By program (R: the reviewer's; the helper's program covers each row as well), exact arithmetic in the fields with 2, 3, 4, 8, 16 elements |
| --- | --- | --- |
| (4) | yes | R: all maps with (1) are counted with t in F only, see the last rows |
| Theorem 1: phi is linear and bijective; rank 1 to rank 1 | yes | R: the invertible symmetric matrices span, n = 2, 3 over 3 elements; det(A + tB) has degree at most 1 for every B of rank 1 and reaches the degree r for rank r |
| Theorem 1, n = 2 and n = 3: the comparison of coefficients | yes | R: all S over 3 elements tried, and only the stated ones satisfy the two equations; det(H_12 + H_13 + H_23) = 2 |
| (5) | yes | R: all symmetric matrices of the orders 2 and 3 over 2 and 4 elements, random ones of the orders 3 to 5 over 4, 8, 16 elements |
| (6), (7) | yes | R: both displays of (6) as polynomials in t on random matrices; the coefficient of t^2 is additive in Q(A) |
| Section 4: the maps (3) have (1) and are not additive | yes | R: as identities in t over 4, 8, 16 elements for n = 3 and over 8 elements for n = 5; with a wrong constant, or for even n, (1) fails |
| Step 1: d(phi(B)) = L d(B) | yes | R: on 9 maps (3) and 12 maps (2) |
| Step 2: det(C + tA) = t^2 Q(A)_kl + O(t^3), G', T | yes | R: the display on random matrices; Q(phi(A)) = r L Q(A) L^T on the same 21 maps |
| Step 3: the three rules for L; the identities; T is a scalar | yes | R: the three rules and Pf(Q + t u ^ v) = Pf(Q)(1 + t v^T Q^(-1) u); the 3,024 invertible alternate matrices of order 4 over 4 elements span a space of dimension 6; the vector of the pf_i spans the kernel |
| Step 4: (8), the two cases | yes | R: (8) on the 21 maps; the matrix of the squares |
| Section 6: 40,320 maps for 2 elements and n = 3, of which 168 are maps (2) | yes, by the second argument below | R: counted, with nothing assumed about the map |
| The counts 6, 48, 60 for (q, n) = (2, 2), (3, 2), (4, 2) | by the formula for the number of maps (2) | R: counted, with nothing assumed about the map |
| The count 5,616 for (q, n) = (3, 3) | by the formula | `verify.py` only; the reviewer ran it |

A second argument for n = 3 and a perfect field, by the reviewer, as a cross-check of Theorem 2 in the smallest case. Take the coordinates (d, q) with q = (Q_23, Q_13, Q_12); they determine A, and every pair occurs. By (5) and (6), det(A + tB) = (d_A + t d_B) . (q_A + t^2 q_B). So (1), as an identity in t, says that d_x . q_y is kept for all x and y. Taking three y whose q are the unit vectors shows that the d part of phi(x) is L d_x with one invertible matrix L, and then the q part of phi(y) is L^(-T) q_y. In the other direction every invertible L gives a map with (1). In the notation of Step 3 this is r = 1/det L, so the map is of the kind (2) exactly if det L = 1. For 4 elements this gives 181,440 maps, 60,480 of the kind (2) and 120,960 of the kind (3), the number that RESULT.md reports from an earlier program. For 2 elements only t = 0 and 1 occur; then (1) says that the quadratic form d . q on a space of dimension 6 and its bilinear form are kept, such a map is linear, and the group of these maps has 40,320 elements, as section 6 says.

Errors and gaps:

1. A small gap, Step 4, case r != 1: "For A = E_kk + u E_ll it shows that (1 + r) M_(ij,kl) u is a square for every u in F." This uses that the squares of F are closed under addition (they form a subfield in characteristic 2), so that the two other terms of (8), which are squares, can be taken away. It is not said.
2. A small gap, Step 4, case r != 1: "And c r^((n-1)/2) = 1 says (k^((n-1)/2) det P)^2 = 1". Theorem 2 asks for k^((n-1)/2) det P = 1. This follows, as x^2 = 1 gives x = 1 in characteristic 2. It is not said.
3. A small gap, Step 3, odd n: "So T = r with r in F". Two reasons are left out: r is not 0 because T is bijective, and r lies in F and not only in K because T maps Alt_n(F) into itself.
4. A remark, Step 3, even n. The heading says "r = 1 for even n". The constant term also gives c = 1 there. It is not needed later, as the last line of Step 4 compares determinants.
5. A remark, Step 3: "The invertible Q span Alt_n(K) ... For n >= 4 we have |K| >= 4". The argument needs a t other than 0 and 1, so three elements; |F| >= n gives it. In the odd case the same argument is used on a space of dimension n - 1, and n = 3 needs nothing.
6. A remark, section 2. After "replace phi by U^(-1) phi(.) U^(-T)" and, for n = 2, "Multiply phi by e_1", the last sentences give the changed map. That the map at the start is then A -> e_1 (UP) A (UP)^T, a map (2), is left to the reader. "And B' != 0" has no reason; it holds because phi is linear and bijective.
7. A remark on Theorem 1: "Theorem 1 (Y. Yang 2005, J. Shenyang Univ. Technol. 27, 593-595, by its abstract; ...)". By STATEMENT.md the abstract says that the form of the maps is found for |F| = 3 and n = 2, 3; it does not say which form. The reviewer did not open that paper either, so the review says nothing on whether the two results or the two proofs agree.
8. An open point, not an error that was found. STATEMENT.md quotes the abstract of W. C. Waterhouse, Proc. Amer. Math. Soc. 93 (1985) 583-589: the linear changes of variable that formally keep symmetric determinants in characteristic 2 are determined, and "there are just slightly more of them than in other characteristics". A linear map that keeps the determinant has (1). So Theorem 2 implies that for |F| >= n the linear maps with (1) are the maps (2) alone, as in the other characteristics. Neither the author nor the reviewer could open the paper (the publisher's site refuses automated reading), so the two statements were not compared. The reviewer checked the linear case apart from section 5: for n = 2 over every field of characteristic 2, the linear maps that keep xy + z^2 are the maps (2); for n = 3 over a perfect field, the second argument above gives the same. By the first lines that a search engine shows, the paper speaks of group schemes, which may be where the "more" lies; this is a guess. The paper should be read before the claim on characteristic 2 is used elsewhere.
9. Remarks on wording. Section 6 and RESULT.md (Dead ends): "For |F| < n and n even in characteristic 2 nothing is shown here". For odd n with |F| < n nothing is shown either, apart from the count for 2 elements and n = 3. RESULT.md, Outcome: "in characteristic 2 with |F| >= n the theorem holds exactly if n is even or F is not perfect" needs n >= 2, as Theorem 2 and `claims.toml` have it: for n = 1 the only map with (1) is the identity.
10. Small reasons that are not written. In (5), "adj(X) is alternate" for even n and "adj(X) = p p^T" for odd n are standard facts given without a proof or a source. In section 2, "The coefficient of t in (1)" uses (4), that is |F| = 3 >= n.
11. Remarks on the record. The claim `three_elements` of `claims.toml` rests on the written proof; the claim `counts`, which CI checks, already gives it, as it counts the cases (3, 2) and (3, 3) and finds only maps a P A P^T. The quotation of Theorem 1.1 in STATEMENT.md leaves out "(the set of all nonsingular matrices in M_n(F))" without a mark; the reviewer compared it with the source. The helper reports, and the reviewer saw only the outline: `check_lemmas.py` has two sections, for (5) with part of (6) and for section 4, and none for section 2, (7), the steps of section 5 or (8); the two programs of this review cover these. The helper reports that `search.py` writes the counts from a formula and does not search; `verify.py` counts on its own.

`verify.py`: read line by line. The record holds counts [q, n, N] for the cases (2, 2), (3, 2), (4, 2), (3, 3) and an example (k, P) over 4 elements. For each case the script builds the table of all det(A + tB), chooses a base of matrices, lists every tuple of images of the base that agrees with the table, and tests every map that is not one of the a P A P^T on all pairs; the number found must be N. For the example it tests the map (3) with the given k and P on all pairs of symmetric 3 x 3 matrices and all t, and that it is not additive. Sound for the lines it prints. It says nothing on Theorem 2 beyond the one example.

Sources. The reviewer read the source, C. Cao, X. Tang, Electron. J. Linear Algebra 11 (2004) 205-211, in the journal's copy, in full: Theorem 1.1 and the sentence on p. 211 are as STATEMENT.md quotes them, and Lemma 2.6 holds for every field, as section 2 uses it. The proof of Theorem 1 follows the proof of the source, with the coefficient of t in place of t^(n-1), and replaces its Lemma 2.1, which needs more than 3 elements, by a direct computation. **Not opened:** Y. Yang 2005; W. C. Waterhouse, Proc. Amer. Math. Soc. 93 (1985) 583-589, which by its abstract finds the linear maps that keep symmetric determinants in characteristic 2; the book of Zhang, Tang and Cao (2007); Sanguanwong and Rodtes 2024.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program | `uv run python docs/review-d/symmetric_determinant_preservers_fable_own.py` | 45 checks, 0 failures, 10 s |
| The helper's program | `uv run python docs/review-d/symmetric_determinant_preservers_fable_check.py` | 129 checks, 0 failures, 15 s; 50 wrong variants, all noticed |
| `verify.py` on 16 wrong records of the reviewer: a count one more or one less for (4, 2), (2, 2), (3, 3); two counts exchanged; P with determinant 1; k = 3 with the P for k = 2; a singular P; k = 1; a case (2, 3); a count `true`; a float count; a float or negative entry of P; P of order 2; a count as text; no example | `uv run python problems/symmetric_determinant_preservers/verify.py <record>` | exit 1 each |
| `verify.py` on 2 true records of the reviewer (k = 3 with P = diag(2, 1, 1) and one count; a P that is not diagonal and two counts) | the same | exit 0 each |
| `verify.py` on the helper's 64 records (55 wrong, 8 true, one path that does not exist); the reviewer ran 8 of them again | the same | exit 1, 0, 1 as expected |
| `verify.py` on result.json | `uv run python problems/symmetric_determinant_preservers/verify.py` | exit 0, 19 s |

Read in part: STATEMENT.md, RESULT.md, `claims.toml`. Not read: `check_lemmas.py`, `search.py`, `test_problem.py`, the controls. Not checked: Theorem 2 by program for n >= 4 beyond the single steps above, and for fields that are not perfect beyond two small tests of the helper (the proof by hand covers them); the count for (3, 3) by a program of the reviewer (the helper's program counts it, and (4, 3) with 181,440 maps); the sentence of RESULT.md on 2 elements and n = 4; Waterhouse's paper (point 8).

## Dead ends

- For |F| < n in characteristic 2 nothing is shown by a proof, for even or odd n. For 2 elements and n = 3 there are 40,320 maps, far more than those of the two families; for 2 elements and n = 4 the program found only the 20,160 known ones.
