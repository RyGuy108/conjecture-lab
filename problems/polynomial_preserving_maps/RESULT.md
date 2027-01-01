# Result: Maps that preserve a polynomial and are not linear

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Neither condition of Yurkov's Theorem 5.5 can be omitted.

- **By program, in CI, for all points:** over the field with 4 elements a cubic form in 6 variables, the determinant of symmetric 3 x 3 matrices, with rad P = 0 and dim L_P = 3 is preserved by a map that is not linear. Here only the condition dim L_P + dim rad P = n fails.
- **By program, in CI, for all points:** over the fields with 2, 3, 4 and 5 elements there are such examples in 2 or 3 variables where only the condition deg P < |F| fails.
- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): examples of the first kind over every perfect field of characteristic p with more than 2p - 1 elements, and of the second kind over every finite field.

Every claim is at novelty level `none`: the usual review databases were not searched, and the journal version of the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 with numpy on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The five examples, for all x, y and c | `uv run python problems/polynomial_preserving_maps/verify.py` | 3 s |
| The identity (2) as an identity of polynomials for p = 2, 3, 5; (1) at random points over the fields with 4, 8, 9 and 25 elements; Theorem 1 at random points over those with 8, 9 and 25; rad P = 0 (section 4) for all u over 4 elements and random u over 8 and 9; Theorem 2 for all points over those with 2, 3, 4, 5, 7, 8 and 9 elements | `uv run python problems/polynomial_preserving_maps/check_lemmas.py` | under 1 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

An earlier program, with other code (it is not in this folder), tested the examples over the fields with 4, 9 and 25 elements for 4,800 random pairs and those of the second kind also for 7 and 9 elements.

The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-31, account A), and the change was reviewed by account D on 2027-01-01 (next paragraph):** section 1 has the reason why the form N exists, and section 3 a pair of points at which the map is not additive. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence before the helper's report came in, and ran the helper's program again. The review is for correctness only and does not judge novelty. Commit read: `c96ca5a9553929d69abd11d63e302f93a5092c96`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand, for every q: with z = x_1 + x_2 w and w outside F, z^q = x_1 + x_2 w^q, so N = z^(q+1) = x_1^2 + (w + w^q) x_1 x_2 + w^(q+1) x_2^2; the coefficients are a trace and a norm and lie in F; N is 0 only at 0, since z is 0 only there; for even q the coefficient r = w + w^q is not 0, because w^q = w would put w in F. In section 3 the two points have images with a_1 = 0, and the image of their sum has a_1 = 1 - k, which is not 0, so the map is not additive. By the helper's program, with exact arithmetic in finite fields built in the program (`docs/review-d/polynomial_preserving_maps_fable_change3.py`): the form N for q = 3, 4, 5, 7, 8, 9 and every w outside F; the two points over the fields with 4, 8, 9, 25 and 27 elements and every k. One remark on wording: the unchanged bracket "for even q, N = x^2 + rxy + sy^2 with r != 0" is literally right for the N that is now constructed; a form without zeros need not have the first coefficient 1 in general, which does not matter, since the theorem needs one N. Limit: the equation of section 3 was tested by the program on random points only (30 to 400 for each k). No source was opened for this change.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every section by hand, read the source, read `verify.py` line by line, wrote a program of his own and fed `verify.py` thirteen records of his own. The helper wrote a second program and made 49 records; the reviewer ran that program again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: 8faa2afcf70ecf138c2d68e02c844d71747f547b, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No error was found in PROOF.md. The record said more than the proof in one place (point 1), and the reviewer narrowed that wording in `status.toml`.

| Statement | By hand | By program, nothing taken from this folder (R: the reviewer's, H: the helper's) |
| --- | --- | --- |
| Theorem 2, 2 elements: phi(u) = u and phi(x + u) = phi(x) + u; the cases c = 0 and c = 1; not additive; the gradients; rad P = 0 | yes | R: all x, y, c. H: the same, and exactly 3 of the 28 exchanges of two vectors preserve P |
| Theorem 2, q >= 3: P is 0 at 0 and 1 elsewhere; phi is a bijection with phi(cx) = c phi(x); the equation; not additive; dim L_P = 2; rad P = 0 | yes | R: all x, y, c over the fields with 3, 4, 5, 7, 8 and 9 elements, for one form N and one k. H: every N without zeros, every k and every line, for the same fields |
| Section 2: H(z; z) = -M | yes | R: at random points over the fields with 4, 8, 9, 27 and 25 elements. H: as an identity of polynomials for p = 2, 3, 5, 7 |
| (1) | yes | R and H: the same |
| (2): the two sums, z_2 H(z; v), l(v) = -m l(w) and g(v) = -m g(w), the sign (-1)^p + 1 = 0, cancelling z_2 | yes | R: (2) at random v, w, m over the same fields. H: every display as an identity of polynomials for p = 2, 3, 5, 7 |
| Section 3: P(phi_k(X) + c phi_k(Y)) = k^p P(X + cY); D gives the factor k^(-p); phi = D phi_k preserves P; phi is not additive | yes | R: all 4096 x, all 4096 y and all c over the field with 4 elements, for k = 2 and k = 3; random X, Y, c, k over the fields with 8, 9, 27 and 25 elements. H: the same over 4 elements, random points over the fields with 8, 16, 9, 27, 25 and 49 elements |
| Section 4: c_j(x + x') = c_j(x) and d_j(x + x') = d_j(x); x' = 0; L(z; a', b') = 0 for all z; rad P = 0; dim L_P <= 3 | yes | R: rad P = 0 over 4 elements by all u, a and c; the gradients there have rank 3. H: also rad P = 0 over 8 elements |
| For p = 2 the polynomial is the determinant of the symmetric matrix | yes | R: at all 4096 points over 4 elements |

Errors and gaps:

1. **The record said more than the proof.** The `claim` in `status.toml` and line 40 of STATEMENT.md say that PROOF.md has examples "in every characteristic". Theorem 1 is for fields of characteristic p, and Theorem 2 for finite fields. Characteristic 0 is not covered by either theorem. The reviewer changed the words in `status.toml` to "in every positive characteristic" and left STATEMENT.md as it is. PROOF.md, RESULT.md and claims.toml say it correctly.
2. Section 1, |F| = q >= 3: "Let N be a quadratic form in 2 variables over F without zeros other than 0". That one exists is not argued. It is the norm of the field with q^2 elements, and both programs find one for every q tested.
3. Section 3, last sentences: "x_1 x_2^(p-1) is not additive" comes without a pair. One is at hand: at the point with x_1 = 1 and all else 0, and at the point with x_2 = 1 and all else 0, the coordinate a_1 of phi is 0, and at their sum it is 1 - k.
4. A remark, no error. In Theorem 1, "more than 2p - 1 elements" says only that F is not the field with p elements, since no field of characteristic p has between p + 1 and p^2 - 1 elements. Over the field with p elements the map still preserves P, but there is no k other than 0 and 1 for p = 2, and deg P = 2p - 1 is not below |F|.
5. A remark, no error. In (2) and in section 3 the equation is used at points where z_2 = 0. That is in order, because (2) is proved as an identity of polynomials, where z_2 can be cancelled, and then holds at every point.
6. `check_lemmas.py` tests (2), H(z; z) = -M and the final equation of section 3 at random points. It does not test (1), the two displays of sums in the proof of (2), section 1 or section 4. RESULT.md says what it tests. METHOD.md section 7 asks for both sides of every displayed formula; the two programs of this review cover the rest.
7. RESULT.md, "An earlier program, with other code, tested ... 4,800 random pairs": that program is not in the folder, so the sentence cannot be checked.

`verify.py`: read line by line. It builds the field from the recorded modulus and refuses it if an element other than 0 has no inverse; checks that P is homogeneous; checks the equation for all x, y and c (for c = 0 and c = 1 only if phi(cy) = c phi(y) for all c and y, which then gives the other c; re-derived); asks that phi(x + y) differs from phi(x) + phi(y) somewhere; finds rad P from its definition; and computes the rank of the formal gradients at all points. It asks that deg P >= q or that the rank is below n. Sound for the claims it prints. It does not check that the record is the example of PROOF.md, and it asks that at least one condition fails, not exactly one.

Sources. The reviewer read the source, A. Yurkov, arXiv:2604.23690v1: Theorem 5.5 (Theorem 1.3 of the introduction), the definitions of L_P and rad P, Remark 5.6 and section 7, where the author says that he does not know whether the two conditions can be omitted, are as STATEMENT.md and PROOF.md give them. Section 7 of the source has "deg(P) > |F|" where Theorem 5.5 has deg P < |F|; the theorem is the one used here. **Not opened:** the version in J. Algebra, which STATEMENT.md names as not read.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program, with wrong variants of the maps and of the polynomial that must fail | `uv run python docs/review-d/polynomial_preserving_maps_fable_own.py` | 66 checks, 0 failures, 16 s |
| The helper's program, with 92 wrong variants that must fail | `uv run python docs/review-d/polynomial_preserving_maps_fable_check.py` | 390 checks, 0 failures, 28 s |
| `verify.py` on 10 wrong records of the reviewer: the identity map; two images exchanged; a modulus with a root; one term changed; phi_k without the map D; a polynomial with rad P not 0 and a map that is not additive; a form of degree 2 over 3 elements with the map of Theorem 2; a map that is one value short; a float in the map; a polynomial that is not homogeneous | `uv run python problems/polynomial_preserving_maps/verify.py <record>` | exit 1 each |
| `verify.py` on 3 true records of the reviewer (Theorem 1 over 4 elements with k = 3; another pair exchanged over 2 elements; Theorem 2 over 7 elements) | the same | exit 0 each |
| `verify.py` on the helper's 49 records | the same | 40 wrong ones exit 1; 9 true ones exit 0 (the helper's run; the reviewer ran six of them again) |

Read in part: `check_lemmas.py`. Not read: `search.py`, `test_problem.py`, the controls. Not checked: Theorem 1 by program for infinite fields, which are by hand only, and for p > 7; Theorem 2 by program for q > 9.

## Dead ends

None. For which polynomials the condition on dim L_P is needed was not studied.
