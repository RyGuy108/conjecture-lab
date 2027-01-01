# Proof: the Brownian version, with both ends of the convex order

Here the fortunes move as Brownian motions, and the player who decides may let several pairs play at once, each with a part of the time. The two rules "closest pair" and "two largest fortunes" again give the two ends of the convex order. Two results of this folder are used:

- PROOF_CONVEX.md, Theorem 1 (a closest pair makes T smallest in the convex order) and Corollary 6 there (how often each difference is played). Corollary 6 uses Theorem 2 of PROOF.md.
- PROOF_TOP_PAIR.md, Theorems 1 and 2 (the two largest fortunes make T largest, and the law of T).

Everything else is written out here. C(n, k) is a binomial coefficient in this file. It is not the cosh of the other two files.

## 1. Setting and theorem

K >= 2 and N > 0 (a real number). D is the set of all x = (x_1, ..., x_K) with x_i >= 0 and sum N. A player is *alive* at x if x_i > 0; x is a *vertex* if only one player is alive. For a pair p = {i, j} let d_p = e_i - e_j (either sign), and let A_p be the matrix d_p d_p^T. It has the entries 1 at (i, i) and (j, j), and -1 at (i, j) and (j, i).

**Controls.** A *control* from x is a filtered probability space (with the usual conditions) that carries a continuous martingale X with values in D and X_0 = x, and progressively measurable weights w_p >= 0, one for each pair, such that

- the matrix of brackets of X is <X>_s = int_0^s sum_p w_p(r) A_p dr,
- before the time T, sum_p w_p = 1, and w_p(s) = 0 if a player of p is dead at time s; from T on all w_p are 0,

where T is the first time at which X is a vertex. This contains every solution of dX = sum_p sqrt(w_p) d_p dW_p with independent Brownian motions W_p, which is the natural continuous game: in the time ds the pair p plays for w_p ds. Conversely every control is such a solution after an enlargement of the probability space, by the theorem on the representation of continuous martingales; this is not used.

A player who is dead stays dead, because X_i is a martingale that is >= 0. The trace of A_p is 2, so |X_s|^2 - 2s is a martingale up to T. So E min(T, s) <= (N^2 - |x|^2)/2 for every s, T is finite almost surely, and, as |X|^2 is bounded,

    E T = (N^2 - |x|^2)/2    for every control from x.                                                         (1)

The same holds from any time on, given the past. So the chance that T is larger than s + N^2, given the past up to s, is at most 1/2 by Markov's inequality, P(T > nN^2) <= 2^(-n), and T has moments of all orders.

**The two laws.** For lambda >= 0 let u = sqrt(lambda/2) and l(a) = u tanh(ua), so l'(a) = u^2/cosh(ua)^2 and l(0) = 0, l'(0) = lambda/2. Sort x so that x_1 >= ... >= x_K.

For M >= 0 let

    C_M(x) = max ( N^2 - sum_i y_i^2 - 2M sum_i (i - 1) y_i )    over all real y_1 >= ... >= y_K >= 0 with sum N that majorize x.

For x_1 < s <= N let m(s) be the number m >= 0 with sum_{i >= 2} (x_i - m)^+ = s - x_1. Define mu_x and nu_x by their Laplace transforms:

    mu_x:   E e^(-lambda T) = exp( - (lambda/2) C_0(x) - int_0^N C_M(x) l''(M) dM ),                             (2)
    nu_x:   E e^(-lambda T) = exp( - 2 int_{x_1}^N l(s - m(s)) ds ).                                              (3)

**Theorem 1.** For every x in D that is not a vertex, mu_x and nu_x are laws of positive random variables with the mean (1). For every control from x and every convex function phi on (0, infinity)

    E_(mu_x) phi <= E phi(T) <= E_(nu_x) phi .

(The means exist in (-infinity, +infinity], because phi is at least a linear function.) Both laws are attained: for each of them there is a control from x for which T has this law.

**Theorem 2.** For equal fortunes x = (N/K, ..., N/K)

    mu_x:   E e^(-lambda T) = product over k = 2, ..., K of ( 1/cosh(u N/C(k, 2)) )^C(k, 2),
    nu_x:   E e^(-lambda T) = ( 1/cosh(u N) )^(2 - 2/K).

*It is enough to compare E min(T, t).* Suppose that T and T' are positive, have the same finite mean, and E min(T, t) >= E min(T', t) for all t >= 0. Then E (T - t)^+ <= E (T' - t)^+. Let phi be convex on (0, infinity). For 0 < eps < 1 let phi_eps be equal to phi on [eps, infinity), and on (0, eps) the linear function that touches phi at eps. Then phi_eps(T) = a + bT + int (T - s)^+ dm(s) with a measure m >= 0, so E phi_eps(T) <= E phi_eps(T'). As eps goes to 0, phi_eps increases to phi, and all phi_eps lie above one linear function. So E phi(T) <= E phi(T') by monotone convergence. QED

## 2. The laws as limits of the game with units

Let delta > 0 go to 0 (through any sequence), and let x^delta be states of the game with units, N_delta units in all, such that delta x^delta -> x, and so delta N_delta -> N. Such states exist for every x in D. T_cl and T_top are the times of the game that starts at x^delta, under the rules "closest pair" and "two largest fortunes".

**Proposition 3.** delta^2 T_cl converges in law to mu_x, and delta^2 T_top to nu_x, and all moments converge. In particular (2) and (3) are the Laplace transforms of probability laws on [0, infinity). They depend continuously on x in D.

*Proof.* Let lambda > 0, z = exp(-lambda delta^2), and let theta > 0 be the number with cosh(2 theta) = 1/z. So theta = delta (u + o(1)). Let L(a) = log cosh a and, for every integer h >= -2,

    a_h = L(theta (h + 2)) - L(theta h).        So a_(-1) = 0 and a_(-2) = -a_0, and a_0 = -log z = lambda delta^2.

For h >= 0, a_h = -log r_h in the notation of the other two files. L' = tanh, and all higher derivatives of L are bounded.

*The two largest fortunes.* By Theorem 2 and section 2 of PROOF_TOP_PAIR.md, -log E z^(T_top) is the sum of a_(h(s)) over s = 0, 1, ..., N_delta - x^delta_1 - 1, where h(s) = x^delta_1 + s - m_s, and m_0 >= m_1 >= ... are the heights of the units of the others. By Taylor's formula a_h = 2 theta tanh(theta h) + O(theta^2), uniformly in h. There are at most N_delta = O(1/delta) terms. So the sum is sum_s 2 theta tanh(theta h(s)) + O(delta).

Let q(m) = sum_{i >= 2} (x^delta_i - m)^+ for real m >= 0. For an integer m this is the number of units of height > m. So q(m_s) <= s < q(m_s - 1), where m_s >= 1, and the real number m >= 0 with q(m) = s (the least one, if s = 0) lies in (m_s - 1, m_s]. Multiply all fortunes and levels by delta. The functions q then converge uniformly to sum_{i >= 2} (x_i - m)^+. Where they are positive, all these functions fall with a slope <= -1. So their inverse functions converge uniformly, too, and delta m_s is m(s delta + x_1) up to a uniform error that goes to 0. So the sum is a Riemann sum of 2 int u tanh(u (s - m(s))) ds, the exponent in (3).

*The closest pair.* By PROOF_CONVEX.md, Theorem 2 and Corollary 6, -log E z^(T_cl) = sum_{h >= 0} n_h a_h with n_h = (C_h - 2 C_(h+1) + C_(h+2))/2, where C_M is the maximum of N_delta^2 - sum y_i^2 - 2M sum (i - 1) y_i over the *integer* vectors y_1 >= ... >= y_K >= 0 with sum N_delta that majorize x^delta. Here C_M >= 0, as y = (N_delta, 0, ..., 0) may be used, and C_M = 0 for M >= N_delta, because N_delta^2 - sum y_i^2 is twice the sum of y_i y_j over i < j, and so at most 2 N_delta sum_j (j - 1) y_j. (For M = 0 the maximum is taken at y = x^delta.) Two summations by parts, with a_(-1) = 0 and a_(-2) = -a_0, give

    sum_{h >= 0} n_h a_h = C_0 a_0/2 + (1/2) sum_{h >= 0} C_h (a_h - 2 a_(h-1) + a_(h-2)).                            (4)

Indeed the coefficient of C_h on the left is (a_h - 2 a_(h-1) + a_(h-2))/2 for h >= 2, it is (a_1 - 2 a_0)/2 for h = 1 and a_0/2 for h = 0; on the right the term h = 0 of the sum is 0. By Taylor's formula

    a_h - 2 a_(h-1) + a_(h-2) = 2 theta^3 L'''(theta h) + O(theta^4),    uniformly in h.

As 0 <= C_h <= N_delta^2 = O(delta^(-2)) and only O(1/delta) of the C_h are not 0, the errors add up to O(delta). The integer maximum C_M and the maximum over real y differ by at most 2K N_delta + K^2 = O(1/delta): if y is a real maximizer, replace y_i by its integer part for i >= 2 and give the rest to y_1. The entries are still in decreasing order, the partial sums are at least those of y, sum (i - 1) y_i has not grown, and only y_1 has grown, by less than K. The real maximum is homogeneous: delta^2 C_h for x^delta is C_(delta h)(delta x^delta). By Lemma 4 below it converges to C_M(x) if delta h -> M, uniformly for bounded M. As theta^3/delta^3 -> u^3, the sum in (4) converges to int_0^N C_M(x) u^3 L'''(uM) dM, and u^3 L'''(uM) = l''(M). The first term of (4) converges to (lambda/2) C_0(x).

*End of the proof.* So the Laplace transforms converge for every lambda > 0 to the functions in (2) and (3). These are continuous in lambda >= 0 and equal to 1 for lambda = 0. By the continuity theorem for Laplace transforms they belong to probability laws on [0, infinity), and we have convergence in law. In the game with units E T <= N_delta^2/2 from every state, so P(T > n N_delta^2) <= 2^(-n) as in section 1. So delta^2 T has exponential moments that are bounded uniformly, and all moments converge. The exponents are continuous in x: for (2) by Lemma 4, for (3) as the functions q above depend continuously on x. QED

**Lemma 4.** C_M(x) is continuous in (M, N, x) for M >= 0, N >= 0 and x with sum N.

*Proof.* Let x and x' be sorted, with totals N and N', and let their partial sums differ by at most eps. Let y be a vector that may be used for x, with partial sums Y_0 = 0, Y_1, ..., Y_K = N. Put Y'_0 = 0 and Y'_k = min(Y_k + eps, N') for k >= 1. The sequence Y_k + eps [k >= 1] is concave in k, and so is N' [k >= 1], so Y' is concave as a minimum of the two. It does not decrease, Y'_K = N', and Y'_k is at least the partial sum of x'. So the steps y' of Y' may be used for x'. Also |Y'_k - Y_k| <= eps, since Y'_k >= min(Y_k, N') >= Y_k - eps. So y' is near y, and the function that is maximized has nearly the same value, uniformly for bounded M and N. The same holds with x and x' exchanged. QED

**The functions F and G.** For t >= 0 and x in D let F(t, x) be the mean of min(T, t) under mu_x, and G(t, x) the mean under nu_x. By Proposition 3 they are continuous on [0, infinity) x D, 0 <= F <= t, F(0, x) = 0, and F(t, x) = 0 at a vertex (there both exponents are 0). If delta x^delta -> x and delta^2 n_delta -> t with integers n_delta, then

    delta^2 E min(T_cl, n_delta) -> F(t, x),    delta^2 E min(T_top, n_delta) -> G(t, x).                           (5)

This *convergence along every sequence* is what is used below. States with players at 0 are included. A player with a zero fortune plays no part in the game with units; and (2) and (3) do not change if a player with fortune 0 is left out. For (3) this is clear. For (2), if x_K = 0 then every y that majorizes x has y_K = 0.

## 3. One pair for a short time

**Lemma 5.** Let p = {i, j} be a pair of alive players of x, 0 < r <= min(x_i, x_j) and 0 < a <= t. Let B be a Brownian motion and rho the smaller one of a and the first time at which |B| = r. Then

    F(t, x) >= E[ F(t - rho, x + d_p B_rho) + rho ],    G(t, x) <= E[ G(t - rho, x + d_p B_rho) + rho ].               (6)

*Proof.* Take states x^delta as in section 2, and integers n_delta with delta^2 n_delta -> t. In the game with units use this strategy: p plays for the first a_delta rounds, a_delta = the integer part of a/delta^2 (or n_delta if this is smaller), but only until its first fortune has changed by r_delta units, r_delta = the integer part of r/delta, or one of the two is at 0; from then on a closest pair plays. Let R be the number of rounds in which p plays in this way. By Theorem 1 of PROOF_CONVEX.md

    E min(T_cl, n_delta) >= E [ R + f(n_delta - R, state after R rounds) ],

where f(n, y) is the mean of min(T_cl, n) from the state y. During the first part, delta times the change of the fortune of i is a simple random walk with steps delta, at the times delta^2, 2 delta^2, .... By Donsker's theorem it converges in law to B. The first time at which a path reaches r or -r is a continuous function of the path at almost every Brownian path, because B goes beyond the level immediately after reaching it. (The levels of the walk differ from r by an amount that goes to 0, also if r = x_i and player i is ruined at the end.) So delta^2 R and delta times the state after R rounds converge in law, together, to rho and x + d_p B_rho. By Skorokhod's theorem suppose that they converge almost surely; (5) holds along every sequence of states and times that converges, so it may be used for almost every outcome. Multiply by delta^2 and use (5) and the bound 0 <= delta^2 f(n, .) <= delta^2 n. This gives the first inequality. For G use the rule of the two largest fortunes and Theorem 1 of PROOF_TOP_PAIR.md, with the other inequality. QED

## 4. Every control

**Proposition 6.** For every control from x and every t >= 0, F(t, x) >= E min(T, t) >= G(t, x).

*Proof.* We show the first inequality. The second is the same with G and with all inequalities turned round.

*Step 1: an inequality for smooth functions near F.* Let A be a set of k >= 2 players, and let D_A be the set of the x in D with x_i > 0 for the i in A and x_i = 0 for all others. This is an open set in a space of k - 1 dimensions. Let 0 < eps < eta/2, and let F_eps be the convolution of F, on (0, infinity) x D_A, with a smooth probability density on R x R^(k-1) whose support is so small that t and every coordinate x_i change by less than eps. F_eps is defined and smooth on the set where t > eta/2 and x_i > eta/2 for all i in A. There, for every pair p in A,

    - dF_eps/dt + (1/2) d_p^2 F_eps + 1 <= 0,                                                                 (7)

where d_p^2 is the second derivative in the direction d_p. Indeed for small r and a the time rho in (6) is the same for all (t, x) near a given point, and (6) is kept by averaging over (t, x). So F_eps(t, x) >= E[F_eps(t - rho, x + d_p B_rho) + rho]. By Ito's formula the right side is F_eps(t, x) + E int_0^rho (-dF_eps/dt + (1/2) d_p^2 F_eps + 1)(t - s, x + d_p B_s) ds. Divide by E rho and let r and a go to 0.

*Step 2: between two deaths.* Let X be a control, and let sigma be a stopping time <= min(T, t), for example 0 or the time of a death. Let A be the set of the players alive at time sigma (it may depend on chance; there are finitely many possible sets, and the argument holds on the event that A is a given one), and sigma' the smaller one of t and the first time after sigma at which a player of A dies. We show

    E [ F(t - sigma', X_(sigma')) + sigma' ] <= E [ F(t - sigma, X_sigma) + sigma ].                                (8)

Let eta > 0, and let E_eta be the event that t - sigma > eta and X_i > eta at time sigma for all i in A. On E_eta let sigma_eta be the first time s after sigma at which t - s <= eta or X_i(s) <= eta for some i in A; outside E_eta let sigma_eta = sigma. Between sigma and sigma_eta the brackets of X are given by weights w_p on the pairs in A with sum 1. So by Ito's formula, F_eps(t - s, X_s) + s is a martingale plus the integral of

    - dF_eps/dt + (1/2) sum_p w_p d_p^2 F_eps + 1 = sum_p w_p ( - dF_eps/dt + (1/2) d_p^2 F_eps + 1 ) <= 0,

by (7). The martingale part is a true martingale, as the gradient of F_eps is bounded on the compact set where the process moves, and the weights are at most 1. So E [F_eps(t - sigma_eta, X) + sigma_eta ; E_eta] <= E [F_eps(t - sigma, X_sigma) + sigma ; E_eta]. Let eps go to 0: F is continuous, so F_eps converges to F uniformly on compact sets. So (8) holds with sigma_eta in place of sigma'. Let eta go to 0: then sigma_eta increases to sigma', as X is continuous and the players in A are alive until sigma'. (If sigma = t or sigma = T, both sides of (8) are the same: for sigma = T there is only one player in A, and we put sigma' = sigma.) As F is continuous and bounded by t on [0, t] x D, (8) follows.

*Step 3: from death to death.* Let sigma_0 = 0, and let sigma_(n+1) come from sigma_n as sigma' from sigma. At each step at least one player dies, or t or T is reached. So sigma_(K-1) = min(T, t). Adding up (8),

    F(t, x) >= E [ F(t - min(T, t), X at the time min(T, t)) + min(T, t) ] = E min(T, t),

because F is 0 at a vertex and F(0, .) = 0. QED

## 5. Both laws are attained

**Proposition 7.** For every x in D that is not a vertex there are a control from x for which T has the law mu_x, and one for which T has the law nu_x.

*Proof.* We take the closest pair; the other rule is treated in the same way. Let x^delta be states as in section 2, and let the closest pair play. Let X^delta(s) be delta times the state after s/delta^2 rounds, if this is an integer, and linear in between; after the end the state stays as it is. Let T_delta = delta^2 T_cl. For each round the two results have the change +d_p or -d_p with probability 1/2 each. So at the times that are multiples of delta^2, X^delta is a martingale, and so is X^delta (X^delta)^T - V^delta, where

    V^delta(s) = delta^2 times the sum of A_p over the pairs p that have played up to the time s

(again linear in between). The fourth moment of X^delta(s) - X^delta(r) is at most a constant times (s - r)^2 for such times r < s, by the inequality of Burkholder, Davis and Gundy. Between two neighbouring times of this kind X^delta is linear with |X^delta(s) - X^delta(r)| = 2^(1/2) |s - r|/delta, and (s - r)^4/delta^4 <= (s - r)^2; so the bound holds, with another constant, for all r < s. V^delta has slopes in the convex hull of the A_p, or 0. So the pairs (X^delta, V^delta) are tight in the space of continuous functions, and by Proposition 3 the T_delta are tight, too. Take a sequence along which (X^delta, V^delta, T_delta) converges in law to some (X, V, L), and by Skorokhod's theorem suppose that the convergence holds almost surely. L has the law mu_x.

*X is a control.* X has values in D and X_0 = x. Let the filtration be generated by X and V (made complete and continuous from the right). For r < s and a bounded continuous function g of the paths of X and V up to r, the equations E (X^delta(s) - X^delta(r)) g = o(1) and the same for X^delta (X^delta)^T - V^delta pass to the limit, as everything is bounded. So X and X X^T - V are martingales, first for the filtration generated by X and V, and then also for the one made continuous from the right, because they are continuous and bounded for bounded s (apply the property from r + 1/j on and let j tend to infinity). V is continuous with bounded variation, and <X> = V. The trace of V^delta(s) is 2 min(s, T_delta). So the trace of V(s) is 2 min(s, L). Hence min(s, L) can be read off from V up to s, and L is a stopping time. For r < s <= L, V(s) - V(r) is s - r times a member of the convex hull of the A_p, and after L V is constant. So V has a derivative at almost every s, which is sum_p w_p(s) A_p with weights >= 0; their sum is 1 before L and 0 after L. The weights are determined by V, since the entry (i, j) of the sum is -w_p for p = {i, j}, and they are progressively measurable.

*L = T.* T_delta -> L and X^delta(T_delta) is a vertex, so X_L is a vertex (of the limit D). So T <= L for the first time T at which X is a vertex. At the time T one coordinate of the martingale X has its largest possible value N, so it stays there, and X is constant from T on. So V = <X> is constant from T on, and so is its trace 2 min(s, L). So L <= T.

*Dead players.* X_i is a martingale >= 0, so it stays at 0 after it has reached 0. Then its bracket is constant, so the sum of the w_p over the pairs p that contain i is 0 at almost every later time. On the exceptional set of times of measure 0, as far as they are before T, we put the weight 1 on one pair of players who are alive, and 0 on the others; V does not change. So X is a control, and its T is L. QED

**Proof of Theorem 1.** Let x not be a vertex. By Proposition 3 the means of mu_x and nu_x are the limits of delta^2 (N_delta^2 - sum (x^delta_i)^2)/2, so they are (1). By Proposition 7 they are laws of T for some control; T > 0, as X is continuous and does not start at a vertex. Proposition 6 says E_(mu_x) min(T, t) >= E min(T, t) >= E_(nu_x) min(T, t) for every control and all t. With the remark at the end of section 1 this is Theorem 1. QED

## 6. Equal fortunes: proof of Theorem 2

*nu.* Here x_1 = N/K, and (K - 1)(N/K - m) = s - N/K gives m(s) = (N - s)/(K - 1). So s - m(s) = (Ks - N)/(K - 1), which goes from 0 to N as s goes from N/K to N. So the exponent is 2 ((K - 1)/K) int_0^N u tanh(ua) da = (2 - 2/K) log cosh(uN).

*mu.* Every y with y_1 >= ... >= y_K >= 0 and sum N majorizes x. So C_M is the maximum of a strictly concave function over all these y. Let g_k = N/C(k, 2) for 2 <= k <= K, and g_(K+1) = 0. The maximizer is

    y_i = (b - M(i - 1))^+    with the number b for which the sum is N,

because the derivative -2 y_i - 2M(i - 1) is the same number -2b for all i with y_i > 0, and is at most -2b for the others; and this y decreases in i. It has exactly k positive entries if M(k - 1) < b <= Mk (without the upper bound for k = K), and then b = (N + M C(k, 2))/k. So for 2 <= k <= K this is the case for g_(k+1) <= M < g_k, and k = 1 belongs to M >= g_2 = N. With y_i = b - M(i - 1),

    N^2 - sum y_i^2 - 2M sum (i - 1) y_i = N^2 - sum (y_i + M(i - 1))^2 + M^2 sum (i - 1)^2,   so
    C_M = N^2 - (N + M C(k, 2))^2/k + M^2 k(k - 1)(2k - 1)/6       for g_(k+1) <= M <= g_k,                         (9)
    C_M'' = - 2 C(k, 2)^2/k + k(k - 1)(2k - 1)/3 = (k + 1)k(k - 1)/6 = C(k + 1, 3)      inside this interval.

C_M is a maximum of linear functions of M, and its maximizer is unique and depends continuously on M. So its derivative is -2 sum (i - 1) y_i, and this is continuous. At M = N we have y = (N, 0, ..., 0), so C_N = C_N' = 0. Integrate by parts twice and use l(0) = 0 and l'(0) = lambda/2:

    int_0^N C_M l''(M) dM = - C_0 lambda/2 + int_0^N C_M'' l(M) dM.

So the exponent in (2) is

    int_0^N C_M'' l(M) dM = sum_{k=2}^{K} C(k + 1, 3) [ log cosh(u g_k) - log cosh(u g_(k+1)) ] = sum_{k=2}^{K} C(k, 2) log cosh(u g_k),

as C(k + 1, 3) - C(k, 3) = C(k, 2). QED

## 7. Remarks

- For K = 2 both laws are the law of the exit time of one Brownian motion, as there is only one control: both exponents are log cosh(uN) - log cosh(u(x_1 - x_2)).
- For equal fortunes the common mean is (1 - 1/K) N^2/2, and the variances are (N^4/24) sum_{k=2}^{K} C(k, 2)^(-3) under mu and (N^4/12)(1 - 1/K) under nu. This follows from log cosh a = a^2/2 - a^4/12 + ....
- As K goes to infinity, the two laws converge to those with the transforms product over k >= 2 of (1/cosh(u N/C(k, 2)))^C(k, 2) and 1/cosh(uN)^2. The second one is the law of the sum of two independent copies of the time T of two players with N/2 each. For finite K these limit laws are no bounds for T, since their mean is N^2/2 and not (1 - 1/K) N^2/2.

## 8. What the programs check

`check_brownian.py` tests the finite statements and the formulas, partly in floating point: the identity (4) exactly, for all states of the game with at most 12 units; the bound for the difference of the integer and the real maximum; the two error terms of section 2; the limits in Proposition 3 for five starts, unequal ones included, against games with up to about 1,440 units, with the law of T from the products; (2) and (3) for K = 2; (9) and Theorem 2; the variances. It also tests what Lemma 5 says about the Laplace transforms H of mu_x and nu_x, namely that (1/2) d_p^2 H - lambda H is >= 0 for mu and <= 0 for nu, by second differences at random points for three and four players. **Not checked by program:** the arguments with limits and with general controls, that is Lemma 5, Propositions 6 and 7 and the remark at the end of section 1. They rest on the text.
