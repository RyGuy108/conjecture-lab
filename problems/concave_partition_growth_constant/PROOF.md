# Proof: ln pc(n) ~ (9 zeta(3)/pi^2)^(1/3) n^(1/3) (ln n)^(2/3)

The question is the growth of pc(n), the number of concave partitions of n, from J. Snellman and M. Paulsen, "Enumeration of concave integer partitions", J. Integer Seq. 7 (2004), Article 04.1.3, p. 9: "We also conjecture that log pc(n) grows as n1/3, i.e. approximately as fast as super-concave partitions."

**Earlier work.** The order of growth is not ours. GitHub richcfno1/formal-math-studies, `studies/concave-partition-growth` (literature check dated 2026-12-20, Lean-checked), proves 2^(-41) n L^2 <= (ln pc(n))^3 <= 19^3 n L^2 for n >= 16, L = 1 + ln n, so ln pc(n) has order n^(1/3) (ln n)^(2/3) and the conjecture fails in its "grows as n^(1/3)" reading. Its technical note says: "The estimates leave open whether G^3/(nL^2) tends to a constant." The theorem below gives that constant. The description of concave partitions by chains of primitive vectors (Lemma 1) is, according to the same note, the block decomposition of V. Crispin Quiñonez, "Integrally Closed Monomial Ideals and Powers of Ideals", Research Reports in Mathematics 7 (2002), Stockholm University, Theorem 3.8 (not opened here; quoted from richcfno1). We prove it again so that the colength formula is stated in the form used below.

**Theorem.** ln pc(n) = (C* + o(1)) n^(1/3) (ln n)^(2/3) as n -> infinity, where C* = (9 zeta(3)/pi^2)^(1/3) = 1.03107...

## Notation

- lambda(z) = -ln(1 - e^(-z)) for z > 0. It is positive, decreasing and convex, with integral over (0, infinity) of lambda(z) dz = zeta(2) and of z lambda(z) dz = zeta(3); also lambda(z) <= e^(-z)/(1 - e^(-z)).
- A *vector* is a pair a = (u, v) of integers with u, v >= 1 and gcd(u, v) = 1; its slope is r = v/u.
- kappa = 3 zeta(3)/pi^2 = 0.36538..., so C* = (3 kappa)^(1/3) and 2 kappa = 6 zeta(3)/pi^2.
- N(n) = pc(0) + pc(1) + ... + pc(n), the number of concave partitions of size at most n.
- phi is Euler's function, omega(m) the number of distinct prime factors of m, and D(x) = sum over P <= x of 2^omega(P).

## 1. Concave partitions as chains

For a partition lambda = (lambda_1 >= lambda_2 >= ...), F(lambda) = {(x, y) in N^2 : x < lambda_(y+1)} and I(lambda) = N^2 \ F(lambda). The partition is concave if the monomial ideal I(lambda) is integrally closed (Definition 1 of the source). By the theorem the source quotes on p. 3 (the integral closure of a monomial ideal consists of the lattice points of the convex hull of its exponent set), this holds exactly when conv(I(lambda)) contains no point of F(lambda).

**Lemma 1 (chains).** Concave partitions of n correspond one to one to finite multisets k = (k_a) of vectors with n(k) = n, where, listing the edges e (each vector a repeated k_a times) by increasing slope and putting h_e = sum of v_(e') over the edges e' listed before e,

    n(k) = sum over e of [ u_e h_e + (u_e v_e + u_e + v_e - 1)/2 ].     (1)

*Proof.* Let lambda be any partition with W = lambda_1 and H parts. The set conv(I(lambda)) is the region on or above a convex lattice chain C from (0, H) to (W, 0) (its lower boundary), together with the quadrant beyond. The vertices of C are minimal generators of I(lambda), hence lattice points, and its edges are vectors (u, -v) times positive integers. A lattice point of N^2 is outside conv(I(lambda)) exactly when it lies strictly below C; such points are not in I(lambda), so they lie in F(lambda). Hence lambda is concave if and only if F(lambda) is exactly the set of lattice points of N^2 strictly below C.

Conversely, let C be any convex chain from (0, H) to (W, 0) with lattice vertices and edges (u, -v), u, v >= 1 (H = W = 0 for the empty chain). Let I be the set of lattice points of N^2 on or above C. It contains the vertices, it is closed under adding N^2, and conv(I) is the region above C; so conv(I) contains no lattice point outside I, I is integrally closed, and N^2 \ I is the Ferrers set of a concave partition whose chain is C. Different chains give different sets I. A chain is the same thing as the multiset of the primitive directions of its edges, each counted as often as the edge contains it.

It remains to count the lattice points strictly below C. Take the edges in order of decreasing slope from (0, H). The edge e = (u, -v) starts at height h_e + v and covers the columns x_0, ..., x_0 + u - 1; at column x_0 + j the chain has height h_e + v(u - j)/u, and a column of real height t > 0 holds exactly ceil(t) lattice points (x, y) with 0 <= y < t. So the edge contributes u h_e + sum over i = 1..u of ceil(v i/u). For gcd(u, v) = 1 and 1 <= i < u the number v i/u is not an integer, so

    sum_{i=1}^{u} ceil(v i/u) = v + sum_{i=1}^{u-1} (floor(v i/u) + 1) = v + (u - 1)(v - 1)/2 + (u - 1) = (u v + u + v - 1)/2,     (2)

using sum_{i=1}^{u-1} floor(v i/u) = (u - 1)(v - 1)/2. Columns from W on hold no points. QED

**Lemma 1' (area identity).** For a chain C put X_C(s) = sum of u_e over the edges e with r_e > s (s >= 0). Then

    area under C = (1/2) integral_0^infinity X_C(s)^2 ds,      n(C) = (1/2) integral_0^infinity X_C(s)^2 ds + sum over e of (u_e + v_e - 1)/2.     (3)

*Proof.* (1/2) integral X_C^2 = (1/2) sum over ordered pairs of edges (e, e') of u_e u_(e') min(r_e, r_(e')). The diagonal terms give u_e^2 r_e/2 = u_e v_e/2. For e != e' with e' flatter (for equal slopes either order, since then u_e v_(e') = u_(e') v_e) the pair contributes u_e u_(e') r_(e') = u_e v_(e') twice, halved. So (1/2) integral X_C^2 = sum over e of (u_e v_e/2 + u_e h_e), the sum of the areas of the trapezoids under the edges. The second identity follows from (1). QED

**Lemma 2.** The area under C is at most n(C). *Proof.* If a real point (s, t) with s, t >= 0 lies strictly below C, so does (floor(s), floor(t)), because C is non-increasing. So the region under C lies in the union of the unit squares [x, x + 1) x [y, y + 1) over the n(C) lattice points (x, y) below C. QED

**Lemma 4.** pc(n) <= pc(n + 1), and N(n) <= (n + 1) pc(n). *Proof.* Map lambda to (lambda_1 + 1, lambda_2, ...): the new Ferrers set is F(lambda) plus the point (W, 0), W = lambda_1, and the new ideal is I' = I(lambda) \ {(W, 0)}. A point of conv(I') with y = 0 is a convex combination of points of I' with y = 0, all of which have x >= W + 1; a lattice point of conv(I') with y >= 1 lies in conv(I(lambda)) and hence in I(lambda), and it is not (W, 0), so it lies in I'. So I' is integrally closed. The map is injective, which gives the first inequality, and the second follows by adding. QED

## 2. The upper bound

**Lemma B1 (linearisation).** For every measurable Xi >= 0 on [0, infinity) with integral of Xi^2 finite and every beta > 0,

    ln N(n) <= beta n + (beta/2) integral Xi^2 + sum over vectors a of lambda(beta c_Xi(a)),    c_Xi(a) = u_a integral_0^(r_a) Xi(s) ds + (u_a + v_a - 1)/2.     (4)

*Proof.* Pointwise X^2/2 >= X Xi - Xi^2/2, and integral X_C Xi = sum over e of u_e integral_0^(r_e) Xi, since X_C(s) is the sum of u_e over the edges with s < r_e. With (3), n(k) >= sum_a k_a c_Xi(a) - (1/2) integral Xi^2 for every multiset k. Hence (Rankin)

    N(n) <= sum over all k of e^(beta (n - n(k))) <= e^(beta n + (beta/2) integral Xi^2) prod_a sum_{m >= 0} e^(-beta m c_Xi(a)) = e^(beta n + (beta/2) integral Xi^2) prod_a (1 - e^(-beta c_Xi(a)))^(-1),

and the product converges because c_Xi(a) >= (u_a + v_a - 1)/2. QED

**Upper bound.** Let c -> infinity and put T = 2 ln c, s0 = c^(-1/3) T^(-2), s1 = c^(1/3) T^2, beta = kappa^(1/3) c^(-2/3), and Xi = (c/s0)^(1/2) on [0, s0], Xi(s) = (c/s)^(1/2) on (s0, s1], Xi = 0 beyond s1. Then integral Xi^2 = c (1 + ln(s1/s0)) = c (1 + (2/3) ln c + 4 ln T), so

    (beta/2) integral Xi^2 = kappa^(1/3) c^(1/3) ((1/3) ln c + O(ln ln c)).

*Costs.* Write P = u v and C_a = u integral_0^r Xi for a vector of slope r.

- Flat, r <= s0: C_a = u r (c/s0)^(1/2) = v c^(2/3) T.
- Middle, s0 < r <= s1: C_a = 2 (c u v)^(1/2) - u (c s0)^(1/2) = 2 (cP)^(1/2) (1 - (1/2)(s0/r)^(1/2)). This is >= (cP)^(1/2), and it is >= 2 (cP)^(1/2) (1 - 1/(2T)) when r >= c^(-1/3), since then (s0/r)^(1/2) <= 1/T.
- Steep, r > s1: C_a = u (2 (c s1)^(1/2) - (c s0)^(1/2)) >= 2 u c^(1/2) (s1^(1/2) - s0^(1/2)) = u (2 c^(2/3) T - 2 c^(1/3)/T) >= u c^(2/3) T once c^(1/3) T^2 >= 2.

*Sums.* lambda is decreasing, so sum_{m >= 1} lambda(A + b m) <= b^(-1) integral_A^infinity lambda <= b^(-1) e^(-A)/(1 - e^(-A)).

- Flat: beta c_Xi(a) >= kappa^(1/3) T v + beta u/2, so the flat vectors contribute at most sum_{v >= 1} (2/beta) e^(-kappa^(1/3) T v)/(1 - e^(-kappa^(1/3) T v)) = O(c^(2/3) e^(-kappa^(1/3) T)) = O(c^(2/3 - 2 kappa^(1/3))) = o(1), since 2 kappa^(1/3) = 1.4298... > 2/3. Steep: the same with u and v exchanged (beta c_Xi(a) >= kappa^(1/3) T u + beta v/2).
- Middle with s0 < r <= c^(-1/3), that is v c^(1/3) <= u < v c^(1/3) T^2: here C_a >= (c u v)^(1/2). For fixed v the sum over u is at most lambda(beta c^(2/3) v) + integral over x in [v c^(1/3), v c^(1/3) T^2] of lambda(beta (c v x)^(1/2)) dx. First, sum_v lambda(kappa^(1/3) v) = O(1). Second, with y = v x the integral is (1/v) times the integral over y in [v^2 c^(1/3), v^2 c^(1/3) T^2] of lambda(beta (c y)^(1/2)) dy; a given y lies in these ranges only for v in [w/T, w], w = (y c^(-1/3))^(1/2), and the sum of 1/v over those v is at most 1 + ln T. So these integrals add up to at most (1 + ln T) integral_0^infinity lambda(beta (c y)^(1/2)) dy = (1 + ln T) 2 zeta(3)/(beta^2 c) = O(c^(1/3) ln ln c).
- Middle with c^(-1/3) < r <= s1: with beta' = beta (1 - 1/(2T)) these vectors contribute at most sum over all vectors of f(P), f(x) = lambda(2 beta' (c x)^(1/2)). There are exactly 2^omega(P) vectors with u v = P, and D(x) = sum_{d <= x} mu(d)^2 floor(x/d) <= x sum_{d <= x} mu(d)^2/d <= (6/pi^2) x ln x + C0 x for x >= 1. As f is decreasing and f(x) D(x) -> 0, partial summation gives

      sum_P 2^omega(P) f(P) = integral_1^infinity D(x) (-f'(x)) dx <= (6/pi^2) integral_1^infinity f(x) (ln x + 1) dx + C0 (f(1) + integral_1^infinity f).

  With x = z^2/(4 beta'^2 c): integral_0^infinity f = zeta(3)/(2 beta'^2 c) and integral_0^infinity f ln x = (zeta(3)/(2 beta'^2 c)) (ln(1/(beta'^2 c)) + O(1)); the parts over [0, 1] and f(1) are O(ln c), because f(x) <= lambda(2 beta' c^(1/2) x^(1/2)) and 2 beta' c^(1/2) = O(c^(-1/6)). Since 1/(beta'^2 c) = kappa^(-2/3) c^(1/3) (1 + O(1/T)) and ln(1/(beta'^2 c)) = (1/3) ln c + O(1), this part is at most kappa^(1/3) c^(1/3) ((1/3) ln c + O(1)); the factor 1 + O(1/T) costs O(c^(1/3)) because T = 2 ln c.

Altogether ln N(n) <= kappa^(1/3) c^(-2/3) n + kappa^(1/3) c^(1/3) ((2/3) ln c + O(ln ln c)). Choose c with (c/3) ln c = n. Then c ~ 3n/ln n, ln c ~ ln n, and

    ln pc(n) <= ln N(n) <= kappa^(1/3) c^(1/3) ln c (1 + O(ln ln n/ln n)) = (3 kappa)^(1/3) n^(1/3) (ln n)^(2/3) (1 + o(1)).

So limsup ln pc(n)/(n^(1/3) (ln n)^(2/3)) <= C*.

## 3. The lower bound

Fix eta in (0, 1) and q = 1 + eta. Let c -> infinity, T = (ln c)^2, s0 = T^2 c^(-1/3), s1 = c^(1/3)/T^2, s_j = s0 q^j, and J = floor(ln(s1/s0)/ln q), so ln(s1/s0) = (2/3) ln c - 4 ln T. Block B_j is the set of vectors with s_j < r <= s_(j+1) and its budget is mu_j = (c/s_j)^(1/2) - (c/s_(j+1))^(1/2) = (c/s_j)^(1/2) (1 - q^(-1/2)), for j = 0, ..., J - 1. Let 𝓕 be the set of multisets k supported on the union of the blocks with S_j(k) = sum over a in B_j of k_a u_a <= mu_j for every j.

*Colength.* For s in (s_i, s_(i+1)], X_k(s) <= sum_{j >= i} mu_j <= (c/s_i)^(1/2) (the sum telescopes); for s <= s0, X_k(s) <= (c/s0)^(1/2); and X_k(s) = 0 for s >= s_J. By (3), the area under the chain is at most (1/2)(c + sum_i (s_(i+1) - s_i) c/s_i) = (c/2)(1 + J eta). The remaining part of (3) is at most

    (1/2) sum over k of k_a (u_a + v_a) <= (1/2) sum_j (1 + s_(j+1)) mu_j <= (1/2)((c/s0)^(1/2) + q (c s_J)^(1/2)) = O(c^(2/3)/T),

because sum_j s_(j+1) mu_j = q (1 - q^(-1/2)) c^(1/2) sum_{j < J} s_j^(1/2) <= q^(1/2) (c s_J)^(1/2), and (c/s0)^(1/2) = (c s1)^(1/2) = c^(2/3)/T. So every k in 𝓕 has n(k) <= n*(c) := (c/2)(1 + J eta) + (1/2)((c/s0)^(1/2) + q (c s_J)^(1/2)) = (c/3)(ln c)(eta/ln q)(1 + o(1)).

*Count.* |𝓕| = prod_j N_j with N_j = #{k on B_j : S_j(k) <= mu_j}. Fix j and write s = s_j, mu = mu_j. For t > 0 let the k_a, a in B_j, be independent with P(k_a = m) = (1 - e^(-t u_a)) e^(-t u_a m); then Z_t = prod_a (1 - e^(-t u_a))^(-1) is finite (B_j has at most eta s u + 2^omega(u) vectors with first coordinate u), almost surely only finitely many k_a are non-zero, and P_t(k) = e^(-t S(k))/Z_t. So for every mu' <= mu,

    N_j >= sum over k with mu' <= S(k) <= mu of 1 >= Z_t e^(t mu') P_t(mu' <= S <= mu).     (5)

Both E_t S and sigma_t^2 = Var_t S are continuous and strictly decreasing in t, E_t S -> infinity as t -> 0 and E_t S + 2 sigma_t -> 0 as t -> infinity; let t* be the t with E_t S + 2 sigma_t = mu. Chebyshev with mu' = mu - 4 sigma gives P(mu' <= S <= mu) = P(|S - E S| <= 2 sigma) >= 3/4, so ln N_j >= ln Z_(t*) + t*(mu - 4 sigma) - ln(4/3).

*Lattice input.* b(u) := #{v : gcd(u, v) = 1, s u < v <= q s u} = eta s phi(u) + theta 2^omega(u) with |theta| <= 1 (inclusion and exclusion over the squarefree divisors of u, each term off by less than 1). With sum_{u <= x} phi(u) = (3/pi^2) x^2 + O(x ln(x + 2)) and D(x) = O(x ln(x + 2)), partial summation gives, for F >= 0 decreasing with x^2 F(x) -> 0 at 0 and at infinity,

    sum_u b(u) F(u) = (6/pi^2) eta s integral_0^infinity x F(x) dx + O((1 + eta s) integral_0^infinity F(x) (ln(x + 2) + 1) dx).

With A = (6/pi^2) zeta(3) eta s = 2 kappa eta s and F = lambda(t u), u/(e^(t u) - 1) in turn,

    ln Z_t = A/t^2 + O((1 + eta s) t^(-1) ln(2 + 1/t)),    E_t S = 2A/t^3 + O((1 + eta s) t^(-2) ln(2 + 1/t)),

and, since b(u) <= eta s u + 2^omega(u) and x^2 e^x/(e^x - 1)^2 <= 1 is decreasing,

    sigma_t^2 <= sum_u (eta s u + 2^omega(u)) u^2 e^(t u)/(e^(t u) - 1)^2 = O(eta s t^(-4) + t^(-3) ln(2 + 1/t)).

*Uniformity.* Put t0 = (2A/mu)^(1/3) = (4 kappa eta)^(1/3) s^(1/2) c^(-1/6) (1 - q^(-1/2))^(-1/3). For s in [T^2 c^(-1/3), c^(1/3)/T^2] and eta <= 1 this lies in [kappa^(1/3) T c^(-1/3), 3 kappa^(1/3)/T]. For t within a factor 2 of t0 the relative errors are O(t ln(2 + 1/t) (1 + eta s)/(eta s)) = O(ln c/(eta T) + ln T/T) and sigma_t/mu = O(t/(eta s)^(1/2) + t^(3/2) (ln(2 + 1/t))^(1/2)/(eta s)) = O(c^(-1/6) eta^(-1/2) + c^(-1/6) (ln c)^(-1/2) eta^(-1)), all -> 0 uniformly in j. Hence t* = t0 (1 + o(1)), and since A/t^2 + t mu is smallest at t = t0, with value 3A/t0^2 = 3 A^(1/3) (mu/2)^(2/3),

    ln N_j >= 3 A^(1/3) (mu/2)^(2/3) (1 - o(1)) - ln(4/3) = 3 kappa^(1/3) c^(1/3) g(eta) (1 - o(1)) - ln(4/3),   g(eta) = (2 eta)^(1/3) ((1 - q^(-1/2))/2)^(2/3).

The value does not depend on j: s cancels (the symmetry (x, y) -> (a x, y/a) of the hyperbola). And g(eta) = (eta/2)(1 + O(eta)). Summing over the J = (2/3)(ln c)(1 + o(1))/ln q blocks, and noting J ln(4/3) = O(ln c),

    ln |𝓕| >= 2 kappa^(1/3) c^(1/3) (ln c) g(eta)/ln q (1 - o(1)).

*Conclusion.* n*(c) is increasing in c and jumps only where J does, by a factor 1 + O(1/J). Given n, take c as large as possible with n*(c) <= n; then n*(c) = n (1 - o(1)), every k in 𝓕 has n(k) <= n, and by Lemmas 1 and 4, ln pc(n) >= ln N(n) - ln(n + 1) >= ln |𝓕| - ln(n + 1). With n ~ (c/3)(ln c) eta/ln q we have n^(1/3) (ln n)^(2/3) ~ c^(1/3) (ln c) (eta/(3 ln q))^(1/3), so

    liminf ln pc(n)/(n^(1/3) (ln n)^(2/3)) >= L(eta) := 2 kappa^(1/3) (g(eta)/ln q) (3 ln q/eta)^(1/3).

As eta -> 0, g(eta) ~ eta/2 and ln q ~ eta, so L(eta) -> kappa^(1/3) 3^(1/3) = C*. With section 2 this proves the theorem. QED

## 4. Remarks (not used in the proof)

- Numbers. The exact ratio ln pc(n)/(n^(1/3)(ln n)^(2/3)) is 1.184 at n = 100 and 1.389 at n = 10^4 and still rising there. A numerical optimisation of (4) over hyperbola-shaped Xi (floating point, earlier work in this round, not in this folder) gives the rigorous-in-principle upper values 1.632 (n = 10^3), 1.481 (10^5), 1.382 (10^7) and 1.364 (3 * 10^7) for the same ratio; so the exact ratio has its maximum somewhere in (10^4, 3 * 10^7) and then falls to C* = 1.031 at a rate of order ln ln n/ln n.
- Arnold (1980) and Bárány and Pach (1992) count convex lattice polygons of area at most A up to lattice equivalence, exp(Theta(A^(1/3))). Our chains are tied to the axes, the quadrant is not SL2(Z)-invariant, and the maps (x, y) -> (a x, y/a) give about (1/3) ln n usable "orientations" of the hyperbola x y = c; this is where (ln n)^(2/3) comes from. Their results neither imply nor contradict the theorem.
- Heuristic limit shape: a typical concave partition of n follows x y ~ 3n/ln n for x between about n^(1/3) and n^(2/3).

## 5. What is checked by program, and what only here

`check_lemmas.py` computes every object from its definition and compares, in exact arithmetic:

- Lemma 1: for n <= 18 every partition is tested for concavity in two ways (the convex hull of I(lambda), and Lemma 2.1 of the source), the two agree, the chain of each concave partition gives the partition back, distinct concave partitions give distinct chains, (1) gives n, and the multisets of vectors with n(k) = n, listed directly, are as many as the concave partitions and each gives one; (2) for coprime u, v <= 30.
- Lemma 1' and Lemma 2: (3) and area <= n(C) on 2500 random chains, with the lattice points counted column by column and X_C built from its definition.
- Lemma 4: the map lambda -> (lambda_1 + 1, ...) keeps concavity for n <= 18; N(n) <= (n + 1) pc(n) and pc(n - 1) <= pc(n) for n <= 18.
- B1: the inequality n(k) >= sum_a k_a c_Xi(a) - (1/2) integral Xi^2 for 1500 random chains and random rational step functions Xi, with equality at Xi = X_C; Rankin's bound with Xi = 0 and e^(-beta) = y^2 for y = 1/2, 4/5, 19/20, n <= 18.
- Section 2, costs: the three cost formulas and their lower bounds at c = d^6 (d = 2, 3, 5), T in {1, 3/2, 4} taken as a free parameter, and vectors (q^2, p^2), where every root is rational (the integral of (c/s)^(1/2) is taken from its antiderivative); the count 2^omega(P) of vectors with u v = P, D(x) = sum mu(d)^2 floor(x/d) and D(x) <= x sum_{d <= x} mu(d)^2/d for x <= 2000.
- Section 3: |b(u) - eta s phi(u)| <= 2^omega(u) and b(u) <= eta s u + 2^omega(u) for u < 400 and twelve rational (s, q); the telescoping of the budgets, the bound on X_k, the area bound (c/2)(1 + J eta), the perimeter bound and n(k) <= n*(c) for random members of 𝓕 at three rational parameter sets with three or four blocks; inequality (5) for two finite blocks at e^(-t) = 1/2 and 9/10.

`--self-test` changes one statement in each part and must see it fail: the -1 in (2), the factor 1/2 in (3), lambda_2 + 1 in place of lambda_1 + 1, N(n) <= pc(n), a plus sign before (1/2) integral Xi^2, Rankin without the factor e^(beta n), the factor 1/2 in the middle cost, tau(P) in place of 2^omega(P), the error 1 in place of 2^omega(u) in b(u) (a slip of an earlier draft of this proof), the area bound without J eta, and a wrong tilt in (5).

Not checked by program (they involve logarithms, zeta values or limits): the values of the integrals of lambda, the bound lambda(z) <= e^(-z)/(1 - e^(-z)), the estimate D(x) <= (6/pi^2) x ln x + C0 x and the asymptotic for sum phi, partial summation with error terms, the sums over the flat, steep and middle ranges in section 2, the harmonic-sum bound 1 + ln T, the choice of c and the final asymptotics, Chebyshev's inequality, the existence and the asymptotics of t*, the uniformity of the error terms, the value of g(eta) and the limit of L(eta). These rest on this text alone.
