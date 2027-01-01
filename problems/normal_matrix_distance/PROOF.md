# Proof: the distance to the normal matrices is at most a fixed fraction of the departure from normality

M_n is the set of complex n x n matrices, ||.||_F the Frobenius norm. For A in M_n let

  dist(A) = min ||A - N||_F over all normal N in M_n,  dep(A)^2 = ||A||_F^2 - sum |lambda_i(A)|^2,

with the eigenvalues lambda_i(A) counted with multiplicity. dep(A) is Henrici's departure from normality.

**Theorem 1.** There is a constant c > 0 with dist(A)^2 <= (1 - c) dep(A)^2 for every n and every A in M_n.

**Corollary.** With the same c, for every n and A in M_n, max over unitary U of sum |(U*AU)_ii|^2 >= sum |lambda_i(A)|^2 + c (||A||_F^2 - sum |lambda_i(A)|^2).

**Proposition 2.** (a) For n = 2, dist(A)^2 = dep(A)^2/2 for every A. (b) There is a matrix of order 5 with dist(A)^2 >= (5/8) dep(A)^2 and dep(A) > 0. So the largest c in Theorem 1 is at most 3/8.

The question is on p. 223 of L. Laszlo, Math. Inequal. Appl. 6 (2003) 223-228. There x_n is a number with dist(A)^2 <= (1 - x_n) dep(A)^2 for all A in M_n; x_n = 1/n was known, and a formula with x_n > 1/n was asked for. The paper itself gives one, x_n = n/(n(n - 1) + 2) for n >= 3, and about 1.27/n for large n. All of these are of the order 1/n. By Theorem 1 one constant serves for all n, so 1/n is not the right order. The proof gives no useful size for c.

Theorem 1 is proved in sections 1 to 6. Section 1 collects tools, section 2 sorts the singular values of the triangular part into scales, section 3 splits into two cases, sections 4 and 5 treat them. Proposition 2 is proved in section 7.

## 1. Conventions and tools

**1.1. Set-up.** ||.||_p, 1 <= p <= oo, are the Schatten norms, so ||.||_2 = ||.||_F and ||.||_oo is the operator norm. They do not change under X -> VXV' with V, V' unitary, and Hoelder's inequality |tr(X_1 X_2 X_3)| <= ||X_1||_p ||X_2||_q ||X_3||_r holds for 1/p + 1/q + 1/r = 1. We write <X,Y> = Re tr(Y*X), and diag(X) for the diagonal
part of X. Scalar products of vectors are linear in the first place. [X,Y] = XY - YX.

A normal matrix is N = U M U* with U unitary and M diagonal, and ||A - N||_2^2 = ||U*AU - M||_2^2 is least for M = diag(U*AU). So

  (1.1)  dist(A)^2 = ||A||_2^2 - max over unitary U of ||diag(U*AU)||_2^2.

The maximum is attained, because the unitary group is compact, and so is the minimum in the definition of dist(A).

By Schur's theorem we may take A upper triangular, since dist and dep do not change under A -> V*AV with V unitary. Then A = D + T with D = diag(d_1, ..., d_n), the eigenvalues, and T strictly upper triangular; <D,T> = 0 and dep(A) = ||T||_2. If T = 0, both sides of the theorem are 0. Otherwise we scale A so that ||T||_2 = 1, and then ||A||_2^2 = ||D||_2^2 + 1.
We have to find a normal matrix N with ||A - N||_2^2 <= 1 - c. We use two kinds: for unitary U, by (1.1), dist(A)^2 <= ||A||_2^2 - ||diag(U*AU)||_2^2; and U*DU is normal.

**1.2. Multipliers.** For a function phi on the complex numbers and a matrix X let phi o X be the matrix with the entries phi(d_i - d_j) X_ij. Suppose

  phi(z) = int exp(i Re(conj(xi) z)) dnu(xi)

with a complex measure nu of finite total variation, and let ||phi||_A be the total variation of nu (nu is determined by phi). With the unitary matrices V_xi = diag(exp(i Re(conj(xi) d_j))) we have phi o X = int V_xi X V_xi* dnu(xi), so

  (1.2)  ||phi o X||_p <= ||phi||_A ||X||_p for all p in [1,oo] and all n.

Also ||phi psi||_A <= ||phi||_A ||psi||_A, ||.||_A is a norm, and it does not change when phi(z) is replaced by phi(tz), t > 0. If phi is real, then <phi o X, Y> = <X, phi o Y>. The matrix phi o X is strictly upper triangular if X is, and phi o commutes with taking the strictly upper triangular part. We need these functions, with z = x + iy.

 (a) gamma(z) = exp(-|z|^2/2). It is the integral of exp(i Re(conj(xi) z)) against a Gaussian probability density, so ||gamma||_A = 1.

 (b) k(z) = (1 - gamma(z))/z, k(0) = 0. It belongs to the density -i conj(xi) exp(-|xi|^2/2)/(2 pi |xi|^2), so ||k||_A = K_0 = int_0^oo exp(-r^2/2) dr = (pi/2)^(1/2). To see this, start from exp(-t|z|^2) = int exp(i Re(conj(xi) z)) q_t(xi) dxi with q_t(xi) = exp(-|xi|^2/(4t))/(4 pi t), t > 0. The derivative d/dx - i d/dy gives

   conj(z) exp(-t|z|^2) = int exp(i Re(conj(xi) z)) (-i/(2t)) conj(xi) q_t(xi) dxi.

   The left side, integrated over t from 0 to 1/2, is conj(z)(1 - exp(-|z|^2/2))/|z|^2 = k(z). On the right side the integral over t may be done first, because int |xi| q_t(xi) dxi = (pi t)^(1/2), and t^(-1/2) is integrable on (0,1/2). It gives -i conj(xi) times int_0^(1/2) exp(-|xi|^2/(4t))/(8 pi t^2) dt = exp(-|xi|^2/2)/(2 pi |xi|^2).

 (c) g(z) = tau(x) tau(y) with tau(x) = max(1 - |x|, 0). As tau(x) is the integral of exp(i xi x) against the probability density (1 - cos xi)/(pi xi^2), ||g||_A = 1. For 0 < lambda <= 1 we claim

   (1.3)  ||(1 - g(lambda z)) gamma(z)||_A <= K_1 lambda,  K_1 = 7/2.

   Put e(x) = exp(-x^2/2) and f(x) = (1 - tau(lambda x)) e(x) = min(lambda|x|, 1) e(x). From 1 - tau(lambda x) tau(lambda y) = (1 - tau(lambda x)) + tau(lambda x)(1 - tau(lambda y)) we get

     (1 - g(lambda z)) gamma(z) = f(x) e(y) + tau(lambda x) e(x) f(y),

   so the norm is at most 2||f||_A, where now ||.||_A is the norm for functions on the line; for a product of a function of x and a function of y the norms multiply. The function f is Lipschitz. We have |f| <= lambda |x| e. Where lambda|x| < 1, |f'| = lambda |1 - x^2| e; where lambda|x| > 1, |f'| = |x| e <= lambda x^2 e. So |f'| <= lambda (1 + x^2) e
   almost everywhere. If f(x) = int exp(i xi x) F(xi) dxi, then by Cauchy-Schwarz with the weight 1 + xi^2 and Plancherel's formula

     ||f||_A = int |F| <= (int dxi/(1 + xi^2))^(1/2) (int (1 + xi^2)|F|^2 dxi)^(1/2) = pi^(1/2) ((||f||^2 + ||f'||^2)/(2 pi))^(1/2),

   with the norms of L_2 on the line on the right. Here ||f||^2 <= lambda^2 int x^2 exp(-x^2) dx = lambda^2 pi^(1/2)/2 and ||f'||^2 <= lambda^2 int (1 + x^2)^2 exp(-x^2) dx = (11/4) lambda^2 pi^(1/2). So 2||f||_A <= lambda (2 (13/4) pi^(1/2))^(1/2) < 3.4 lambda.

**1.3. Triangular truncation.** Let Delta(X) be the strictly upper triangular part of X. For p in {4/3, 2, 4, 8} there is a constant C_p, independent of n, with

  (1.4)  ||Delta(X)||_p <= C_p ||X||_p for all X in M_n.

This holds for all 1 < p < oo and is a theorem of Macaev (I. C. Gohberg, M. G. Krein, Theory and Applications of Volterra Operators in Hilbert Space). For the four values that we need here is a proof, by Cotlar's identity.

For a matrix X with zero diagonal let H(X) = i(Delta(X) - Delta'(X)), Delta' the strictly lower triangular part. If X is Hermitian, so is H(X). For p in {2, 4, 8} let h_p be the least number with ||H(X)||_p <= h_p ||X||_p for all n and all Hermitian X in M_n with zero diagonal. Clearly h_2 = 1. Let X be such a matrix, W = Delta(X) and Y = H(X), so that X = W + W* and Y = i(W - W*). Then
XY + YX = 2i(W^2 - W*^2). This is Hermitian, and its diagonal is zero since W^2 is strictly upper triangular; so H(XY + YX) = i(2i W^2 + 2i W*^2) = -2(W^2 + W*^2). On the other hand X^2 - Y^2 = 2(W^2 + W*^2). Hence

  (1.5)  Y^2 = X^2 + H(XY + YX).

For p in {2, 4} this gives ||Y||_2p^2 = ||Y^2||_p <= ||X||_2p^2 + 2 h_p ||X||_2p ||Y||_2p, and so h_2p <= h_p + (1 + h_p^2)^(1/2). So h_4 <= 1 + 2^(1/2) and h_8 < 5.1.

For any X let X_0 = X - diag(X). The diagonal part is a mean of matrices VXV* with diagonal unitary V, so ||diag(X)||_p <= ||X||_p and ||X_0||_p <= 2||X||_p. Write X_0 = B + iB' with Hermitian B and B' of zero diagonal; their norms are at most ||X_0||_p. As Delta(X) = (X_0 - iH(X_0))/2, we get ||Delta(X)||_p <= (1 + 2h_p)||X||_p for p in {2, 4, 8}. Finally
<Delta(X),Y> = <X,Delta(Y)>, so by duality (1.4) holds for p = 4/3 with the constant for p = 4.

**1.4. Commutators with D and D*.** For p in {4/3, 2, 4, 8}, every n and every X in M_n

  (1.6)  ||[D*,X]||_p <= pi^2 C_p^2 ||[D,X]||_p.

*Proof.* The matrices have the entries conj(d_i - d_j) X_ij and (d_i - d_j) X_ij. So the first one comes from the second one, Y = [D,X], by multiplying the entries with s(d_i - d_j)^2, s(z) = conj(z)/|z| for z != 0; the places with d_i = d_j hold 0 in both. For z = |z| exp(i phi) != 0 we have

  int_0^(2 pi) exp(i theta) sgn(Re(exp(-i theta) z)) dtheta = exp(i phi) int_0^(2 pi) exp(iu) sgn(cos u) du = 4 z/|z|.

Fix theta and put a_j = Re(exp(-i theta) d_j). For all but finitely many theta, a_i = a_j only if d_i = d_j. Number the rows and columns anew such that a_j does not fall. Let Z be a matrix with Z_ij = 0 whenever d_i = d_j. Then the matrix with the entries sgn(a_i - a_j) Z_ij is the strictly lower part of Z minus the strictly upper part, in the new numbering. By (1.4), used for Z and Z*, its norm is
at most 2 C_p ||Z||_p. Taking the integral over theta, with the factor 1/4, we see that Z_ij -> ((d_i - d_j)/|d_i - d_j|) Z_ij has norm at most (2 pi/4) 2 C_p = pi C_p on these matrices. The same holds with the conjugate factors s(d_i - d_j), by taking adjoints. Use this twice, starting from Z = Y. QED

## 2. Good scales

Let s_1 >= s_2 >= ... be the nonzero singular values of T and T = sum s_j a_j b_j* a singular value decomposition, with orthonormal a_j and orthonormal b_j. So sum s_j^2 = 1. Fix

  Gamma = 225,  L = 2 Gamma = 450.

A scale is a number h = L^m, m an integer. For a scale h let

  t(h) = sum of the s_j >= h,  J_h = {j : h <= s_j < Lh},  n_h = |J_h|,  t_h = sum of s_j over J_h = t(h) - t(Lh),  mu_h = h t_h,  Y_h = h sum over J_h of a_j b_j*.

Call h **good** if t(h) > 0 and t(h) >= Gamma t(Lh). There are only finitely many good scales: if h > s_1, then t(h) = 0, and if Lh is at most the least nonzero singular value, then t(h) = t(Lh) > 0. For good h we have t_h >= (1 - 1/Gamma) t(h) > 0, and so

  (2.1)  t(h) <= 2 t_h,  t(Lh) <= t_h/(Gamma - 1);

  (2.2)  h^2 n_h <= mu_h <= sum over J_h of s_j^2 <= L mu_h, and hence the sum of mu_h over the good h is at most 1;

  (2.3)  ||Y_h||_oo = h,  ||Y_h||_p = h n_h^(1/p),  <Y_h,T> = mu_h.

For the last part of (2.2) note that the sets J_h are disjoint. The first three inequalities in (2.2) hold for every scale.

**Lemma 1.** Let mu be the sum of mu_h over the good scales. Then mu >= 1/(3L) = 1/1350.

*Proof.* Let h be a scale that is not good, with t(h) > 0. The largest scale with t > 0 is good, because there t(Lh) = 0. So there is a least k >= 1 such that h* = L^k h is good. The scales h, Lh, ..., L^(k-1) h are not good, and t > 0 there, as t does not grow with the scale and t(h*) > 0. So t(h) <= Gamma t(Lh) <= ... <= Gamma^k t(h*), and with (2.1)

  sum over J_h of s_j^2 <= Lh t(h) <= L L^(-k) h* Gamma^k t(h*) = L 2^(-k) h* t(h*) <= 2L 2^(-k) mu_{h*}.

Different h with the same h* have different k >= 1. So all scales that are not good together carry at most 2L mu of the sum of the s_j^2. By (2.2) the good ones carry at most L mu. Every nonzero s_j lies in exactly one J_h, so 1 <= 3L mu. QED

**Lemma 2.** Let h be good, V, V' unitary, ||X||_oo <= a and ||X||_1 <= b. Then |<VTV',X>| <= 2a mu_h/h + hb.

*Proof.* Split T into the part with s_j >= h, whose trace norm is t(h) <= 2 t_h = 2 mu_h/h, and the part with s_j < h, whose operator norm is at most h. QED

## 3. Two cases

Let kappa_1 = 1/4000, lambda = 1/(24 K_1) = 1/84 and kappa = lambda kappa_1. For a good scale h put

  g_h(z) = g(z/(kappa_1 h)),  gamma_h(z) = gamma(z/(kappa h)),  f_h = (1 - g_h)(1 - gamma_h),  so that 1 = g_h + (1 - g_h) gamma_h + f_h.

With w = z/(kappa h) we have g_h(z) = g(lambda w) and gamma_h(z) = gamma(w), so ||(1 - g_h) gamma_h||_A <= K_1 lambda by (1.3). Let X = ((1 - g_h) gamma_h) o Y_h. By (1.2) and (2.3), ||X||_oo <= K_1 lambda h and ||X||_1 <= K_1 lambda h n_h. So Lemma 2 and (2.2) give

  |<Y_h, ((1 - g_h) gamma_h) o T>| = |<X,T>| <= K_1 lambda (2 mu_h + h^2 n_h) <= 3 K_1 lambda mu_h = mu_h/8.

The sum of <Y_h,T> = mu_h over the good h is mu. So at least one of these two holds, all sums over the good scales:

  **(N)**  sum <Y_h, g_h o T> >= (3/4) mu;

  **(F)**  sum <Y_h, f_h o T> >= mu/8.

In case (N) much of T sits at places with d_i near d_j, in case (F) at places with d_i far from d_j, measured by the scale.

## 4. Case (N): rotations of finite rank inside small cells

**4.1. Cells.** Let h be good. Cut the complex plane into half-open squares (cells) of side kappa_1 h, by a shifted square grid. Let Pi(X) keep the entries X_ij with d_i and d_j in the same cell and put 0 elsewhere. For a uniformly random shift the points d_i, d_j lie in the same cell with probability tau(x) tau(y), where x + iy = (d_i - d_j)/(kappa_1 h), so the mean of Pi(T) is g_h o T.
So there is a shift for which <Y_h, Pi(T)> is at least its mean. We fix it, call the map Pi_h, and have

  v_h := <Y_h, Pi_h(T)> >= <Y_h, g_h o T>.

Let G' be the set of the good h with v_h >= mu_h/2. By (N) the sum of v_h over G' is at least (3/4) mu - mu/2 = mu/4. The map Pi_h satisfies <Pi_h(X),Y> = <X,Pi_h(Y)>, and ||Pi_h(X)||_oo <= ||X||_oo, since Pi_h(X) is block diagonal with blocks that are parts of X.

**4.2. Construction.** Let h^1 > h^2 > ... > h^m be the members of G'. We construct unitary matrices U_1, ..., U_m and disjoint sets I_1, ..., I_m of coordinates (elements of {1, ..., n}) such that

 (i) |I_j| <= 2 n_{h^j} and rank(U_j - 1) <= 2|I_j|, which is at most 4 n_{h^j};
 (ii) U_j commutes with the projections onto the coordinates in each cell of the grid of h^j;
 (iii) U_j e_i = e_i for every i in I_1, ..., I_{j-1}.

Suppose this is done up to j - 1. Write h = h^j, K for the union of I_1, ..., I_{j-1}, V = U_1 ... U_{j-1}, P for the projection onto the span of the e_i with i not in K, T_j = P V*T V P, and N for the sum of n_{h^i} over i < j. For i < j the scale h^i is at least Lh, and the sets J_{h^i} are disjoint, so N is at most the number of the s_j >= Lh, and N Lh <= t(Lh).

*T_j is close to T.* Put X = VP. Then X - 1 = (V - 1)P - (1 - P) has rank at most 4N + 2N = 6N by (i), and ||X - 1||_oo <= 2. We have

  T_j - T = X*TX - T = (X - 1)*TX + T(X - 1).

Each of the two terms has rank at most 6N, as it has the factor X - 1 or its adjoint, and as ||X - 1||_oo <= 2 and ||X||_oo <= 1, the k-th singular value of (X - 1)*TX and that of T(X - 1) are at most 2 s_k(T): the k-th singular value of BC is at most ||B||_oo s_k(C) and at most s_k(B) ||C||_oo, by s_k(C) = min over subspaces W of codimension k - 1 of max over unit v in W of |Cv|, used for BC and for its adjoint. So each has trace norm at most 2 (sum of the 6N largest singular values of T) <= 2 (t(Lh) + 6N Lh) <= 14 t(Lh). As ||Pi_h(Y_h)||_oo <= h, (2.1) gives

  <Y_h, Pi_h(T_j)> >= v_h - 28 h t(Lh) >= v_h - 28 mu_h/(Gamma - 1) = v_h - mu_h/8 >= (3/4) v_h.

*A large part of few singular values.* Let Q = Pi_h(T_j), with singular values s_1(Q) >= s_2(Q) >= ... . We have h (s_1(Q) + ... + s_{n_h}(Q)) >= <Y_h,Q> >= (3/4) v_h. For the first inequality let Q = sum s_i(Q) x_i y_i* be a singular value decomposition with orthonormal x_i and orthonormal y_i. Then <Y_h,Q>/h is the real part of the sum of <Q b_j, a_j> over j in J_h, so it is at most sum over i of s_i(Q) c_i with c_i = sum over j in J_h of |<b_j, y_i>| |<x_i, a_j>|. By Cauchy-Schwarz and Bessel's inequality c_i <= 1 for every i, and the sum of the c_i over i is at most the number n_h of the j. As the s_i(Q) do not grow with i, sum s_i(Q) c_i <= s_1(Q) + ... + s_{n_h}(Q). By Cauchy-Schwarz and h^2 n_h <= mu_h <= 2 v_h

  sum over i <= n_h of s_i(Q)^2 >= (9/16) v_h^2/(h^2 n_h) >= (9/32) v_h.

*Bases inside the cells.* The matrix Q is block diagonal for the cells, and its rows and columns with numbers in K are 0. So it has a singular value decomposition in which the singular vectors to nonzero singular values each lie in the span of the coordinates of one cell, and in the range of P. Take the n_h largest singular values (only the nonzero ones, if there are fewer). For
a cell a let E_a be the span of the chosen left and right singular vectors that belong to this cell. The dimensions of the E_a add up to at most 2 n_h. The compressions Q_a = P_{E_a} Q P_{E_a}, with P_{E_a} the orthogonal projection onto E_a, satisfy sum over a of ||Q_a||_2^2 >= (9/32) v_h.

For every square matrix X there is a complex number w with |w| = 1 such that the Hermitian part Re(wX) = (wX + (wX)*)/2 has ||Re(wX)||_2^2 >= ||X||_2^2/2: we have ||Re(wX)||_2^2 = ||X||_2^2/2 + Re(w^2 tr(X^2))/2, and the mean of the second term over w is 0. For an orthonormal basis u of eigenvectors of Re(wX) the sum of |<Xu,u>|^2 is at least the sum of
(Re w<Xu,u>)^2 = <Re(wX)u,u>^2, which is ||Re(wX)||_2^2. We use this in each E_a for Q_a, with w depending on a. So each E_a has an orthonormal basis such that, over all basis vectors u of all E_a,

  (4.1)  sum |<T_j u,u>|^2 = sum |<Qu,u>|^2 >= (9/64) v_h.

The equality holds since u lies in the span of the coordinates of one cell.

*The unitary matrix U_j.* The space E_a lies in the span of the coordinates of the cell a that are not in K. So there are at least dim E_a of these. Choose dim E_a of them; I_j is the set of all chosen coordinates, over all a, and E^0_a is the span of those chosen in the cell a. Let U_j map the chosen e_i of the cell a onto the chosen basis of E_a, extend this to a unitary map of
E_a + E^0_a onto itself, do this for every a, and let U_j be the identity on the orthogonal complement of all these spaces. Then (i), (ii) and (iii) hold; for (iii) note that all E_a and E^0_a lie in the range of P.

**4.3. The new diagonal.** Let U = U_1 ... U_m. For i in I_j, (iii) gives U e_i = U_1 ... U_j e_i = Vu with V = U_1 ... U_{j-1} and u = U_j e_i, one of the basis vectors in (4.1), which lies in the range of P. So (U*TU)_ii = <V*TVu,u> = <T_j u,u>. Let G = diag(U*TU). The sets I_j are disjoint, so by (4.1)

  (4.2)  ||G||_2^2 >= (9/64) (sum of v_h over G') >= (9/256) mu.

**4.4. The change of D.** Let h = h^j, C_j = U_j* D U_j - D and C'_j = U_j D U_j* - D. Let D' be the diagonal matrix with the centre of the cell of d_i in the place (i,i). Then U_j commutes with D', by (ii), and ||D - D'||_oo <= kappa_1 h/2^(1/2). So C'_j = [U_j - 1, D - D'] U_j* and C_j = -U_j* [U_j - 1, D - D'], and with (i)

  (4.3)  ||C_j||_oo, ||C'_j||_oo <= 4 kappa_1 h/2^(1/2) <= 3 kappa_1 h,  ||C_j||_1, ||C'_j||_1 <= 2 (kappa_1 h/2^(1/2)) 2 (4 n_h) <= 12 kappa_1 h n_h.

First, UDU* - D is the sum of V_j C'_j V_j* over j, with V_j = U_1 ... U_{j-1}. By Lemma 2 and (2.2)

  (4.4)  |<T, UDU* - D>| <= sum over G' of (6 kappa_1 mu_h + 12 kappa_1 h^2 n_h) <= 18 kappa_1 mu.

Secondly, C := U*DU - D is the sum of W_j* C_j W_j over j, with W_j = U_{j+1} ... U_m. The square of the norm of a term is at most ||C_j||_oo ||C_j||_1, and for scales h < h' in G' the scalar product of the two terms is at most (3 kappa_1 h)(12 kappa_1 h' n_{h'}) = 36 kappa_1^2 (h/h') h'^2 n_{h'}. For fixed h' the sum of h/h' over the scales h < h' is at most 1/(L - 1). So by (2.2)

  (4.5)  ||C||_2^2 <= 36 kappa_1^2 mu + 72 kappa_1^2 mu/(L - 1) <= 37 kappa_1^2 mu.

**4.5. The gain.** We have diag(U*AU) = D + diag(C) + G. Since ||D + C||_2 = ||D||_2, 2<D,diag(C)> = 2<D,C> = -||C||_2^2. Since <D,T> = 0, <D,G> = <D,U*TU> = <UDU*,T> = <UDU* - D,T> >= -18 kappa_1 mu by (4.4). Finally 2<diag(C),G> >= -||G||_2^2/4 - 4||C||_2^2. Together, by (4.2) and (4.5),

  ||diag(U*AU)||_2^2 - ||D||_2^2 >= (3/4)||G||_2^2 - 5||C||_2^2 - 36 kappa_1 mu >= (27/1024 - 185/16000000 - 9/1000) mu >= mu/60.

As ||A||_2^2 = ||D||_2^2 + 1, (1.1) gives

  (4.6)  dist(A)^2 <= 1 - mu/60 in case (N).

## 5. Case (F): small rotations, ordered by scale

In this section all sums over h, h' are over the good scales, C denotes constants that depend on nothing (kappa and kappa_1 are fixed numbers) and may change from line to line, and M_h = h^2 n_h. By (2.2) the sum of the M_h is at most 1.

**5.1. The rotations.** Let k_h(z) = (1 - gamma_h(z))/z, k_h(0) = 0. This is (kappa h)^(-1) k(z/(kappa h)), so ||k_h||_A <= K_0/(kappa h). Let

  R_h = Delta(k_h o ((1 - g_h) o Y_h)).

Then [D,R_h] = Delta(f_h o Y_h), as z k_h(z)(1 - g_h(z)) = f_h(z). By (1.2), (1.4) and (2.3), and since 1 - g_h and 1 - gamma_h have norm at most 2,

  (5.1)  ||R_h||_p <= C n_h^(1/p),  ||[D,R_h]||_p <= C h n_h^(1/p),  ||[D,R_h*]||_p = ||[D*,R_h]||_p <= C h n_h^(1/p)  for p in {4/3, 2, 4, 8}.

The equality holds because [D,R_h*] = -[D*,R_h]*; the bound after it is (1.6).

Let 0 < beta <= 1, to be chosen at the end, and Z_h = beta (R_h - R_h*), a skew-Hermitian matrix; U_h = exp(Z_h), a unitary one; and C_h = U_h* D U_h - D. We have |exp(ix) - 1| <= |x| for real x, and C_h = int_0^1 exp(-sZ_h) [D,Z_h] exp(sZ_h) ds. So

  (5.2)  ||U_h - 1||_p <= ||Z_h||_p <= C beta n_h^(1/p),  ||C_h||_p <= ||[D,Z_h]||_p <= C beta h n_h^(1/p)  for p in {4/3, 2, 4, 8}.

**5.2. The main term.** R_h* is strictly lower triangular, hence so is [D,R_h*], and <T,[D,R_h*]> = 0. So

  (5.3)  <T,[D,Z_h]> = beta <T,Delta(f_h o Y_h)> = beta <T,f_h o Y_h> = beta <f_h o T,Y_h>,  and in case (F) the sum over h is at least beta mu/8.

**5.3. The order.** Let U be the product of the U_h with h increasing from left to right; it is finite, as there are finitely many good scales. Then

  (5.4)  U*DU - D = sum over h of W_h* C_h W_h,  W_h the product of the U_{h'} with h' > h, h' increasing from left to right.

**Lemma 3.** |<T, U*DU - D> - sum over h of <T,[D,Z_h]>| <= C beta^2 and ||U*DU - D||_2^2 <= C beta^2.

*Proof.* Step 1: the expansion. We put the factors of W_h on one at a time. If O is the product of some of them and h' the next scale, then with B = O* C_h O

  U_{h'}* B U_{h'} - B = U_{h'}* [B, U_{h'} - 1].

So <T, W_h* C_h W_h> - <T,C_h> is a sum over h' > h of real parts of traces of products of three factors: T* times unitary matrices, C_h with unitary matrices on both sides, and U_{h'} - 1, in one of the two orders, two such traces for each h'. Next,

  C_h - [D,Z_h] = int_0^1 int_0^s exp(-rZ_h) [[D,Z_h],Z_h] exp(rZ_h) dr ds,

which gives, after scalar multiplication with T, a mean of two traces of the same kind, with the factor 1/2, with [D,Z_h] in place of C_h and Z_h in place of U_{h'} - 1, h' = h. By (5.2) the factors have the same bounds.

Step 2: the parts of T. For an integer l let T_l be the part of T with the singular values in [2^l, 2^(l+1)) and m_l the sum of the squares of these. The sum of the m_l is 1. The number of these singular values is at most m_l 4^(-l), so ||T_l||_p <= 2 * 2^l (m_l 4^(-l))^(1/p). We insert T = sum T_l and use Hoelder's inequality with (5.2) for h <= h':

 - if 2^l <= h', with the exponents 8 for T_l, 8 for C_h and 4/3 for U_{h'} - 1. The bound is C beta^2 times 2^(3l/4) m_l^(1/8) h^(3/4) M_h^(1/8) h'^(-3/2) M_{h'}^(3/4), which is

   (5.5)  C beta^2 (2^l/h')^(3/4) (h/h')^(3/4) m_l^(1/8) M_h^(1/8) M_{h'}^(3/4);

 - if 2^l > h', with the exponents 4/3 for T_l, 8 for C_h and 8 for U_{h'} - 1. The bound is C beta^2 times 2^(-l/2) m_l^(3/4) h^(3/4) M_h^(1/8) h'^(-1/4) M_{h'}^(1/8), which is

   (5.6)  C beta^2 (h/2^l)^(1/2) (h/h')^(1/4) m_l^(3/4) M_h^(1/8) M_{h'}^(1/8).

Step 3: the sums. In both cases the exponents of m_l, M_h, M_{h'} add up to 1, so the product of these powers is at most m_l + M_h + M_{h'}. It remains to see that for each fixed one of l, h, h' the sum over the other two of the weights

  (2^l/h')^(3/4) (h/h')^(3/4) for h <= h', 2^l <= h',  and  (h/2^l)^(1/2) (h/h')^(1/4) for h <= h' < 2^l

is at most C. The scales are powers of L, so all sums are geometric.
 First weight. Fixed h': sum over l and sum over h, each at most C. Fixed l: the sum over h is at most C, and then the sum of (2^l/h')^(3/4) over h' >= 2^l is at most C. Fixed h: the sum over l is at most C, and then the sum of (h/h')^(3/4) over h' >= h is at most C.
 Second weight, which is h^(3/4) h'^(-1/4) 2^(-l/2). Fixed h': the sum over h <= h' is at most C h'^(1/2) 2^(-l/2), and then the sum over 2^l > h' is at most C. Fixed l: again at most C h'^(1/2) 2^(-l/2) for the sum over h, and then the sum over h' < 2^l is at most C. Fixed h: the sum over 2^l > h' is at most C (h/h')^(3/4), and then the sum over h' >= h is at most C.

So the total is at most C beta^2 (sum of m_l + 2 sum of M_h) <= 3C beta^2, which is the first statement.

Step 4: the norm. By (5.4) the square of the norm is the sum of all scalar products of two terms. For h = h' such a product is ||C_h||_2^2 <= C beta^2 M_h, and for h < h' it is at most

  ||C_h||_4 ||C_{h'}||_{4/3} <= C beta^2 h n_h^(1/4) h' n_{h'}^(3/4) = C beta^2 (h/h')^(1/2) M_h^(1/4) M_{h'}^(3/4) <= C beta^2 (h/h')^(1/2) (M_h + M_{h'}).

The sum of (h/h')^(1/2) over one of the two scales is at most C, and the sum of the M_h is at most 1. QED

**5.4. The gain.** Let C_0 >= 1 be a constant with which Lemma 3 holds. The matrix U*DU is normal, and A - U*DU = T - (U*DU - D). So by (5.3) and Lemma 3

  dist(A)^2 <= 1 - 2<T, U*DU - D> + ||U*DU - D||_2^2 <= 1 - 2(beta mu/8 - C_0 beta^2) + C_0 beta^2 = 1 - beta mu/4 + 3 C_0 beta^2.

Take beta = mu/(24 C_0), which is at most 1 since mu <= 1. Then

  (5.7)  dist(A)^2 <= 1 - mu^2/(192 C_0) in case (F).

## 6. End of the proof of Theorem 1, and the Corollary

By Lemma 1, mu >= 1/1350. So (4.6) and (5.7) give dist(A)^2 <= 1 - c with c = min(1/(60 * 1350), 1/(192 * 1350^2 C_0)) > 0, a number that does not depend on n or A. This is Theorem 1. The Corollary is the same inequality written with (1.1). QED

## 7. Upper bounds for c

**7.1. Proposition 2 (a).** Let A be in M_2. Both dist and dep are the same for A and A - z, z a number: a normal matrix minus a scalar matrix is normal, and ||A - z||_2^2 - ||A||_2^2 and the sum of the |lambda_i - z|^2 - |lambda_i|^2 are both -2 Re(conj(z) tr A) + 2|z|^2. So let tr A = 0 and A = x_1 S_1 + x_2 S_2 + x_3 S_3 with the Pauli matrices S_j and
x = a + ib, a and b real vectors in R^3. An orthonormal basis u, u' of C^2 belongs to a unit vector r in R^3 with <Au,u> = x.r = -<Au',u'>, and every r occurs. So the maximum in (1.1) is 2 max over r of ((a.r)^2 + (b.r)^2) = 2 p, where p >= q >= 0 are the two largest eigenvalues of the matrix aa^T + bb^T, whose rank is at most 2. Also ||A||_2^2 = 2(|a|^2 + |b|^2) = 2(p + q),
hence dist(A)^2 = 2q. The eigenvalues of A are the two square roots of x.x, and pq = |a|^2|b|^2 - (a.b)^2, so

  |x.x|^2 = (|a|^2 - |b|^2)^2 + 4(a.b)^2 = (p + q)^2 - 4pq = (p - q)^2.

So dep(A)^2 = 2(p + q) - 2(p - q) = 4q = 2 dist(A)^2. QED

**7.2. Proposition 2 (b).** Let w_0, ..., w_{n-1} be positive numbers that are not all equal, n >= 3, and let A in M_n have the entries A_{i,i+1} = w_i, with the indices 0, ..., n-1 taken mod n, and 0 elsewhere. Let S be the sum of the w_i^2 and P their product. A^n is the scalar matrix w_0 ... w_{n-1}, so |lambda|^2 = P^(1/n) for every eigenvalue, and
dep(A)^2 = S - n P^(1/n). This is positive by the inequality between the arithmetic and the geometric mean.

Suppose that real numbers y_i satisfy

  (7.1)  (sum w_i x_i x_{i+1})^2 <= (sum y_i x_i^2)(sum x_i^2) for all real x_0, ..., x_{n-1} >= 0.

Let u^1, ..., u^n be an orthonormal basis of C^n. For each of its vectors u, |<Au,u>| <= sum w_i |u_i||u_{i+1}|, so |<Au,u>|^2 <= sum y_i |u_i|^2 by (7.1), as |u| = 1. The sum over the basis is at most Y = sum y_i. By (1.1)

  (7.2)  dist(A)^2 >= S - Y.

For (7.1) it is enough that (sum y_i x_i^2)(sum x_i^2) - (sum w_i x_i x_{i+1})^2 is m^T G m plus a polynomial without negative coefficients, where m is the vector of all products x_i x_j, i <= j, and G is a positive definite matrix.

Take n = 5 and w = (1, 1, 1, 1, 4). Then S = 20, P^(1/5) = 16^(1/5) and dep(A)^2 = 20 - 5 * 16^(1/5) = 11.29... . The file result.json holds y with Y = 12.9012 and a matrix G for these w, in whole numbers over 10000, and verify.py checks with whole numbers that G is positive definite, that no coefficient of the rest is negative, and that
S - Y >= (5/8)(S - 5 * 16^(1/5)), the right side being 7.0590... . So dist(A)^2 >= (5/8) dep(A)^2. QED

**7.3. What is not known.** The value of the largest c is open. For n = 7 a numerical search found matrices for which the best normal matrix that was found has squared distance about (1 - 0.3375) dep(A)^2. This suggests c < 0.338, but it is no proof, since a better normal matrix may exist.

## 8. What is quoted

The proof uses Schur's triangular form, singular value decompositions, the min-max formula for singular values, Hoelder's inequality for Schatten norms and Plancherel's formula, all standard. Triangular truncation (1.4) is a theorem of Macaev, in the book of Gohberg and Krein, which was not opened; what is needed of it is proved in 1.3. Nothing about normal completions is used.

Not used, but the background: dist(A)^2 <= (1 - 1/n) dep(A)^2 was conjectured by Laszlo (Math. Pannonica 9 (1998) 121-129, not opened), and became a theorem through S. Friedland's work on normal completions (SIAM J. Matrix Anal. Appl. 23 (2002) 896-902, not opened). The sharper form, known here from later papers only, is
dist(A)^2 <= sum over i < j of ((j - i)/(j - i + 1)) |t_ij|^2 for A = D + T as in 1.1. It gives a fixed gain when T is concentrated near the diagonal, and only 1/n in general. The functional max over U of ||diag(U*AU)||_2 was studied by R. Gabriel (J. reine angew. Math. 307/308 (1979) 31-52) and J. Dazord (Linear Algebra Appl. 254 (1997) 67-77 and 280 (1998) 173-187); these
papers were not opened (STATEMENT.md).

## 9. What the programs check

verify.py checks the last step of 7.2 with whole numbers, and nothing else. It says nothing about Theorem 1.

check_lemmas.py computes both sides of the displayed formulas on examples, from the definitions and in floating point:

- 1.1 to 1.4: (1.1), the density of k and its total variation, the two integrals and the norm behind (1.3), (1.2) for random matrices; (1.5), the bounds for H and Delta, the integral for z/|z| and (1.6);
- sections 2 and 3: (2.1) to (2.3) and Lemma 1 for 4000 lists of singular values, Lemma 2, the bound for the middle term, and that (N) or (F) holds;
- section 4: the construction is carried out literally, with the constants of the text, for two matrices of order 472 with two good scales; every inequality from 4.1 to 4.5 is compared, and the numbers in 4.5 are exact fractions;
- section 5: the identities in 5.1, (5.1) with the constants of section 1, (5.2), (5.3), (5.4), the bound from steps 1 and 2 of Lemma 3 with Hoelder's inequality for each triple, the powers in (5.5) and (5.6), the sums of the weights in step 3, step 4, and (5.7). To have several good scales in matrices of order 62, these examples use L = 3, Gamma = 3/2 and larger kappa, kappa_1;
- section 7: (a) for random matrices, by a search for the best basis; (7.1) at random points, and (7.2) against the best basis that a search found (sum 12.80 against Y = 12.90).

The programs take the numbers o L^m with an offset o as scales, so that small examples have two good scales. No step of the proof uses more about the scales than that each is L times the one before.

With --self-test the same program puts 14 wrong variants into these statements and expects each to be noticed.

Not checked by program: that the constants C in section 5 do not depend on n (this rests on 1.2 to 1.4 and on step 3 of Lemma 3), the interchange of integrals in 1.2 (b), and all statements beyond the examples.
