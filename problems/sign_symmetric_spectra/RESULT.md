# Result: Eigenvalues of sign symmetric P-matrices and Q-matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, with fractions:** three sign symmetric P-matrices of order 4 have eigenvalues with an argument larger than pi/6; for the best one Im/Re is above 0.635, against 0.577 for pi/6.
- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): for order 3 the eigenvalues other than 0 of sign symmetric P-matrices, and also of sign symmetric Q-matrices, are exactly the numbers with |arg λ| < pi/6 (Theorem 1). So the two doubts in the source have the answer no. The bound (5.4) of the source is strict for every n >= 2 (Theorem 3). From order 4 on every λ ≠ 0 with |arg λ| < 0.18013955 pi occurs, where the constant is given by a cubic equation (Theorem 4).

Problem 5.3 stays open for n >= 4: for n = 4 the bound known from above is 3 pi/8. Every claim is at novelty level `none`: the usual review databases were searched only in part (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The three matrices of order 4 | `uv run python problems/sign_symmetric_spectra/verify.py` | under 1 s |
| The lemma with whole numbers on 3,250 matrices, Theorems 1 and 2 on 12,000 matrices, Theorem 3 on examples, the minors, the characteristic polynomial and the two identities of Theorem 4 with fractions | `uv run python problems/sign_symmetric_spectra/check_lemmas.py` | 1 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls | `uv run conjecture-lab check` | |

The proof was written by account A and read twice line by line on the same model.

## Review

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. The author is account A on another model. The reviewer re-derived the Lemma, Theorems 1 to 4 and the Remark by hand, read the source, read `verify.py` line by line, wrote a program of his own and fed `verify.py` ten records of his own. This is a review of correctness, not of novelty.

Commit read: b4a2316f8f53f01ff14a969ee2690b74d7a7c7ad, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No error was found. Theorem 3 for P-matrices, and with it the claim `strict`, rests on Carlson's theorem, which the reviewer took from the source and did not open (point 2). Theorems 1, 2 and 4 do not use it.

| Statement | By hand | By the reviewer's program, nothing taken from this folder |
| --- | --- | --- |
| Lemma: the formula of Cauchy and Binet, the inequality of Cauchy and Schwarz | yes | from the definition, all minors, on 3,000 sign symmetric matrices of order 3 and 300 of order 4 with whole entries |
| Section 2: the Lemma for n = 3 is (a) and (b) | yes: 3(r^2 + 2x^2 - 2y^2) - (r + 2x)^2 = 2((r - x)^2 - 3y^2), and 3(m^2 + 2r^2(x^2 - y^2)) - (m + 2rx)^2 = 2((m - rx)^2 - 3r^2 y^2) | both identities on a grid of 7,500 rational points |
| Theorem 2, r > 0: both numbers are >= x + w; x + w > 0; the contradiction | yes | (a) and (b) exclude pi/6 <= arg < 2 pi/3 at all grid points with r > 0 where they hold |
| Theorem 2, r < 0 (by -A) and r = 0 | yes | the same for the two other regions |
| Theorem 1, necessary: no root <= 0; r > 0; Kellogg's theorem | yes; see point 1 | - |
| Theorem 1, sufficient: the matrix M, its eigenvalues, its principal minors a, a^2, a^3 - b^3, and the three products ab^3 | yes | nine pairs a > b > 0 with fractions |
| Theorem 3 | yes, with Carlson's theorem as quoted; see point 2 | - |
| Theorem 4: the principal minors of A(d, s) and the determinant d^2 (1 - s)^2 | yes | at 56 rational points (d, s), which is enough for polynomials of these degrees |
| Theorem 4: the list of the products of opposite minors that are not 0 | the order 1 products by hand | all products of the orders 2 and 3 at the 56 points: the twelve printed ones have the printed values and all others are 0 |
| Theorem 4: the characteristic polynomial; (3) for s = 1 | yes | at the 56 points |
| Theorem 4: the two identities for d, u, r modulo the cubic; (3) = (X - r)(X^2 - 2uX + u^2 (1 + t)) | the factorisation by hand | both identities exactly, with polynomials in t modulo the cubic; t = 0.40352282..., d = 1.2587..., u = 2.0441..., r > 0, tan phi = 0.635234..., phi = 0.180139554... pi |
| Theorem 4, the end: a(0) = 0; continuity; the limit for s -> 1; conjugates and positive multiples; the direct sum for n > 4 | yes | the direct sum of A(5/4, 499/500) with the identity matrix of order 2 is a sign symmetric P-matrix |
| The example in whole numbers | - | it is 2000 A(5/4, 499/500), a sign symmetric P-matrix, with an eigenvalue for which Im/Re is about 0.63501 and, exactly, above 0.635 |
| How verify.py finds the eigenvalue | yes | used in the reviewer's program with code of its own |
| Remark of section 5 | yes | - |

Errors and gaps:

1. No error. Kellogg's theorem is used for complex matrices and, in Theorem 3, for A^2. That is in order: it is a statement on the characteristic polynomial alone, and the reviewer re-derived it. If all E_k are positive, the polynomial with the roots -lambda has positive coefficients, and for 0 < theta <= pi/n and n >= 2 all its terms at a point with argument theta have imaginary part >= 0 and the term of degree 1 has imaginary part > 0. The source states the theorem without the condition n >= 2, which PROOF.md adds; for n = 1 the statement of the source is false.
2. Carlson's theorem (the eigenvalues of a sign symmetric P-matrix have positive real parts) is used once, in Theorem 3, to exclude |arg lambda| > (n+1) pi/(2n) for P-matrices. The source states it on p. 109 and in Remark 4.9 for its matrices, which are complex. **Carlson's paper of 1974 was not opened**, and the reviewer did not re-derive the theorem. For n = 3 it is not needed, since Theorem 1 gives more.
3. A remark, no error. Theorem 2 says "the real eigenvalue". That the eigenvalues are r and a conjugate pair follows from the first paragraph: the principal minors of a sign symmetric matrix are real, so the characteristic polynomial is real.
4. A remark, no error. In "The end" the function a(s) is continuous because the absolute value of the argument is continuous on the complex numbers other than 0, although the argument is not.
5. The three regions of Theorem 2 are those that the source proves for circulant matrices in Theorem 3.9, Corollary 3.20 and Theorem 3.21, so they are attained and cannot be made smaller. PROOF.md does not say this; it is not needed for its statements.

`verify.py`: read line by line. It computes every minor by the expansion over permutations, asks that the principal minors are positive and that all products of opposite minors are >= 0, takes the characteristic polynomial from the sums of the principal minors, and checks with fractions that the disc of radius 4|p(z)/p'(z)| about the recorded point lies in Im > q Re > 0, where 3q^2 > 1. Sound for the claim it prints for each matrix. It does not check Theorems 1 to 4.

Sources. The reviewer read the source, D. Hershkowitz, N. Keller, Electron. J. Linear Algebra 13 (2005) 90-110, in the journal's copy: the definitions (complex matrices, arguments in (-pi, pi]), Theorem 3.1, Theorem 3.2, Corollaries 4.1 and 4.3, the sentence after Corollary 4.3, Theorem 4.4, Problem 5.3 and the sentence with (5.4) on p. 109 are as STATEMENT.md and PROOF.md give them. **Not opened:** Kellogg's paper of 1972 (re-derived, point 1), Carlson's paper of 1974 (point 2), and the other papers named in STATEMENT.md.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program, with five wrong variants that must fail | `uv run python docs/review-d/sign_symmetric_spectra_fable_own.py` | 17 checks, 0 failures, 3 s |
| `verify.py` on 8 wrong records of the reviewer: the slope 0.64 for the third matrix; the point moved to the real axis; one sign turned in the matrix; s = 1, where the determinant is 0; the transposed first matrix with the conjugate point; a slope below that of pi/6; the identity matrix with the old point; the point moved by 300 | `uv run python problems/sign_symmetric_spectra/verify.py <record>` | exit 1 each |
| `verify.py` on 2 true records of the reviewer (the third matrix doubled with its point; the third matrix with the slope 0.635) | the same | exit 0 each |

Read in part: nothing else. Not read: `check_lemmas.py`, `search.py`, `test_problem.py`, the controls. Not checked: Carlson's theorem; the limit of the eigenvalue for s -> 1 by program (it is the continuity of the roots of a polynomial); Theorem 2 by program on matrices with nonreal eigenvalues, where only the two inequalities were tested on a grid.

## Dead ends

- For n = 4 no larger argument than that of Theorem 4 was found: a search with floating-point numbers over about 950 patterns of signs and zeros ended at 0.16667 pi or 0.18014 pi each time (not in the repository). So the sector of Theorem 4 may be the whole region for n = 4, but there is no proof. The lemma alone allows about 0.225 pi (on a grid, not proved).
- For n = 5 the same search found nothing beyond n = 4.
