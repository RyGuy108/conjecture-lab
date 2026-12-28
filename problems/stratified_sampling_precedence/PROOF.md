# Proof: when stratified sampling beats simple random sampling

The source is P. J. Boland, H. Singh, B. Cukic, "The stochastic precedence ordering with applications in sampling and testing", J. Appl. Prob. 41 (2004) 73-82, Remark 3 on p. 80.

**Setting.** Let n >= 1 and let t_1, ..., t_n in [0, 1] be the success rates of n independent trials. (A stratum with n_i sampled items and rate theta_i gives n_i trials with the rate theta_i.) Let X be the number of successes, let m = (t_1 + ... + t_n)/n be the mean rate, and let Y be a binomial variable with n trials and rate m, independent of X. Put

  g = P(X > Y) - P(X < Y).

So g >= 0 says that stratified sampling finds more items than simple random sampling at least as often as it finds fewer. If some t_i lies strictly between 0 and 1, Theorem 2 of the source gives exactly one number theta_sp in (0, 1) such that, for Y' binomial with n trials and rate theta, P(X > Y') >= P(X < Y') holds if and only if theta <= theta_sp. So g >= 0 is the same as m <= theta_sp. Remark 3 conjectures m <= theta_sp "for small values of" the rates.

**Theorem 1.** If t_i <= 1 - m for all i, then g >= 0, with equality only if all t_i are equal. If t_i >= 1 - m for all i, then g <= 0, with equality only if all t_i are equal.

**Corollary.** If all rates are at most 1/2, then m <= theta_sp whenever theta_sp exists. The number 1/2 is the largest one with this property: for every c > 1/2 there are two rates in (1/2, c] with m > theta_sp.

*Proof of the corollary.* If all t_i <= 1/2, then m <= 1/2, so t_i <= 1/2 <= 1 - m. If c > 1/2, take two different rates in (1/2, c]. Then m > 1/2, so both rates are above 1/2 > 1 - m, and g < 0 by the second part of Theorem 1. QED

**Theorem 2.** Let 0 < t < c <= 1 and c + 2t > 3/2. Then g < 0 for the n rates c, t, t, ..., t, if n is large enough. Therefore the condition "max t_i + 2m <= A" does not imply g >= 0 for any A > 3/2, and the condition "m <= B" does not imply g >= 0 for any B > 1/4.

**Known only numerically.** In all cases computed (section 6), max t_i + 2m <= 3/2 was enough for g >= 0. This condition is weaker than the one in Theorem 1: if max t_i + m <= 1, then m <= max t_i gives m <= 1/2 and max t_i + 2m <= 3/2. By Theorem 2 the number 3/2 could not be larger. We have no proof that this condition is enough.

**Proposition 3 (small rates, a short proof).** If max t_i + m <= 1/2, for example if all rates are at most 1/4, then g >= 0.

Proposition 3 is contained in Theorem 1. It is stated separately because it already confirms the conjecture for small rates, and because its proof uses only a theorem of Darroch (1964) and an identity printed by I. Kleiner, arXiv:2610.10664 (October 2026), p. 2. Section 5 says what follows from Kleiner's own theorem. Theorem 1 adds the best constant.

## 1. Sums of independent trials

Let S be the number of successes in N independent trials with any rates, and p_j = P(S = j), with p_j = 0 for j < 0 and j > N. We use two known theorems and one consequence.

**(N) Newton's inequalities.** For 0 < j < N, p_j^2 >= (1 + 1/j)(1 + 1/(N - j)) p_(j-1) p_(j+1). They hold because the polynomial p_0 + p_1 z + ... + p_N z^N is a product of N factors of degree at most 1 with coefficients >= 0, so it has only real zeros; see formula (4.2) of W. Tang, F. Tang, arXiv:1908.10024. The set of j with p_j > 0 is an interval. So the sequence p_j is log-concave and unimodal.

**(D) Darroch's theorem** (J. N. Darroch, Ann. Math. Statist. 35 (1964) 1317-1321, Theorem 4, here in the form of formula (2.2) of arXiv:1908.10024). If r <= E S < r + 1 for an integer r, then every mode of S is r or r + 1, and if E S = r, then r is the only mode. As the sequence p_j is unimodal, this gives for every integer r:

  if E S >= r, then p_r >= p_(r-1); and if E S <= r, then p_r >= p_(r+1).

**(M) Lemma.** Let p_(k-1) > 0. As a function of one of the rates, with the others fixed, p_(k+1)/p_(k-1) does not decrease as long as p_(k-1) > 0. It increases strictly if w_(k-1) > 0 and w_k > 0, where w_j are the probabilities of the sum without this trial.

*Proof.* Let x be the rate. Then p_(k+1)/p_(k-1) = (x w_k + (1-x) w_(k+1)) / (x w_(k-2) + (1-x) w_(k-1)), and its derivative in x has the sign of w_k w_(k-1) - w_(k+1) w_(k-2). As w is log-concave without inner zeros, this is >= 0. If w_(k-1) and w_k are positive, multiply (N) for w_(k-1)^2 and for w_k^2 (where the inequality is empty, one of w_(k-2), w_(k+1) is 0). Both factors in (N) exceed 1, so w_k w_(k-1) > w_(k+1) w_(k-2). QED

## 2. The main lemma

Write Bin(N, x) for a binomial variable with N trials and rate x.

**Lemma 4.** Let k >= 1, M >= k, u >= 0 be integers with M + u <= 2k, and let 0 <= y <= c <= 1. Let S = Bin(M, c) + Bin(u, y), with independent summands, and E S >= k. Then P(S = k+1) >= P(S = k-1).

*Proof.* If c = 1, then S >= M >= k, so P(S = k-1) = 0 and there is nothing to show. Let c < 1. As E S >= k >= 1, c > 0. As M >= k and 0 < c < 1, the value k - 1 has positive probability, also for every smaller y >= 0 and every smaller c > 0.

*Step 1: we may assume E S = k.* If E S > k, lower y until the mean is k. If the mean is still above k at y = 0, then lower c until Mc = k. The condition y <= c is kept, and by (M) the ratio p_(k+1)/p_(k-1) does not grow. So it is enough to show that it is >= 1 at the end.

*Step 2: identities.* Now Mc + uy = k and 0 < c < 1. If u = 0, put y = 0. Let N = M + u = 2k - e with e >= 0. Since c < 1 and y <= c, the mean k is less than N, so N > k. Put

  a = c/(1-c), b = y/(1-y), w = ab, s = a + b, so 0 <= b <= a.

The generating function of S is a constant times F(z) = (1 + az)^M (1 + bz)^u, and (1 + az)(1 + bz) F'(z) = [Ma(1 + bz) + ub(1 + az)] F(z). Comparing the coefficients of z^j,

  (1) (j+1) p_(j+1) = (Ma + ub - sj) p_j + w(N + 1 - j) p_(j-1).

Let K = Ma + ub - sk. Multiplying Mc + uy = k by (1 + a)(1 + b) = 1 + s + w gives Ma + ub + Nw = k(1 + s + w), hence

  (2) K = k(1 - w) + ew.

Let R = p_k/p_(k-1). By (D), R >= 1. By (1) with j = k, (k+1) p_(k+1)/p_(k-1) = KR + w(k + 1 - e). By (2), k + 1 - w(k + 1 - e) = K + 1 - w. So the claim p_(k+1) >= p_(k-1) is equivalent to

  (3) K(R - 1) >= 1 - w.

*Case w >= 1 and K >= 0.* The left side of (3) is >= 0 and the right side is <= 0.

*Case w < 1.* By (2), K >= k(1 - w) > 0. So it is enough to show R >= 1 + 1/k. For the i-th trial, with rate x_i, let S_i be S without this trial. Counting successes and failures,

  k p_k = sum_i x_i P(S_i = k-1), (N - k + 1) p_(k-1) = sum_i (1 - x_i) P(S_i = k-1),

so

  (4) k[(N - k) p_k - (N - k + 1) p_(k-1)] = sum_i (N x_i - k) P(S_i = k-1).

If u = 0 the right side is 0, because N x_i = k for all i. Let u >= 1. The number P(S_i = k-1) has one value P_c for the M trials with rate c and one value P_y for the u trials with rate y. As the numbers N x_i - k have the sum 0, the right side of (4) is M(Nc - k)(P_c - P_y), and Nc >= k. Let W be S without one trial of each kind. Then P_c - P_y = (c - y)[P(W = k-1) - P(W = k-2)]. The condition w < 1 means cy < (1-c)(1-y), that is c + y < 1, so E W = k - c - y > k - 1, and (D) gives P_c >= P_y. So in both cases the right side of (4) is >= 0, and R >= 1 + 1/(N - k) >= 1 + 1/k, because N - k = k - e <= k.

*Case w > 1 and K < 0.* Here w > 0, so b > 0 and u >= 1. Put Z = -K > 0. By (2),

  (5) k(w - 1) = Z + ew.

Also K = a(M - k) - b(k - u) >= b(M - k) - b(k - u) = -eb, because M >= k and a >= b. So Z <= eb, and in particular e >= 1. In this case (3) says that

  R <= R* := 1 + (w - 1)/Z.

By (1) with j = k - 1, kR = K + s + w(N + 2 - k) p_(k-2)/p_(k-1). For k >= 2, (N) with j = k - 1 gives p_(k-2)/p_(k-1) <= (k-1)(N-k+1) / (k(N-k+2)R). For k = 1 we have p_(k-2) = 0. As N - k + 1 = k + 1 - e, in both cases Q(R) <= 0, where

  Q(r) = k r^2 - (K + s) r - w(k - 1)(k + 1 - e)/k.

Q is a convex quadratic function with Q(0) <= 0 (here k + 1 - e = N - k + 1 > 0). If R* < R, then Q(R*) <= 0 by convexity. So it is enough to show Q(R*) > 0. By (5), w(k - e) = k + Z, and (k-1)(k+1-e)/k = k - e + (e-1)/k. Inserting this and (5),

  (6) Z Q(R*) = [2ew - Z(s - 2)] + (w - 1)[1 + ew/Z - s] + Z(w - 1)(Z + w)/(Z + ew).

Write Z = leb with 0 < l <= 1. As s >= 2 sqrt(w) > 2, the first bracket is at least 2eab - eb(a + b - 2) = eb(a - b + 2) > 0. The last term is (w - 1) l b (le + a)/(l + a), which is at least (w - 1) l b, because e >= 1. As ew/Z = a/l, the last two terms together are at least

  (w - 1)[1 + a/l - a - b + lb] = (w - 1)[1 + (1 - l)(a/l - b)] > 0.

So Q(R*) > 0. The three cases cover everything, because w = 1 gives K = e >= 0 by (2). QED

**Lemma 5.** Let k >= 1 and 0 <= c <= 1, and let S = Bin(k+1, c) + T, where T is the number of successes in k - 1 further independent trials with rates x_1, ..., x_(k-1) in [0, c]. If E S >= k, then P(S = k+1) >= P(S = k-1). If in addition c < 1 and E S > k, the inequality is strict.

*Proof.* Fix c and the sum of the x_l. The difference D = P(S = k+1) - P(S = k-1) is a symmetric function of the x_l and has degree at most 1 in each of them. The vectors in [0, c]^(k-1) with the given sum form a compact set. Among the vectors of this set where D is least, take one whose sum of squares is least. Suppose that two of its entries, x_1 < x_2, both lie strictly between 0 and c. Along the line (x_1 + h, x_2 - h) we have D = const + C (x_1 + h)(x_2 - h), where C does not depend on h. This has a minimum at the inner point h = 0, so its derivative C(x_2 - x_1) vanishes and C = 0. So D stays the same when both entries are replaced by their mean, which makes the sum of squares smaller. This is a contradiction. So the entries strictly between 0 and c are all equal to one number y. If b entries equal c and u entries equal y, then S = Bin(k + 1 + b, c) + Bin(u, y) with k + 1 + b + u <= 2k, and Lemma 4 gives D >= 0 at this vector, hence at every vector of the set.

Let c < 1 and E S > k. Then c > 0. Go to the vector with least D as above. In Step 1 of the proof of Lemma 4 some rate is made strictly smaller. All rates stay below 1 and at least k + 1 of them equal c > 0, so without any one trial the values k - 1 and k still have positive probability. By (M) the ratio p_(k+1)/p_(k-1) becomes strictly smaller, and at the end it is >= 1. So D > 0. QED

## 3. Proof of Theorem 1

**Lemma 6.** Let n >= 2, and let W be the number of successes in the trials 3, ..., n. Consider g as a function of t_1, ..., t_n while the law of Y stays that of Bin(n, m) with a fixed m. Then g = A + B(t_1 + t_2) + C t_1 t_2, where A, B, C depend only on m and t_3, ..., t_n, and

  (7) C = P(Y = W + 2) - P(Y = W).

*Proof.* Let h(x) = P(Y < x) - P(Y > x). Then g = E h(X), and h(x+1) - h(x) = P(Y = x) + P(Y = x+1). Given W, X is W, W + 1 or W + 2 with the probabilities (1-t_1)(1-t_2), t_1 + t_2 - 2 t_1 t_2 and t_1 t_2. So g has the stated form with C = E[h(W+2) - 2h(W+1) + h(W)], which is E[P(Y = W+2 | W) - P(Y = W | W)]. QED

*Proof of Theorem 1.* The second part follows from the first one, applied to the rates 1 - t_i with mean 1 - m. This replaces X and Y by n - X and n - Y and changes the sign of g.

For the first part, if all t_i are equal, X and Y have the same law and g = 0. Now let the t_i be not all equal, and t_i <= 1 - m for all i. Then n >= 2, m > 0, and m < 1 because 1 - m >= max t_i > 0. Number the rates such that t_1 is the least and t_2 the greatest one. We show that C < 0 in Lemma 6. Put k = n - 1 and S = (n - Y) + W. This is the number of successes in n = k + 1 trials with rate c = 1 - m and n - 2 = k - 1 trials with rates t_3, ..., t_n <= c. As Y = W + 2 means S = k - 1, and Y = W means S = k + 1, (7) says C = P(S = k-1) - P(S = k+1). Moreover t_1 < m and t_2 <= 1 - m give t_1 + t_2 < 1, so

  E S = n(1 - m) + nm - t_1 - t_2 = n - (t_1 + t_2) > k.

As c < 1, Lemma 5 gives C < 0.

Now replace t_1 and t_2 by their mean. The mean m of all rates stays the same, the greatest rate does not grow, so the hypothesis still holds. The product t_1 t_2 grows by (t_2 - t_1)^2/4, so g becomes strictly smaller. Repeat this with the least and the greatest rate as long as the rates are not all equal. Each step lowers sum_i (t_i - m)^2 by (t_2 - t_1)^2/2, which is at least the fraction 1/(2n) of it, because each |t_i - m| is at most t_2 - t_1. So either all rates become equal after finitely many steps, or they converge to m. In both cases g decreases to its value at equal rates, which is 0, by continuity. As there was at least one step, g > 0 at the start. QED

## 4. Proof of Theorem 2

For every integer j, (1/pi) times the integral of sin(jv) cot(v/2) over [0, pi] is the sign of j. Let f(v) = E exp(iv(X - Y)). Taking expectations,

  (8) g = (1/pi) * integral over [0, pi] of Im f(v) cot(v/2) dv.

Here the integrand sin(jv) cot(v/2) is bounded for each of the finitely many values j of X - Y.

For 0 < p <= 1 let A(p, v) be the continuous argument, near v = 0, of 1 - p + p exp(iv). Then A(p, v) = pv - q(p) v^3/6 + O(v^5), uniformly in p, with q(p) = p(1-p)(1-2p), the third cumulant of one trial. For the rates c, t, ..., t we have m = t + (c-t)/n, and near 0 the argument of f(v) is

  A(c, v) + (n-1) A(t, v) - n A(m, v).

By Taylor's formula in the first variable, n A(m, v) = n A(t, v) + (c-t) A_p(t, v) + O(v^3/n), where A_p is the derivative in p; the second derivative in p is O(v^3), because the term pv is linear. So the argument of f(v) is

  A(c, v) - A(t, v) - (c-t) A_p(t, v) + O(v^3/n) = -L v^3/6 + O(v^5) + O(v^3/n),

with

  (9) L = q(c) - q(t) - (c-t) q'(t) = (c-t)^2 (2c + 4t - 3) > 0.

For one trial, |1 - p + p exp(iv)|^2 = 1 - 2p(1-p)(1 - cos v) <= exp(-2p(1-p)(1 - cos v)) and 1 - cos v >= 2v^2/pi^2 on [0, pi]. Applying this to the n - 1 trials with rate t gives |f(v)| <= exp(-dnv^2) on [0, pi] for n >= 2, with some d > 0 that depends on t only (0 < t < 1). For fixed v, |f(v/sqrt(n))| converges to exp(-t(1-t)v^2), because X - Y has variance 2nt(1-t) + O(1).

Choose v_0 > 0 such that the expansions hold on [0, v_0]. The part of (8) over [v_0, pi] is exponentially small in n. On [0, v_0], |Im f(v)| <= const * v^3 exp(-dnv^2). Substituting v = x/sqrt(n) and using dominated convergence,

  (10) n^(3/2) g -> -(L/(3 pi)) * integral over [0, infinity) of x^2 exp(-t(1-t)x^2) dx < 0.

So g < 0 for all large n. For the last statements, max t_i + 2m converges to c + 2t and m converges to t as n grows. If A > 3/2, choose 0 < t < c <= 1 with 3/2 < c + 2t < A. If B > 1/4, choose c = 1 and 1/4 < t < min(B, 1). QED

## 5. Small rates, and what follows from Kleiner's theorem

*Proof of Proposition 3.* We may assume that the rates are not all equal. Use the notation of the proof of Theorem 1, and let F = 2k - S be the number of failures in the 2k trials there. Then E F = k - 1 + t_1 + t_2 and C = P(F = k+1) - P(F = k-1). Let H be a fair coin, 0 or 1 with probability 1/2 each, independent of F. Then

  (11) P(F + H = k+1) - P(F + H = k) = [P(F = k+1) - P(F = k-1)]/2 = C/2.

This is the identity printed by Kleiner. If C > 0, then by (D) the mean of F + H is above k, so t_1 + t_2 > 1/2. But t_1 <= m and t_2 is the greatest rate, so t_1 + t_2 <= m + max t_i <= 1/2. So C <= 0, and replacing t_1 and t_2 by their mean does not make g larger. The condition max t_i + m <= 1/2 is kept, and the steps converge to equal rates as before. So g >= 0. QED

**Kleiner's theorem.** I. Kleiner, "Why distance two is exceptional for Poisson-binomial point probabilities", arXiv:2610.10664v1 (7 October 2026), Theorem 1.1, determines for each r >= 0 the least number Delta_r such that every sum F of independent trials with P(F = r+2) > P(F = r) has E F > r + Delta_r. He gives Delta_r explicitly; it is above 1/2 for every r and equals 1/2 + 1/sqrt(2r) + O(1/r) for large r. With r = k - 1 = n - 2, the same argument as above gives: **if max t_i + m <= Delta_(n-2), then g >= 0.** So his theorem gives the conjecture for small rates, with a slightly weaker condition than Proposition 3. It does not mention sampling. It does not give the constant 1/2 of the corollary, which needs t_1 + t_2 up to 1. For k >= 2 there are sums F of at most 2k trials with P(F = k+1) > P(F = k-1) and k - 1 + Delta_(k-1) < E F < k; Lemma 5 excludes this for the sums in the proof of Theorem 1, because k + 1 of the trials of S share the greatest rate c.

A caution about the averaging step: it keeps the bound on max t_i + m, but not a bound on min t_i + max t_i. For the rates 0, 1/2, 1/2, 1/2 the first sum is 1/2 at the start and 3/4 after one step. So a bound min t_i + max t_i <= 1/2 would not be enough for this argument.

## 6. What is checked by program

`check_lemmas.py` recomputes, from the definitions and with fractions: (N), (D) and (M); every identity and inequality of the proof of Lemma 4 on cases of all three kinds; Lemma 5; formula (7); the averaging step and Theorem 1; (9), (11), Proposition 3 and the condition max t_i + m <= Delta_(n-2). With floating-point numbers it compares (8) with the definition of g, and (10) for growing n. The error terms and the dominated convergence in section 4 are not checked by program.

`verify.py` computes the sign of g with integers for all rates on seven grids (2 to 8 rates). There Theorem 1 holds, and so does the condition max t_i + 2m <= 3/2, which we cannot prove. It also re-checks examples with max t_i + 2m < 3/2 + 1/100 and g < 0.
