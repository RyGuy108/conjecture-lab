# Proof: eigenvalues of sign symmetric P-matrices and Q-matrices

A complex n x n matrix A is sign symmetric if A[a|b] A[b|a] >= 0 for all sets a, b of rows and columns of the same size; A[a|b] is the minor. With b = a this says that the principal minors are real. A is a P-matrix if they are all positive, and a Q-matrix if for each k = 1, ..., n the sum E_k(A) of those of order k is positive. All powers of a PM-matrix (QM-matrix) are P-matrices (Q-matrices). Arguments are taken in (-pi, pi].

**Theorem 1.** For n = 3 a complex number lambda != 0 is an eigenvalue of a sign symmetric P-matrix if and only if |arg lambda| < pi/6. The same is true of sign symmetric Q-matrices.

So the answer to both doubts quoted in STATEMENT.md is no.

**Theorem 2.** Let lambda be a nonreal and r the real eigenvalue of a sign symmetric 3 x 3 matrix. If r > 0, then |arg lambda| < pi/6 or |arg lambda| >= 2 pi/3. If r < 0, then |arg lambda| <= pi/3 or |arg lambda| > 5 pi/6. If r = 0, then |arg lambda| <= pi/6 or |arg lambda| >= 5 pi/6.

**Theorem 3.** For n >= 2 every eigenvalue of a sign symmetric P-matrix of order n satisfies |arg lambda| < (n-1) pi/(2n), and every eigenvalue of a sign symmetric Q-matrix satisfies this or |arg lambda| > (n+1) pi/(2n). So for no n >= 2 does every lambda with |arg lambda| <= (n-1) pi/(2n), which is (5.4) of the source, occur.

**Theorem 4.** Let t = 0.40352... be the only positive root of 529 t^3 - 22 t^2 - 50 t - 11, and let phi be the number in (0, pi/2) with tan^2 phi = t, which is 0.18013955... pi. For every n >= 4 each complex number lambda != 0 with |arg lambda| < phi is an eigenvalue of a sign symmetric P-matrix of order n.

So the region for n >= 4 is larger than |arg lambda| < pi/6. Whether an argument of phi or more occurs for n = 4 is not decided here.

Two known results are used. Kellogg (1972; Theorem 3.1 of the source): an eigenvalue of a Q-matrix of order n >= 2 satisfies |arg lambda| < pi - pi/n. Carlson (1974; quoted in the source): the eigenvalues of a sign symmetric P-matrix have positive real parts.

## 1. A lemma

e_k is the elementary symmetric polynomial of degree k and C(n, k) the binomial coefficient.

**Lemma.** Let A be sign symmetric with the eigenvalues lambda_1, ..., lambda_n. Then C(n, k) e_k(lambda_1^2, ..., lambda_n^2) >= e_k(lambda_1, ..., lambda_n)^2 for k = 1, ..., n.

*Proof.* By the formula of Cauchy and Binet, e_k(lambda^2) = E_k(A^2) is the sum of A[a|b] A[b|a] over all sets a, b of size k. All terms are >= 0. So the sum is at least the sum of the A[a|a]^2, which is at least E_k(A)^2 / C(n, k) by the inequality of Cauchy and Schwarz. And E_k(A) = e_k(lambda). QED

## 2. Theorems 1 and 2

Let the eigenvalues be r and x + iy, x - iy with y > 0, put m = x^2 + y^2 and w = 3^(1/2) y. The lemma for k = 1 is 3(r^2 + 2x^2 - 2y^2) >= (r + 2x)^2, and for k = 2 it is 3(m^2 + 2r^2(x^2 - y^2)) >= (m + 2rx)^2. These are the same as

  (a) (r - x)^2 >= w^2,    (b) (m - rx)^2 >= r^2 w^2.

*r > 0.* (a) and (b) say that each of the numbers r and m/r is >= x + w or <= x - w. Suppose pi/6 <= arg(x + iy) < 2 pi/3. The first inequality gives x <= w, so x - w <= 0. As r and m/r are positive, both are >= x + w. The second one gives x > -y/3^(1/2) > -w, so x + w > 0. Therefore

  x^2 + y^2 = m = r (m/r) >= (x + w)^2 = x^2 + 2 * 3^(1/2) xy + 3y^2,

so 3^(1/2) x + y <= 0 and x <= -y/3^(1/2), a contradiction.

*r < 0.* Apply this to -A, which is sign symmetric too. *r = 0.* (a) says |x| >= w. This proves Theorem 2.

*Theorem 1, necessary.* The characteristic polynomial of a Q-matrix of order 3 is X^3 - E_1 X^2 + E_2 X - E_3 with positive E_k. It has no root <= 0. So real eigenvalues are positive. If lambda is nonreal, then r > 0, and |arg lambda| < 2 pi/3 by Kellogg's theorem. By Theorem 2, |arg lambda| < pi/6. A P-matrix is a Q-matrix.

*Theorem 1, sufficient.* For lambda > 0 take lambda I. It is enough to consider 0 < arg lambda < pi/6. Let

  M = [[a, -b, 0], [0, a, -b], [-b, 0, a]] with b = 2 Im lambda / 3^(1/2) > 0 and a = Re lambda - b/2.

Then a - b = Re lambda - 3^(1/2) Im lambda > 0. The eigenvalues of M are a - b and a + b/2 +- i b 3^(1/2)/2, and the last two are lambda and its conjugate. The principal minors are a, a^2 and a^3 - b^3, all positive. For i != j one of the entries at (i, j) and (j, i) is 0. The products of opposite minors of order 2 are

  M[12|13] M[13|12] = (-ab)(-b^2),  M[12|23] M[23|12] = b^2 * ab,  M[13|23] M[23|13] = (-ab)(-b^2),

all equal to ab^3 > 0. So M is a sign symmetric P-matrix. QED

## 3. Theorem 3

Let A be a sign symmetric Q-matrix. By the proof of the lemma, E_k(A^2) >= E_k(A)^2 / C(n, k) > 0. So A^2 is a Q-matrix, and Kellogg's theorem gives |arg lambda^2| < pi - pi/n for all eigenvalues lambda of A. So |arg lambda| < (n-1) pi/(2n) or |arg lambda| > (n+1) pi/(2n). For a P-matrix, Carlson's theorem gives |arg lambda| < pi/2, which leaves the first. (The source has <= in place of <, because it uses only that the sums E_k(A^2) are >= 0.) QED

## 4. Theorem 4

The polynomial 529 t^3 - 22 t^2 - 50 t - 11 has one change of sign in its coefficients, so it has exactly one positive root t. For d > 0 and 0 <= s <= 1 let

  A(d, s) = [[1, 0, -1, 0], [-sd, d, 0, s], [0, -d, d, 0], [-sd, 0, d, 1]].

*A(d, s) is a sign symmetric P-matrix for s < 1.* The principal minors of order 1 are 1, d, d, 1. Those of order 2 are the products of the two diagonal entries. Those of order 3 are d^2 (1 - s) for {1, 2, 3} and {2, 3, 4} and d for the other two, and the determinant is d^2 (1 - s)^2. For i != j one of the entries at (i, j) and (j, i) is 0. The products A[a|b] A[b|a] with a != b that are not 0 are

- order 2: d^2 s for {12, 13} and {24, 34}; d^3 s for {12, 23}, {13, 23}, {23, 24} and {23, 34}; d^2 s^2 for {12, 34};
- order 3: d^3 s (1 - s) for {123, 124}, {123, 134}, {124, 234} and {134, 234}; d^2 s (2 - s) for {124, 134}.

None is negative.

*The eigenvalues.* The characteristic polynomial of A(d, s) is

  X^4 - 2(1 + d) X^3 + (d^2 + 4d + 1) X^2 - 2d (1 + d(1 - s)) X + d^2 (1 - s)^2.

For s = 1 it is X times

**(3)** X^3 - 2(1 + d) X^2 + (d^2 + 4d + 1) X - 2d.

Now take

  d = (14137 + 33221 t + 53429 t^2)/28792 = 1.2587...,  u = (50525 + 41617 t + 309465 t^2)/57584 = 2.0441...,  r = 2(1 + d) - 2u.

Then u^2 (1 + t) + 2ur = d^2 + 4d + 1 and u^2 (1 + t) r = 2d. Both are identities modulo 529 t^3 - 22 t^2 - 50 t - 11, and check_lemmas.py computes them with fractions. So (3) is (X - r)(X^2 - 2uX + u^2 (1 + t)), and u + iu t^(1/2) is a root of it. As u > 0, its argument is phi.

*The end.* Fix this d. For 0 <= s < 1 let a(s) be the largest |arg| of the four eigenvalues of A(d, s). None of them is 0, and the eigenvalues depend continuously on s, so a is continuous. In A(d, 0) the rows 2 and 3 are 0 in the columns 1 and 4. So the eigenvalues are those of the blocks for {1, 4} and {2, 3}, which are triangular, and so 1, 1, d, d. Therefore a(0) = 0. For s -> 1 one eigenvalue tends to u + iu t^(1/2), so a(s) comes as close to phi as we like, or is larger. By the intermediate value theorem a takes every value in [0, phi). The eigenvalues of a real matrix come in conjugate pairs, and a positive multiple of a sign symmetric P-matrix is one too. This gives every lambda != 0 with |arg lambda| < phi for n = 4.

For n > 4 take the direct sum with an identity matrix. Its minor for a and b is a minor of the first matrix, or 0 when a and b differ in the last n - 4 indices, and then the opposite minor is 0 too. So the direct sum is a sign symmetric P-matrix. QED

*An example in whole numbers.* 2000 A(5/4, 499/500) = [[2000, 0, -2000, 0], [-2495, 2500, 0, 1996], [0, -2500, 2500, 0], [-2495, 0, 2500, 2000]] has an eigenvalue with Im/Re > 0.635, where tan phi = 0.63523.... verify.py checks this matrix and two with smaller entries.

*How verify.py finds the eigenvalue.* If p is a polynomial of degree n and p'(z) != 0, then p has a root at distance at most n|p(z)/p'(z)| from z, because p'/p at z is the sum of the n numbers 1/(z - root). For a rational point z the script checks with fractions that this whole disc lies in the region.

## 5. Remark

A PM-matrix or QM-matrix of order 3, sign symmetric or not, has only positive eigenvalues. For let lambda be nonreal with the argument phi. If phi/pi is irrational, some power of lambda has an argument between 2 pi/3 and pi. If phi = 2 pi p/q in lowest terms with q >= 3, some power has the argument pi for even q and pi(q-1)/q >= 2 pi/3 for odd q. Both contradict Kellogg's theorem. For PM-matrices this is known.
