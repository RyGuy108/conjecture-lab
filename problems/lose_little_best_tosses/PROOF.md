# Proof: the best number of tosses in "How to lose as little as possible"

The questions are numbers 4 and 5 of section 11 of V. Addona, S. Wagon and H. Wilf, "How to lose as little as possible", Ars Math. Contemp. 4 (2011) 29-62, doi:10.26493/1855-3974.178.12b, arXiv:1002.1763 (called "the source" below). STATEMENT.md has their words.

**The game.** Alice's coin shows heads with probability q, Bob's with probability p, and 0 < q < p < 1. Each tosses n times. Alice wins if she has strictly more heads than Bob. Let f(n) be her chance to win, and let N = N(q, p) be the smallest n for which f(n) is largest.

**Notation.** Throughout, d = p - q and v = q(1 - q). Also ceil(x) is the least integer >= x.

**Theorem A.** Let 0 < q < p, p + q < 1 and d <= v/100. Then

    N(q, p) = ceil( 1/(2d) - 3/2 + 1/(4v) - kappa d + mu d^2 + eps )   with |eps| <= 26 d^3/v^4,

    kappa = (1 - 2q)/(4q(1 - q)^2),   mu = (1 - 6q + 14q^2 - 16q^3 + 12q^4)/(16 v^3).

For p + q > 1 one uses N(q, p) = N(1 - p, 1 - q) (Lemma 1).

**Question 5.** The rescaled domain of the source has the coordinates X = p + q and Y = 1/(2d) - 1/2. The source's N^-(q, p) is the positive root n^- of

    2 n^2 d^3 + 2 n b d - (1 - p) q (1 - 3d) = 0,   b = p^2 - 3pq - p + q^2 + 2q,

rounded up. Let A(q, p) = 1/(2d) - 3/2 + 1/(4p(1 - p)), the number inside the ceiling in question 5(b).

**Corollary B.** For M > 0 let R_M be the set of all points (X, Y) of the rescaled domain with N(q, p) <= M. The part of R_M in which N = N^- = ceil(A) fails has an area that is at most O(M^(-1/2)) times the area of R_M.

So if (q, p) is chosen uniformly from the points of the rescaled domain with N <= M, then the probability that N = N^-, and the probability that N = ceil(A), tend to 1 as M -> infinity. This is the reading of question 5 that is proved here. The rescaled domain has infinite area, so "uniformly" needs such a reading.
By steps 2 to 4 of section 5 the same holds on the half X < 1, that is p + q < 1, alone. The reading "among the points with N = M exactly" is not treated.

**Question 4.** For n >= 1, the equation f(n + 1) = f(n) defines p as a function p_n(q) for 0 < q < n/(2n + 1), with p_n(q) > q and p_n(q) + q < 1.

**Theorem C.** For every n >= 1, p_n extends to a smooth function on the closed interval, and

    lim_{q -> 0+} p_n''(q) = (2n^2 + 5n + 2)/(6(n + 1)),   lim_{q -> (n/(2n + 1))-} p_n''(q) = 4(2n + 1)/(n(2n^2 + n - 1)).

**The number n_0(j).** For j >= 1 let q_j = (1 - sqrt(j/(j + 1)))/2. For n >= 1 let d_{n,j} = 1/(2(n + j) - 1) and k = n + 2j - 1. Let n_0(j) be the least n_0 >= 1 such that f(k + 1) < f(k) at the point (q, p) = (q_j, q_j + d_{n,j}) for all n >= n_0.
In the source, n_0(j) is defined by the condition q_{n,j} < q_{oo,j} for all n >= n_0, where q_{n,j} is the q at which the line p = q + d_{n,j} meets the curve f(k + 1) = f(k), and q_{oo,j} = q_j. (The source calls this line L_{n+j-1} when it substitutes it, "p = L_{n+j-1}(q)"; its definition prints L_{n+j+1}, which we take for a misprint.) By the proof of Theorem 9.13 there (Theorem 13 in the arXiv version), this condition is f(k + 1) < f(k) at q = q_j.

**Theorem D.** n_0(j) = 2j^2 + O(j). More precisely |n_0(j) - 2j^2| <= 1600 j for all j >= 3000.

So the guess n_0(j) < 3j^2 of the source holds for all j >= 3000. It fails for j = 2, 3 and 4, because n_0(j) >= 16, 31 and 48 there (section 7).

## 1. When one more toss helps

Let A_n and B_n be the numbers of heads after n tosses each. Put

    a = (1 - p)(1 - q),  b' = pq,  x = p/(1 - p),  y = q/(1 - q),  Z_n = P(A_n = B_n),  E_n = P(A_n = B_n + 1),

    U_n(z) = sum_{r=0}^{n} C(n, r)^2 z^r,   V_n(z) = sum_{r=0}^{n-1} C(n, r) C(n, r + 1) z^r.

After one more toss each, a tie becomes a win with probability q(1 - p), and a win by one head stops being a win with probability p(1 - q). Nothing else changes who wins. So

    f(n + 1) - f(n) = q(1 - p) Z_n - p(1 - q) E_n.                                           (1)

By the binomial law Z_n = a^n U_n(xy), E_n = a^n y V_n(xy) and P(A_n = B_n - 1) = a^n x V_n(xy). As q(1 - p) = a y and p(1 - q) = a x, (1) becomes

    f(n + 1) - f(n) = a^(n+1) y ( U_n(xy) - x V_n(xy) ).                                     (2)

A tie after n + 1 tosses comes from a tie (probability a + b' to stay one), from A_n = B_n + 1 (probability p(1 - q)) or from A_n = B_n - 1 (probability q(1 - p)). The last two contributions are both a^(n+1) xy V_n(xy). So Z_(n+1) = (a + b') Z_n + 2p(1 - q) E_n. With (1) and a + b' + 2q(1 - p) = 1 - p + q = 1 - d,

    2( f(n + 1) - f(n) ) = (1 - d) Z_n - Z_(n+1).                                            (3)

Finally Z_n = sum_r C(n, r)^2 a^(n-r) b'^r is the constant term of ((sqrt(a) + sqrt(b') e^{i phi})(sqrt(a) + sqrt(b') e^{-i phi}))^n, so

    Z_n = (1/pi) int_0^pi (a + b' + 2 sqrt(a b') cos phi)^n d phi.                           (4)

**Lemma 1.**

- (i) Z_(n+1)/Z_n is strictly increasing in n, and its limit is larger than 1 - d. So N is the least n with Z_(n+1) >= (1 - d) Z_n, N >= 1, f(n + 1) > f(n) for n < N, f(N + 1) <= f(N), and f(n + 1) < f(n) for n > N.
- (ii) N >= (1 - p)/p.
- (iii) N(q, p) = N(1 - p, 1 - q).

*Proof.* (i) The number in the bracket of (4) is >= 0 and is not constant, so Z_(n+1)^2 < Z_n Z_(n+2) by the Cauchy-Schwarz inequality. So the quotient increases. Its limit is the largest value of the bracket, (sqrt(a) + sqrt(b'))^2. Let D = sqrt(p(1 - q)) + sqrt(q(1 - p)). Then

    (sqrt(a) + sqrt(b'))^2 + (sqrt(p(1 - q)) - sqrt(q(1 - p)))^2 = 1,                        (5)

because the four squares add up to 1 and the two mixed terms cancel. Also d = p(1 - q) - q(1 - p) = D (sqrt(p(1 - q)) - sqrt(q(1 - p))). So the limit is 1 - d^2/D^2, and d < D^2 shows that it is larger than 1 - d. For n = 0 we have Z_1 = 1 - p - q + 2pq < 1 - p + q = 1 - d. Now use (3).

(ii) V_n has the coefficients C(n, r)^2 (n - r)/(r + 1) <= n C(n, r)^2. So V_n(xy) <= n U_n(xy), and by (2) f(n + 1) > f(n) whenever n x < 1, that is n < (1 - p)/p.

(iii) Exchange heads and tails. Alice has more heads than Bob exactly if Bob has more tails than Alice, and the probabilities of tails are 1 - p for Bob and 1 - q for Alice. So f is the same function of n for (q, p) and for (1 - p, 1 - q). QED

## 2. A sharp estimate for quotients of Legendre polynomials

From here to the end of section 4 let p + q < 1. Put

    w = 1 - p - q > 0,  T = sqrt(pq(1 - p)(1 - q)),  m = w + 2pq,  c = m/w,  s = 2T/w.

Then m = a + b' and c^2 - s^2 = 1, because (w + 2pq)^2 - 4T^2 = w^2 + 4pq(w + pq - (1 - p)(1 - q)) = w^2. So c = cosh(th) and s = sinh(th) for some th > 0. Let P_n be the Legendre polynomial. By Laplace's integral P_n(cosh th) = (1/pi) int_0^pi (cosh th + sinh th cos phi)^n d phi, and (4),

    Z_n = w^n P_n(c).                                                                       (6)

Fix n >= 1 and put nu = n + 1/2. A dash is the derivative with respect to th. Let

    g(th) = cosh(th)/(2 sinh(th)) + (log P_n(cosh th))'.

This is the logarithmic derivative of Y = sqrt(sinh th) P_n(cosh th). Legendre's equation for F = P_n(cosh th) reads F'' + (c/s) F' = n(n + 1) F, so Y'' = Q Y with Q = nu^2 - 1/(4s^2), and

    g' = Q - g^2.                                                                           (7)

The rule (u^2 - 1) P_n'(u) = (n + 1)(P_(n+1)(u) - u P_n(u)) gives F' = (n + 1)(P_(n+1)(c) - c P_n(c))/s, hence

    (n + 1) P_(n+1)(c)/P_n(c) = nu c + s g.                                                  (8)

Also

    0 < g <= n + c/(2s) <= nu + 1/(2s).                                                      (9)

Here g > 0 because P_n(u) increases for u >= 1. The derivative of (c + s cos phi)^n is n (s + c cos phi)(c + s cos phi)^(n-1) <= n (c + s cos phi)^n, as (c + s cos phi) - (s + c cos phi) = (c - s)(1 - cos phi) >= 0. So F' <= nF. The last step in (9) is c <= 1 + s.

**Lemma 2.** Let

    G = nu - 1/(8 nu s^2) - c/(8 nu^2 s^3) - (16c^2 + 9)/(128 nu^3 s^4).

If nu >= 190 and nu s >= 60, then |g - G| <= (6/5) c^3/(nu^4 s^5).

*Proof.* Write z = nu s, regarded as a function of th, for fixed nu.

*Step 1, G almost solves (7).* With c' = s and s' = c, a direct computation gives

    G' + G^2 - Q = r,   r = c(4c^2 + 9)/(16 nu^3 s^5) + (24c^2 + 9)/(512 nu^4 s^6) + c(16c^2 + 9)/(512 nu^5 s^7) + (16c^2 + 9)^2/(16384 nu^6 s^8).   (10)

In detail, write G = nu + g1/nu + g2/nu^2 + g3/nu^3. The powers nu^0, nu^(-1), nu^(-2) cancel because 2 g1 + 1/(4s^2) = 0, g1' + 2 g2 = 0 and g2' + 2 g3 + g1^2 = 0; the last one uses g2' = (2c^2 + 1)/(8s^4).
What is left is (g3' + 2 g1 g2)/nu^3 + (2 g1 g3 + g2^2)/nu^4 + 2 g2 g3/nu^5 + g3^2/nu^6, where g3' = c(8c^2 + 17)/(32 s^5) and 2 g1 g2 = c/(32 s^5). These are the four terms of r. All of them are positive.

*Step 2, sizes for nu >= 190 and z >= 20.* Let S = c^3/s^5. As c <= 1 + s, we have c/z <= 1/z + 1/nu <= 0.0553 and c/z^3 <= 0.00014. As c >= 1:

- r <= 0.82 S/nu^3. The four terms are at most 13/16, (33/512)/z, (25/512)/z^2 and (625/16384)(c/z^3) times S/nu^3, together less than 0.8125 + 0.0033 + 0.0002 + 0.0001.
- 0.999 nu <= G <= nu, because G/nu = 1 - 1/(8z^2) - c/(8z^3) - (16c^2 + 9)/(128 z^4), and the three terms that are subtracted are at most 0.00032, 0.00002 and 0.00001.
- 0 <= -S'/S <= 0.28 nu, because -S'/S = 5c/s - 3s/c and 5c/s <= 5 + 5/s = nu(5/nu + 5/z). So S(tau) <= S(th) e^{0.28 nu (th - tau)} for tau <= th, as long as nu sinh(tau) >= 20.

*Step 3, comparison.* Let delta = G - g. By (7) and (10), delta' = r - (G + g) delta. Let th_0 be the point with nu sinh(th_0) = 20, and th > th_0. Since r > 0, and G + g >= 0.999 nu,

    |delta(th)| <= |delta(th_0)| e^{-0.999 nu (th - th_0)} + int_{th_0}^{th} r(tau) e^{-0.999 nu (th - tau)} d tau.

By step 2 the integral is at most 0.82 S(th) nu^(-3) int_0^oo e^{-0.719 nu t} dt <= 1.141 S(th)/nu^4.

At th_0 both G and g lie between 0 and 1.025 nu by (9), so |delta(th_0)| <= 1.025 nu. Also 1/S(th_0) = s^5/c^3 <= s^5 = (20/nu)^5 there. So the first term is at most

    1.025 nu (S(th)/S(th_0)) e^{-0.719 nu (th - th_0)} <= 3.28 * 10^6 e^{-0.719 nu (th - th_0)} S(th)/nu^4.

Now let nu sinh(th) >= 60. The difference th - th_0 is smallest if nu sinh(th) = 60. Then cosh <= sqrt(1 + (60/190)^2) < 1.05 between the two points, so nu (th - th_0) >= (60 - 20)/1.05 > 38, and e^{-0.719 * 38} < 2 * 10^(-12). So the first term is less than 10^(-5) S(th)/nu^4. The sum is less than (6/5) S(th)/nu^4. QED

## 3. The sign of f(n + 1) - f(n) in closed form

By (3), (6) and (8), f(n + 1) > f(n) exactly if w P_(n+1)(c)/P_n(c) < 1 - d, that is, if Phi > 0, where

    Phi = (nu + 1/2)(1 - d) - w(nu c + s g).

By (5), w(c + s) = m + 2T = (sqrt(a) + sqrt(b'))^2 = 1 - d^2/D^2. Write g = nu - 1/(8 nu s^2) + e. As w s = 2T and s = 2T/w,

    Phi = (1 - d)/2 - nu d (1 - d/D^2) + w^2/(16 nu T) - 2T e.                                (11)

**Variables.** Write d = v t and h = 1 - 2q. As q < 1/2, we have 0 < h < 1, 0 < v < 1/4 and h^2 = 1 - 4v. Then

    p = q(1 + (1 - q)t),  1 - p = (1 - q)(1 - qt),  T = vR,  R^2 = (1 + (1 - q)t)(1 - qt) = 1 + ht - vt^2 = (1 + ht/2)^2 - t^2/4,

    w = h - vt,  m = 1 - 2v - vht,  D^2 = v(2 + ht + 2R).

For the last one, p(1 - q) = v(1 + (1 - q)t) and q(1 - p) = v(1 - qt). So d/D^2 = tB with B = 1/(2 + ht + 2R). Instead of n we use the number a defined by (from here on a has this meaning)

    nu = n + 1/2 = 1/(2d) + a/v,   that is   nu d = 1/2 + a t,   nu = (1 + 2at)/(2vt).

Put the terms c/(8 nu^2 s^3) and (16c^2 + 9)/(128 nu^3 s^4) of Lemma 2 into (11). With c = m/w, s = 2vR/w this gives Phi = Phi_0(a, t) + 2T(G - g) with

    Phi_0(a, t) = (1 - vt)/2 - (1/2 + at)(1 - tB) + w^2 t/(8(1 + 2at)R) + m w^2 t^2/(8(1 + 2at)^2 R^2) + (16m^2 + 9w^2) w^2 t^3/(128(1 + 2at)^3 R^3).   (12)

**The error 2T(G - g).** Phi is defined only for those a that belong to a whole number n >= 1, and (13), (15) and the last sentence of Lemma 3 are about these a; Phi_0 is defined for all a. Let 0 < t <= 1/100 and |a| <= 1/2. Then nu >= 0.99 * 200 = 198. By the formula for R^2, 1 - t^2/4 <= R^2, so nu s = (1 + 2at)R/(tw) >= 98. So Lemma 2 applies, and since 0 < m <= 1 and 0 < w <= 1,

    |2T(G - g)| <= (6/5) 2T c^3/(nu^4 s^5) = (6/5) m^3 w^2 t^4/((1 + 2at)^4 R^4) <= 1.25 t^4.   (13)

## 4. Expansion in t, and the proof of Theorem A

**Lemma 3.** Let a_0 = 1/4 - v, xi = a - a_0, and

    F_1 = -xi,
    F_2 = -qh/4 + v xi,
    F_3 = K + (h^2/4)(2xi^2 - xi),   K = (1/8)(3/2 - 8v + 10v^2 - h(1 - 3v)).

Then |Phi_0 - (t F_1 + t^2 F_2 + t^3 F_3)| <= 23.4 t^4 for 0 < t <= 1/100 and |a| <= 1/2. With (13), |Phi - (t F_1 + t^2 F_2 + t^3 F_3)| <= 25 t^4.

*Proof, the coefficients.* All expansions are in powers of t, and we use h^2 + 4v = 1. From R^2 = 1 + ht - vt^2,

    R = 1 + ht/2 - t^2/8 + ...,   1/R = 1 - ht/2 + (h^2/4 + 1/8) t^2 + ...,   1/(1 + 2at) = 1 - 2at + 4a^2 t^2 - ...,

    2 + ht + 2R = 4(1 + ht/2 - t^2/16 + ...),   4B = 1 - ht/2 + (h^2/4 + 1/16) t^2 + ...,   w^2 = h^2 - 2hvt + v^2 t^2.

Let m_0 = 1 - 2v, so m = m_0 - vht. The parts of 8 Phi_0 have these coefficients:

| Part of 8 Phi_0 | t | t^2 | t^3 |
| --- | --- | --- | --- |
| 8(-vt/2 - at) | -4v - 8a | 0 | 0 |
| 8(1/2 + at)tB = t(1 + 2at)(4B) | 1 | 2a - h/2 | 1/16 + h^2/4 - ah |
| w^2 t/((1 + 2at)R) | h^2 | -2hv - h^3/2 - 2ah^2 | v^2 + h^2 v + 4ahv + h^4/4 + h^2/8 + ah^3 + 4a^2 h^2 |
| m w^2 t^2/((1 + 2at)^2 R^2) | 0 | m_0 h^2 | -vh^3 - 2m_0 hv - 4a m_0 h^2 - m_0 h^3 |
| (16m^2 + 9w^2) w^2 t^3/(16(1 + 2at)^3 R^3) | 0 | 0 | m_0^2 h^2 + 9h^4/16 |

The first two lines are 8 times (1 - vt)/2 - (1/2 + at)(1 - tB).

- *t:* 1 + h^2 - 4v - 8a = 8(1/4 - v - a) = 8 F_1.
- *t^2:* 2a(1 - h^2) - (h/2)(1 + 4v + h^2) + m_0 h^2 = 8av - h + (1 - 2v)(1 - 4v). For a = a_0 this is 2v - 8v^2 - h + 1 - 6v + 8v^2 = h^2 - h = -2qh. So the sum is 8 F_2.
- *t^3:* The terms with a to the first power that do not come from m_0 are ah(-1 + 4v + h^2) = 0. So the sum is 1/16 + 3h^2/8 + v^2 + h^2 v + 13h^4/16 - h(vh^2 + 2m_0 v + m_0 h^2) + h^2 (2a - m_0)^2.
  Here vh^2 + 2m_0 v + m_0 h^2 = 1 - 3v. For a = a_0 + xi we have 2a - m_0 = 2xi - 1/2, so h^2 (2a - m_0)^2 = h^2/4 + 2h^2(2xi^2 - xi). The rest is 1/16 + 5h^2/8 + v^2 + h^2 v + 13h^4/16 = 3/2 - 8v + 10v^2 by h^2 = 1 - 4v. So the sum is 8 F_3.

*Proof, the remainder.* Let t be complex with |t| = 1/2, and |a| <= 1/2. As h = sqrt(1 - 4v) <= 1 - 2v, we have |w| <= h + v/2 <= 1, |m| <= 1 - 2v + vh/2 <= 1 and |R^2 - 1| <= h/2 + v/4 <= 1/2. So on the disc |t| <= 1/2 the root R with positive real part is analytic, with |R|^2 >= 1/2.
The argument of R is at most 15 degrees, so its real part is at least 0.683, and |R - 1| = |R^2 - 1|/|R + 1| <= 0.298. So |2 + ht + 2R| >= 4 - 1/2 - 0.596 = 2.904, |B| <= 0.3444, and |1 + 2at| >= 1/2. So the parts of Phi_0 on the circle are at most

    |vt/2| + |at| + |(1/2 + at)tB| <= 0.0625 + 0.25 + 0.1292,   0.1768,   0.25,   0.5525,

together less than 1.43. By Cauchy's estimate the coefficient of t^i in Phi_0 is at most 1.43 * 2^i. The coefficient for i = 0 is 0. For 0 < t <= 1/100 the terms with i >= 4 add up to at most 1.43 * 16 t^4/(1 - 2t) < 23.4 t^4. QED

**The change of sign.** Let

    a_1 = -qh/4,   a_2 = K + v a_1 = (1 - 6q + 14q^2 - 16q^3 + 12q^4)/16,   a* = a_0 + a_1 t + a_2 t^2.

The second form of a_2 follows from 3/2 - 8v + 10v^2 - h(1 - 3v) - 2vqh with v = q - q^2, v^2 = q^2 - 2q^3 + q^4, h(1 - 3v) = 1 - 5q + 9q^2 - 6q^3 and vqh = q^2 - 3q^3 + 2q^4. We have 0 <= -a_1 <= 1/32, and 0 <= a_2 <= 1/16 for 0 <= q <= 1/2, because

    16 a_2 = (1 - 3q)^2 + q^2 (1 - 2q)(5 - 6q) >= 0,   1 - 16 a_2 = 2q(3 - 7q + 8q^2 - 6q^3) >= 0.

(The last bracket has the derivative -7 + 16q - 18q^2 < 0 and the value 3/4 at q = 1/2.)

Let |a| <= 1/2 and a = a* + b, so xi = a_1 t + a_2 t^2 + b. As a_1 = F_2(a_0) and a_2 = K + v a_1,

    F_1 + t F_2 + t^2 F_3 = -b(1 - tv) + t^3 v a_2 + (t^2 h^2/4) xi(2xi - 1).                    (14)

Here -3/4 <= xi <= 1/2, so |2xi - 1| <= 5/2, and |xi| <= |b| + t/32 + t^2/16. For t <= 1/100 the right side of (14) is -b(1 - eta) + rho with |eta| <= tv + 0.625 t^2 < 0.0026 and |rho| <= t^3/64 + 0.625 t^2 (t/32 + t^2/16) < 0.036 t^3.
With Lemma 3, Phi/t = -b(1 - eta) + rho' with |rho'| <= 25.04 t^3. So

    if |a| <= 1/2 and |b| >= 26 t^3, then Phi has the sign of -b.                             (15)

**Proof of Theorem A.** Let 0 < t = d/v <= 1/100. If n grows by 1, then a grows by v < 1/4. By the bounds above, -0.0004 < a* and a* <= 1/4 - v + 0.00001. So the interval from -1/2 to a* - 26t^3 is longer than 1/4, and the interval from a* + 26t^3 to 1/2 is longer than v. So there are integers n, positive since nu >= 198, with a in either one.
At the first Phi > 0, so f(n + 1) > f(n), and at the second f(n + 1) < f(n). By Lemma 1 there is only one change. In terms of n, a = a* is

    n* = 1/(2d) - 1/2 + a*/v = 1/(2d) - 3/2 + 1/(4v) - kappa d + mu d^2,

because a_1 t/v = -qh d/(4v^2) = -kappa d and a_2 t^2/v = a_2 d^2/v^3 = mu d^2. So f(n + 1) > f(n) for all integers n <= n* - 26 t^3/v, and f(n + 1) < f(n) for all integers n >= n* + 26 t^3/v. So N, the least n with f(n + 1) <= f(n), is an integer from ceil(n* - 26 t^3/v) to ceil(n* + 26 t^3/v), that is, ceil(n* + eps) for some eps with |eps| <= 26 t^3/v = 26 d^3/v^4. QED

## 5. Proof of Corollary B

**One half is enough.** The map (q, p) -> (1 - p, 1 - q) sends (X, Y) to (2 - X, Y), keeps area, d, N (Lemma 1), and also b and (1 - p)q, so it keeps N^-. It does not keep A: the image of A is 1/(2d) - 3/2 + 1/(4q(1 - q)). So let p + q < 1, put

    A_0 = 1/(2d) - 3/2 + 1/(4v),

and show that N = ceil(n^-) = ceil(A) = ceil(A_0) off a small set. This then covers both halves, since for a point with p + q > 1 the number A is A_0 at its image. (The line p + q = 1 has area 0.)

**Step 1, all numbers are close to A_0 if d <= v/100.** Let t = d/v <= 1/100.

- *N.* By Theorem A, N = ceil(A_0 + e_1) with |e_1| <= (t/32 + t^2/16 + 26 t^3)/v <= 0.035 t/v.
- *A.* We have p(1 - p) = vR^2, so A - A_0 = (1 - R^2)/(4vR^2). As |1 - R^2| = |ht - vt^2| <= t and R^2 >= 1 - t^2/4, |A - A_0| <= 0.26 t/v.
- *n^-.* Put beta = b/v and alpha = (1 - p)q(1 - 3d)/v. Then b = v - d(1 + q) + d^2 and (1 - p)q = v - qd give beta = 1 - (1 + q)t + vt^2 and alpha = (1 - qt)(1 - 3vt). The positive root is n^- = (beta/(2vt^2)) (sqrt(1 + y') - 1) with y' = 2t alpha/beta^2. As sqrt(1 + y') = 1 + y'/2 - y'^2/8 + lambda y'^3/16 with 0 <= lambda <= 1,

      v n^- = alpha/(2t beta) - alpha^2/(4 beta^3) + lambda t alpha^3/(4 beta^5).

  Since alpha - beta = (1 - 3v)t + v(3q - 1)t^2 and v A_0 = 1/(2t) - 3v/2 + 1/4,

      v(n^- - A_0) = (1 - 3v)(1 - beta)/(2 beta) + v(3q - 1)t/(2 beta) + (1 - alpha^2/beta^3)/4 + lambda t alpha^3/(4 beta^5).

  Here 0 <= 1 - beta <= 1.5t, beta >= 0.985, 0 <= 1 - alpha <= 1.25t, and 1 - 2.5t <= alpha^2/beta^3 <= 1 + 4.79t. So the four terms are at most 0.77t, 0.13t, 1.2t and 0.27t in absolute value, and |n^- - A_0| <= 2.4 t/v.

So N, ceil(n^-), ceil(A) and ceil(A_0) are all equal unless there is an integer at a distance of at most 2.4 t/v from A_0. Then there is an integer at a distance of at most 2.7 t/v = 2.7 d/v^2 from A. Call the points with d <= v/100 and this property *bad of the first kind*, and all points with d > v/100 *bad of the second kind*.

**Step 2, the first kind.** If d <= v/100, then N >= A_0 - 0.035 t/v > A_0 - 1/(4v) = Y - 1. So N <= M implies Y < M + 1. Fix X in (0, 1). As Y grows, d falls, q = (X - d)/2 grows and stays below 1/2, so v grows. So the Y with d <= v/100 form an interval.
On it, A = Y - 1 + 1/(4p(1 - p)) with p = (X + d)/2 and d = 1/(2Y + 1), so dp/dY = -d^2 and

    |dA/dY - 1| = d^2 |1 - 2p|/(4p^2(1 - p)^2) <= t^2/(4R^4) < 0.01.

Also d <= v/100 <= q/100, so X = 2q + d <= 2.01q, v >= q/2 >= X/4.02, and for Y >= j >= 1 we have d <= 1/(2j) and 2.7 d/v^2 <= 22/(j X^2). While Y runs through [j, j + 1], A runs through an interval of length at most 1.01. In such an interval the points at a distance of at most r from an integer have measure at most 4r.
So the bad Y in [j, j + 1] have measure at most min(1, 90/(j X^2)), and the integral of this over X in (0, 1) is at most 2 sqrt(90/j) <= 19/sqrt(j). For Y < 1 there are no points of this kind, since d > 1/3 there. The sum over 1 <= j <= M + 1 gives an area of at most 38 sqrt(M + 1).

**Step 3, the second kind.** Let d > v/100 and N <= M.

- *X <= 1/2.* Then q < 1/4, so v >= 3q/4, q <= 134d, p <= 135d and X <= 269d. By Lemma 1 (ii) and p <= 1/2, M >= N >= (1 - p)/p >= 1/(2p) >= 1/(270d). So 2Y + 1 = 1/d <= 270M and X <= 269/(2Y + 1). The area of these points is at most 135 log(270M).
- *1/2 < X < 1.* If d <= 1/8, then q >= 3/16, v >= 39/256, so d > 0.0015 and Y < 334. If d > 1/8, then Y < 4. The area is at most 167.

**Step 4, the area of R_M.** Let 1/2 < X < 1 and Y >= 500. Then d <= 1/1001, q >= 0.249, v >= 0.186 and d <= v/100. By step 1, N < A_0 + 0.035 t/v + 1 <= Y + 0.2504/v < Y + 2. So R_M contains the rectangle 1/2 < X < 1, 500 <= Y <= M - 2, and its area is at least (M - 502)/2 for M >= 502.

By steps 2 and 3 the bad part of the half X < 1 of R_M has an area of at most 38 sqrt(M + 1) + 135 log(270M) + 167. The quotient is O(M^(-1/2)). The same holds for the other half. QED

## 6. Proof of Theorem C

Fix n >= 1 and write U = U_n, V = V_n (section 1). By (2), f(n + 1) = f(n) exactly if U(z) = x V(z) with z = xy. So the curve is given by

    x = U(z)/V(z),   y = z V(z)/U(z),   where x = p/(1 - p), y = q/(1 - q),                      (16)

and p + q < 1 means z < 1. The coefficients of zV(z) divided by those of U(z) are C(n, r - 1)/C(n, r) = r/(n - r + 1), which increase with r. So y has a positive derivative on [0, 1]: its numerator is the sum over r < r' of (r' - r) times the positive numbers u_r w_(r') - u_(r') w_r times z^(r + r' - 1), where u and w are the coefficients of U and zV, and the term with r = 0, r' = 1 is not 0 at z = 0.
As y(0) = 0 and y(1) = C(2n, n + 1)/C(2n, n) = n/(n + 1), q runs through [0, n/(2n + 1)] once. So p is a function p_n(q) of q, and it is smooth on the closed interval. By the Cauchy-Schwarz inequality sqrt(z) V(z) < U(z), so x > y and p > q. The end z = 0 is q = 0, p = 1/(n + 1), and the end z = 1 is q = n/(2n + 1), p = (n + 1)/(2n + 1).

**A differential equation.** (This is Lemma 8.8 of the source, Lemma 8 in the arXiv version; here is a proof from (16).) We have

    (1 - z) U' = (n + 1) V - n U,   z(1 - z) V' = n U - (1 + nz) V.                              (17)

To see this, compare the coefficients of z^r. The first needs (r + 1) C(n, r + 1)^2 + (n - r) C(n, r)^2 = (n + 1) C(n, r) C(n, r + 1), which follows from (r + 1) C(n, r + 1) = (n - r) C(n, r) and C(n, r) + C(n, r + 1) = C(n + 1, r + 1).
The second needs (r + 1) C(n, r) C(n, r + 1) + (n - r + 1) C(n, r) C(n, r - 1) = n C(n, r)^2, and the left side is ((n - r) + r) C(n, r)^2.

By (17) and U/V = x, z/x = y,

    z(1 - z) x'/x = 1 + (n + 1)y - nx,   z(1 - z) y'/y = (1 - z) - z(1 - z) x'/x = nx - (n + 1)y - xy,

where the dash is d/dz. Now dx/x = dp/(p(1 - p)) and dy/y = dq/(q(1 - q)). Multiplying the two right sides by (1 - p)(1 - q) turns them into 1 - p - n(p - q) and n(p - q) - q. So, with the dash for d/dq from here on, p = p_n(q) satisfies

    p' q(1 - q) (q - n(p - q)) = p(1 - p) (n(p - q) + p - 1).                                   (18)

It holds on the closed interval, because p is smooth there.

**The end q = 0.** Put p = p_0 + p_1 q + p_2 q^2/2 + O(q^3), p_0 = 1/(n + 1). The first bracket in (18) is -n p_0 + (n + 1 - n p_1) q + ..., the second ((n + 1) p_1 - n) q + (n + 1) p_2 q^2/2 + ....

- *Order q:* -n p_0 p_1 = p_0 (1 - p_0)((n + 1) p_1 - n) gives p_1 = n/(2(n + 1)).
- *Order q^2:* the left side is p_1 (n + 1 - n p_1) + n p_0 p_1 - n p_0 p_2. As (n + 1) p_1 - n = -n/2, the right side is -(n/2) p_1 (1 - 2p_0) + p_0 (1 - p_0)(n + 1) p_2/2, and p_0 (1 - p_0)(n + 1) = n/(n + 1). So

      (3n/(2(n + 1))) p_2 = p_1 ( n + 1 - n p_1 + n p_0 + (n/2)(1 - 2p_0) ) = p_1 (2n^2 + 5n + 2)/(2(n + 1)),

  and p_2 = (2n^2 + 5n + 2)/(6(n + 1)). This is p_n''(0), as claimed.

**The end q_0 = n/(2n + 1).** Here p = 1 - q_0, p - q = 1/(2n + 1), and both brackets in (18) are 0. By U(1/z) = z^(-n) U(z) and V(1/z) = z^(-(n-1)) V(z), U'(1)/U(1) = n/2 and V'(1)/V(1) = (n - 1)/2 for the derivatives with respect to z. So by (16) x'/x = 1/2 and y'/y = 1 + (n - 1)/2 - n/2 = 1/2 at z = 1. As p(1 - p) = q(1 - q) =: P_0 there, dp/dq = 1.

So the first derivatives of the brackets are 1 + n - n p' = 1 and (n + 1) p' - n = 1, and the second derivatives are -n p'' and (n + 1) p''. Taking the second derivative of (18) at q_0, where the brackets are 0, gives

    2(p'' P_0 + 1 - 2q_0) - P_0 n p'' = 2(1 - 2p) + P_0 (n + 1) p''.

As 1 - 2q_0 = 1/(2n + 1) = -(1 - 2p), this is (2n - 1) P_0 p'' = 4/(2n + 1). With P_0 = n(n + 1)/(2n + 1)^2,

    p'' = 4(2n + 1)/(n(n + 1)(2n - 1)) = 4(2n + 1)/(n(2n^2 + n - 1)). QED

## 7. Proof of Theorem D

Let q = q_j, d = d_{n,j} and k = n + 2j - 1. Then v = q(1 - q) = (1 - j/(j + 1))/4 = 1/(4(j + 1)) and 1/(2d) = n + j - 1/2. So k + 1/2 = 1/(2d) + j, and in the variables of section 3, with k in place of n, a = vj = 1/4 - v = a_0 exactly. By Lemma 3 with xi = 0, for t = d/v <= 1/100,

    Phi/t^2 = -qh/4 + tK + E_1,   |E_1| <= 25 t^2.                                             (19)

(p + q < 1 holds because p + q = 2q + vt < 1, as q <= q_1 < 0.15.) For fixed j and n -> infinity, t -> 0 and Phi < 0, so n_0(j) is finite. So it is enough to treat j >= 3000: the finitely many smaller j change only the constant in O(j).

As v = q - q^2, 8K - 1/2 = -3q - q^2 + 6q^3 + 10v^2. This lies between -3.25q and 0 for q <= 1/4, so 1/16 - 0.41q <= K <= 1/16. So for t <= 5q and t <= 1/100

    Phi/t^2 = (t - 4q)/16 + E,   |E| <= q^2/2 + 0.41qt + 25t^2 <= 628 q^2.

So Phi has the sign of t - 4q if |t - 4q| >= 10050 q^2. Let j >= 3000. As q(1 - q) = 1/(4(j + 1)), q < 8.4 * 10^(-5), so 10050q < 0.845, 2512.5q < 0.212 and 5q < 1/100. Also t = d/v gives n + j - 1/2 = 2(j + 1)/t, and 1/q = 4(j + 1)(1 - q).

*Upper bound.* If n + j - 1/2 >= (j + 1)/(2q(1 - 2512.5q)), then t <= 4q - 10050q^2, so f(k + 1) < f(k). As 1/(1 - u) <= 1 + 1.27u for 0 <= u <= 0.212, this bound is at most (j + 1)/(2q) + 1596(j + 1), and (j + 1)/(2q) = 2(j + 1)^2 (1 - q). So n_0(j) <= 2(j + 1)^2 + 1596(j + 1) - j + 3/2 <= 2j^2 + 1600j.

*Lower bound.* Let L = (j + 1)/(2q(1 + 2512.5q)). If 2(j + 1)/(5q) <= n + j - 1/2 <= L, then 4q + 10050q^2 <= t <= 5q, so f(k + 1) > f(k). As L > 0.41(j + 1)/q > 2(j + 1)/(5q) + 1, there is such an n with n + j - 1/2 > L - 1, and n_0(j) > n.
As L >= ((j + 1)/(2q))(1 - 2512.5q) >= 2(j + 1)^2 - 2(j + 1)^2 q - 1257(j + 1) and 2(j + 1)^2 q = (j + 1)/(2(1 - q)) < j + 1, n_0(j) > 2(j + 1)^2 - 1258(j + 1) - 1 - j + 1/2 > 2j^2 - 1600j. QED

**Small j.** That n_0(j) >= 3j^2 for j = 2, 3 and 4 needs only that f(k + 1) >= f(k) at n = 15, 30 and 47. verify.py shows this from the binomial sums, with exact arithmetic in the numbers a + b sqrt(j(j + 1)). For j = 1 to 8 it also shows that f(k + 1) < f(k) for all n from 1, 16, 31, 48, 69, 93, 121 and 153 up to 3j^2 + 10. The same values have been found for all n <= 6j^2 + 20 with 50 digits.
That these are the numbers n_0(j) is not proved here for j <= 8, because the larger n are not covered: Theorem D says nothing about j < 3000.

## 8. What the programs check

check_lemmas.py tests the numbered formulas and the bounds on examples, from the definitions; it is not a proof.

- Lemma 1 and (1) to (3): exact fractions; (4) and (5): 50 digits. All pairs of multiples of 1/12, n <= 8, with f, Z_n and E_n summed over all pairs of numbers of heads.
- (6) to (10): exact fractions at points where c and s are rational. Lemma 2 and the bounds in its proof: 50 digits, nu from 190 to 1000, nu s from 20 to 10^6.
- (11) and (12): exact fractions at points where T is rational. (13): 50 digits.
- The coefficients F_1, F_2, F_3 in Lemma 3: as an identity. The coefficient of t^i in Phi_0, i <= 3, is a polynomial in q and a, because every root and denominator in (12) is 1 at t = 0 (or 4, for 1/B). Its degree is at most 3 in a and at most 6 in q:
  in w, R, 1/R, B and m the coefficient of t^i has degree at most i + 1, i, i, i and i + 2 in q, and 1/(1 + 2at) has none, so the last three parts of (12) give at most i + 1, i + 2 and i + 3. F_1, F_2, F_3 have degree at most 2 in a and 6 in q. The program compares both sides exactly for 9 values of q and 5 of a, which is enough for such polynomials.
- a_2, its two bounds and (14): exact fractions. The bounds on the circle |t| = 1/2: on a grid with 50 digits. The remainder in Lemma 3 and (15): 50 digits, n from about 200 to about 15,000.
- Theorem A: about 300 pairs. Section 5: each displayed bound of step 1, the inequalities of steps 2 and 3, on a grid.
- Section 6: (16), (17), (18), both ends and the monotone y, exact fractions, n <= 10.
- Section 7: the formulas for v, k and K, exact or with 50 digits, and the conclusion for j = 3000, 5000 and 20000 through the closed form (12) with its error bound (13).

The areas in steps 2 to 4 of section 5 are not checked by program, apart from the inequalities under the integrals.
