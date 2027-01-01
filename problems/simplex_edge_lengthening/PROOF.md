# Proof: lengthening the edges of a simplex

The source is R. E. Schwartz, "Lengthening a tetrahedron", Geom. Dedicata (2014), doi:10.1007/s10711-014-0007-y, arXiv:1407.4104v5 (there with the title "Unit Lengthenings of Tetrahedra"). He proves for tetrahedra (for t = 1, which gives every t by scaling): if every edge grows by t, the new tetrahedron exists and its volume grows at least by the factor (1 + t/(mean edge))^3 (Theorem 1.1, by a long exact computation), and in every dimension that the new simplex exists and has larger volume
(Theorem 1.2). On p. 6 he wishes for a conceptual proof of his Theorem 1.4, where only some of the edges grow, and for hyperbolic and spherical versions of his results.

**What is proved here.** Theorem 2: the sharp factor (1 + t/(mean edge))^n in every dimension n. Theorem 3: in hyperbolic space the lengthened simplex always exists and has larger volume. Proposition 4: a condition under which it exists on a sphere, where it can fail in general.

**What is not.** His Theorem 1.4 and Corollary 1.6, on lengthening only some of the edges, are not treated. No sharp factor is claimed in hyperbolic space, and nothing on spherical volume.

**Used from the literature:** Schoenberg's criterion (footnote (S)), Minkowski's determinant inequality, Schur's product theorem. The inequality that the trace step in Lemma 3 proves is known: it is Corollary 2 of J. Vybíral, "A variant of Schur's product theorem and its applications", arXiv:1909.11726v2, with another proof there. Related and to be compared: I. Rivin, arXiv:math/0308239, Remark 3.6 and Corollary 4.3.

## 1. Powers of the edges, and lengthening all edges (Euclidean)

**Notation.** n >= 2, m = n+1. X = [x_0,...,x_n] is a nondegenerate n-simplex with edge lengths d_ij; V, R, r, h_i are its
volume, circumradius, inradius, and altitude from x_i. The regular n-simplex with edge 1 has
rho^2 = n/(2(n+1)) (circumradius), eta^2 = (n+1)/(2n) (altitude), so 2 rho eta = 1; its inradius is r_* = eta/(n+1); call its volume V_*.
For 0 < s <= 1 let X^s be the n-simplex with edge lengths d_ij^s. It exists and is nondegenerate (Schoenberg; see the footnote (S)).

### Theorem 1
For 0 < s < 1:
 (a) R(X^s) <= R(X)^s rho^(1-s);
 (b) h_i(X^s) >= h_i(X)^s eta^(1-s) for every vertex i;
 (c) V(X^s) >= V(X)^s V_*^(1-s);
 (d) r(X^s) >= r(X)^s r_*^(1-s).
In each of (a), (c), (d), and in (b) for any single i, equality holds only if X is regular.

(c) with n = 2, s = 1/2 is exactly the Finsler-Hadwiger inequality: 16 area(sqrt a, sqrt b, sqrt c)^2 = 2(ab+bc+ca) - (a^2+b^2+c^2) >= 4 sqrt3 F.
For n = 2 and all s, (c) and an inequality for R are due to Oppenheim (1974).

### Lemma 1 (one-line identity for the circumradius)
Let y_0,...,y_n be a nondegenerate simplex with circumcentre o, circumradius Q and squared edges D_ij. For real l_i with sum 1,
    sum_{i<j} l_i l_j D_ij = Q^2 - |sum l_i y_i - o|^2.
So Q^2 = max over such l of sum_{i<j} l_i l_j D_ij.
*Proof.* Put o = 0. D_ij = 2Q^2 - 2 y_i.y_j also for i = j (both sides 0). Hence (1/2) sum_{i,j} l_i l_j D_ij = Q^2 - |sum l_i y_i|^2. The right side is maximal at the barycentric coordinates of o. QED

### Lemma 2 (power series)
For 0 < s < 1 write 1-(1-b)^s = sum_{k>=1} a_k b^k. Then a_1 = s, all a_k > 0, sum a_k = 1, and there is a power series
kappa(b) = sum_{k>=1} c_k b^k with c_k >= 0, c_1 > 0, sum c_k = 1 and
    1-(1-b)^s - s b = (1-s) kappa(b)^2 for |b| <= 1.
Moreover kappa(b) = 0 with -1 <= b <= 1 only for b = 0.
*Proof.* a_k = s(1-s)(2-s)...(k-1-s)/k! > 0. The series at b = 1 has positive terms and sum 1 by Abel's theorem.
Put g_j = a_{j+2}/a_2, j >= 0, G(b) = sum g_j b^j. Then g_0 = 1, g_j > 0 and g_{j+1}/g_j = (j+2-s)/(j+3) increases with j, that is g_j^2 <= g_{j-1} g_{j+1}.
Kaluza's theorem: under these conditions 1/G(b) = 1 - B(b), B(b) = sum_{j>=1} beta_j b^j with beta_j >= 0.
 [Proof for completeness. beta is defined by g_k = sum_{j=1}^{k} beta_j g_{k-j}, so beta_1 = g_1 > 0. Suppose beta_1,...,beta_k >= 0. With q = g_{k+1}/g_k,
    beta_{k+1} = g_{k+1} - sum_{j=1}^{k} beta_j g_{k+1-j} = sum_{j=1}^{k} beta_j ( q g_{k-j} - g_{k+1-j} ) >= 0, because g_{k+1-j}/g_{k-j} <= g_{k+1}/g_k.]
As g_k >= beta_k g_0 = beta_k >= 0, the series B converges absolutely where G does, so for |b| <= 1, and G (1 - B) = 1 holds there also for the values of the series.
G(1) = (1-s)/a_2 is finite. For 0 <= b < 1, B(b) = 1 - 1/G(b) < 1 - 1/G(1), so by monotone convergence B(1) = 1-1/G(1) < 1, and |B(b)| <= B(1) < 1 for |b| <= 1.
So (1-B)^(-1/2) = sum_j binom(2j,j) 4^(-j) B^j converges absolutely on |b| <= 1, has nonnegative coefficients and constant term 1, and its square is G.
Take kappa(b) = b sqrt(a_2/(1-s)) (1-B(b))^(-1/2). Then (1-s) kappa^2 = a_2 b^2 G = sum_{k>=2} a_k b^k. kappa(1)^2 = (1 - s)/(1-s) = 1 and kappa(1) > 0.
Zeros: the left side is 0 iff (1-b)^s = 1 - s b. The function (1-b)^s is strictly concave on [-1,1] and 1-sb is its tangent at 0, so b = 0. QED

### Lemma 3 (the main step)
Let B = (b_ij) be a real positive semidefinite m x m matrix with b_ii = 1 and B - (1/m)J >= 0 (J = all ones). Let l be a real vector with sum 1. Then
    sum_{i,j} l_i l_j (1-b_ij)^s <= 1 - 1/m.
Equality forces: b_ij = 0 for all i != j.
*Proof.* Since sum l_i = 1, we must show sum l_i l_j [1-(1-b_ij)^s] >= 1/m. (Diagonal terms: 1-(1-1)^s = 1, fine.)
By Lemma 2 the bracket is s b_ij + (1-s) kappa(b_ij)^2. First, l^T B l >= (1/m)(sum l_i)^2 = 1/m.
Second, K = (kappa(b_ij)) is positive semidefinite, being an absolutely convergent sum of Schur powers of B with coefficients >= 0, and K_ii = 1.
Write K_ij = w_i.w_j with vectors w_i in R^m, |w_i| = 1. Let S = sum_i l_i w_i w_i^T, a symmetric m x m matrix with trace sum l_i = 1. Then
    sum l_i l_j kappa(b_ij)^2 = sum l_i l_j (w_i.w_j)^2 = tr(S^2) >= (tr S)^2/m = 1/m.
Adding, s/m + (1-s)/m = 1/m.
Equality: S has m eigenvalues with equality in Cauchy-Schwarz, so S = I/m. So the w_i span R^m and are a basis. From S w_j = w_j/m we get
sum_i l_i (w_i.w_j) w_i = w_j/m, so l_i (w_i.w_j) = 0 for i != j and l_j = 1/m. Hence w_i.w_j = kappa(b_ij) = 0, so b_ij = 0 for i != j. QED
(The trace step says that sum l_i l_j K_ij^2 >= (sum l_i)^2/m for every positive semidefinite m x m matrix K with ones on the diagonal, which is Vybíral's Corollary 2.)

### Proof of Theorem 1
**(a)** Place the circumcentre of X at 0: x_i = R v_i, |v_i| = 1, d_ij^2 = 2R^2 (1-c_ij), C = (v_i.v_j) >= 0, c_ii = 1.
Put B = (1/m) J + ((m-1)/m) C. Then b_ii = 1, B - J/m >= 0, and 1 - c_ij = (m/(m-1)) (1-b_ij).
By Lemma 1 for X^s there is l with sum 1 and
    R(X^s)^2 = (1/2) sum_{i,j} l_i l_j d_ij^{2s} = (1/2) (2R^2 m/(m-1))^s sum l_i l_j (1-b_ij)^s <= (1/2) (2R^2 m/(m-1))^s (m-1)/m = R^{2s} ((m-1)/(2m))^{1-s} = R^{2s} rho^{2(1-s)}.
(The diagonal terms are 0 on both sides, s > 0.) Equality gives b_ij = 0, c_ij = -1/(m-1) for all i != j: X is regular.

**(b)** Take i = 0 and invert in the unit sphere about x_0: x_j* = x_0 + (x_j-x_0)/|x_j-x_0|^2 (j >= 1). Then |x_j*-x_0| = 1/d_0j and |x_j*-x_k*| = d_jk/(d_0j d_0k).
The hyperplane through x_1..x_n, at distance h_0 from x_0, goes to the sphere through x_0 with diameter 1/h_0. So the simplex X* = [x_0,x_1*,...,x_n*]
(nondegenerate, its edges at x_0 are multiples of the independent vectors x_j-x_0) has circumradius 1/(2 h_0(X)).
The same construction for X^s gives edges d_0j^{-s} and (d_jk/(d_0j d_0k))^s, that is (X^s)* is congruent to (X*)^s. By (a),
    1/(2h_0(X^s)) = R((X*)^s) <= (1/(2h_0(X)))^s rho^{1-s}, so h_0(X^s) >= h_0(X)^s (1/(2 rho))^{1-s} = h_0(X)^s eta^{1-s}.
Equality: X* is regular, and then X, its inverse, has edges d_0j equal and d_jk = d_0j d_0k |x_j*-x_k*| equal to them (if X* has edge e, d_0j = 1/e, d_jk = e/e^2): X is regular.

**(c)** Induction on n. For n = 1, V = d and equality holds always (V_* = 1). For n >= 2, V(X) = h_0(X) V(F)/n with F the facet opposite x_0, and F^s is the facet of X^s.
Multiply (b) by (c) for F. The regular simplex gives equality, so the constants match. Equality in (c) forces equality in (b), so X is regular.

**(d)** 1/r = sum 1/h_i (n+1 terms). By (b) and Hoelder, 1/r(X^s) <= eta^{-(1-s)} sum h_i^{-s} <= eta^{-(1-s)} (n+1)^{1-s} r^{-s} = r^{-s} r_*^{-(1-s)}. QED

### Corollary 1 (all other exponents; Ji Chen 1989 for n = 2)
If p > 1 and X^p exists, all four inequalities reverse for X^p (apply Theorem 1 to X^p with s = 1/p).
In particular V(X^s)^(1/s) V_*^(-1/s) is nonincreasing in s on (0,1] (apply (c) to X^t with exponent s/t).

### Corollary 2 (Korchmaros' inequality)
V(X) <= V_* (prod_{i<j} d_ij)^{2/(n+1)}.
*Proof.* Let phi(s) = log V(X^s), a smooth function near s = 0 (the determinant is positive there), phi(0) = log V_*. By (c), phi(s) - phi(0) >= s (phi(1)-phi(0)), so phi'(0) >= log V(X) - log V_*.
log V as a function of the logs of the edges has at the regular simplex equal partial derivatives (symmetry) with sum n (homogeneity). So phi'(0) = n * mean of log d_ij = (2/(n+1)) sum log d_ij. QED
(Known inequality, G. Korchmaros 1974; here only a check that (c) contains it.)

### Theorem 2 (lengthening; the sharp form in every dimension)
For t > 0 let X_t be the simplex with edges d_ij + t. It exists and
    V(X_t)^{1/n} >= V(X)^{1/n} + t V_*^{1/n}, equality only for X regular.
Consequently V(X_t)/V(X) >= (1 + t/dbar)^n with dbar = mean of the n(n+1)/2 edge lengths, again with equality only for X regular.
*Proof.* For a symmetric zero-diagonal array D let G(D)_{jk} = (D_0j + D_0k - D_jk)/2, 1 <= j,k <= n. If D is the array of squared edges of a simplex Y, G is its Gram matrix at y_0 and det G = (n! V(Y))^2.
G is linear in D and (d+t)^2 = d^2 + 2t d + t^2 off the diagonal. d_ij = (d_ij^{1/2})^2 are the squared edges of X^{1/2}, and 1 those of the regular simplex. So G((d+t)^2) is a sum of three positive definite matrices; X_t exists,
and by Minkowski's determinant inequality and Theorem 1(c) with s = 1/2, writing u = (n!V)^{1/n}, u_* = (n!V_*)^{1/n},
 (n! V(X_t))^{2/n} >= u^2 + 2t (n! V(X^{1/2}))^{2/n} + t^2 u_*^2 >= u^2 + 2t u u_* + t^2 u_*^2 = (u + t u_*)^2.
Second statement: by Corollary 2 and AM-GM V^{1/n} <= V_*^{1/n} (geometric mean of the edges) <= V_*^{1/n} dbar, so V(X_t)^{1/n} >= V^{1/n} + t V_*^{1/n} >= V^{1/n}(1 + t/dbar). Equality here forces equality in the first statement, so X is regular. QED

For n = 3 the second statement is Theorem 1.1 of R. E. Schwartz, "Lengthening a tetrahedron" (Geom. Dedicata 2014), proved there by about an hour of exact integer computation. His Theorem 1.2 gives existence of X_t and V(X_t) > V(X) in all dimensions. The existence part (n = 3) is also the conjecture of Wirth and Dreiding (Elem. Math. 68 (2013), p. 64).

**Footnote (S).** x^s = const * int_0^inf (1-e^{-ux}) u^{-1-s} du, and for distinct points (e^{-u|x_i-x_j|^2}) is positive definite, so for w != 0 with sum 0, -sum w_i w_j d_ij^{2s} > 0. That is Schoenberg's criterion for the d_ij^s to be the edges of a nondegenerate simplex.

## 2. Hyperbolic and spherical simplices

Schwartz, p. 6: "It would be very nice to prove hyperbolic or spherical versions of these results, and then deduce the Euclidean results as limiting cases. I have no idea how to do this."

**Notation.** <.,.> is the Lorentz form on R^{n,1}, H^n = {<x,x> = -1, first coordinate > 0}, where the first coordinate is the one with the minus sign, cosh d(x,y) = -<x,y>. For points x_0..x_{m-1} let C = (cosh d_ij), so -C is their Gram matrix: it has at most one negative eigenvalue. o means entrywise.

### Theorem 3 (hyperbolic)
Let x_0..x_{m-1} be points of a hyperbolic space with distances d_ij, and t > 0.
 (a) There is a nondegenerate simplex y_0..y_{m-1} in H^{m-1} with d(y_i,y_j) = d_ij + t for all i != j.
 (b) If the x_i span a nondegenerate n-simplex X in H^n (m = n+1), then the new simplex Y has vol(Y) > vol(X).
     More: the projective map X -> Y that takes x_i to y_i increases n-dimensional volume at every point.

**Lemma 4.** C^{o(-a)} is positive semidefinite for every a > 0.
*Proof.* Klein coordinates: x_i = z_i (1,p_i) with the first coordinate z_i > 0 and |p_i| < 1, so cosh d_ij = z_i z_j (1 - p_i.p_j). The series (1-u)^{-a} has positive coefficients and |p_i.p_j| < 1, so (1-p_i.p_j)^{-a} is a sum of Schur powers of a Gram matrix with coefficients > 0; the factors (z_i z_j)^{-a} do not change definiteness. QED

*Proof of (a).* Write sqrt(1-u) = 1 - sum_{k>=1} c_k u^k, all c_k > 0, sum c_k = 1. As sinh d = cosh d sqrt(1 - cosh^{-2} d) for d >= 0,
    S := (sinh d_ij) = C - P, P := sum_k c_k C^{o(1-2k)}, also on the diagonal (0 = 1 - 1). By Lemma 4, P >= 0.
Let M have diagonal entries -1 and entries -cosh(d_ij + t) = -cosh t C_ij - sinh t S_ij for i != j. Then
    M = -cosh t C - sinh t S + (cosh t - 1) I = -e^t C + Q, Q := sinh t P + (cosh t - 1) I, which is positive definite.
-e^t C is >= 0 on a subspace of codimension at most 1, so M is positive definite there; as M_00 = -1, M has exactly one negative eigenvalue and m-1 positive ones.
So M is the Gram matrix of a basis y_0..y_{m-1} of R^{m-1,1} with <y_i,y_i> = -1. Since M_ij < 0 the y_i lie on the same sheet (change all signs if needed), and d(y_i,y_j) = d_ij + t. QED (a)

*Proof of (b).* Let L be the linear map with L x_i = y_i. For v = sum a_i x_i: <Lv,Lv> = a^T M a = e^t <v,v> + q(v) with q(v) = a^T Q a positive definite.
Two forms of which one is definite can be diagonalised together: there is a Lorentz basis with <v,v> = sum_{i<=n} v_i^2 - v_0^2 and e^{-t} q(v) = sum q_i v_i^2, all q_i > 0. So
    e^{-t}<Lv,Lv> = sum_{i<=n} (1+q_i) v_i^2 - (1-q_0) v_0^2, and q_0 < 1 because M has a negative eigenvalue.
The map f(v) = Lv/|Lv|, |w| := sqrt(-<w,w>), of the cone over X (where <Lv,Lv> < 0) is the projective map X -> Y. Its Jacobian for hyperbolic volume at v in X is |det L| / |Lv|^{n+1}
[|w|^{-(n+1)} dw is the scale-invariant density of the cone, which is hyperbolic volume times d|w|/|w|]. Here |det L| = e^{t(n+1)/2} (prod_{i<=n}(1+q_i) (1-q_0))^{1/2}, and, as v_0^2 = 1 + sum v_i^2,
    e^{-t}|Lv|^2 = (1-q_0) - sum_{i<=n} (q_i+q_0) v_i^2 <= 1-q_0.
So the Jacobian is >= (prod(1+q_i))^{1/2} (1-q_0)^{-n/2} > 1. QED (b)

*Limit.* For a Euclidean simplex D, realise e*D nearly in H^n and let e -> 0 with t = e*s: (a), (b) give Schwartz's Theorem 1.2 (with >=; the sharp form is Theorem 2 above).

### Proposition 4 (spherical)
False in general: three points of S^2 with perimeter close to 2 pi. But: if x_0..x_{m-1} are distinct points of a sphere S^N on a small sphere of angular radius r < pi/2, and 0 < t <= arcsin(cos^2 r), then there are linearly independent points y_i in S^{m-1} with d(y_i,y_j) = d_ij + t. The bound does not depend on m.
*Proof.* C = (cos d_ij) = cos^2 r J + sin^2 r W, W the Gram matrix of unit vectors, J all ones. With c_k as above, sin d = 1 - sum c_k cos^{2k} d on [0,pi], so (sin d_ij) = J - sum c_k C^{o 2k}.
Let M have diagonal 1 and entries cos(d_ij+t) = cos t C_ij - sin t sin d_ij. Then M = cos t C - sin t J + sin t sum c_k C^{o 2k} + (1-cos t) I.
By Schur's theorem (aJ + W')^{o j} - a^j J >= 0 for a >= 0, W' >= 0. So C >= cos^2 r J and sum c_k C^{o 2k} >= sum c_k cos^{4k} r J = (1 - sqrt(1-cos^4 r)) J. Hence
    M >= [cos t cos^2 r - sin t sqrt(1-cos^4 r)] J + (1-cos t) I, and the bracket is cos(t + arccos(cos^2 r)) >= 0 for t <= pi/2 - arccos(cos^2 r). So M is positive definite, and it is the Gram matrix of linearly independent unit vectors y_i with y_i.y_j = cos(d_ij + t).
Then d(y_i,y_j) = d_ij + t, because d_ij + t <= pi. For d_ij <= 2r, since both points are at distance r from the centre of the small sphere, and arcsin(cos^2 r) <= pi - 2r: if r <= pi/4, the right side is at least pi/2; if r >= pi/4, it is at most pi/2 and the claim is cos^2 r <= sin 2r, that is tan r >= 1/2. QED
Not settled: whether the spherical volume grows. No sharp quantitative form of Theorem 3 is claimed.

## 3. What the programs check

verify.py: Theorem 2 with integers for every simplex with small integer edges in the ranges of result.json. check_lemmas.py: from the definitions, on random simplices with 40 digits, (a) to (d) of Theorem 1, Lemma 1, the coefficients in Lemma 2, the inequality of Lemma 3, both statements of Theorem 2, Corollary 2, the matrices and the signature in Theorem 3, the Jacobian in its part (b), and Proposition 4.
Not checked by any program: the cases of equality other than on examples, and the limit argument at the end of Theorem 3.
