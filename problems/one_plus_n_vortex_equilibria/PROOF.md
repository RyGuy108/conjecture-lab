# The (1+N)-vortex problem with identical weak vortices: written proof

Status: written 2026-12-24 for this folder. Read once in this form by a second agent of the same model (no wrong step found), and reviewed by
account D on another model (`claude-fable-5-2`, 2026-12-25; RESULT.md, Review), no error found; no person has read it. `verify.py` checks a finite range of N by a partly different route (section 10); the statements for
every N rest on this text.

Results used from outside, all standard: Perron's theorem for irreducible nonnegative matrices; the oscillation theorem for
regular Sturm-Liouville problems with separated boundary conditions; the fundamental theorem of Morse
theory; and, only for the word "stable" in Corollary 2, Theorem 2 of Barry, Hall and Wayne. The exact references are in
section 11.

## 1. Setting and statements

N >= 3 throughout. Points on the unit circle are z_j = e^(i theta_j), j = 1..N, pairwise distinct.
Put t_ij = theta_i - theta_j and S = z_1 + ... + z_N. The limit potential of Barry, Hall and Wayne
(arXiv:1012.1002, equation (15)) is

    V(theta) = - sum_{i<j} [ cos t_ij + (1/2) log(2 - 2 cos t_ij) ].

Two configurations are in the same class if a rotation and a relabelling take one to the other. V is
constant on rotation orbits, so (1,...,1) is in the kernel of every Hessian of V at a critical point. A critical point is
called nondegenerate if the kernel of the Hessian is spanned by (1,...,1). The index is the number of
negative eigenvalues of the Hessian.

For a > 0 let T(a) be the (N+1) x (N+1) tridiagonal matrix with rows k = 0..N

    (T(a) p)_k = -a (N-k+1) p_{k-1} - k(N-k) p_k - a (k+1) p_{k+1}      (p_{-1} = p_{N+1} = 0).   (1.1)

It commutes with the reversal k -> N-k (section 3). The *sector* s = +1 or -1 is the space of vectors with
p_{N-k} = s p_k for all k.

**Theorem 1.** For every N >= 3, V has exactly three classes of critical points. All are nondegenerate.
1. The regular N-gon: S = 0, index 2.
2. A class A with |S| = a_1 and index 0. It is the global minimum of V. No point lies opposite to S (at -S/|S|). A
   point lies in the direction of S (at S/|S|) if and only if N is odd.
3. A class B with |S| = a_2 and index 1. One point lies opposite to S. A point lies in the direction of S
   if and only if N is even.

Here 0 < a_2 < a_1 < N, a_1 is the only a > 0 at which a^2 is the largest eigenvalue of T(a) in the sector
s = (-1)^N, and a_2 is the only a > 0 at which a^2 is the largest eigenvalue of T(a) in the other
sector. If S is rotated to the positive real axis, the points of A and of B are the zeros of the polynomial sum p_k z^k
of the corresponding eigenvector. Each class is its own mirror image.

The case N = 3 is known: Barry, Hall and Wayne state it in their section 4.2 ("by straightforward computations"), and Barry and
Hoyer-Leitzel (arXiv:1508.07520) find the same critical points; their labelled count 14 = 2 + 6 + 6 is these three classes. For
N >= 4 Barry, Hall and Wayne report the three classes from numerical searches for N <= 100. N = 3 is kept here because the proof
needs no change for it.

**Theorem 1'.** Let N >= 3, let kappa > (N-1)/N be a real number, and

    V_kappa = - sum_{i<j} log|z_i - z_j| - (kappa/2) |S|^2.

Then V_kappa has exactly three classes of critical points, with every property listed in Theorem 1, where now |S| = a_i/kappa,
0 < a_2 < a_1 < kappa N, and a_1, a_2 are the only a > 0 at which a^2/kappa is the largest eigenvalue of T(a) in the
sector s = (-1)^N and in the other sector.

Since (1/2) log(2 - 2 cos t) = log|1 - e^(it)| and 2 sum_{i<j} cos t_ij = |S|^2 - N,

    V = V_1 + N/2,                                                                    (1.2)

so Theorem 1 is the case kappa = 1 of Theorem 1' (1 > (N-1)/N).

**Proposition 3 (fixed field).** For every N >= 3 and every a > 0 the function
E_a = - sum_{i<j} log|z_i - z_j| - a sum_j cos theta_j on N distinct unlabelled points of the circle has exactly
two critical points. Both have an invertible Hessian. One has index 0, the other index 1.

Up to an additive constant 2 E_a is the action of the Gross-Witten-Wadia matrix model, S(z) = -(2N/lambda) sum cos z_i - log Delta^2,
with a = N/lambda. Buividovich, Dunne and Valgushev (arXiv:1512.09021) found its saddles numerically; their real saddles m = 0
and m = 1 are the two critical points of Proposition 3, and the number of negative modes that they observed, m, is the index.

**Corollary 2 (small circulations).** Let N >= 3 and let d be the smallest mutual distance that occurs in the three
configurations of Theorem 1. For every m with 0 < m < d there is eps_0 = eps_0(N, m) > 0 such that for every real eps with 0 < |eps| < eps_0 the
planar problem of N+1 point vortices with circulations 1, eps, ..., eps has exactly three
relative equilibria, up to rotation, translation, scaling and relabelling of the N weak vortices, that, when scaled to angular
velocity 1 or -1, have all mutual distances of weak vortices >= m. All three have angular velocity +1 in that scaling. As eps -> 0
the strong vortex tends to the centre of vorticity and the weak ones tend to the three classes of Theorem 1.
For 0 < eps < eps_0 (eps_0 decreased if necessary) the one near A is linearly stable and the other two are not. For -eps_0 < eps < 0 and N >= 4
none of the three is linearly stable; for N = 3 the one near the triangle is, and the other two are not.
(Linearly stable is meant as in Barry, Hall and Wayne.)

The statement for eps < 0, N >= 4 is not ours: V has no local maximum for N >= 4, by a trace estimate of
X. Wang (GitHub vexpaer/justsomepaper, December 2026). It is repeated here because it also follows from the indices 2, 0, 1.

**What is not claimed.** Relative equilibria in which weak vortices merge as eps -> 0 are excluded by
the hypothesis on m, and they exist (section 9). Nothing is claimed for unequal weak circulations, or
for kappa <= (N-1)/N.

## 2. The potential and a fixed field

Let L = - sum_{i<j} log|z_i - z_j|. As |z_i - z_j| = 2 |sin(t_ij/2)|,

    dL/dtheta_i = -(1/2) sum_{j != i} cot(t_ij/2).                                          (2.1)

As |S|^2 = N + 2 sum_{i<j} cos t_ij, d(|S|^2/2)/dtheta_i = - sum_j sin t_ij = - Im(z_i conj(S)). So

    dV_kappa/dtheta_i = -(1/2) sum_{j != i} cot(t_ij/2) + kappa Im(z_i conj(S)),
    dE_a/dtheta_i     = -(1/2) sum_{j != i} cot(t_ij/2) + a sin theta_i.                    (2.2)

*Critical points with S != 0.* Exactly one rotation makes S > 0. Then Im(z_i conj(S)) = S sin theta_i, so the
configuration is critical for V_kappa iff it is critical for E_a with the number a = kappa S. Hence the critical points of V_kappa with S != 0,
modulo rotation, correspond one to one to the pairs (a, configuration) with a > 0, the
configuration critical for E_a, and

    kappa sum_j z_j = a.                                                                (2.3)

*Critical points with S = 0* are the configurations with S = 0 that are critical for L = E_0.

## 3. The polynomial equation

Let P(z) = prod_j (z - z_j) = sum_{k=0}^N p_k z^k, p_N = 1, and for a polynomial Q let

    R_a(Q) = z^2 Q'' + (a z^2 - (N-1) z - a) Q'.

**Lemma 1.** For distinct points on the circle and real a >= 0,

    R_a(P)(z_i) = 2i z_i P'(z_i) dE_a/dtheta_i        (i = 1..N).                        (3.1)

*Proof.* P''(z_i)/P'(z_i) = 2 sum_{j != i} 1/(z_i - z_j), and with t = t_ij

    z_i/(z_i - z_j) = 1/(1 - e^(-it)) = e^(it/2)/(2i sin(t/2)) = 1/2 - (i/2) cot(t/2).

So z_i P''(z_i)/P'(z_i) = (N-1) - i sum_{j != i} cot(t_ij/2). Also a z_i - a/z_i = 2ia sin theta_i. Hence

    R_a(P)(z_i) = z_i P'(z_i) [ z_i P''(z_i)/P'(z_i) + a z_i - (N-1) - a/z_i ]
                = z_i P'(z_i) [ -i sum_j cot(t_ij/2) + 2ia sin theta_i ],

which is (3.1) by (2.2). QED

**Lemma 2.** Let a >= 0. The configuration is critical for E_a iff there is a number c with

    R_a(P) = (a N z + c) P,   that is,   T(a) p = c p.                                    (3.2)

*Proof.* R_a(P) has degree at most N+1, and its coefficient of z^(N+1) is aN. P'(z_i) != 0 and z_i != 0, so by (3.1) the
configuration is critical iff R_a(P) vanishes at the N distinct numbers z_i, iff P divides R_a(P),
iff R_a(P) = (aNz + c) P for some c. The coefficient of z^k in R_a(P) - aNzP is

    [k(k-1) - (N-1)k] p_k + a(k-1) p_{k-1} - a(k+1) p_{k+1} - aN p_{k-1}
      = -k(N-k) p_k - a(N-k+1) p_{k-1} - a(k+1) p_{k+1},

for k = 0..N, which is (1.1). For k = N+1 it is a N p_N - a N p_N = 0. QED

*The case a = 0.* (3.2) reads -k(N-k) p_k = c p_k. k = N gives c = 0, then p_k = 0 for 0 < k < N, so P = z^N + p_0
with |p_0| = 1: the regular N-gon. Conversely the N-gon satisfies (3.2) with a = c = 0. It has S = 0. So the critical points of V_kappa with
S = 0 are exactly the regular N-gons: one class. (This case is known: H. Aref, Proc. R. Soc. A 467 (2011) 2168, as cited by Cors, Hall and Roberts,
Phys. D 280-281 (2014) 44, who prove it again in Corollary 3.4.)

*The case a > 0.* Put p_k = binom(N,k)^(1/2) y_k. Then T becomes the matrix J(a) with diagonal entries -k(N-k) and with both
entries at (k, k+1) and (k+1, k) equal to

    -a (k+1) (binom(N,k+1)/binom(N,k))^(1/2) = -a (N-k) (binom(N,k)/binom(N,k+1))^(1/2) = -a ((k+1)(N-k))^(1/2) < 0.

J(a) is real symmetric and tridiagonal with nonzero off-diagonal entries. So its spectrum, which is that of T(a), is real and simple.
Therefore, for a critical configuration of E_a, a > 0:

- c is real, and p, normalized by p_N = 1, is real. So the set {z_j} is invariant under complex
  conjugation. Together with section 2: every critical point of V_kappa is symmetric under a reflection.
- Row k = N of (3.2) reads -a p_{N-1} = c, and p_{N-1} = - sum z_j. So

      sum_j z_j = c/a.                                                               (3.3)

  Condition (2.3) becomes c = a^2/kappa.
- Replacing k by N-k in (1.1) exchanges the two off-diagonal terms, so T commutes with the reversal. As the
  spectrum is simple, every eigenvector lies in one sector.

Conversely, an eigenvector p of T(a), a > 0, has p_N != 0 (if p_N = 0, the rows N, N-1, ... give p = 0). Normalized by p_N = 1, it is the
coefficient vector of a critical configuration of E_a iff its polynomial has N distinct zeros on the unit circle.

## 4. Which eigenpolynomials have all zeros on the circle

Let D(s) be the dimension of sector s: N even: D(+) = N/2 + 1, D(-) = N/2; N odd: D(+) = D(-) = (N+1)/2.
T(a) has D(s) different eigenvalues in the sector. Let c^(s)(a) be the largest.

**Lemma 3.** Let a > 0. In each sector the eigenpolynomial of c^(s)(a) has N distinct zeros, all on the unit circle. Every other
eigenpolynomial of the sector has fewer than N zeros on the circle.

*Proof.* Let p be a real eigenvector in sector s, c its eigenvalue, P its polynomial and u(t) = e^(-iNt/2) P(e^(it)).

*The equation.* Write D = z d/dz = -i d/dt. Then zP' = DP and z^2 P'' = D^2 P - D P, so (3.2) is

    D^2 P + (a z - a/z - N) DP = (a N z + c) P,        a z - a/z = 2ia sin t.

With P = e^(iNt/2) u: DP = e^(iNt/2) (N u/2 - i u') and D^2 P = e^(iNt/2) (N^2 u/4 - iN u' - u''). Substitute and divide by e^(iNt/2):

    -u'' - iN u' + (N^2/4) u + (2ia sin t - N)(N u/2 - i u') = (a N cos t + i a N sin t + c) u.

The terms iN u' cancel, and so do the terms iaN sin t u. What is left is

    -u'' + 2a sin t u' = (N^2/4 + a N cos t + c) u.

With w(t) = e^(2a cos t), w' = -2a sin t w, this is

    -(w u')' - (N^2/4 + a N cos t) w u = c w u.                                         (4.1)

*Boundary conditions.* From p_{N-k} = s p_k, u(t) = sum_k p_k cos((k - N/2)t) if s = 1 and u(t) = i sum_k p_k sin((k - N/2)t) if s = -1. So u
(or u/i) is real, u(-t) = s u(t), and since e^(i(k - N/2) 2 pi) = (-1)^N, u(2 pi - t) = s (-1)^N u(t). Hence

    at t = 0:  u' = 0 if s = 1,          u = 0 if s = -1;
    at t = pi: u' = 0 if s (-1)^N = 1,   u = 0 if s (-1)^N = -1.                       (4.2)

(4.1), (4.2) is a regular Sturm-Liouville problem on [0, pi] with separated boundary conditions, eigenvalue parameter c and weight w > 0.
Its eigenvalues are simple and form a sequence lambda_0 < lambda_1 < ..., and an eigenfunction of
lambda_j has exactly j zeros in the open interval (0, pi).

*Counting.* u is a nontrivial solution of a linear second-order equation with smooth coefficients, so u and u' have no common zero. Thus
the zeros of P on the circle are simple; and at an endpoint with the condition u' = 0 we have u != 0. By the
symmetry of u, the number of zeros of P on the circle is

    2 #{zeros of u in (0, pi)} + [u(0) = 0] + [u(pi) = 0]  <=  N = deg P.              (4.3)

This gives, in the four cases:

| N, s | D(s) | zeros of P forced by (4.2) | bound (4.3) for the zeros in (0, pi) |
|---|---|---|---|
| even, +1 | N/2 + 1 | none | N/2 |
| even, -1 | N/2 | z = 1 and z = -1 | N/2 - 1 |
| odd, +1 | (N+1)/2 | z = -1 | (N-1)/2 |
| odd, -1 | (N+1)/2 | z = 1 | (N-1)/2 |

The last column is D(s) - 1 in every row. So the D(s) different eigenvalues of T(a) in the sector are D(s) different elements
of {lambda_0, ..., lambda_{D(s)-1}}: they are all of these. The largest is lambda_{D(s)-1}, and its u has D(s) - 1 zeros in (0, pi),
which is equality in the last column, hence in (4.3): N simple zeros on the circle. The others have fewer. QED

So E_a, a > 0, has exactly two critical points, one from each sector. Let c_1(a) be the largest eigenvalue of T(a) and c_2(a) the largest one in the
sector that does not hold c_1(a), and P_1, P_2 their polynomials. As the spectrum is simple, c_1 > c_2.

**Lemma 4.** For every a > 0, c_1 belongs to the sector s = (-1)^N and c_2 to s = -(-1)^N. Moreover
P_1(-1) != 0; P_1(1) = 0 iff N is odd; P_2(-1) = 0; P_2(1) = 0 iff N is even.

*Proof.* Conjugating J(a) with diag((-1)^k) makes the off-diagonal entries positive. Add a multiple of the identity to make the
diagonal nonnegative. The matrix is irreducible, so by Perron the eigenvector of its largest eigenvalue can be taken positive. So
(-1)^k p_k has a constant sign for the eigenvector of c_1, and p_{N-k}/p_k has the sign (-1)^(N-2k) = (-1)^N. The rest is read off the
table: N even: P_1 is row 1, P_2 row 2. N odd: P_1 is row 4, P_2 row 3. QED

## 5. Each sector meets c = a^2/kappa once

**Lemma 5.** Let kappa > (N-1)/N. In each sector there is exactly one a_0 > 0 with c^(s)(a_0) = a_0^2/kappa. It satisfies
a_0 <= kappa N and

    kappa (c^(s))'(a_0) < 2 a_0.                                                       (5.1)

Also a^2 - kappa c^(s)(a) is negative for 0 < a < a_0 and positive for a > a_0.

*Proof.* Write c(a) for c^(s)(a). It is a simple eigenvalue of a matrix that depends polynomially on a, so it is a smooth function of a > 0.

*The folded chain.* Take p_0..p_r, r = D(s) - 1, as coordinates of the sector. As N >= 3, r >= 1. The rows k < r of (1.1) do not change. Row r becomes

| N, s | r | used | row r |
|---|---|---|---|
| even, +1 | N/2 | p_{r+1} = p_{r-1}, and N-r+1 = r+1 | -2a(N-r+1) p_{r-1} - r(N-r) p_r |
| even, -1 | N/2 - 1 | p_{r+1} = p_{N/2} = 0 | -a(N-r+1) p_{r-1} - r(N-r) p_r |
| odd, s | (N-1)/2 | p_{r+1} = p_{N-r} = s p_r | -a(N-r+1) p_{r-1} - (r(N-r) + s a (r+1)) p_r |

The off-diagonal entries of the folded matrix are negative. As in Lemma 4 (a positive diagonal similarity makes it symmetric), the
eigenvector of its largest eigenvalue c(a) can be chosen with q_k := (-1)^k p_k > 0 for k = 0..r. Define, for 1 <= m <= r,

    d_m = m(N-m),   beta_m = N-m+1,  except beta_r = 2(N-r+1) if N is even and s = 1,   b_m = m beta_m,
    sigma = 0 if N is even, sigma = s(r+1) if N is odd,       g_m = a beta_m q_{m-1}/q_m > 0.

Divide row m by p_m. The three kinds of rows are

    row r:            g_r = c + d_r + sigma a;                                              (5.2)
    row m, 1 <= m < r:  g_m = c + d_m - a^2 b_{m+1}/g_{m+1};                                (5.3)
    row 0:            c = a^2 N/g_1.                                                    (5.4)

(In row m the upper term is -a(m+1) p_{m+1}/p_m = a(m+1) q_{m+1}/q_m = a^2 (m+1) beta_{m+1}/g_{m+1}, and moving it to the other side
gives (5.3). In row 0, -a p_1/p_0 = a q_1/q_0 = a^2 beta_1/g_1. Here beta_1 = N: the doubled beta_r occurs only for r = N/2 >= 2,
since N >= 3.)

*The functions g_m(c, a).* Fix a_0 > 0. Near the point (c(a_0), a_0) let g_r(c,a), g_{r-1}(c,a), ..., g_1(c,a) be the functions defined by (5.2) and (5.3). At
(c(a), a) with a near a_0 they equal the numbers g_m above, so they are positive near (c(a_0), a_0). dg_r/dc = 1, and by (5.3)
dg_m/dc = 1 + (a^2 b_{m+1}/g_{m+1}^2) dg_{m+1}/dc >= 1. Let

    F(c, a) = c - a^2 N/g_1(c, a).

Then F_c = 1 + (a^2 N/g_1^2) dg_1/dc >= 1, and F(c(a), a) = 0 near a_0 by (5.4). So

    c'(a_0) = -F_a/F_c   at (c(a_0), a_0).                                            (5.5)

*At a solution.* Let now a_0 > 0 with c(a_0) = a_0^2/kappa, and G_m(a) = g_m(a^2/kappa, a) for a near a_0. By (5.2), (5.3)

    G_r = d_r + a^2/kappa + sigma a,
    G_m = d_m + (a^2/kappa)(1 - kappa b_{m+1}/G_{m+1})     (1 <= m < r).               (5.6)

(5.4) at a_0 says G_1(a_0) = kappa N = kappa b_1.

(i) *kappa b_m > d_m for 1 <= m <= r.* b_m >= m(N-m+1), and kappa > (N-1)/N >= (N-m)/(N-m+1) because x/(x+1) increases with x. So
kappa b_m >= kappa m (N-m+1) > m(N-m) = d_m.

(ii) *At a_0: G_m >= kappa b_m > d_m for m = 1..r, with G_m > kappa b_m for m >= 2.* True for m = 1. If it holds for some m < r, then G_m > d_m, so
by (5.6) 1 - kappa b_{m+1}/G_{m+1} > 0. As G_{m+1} > 0, G_{m+1} > kappa b_{m+1}, and this is > d_{m+1} by (i).

(iii) *G_m'(a_0) > 0 for m = r, ..., 1.* For N even G_r' = 2a_0/kappa > 0. For N odd G_r > d_r says a_0 (a_0/kappa + sigma) > 0, so
G_r' = 2a_0/kappa + sigma > a_0/kappa > 0. For m < r, at a_0,

    G_m' = (2a_0/kappa)(1 - kappa b_{m+1}/G_{m+1}) + a_0^2 b_{m+1} G_{m+1}'/G_{m+1}^2.

The first term is > 0 because G_{m+1} > kappa b_{m+1} by (ii), and the second is > 0 by induction.

(iv) *Conclusion.* Psi(a) := F(a^2/kappa, a) = a^2 (1/kappa - N/G_1(a)) has Psi(a_0) = 0 and

    Psi'(a_0) = 2a_0 (1/kappa - N/G_1) + a_0^2 N G_1'/G_1^2 = a_0^2 N G_1'(a_0)/G_1(a_0)^2 > 0.

By the chain rule and (5.5), Psi'(a_0) = F_c 2a_0/kappa + F_a = F_c (2a_0/kappa - c'(a_0)). As F_c > 0, (5.1) follows.

*At most one solution.* f(a) = a^2 - kappa c(a) is smooth on (0, infinity), and by (5.1) f' > 0 at each of its zeros. Such a function has at
most one zero, and is negative before it and positive after it.

*Existence.* Let a -> 0+. The folded matrix tends to diag(0, -d_1, ..., -d_r) with all d_m > 0, so c(a) -> 0. By (5.2), (5.3), going down from m = r,
g_m -> d_m, so g_1 -> d_1 = N-1. By (5.4) kappa c(a)/a^2 -> kappa N/(N-1) > 1. So f < 0 near 0. On the other hand, in column k of T(a) the
absolute values of the off-diagonal entries are ak (row k-1) and a(N-k) (row k+1), with sum aN, and the diagonal entry is -k(N-k) <= 0. By Gershgorin's
theorem for columns c(a) <= aN. So f(a) >= a(a - kappa N) > 0 for a > kappa N. Hence f has a zero, and it is <= kappa N. QED

Let a_1, a_2 be the solutions for c_1, c_2. As f_1(a_2) = a_2^2 - kappa c_1(a_2) < a_2^2 - kappa c_2(a_2) = 0, Lemma 5 gives a_2 < a_1.

**The count.** By section 3 (case a = 0) the critical points of V_kappa with S = 0 form one class. By section 2, (3.3) and Lemma 3 those
with S != 0, rotated so that S > 0, are exactly the zero set of P_1 at the a > 0 with c_1(a) = a^2/kappa and that of P_2 at the a > 0
with c_2(a) = a^2/kappa: one each, by Lemma 5. Call them A and B. |S| = a_1/kappa for A and a_2/kappa for B, both positive and different, so there are exactly three
classes. |S| < N because the points are distinct, so a_1 < kappa N. The points at S/|S| and -S/|S| are read off Lemma 4 at z = 1 and z = -1.

## 6. The Hessian of E_a is invertible

**Lemma 6.** Let a > 0, let theta be a critical configuration of E_a, and K = Hess E_a(theta), an N x N matrix. Then K is invertible.

*Proof.* Let c be the eigenvalue of theta and B(Q) = R_a(Q) - (aNz + c) Q, a linear operator on polynomials. For any configuration phi, with zeros z_i(phi) and
polynomial P_phi, Lemma 1 gives

    B(P_phi)(z_i(phi)) = 2i z_i P_phi'(z_i) (dE_a/dtheta_i)(phi).                         (6.1)

Let K omega = 0, and differentiate (6.1) along phi = theta + tau omega at tau = 0. On the right, dE_a/dtheta_i vanishes at tau = 0 and its derivative is (K omega)_i = 0. So the
derivative of the right side is 0. On the left, let q be the derivative of P_phi and zdot_i = i omega_i z_i that of z_i. The derivative is
B(q)(z_i) + (B(P))'(z_i) zdot_i = B(q)(z_i), because B(P) = 0. So B(q) vanishes at z_1, ..., z_N.

q = - sum_j zdot_j prod_{l != j} (z - z_l) has degree <= N-1. So B(q) has degree <= N, and B(q) = c' P for some number c'. In coefficients,
(T(a) - c) q = c' p. Put l_k = p_k/binom(N,k). As T = E J E^(-1) with J symmetric and E = diag(binom(N,k)^(1/2)), l^T = (E^(-2) p)^T is a left eigenvector of T for c. So
0 = l^T (T - c) q = c' sum_k p_k^2/binom(N,k). The sum is positive since p is real and not 0. So c' = 0, and q is an eigenvector for c or 0. The
eigenvalue is simple, so q is a multiple of p. The coefficient of z^N is 0 in q and 1 in p, so q = 0. Then 0 = q(z_j) = - zdot_j P'(z_j), so omega_j = 0 for all j. QED

Hence, by the implicit function theorem, the critical configurations theta^(1)(a), theta^(2)(a) of E_a from P_1, P_2 are smooth functions of a > 0 (for each a there
is just one critical point in each sector, and its sector does not change).

## 7. The index of K; proof of Proposition 3

**Lemma 7.** K has no negative eigenvalue at the critical point from P_1 and exactly one at that from P_2.

*Proof.* Let X be the space of N-point subsets of the circle, and Y = {theta in R^N : theta_1 < theta_2 < ... < theta_N < theta_1 + 2 pi}, an open convex set.
X = Y/Z, where the generator acts by (theta_1, ..., theta_N) -> (theta_2, ..., theta_N, theta_1 + 2 pi). The k-th power adds 2 pi k to the sum of the
coordinates, so the action is free and properly discontinuous. So X is a connected N-dimensional manifold with fundamental group Z.

E_a is a smooth function on X. It is bounded below by -(N(N-1)/2) log 2 - aN. If E_a <= C, every distance |z_i - z_j| is bounded below by a positive constant, because each of the
other logarithms is at most log 2. So {E_a <= C} is compact. By Lemma 6 E_a is a Morse function, and by section 4 it has exactly two critical points. By the
fundamental theorem of Morse theory X has the homotopy type of a CW complex with one cell of dimension i for each critical point of index i. E_a attains its minimum, so one index is 0. If the other
were 0, X would not be connected. If it were i >= 2, X would have the homotopy type of a sphere S^i, which is simply connected. So it is 1.

*Which is which.* Let e_i(a) = E_a(theta^(i)(a)). As grad E_a = 0 there, and by (3.3), e_i'(a) = - sum_j cos theta_j = - c_i(a)/a. As a -> 0+ the folded matrix of each sector tends to
diag(0, -d_1, ..., -d_r), whose eigenvalue 0 is simple, so its eigenvector normalized by p_N = 1 tends to that of z^N + s. The zeros of z^N + s are simple, so theta^(i)(a) tends to a regular N-gon,
and e_i(a) tends to the value of L at the N-gon, the same for i = 1, 2. Therefore

    e_1(a) - e_2(a) = - integral_0^a (c_1(b) - c_2(b))/b db < 0

(the integral converges, since c_i(b) = O(b^2) by the proof of Lemma 5). So the minimum of E_a, which is one of its two critical points, is the one from P_1. QED

Section 4, Lemma 6 and Lemma 7 prove Proposition 3.

## 8. The Hessian of V_kappa; end of the proof of Theorem 1'

Let s = (sin theta_i) and c = (cos theta_i) as column vectors (in this section only c is a vector; the eigenvalue is written c(a)). From
d^2(|S|^2/2)/dtheta_i dtheta_j = Re(z_i conj(z_j)) - delta_ij Re(z_i conj(S)), for S >= 0,

    Hess V_kappa = Hess L - kappa (s s^T + c c^T) + kappa S diag(c_i).                   (8.1)

**The N-gon.** S = 0. By (2.1) (Hess L)_ij = -1/(4 sin^2(t_ij/2)) for i != j, and the rows sum to 0. So Hess L is circulant. On the Fourier modes j and N-j its eigenvalue is

    sum_{l=1}^{N-1} (1 - cos(2 pi j l/N))/(4 sin^2(pi l/N)) = (1/2) sum_{l=1}^{N-1} sin^2(pi j l/N)/sin^2(pi l/N) = j(N-j)/2,    0 <= j < N.

(sin^2(pi j l/N)/sin^2(pi l/N) = |sum_{m<j} e^(2 pi i m l/N)|^2 for 0 < l < N. The sum of the right side over all l = 0..N-1 is Nj, and the term l = 0 is j^2.)
s and c span the modes 1, N-1, and for N >= 3 they are orthogonal with square norm N/2. So Hess V_kappa has the eigenvalue (N-1)/2 - kappa N/2 < 0 twice,
0 on (1,...,1), and j(N-j)/2 > 0 for 2 <= j <= N-2. Index 2, nondegenerate.

**A and B.** Let S > 0 and a = kappa S = a_1 or a_2. As K = Hess L + a diag(c_i), (8.1) says

    Hess V_kappa = K - kappa (s s^T + c c^T).                                           (8.2)

The set of points is invariant under z -> conj(z). Let Pi be the permutation of the indices with theta_{Pi(i)} = -theta_i. K commutes with Pi, so K maps the space of even vectors
(v_{Pi(i)} = v_i) and that of odd vectors (v_{Pi(i)} = -v_i) to themselves. c and (1,...,1) are even, s is odd. So (8.2) splits:
on even vectors it is K - kappa c c^T, on odd ones K - kappa s s^T.

*Even part.* Let 1 = (1,...,1). Hess L 1 = 0, so K 1 = a c, and c^T K^(-1) c = (c^T 1)/a = S/a = 1/kappa. For 0 <= tau <= 1, on even vectors,

    det(K - tau kappa c c^T) = det K (1 - tau kappa c^T K^(-1) c) = (1 - tau) det K.

So K - tau kappa c c^T is invertible for tau < 1 and has as many negative eigenvalues as K. At tau = 1 the kernel is not 0, and it has dimension 1, because a rank one change of an
invertible matrix has a kernel of dimension at most 1. It contains (1,...,1): K 1 - kappa c (c^T 1) = a c - kappa S c = 0. The ordered eigenvalues do not increase with tau. So those that are
negative for tau < 1 stay negative at tau = 1, and the one that becomes 0 was positive before. Hence the even part of Hess V_kappa has as many negative eigenvalues as the even part of K, and kernel span(1).

*Odd part.* Let a_0 be the value of a at hand, and differentiate grad E_a(theta(a)) = 0 along the family of section 6 to which the configuration belongs. By (2.2) the derivative of grad E_a in a at fixed theta is s, so
K theta'(a) = -s. M(a) = sum_j cos theta_j(a) = c(a)/a. So

    M'(a) = - s^T theta'(a) = s^T K^(-1) s,

and at a_0, where c(a_0) = a_0^2/kappa, by (5.1)

    s^T K^(-1) s = M'(a_0) = c'(a_0)/a_0 - c(a_0)/a_0^2 = c'(a_0)/a_0 - 1/kappa < 2/kappa - 1/kappa = 1/kappa.

So on odd vectors det(K - tau kappa s s^T) = det K (1 - tau kappa M'(a_0)), and 1 - tau kappa M'(a_0) > 0 for 0 <= tau <= 1. No eigenvalue reaches 0 on the way: the odd part of
Hess V_kappa is invertible and has as many negative eigenvalues as the odd part of K.

Together: the kernel of Hess V_kappa is span(1), and its index is that of K: 0 for A and 1 for B, by Lemma 7.

*Global minimum.* V_kappa is smooth on X, and tends to +infinity when two points collide, so it has a global minimum. The index of a minimum is 0, so it is A.

*Mirror image.* A, B and the N-gon are invariant under a reflection. This completes the proof of Theorem 1' and, by (1.2), of Theorem 1.

*Consistency.* On the simplex of the N cyclic gaps (contractible, dimension N-1) the N-gon appears once, and A and B appear N times each. 1 + N - N = 1, the Euler characteristic.

## 9. Proof of Corollary 2

**The equations.** Identify the plane with C. The equations of motion are qdot_j = i sum_{l != j} Gamma_l/conj(q_j - q_l), with Gamma_0 = 1 and Gamma_j = eps for j >= 1 (this is equation (4) of Barry, Hall and Wayne).
A relative equilibrium is a solution that moves rigidly: it rotates with an angular velocity omega != 0 about a point, or translates with a constant velocity v, or rests. Let |eps| < 1/(2N), so that the total circulation 1 + N eps is positive.
sum_j Gamma_j qdot_j = 0 always. So a translating one has (1 + N eps) v = 0: it rests. A rotating one rotates about the centre of vorticity. Put the centre of vorticity at 0. A rotating
configuration, and one at rest (omega = 0), then satisfy

    omega q_j = sum_{l != j} Gamma_l/conj(q_j - q_l)     (j = 0..N, omega real).            (9.1)

Multiply by Gamma_j conj(q_j) and add: omega sum_j Gamma_j |q_j|^2 = sum_{j<l} Gamma_j Gamma_l = N eps (1 + (N-1) eps/2), which is not 0 for 0 < |eps| < 1/(2N). So omega != 0: there are no resting ones. Scaling
q -> lambda q changes omega to omega/lambda^2, so exactly one scale has omega = 1 or omega = -1.

Put Z_j = q_j - q_0 for j = 1..N. As the centre of vorticity is 0, q_0 = -(eps/(1 + N eps)) sum_l Z_l. Then (9.1) for j >= 1 is

    omega (Z_j + q_0) = 1/conj(Z_j) + eps sum_{l != j} 1/conj(Z_j - Z_l)      (j = 1..N).            (9.2)

(9.1) for j = 0 follows from (9.2): add (9.2) over j; the double sum cancels, so omega sum_j q_j = sum_j 1/conj(Z_j). As q_0 = -eps sum_{j>=1} q_j, this says omega q_0 = - eps sum_j 1/conj(Z_j).

**A priori bound.** Let (9.2) hold with omega = 1 or -1 and |Z_i - Z_j| >= m for i != j. Let R = max |Z_j|. Multiply (9.2) by conj(Z_j). As |q_0| <= 2N |eps| R,

    | omega |Z_j|^2 - 1 | <= |eps| ( (N-1) R/m + 2N R^2 ).                                  (9.3)

Let |eps| <= min(1/(8N), m/(4N)). For the j with |Z_j| = R, and with R <= 1 + R^2, (9.3) gives R^2 <= 1 + (1 + R^2)/4 + R^2/4, so R^2 <= 5/2 and R < 2. So the right side of (9.3) is at most C |eps| with C = 2(N-1)/m + 5N.
If also C |eps| < 1/2, then omega |Z_j|^2 > 0, so omega = +1, and

    | |Z_j|^2 - 1 | <= C |eps|      for all j.                                          (9.4)

**Variational form.** For a real function f of the Z_j write grad_j f = df/dx_j + i df/dy_j. Then grad_j of |Z_j|^2/2, log|Z_j|, log|Z_i - Z_j|, |sum_l Z_l|^2/2 is Z_j, 1/conj(Z_j), 1/conj(Z_j - Z_i), sum_l Z_l. So (9.2) with
omega = 1 says that Z is a critical point of

    W_eps(Z) = sum_j ( |Z_j|^2/2 - log|Z_j| ) + eps U,
    U = - sum_{i<j} log|Z_i - Z_j| - |sum_l Z_l|^2/(2(1 + N eps)).                       (9.5)

**Reduction to the circle.** Write Z_j = r_j e^(i theta_j), z_j = e^(i theta_j), h(r) = r^2/2 - log r. Let 0 < m < d and

    Q = {theta in (R/2 pi Z)^N : |z_i - z_j| >= m/2 for i != j},      delta = min(1/2, m/8).

On the box |r_j - 1| <= delta and for theta in a small neighbourhood Q' of Q, |Z_i - Z_j| >= m/2 - 2 delta - (a small number) >= m/5. So U and its derivatives are bounded there,
uniformly for |eps| <= 1/(2N). h'(r) = r - 1/r and h'' = 1 + 1/r^2 > 1. At r_j = 1 + delta, h' > delta; at r_j = 1 - delta, h' < -delta. So there is eps_1 > 0 such that for |eps| < eps_1 and theta in Q' the function r -> W_eps is strictly convex on the box and its gradient
points outward on the boundary. It has exactly one critical point r = rho(theta, eps) in the box, inside it. By the implicit function theorem rho is smooth, and rho(theta, 0) = (1, ..., 1). Let

    w(theta, eps) = W_eps(rho(theta, eps), theta).

By the definition of rho, dw/dtheta_j = (dW_eps/dtheta_j)(rho, theta). So the critical points of W_eps with r in the box and theta in Q' are exactly the points (rho(theta, eps), theta) with theta in Q' critical for w(., eps).
w(theta, 0) = N/2, and dw/deps (theta, 0) = U at r = 1, eps = 0, which is L - |S|^2/2 = V_1 = V - N/2. By Taylor's formula with integral remainder

    w(theta, eps) = N/2 + eps [ V(theta) - N/2 + eps R(theta, eps) ]                     (9.6)

with R smooth on Q' x (-eps_1, eps_1). w and R are invariant under rotations and under permutations of the indices, because W_eps and the box are.

**Counting.** On the torus modulo rotations, a compact manifold of dimension N-1, V has in Q finitely many critical points: the labelled versions of the three classes of Theorem 1. All mutual distances in them are >= d > m, so they are in the interior of Q. All
are nondegenerate there. For eps != 0 the critical points of w(., eps) are those of V + eps R. By the implicit function theorem each critical point of V has a neighbourhood in which V + eps R has exactly one critical point for small |eps|, and it depends smoothly on eps. These neighbourhoods can be taken disjoint and permuted by the
relabellings. On the rest of Q, which is compact, |grad V| is bounded below by a positive constant, so there V + eps R has no critical point for small |eps|. So w(., eps) has in Q exactly three critical points up to rotation and relabelling, for 0 < |eps| < eps_2, of either sign.

*These three qualify:* as eps -> 0 their mutual distances tend to values >= d > m, so they are >= m for small |eps|, and (9.2) holds with omega = 1.
*There are no others:* a relative equilibrium as in the corollary satisfies omega = 1 and (9.4). For small |eps| this puts r_j into the box and gives |z_i - z_j| >= |Z_i - Z_j| - |r_i - 1| - |r_j - 1| >= m/2. So theta is in Q, and theta is one of the three.
By (9.4) and |q_0| <= 4N|eps| the limits are as stated. This proves the count.

**Stability.** In the scaling omega = 1 with the centre of vorticity at 0 our three families converge to (r, theta) = (1, ..., 1, phi) with phi a nondegenerate critical point of V. Theorem 2 of Barry, Hall and Wayne says that for eps != 0 small such a relative
equilibrium is linearly stable iff phi is a local minimum of V (for eps > 0), iff phi is a local maximum of V (for eps < 0). Nondegenerate critical points are local minima, modulo rotation, iff the index is 0, and local maxima iff it is N-1. The
indices are 2, 0, 1. Index 0: A only. Index N-1: none for N >= 4, and for N = 3 the triangle only. QED

**The separation hypothesis is needed for eps > 0.** For positive eps put the vortices on the real line in the order x_0 < x_1 < ... < x_N, the strong one first. The function
- sum_{i<j} Gamma_i Gamma_j log|x_i - x_j| + (1/2) sum_j Gamma_j x_j^2 is strictly convex on this convex set and tends to infinity at its boundary and at infinity. So it has a critical point, which solves (9.1) with omega = 1.
All Z_j have the same argument. If the distances of the weak vortices stayed >= m along a sequence eps -> 0, then |Z_j| -> 1 by (9.4) and all z_j are equal, a contradiction. So for every m and all small eps > 0 there is a further relative
equilibrium with two weak vortices closer than m.

## 10. What the script checks, and how it relates to this proof

`verify.py` uses sections 2 and 3 only (Lemma 1, Lemma 2 and (3.3)), for kappa = 1 and each N in its range. By these, a critical point of V with S != 0 gives, after rotation, an a > 0 such that a^2 is an eigenvalue of T(a), in sector +1 or -1.
So a is a zero of F_s(a) = det(a^2 - T_s(a)), T_s the folded matrix. The script isolates all positive zeros of these integer polynomials and decides for each whether the eigenpolynomial has N distinct zeros on the circle. This is a proof of the count for each N in the range that uses neither
the Sturm-Liouville theorem (section 4) nor the chain argument (section 5). Its interval evaluation of the Hessian gives the indices without sections 6 to 8. The script also expands the identity behind Lemma 1 for N = 3, 4, 5.

Lemma 5 is about the largest eigenvalue c^(s). It does not say that a^2 meets the largest eigenvalue only. For 3 <= N <= 77 the polynomial F_s has just one positive zero in each sector, but from N = 78 on (as far as checked, to N = 100) lower eigenvalues of
one sector also meet a^2, for example N = 78, s = +1, with three positive zeros. By Lemma 3 these are not critical points; the script shows it for each of them by a real zero of P off the circle.

## 11. References

- A. M. Barry, G. R. Hall, C. E. Wayne, Relative equilibria of the (1+N)-vortex problem, J. Nonlinear Sci. 22 (2012) 63-83, arXiv:1012.1002. Used: the potential (15), Theorem 2. Read in the arXiv version v1 (text extraction), 2026-12-24.
- P. V. Buividovich, G. V. Dunne, S. N. Valgushev, Complex saddles in two-dimensional gauge theory, Phys. Rev. Lett. 116 (2016) 132001, arXiv:1512.09021. Read in the arXiv version v2, 2026-12-24. Context for Proposition 3; not used. (Journal reference repeated from memory.)
- J. M. Cors, G. R. Hall, G. E. Roberts, Uniqueness results for co-circular central configurations for power-law potentials, Phys. D 280-281 (2014) 44-47. Read in the authors' preprint, 2026-12-25.
  They treat configurations with the centre of vorticity at the centre of the circle, so the case S = 0 only.
- X. Wang, Non-existence of local maxima and opposite-sign linear instability in the (1+N)-vortex problem, December 2026, GitHub vexpaer/justsomepaper, folder papers/barry-hall-wayne-vortex-instability. Read 2026-12-24. Not used.
- Perron's theorem: R. A. Horn, C. R. Johnson, Matrix Analysis, chapter 8. Hypothesis: a nonnegative irreducible matrix. Confirmed in Lemma 4 and Lemma 5.
- Oscillation theorem: E. A. Coddington, N. Levinson, Theory of Ordinary Differential Equations, chapter 8, section 2. Hypotheses: -(p u')' + q u = lambda w u on a compact interval, p, w > 0, p in C^1, q, w continuous, real separated boundary conditions. Here p = w = e^(2a cos t),
  q = -(N^2/4 + aN cos t) w, and the conditions are Dirichlet or Neumann at each end.
- Morse theory: J. Milnor, Morse Theory, Theorem 3.5. Hypotheses: a smooth function without degenerate critical points whose sublevel sets are compact. Confirmed in Lemma 7.

The three textbooks were not reopened for this text; the theorems are standard and are quoted from memory.

## 12. Not checked by program

`check_lemmas.py` (run by test_problem.py) computes both sides of the displayed formulas of sections 1 to 9 in floating point for small N (3 to 9, 3 to 7
where critical points are searched) and a few values of a, kappa and eps. The critical points come from Newton's method on the numerical derivatives of V_kappa and E_a, the
equilibria of section 9 from Newton's method on (9.1). It is a test, not a proof. It does not reach:

- every statement "for all N, a, kappa": only the listed small cases are computed. That no critical point is missed there is evidence from random starts.
- The theorems used from outside (Perron, the oscillation theorem, Morse theory, Theorem 2 of Barry, Hall and Wayne). Their conclusions are tested on the cases: signs of p_k, number of zeros of each level,
  indices, eigenvalues of the linearised equations of motion.
- Lemma 7, the topology: X is a connected manifold with fundamental group Z, the sublevel sets of E_a are compact, homotopy type of the CW complex.
- Lemma 4, the shift that makes the matrix nonnegative, and section 6, smoothness of theta^(i)(a): existence statements without a number to compare.
- Section 9: existence of eps_0, eps_1, eps_2, smoothness of rho and R in (9.6), the compactness argument on Q, and the choice of disjoint neighbourhoods. The script takes |eps| = 0.001 only.
- Section 9, translating and resting configurations: excluded by the identities sum Gamma_j qdot_j = 0 and omega sum Gamma_j |q_j|^2 = N eps (1 + (N-1) eps/2), which are tested; the exclusion itself is not.
- Section 9, the steps between (9.3) and (9.4) (R^2 <= 1 + (1 + R^2)/4 + R^2/4) and |z_i - z_j| >= |Z_i - Z_j| - |r_i - 1| - |r_j - 1| >= m/2: only the conclusions R^2 <= 5/2, (9.4) and |Z_i - Z_j| >= m/5 are tested.
