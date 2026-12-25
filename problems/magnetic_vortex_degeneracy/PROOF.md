# Magnetic n-vortices, n >= 3: a larger index and a degenerate coupling

Status: written 2026-12-24, read once by a second agent of the same model and reviewed by account D on another model on 2026-12-25 with no error found (a review of correctness, not of novelty), by no person. `verify.py` checks the facts marked **[V]** with exact
arithmetic: the two polynomial inequalities of Lemma 9, the integral J of Lemma 10 and the identities
(I1) to (I8). Everything else is a written argument.

**What is used from outside.**

- (E1) At lambda = 1, for every n >= 1, a positive radial solution (Section 1) exists. This is Theorem 2 of
  Gustafson and Sigal, *The stability of magnetic vortices*, arXiv:math/9904158, Comm. Math. Phys. 212
  (2000) 257-275, who credit it to Plohr and to Berger and Chen; at lambda = 1 it is also a case of Taubes'
  theorem. Their Theorem 2 gives smooth f, a on (0, oo) with 0 < f, a < 1, f ~ c r^n, a ~ d r^2 at 0, and
  f, a -> 1 at infinity, for the energy (1) below with the same normalisation. That is exactly (E1). We use
  existence at lambda = 1 and nothing else from that theorem.
- (E2) Standard tools: Kato-Rellich, the min-max principle, Rellich's theorem, the implicit function theorem
  in Banach spaces, the Sobolev inequality of Ladyzhenskaya in two dimensions, uniqueness for linear ODEs.

**What is known, and from whom.** Several lemmas are known or follow known arguments. They are proved here so that the text is complete and refers to no unrefereed statement.
Lemma 1(a), (b): the arguments are those of K. Murakami, arXiv:2611.11360 (preprint), Lemma 2.1.
Lemma 2(i) and (I1): Gustafson and Sigal, Proposition 1. Lemma 2(ii), the first inequality of (iii), and the function H: Wang, Wei and Ye, arXiv:2612.07059, Lemma A.1, for n = 2 (they refer to Murakami's equation (2.4) for H); the proof is the same for every n.
Lemma 3: positivity of the radial Hessian is Proposition 7 of Gustafson and Sigal; the proof given here, with the vector D, is that of Murakami, Lemmas 4.1, 4.2 and Proposition 4.3. Lemma 4: Murakami proves more (uniqueness for every lambda > 0, Theorem A, and analytic dependence on lambda, Proposition 4.4). Step 2 below follows the proof of his Proposition 4.4. Steps 1, 3 and 4 (uniqueness at lambda = 1 by the maximum principle, compactness, continuation in lambda) replace his Theorem A.
(9) and Lemma 5: Gustafson and Sigal, Section 3.3; Wang, Wei and Ye, Lemma 2.1. Lemma 11: (a) is Section 4.3 and (b) is Section 7 of Gustafson and Sigal; y is their vector W~_m. The direct computation (I6) is written out here. Lemma 12: the 2n zero modes at lambda = 1 are due to Weinberg (Phys. Rev. D 19 (1979) 3008) and Stuart (Comm. Math. Phys. 159 (1994) 51); see Gustafson and Sigal, Section 6.
So the bound ind L >= 2(n - 1) for lambda > 1 is theirs. No step below depends on Murakami's preprint, only on the proofs written here. A reader who prefers to cite it can skip Lemmas 3 and 4: his Definition 1.1, energy and coupling are the ones used here.

## 1. Setting and results

For psi: R^2 -> C and A: R^2 -> R^2 let D_A = grad - iA and, for lambda > 0,

(1)  E(psi, A) = 1/2 int |D_A psi|^2 + (curl A)^2 + (lambda/4)(1 - |psi|^2)^2 dx.

Fix an integer n >= 1. A **positive radial solution** at lambda is a pair (U, V) of C^2 functions on (0, oo)
with U > 0, U, V -> 0 at 0, U, V -> 1 at infinity, that satisfies

(2)  U'' + U'/r = P^2 U - (lambda/2)(1 - U^2) U,   P := n(1 - V)/r,
(3)  B' = -U^2 P,   B := nV'/r.

By the definitions, P' = -B - P/r. These are the Euler-Lagrange equations of (1) for psi = U e^{in theta},
A = nV grad theta. Then curl A = B, and in the frame (e_r, e_theta)

(4)  D_A psi = e^{in theta}(U', i P U).

By Lemma 4, for every lambda >= 1 there is exactly one positive radial solution. It is the **standard n-vortex**.

Let X = L^2(R^2; C) + L^2(R^2; R^2) with the real inner product int Re(conj(xi) eta) + C.D. On H^1 define

(5)  Q[xi, C] = int |D_A xi|^2 + |grad C|^2 + U^2 |C|^2 + (lambda/2)(U^2 - 1)|xi|^2
             + lambda Re(conj(psi) xi)^2 + Im(conj(psi) xi)^2 + 4 C . Im(conj(D_A psi) xi) dx.

L = L_{n,lambda} is the self-adjoint operator of this form (Section 4). It is the gauge-fixed linearised
operator, the second variation of E plus the square of the gauge condition. ind L is the number of
negative eigenvalues with real multiplicity. The translation modes T_1, T_2 span a real plane in ker L
(Lemma 11). The vortex is **nondegenerate** if ker L = span(T_1, T_2), and **degenerate** otherwise.

**Theorem 1.** Let n >= 3.
(a) For every lambda >= 900, ind L_{n,lambda} >= 2n.
(b) There is a lambda* in (1, 900), depending on n, at which the standard n-vortex is degenerate: ker L contains,
besides T_1 and T_2, two more real dimensions, in the angular mode m = n + 1 (Section 5).
(c) There is a delta_n > 0 such that for 1 < lambda < 1 + delta_n, ind L_{n,lambda} = 2(n - 1) and the vortex is
nondegenerate.

**Theorem 2.** For every delta in (0, 1/2) there are M >= 1 and n_0 such that for all n >= n_0:
(a) ind L_{n,lambda} >= (1/2 - delta) n^2 for every lambda >= M n^2;
(b) for every integer m with n < m <= (2 - delta) n there is a lambda in (1, M n^2) at which ker L contains two real
dimensions in the angular mode m, so the vortex is degenerate.

Not shown: that lambda* is unique, the value of lambda*, the index at any lambda between 1 + delta_n and oo beyond
the lower bounds stated, that 900 or the constant 1/2 is the best possible, or any monotonicity in lambda.

Notation: Delta f = f'' + f'/r for radial f. "max principle at r_1" means: at an interior maximum f' = 0 and
Delta f <= 0. C denotes constants that may change from line to line.

## 2. The profile

**Lemma 1.** Let (U, V) be a positive radial solution at some lambda > 0. Then
(a) 0 < V < 1, V' > 0, P > 0, B > 0, B is strictly decreasing, B(0+) is finite, and B -> 0 at infinity;
(b) 0 < U < 1 and U' > 0;
(c) nV = B(0) r^2/2 + O(r^{2n+2}) and U = r^n u with u in C^1([0, 1]), u(0) > 0, u'(r) = O(r) as r -> 0;
(d) U' -> 0 at infinity.

*Proof.* (a) Let w = 1 - V. By (3), (w'/r)' = U^2 w/r, so (w w'/r)' = w'^2/r + U^2 w^2/r >= 0. If w w'/r = k > 0 at
some r_0, then (w^2)' >= 2kr after r_0 and w^2 is unbounded, which contradicts w -> 0. So w w' <= 0 and w^2 is
nonincreasing. If w(r_1) = 0 then w = 0 on [r_1, oo), and w = 0 everywhere by uniqueness for the linear equation
of w, against w(0+) = 1. So w > 0, w' <= 0, that is V < 1, B >= 0, P > 0. By (3) B' < 0, so B > 0, V' > 0 and V > 0.
If B -> k > 0 at infinity then V' >= kr/n is not integrable, so B -> 0. Finiteness of B(0+) is shown in (c).

(b) If U >= 1 somewhere, then U has a global maximum at some r_1, U(r_1) >= 1, and (2) gives
Delta U(r_1) = (P^2 + (lambda/2)(U^2 - 1))U > 0, a contradiction. So U < 1. Put phi = P^2 - (lambda/2)(1 - U^2), so
Delta U = phi U. Suppose U'(r_1) < 0. Let r_0 be a maximum point of U on (0, r_1] and r_2 a minimum point on
[r_1, oo). As U(0+) = 0, U < 1 = U(oo) and U'(r_1) < 0, both exist, r_0 < r_1 < r_2, both are local extrema, and
U(r_2) < U(r_1) < U(r_0). Then phi(r_0) <= 0 <= phi(r_2). But P is decreasing (P' = -B - P/r < 0) and U(r_2) < U(r_0), so
phi(r_2) < phi(r_0), a contradiction. So U' >= 0. If U'(r_0) = 0, then r_0 is a minimum of U', so U''(r_0) = 0 and
phi(r_0) = 0; also phi'(r_0) = 2PP' < 0, so phi < 0 just after r_0, (rU')' = r phi U < 0 there, and U' < 0 just
after r_0, a contradiction. So U' > 0.

(c) As V -> 0 at 0, there is r_0 with phi >= gamma^2/r^2 on (0, r_0], gamma = n/2. The function
k = U - U(r_0)(r/r_0)^gamma vanishes at 0+ and r_0 and satisfies Delta k >= gamma^2 k/r^2, so it has no positive
maximum: U = O(r^gamma). By (3) B' = -U^2 P = O(r^{n-1}) is integrable at 0. So B(0+) is finite and
nV = int_0^r tB dt = O(r^2). Next, (rU')' = r phi U = O(r^{gamma-1}) is integrable, so rU' has a limit at 0, and the
limit is 0 because U is bounded. Let u = r^{-n} U. Then (2) reads

(6)  (r^{2n+1} u')' = r^{n+1} q U,   q = n^2 (V^2 - 2V)/r^2 - (lambda/2)(1 - U^2), q bounded on (0, 1].

As r^{2n+1} u' = r^{n+1} U' - n r^n U -> 0 at 0, U = O(r^gamma) gives u' = O(r^{gamma+1-n}). If gamma < n - 2 this gives
u = O(r^{gamma+2-n}), so U = O(r^{gamma+2}); if gamma = n - 2, lower gamma a little first. After finitely many steps
gamma > n - 2, then u is bounded, U = O(r^n), and (6) gives u' = O(r). So u extends to a C^1 function on [0, 1]. If
u(0) = 0, let S(r) = sup of u on (0, r]; (6) gives |u'(t)| <= C t S(r) for t <= r, so S(r) <= C r^2 S(r) and u = 0
near 0, which contradicts U > 0. So u(0) > 0. Finally B - B(0) = O(r^{2n}) by (3), which gives the formula for nV.

(d) Let eps > 0. For large r, |phi U| <= eps since P -> 0 and U -> 1. So (tU')' >= -eps t for t >= s, s large, and for
t in [s, s+1]: tU'(t) >= sU'(s) - eps(s+1), hence U'(t) >= U'(s)/2 - 2 eps. Integrating over [s, s+1],
U'(s)/2 <= 2 eps + U(s+1) - U(s). The last difference tends to 0. []

In particular A = (nV/r) e_theta is bounded and C^1 on R^2 (nV/r^2 = B(0)/2 + O(r^{2n}) with derivative O(r^{2n-1})),
div A = 0, psi is in C^1, D_A psi is bounded, and (psi, A) solves the Euler-Lagrange equations of (1) weakly on
R^2 (a point has zero capacity and all fields are Lipschitz near 0). By (2) and (3), U and V are smooth on (0, oo).

**Lemma 2 (Gustafson-Sigal; Wang-Wei-Ye).** Let (U, V) be a positive radial solution at lambda >= 1 and e := U' - PU.
(i) e < 0 on (0, oo) if lambda > 1, and e = 0 identically if lambda = 1. Also e = O(r^{n+1}) at 0.
(ii) B(0) <= sqrt(lambda)/2, and nV(r) <= sqrt(lambda) r^2/4 for all r.
(iii) (1 - U^2)/2 <= B <= P.
(iv) Let R_0 = sqrt(8n). For r >= R_0: U^2 >= 1/2, P <= (n/R_0) e^{-(r - R_0)/2}, and B, U', 1 - U are at most
C_n e^{-r/2}, with C_n depending on n only (not on lambda >= 1, nor on the solution).

*Proof.* (i) By Lemma 1(c), e = r^n u' + nV r^{n-1} u = O(r^{n+1}). By Lemma 1(d) e -> 0 at infinity. We claim **[V]**

(I1)  Delta e = alpha e + (e/U) e' + (lambda - 1) U^2 U',   alpha = (1 + rP)(1 + rU'/U)/r^2 + U^2 + B > 0.

By hand: put g = B - (lambda/2)(1 - U^2) and beta = 1/r + P. Then (2) gives e' = -beta e + U g. Differentiate, using
g' = U(lambda U' - PU), beta' = -1/r^2 - B - P/r and Ug = e' + beta e:
Delta e = (1/r^2 + B + P/r) e + (U'/U - P) e' + (U'/U) beta e + U^2(lambda U' - PU), and lambda U' - PU = e + (lambda - 1) U',
U'/U - P = e/U. This is (I1). Let lambda > 1 and suppose e(r_1) >= 0 for some r_1. As e -> 0 at both ends, e attains a
maximum >= 0; there Delta e <= 0, while the right side of (I1) is >= (lambda - 1)U^2 U' > 0. Contradiction. If lambda = 1, a
positive maximum and a negative minimum are excluded in the same way, so e = 0.

(ii) Let H = (U'^2 - P^2 U^2 + B^2)/2 - (lambda/8)(1 - U^2)^2. From (2), (3) **[V]**

(I2a)  H' = (P^2 U^2 - U'^2)/r.

By (i) H' >= 0. H -> 0 at infinity. At 0, U'^2 - P^2U^2 = e(U' + PU) -> 0, so H(0+) = B(0)^2/2 - lambda/8 <= 0. As B
decreases, nV = int_0^r tB dt <= B(0) r^2/2.

(iii) **[V]** (I2b): (B - (1 - U^2)/2)' = -U^2 P + UU' = U e <= 0, and the function tends to 0 at infinity, so it is >= 0. For
the other bound let k = B/P. Then k' = -U^2 + k^2 + k/r. If k(r_1) > 1 for some r_1, then k' > k^2 - 1 > 0 from r_1 on, and
k blows up at a finite r. But k is finite on (0, oo). So k <= 1.

(iv) As U increases, (1 - U(r)^2) r^2/2 <= int_0^r (1 - U^2) t dt <= 2 int_0^r B t dt = 2nV <= 2n. So 1 - U(r)^2 <= 4n/r^2 <= 1/2
for r >= R_0. Next **[V]**

(I3)  Delta P = (U^2 + 1/r^2) P,

so Delta P >= P/2 for r >= R_0. Let zeta = (n/R_0) e^{-(r-R_0)/2}; Delta zeta <= zeta/4. P(R_0) < n/R_0 and P -> 0, so a positive
maximum of P - zeta on [R_0, oo) would be interior, with Delta(P - zeta) >= P/2 - zeta/4 > 0, impossible. So P <= zeta. By (3)
B = int_r^oo U^2 P dt <= 2 zeta. Finally 0 < U' <= PU <= P and 1 - U <= 1 - U^2 <= 2B. []

## 3. Uniqueness and continuity in lambda

For an integer j >= 1 let H_j be the space of h in H^1_loc((0, oo)) with
||h||_j^2 = int_0^oo (h'^2 + j^2 h^2/r^2 + h^2) r dr < oo. All H_j are the same space with equivalent norms. C_c^oo((0, oo)) is dense
(cut off in log r, then mollify), and |h(r)|^2 <= 2 int |h h'| dt <= 2 ||h'|| ||h/r||, so

(7)  sup |h| <= 2^{1/2} ||h||_1, and h -> 0 at 0 and at infinity.

Let H = H_n x H_1. Write a = nV/r, so P = n/r - a and B = a' + a/r. The radial energy is
E_r = 1/2 int (U'^2 + P^2U^2 + B^2 + (lambda/4)(1 - U^2)^2) r dr. Its second variation at a radial solution in the direction
(dU, da) = (xi, eta) in H is

(8)  Q_r[xi, eta] = int { xi'^2 + (P^2 + (lambda/2)(3U^2 - 1)) xi^2 + eta'^2 + (1/r^2 + U^2) eta^2 - 4PU xi eta } r dr

(from (P - t eta)(U + t xi) = PU + t(P xi - U eta) - t^2 xi eta and int 2 eta eta' dr = 0).

**Lemma 3 (Gustafson-Sigal; proof after Murakami).** For lambda >= 1 and a positive radial solution there is c > 0 with Q_r[k] >= c ||k||_H^2 for all k in H.

*Proof.* Let M_0 be the matrix operator of (8), and D = (D_1, D_2) = (rU', rB) > 0. Then **[V]**

(I4)  M_0 D = (lambda U(1 - U^2), 2PU^2), and both entries are positive.

By hand: Delta(rf') = r(Delta f)' + 2 Delta f, and Delta U = phi U with phi' = -2PB - 2P^2/r + lambda UU', give the first entry
2U(P^2 - phi); the second follows in the same way from B' = -U^2P. For (xi, eta) in C_c^oo write xi = D_1 p, eta = D_2 q. As
int ((Dp)')^2 r dr = int (D^2 p'^2 - D (Delta D) p^2) r dr,

Q_r[xi, eta] = int { D_1^2 p'^2 + D_2^2 q'^2 + 2PU D_1D_2 (p - q)^2 + lambda U(1 - U^2) D_1 p^2 + 2PU^2 D_2 q^2 } r dr.

Q_r is continuous on H: the coefficients minus diag(n^2/r^2, 1/r^2) are bounded (P^2 - n^2/r^2 and PU are bounded at 0 by
Lemma 1). By density and Fatou's lemma, for all k in H,
Q_r[k] >= int { lambda U(1 - U^2) xi^2/D_1 + 2PU^2 eta^2/D_2 } r dr, so Q_r[k] > 0 for k not 0. Suppose the claim fails. Then there
are k_j with ||k_j||_H = 1 and Q_r[k_j] -> 0; pass to a weak limit k. Write Q_r = q_0 + w, where
q_0[k] = int { |k'|^2 + n^2 xi^2/r^2 + eta^2/r^2 + lambda xi^2 + eta^2 } r dr >= ||k||_H^2 (here lambda >= 1) and w has a bounded matrix
potential that tends to 0 at infinity. By Rellich's theorem on [delta, R], the bound int_0^delta |k_j|^2 r dr <= delta^2 ||k_j||_H^2 and
the decay at infinity, w[k_j] -> w[k]. So Q_r[k] <= liminf Q_r[k_j] = 0, hence k = 0, w[k_j] -> 0 and
1 = ||k_j||_H^2 <= q_0[k_j] = Q_r[k_j] - w[k_j] -> 0, a contradiction. []

Let f_* = (r^2/(1 + r^2))^{n/2} and a_* = nr/(1 + r^2). By Lemmas 1 and 2, k = (U - f_*, a - a_*) is in H for every positive radial
solution at lambda >= 1. (At infinity 1 - f_*, f_*', n/r - a_* = n/(r(1 + r^2)) and their derivatives are O(r^{-2}).)

**Lemma 4.** For every lambda >= 1 there is exactly one positive radial solution (U_lambda, V_lambda), and the map from lambda to
k_lambda in H is continuous on [1, oo).

*Proof.* Step 1, lambda = 1. A solution exists by (E1). Let (U_1, V_1), (U_2, V_2) be two. By Lemma 2(i) e = 0, so H' = 0, H = 0 and
B = (1 - U^2)/2 for both (B > 0). So (log U)' = P and Delta log U = (rP)'/r = -B = (U^2 - 1)/2. Let w = log(U_1/U_2). By Lemma 1, w
is continuous on [0, oo), w -> 0 at infinity, and r w' = n(V_2 - V_1) -> 0 at 0. Suppose w has a positive maximum, at r_1 >= 0.
Where w > 0, (rw')' = r(U_1^2 - U_2^2)/2 > 0. If r_1 > 0 this contradicts the maximum. If r_1 = 0, then rw' > 0 near 0, so w
increases, again a contradiction. So w <= 0, and by symmetry w = 0. Then P, and so V, agree too.

Step 2, local branches. For k = (xi, eta) in H and lambda > 0 put U = f_* + xi, a = a_* + eta and E(lambda, k) = E_r(U, a). The terms
f_*', a_*' + a_*/r, 1 - f_*^2 and (n/r - a_*) f_* are in L^2(r dr), |n/r - a_*| <= n/r, and by (7) products of two components are in
L^2. So E is a continuous polynomial in k with coefficients affine in lambda, and F = d_k E: (0, oo) x H -> H* is smooth. By the
Euler-Lagrange equations and density, F(lambda, k) = 0 for each positive radial solution. d_k F there is the bounded operator of the
form Q_r (with E as normalised, d^2 E = Q_r), which is an isomorphism H -> H* by Lemma 3 and Lax-Milgram. So for each lambda_0 >= 1 and
positive radial solution k_0 there are neighbourhoods I of lambda_0 and N of k_0 and a continuous k: I -> N such that for (lambda, k)
in I x N, F(lambda, k) = 0 exactly when k = k(lambda).

We show that, after shrinking I and N, k(lambda) is a positive radial solution. F = 0 is the weak form of (2), (3) on (0, oo), so
(U, V) is smooth there. By (7), U -> 0 at 0, U -> 1 at infinity, and V = ra/n -> 0 at 0. The energy is finite and U -> 1, so
int^oo (1 - V)^2 dr/r < oo. With w = 1 - V, (ww'/r)' >= 0 as in Lemma 1(a). If ww' > 0 somewhere, w^2 grows at least like r^2, which is
excluded by the last integral. So w^2 is nonincreasing, and then the integral forces w -> 0, so V -> 1. For positivity: by (7),
|a - a_0| and |U - U_0| are uniformly small, where the index 0 marks the solution k_0. So there is r_0 > 0, the same for all k in N, with
P^2 - (lambda/2)(1 - U^2) >= n^2/(4r^2) on (0, r_0], and U > 0 on [r_0, oo). On (0, r_0] U cannot have a negative minimum (there
Delta U < 0), so U >= 0. A zero would be a double zero, and U = 0 by uniqueness for the linear equation (2) with P and U^2 given. So U > 0.

Step 3, compactness. Let lambda_j -> lambda_0 with lambda_j in [1, Lambda], and let k_j be positive radial solutions at lambda_j. We show
that a subsequence converges in H to a positive radial solution at lambda_0. On [delta, R] the functions U_j, a_j have bounded first
derivatives (0 < U' <= PU <= n/r, |a'| <= B + a/r, and B <= sqrt(Lambda)/2, a <= sqrt(Lambda) r/4 by Lemma 2) and, by (2) and
a'' + a'/r - a/r^2 = -U^2 P, bounded second derivatives. So a subsequence converges in C^1([delta, R]) for all delta, R. Near 0, by
Lemma 2(ii) there is r_0 = r_0(n, Lambda) with P_j^2 - (lambda_j/2)(1 - U_j^2) >= n^2/(4r^2) on (0, r_0], so U_j <= (r/r_0)^{n/2} there as in
Lemma 1(c), and 0 < U_j' <= nU_j/r. So the parts of the H norms of U_j and a_j over (0, delta) tend to 0 as delta -> 0, uniformly in j.
Near infinity, U_i - U_j = (1 - U_j) - (1 - U_i), a_i - a_j = P_j - P_i and P' = -B - P/r, so by Lemma 2(iv) the tails of k_i - k_j over
(R, oo) tend to 0 as R -> oo, uniformly in i, j. So the subsequence is Cauchy in H. Its limit k_0 satisfies F(lambda_0, k_0) = 0.
The uniform bounds pass to the limit and give U -> 0, V -> 0 at 0 and U, V -> 1 at infinity. U >= 0 and U(R_0)^2 >= 1/2, so U > 0 as in Step 2.

Step 4. Let S be the set of lambda >= 1 with exactly one positive radial solution. 1 is in S. S is open in [1, oo): near lambda_0 in S
Step 2 gives existence. If lambda_j -> lambda_0 had two solutions each, then by Step 3 both would converge, along a subsequence, to the
one solution k_0, so both would be in N, and they would agree by Step 2. S is closed: if lambda_j in S tend to lambda_0, Step 3 gives existence
at lambda_0; two different solutions at lambda_0 would by Step 2 give two different solutions at lambda_j for large j. So S = [1, oo).
Continuity follows from Step 3 and uniqueness: each subsequence of k_{lambda_j} has a subsequence that converges to k_{lambda_0}. []

*Remark.* Theorem 1(a) and Theorem 2(a) hold for every positive radial solution and do not need Lemmas 3 and 4.

## 4. The operator L and the gauge

From now on lambda >= 1 and (U, V) is the standard n-vortex. The coefficients of (5) are bounded, so
Q >= c ||.||_{H^1}^2 - C ||.||_{L^2}^2 and Q is a closed form on H^1. Its operator L differs from -Delta by a first-order operator with
bounded coefficients (div A = 0), so L is self-adjoint with domain H^2 (Kato-Rellich).

**Relation to the energy.** Let Theta gamma = (i gamma psi, grad gamma) for real gamma, the infinitesimal gauge transformations. Its L^2
adjoint is Theta*(xi, C) = Im(conj(psi) xi) - div C. Then on H^1

(9)  Q = D^2 E + ||Theta*(xi, C)||^2,   D^2 E := D^2 E(psi, A)[(xi, C), (xi, C)].

*Proof.* Expand E(psi + t xi, A + tC) to second order. The covariant derivative is D_A psi + t(D_A xi - iC psi) - t^2 iC xi, so
D^2 E = int |D_A xi|^2 + U^2|C|^2 + (curl C)^2 + (lambda/2)(U^2 - 1)|xi|^2 + lambda Re(conj(psi) xi)^2
+ 2C.Im(conj(D_A psi) xi) + 2C.Im(conj(D_A xi) psi).
And ||Theta*||^2 = int Im(conj(psi)xi)^2 + (div C)^2 + 2C.grad Im(conj(psi) xi), with
grad Im(conj(psi) xi) = Im(conj(D_A psi) xi) + Im(conj(psi) D_A xi). Add, use int (curl C)^2 + (div C)^2 = int |grad C|^2 and
Im(conj(D_A xi) psi) = -Im(conj(psi) D_A xi). This proves (9) on C_c^oo, and on H^1 by continuity. []

**Lemma 5 (Gustafson-Sigal; Wang-Wei-Ye).** If L z = mu z with mu <= 0 then Theta* z = 0. The number ind L is the largest dimension of a subspace of H^1 on which
D^2 E is negative definite; it can be taken inside ker Theta*.

*Proof.* Theta*Theta = -Delta + U^2 on H^2. It is nonnegative with trivial kernel, and its spectrum below 1 is discrete (U^2 -> 1), so it is
>= c > 0 and invertible H^2 -> L^2. So every z in H^1 is z = z' + Theta gamma with gamma in H^2, Theta* z' = 0, Theta gamma in H^1. E is
invariant under (psi, A) -> (e^{is gamma} psi, A + s grad gamma) and (psi, A) is critical, so all points of the orbit are critical. The
derivative in s gives D^2E(Theta gamma, .) = 0 for gamma in C_c^oo, and for gamma in H^2 by density. So, with (9),
mu ||Theta gamma||^2 = mu <z, Theta gamma> = Q(z, Theta gamma) = <Theta* z, Theta*Theta gamma> = ||Theta*Theta gamma||^2, using
Theta* z = Theta*Theta gamma and <z', Theta gamma> = 0. As mu <= 0, Theta*Theta gamma = 0, gamma = 0, Theta* z = 0. So on the span of the
eigenvectors with negative eigenvalue D^2E = Q < 0. Conversely let D^2E < 0 on W. The map z -> z' is injective on W, because
D^2E[Theta gamma] = 0, and Q[z'] = D^2E[z'] = D^2E[z] < 0. So dim W <= ind L. []

**Lemma 6.** For every eps > 0 the spectral subspace of L for (-oo, 1 - eps] has finite dimension. So sigma(L) below 1 consists of
isolated eigenvalues of finite multiplicity.

*Proof.* As lambda >= 1, (lambda/2)(U^2 - 1)|xi|^2 + lambda Re^2 + Im^2 >= (1 - (1 + lambda/2)(1 - U^2))|xi|^2. By (4) the last term of (5) is at least
-2(U' + PU)(|xi|^2 + |C|^2). So Q[z] >= int |D_A xi|^2 + |grad C|^2 + (1 - kappa(r))|z|^2 with kappa = (1 + lambda/2)(1 - U^2) + 2(U' + PU), which is bounded and
tends to 0 at infinity. If the subspace were infinite-dimensional it would contain an orthonormal sequence z_j, bounded in H^1, with
z_j -> 0 weakly. By Rellich int kappa |z_j|^2 -> 0, so 1 - eps >= Q[z_j] >= 1 - o(1), a contradiction. []

## 5. Angular modes

Identify C with c = C_1 + iC_2, so |C| = |c|, |grad C| = |grad c| and C_r + iC_theta = c e^{-i theta}. For m >= 1 and a radial
u = (u_1, ..., u_4): (0, oo) -> C^4 let J_m u = (xi, c) with

(10)  xi = u_1 e^{i(n+m)theta} + conj(u_2) e^{i(n-m)theta},   c = i u_4 e^{i(1+m)theta} + i conj(u_3) e^{i(1-m)theta}.

Let X_m be the image of L^2_rad(C^4), L^2_rad = L^2((0, oo), r dr), and X_0 the set of (xi, c) = (f e^{in theta}, g e^{i theta}), f, g radial.
In the Fourier series of xi e^{-in theta} and c e^{-i theta}, X_m collects the modes +m and -m. So X is the orthogonal sum of the X_m, m >= 0. J_m
is real-linear, injective, and ||J_m u||^2 = 2 pi ||u||^2. This is the decomposition of Gustafson and Sigal (their Proposition 3) and of Wang, Wei and
Ye (arXiv:2612.07059, (2.5)), written without complexifying X.

**Lemma 7.** Q[sum J_m u^(m)] is the sum of the Q[J_m u^(m)], and for m >= 1 Q[J_m u] = 2 pi q_m[u], where q_m is Hermitian on
D_m = {u : J_m u in H^1} = {u in H^1_loc : int (|u'|^2 + |u|^2 + sum_j l_j^2 |u_j|^2/r^2) r dr < oo}, l = (m+n, m-n, m-1, m+1), and

(11)  q_m[u] = int { |u'|^2 + r^{-2}[(m+rP)^2|u_1|^2 + (m-rP)^2|u_2|^2 + (m-1)^2|u_3|^2 + (m+1)^2|u_4|^2] + (V_0 u, u) } r dr,

with V_0 the symmetric matrix whose rows are (al, be, U'-PU, -U'-PU), (be, al, -U'-PU, U'-PU), (U'-PU, -U'-PU, U^2, 0),
(-U'-PU, U'-PU, 0, U^2), al = (lambda + 1/2)U^2 - lambda/2, be = (lambda - 1)U^2/2. In the variables
y = ((u_1+u_2), (u_2-u_1), (u_3+u_4), (u_3-u_4))/sqrt2 the matrix of the zeroth-order terms is W_m with diagonal

  m^2/r^2 + P^2 + (lambda/2)(3U^2-1),  m^2/r^2 + P^2 + (lambda/2)(U^2-1) + U^2,  (m^2+1)/r^2 + U^2,  (m^2+1)/r^2 + U^2,

and off-diagonal entries W_12 = -2mP/r, W_13 = -2PU, W_24 = -2U', W_34 = -2m/r^2, W_14 = W_23 = 0.

*Proof.* The angular derivative: on f e^{ik theta}, |D_A(f e^{ik theta})|^2 = |f'|^2 + (k - nV)^2|f|^2/r^2, and n + m - nV = m + rP,
n - m - nV = -(m - rP). Let h = xi e^{-in theta}. Then conj(psi) xi = U h, and by (4) Im(conj(D_A psi) xi) = (U' Im h, -PU Re h) in the frame
(e_r, e_theta). So the density of (5) is a real quadratic expression in h, conj(h) and c e^{-i theta} and its conjugate with radial coefficients. Its mean over
theta pairs the Fourier mode k only with k and -k. That gives the first claim. The mean for J_m u is computed with E = e^{im theta} as a formal symbol;
the result is (11) **[V]** (I8a), and the rotation to y gives W_m **[V]** (I8b). []

The same matrices are in Gustafson-Sigal (Section 4) and Wang-Wei-Ye ((2.6), (2.7), n = 2). Let L_m be the self-adjoint operator of q_m on
L^2_rad(C^4). By Lemma 7, L is the direct sum of its parts in X_m, and for m >= 1 the part in X_m is unitarily equivalent, as a real operator, to
L_m. As L_m is complex linear, each eigenvalue of L_m of complex multiplicity d gives real multiplicity 2d in X_m:

(12)  a negative direction of q_m gives ind L >= 2 from X_m, and ker L_m not 0 gives two real dimensions of ker L in X_m.

"Mode m" means X_m. By Lemma 6 the spectrum of L_m below 1 is discrete. Functions of C_c^oo((0, oo); C^4) are dense in D_m, because
fields in H^1(R^2) that vanish near 0 are dense in H^1(R^2).

## 6. The mode n + 1 at large coupling

Scaled variables: rho = r sqrt(lambda/2), s = rho^2, eps = 1/(2 sqrt(lambda)). By Lemma 2(ii) nV <= eps s. With Delta now in rho, (2) reads

(13)  Delta U = ((n - nV)^2/s - 1 + U^2) U.

**Lemma 8 (comparison).** Let R > 0, let p be continuous on (0, R], and let g > 0 be C^2 on (0, R] with g(rho) -> 0 and rho g'(rho) -> 0 as rho -> 0,
g(R) >= 1, p <= (n - nV)^2/s and Delta g <= (p - 1 + g^2) g on (0, R). Then U <= g on (0, R].

*Proof.* Let W = U/g and suppose W > 1 somewhere. Let (a, b) be a component of {W > 1} in (0, R). As W(R) < 1, b < R, W(b) = 1 and W'(b) <= 0. On
(a, b), (rho g^2 W')' = rho(g Delta U - U Delta g) >= rho U g (U^2 - g^2) > 0. If a > 0 then W(a) = 1 and W'(a) >= 0. If a = 0 then
rho g^2 W' = rho(gU' - Ug') -> 0 as rho -> 0. In both cases W'(b) > 0, a contradiction. []

**Lemma 9 (barrier).** Let n >= 3, lambda >= 900, P_3(s) = 10^{-4}(346 - 24.5 s + 0.8 s^2 - 0.01 s^3) and g = rho^3 P_3(rho^2). Then U <= g for
0 < s <= 30.

*Proof.* eps <= 1/60. For s <= 30, n - nV >= 3 - eps s > 0, so (n - nV)^2/s >= (3 - eps s)^2/s >= 9/s - 6 eps >= 9/s - 1/10. Use Lemma 8 with
p = 9/s - 1/10 and R^2 = 30. **[V]**: P_3 > 0 on [0, 30]; g(R)^2 = 30^3 P_3(30)^2 = 1.00467 >= 1; and

(I7)  Delta g - (9/s - 6 eps - 1 + g^2) g = rho^3 [4sP_3'' + 16P_3' + (1 + 6 eps)P_3 - s^3P_3^3],

where for eps = 1/60 the bracket is negative on [0, 30] (exact Sturm count: no root, and negative at both ends). []

**Lemma 10.** For n >= 3 and lambda >= 900, q_{n+1} takes a negative value, so L_{n+1} has a negative eigenvalue.

*Proof.* Take u = (0, b, 0, 0) with b = rho(1 - s/40)^4 for s <= 40 and b = 0 beyond. The field b e^{-i theta} is Lipschitz with compact support, so u is in
D_{n+1}. By (11) with m - rP = 1 + nV,
q_{n+1}[u] = int { b'^2 + (1 + nV)^2 b^2/r^2 + ((lambda + 1/2)U^2 - lambda/2) b^2 } r dr
           = int { b_rho^2 + (1 + nV)^2 b^2/s + ((2 + 1/lambda)U^2 - 1) b^2 } rho d rho.
Use nV <= s/60, 1/lambda <= 1/900, U <= g for s <= 30, U < 1 for s > 30, rho d rho = ds/2, and with q = (1 - s/40)^4: b^2 = s q^2,
b_rho = q + 2sq'. So 2 q_{n+1}[u] <= J, where
J = int_0^40 {(q + 2sq')^2 + (1 + s/60)^2 q^2 - s q^2} ds + (1801/900){ int_0^30 s^4 P_3^2 q^2 ds + int_30^40 s q^2 ds }
  = -111599628004169621/343266597273600000 < 0 **[V]**.
The value is about -0.325. The infimum of sigma(L_{n+1}) is negative, and by Lemma 6 it is an eigenvalue. []

## 7. The modes 1 to n

**The function chi_m.** For m >= 1 consider

(14)  chi'' + chi'/r = (m^2/r^2 + U^2) chi on (0, oo).

(i) *There is a solution chi_m > 0, decreasing, with chi_m, chi_m' = O(e^{-r/2}). Every solution that is square integrable at infinity (r dr) is a multiple
of it. This holds for m = 0 too.* For R > 1 let chi_R solve (14) on [1, R] with values 1 and 0 at the ends. By the max principle 0 < chi_R < 1 inside,
and chi_R increases with R. The limit chi solves (14), and 0 < chi <= 1. If (r chi')(r_1) >= 0 then, as (r chi')' > 0, chi increases from r_1 on, and
(14) makes it unbounded. So chi' < 0. If chi -> k > 0, then (r chi')' >= kr/2 for large r, which contradicts chi' < 0. So chi -> 0. As in Lemma 2(iv)
Delta chi >= chi/2 for r >= R_0 gives chi = O(e^{-r/2}). r chi' increases to a limit <= 0, which is 0 since chi is bounded, so
r|chi'| = int_r^oo (m^2/t^2 + U^2) chi t dt = O(r e^{-r/2}). Extend chi to (0, oo) by (14): going to the left from r = 1, r chi' stays
negative and chi grows as long as chi > 0, so chi > 0 and chi' < 0 everywhere. If f is another solution, r(chi f' - chi' f) = k is constant. If f is
square integrable at infinity then so is f' (test (14) with cut-offs of f), so (chi f' - chi' f) r is integrable on (1, oo), and k = 0.
(ii) *For m >= 1, after scaling, chi_m = r^{-m} v with v in C^1([0, 1]), v(0) = 1, v' = O(r).* Since U^2 = O(r^{2n}), (14) has near 0 the
solutions f_- = r^{-m} v_- with v_-(r) = 1 - int_0^r t^{2m-1} int_t^{r_0} x^{1-2m} U(x)^2 v_-(x) dx dt (a contraction for small r_0, and the inner
integral times t^{2m-1} is O(t)) and f_+ = r^m v_+, v_+(0) = 1, v_+' = O(r). chi_m is not a multiple of f_+, which tends to 0, because chi_m is
positive and decreasing. Its f_- coefficient is positive; scale it to 1.

By (I3), P solves (14) with m = 1 and decays, so P is a multiple of chi_1.

(iii) Let z = -(chi_m' + m chi_m/r). Then **[V]** (I5a) z' = (m-1)z/r - U^2 chi_m. So (r^{1-m} z)' = -r^{1-m}U^2 chi_m = O(r^{2n-2m+1}), and for 1 <= m <= n
r^{1-m} z has a limit at 0: z = O(r^{m-1}), z' = O(r^{m-2}) if m >= 2, and z' = O(r^{2n-1}) if m = 1.

**The test vector.** For 1 <= m <= n let chi = chi_m, h = chi/P and y = (U'h, U chi, z, z). In the variables u (invert the rotation in Lemma 7):
u_1 = (y_1 - y_2)/sqrt2 = h e/sqrt2 (as U'h - U chi = h(U' - PU)), u_2 = (U' + PU)h/sqrt2, u_3 = sqrt2 z, u_4 = 0.

*y is in D_m.* At 0: h = O(r^{1-m}); e = O(r^{n+1}) and e' = -(1/r + P)e + U(B - (lambda/2)(1 - U^2)) = O(r^n), so u_1 = O(r^{n-m+2}), u_1' = O(r^{n-m+1}). Next
u_2 = sqrt2 U chi + u_1 and U chi = r^{n-m} uv, so u_2 = O(r^{n-m}), and u_2' = O(r^{n-m-1}) if m < n, O(r) if m = n. And u_3 = O(r^{m-1}) with
u_3' = O(r^{m-2}) (m >= 2) or O(r) (m = 1). With l = (m+n, m-n, m-1, m+1) all terms in the norm of D_m are finite near 0. At infinity: h P = chi and
0 < U' <= PU give |y_1| <= chi. For y_1' note (U'/P)' = U' + (e/P)', |e/P| <= U <= 1, P'/P = -B/P - 1/r is bounded for r >= 1 by Lemma 2(iii),
and e'/P = -(1/r + P)e/P + U(B - (lambda/2)(1 - U^2))/P is bounded, since (1 - U^2)/2 <= B <= P. So |y_1'| <= C(chi + |chi'|). The other entries decay too.

*L_m y.* On (0, oo) let L_m y = -Delta y + W_m y pointwise. Then **[V]** (I5b) the entries 2, 3, 4 of L_m y vanish, and with F = U'^2 - P^2U^2

(I6)  r y_1 (L_m y)_1 = r F [h'^2 + (m^2 - 1)h^2/r^2] - (r F h h')'.

By hand. Entry 3: z'' + z'/r = ((m-1)^2/r^2 + U^2)z - 2UU'chi from (I5a), and W gives (m^2+1)/r^2 + U^2 - 2m/r^2 on z and -2PU y_1 = -2UU' chi. Entry 4 is the same
because 2U' y_2 = 2UU' chi. Entry 2: Delta(U chi) = U Delta chi + 2U' chi' + chi Delta U, and what is left is -2U' chi' - 2mU' chi/r - 2U' z = 0. Entry 1: from (2),
-Delta U' + (P^2 + (lambda/2)(3U^2 - 1))U' = -U'/r^2 + 2PU(B + P/r). With chi = Ph and chi' = -(B + P/r)h + Ph' this gives
(L_m y)_1 = -U' Delta h - 2h'(U'' - P^2U) + (m^2 - 1)U'h/r^2. Multiply by rU'h and compare with the right side of (I6), using F' - 2U'(U'' - P^2U) = -2PP'U^2. The
difference is rP^2U^2 h[-Delta h - 2(P'/P)h' + (m^2 - 1)h/r^2], which vanishes by (14) for Ph and (I3) for P.

**Lemma 11 (Gustafson-Sigal).** (a) For lambda >= 1, y with m = 1 and chi = P is (U', PU, B, B), and it is in ker L_1. J_1 of it and of i times it span the real plane of the translation modes
T_j = ((D_A psi)_j, B e_j^perp), e_1^perp = e_2, e_2^perp = -e_1.
(b) For lambda > 1 and 2 <= m <= n, L_m has a negative eigenvalue.

*Proof.* (a) For chi = P, z = -(P' + P/r) = B and h = 1, so (I6) gives (L_1 y)_1 = 0 (y_1 = U' > 0). So q_1(y, v) = 0 for all v in C_c^oo((0, oo)), and by density for
all v in D_1. With (10), xi = sqrt2 e^{in theta}(U' cos theta - iPU sin theta), which is sqrt2 times the first component of (4), and c = i sqrt2 B, that is C = sqrt2 B e_2. So
J_1 y = sqrt2 T_1. In the same way J_1(iy) is a multiple of T_2.
(b) y is real, and int_delta^R of the density of q_m[y] equals int_delta^R y.(L_m y) r dr + [r y.y']. Here y.y' = sum u_j u_j', and r y.y' -> 0 at 0: the terms are
O(r^{2(n-m)+4}), O(r^{2(n-m)}) for m < n and O(r^2) for m = n, and O(r^{2m-2}). It vanishes at infinity by the decay. So
q_m[y] = lim int_delta^R y_1 (L_m y)_1 r dr. In (I6) rFhh' -> 0 at 0, because F = e(U' + PU) = O(r^{2n}), h = O(r^{1-m}), h' = O(r^{-m}), and 2n - 2m + 2 > 0. At infinity
|F h h'| <= P^2 h |h'| <= C chi(chi + |chi'|), as h' = (chi' - (P'/P)chi)/P. So
q_m[y] = int F [h'^2 + (m^2 - 1)h^2/r^2] r dr < 0, since F = e(U' + PU) < 0 by Lemma 2(i) and h > 0, m >= 2. By Lemma 6 the infimum of sigma(L_m) is an
eigenvalue. []

## 8. The coupling lambda = 1

**Lemma 12 (Weinberg; Stuart).** At lambda = 1, L >= 0, ker L has real dimension exactly 2n and lies in X_1 + ... + X_n. So inf sigma(L_m) > 0 for every m >= n + 1.

*Proof.* Let D_+ = D_1 + iD_2 (components of D_A). For configurations that differ from (psi, A) by C_c^oo fields, partial integration
(int |D_+ psi|^2 = int |D_A psi|^2 - curl A |psi|^2 up to a term that does not change) gives
E = const + 1/2 int |D_+ psi|^2 + (curl A - (1 - |psi|^2)/2)^2. The vortex has D_+ psi = e^{i(n+1)theta}(U' - PU) = 0 and curl A = B = (1 - U^2)/2 by Lemma 2(i) and Step 1 of
Lemma 4. So the second variation is the integral of the squares of the linearisations, and with (9), on C_c^oo and by continuity on H^1,

(15)  Q[xi, C] = int |D_+ xi - ic psi|^2 + (curl C + Re(conj(psi) xi))^2 + (div C - Im(conj(psi) xi))^2 dx >= 0.

Let z = (xi, C) be in ker L. Then z is in H^2, so it is bounded and continuous, and the three squares vanish. On R^2 without 0 put xi = psi h. As D_+ psi = 0,

(16)  (d_1 + i d_2) h = i c,   (d_1 - i d_2) c = div C + i curl C = -iU^2 h,

so Delta h = U^2 h. Each Fourier coefficient h_k (of e^{ik theta}) solves (14) with m = |k|. h is square integrable at infinity, so h_k = w_k chi_{|k|} by (i) above.
As xi is bounded and |psi| >= c r^n near 0, |h_k| <= C r^{-n}, so w_k = 0 for |k| > n by (ii). The coefficient of e^{i(k+1)theta} in c is, by (16),
-i(h_k' - k h_k/r), and it is bounded. For 1 <= k <= n it is, by (ii), w_k times a function of size 2k r^{-k-1}, so w_k = 0. For k = 0 it is
-i h_0' = -i w_0 chi_0'. By (14) with m = 0 and (i), r chi_0' is negative and increasing, so |chi_0'(r)| >= |chi_0'(1)|/r for r <= 1, which is unbounded; so w_0 = 0. Only
h = sum over 1 <= j <= n of w_j chi_j e^{-ij theta} is left, w_j complex: dim ker L <= 2n.

Conversely, for h = w chi_j e^{-ij theta}, 1 <= j <= n, let xi = psi h = w U chi_j e^{i(n-j)theta} and c = -i(d_1 + i d_2)h = i w z_j e^{i(1-j)theta}, z_j = -(chi_j' + j chi_j/r).
This is J_j y for the vector y of Section 7 with factor conj(w)/sqrt2 (at lambda = 1, e = 0 and U' = PU). It was shown there that y is in D_j. The first
equation in (16) holds by definition and the second by (I5a). So all squares in (15) vanish off 0, Q = 0, and, as Q >= 0, the field is in ker L. So the dimension is 2n, with two
dimensions in each X_j, 1 <= j <= n. For m >= n + 1, L_m >= 0 has no kernel and discrete spectrum below 1, so inf sigma(L_m) > 0. []

## 9. Continuity in lambda, and the proofs

For k >= 1 let mu_k(lambda) be the infimum over k-dimensional real subspaces W of H^1 of the maximum of Q on the unit sphere (of L^2) of W. If mu_k < 1 it is the
k-th eigenvalue of L from below, with multiplicity (min-max and Lemma 6). Define mu_k^(m) in the same way inside X_m.

**Lemma 13.** All mu_k and mu_k^(m) are continuous on [1, oo).

*Proof.* Let lambda -> lambda_0, both >= 1, index 0 for the vortex at lambda_0, u = U - U_0, a the difference of the functions nV/r. By Lemma 4 and (7),
||u||_oo + ||a||_oo + ||u'|| + ||u/r|| + ||a|| =: w -> 0 (norms of L^2(r dr)). For z = (xi, C) in H^1 compare (5) term by term. D_A xi changes by -ia xi e_theta, so |D_A xi|^2 changes
by at most C w ||z||_{H^1}^2. The terms with U^2 or psi without derivative change by at most C(w + |lambda - lambda_0|)||z||^2, as conj(psi)xi = U e^{-in theta} xi. In the last term
D_A psi changes by e^{in theta}(u', i(Pu - aU_0)), whose L^2 norm is at most Cw because P <= n/r; so this term changes by at most
C w ||C||_{L^4} ||xi||_{L^4} <= C w ||z||_{H^1}^2. Also ||z||_{H^1}^2 <= C(Q_0[z] + C||z||^2). So |Q[z] - Q_0[z]| <= w'(Q_0[z] + C||z||^2) with w' -> 0, for all z in H^1, and the min-max
values converge. []

**Proof of Theorem 1.** (a) Let lambda >= 900. By Lemma 11(b) the modes 2, ..., n and by Lemma 10 the mode n + 1 have a negative eigenvalue each. By (12)
ind L >= 2(n - 1) + 2 = 2n.

(b) Let mu = mu_1^(n+1). mu(1) > 0 by Lemma 12, mu(900) < 0 by Lemma 10, and mu is continuous. So mu(lambda*) = 0 for some lambda* in (1, 900). As 0 < 1, 0 is an eigenvalue of
L in X_{n+1}, and by (12) ker L contains two real dimensions there. X_{n+1} is orthogonal to X_1, which contains T_1 and T_2.

(c) By Lemma 12 mu_{2n+1}(1) > 0. By Lemma 13 there is delta_n > 0 with mu_{2n+1}(lambda) > 0 for 1 <= lambda < 1 + delta_n: L has at most 2n eigenvalues <= 0. For lambda > 1 Lemma 11 gives
at least 2(n - 1) negative ones and the two translation modes. So there are exactly 2(n - 1) negative ones and ker L = span(T_1, T_2). []

**Proof of Theorem 2.** Fix numbers 0 < theta < theta' < 1, eta > 0 and M >= 1 with c^2 := (1 - 1/(2 sqrt M))^2 - theta'^2 > 0, and let lambda >= M n^2. Use the scaled variables of
Section 6: eps n <= 1/(2 sqrt M).

*Step 1, U is small in a disk.* For s <= theta'^2 n^2, nV <= eps s <= n/(2 sqrt M), so (n - nV)^2 - s >= c^2 n^2. Let R = theta' n and g = (rho/R)^{cn}. Then
Delta g = c^2n^2 g/s <= ((n - nV)^2/s - 1)g, and Lemma 8 with p = (n - nV)^2/s gives U <= g. So U <= kappa_n := (theta/theta')^{cn} for rho <= theta n, and kappa_n -> 0
as n -> oo, uniformly in lambda >= Mn^2.

*Step 2, the form in the disk.* Let xi in H^1 be supported in rho <= theta n, and C = 0. In (5), as lambda >= 1, the zeroth-order terms are at most
(lambda/2)(-1 + 3U^2)|xi|^2. In the variable rho (integrals over the scaled plane), with |A| = nV/rho <= eps rho <= 1/(2 sqrt M),

(17)  Q[xi, 0] <= int (1 + eta)|grad xi|^2 - (1 - 3 kappa_n^2 - (1 + 1/eta)/(4M)) |xi|^2.

*(a)* Let Lambda_n = (1 - 3 kappa_n^2 - (1 + 1/eta)/(4M))/(1 + eta), with limit Lambda_oo as n -> oo. Put K disjoint squares of side h into the unit disk and scale them by theta n. The Dirichlet
eigenfunctions of a square of side x have eigenvalues pi^2(p^2 + q^2)/x^2, p, q >= 1. The number of pairs with p^2 + q^2 < t^2 is at least pi(t - sqrt2)^2/4 for t >= sqrt2, because the
unit cells with upper corner (p, q) cover the quarter disk of radius t - sqrt2. So with x = h theta n and t = x sqrt(Lambda_n)/pi each square gives at least
(1 - o(1)) x^2 Lambda_n/(4 pi) functions with eigenvalue below Lambda_n. Extended by 0, those of all squares are in H^1 and are orthogonal for int |xi|^2 and int |grad xi|^2, so by (17) Q < 0 on
their complex span. Its real dimension is at least (1 - o(1)) (K h^2/pi) theta^2 Lambda_oo n^2/2 as n -> oo, uniformly in lambda >= Mn^2. As h -> 0, K can be chosen with K h^2 -> pi. Given delta, choose theta close to 1,
eta small, M large and h small such that (K h^2/pi) theta^2 Lambda_oo > 1 - delta; then for n >= n_0 the dimension, and so ind L, is at least (1/2 - delta) n^2.

*(b)* Let m = n + l with 1 <= l <= (1 - delta)n. Let R = theta n, w = sqrt R, f = sin(pi(rho - R + w)/w) for R - w <= rho <= R and f = 0 elsewhere, and u = (0, f, 0, 0). By (11), with m - rP = l + nV and
(l + nV)^2 <= (1 + eta)l^2 + (1 + 1/eta)eps^2 s^2,
q_m[u] <= int { f_rho^2 + (1 + eta) l^2 f^2/s - (1 - 3 kappa_n^2 - (1 + 1/eta)/(4M)) f^2 } rho d rho
(as 2 + 1/lambda <= 3). Here int f_rho^2 rho d rho <= (pi^2/w^2)(R/(R - w)) int f^2 rho d rho and l^2/s <= l^2/(R - w)^2. So q_m[u]/int f^2 rho d rho is at most
(1 + eta)(1 - delta)^2/theta^2 - 1 + (1 + 1/eta)/(4M) + o(1), with o(1) -> 0 as n -> oo uniformly in l and lambda. Choose theta close to 1, eta small and M large such that the limit is
negative. Then for n >= n_0 and every such m, mu_1^(m)(Mn^2) < 0. By Lemma 12 mu_1^(m)(1) > 0, since m > n. By Lemma 13 mu_1^(m) vanishes at some lambda in (1, Mn^2), and (12) gives two
real dimensions of ker L in X_m, m not 1.

Both parts allow theta closer to 1, eta smaller and then M larger, so one choice serves both; take the larger n_0. []

## 10. Not checked by program

`check_lemmas.py` (run by test_problem.py) computes both sides of the displayed formulas in floating point for numerical vortices: n = 1 to 4 and lambda between 1 and 15, n = 3, 4, 5 and lambda up to 3600 for
Section 6, n = 6 and lambda = 144, 900 for Theorem 2. The vortex is found from the radial energy, the form Q and its blocks from (5) and (10) on a grid in the plane. It is a test, not a proof. It does not reach:

- every statement "for all n, lambda, r", and what holds only in a limit: "for n >= n_0" and the count (1/2 - delta) n^2 of Theorem 2 (n_0 is not explicit), the terms o(1) there, and delta_n in Theorem 1(c), which is tested at lambda = 1.02 only.
- (E1), and the tools (E2).
- Lemma 1: the maximum principle arguments of (a), (b), the bootstrap from gamma to n in (c) and the integral estimate in (d). Their conclusions are tested on the numerical vortices.
- Lemma 3, the weak limit, and Lemma 4, steps 2 to 4 (implicit function theorem, compactness, open and closed set). Tested: the formulas and the bounds used there, that three starts of Newton's method give
  the same solution, and that a small change of lambda gives a small change of the solution.
- Section 4: closedness of Q, self-adjointness, Theta*Theta >= c > 0. Lemma 6: finite dimension of the spectral subspaces; only its pointwise inequalities are tested.
- Lemma 7: density of C_c^oo in D_m.
- Lemma 8 as a general statement: its identity, the inequality for (rho g^2 W')' and the conclusion U <= g are tested for the barriers of Lemma 9 and of Theorem 2.
- Section 7: the limits chi_R -> chi and the contraction for v_-; uniqueness of the decaying solution. The orders at 0 are tested by ratios at r = 0.05 and 0.1.
- Lemma 12: that a kernel field has only the Fourier modes given (its conclusion, dimension 2n, is tested on the modes 0 to 2n + 1).
- Lemma 13: the inequality with w' -> 0; the changes of D_A xi and D_A psi and the continuity of single eigenvalues are tested.
- Theorem 2: the asymptotic count of eigenfunctions in the squares, and part (b) as a statement; the inequalities (17) and the bound of q_m[u] are tested.
- Estimates inside proofs that are not computed one by one: Lemma 3, the lower bound of Q_r[k] with xi^2/D_1 and eta^2/D_2; Lemma 4, step 1, the equation of w = log(U_1/U_2) for two solutions; Section 7 (i), the
  integral for r|chi'|; Lemma 11, the bound of |F h h'| and the orders of r y.y' at 0; Lemma 12, the bounds of h_k and w_k; Theorem 2, the last bound of q_m[u]/int f^2 rho d rho. The statements that they lead to are tested.
