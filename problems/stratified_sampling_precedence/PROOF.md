# Proof: when stratified sampling beats simple random sampling

The source is P. J. Boland, H. Singh, B. Cukic, "The stochastic precedence ordering with applications in sampling and testing", J. Appl. Prob. 41 (2004) 73-82, Remark 3 on p. 80.

**Setting.** Let n >= 1 and let t_1, ..., t_n in [0, 1] be the success rates of n independent trials. (A stratum with n_i sampled items and rate theta_i gives n_i trials with the rate theta_i.) Let X be the number of successes, let m = (t_1 + ... + t_n)/n be the mean rate, and let Y be a binomial variable with n trials and rate m, independent of X. Put

  g = P(X > Y) - P(X < Y).

So g >= 0 says that stratified sampling finds more items than simple random sampling at least as often as it finds fewer. If some t_i lies strictly between 0 and 1, Theorem 2 of the source gives exactly one number theta_sp in (0, 1) such that, for Y' binomial with n trials and rate theta, P(X > Y') >= P(X < Y') holds if and only if theta <= theta_sp. So g >= 0 is the same as m <= theta_sp. Remark 3 conjectures m <= theta_sp "for small values of" the rates.

**Theorem 1.** If max t_i + 2m <= 3/2, then g >= 0. If min t_i + 2m >= 3/2, then g <= 0. In both cases g = 0 only if all t_i are equal.

**Theorem 2.** Let 0 < t < c <= 1 and c + 2t > 3/2. Then g < 0 for the n rates c, t, t, ..., t, if n is large enough. Therefore the condition "max t_i + 2m <= A" does not imply g >= 0 for any A > 3/2, and the condition "m <= B" does not imply g >= 0 for any B > 1/4.

**Corollary.** (a) If m <= 1/4, then g >= 0 whatever the single rates are. (b) If all rates are at most 1/2, then g >= 0. So in both cases m <= theta_sp whenever theta_sp exists. The numbers 1/4 and 1/2 are the largest ones with these properties; for (b) more is true: for every c > 1/2 there are two rates in (1/2, c] with m > theta_sp.

*Proof of the corollary.* (a) max t_i <= 1, so max t_i + 2m <= 3/2. (b) If all t_i <= 1/2, then m <= 1/2 and max t_i + 2m <= 3/2. That 1/4 can't be raised is part of Theorem 2. If c > 1/2, take two different rates in (1/2, c]. Then min t_i + 2m > 3/2, and g < 0 by the second part of Theorem 1. QED

An earlier version of this file had the condition max t_i + m <= 1 in place of max t_i + 2m <= 3/2. That condition is stronger: as m <= max t_i, it gives m <= 1/2, and so max t_i + 2m <= 3/2. So Theorem 1 contains the earlier theorem.

**Proposition 3 (small rates, a short proof).** If max t_i + m <= 1/2, for example if all rates are at most 1/4, then g >= 0.

Proposition 3 is contained in Theorem 1. It is stated separately because it already confirms the conjecture for small rates, and because its proof uses only a theorem of Darroch (1964) and an identity printed by I. Kleiner, arXiv:2610.10664 (October 2026), p. 2. Section 6 says what follows from Kleiner's own theorem.

**Plan of the proof of Theorem 1.** Sections 1 to 4 write g as an integral of sin(Phi(T)) with a positive, falling weight. Each single trial adds something >= 0 to the phase Phi exactly because t_i + 2m <= 3/2. So g > 0 is clear as long as Phi stays below pi. If Phi reaches pi, the part of the integral before that point is larger than everything after it.

## 1. The integral, and why every trial helps

The second half of Theorem 1 follows from the first one by exchanging success and failure. This replaces t_i by 1 - t_i, m by 1 - m and g by -g, and max(1 - t_i) + 2(1 - m) <= 3/2 is the same as min t_i + 2m >= 3/2. If all t_i are equal, X and Y have the same law and g = 0. So from now on max t_i + 2m <= 3/2 and the t_i are not all equal, and we show g > 0.

Put r_i = 2 t_i - 1 in [-1, 1] and al = 1 - 2m, so r_1 + ... + r_n = -n al. The hypothesis says r_i <= 2 al for all i. As max r_i >= -al, we get al >= 0. If al = 0, then all r_i <= 0 have the sum 0, so they are equal, which is excluded. If al = 1, then all r_i = -1, also excluded. So 0 < al < 1.

For T > 0 put x_i = r_i T and a = al T. So 0 < a < T, |x_i| <= T, x_i <= 2a, and the sum of all x_i + a is 0. Define

  Phi(T) = sum_i [arctan x_i + arctan a],  R(T) = prod_i [(1 + x_i^2)(1 + a^2) / (1 + T^2)^2]^(1/2),  P(T) = R(T)/(1 + T^2).

**Lemma 4.** g = (2/pi) times the integral over (0, infinity) of P(T) sin(Phi(T)) dT/T.  (1)

*Proof.* For every integer j, (1/pi) times the integral of sin(jv) cot(v/2) over [0, pi] is the sign of j. Let f(v) = E exp(iv(X - Y)). Taking expectations,

  (2) g = (1/pi) * integral over [0, pi] of Im f(v) cot(v/2) dv.

Here the integrand sin(jv) cot(v/2) is bounded for each of the finitely many values j of X - Y. Put T = tan(v/2). Then

  1 - t + t exp(iv) = exp(iv/2) [cos(v/2) + i(2t - 1) sin(v/2)] = exp(iv/2) (1 + i(2t - 1)T)/(1 + T^2)^(1/2).

The n trials of X give the factors 1 + i x_i. The n trials of Y enter with exp(-iv), that is with the complex conjugate; as 2m - 1 = -al, each gives 1 + ia. The factors exp(iv/2) and exp(-iv/2) cancel, and all denominators together are (1 + T^2)^n. So f = R exp(i Phi). With cot(v/2) dv = 2 dT/(T(1 + T^2)), (2) becomes (1). QED

For one trial write p = 1/(1 + x^2), q = 1/(1 + a^2) and

  psi(x, a) = arctan x + arctan a - (x + a) q,
  nu(x, a) = xp + aq - (x + a) q (2q - 1).

Write p_i for p at x = x_i. As the sum of all x_i + a is 0, for every T

  (3) Phi = sum_i psi(x_i, a),  T Phi'(T) = sum_i (x_i p_i + aq) = sum_i nu(x_i, a).

**Lemma 5.** If a > 0 and x <= 2a, then psi(x, a) >= 0, with equality only for x = -a.

*Proof.* The derivative of psi in x is p - q. It is positive for |x| < a and negative for |x| > a, and psi(-a, a) = 0. So psi > 0 for x < -a and for -a < x <= a, and on [a, 2a] psi is at least psi(2a, a). Let e(a) = psi(2a, a) = arctan 2a + arctan a - 3a/(1 + a^2). Then e(0) = 0 and

  (4) e'(a) = 2/(1 + 4a^2) + 1/(1 + a^2) - 3(1 - a^2)/(1 + a^2)^2 = 18 a^4 / ((1 + 4a^2)(1 + a^2)^2) > 0. QED

As the t_i are not all equal, some x_i differs from -a, so Phi(T) > 0 for all T > 0. (Near T = 0, psi(x, a) = (x + a)^2 (2a - x)/3 up to terms of order 5. With x = x_i this is (4/3)(t_i - m)^2 (3 - 4m - 2t_i) T^3, which is where the condition t_i + 2m <= 3/2 comes from.)

If Phi < pi for all T, then g > 0 by (1). **From now on let T_1 be the least T with Phi(T) = pi.** It exists by continuity, since Phi(T) -> 0 for T -> 0, and 0 < Phi < pi on (0, T_1). Write s = T^2/(1 + T^2), and write s_1, P_1, R_1, a_1 for the values at T_1.

## 2. The part before T_1

Let k(a) = 1/2 + (29/6) q = (32 + 3a^2)/(6(1 + a^2)).

**Lemma 6.** nu(x, a) <= k(a) psi(x, a) for a > 0 and x <= 2a.

*Proof.* Let G(x) = k psi - nu, so G(-a) = 0. The derivative of xp is 2p^2 - p, so nu has the x-derivative 2p^2 - p - 2q^2 + q = (p - q)(2p + 2q - 1), and

  (5) G'(x) = (p - q)(k + 1 - 2p - 2q) = (p - q)(3/2 + (17/6) q - 2p).

For x < -a we have p < q, so the second factor is positive and G' < 0; hence G > 0 there. On (a, 2a] again p < q and G' < 0, so G >= G(2a) there. On (-a, a) we have p > q, and G' < 0 only where p > 3/4 + (17/12) q. This is an interval |x| < x_0, perhaps empty; and x_0 < a, since 3/4 + (17/12) q > q. So G grows from -a to -x_0, falls to x_0 and grows to a. Hence it is enough to show G(2a) >= 0, and G(x_0) >= 0 if there is an x_0 > 0.

*G(2a) >= 0.* A direct calculation gives nu(2a, a) = 18 a^5/((1 + 4a^2)(1 + a^2)^2) = a e'(a). We want e(a) >= w(a) := nu(2a, a)/k(a). Both are 0 at a = 0, so it is enough that w' <= e' = nu(2a, a)/a, that is a w'/w <= k. With y = a^2,

  a w'/w = 5 - 8y/(1 + 4y) - 2y/(1 + y) - 6y/(32 + 3y),  k = 16/3 - (29/6) y/(1 + y),

so we need

  (6) (17/6) y/(1 + y) - 8y/(1 + 4y) <= 1/3 + 6y/(32 + 3y).

The left side is l(y) = [y/(1 + y)] [(10y/3 - 31/6)/(1 + 4y)]. For y <= 31/20 it is <= 0. For larger y both factors are positive and increasing, and l(y) < 10/12 = 5/6. For 31/20 <= y <= 3.6, l(y) <= l(3.6) < 0.35, and the right side, which increases, is above 1/3 + 0.25. For y >= 3.6 the right side is at least 1/3 + 21.6/42.8 > 0.837 > 5/6. So (6) holds.

*G(x_0) >= 0.* Here p(x_0) < 1 gives (17/12) q < 1/4, so q < 3/17 and a^2 > 14/3, a > 2.16. And p(x_0) >= 3/4 gives 0 < x_0 <= 1/sqrt(3). Let x be in the interval (0, 1/sqrt(3)]. As arctan is concave there, arctan x >= m_0 x with m_0 = (pi/6) sqrt(3) > 0.9068. Write G(x) = U + V with

  U = k (arctan a - aq) - 2aq(1 - q),
  V = k (arctan x - xq) - xp - xq(1 - 2q) >= c x - x/(1 + x^2),
  c = (1/2 + 29q/6)(m_0 - q) - q + 2q^2 >= 0.4534 + 2.88 q - 2.84 q^2 >= 0.4534.

The least value of 0.4534 x - x/(1 + x^2) for x >= 0 is above -0.174 (it is taken near x = 0.519). So V > -0.174. For U we use that arctan a - aq increases with a; its derivative is 2a^2 q^2.
- If a >= 3, then arctan a - aq >= arctan 3 - 0.3 > 0.949. So U >= 0.4745 + q(4.586 - 2a(1 - q)) = 0.4745 - (2a^3 - 4.586 a^2 - 4.586)/(1 + a^2)^2 >= 0.4745 - 2 max(a - 2.293, 0)/a^2 >= 0.4745 - 1/(2 * 2.293) > 0.256. Here (a - b)/a^2 <= 1/(4b) was used.
- If 2.16 < a <= 3, then arctan a - aq > 0.755, the value at 2.16 rounded down. So U >= 0.3775 + q(3.649 - 2a(1 - q)) = 0.3775 - (2a^3 - 3.649 a^2 - 3.649)/(1 + a^2)^2. Here (1 + a^2)^2 >= (100/81) a^4 > 1.2345 a^4 and (1 + a^2)^2 <= 100, so the last fraction is at most 2 max(a - 1.8245, 0)/(1.2345 a^2) - 0.0364 <= 0.2613/1.2345 - 0.0364 < 0.1753, because (a - 1.8245)/a^2 increases up to a = 3.649. So U > 0.202.
In both cases U + V > 0. QED

**Lemma 7.** The integral of P sin(Phi) dT/T over (0, T_1) is at least P_1 Si(pi)/k(a_1), where Si(pi) = 1.8519... is the integral of (sin y)/y over (0, pi).

*Proof.* By (3), Lemma 6 and x_i <= 2a, T Phi' <= k(a) Phi. Let S(phi) be the integral of (sin y)/y over (0, phi). On (0, T_1) sin(Phi) > 0, so T (d/dT) S(Phi(T)) = (sin(Phi)/Phi) T Phi' <= k(a) sin(Phi). Hence the integral is at least the integral of (P/k) dS(Phi) over (0, T_1). The function P/k = R * [(1 + a^2)/(1 + T^2)] * 6/(32 + 3a^2) does not increase with T: R falls, because each (1 + r_i^2 T^2)/(1 + T^2) and (1 + al^2 T^2)/(1 + T^2) does not increase, and the other two factors fall since 0 < al < 1. We integrate by parts. As S(Phi) >= 0 and S(Phi(T)) -> 0 for T -> 0, the integral of (P/k) dS(Phi) is at least the value of (P/k) S(Phi) at T_1, which is P_1 S(pi)/k(a_1). QED

## 3. The part after T_1

Let E be the value of -T (ln R)'(T) at T_1. In this section and the next one, x_i, a, p_i and q are taken at T_1. As T (ln R)' = sum_i [x_i^2 p_i + a^2 q - 2T^2/(1 + T^2)],

  (7) E = sum_i [p_i + q - 2 tau],  tau = 1/(1 + T_1^2) = 1 - s_1.

**Lemma 8.** The integral of P dT/T over (T_1, infinity) is less than P_1/(2 s_1 + E/2).

*Proof.* We have dT/T = ds/(2s(1 - s)) and P = R(1 - s), so the integral is the integral of R ds/(2s) over (s_1, 1). As (1 + r^2 T^2)/(1 + T^2) = 1 - (1 - r^2)s, ln R is half a sum of logarithms of linear functions of s, so it is concave in s. Let -sig be its derivative in s at s_1. Then sig >= 0, R <= R_1 exp(-sig(s - s_1)) for s >= s_1, and E = 2 s_1 (1 - s_1) sig. Put y = sig(1 - s_1) = E/(2 s_1). With 1/s < 1/s_1 the integral is less than (R_1/(2 s_1)) (1 - s_1)(1 - exp(-y))/y, where the last fraction is read as 1 for y = 0. Now (1 - exp(-y))/y <= 1/(1 + y/2), because exp(-y) >= (2 - y)/(2 + y) for y >= 0. So the integral is less than P_1/(2 s_1 (1 + y/2)) = P_1/(2 s_1 + E/2). QED

By (1), Lemmas 7 and 8 and |sin| <= 1, g > 0 follows from

  (8) 2 s_1 + E/2 >= k(a_1)/Si(pi).

Let K = k(a_1)/1.85 = (29q/6 + 1/2)/1.85. As Si(pi) > 1.85, K > k(a_1)/Si(pi). If 2 s_1 >= K, (8) holds since E >= 0. Otherwise let lam = (2/pi)(K - 2 s_1) > 0. We show E >= lam pi in the next section, and this gives (8).

## 4. The inequality for one trial

Write T for T_1 and s for s_1. For -T < x <= T let A(x) = (arctan x + arctan T)/(x + T), the mean of 1/(1 + y^2) over [-T, x], and A(-T) = tau. Let B = (arctan T - arctan a)/(T - a), the mean of the same function over [a, T]. The sum of all x_i + T is n(T - a), and p - tau = (T^2 - x^2) p tau, q - tau = (T^2 - a^2) q tau. So (7) and Phi(T_1) = pi give

  (9) E = tau sum_i (x_i + T)[(T - x_i) p_i + (T + a) q],  pi = sum_i (x_i + T)[A(x_i) - B].

So E >= lam pi follows if for every x with -T <= x <= min(2a, T)

  (10) tau [(T - x) p + (T + a) q] >= lam [A(x) - B].

**Lemma 9.** Let 0 < a < T, s = T^2/(1 + T^2), K = (29q/6 + 1/2)/1.85 and lam = (2/pi)(K - 2s) > 0. Then (10) holds for -T <= x <= min(2a, T).

*Proof.* The left side is >= 0. If x <= -a, then A(x) <= B, because 1/(1 + y^2) increases for y < 0 and B is also its mean over [-T, -a]; so (10) holds. Let x > -a. Put T = tan(ga), a = tan(be), x = tan(xi), with 0 < be < ga < pi/2 and -be < xi <= ga. Then tau(T - x)p = cos(ga) cos(xi) sin(ga - xi) and tau(T + a)q = cos(ga) cos(be) sin(ga + be). And A(x) - B = cos(ga) [h(xi) - h(-be)] with

  h(th) = (ga + th) cos(th)/sin(ga + th) = cos(ga) w cot(w) + w sin(ga),  w = ga + th in (0, pi).

As w cot(w) decreases on (0, pi), h' <= sin(ga), so h(xi) - h(-be) <= sin(ga)(xi + be). So (10) follows from

  (11) H(xi) := [cos(xi) sin(ga - xi) + cos(be) sin(ga + be)]/sin(ga) >= lam (xi + be).

We use q = cos(be)^2, s = sin(ga)^2 >= sin(be)^2 = 1 - q, and cos(be) sin(ga + be)/sin(ga) = q(1 + a/T).

**The case xi < 0.** Let z = -xi in (0, be). Then cos(z) sin(ga + z) = [sin(ga) + sin(ga + 2z)]/2, and ga + 2z runs in [ga, ga + 2be], which lies below 3pi/2. On such an interval the sine first grows and then falls (one of the two may be missing), so its least value is taken at an end.
- If sin(ga + 2be) >= sin(ga), the least value is taken at z = 0, so H(xi) >= H(0). The right side of (11) is smaller at xi than at 0. So (11) follows from the case xi = 0 below.
- Otherwise the least value is taken at z = be, so H(xi) >= 2 cos(be) sin(ga + be)/sin(ga) = 2q(1 + a/T) >= 2q. Moreover sin(ga + 2be) < sin(ga) gives ga + 2be > pi - ga, so ga > pi/2 - be, sin(ga) > cos(be) and s >= q. As lam > 0, K > 2s >= 2(1 - q), that is (29/6)q + 1/2 > 3.7(1 - q), which gives q > 0.3749 and be < 0.913. And lam <= (2/pi)(K - 2q) <= (2/pi)(0.6127 q + 0.2703) < 0.5623. So lam(xi + be) < 0.514 < 2q.

**The case xi >= 0.** The derivative of cos(xi) sin(ga - xi) = [sin(ga) + sin(ga - 2xi)]/2 is -cos(ga - 2xi) <= 0, since |ga - 2xi| <= ga. So H does not increase, while lam(xi + be) grows, and it is enough to prove (11) at the largest xi, where x = min(2a, T).

*Case I: T <= 2a and x = T.* Now H = q(1 + rho) with rho = a/T in [1/2, 1). As arctan is concave on [0, T], arctan a <= rho * 2 arctan(T/2) and arctan T <= 2 arctan(T/2). So with M = (arctan T + 2 arctan(T/2))/pi

  (2/pi)(xi + be) <= (2/pi)(arctan T + rho * 2 arctan(T/2)) <= (1 + rho) M.

So (11) follows from q >= M(K - 2s). For fixed T the difference of the two sides is linear in q, and q lies between 1/(1 + T^2) and 1/(1 + T^2/4). So it is enough to check these two values of q. Put y = T^2. We use 29/(6 * 1.85) < 2.6127, 1/(2 * 1.85) < 0.2703 and 2s = 2y/(1 + y).
- q = 1/(1 + y). After multiplying by 1 + y we need 1 >= M(2.883 - 1.7297 y). As M <= 2T/pi, and T(2.883 - 1.7297 T^2) is largest at T^2 = 2.883/5.1891, where it is below 1.4327, the right side is below 0.913.
- q = 4/(4 + y). After multiplying by 4 + y we need 4 >= M b(T) with b(T) = 10.4508 + 0.2703(4 + y) - 2y(4 + y)/(1 + y) = 5.532 - 1.7297 y + 6/(1 + y), because 2y(4 + y)/(1 + y) = 2y + 6 - 6/(1 + y). M is concave in T, so it lies below its tangent at T = 1: M <= M(1) + M'(1)(T - 1), where M(1) = (arctan 1 + 2 arctan(1/2))/pi < 0.5452 and M'(1) = 1.3/pi lies between 0.4138 and 0.4139. The tangent increases and b falls. So on an interval [u, v] with b(u) > 0 the product M b is at most (the tangent at v) * b(u), and rounding up we get

   | [u, v] | 0, .5 | .5, .6 | .6, .69 | .69, .76 | .76, .83 | .83, .9 | .9, .97 | .97, 1.05 | 1.05, 1.15 | 1.15, 1.3 | 1.3, 1.6 | 1.6, 2.1 |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|
   | bound | 3.91 | 3.76 | 3.89 | 3.92 | 3.96 | 3.98 | 3.97 | 3.96 | 3.94 | 3.91 | 3.85 | 2.80 |

   For T >= 2.1, b(T) < 0.

*Case II: T > 2a and x = 2a.* Let u = 1/T < 1/(2a). Then

  (12) H = (1 - 2au)/(1 + 4a^2) + (1 + au)/(1 + a^2),  dH/du = a(2a^2 - 1)/((1 + a^2)(1 + 4a^2)).

The right side of (11) is w(K - 2/(1 + u^2)) with w = (2/pi)(arctan 2a + arctan a) < 2, and it grows with u.
- If a^2 <= 1/2, then H minus the right side does not increase with u, so it is at least its value at u = 1/(2a), that is at T = 2a. There K - 2s is still positive, since it grows with u, and case I applies.
- If a^2 > 1/2, then H >= H_0 = 1/(1 + 4a^2) + 1/(1 + a^2), and 2s >= 8a^2/(1 + 4a^2) since T > 2a. For a^2 in [1/2, 3/4] we have H_0 >= 1/4 + 4/7 > 0.821, w < 1.1212, K < 2.0121 and 2s >= 4/3, so w(K - 2s) < 0.7611. For a^2 in [3/4, 1] we have H_0 >= 0.7, w < 1.2049, K < 1.7633 and 2s >= 3/2, so w(K - 2s) < 0.32. For a^2 >= 1 we have K < 1.577 and 2s >= 1.6, so lam < 0, which is excluded.
This proves (11), and so (10). QED

By (9) and (10), E >= lam pi. So (8) holds and g > 0. This proves Theorem 1. QED

## 5. Proof of Theorem 2

We use (2) again, with f(v) = E exp(iv(X - Y)).

For 0 < p <= 1 let A(p, v) be the continuous argument, near v = 0, of 1 - p + p exp(iv). Then A(p, v) = pv - cu(p) v^3/6 + O(v^5), uniformly in p, with cu(p) = p(1-p)(1-2p), the third cumulant of one trial. For the rates c, t, ..., t we have m = t + (c-t)/n, and near 0 the argument of f(v) is

  A(c, v) + (n-1) A(t, v) - n A(m, v).

By Taylor's formula in the first variable, n A(m, v) = n A(t, v) + (c-t) A_p(t, v) + O(v^3/n), where A_p is the derivative in p; the second derivative in p is O(v^3), because the term pv is linear. So the argument of f(v) is

  A(c, v) - A(t, v) - (c-t) A_p(t, v) + O(v^3/n) = -L v^3/6 + O(v^5) + O(v^3/n),

with

  (13) L = cu(c) - cu(t) - (c-t) cu'(t) = (c-t)^2 (2c + 4t - 3) > 0.

For one trial, |1 - p + p exp(iv)|^2 = 1 - 2p(1-p)(1 - cos v) <= exp(-2p(1-p)(1 - cos v)) and 1 - cos v >= 2v^2/pi^2 on [0, pi]. Applying this to the n - 1 trials with rate t gives |f(v)| <= exp(-dnv^2) on [0, pi] for n >= 2, with some d > 0 that depends on t only (0 < t < 1). For fixed v, |f(v/sqrt(n))| converges to exp(-t(1-t)v^2). For by the formula for one trial log |f(v/sqrt(n))|^2 is the sum of log(1 - 2p(1-p)(1 - cos(v/sqrt(n)))) over the 2n trials of X and of Y, each with its rate p. This is -(v^2/n) times the sum of p(1-p), up to O(v^4/n), and the sum of p(1-p) is 2nt(1-t) + O(1).

Choose v_0 > 0 such that the expansions hold on [0, v_0]. The part of (2) over [v_0, pi] is exponentially small in n. On [0, v_0], |Im f(v)| <= const * v^3 exp(-dnv^2). Substituting v = x/sqrt(n) and using dominated convergence,

  (14) n^(3/2) g -> -(L/(3 pi)) * integral over [0, infinity) of x^2 exp(-t(1-t)x^2) dx < 0.

So g < 0 for all large n. For the last statements, max t_i + 2m converges to c + 2t and m converges to t as n grows. If A > 3/2, choose 0 < t < c <= 1 with 3/2 < c + 2t < A. If B > 1/4, choose c = 1 and 1/4 < t < min(B, 1). QED

## 6. Small rates, and what follows from Kleiner's theorem

This section is not needed for Theorem 1. It shows how much of the conjecture follows quickly from known results.

**(D) Darroch's theorem** (J. N. Darroch, Ann. Math. Statist. 35 (1964) 1317-1321, Theorem 4, here in the form of formula (2.2) of W. Tang, F. Tang, arXiv:1908.10024). Let S be the number of successes in independent trials with any rates. If r <= E S < r + 1 for an integer r, then every mode of S is r or r + 1, and if E S = r, then r is the only mode. The probabilities P(S = j) are unimodal in j (Newton's inequalities, formula (4.2) there). So if E S <= r for an integer r, then P(S = r) >= P(S = r + 1).

**Lemma 10.** Let n >= 2, and let W be the number of successes in the trials 3, ..., n. Consider g as a function of t_1, ..., t_n while the law of Y stays that of Bin(n, m) with a fixed m. Then g = A + B(t_1 + t_2) + C t_1 t_2, where A, B, C depend only on m and t_3, ..., t_n, and

  (15) C = P(Y = W + 2) - P(Y = W).

*Proof.* Let h(x) = P(Y < x) - P(Y > x). Then g = E h(X), and h(x+1) - h(x) = P(Y = x) + P(Y = x+1). Given W, X is W, W + 1 or W + 2 with the probabilities (1-t_1)(1-t_2), t_1 + t_2 - 2 t_1 t_2 and t_1 t_2. So g has the stated form with C = E[h(W+2) - 2h(W+1) + h(W)], which is E[P(Y = W+2 | W) - P(Y = W | W)]. QED

*Proof of Proposition 3.* We may assume that the rates are not all equal; so n >= 2. Number them such that t_1 is the least and t_2 the greatest one. Put k = n - 1 and let F = Y + (n - 2 - W). This is the number of successes in 2k independent trials, n of them with rate m and the others with rates 1 - t_3, ..., 1 - t_n. As Y = W + 2 means F = k + 1 and Y = W means F = k - 1, (15) says C = P(F = k+1) - P(F = k-1). Also E F = nm + n - 2 - (nm - t_1 - t_2) = k - 1 + t_1 + t_2. Let H be a fair coin, 0 or 1 with probability 1/2 each, independent of F. Then

  (16) P(F + H = k+1) - P(F + H = k) = [P(F = k+1) - P(F = k-1)]/2 = C/2.

This is the identity printed by Kleiner. As t_1 <= m, the mean of F + H is k - 1/2 + t_1 + t_2 <= k - 1/2 + m + max t_i <= k. So (D) gives C <= 0.

Now replace t_1 and t_2 by their mean. The mean m of all rates stays the same and the greatest rate does not grow, so the hypothesis still holds. The product t_1 t_2 grows by (t_2 - t_1)^2/4, so g does not become larger. Repeat this with the least and the greatest rate as long as the rates are not all equal. Each step lowers sum_i (t_i - m)^2 by (t_2 - t_1)^2/2, which is at least the fraction 1/(2n) of it, because each |t_i - m| is at most t_2 - t_1. So either all rates become equal after finitely many steps, or they converge to m. By continuity, g at the start is at least its value at equal rates, which is 0. QED

**Kleiner's theorem.** I. Kleiner, "Why distance two is exceptional for Poisson-binomial point probabilities", arXiv:2610.10664v1 (7 October 2026), Theorem 1.1, determines for each r >= 0 the greatest number Delta_r such that every sum F of independent trials with P(F = r+2) > P(F = r) has E F > r + Delta_r. He gives Delta_r explicitly; it is above 1/2 for every r and equals 1/2 + 1/sqrt(2r) + O(1/r) for large r. With r = k - 1 = n - 2, the same argument as above gives: **if max t_i + m <= Delta_(n-2), then g >= 0.** So his theorem gives the conjecture for small rates, with a slightly weaker condition than Proposition 3. It does not mention sampling. For large n this condition is close to max t_i + m <= 1/2, while Theorem 1 allows every list of rates with m <= 1/4 and every list with max t_i <= 1/2.

A caution about the averaging step: it keeps the bound on max t_i + m, but not a bound on min t_i + max t_i. For the rates 0, 1/2, 1/2, 1/2 the sum min t_i + max t_i is 1/2 at the start and 3/4 after one step. And averaging alone does not prove Theorem 1: for six rates 1/5 and one rate 9/10, where max t_i + 2m = 3/2, one step makes g larger.

## 7. What is checked by program

`check_lemmas.py` recomputes the statements from the definitions. With fractions: Theorem 1 on random lists of rates, many of them exactly on the border max t_i + 2m = 3/2, and its second half; the two closed forms in (4); (6); the table and the two forms of b(T); the derivative in (12); (13), (15), (16), the averaging step and Proposition 3. With floating-point numbers: (1) and (2) against the definition of g; (3), (5), (7) and (9) against difference quotients and sums; Lemmas 5, 6 and 9 and inequality (11) on dense or random points; Lemmas 7 and 8, (8) and the monotone factor in Lemma 7 on lists of rates for which Phi reaches pi; the rounded constants in the proofs of Lemmas 6 and 9; the condition max t_i + m <= Delta_(n-2); and (14) for growing n. The error terms and the dominated convergence in section 5 are not checked by program. Nothing in the proof rests on a program: the constants and the table can be computed by hand.

`verify.py` computes the sign of g with integers for all rates on seven grids (2 to 8 rates) and confirms Theorem 1 there. It also re-checks examples with max t_i + 2m < 3/2 + 1/100 and g < 0.
