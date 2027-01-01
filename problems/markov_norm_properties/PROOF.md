# Proof: A. Markov's inequality does not give V. Markov's inequality for general norms

The questions are Problems 5.1, 5.2 and 5.3 of M. Baran, L. Bialas-Ciez, R. Eggink, A. Kowalska, B. Nagy, R. Pierzchala, "Selected open problems in polynomial approximation and potential theory", Dolomites Res. Notes Approx. 10 (2017) 161-168, p. 165; the conjecture of Remark 6.9 and the question of Remark 6.12 in M. Baran, L. Bialas-Ciez, arXiv:1808.01604v1, p. 23; and Conjectures 1 and 2 of M. Baran, L. Bialas-Ciez, "Around some extremal problems for multivariate polynomials", Dolomites Res. Notes Approx. 17 (2024) 114-126, pp. 118-119. We write [2017], [2018] and [2024] for the three papers. The exact quotations are in STATEMENT.md.

## 0. Definitions

Let q(P) = ||P|| be a norm on the space C[z] of all polynomials in one variable, and let P_n be the space of polynomials of degree at most n.

- **A. Markov's property** with exponent m: there is M > 0 with ||P'|| <= M n^m ||P|| for all n >= 1 and P in P_n. The infimum of these m is m(q).
- m_k(q) is the infimum of the numbers c for which some constant C has ||P^(k)|| <= C (deg P)^c ||P|| for every P of degree at least 1, and m*(q) = limsup m_k(q)/k.
- **V. Markov's property**: there are M, s > 0 with ||P^(k)||/k! <= M^k (n^k/k!)^s ||P|| for all n >= 1, P in P_n and 1 <= k <= n. Because n^k/k! >= 1 for 1 <= k <= n, we may enlarge s and take s >= 1.
- t_n(q) is the minimum of ||P|| over the monic polynomials P of degree n, and t(q) = inf t_n(q)^(1/n), n >= 1.
- phi(q, r) is the supremum of ||P(. + zeta)||^(1/n) over n >= 1, P in P_n with ||P|| <= 1, and |zeta| <= r. The value infinity is allowed. The definition in [2024] uses the exact degree of P in place of n; this gives the same number, because phi(q, r) >= 1 (take zeta = 0) and x^(1/d) >= x^(1/n) for x >= 1 and d <= n, and a constant P does not contribute a value above 1.
- M_n(q, k) is the maximum of ||P^(k)|| over P in P_n with ||P|| = 1. The norm is **in the class KL** if some constant C satisfies, for all n > 1 and 1 <= k <= n and with a = log k/log n,

  M_n(q, k)^(1/k) <= C M_n(q, 1)^(1-a) M_n(q, n)^(a/n).   (KL)

For a compact set E we write ||P||_E for the maximum of |P| on E and phi(E, r), t(E) for the numbers that belong to this norm (for finite E it is only a seminorm, and the definitions still make sense).

## 1. Weighted coefficient norms

**Theorem 1.** Let w: {1, 2, 3, ...} -> [1, infinity) be nondecreasing and unbounded. There are numbers b_k >= 1 such that the norm q(sum a_k z^k) = sum b_k |a_k| has the following properties.

- (a) ||P'|| <= n w(n) ||P|| for every n >= 1 and P in P_n.
- (b) t(q) = 1, and t_n(q) = 1 for infinitely many n.
- (c) q does not have V. Markov's property.
- (d) phi(q, r) is infinite for every r > 0.
- (e) If w(n) <= A n^c for some constants A, c, then q is not in KL. For every w there are no constants a, m' for which M_n(q, l) <= a^l l! (n/l)^(l m') (M_n(q, n)/n!)^(l/n) holds for all 1 <= l <= n.
- (f) m_k(q) >= k for every k. If w grows more slowly than every power of n, then m_k(q) = k for every k, so m(q) = m*(q) = 1.

**The norm.** Put N_j = 4^j and w_j = w(N_j) for j >= 1. The ranges N_j <= k <= 2N_j are disjoint. Let

  b_k = w_j^(2N_j - k) if N_j <= k <= 2N_j for some j, and b_k = 1 for all other k >= 0.

Then b_k >= 1 for all k, b_0 = 1, b_(N_j) = w_j^(N_j) and b_(2N_j) = 1.

**Proof of (a).** We claim that b_(k-1) <= w(k) b_k for every k >= 1. If N_j < k <= 2N_j for some j, then b_(k-1)/b_k = w_j = w(N_j) <= w(k). Otherwise k - 1 lies in no range N_j <= k - 1 <= 2N_j - 1, so either k - 1 = 2N_j for some j or k - 1 lies in none of the ranges; in both cases b_(k-1) = 1 <= b_k. This proves the claim, and for P = a_0 + ... + a_n z^n

  ||P'|| = sum_(k=1..n) k b_(k-1) |a_k| <= sum_(k=1..n) k w(k) b_k |a_k| <= n w(n) ||P||.

**Proof of (b).** A monic polynomial of degree n has norm at least b_n, and z^n has norm b_n. So t_n(q) = b_n >= 1, with equality for n = 2N_j.

**Proof of (c).** Let N = N_j, n = 2N, P = z^(2N) and k = N. Then ||P|| = 1 and P^(N)/N! = binom(2N, N) z^N, so ||P^(N)||/N! = binom(2N, N) w_j^N >= w_j^N. If V. Markov's inequality held with constants M and s, then w_j^N <= M^N ((2N)^N/N!)^s <= M^N (2e)^(sN), because N! >= (N/e)^N. So w_j <= M (2e)^s for every j. But w is unbounded.

**Proof of (d).** Let N and P be as before. The coefficient of z^N in (z + r)^(2N) is binom(2N, N) r^N, so ||P(. + r)|| >= r^N w_j^N, and phi(q, r) >= (r^N w_j^N)^(1/(2N)) = (r w_j)^(1/2) for every j.

**Proof of (e).** Let N = N_j and n = 2N. We need three estimates.

- M_n(q, 1) <= n w(n), by (a).
- M_n(q, n) = n!. For P in P_n with leading coefficient a_n (possibly 0) we have P^(n) = n! a_n, so ||P^(n)|| = n! |a_n| b_0 = n! |a_n|, and ||P|| >= b_n |a_n| = |a_n|, with equality for P = z^n.
- M_n(q, N) >= ||(z^(2N))^(N)|| = ((2N)!/N!) w_j^N >= N^N w_j^N.

For k = N we have 1 - a = log 2/log n. If (KL) held, then, because (n!)^(1/n) <= n,

  N w_j <= C (n w(n))^(1-a) n^a = C n w(n)^(1-a) <= C n A^(1-a) n^(c log 2/log n) <= C max(1, A) 2^c n = 2 C max(1, A) 2^c N,

and w_j would be bounded. The second inequality of (e), with l = N and n = 2N, says N^N w_j^N <= a^N N! 2^(N m') <= a^N N^N 2^(N m'), so again w_j would be bounded.

**Proof of (f).** Fix k and let n = 4^(j+1) - 1 with j so large that n - k > 2 * 4^j. Then n and n - k lie strictly between 2N_j and N_(j+1), so b_n = b_(n-k) = 1 and ||(z^n)^(k)||/||z^n|| = n(n-1)...(n-k+1) >= (n/2)^k as soon as n >= 2k. So m_k(q) >= k. By (a), used k times, ||P^(k)|| <= (n w(n))^k ||P||. If w grows more slowly than every power, this gives m_k(q) <= k. QED

**What this answers.**

- Problem 5.1 of [2017]: no. Take w(n) = n^(m-1) with any m > 1, or w(n) = 1 + log n. Then q has A. Markov's property and t(q) = 1 > 0, but not V. Markov's property.
- Problem 5.2 of [2017]: no, for m(q) = 1 and for m*(q) = 1. Take w(n) = 1 + log n.
- Remark 6.9 of [2018]: not every norm is in KL. Remark 6.12 of [2018] asks whether A. Markov's property implies a certain condition, or at least a weaker one. The weaker one is the inequality in (e), so the answer to both is no.
- Conjecture 1 of [2024] fails for N = 1 variable already: C_inf(q) = liminf r/phi(q, r) = 0 by (d), but its t(q), the lower limit of t_n(q)^(1/n), is 1 by (b).

**Remark 1 (sharpness).** If w is bounded, say by A, then iterating (a) gives ||P^(k)|| <= A^k n(n-1)...(n-k+1) ||P|| <= A^k n^k ||P||, which is V. Markov's inequality with s = 1 (this case is known, [2017], p. 165, after Problem 5.2). So in Theorem 1 the condition that w is unbounded cannot be weakened.

**Remark 2 (earlier example).** That A. Markov's property alone does not imply V. Markov's was known: Theorem 2.6 of M. Baran, A. Kowalska, B. Milowka, P. Ozorka, Dolomites Res. Notes Approx. 8 (2015) 102-110, uses the weights b_k = (1/k!)^(m-1) r^k. For that norm t(q) = 0. The weights above rise and fall so that t(q) stays 1.

## 2. The norm named in the 2017 paper

**Theorem 2.** Let E be a nonempty compact subset of C, let m > 1, and let q(P) = sum_(k>=0) (k!)^(-m) ||P^(k)||_E. Then

- (a) q(P') <= n^m q(P) for P in P_n, n >= 1;
- (b) q(P^s)^(1/s) -> ||P||_E as s -> infinity through the positive integers, for every polynomial P;
- (c) phi(q, r) = phi(E, r) for every r > 0, and t(q) = t(E);
- (d) q has V. Markov's property if and only if there are A, alpha > 0 with log phi(E, r) <= A r^alpha for 0 < r <= 1. This is the Hoelder continuity property HCP of E ([2017], Definition 2.7).

For E = D u {2}, where D is the closed unit disc, this shows that q has A. Markov's property and t(q) >= 1, but not V. Markov's property. So the "new question" on p. 165 of [2017] has the answer **no, for every m > 1**.

**Proof.** q is a norm: if q(P) = 0, all derivatives of P vanish at a point of E, so P = 0.

(a) If P has degree at most n, then

  q(P') = sum_(k<n) (k!)^(-m) ||P^(k+1)||_E = sum_(k<n) (k+1)^m ((k+1)!)^(-m) ||P^(k+1)||_E <= n^m q(P).

(b) The term with k = 0 gives q(P^s) >= ||P||_E^s. For the other direction let A > ||P||_E. By continuity there is d > 0 with |P| <= A on the set of all points at distance at most d from E. Cauchy's estimate on discs of radius d gives ||(P^s)^(k)||_E <= k! d^(-k) A^s, so q(P^s) <= A^s sum_k d^(-k) (k!)^(1-m). The series converges because m > 1, and it does not depend on s. So limsup q(P^s)^(1/s) <= A.

(c) Let |zeta| <= r, P in P_n and F = phi(E, r). If F is finite, then ||P^(k)(. + zeta)||_E <= F^n ||P^(k)||_E for every k, because P^(k) is in P_n. (If ||P^(k)||_E = 0 and F is finite, apply the definition of F to all multiples of P^(k); then the left side is 0 as well.) Adding up gives q(P(. + zeta)) <= F^n q(P), so phi(q, r) <= phi(E, r). For the other direction we may assume that phi(q, r) is finite. Let ||P||_E <= 1, P in P_n, n >= 1. For every s >= 1

  ||P(. + zeta)||_E^s <= q(P^s(. + zeta)) <= phi(q, r)^(ns) q(P^s).

Take s-th roots and let s -> infinity. By (b), ||P(. + zeta)||_E <= phi(q, r)^n ||P||_E <= phi(q, r)^n. So phi(E, r) <= phi(q, r).

For t: q(P) >= ||P||_E gives t(q) >= t(E). If T is monic of degree n, then T^s is monic of degree ns, so t(q) <= q(T^s)^(1/(ns)) -> ||T||_E^(1/n). Take the infimum over T and n.

(d) First let q be any norm. We show that V. Markov's property is equivalent to the existence of A, alpha > 0 with log phi(q, r) <= A r^alpha for all r > 0. (This is Theorem 4.6 of [2018]; the short proof is repeated for completeness.) Suppose that V. Markov's inequality holds with M and s >= 1. By Taylor's formula, for |zeta| <= r,

  ||P(. + zeta)|| <= sum_(k=0..n) r^k M^k (n^k/k!)^s ||P|| <= (sum_(k=0..n) ((Mr)^(1/s) n)^k/k!)^s ||P|| <= exp(s n (Mr)^(1/s)) ||P||.

For the second step put x_k = ((Mr)^(1/s) n)^k/k!, so that x_k^s = (Mr)^k (n^k/k!)^s, and use sum x_k^s <= (sum x_k)^s, which holds for x_k >= 0 and s >= 1. So log phi(q, r) <= s (Mr)^(1/s). Conversely let log phi(q, r) <= A r^alpha for all r > 0. The polynomial P^(k)/k! is the mean over 0 <= u <= 2 pi of r^(-k) e^(-iku) P(. + r e^(iu)), so ||P^(k)||/k! <= r^(-k) exp(n A r^alpha) ||P||. With r = (k/n)^(1/alpha) this is (n/k)^(k/alpha) e^(Ak) ||P|| <= e^(Ak) (n^k/k!)^(1/alpha) ||P||, because k! <= k^k.

By (c) it remains to see that a bound log phi(E, r) <= A r^alpha for 0 < r <= 1 gives one for all r > 0. Such a bound forces E to be infinite: for a finite E the polynomial c prod (z - e), e in E, is 0 on E for every c, so phi(E, r) is infinite for every r > 0. So the maximum on E is a norm, and Proposition 2.1 of [2024], which is stated for norms, applies: the function phi(E, r)/r does not increase. So log phi(E, r) <= log r + log phi(E, 1) <= (1/alpha + A) r^alpha for r >= 1, where log r <= r^alpha/alpha was used. Finally, directly from the definitions, phi(E, r) is the supremum of the Siciak extremal function Phi_E(z) = sup{|Q(z)|^(1/deg Q): deg Q > 0, ||Q||_E <= 1} over the points z at distance at most r from E. So the condition is the one of Definition 2.7 of [2017]; the forms Phi_E <= 1 + A' r^alpha and log Phi_E <= A r^alpha are equivalent for r <= 1.

**The set D u {2}.** The polynomial P = (z - 2) z^(n-1) has ||P||_E <= 3 and |P(2 + r)| = r (2 + r)^(n-1). So phi(E, r) >= (r (2+r)^(n-1)/3)^(1/n) -> 2 + r for every r > 0, and log phi(E, r) does not tend to 0 as r -> 0. By (d), V. Markov's property fails. Also t(E) >= t(D) = 1, since E contains D and ||T||_D >= 1 for every monic T (its leading coefficient is the mean of T(e^(iu)) e^(-inu)). QED

**Remark 3 (the threshold m = 1).** For 0 <= m <= 1 part (a) still holds, so q(P') <= n q(P) and q(P^(k)) <= n^k q(P): V. Markov's property holds for every E. So the behaviour changes exactly at m = 1.

**Remark 4.** L. Bialas-Ciez and R. Pierzchala, arXiv:2611.33131v1 (24 November 2026), Theorem 1.6, prove that a compact set satisfies Markov's inequality if and only if it has HCP. With their preprint, (d) says that q has V. Markov's property if and only if the maximum norm on E has A. Markov's property. Nothing above uses this.

## 3. Orthogonality of Chebyshev polynomials

Problem 5.3 of [2017] asks whether for a given norm there is a probability measure on a compact set for which all Chebyshev polynomials are orthogonal. We count the Chebyshev polynomial of degree 0, which is 1, among them, as in the classical examples that the source lists (an interval, a disc, two intervals of equal length).

**Theorem 3.**

- (a) Let T_0 = 1 and T_n = z^(n-1)(z - n) for n >= 1, and let q(sum c_n T_n) = sum |c_n|. For this norm the Chebyshev polynomial of degree n is unique and is T_n, and there is no compactly supported probability measure on C for which the T_n, n >= 0, are orthogonal.
- (b) Let S = {z : z^3 in [0, 1]}, with the maximum norm. There is no probability measure on S for which all Chebyshev polynomials of S are orthogonal.

**Proof of (a).** A monic P of degree n has c_n = 1 in the basis (T_k), so q(P) >= 1, with equality only for P = T_n. Let mu be a probability measure with support in |z| <= R for which the T_n are orthogonal, and let s_n be the integral of z^n. Orthogonality to T_0 = 1 gives s_n - n s_(n-1) = 0 for n >= 1, and s_0 = 1. So s_n = n!. But |s_n| <= R^n. This is a contradiction for large n.

**Proof of (b).** The Chebyshev polynomial of an infinite compact set is unique ([2017], p. 165). Let v = e^(2 pi i/3). As vS = S, the monic polynomial v^(-n) T_n(vz) has the same maximum norm as T_n, so it equals T_n. So T_n(z) = z^r Q(z^3) with n = 3l + r, r in {0, 1, 2}, and Q monic of degree l. Write t = z^3. Then T_(3l) is the monic Chebyshev polynomial of [0, 1] of degree l in the variable t, T_1 = z, and T_4 = z(t - a), where a minimises the maximum of t^(1/3) |t - a| on [0, 1]. The number a is real, by uniqueness and because S is symmetric to the real axis.

The maximum for 0 < a < 1 is the larger of g(a) = (3a/4)(a/4)^(1/3), the maximum over [0, a], taken at t = a/4, and 1 - a, the value at t = 1. The function g increases and 1 - a decreases, so there is one a* in (0, 1) with g(a*) = 1 - a*, and it gives the least maximum in (0, 1). For a <= 0 the value at t = 1 is at least 1, and for a >= 1 the value at t = 1/4 is at least (3/4)(1/4)^(1/3) = g(1) > g(a*). So a = a*.

Suppose that mu on S makes the T_n orthogonal, and let nu be the image of mu under z -> z^3. For l >= 1 the integral of T_(3l) against nu is 0. This determines all moments of nu, and the arcsine law on [0, 1] satisfies the same equations, so nu is the arcsine law. On S we have |z|^2 = t^(2/3), so orthogonality of T_4 and T_1 says that the integral of t^(2/3)(t - a) against nu is 0. For the arcsine law the integral of t^s is Gamma(s + 1/2)/(sqrt(pi) Gamma(s + 1)), and the quotient of the values at s + 1 and s is (s + 1/2)/(s + 1). For s = 2/3 this gives a = (7/6)/(5/3) = 7/10. But for a = 7/10 we get g(a)^3 = 27 a^4/256 = 64827/2560000, while (1 - a)^3 = 27/1000 = 69120/2560000. So a = 7/10 does not satisfy g(a) = 1 - a. This is a contradiction. QED

**Remark 5.** In (a) the convention on degree 0 matters: if T_0 is left out, the point mass at 0 makes T_1, T_2, ... orthogonal, because T_n(0) = 0 for n >= 2. The proof of (b) uses T_0 as well: that the integral of T_(3l) against nu is 0 is the orthogonality to T_0 = 1. In (b) only measures on S itself are excluded.

## 4. The conjectures of 2024 for sets in C^2

For a compact set E in C^N, C_inf(E) is the lower limit, as z -> infinity, of ||z||_inf/Phi_E(z), where ||z||_inf is the largest |z_j|. The monomials are ordered by degree and, within one degree, lexicographically. M_j(E) is the least maximum on E of the j-th monomial plus a linear combination of earlier ones, t(E) is the lower limit of M_j(E)^(1/degree), and t*(E) is the lower limit along the monomials z_k^n only. Conjecture 1 of [2024] says in particular that C_inf(E) = t(E), and Conjecture 2 that t*(E) = C_inf(E), for every compact E.

**Theorem 4.**

- (a) Let E = {|z_1 + z_2| <= 1, |z_1 - z_2| <= 1}. Then C_inf(E) = 1/2, t*(E) = 1, and t(E) >= exp(-2G/pi) > 0.558, where G = 1 - 1/9 + 1/25 - ... = 0.91596... is Catalan's constant. Both conjectures fail for E.
- (b) Let B be the closed unit ball of C^2. Then C_inf(B) = t(B) = 1/sqrt(2) and t*(B) = 1. Conjecture 2 fails for B.

**Proof.** Both sets are closed unit balls of a norm H on C^2: H(z) = max(|z_1 + z_2|, |z_1 - z_2|) for E, and the Euclidean norm for B. So Phi = max(1, H) (Siciak; formula (4) of [2024]). Therefore C_inf is 1 divided by the maximum of H over ||z||_inf = 1. This maximum is 2, resp. sqrt(2), both taken at (1, 1).

Let P be a polynomial of degree n with top homogeneous part Q, and let X be E or B. For z in X, Q(z) is the mean of P(e^(iu) z) e^(-inu) over u, and e^(iu) z is in X. So ||Q||_X <= ||P||_X, and in the definition of M_j only homogeneous competitors are needed.

*t\*.* A homogeneous competitor Q for z_k^n is z_k^n plus other monomials of degree n. These vanish at the k-th unit vector e_k, so Q(e_k) = 1. As e_k lies in X, ||Q||_X >= 1. For Q = z_k^n there is equality, because |z_k| <= H(z) <= 1 on X; for E use 2z_1 = (z_1 + z_2) + (z_1 - z_2) and 2z_2 = (z_1 + z_2) - (z_1 - z_2). So t* = 1.

*t(E).* Let Q be z_1^a z_2^b plus a combination of earlier monomials of the same degree n = a + b. All the earlier ones have a larger power of z_2, or all have a larger power of z_1, according to the direction of the lexicographic order. As H does not change when z_1 and z_2 are exchanged, we may assume the first. Then f(s) = Q(1, s)/s^b is a polynomial with f(0) = 1. By homogeneity |Q(1, s)| <= ||Q||_E H(1, s)^n. By Jensen's inequality the mean of log|f| over the circle |s| = 1 is at least log|f(0)| = 0, so

  0 <= log ||Q||_E + n J, where J is the mean of log max(|1 + s|, |1 - s|) over |s| = 1.

With s = e^(2iu) we have |1 + s| = 2|cos u| and |1 - s| = 2|sin u|, so J = log 2 + (4/pi) I, where I is the integral of log cos u from 0 to pi/4. From log(2 cos u) = cos 2u - (cos 4u)/2 + (cos 6u)/3 - ... we get, integrating term by term (the series converges boundedly on [0, pi/4]), I + (pi/4) log 2 = (1/2)(1 - 1/9 + 1/25 - ...) = G/2. So J = 2G/pi = 0.58312..., and M_j(E)^(1/n) >= exp(-2G/pi) = 0.55815... for every monomial. So t(E) > 1/2 = C_inf(E).

*t(B).* Always C_inf <= t ([2024], Proposition 2.4). The monomial z_1^n z_2^n has maximum 2^(-n) on B and degree 2n, so t(B) <= 2^(-1/2). QED

The maximum norm on a set satisfies R(P^j) = R(P)^j, so it has the generalised Nikolski property with R_inf = R, and Conjecture 2 does apply to it.

**Remark 6.** For products of plane compact sets C_inf(E) = t(E) ([2024], Corollary 2.6). The set E of (a) is, up to a rotation and a factor sqrt(2), the bidisc. So the quotient t(E)/C_inf(E) changes under rotations of C^2.

## 5. What is checked by program

`check_lemmas.py` computes, from the definitions above, both sides of the displayed statements on small cases: Theorem 1 (a) to (f) in exact arithmetic for three functions w; Theorem 2 (a), (b), (c) and the example D u {2}; the two inequalities used in Theorem 2 (d); Theorem 3; and Theorem 4 with near-optimal polynomials found numerically. The parts on Theorems 2 to 4 use floating point numbers and are evidence, not proof. `verify.py` checks in exact arithmetic the finite part of Theorem 1 (a) to (c) for w(n) = 1 + floor(log_4 n) up to degree 512. Not checked by program: the passage to the limit in Theorem 2 (c) and (d), and the theorems cited from elsewhere.

**Cited, not proved here.** Phi = max(1, H) for the unit ball of a norm ([2024], formula (4), due to Siciak); phi(E, r)/r does not increase ([2024], Proposition 2.1, with proof); C_inf <= t ([2024], Proposition 2.4, with proof); uniqueness of the Chebyshev polynomial of an infinite compact set ([2017], p. 165); Jensen's inequality for polynomials; and that the Chebyshev polynomials of [0, 1] are orthogonal to 1 for the arcsine law.
