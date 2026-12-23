# Sun's Conjecture 3.10 for every a0: proof with exact checks

**Theorem.** Let q > 7 be a prime power and a0 in F_q. The graph G = G(q, a0) on V = F_q^*,
with x ~ y iff x != y and a0 + xy is a primitive element, is Hamiltonian unless
(q, a0) = (11, 2). (For (11, 2) see RESULT.md: N(2) = N(9) = {3, 8} forces a 4-cycle.)

Status: written 2026-12-18; reviewed step by step by account D on 2026-12-22 (RESULT.md). The statement is not new: an anonymous Zenodo
preprint (10.5281/zenodo.23307915, 12 Oct 2026, unrefereed) claims the same classification by
another route (via Luo-She). The method below is that of S. B. Sai Smaran, arXiv:2612.16111v1
(unrefereed), which treats a0 = +-1 (its lemmas cover every non-primitive a0 != 0); it is
re-derived here from scratch, with the changes needed for primitive a0 marked **change**.
Nothing from either preprint is assumed.

Dependencies (published): Chvatal-Erdos, Discrete Math. 2 (1972) 111-113 (a graph on >= 3
vertices with independence number alpha(G) <= connectivity kappa(G) is Hamiltonian);
|J(chi, psi)| = sqrt(q) for multiplicative characters chi, psi, chi*psi all nontrivial
(Lidl-Niederreiter, Finite Fields, Thm 5.21); orthogonality of characters.

Every computational step is checked by `verify_proof.py` with int and Fraction arithmetic.

Notation: n = q - 1; P = set of primes dividing n, r = |P|; phi = phi(n);
theta(E) = prod_{p in E} (1 - 1/p); chi ranges over the n characters of F_q^*, extended by
chi(0) = 0 (also the trivial chi_0); eps = 1 if a0 is primitive, else 0. All inequalities below
are written so that eps = 1 is the worst case, so one computation covers every a0 != 0.

## Part A. a0 = 0 (every prime power q >= 8)

Fix a generator g. Then g^i g^j is primitive iff i + j is a unit mod n, so it suffices to order
Z/n cyclically as x_0, ..., x_{n-1} with every x_k + x_{k+1} a unit.

- n even (q odd): x_{2m} = -2m, x_{2m+1} = 2m + 1. The evens and odds each cover their class;
  the sums are 1 and -1 alternately, and the closing sum is (n - 1) + 0 = -1.
- n odd (q = 2^m >= 8, n >= 7): the path y_{2m} = 1 + m, y_{2m+1} = -m (all of Z/n) has sums 1
  and 2, units as n is odd. The cycle y_0 y_1 y_2 y_3 y_{n-1} y_{n-2} ... y_4 y_0 adds the edges
  y_3 + y_{n-1} = -1 + 1 + (n-1)/2 = (n-1)/2 = -1/2 and y_4 + y_0 = 3 + 1 = 4, both units.

verify_proof.py checks the sequences for 4 <= n <= 3000; the tests check them inside
F_q for several q. (Luo-She, arXiv:2610.06289, also prove a0 = 0 for q > 4; not used.)

## Part B. a0 != 0: the criterion

**B1 (twisted Jacobi sums).** For chi != chi_0 and any psi, put u = a0 t, so a0 + u = a0(1 + t):
sum_{u in F_q^*} psi(a0 + u) chi(u) = psi(a0) chi(-a0) J(chi, psi). Its absolute value is 1 if
psi = chi_0 or psi chi = chi_0, and sqrt(q) otherwise. Only a0 != 0 is used.

**B2 (mixing).** If f: F_q^* -> R has mean mu and |sum_u f(u) chi(u)| <= Lam for every
chi != chi_0, then for X, Y in F_q^*,
|sum_{x in X, y in Y} f(xy) - mu |X||Y|| <= Lam sqrt(|X|(1 - |X|/n) |Y|(1 - |Y|/n)).
Proof: f = sum_chi fhat(chi) chi with |fhat(chi)| <= Lam/n for chi != chi_0, so the error is
sum_{chi != chi_0} fhat(chi) chi(X) chi(Y); apply Cauchy-Schwarz and Parseval,
sum_{chi != chi_0} |chi(X)|^2 = n|X| - |X|^2.

**B3 (sieve functions).** For p | n and x != 0, [x is not a p-th power] =
(1 - 1/p) chi_0(x) - (1/p) sum_{j=1}^{p-1} chi_{p,j}(x), where chi_{p,j} are the characters of
order dividing p. For E in P let 1_E = chi_0 prod_{p in E} 1_p, so 1_P = [x primitive] <= 1_E.
Expanding the product over T in E (the primes at which the nontrivial part is taken) writes 1_E
as 2^|E| groups, each a combination of characters of total absolute weight exactly
theta(E), and the characters in group T are nontrivial iff T != {} (their orders divide
prod_T p and are divisible by every p in T).

(a) By B1, for chi != chi_0: |sum_u 1_E(a0 + u) chi(u)| <= theta(E)((2^|E| - 1) sqrt(q) + 1)
(the group T = {} gives |sum chi_0(a0+u) chi(u)| = 1); and if eta is a nontrivial character
of order prime to prod E, then eta times any character of group T is nontrivial, so
|sum_u eta(a0 + u) 1_E(a0 + u) chi(u)| <= theta(E) 2^|E| sqrt(q). Also
sum_{u != 0} 1_E(a0 + u) = theta(E) n - 1_E(a0) <= theta(E) n.

(b) Let P = E u S (disjoint), Delta = 1 - sum_{p in S} 1/p > 0, and
w = sum_{p in S} 1_{E u {p}} - (|S| - 1) 1_E (w = 1_P when S is empty).
- w <= 1_P pointwise: if 1_E(x) = 0 then w(x) = 0; if x is primitive, w(x) = 1; otherwise x is a
  p-th power for some p in S and w(x) <= (|S| - 1) - (|S| - 1) = 0.
- sum_{x in F_q} w(x) = theta(E) n (sum_{p in S}(1 - 1/p) - |S| + 1) = theta(E) Delta n =: delta n.
- w = Delta 1_E - sum_{p in S} (1/p) sum_j chi_{p,j} 1_E, and chi_{p,j} has order p, prime to
  prod E. By (a), for chi != chi_0,
  |sum_u w(a0 + u) chi(u)| <= theta(E)[Delta((2^|E| - 1) sqrt q + 1) + 2^|E| sqrt q sum_{p in S}(1 - 1/p)]
  = delta (K sqrt q + 1) =: delta L, with K = 2^|E| ((|S| - 1)/Delta + 2) - 1
  (using sum_{p in S}(1 - 1/p) = |S| - 1 + Delta); K = 2^r - 1 when S is empty.
- **change:** the mean of f(u) = w(a0 + u) over u in F_q^* is (delta n - w(a0))/n, and
  w(a0) <= 1_P(a0) = eps, so the mean is >= delta - eps/n. (w(a0) may be negative; that only
  raises the mean.)

The tests check w <= 1_P, sum w = delta n and the twisted bound delta L numerically (complex
characters) for q in {31, 61, 211, 421}, every (E, S) and a0 in {1, g, g^2, -1}.

**B4 (degree).** y -> xy + a0 is a bijection F_q^* -> F_q \ {a0}, which holds phi - eps
primitive elements; dropping y = x leaves deg x >= D := phi - 1 - eps.
**change:** D = phi - 2 when a0 is primitive (phi - 1 otherwise).

**B5 (consequences of non-Hamiltonicity).** Suppose n >= 3 and G is not Hamiltonian. G is not
complete, and by Chvatal-Erdos kappa(G) < alpha(G). Take a maximum independent set I
(alpha = |I|) and a minimum vertex cut S_c (k = |S_c| = kappa), and split V \ S_c into nonempty
A, B with no A-B edges, 1 <= a = |A| <= b = |B|.
- (C6) a + b + k = n, k < alpha, and a + k >= D + 1 (a vertex of A has all its >= D neighbours
  in A u S_c, itself excluded).
- (C7) For every (E, S) as in B3(b) with delta n > eps: alpha(delta n - eps + delta L) <= n(1 + delta L).
  [B2 on I x I with f(u) = w(a0 + u): off the diagonal a0 + xy is not primitive, so f(xy) <= 0;
  on it f <= 1; so (delta - eps/n) alpha^2 - delta L alpha(1 - alpha/n) <= alpha.]
- (C8) (delta n - eps)^2 ab <= delta^2 L^2 (a + k)(b + k). [B2 on A x B, where every f(xy) <= 0;
  note n - a = b + k, n - b = a + k.]
- (C9) For every E in P: D n <= theta(E)(n - alpha)(n + L_E), L_E = (2^|E| - 1) sqrt q + 1.
  [B2 with g(u) = 1_E(a0 + u) >= 1_P(a0 + u), mean <= theta(E), on I x (V \ I): each x in I
  has >= D neighbours, none in I.]
- (C10) For every E in P: a D n <= theta(E) a(a + k) n + theta(E) L_E sqrt(a b (a + k)(b + k)).
  [B2 with g on A x (A u S_c).]

With eps = 0 these are the inequalities (6)-(10) of arXiv:2612.16111 (as read by the helper
that wrote the first draft); with eps = 1 each is weaker. So if no integers (alpha, k, a, b)
satisfy (C6)-(C10) with eps = 1, then G(q, a0) is Hamiltonian for every a0 != 0.

## Part C. Uniform contradiction for q >= Q0 = 8100

**C1.** Fix (E, S), put u = L/n and c = 1/(delta n), and suppose u <= u0, c <= c0 <= 1/2. (C7)
gives alpha/n <= (c + u)/(1 - eps c + u) <= (u + c)/(1 + u - c) <= alpha0 := (u0 + c0)/(1 + u0 - c0)
(increasing in u and c when c <= 1/2). Let phi' = D + 1 >= phi - 1. From (C6),
ab - (phi' - k)(n - phi') = (a + k - phi')(b + k - phi') >= 0 (both factors are >= 0, as b >= a),
and phi' <= a + k <= (n + k)/2 <= (1 + alpha0) n/2. With theta1 n <= phi', theta1 > alpha0 and
k <= alpha0 n, the concave function x -> (x - alpha0)(1 - x) on [theta1, (1 + alpha0)/2] gives
ab >= m n^2, m = min((theta1 - alpha0)(1 - theta1), ((1 - alpha0)/2)^2). Since
(a + k)(b + k) = ab + kn, (C8) gives ab((1 - c)^2 - u^2) <= u^2 k n <= u0^2 alpha0 n^2.
Contradiction if m((1 - c0)^2 - u0^2) > u0^2 alpha0.

**C2 (r <= 7).** For n = q - 1 >= n_lo with omega(n) = r: theta(P) >= theta_lo (first r
primes), sqrt(q)/n <= ceil(sqrt(n_lo + 1))/n_lo, theta1 = theta_lo - 1/n_lo. Choices:
(E, S) = (P, {}) for r in {1, 2, 3, 7}, delta >= theta_lo, K = 2^r - 1; for r in {4, 5, 6},
E = the two smallest primes of P, S the rest: theta(E) >= 1/3,
Delta >= 1 - sum_{i=3}^{r} 1/p_i (p_i the i-th prime), K <= 4((r - 3)/Delta_lo + 2) - 1.
n_lo = 8099 for r <= 5, 30029 for r = 6 (n >= 30030), 510509 for r = 7 (n >= 510510).
All seven inequalities hold (tightest r = 5: 0.01257 > 0.01053; the r = 5 row fails with
E = P, and also fails for Q0 = 7000; the controls check both).

**C3 (r >= 8).** (E, S) = (P, {}), L = (2^r - 1) sqrt q + 1 <= 2^r sqrt q. With
g(p) = (p - 1)^2/(4p) increasing and g(p) > 1 for p >= 7, theta^2 n / 4^r >= prod_{p | n} g(p)
>= prod_{p <= 19} g(p) > 43/10. Also n >= 9699690 = 2*3*...*19 and 4^r * 9699690 <= 4^8 n.
Hence (L/phi)^2 < (10/43)(q/n), (L/n)^2 <= 4^8 q/(9699690 n) < 0.00677,
phi >= theta^2 n > (43/10) 4^8 > 281804, so 1/phi < 1/281804 and 1/theta < phi/281804,
alpha <= (L + 1/theta)/(1 - 1/phi) <= kappa phi with kappa < 0.4823,
ab >= (phi' - k)(n - phi') >= (1 - kappa - 1/281804) phi * (1 - kappa) n/2 > 0.1339 phi n,
and (C8), ab((1 - c)^2 - u^2) <= u^2 k n, would need 0.1330 phi n <= 0.0033 phi n. False.

So G(q, a0) is Hamiltonian for every q >= 8100 and every a0 != 0. verify_proof.py checks all
of C2 and C3 in exact rationals (`uniform` in proof.json); Q0 = 8000 would also work.

## Part D. 8 <= q < 8100: exact per-q criterion

For each prime power q, with sqrt(q) replaced by the rational upper bound
(isqrt(256 q - 1) + 1)/16 (every bound used is monotone in sqrt q in the safe direction):
- alpha_max = min over all (E, S) with delta n > 2 of the (C7) bound and over all E of the (C9)
  bound; then k <= k_max = alpha_max - 1.
- every a in [max(1, D + 1 - k_max), n/2] must be killed, either by (C8) at k = k_max with the
  (E, S) maximising ((delta n - eps)/(delta L))^2 (for fixed a, the left side
  R a (n - a - k) decreases and the right side (a + k)(n - a) increases in k, so k = k_max is the
  worst case), or by (C10) with a + k <= a + k_max, b <= n - D - 1, b + k = n - a.

If every a is killed, (C6)-(C10) have no solution. With eps = 1 the criterion fails for exactly
52 prime powers below 8100 (an exact run of the same criterion to q <= 100000 by the
helper found no others; not re-run here):

8 9 11 13 16 19 23 25 27 29 31 37 41 43 49 61 67 71 73 79 103 121 127 131 139 151 157 169 181
211 241 271 331 337 361 421 463 547 571 631 661 691 841 991 1051 1321 1471 1681 2311 2731 3571 4621

With eps = 0 it fails for exactly the 44 prime powers of arXiv:2612.16111, Prop. 5.1 (checked in
the tests); the 8 extra values (8, 73, 131, 139, 157, 337, 691, 1321) come from the weaker
bounds for primitive a0.

## Part E. The 52 exceptional fields

For each exceptional q and each a0 in F_q (0 included), verify_proof.py builds F_q itself
(the first monic polynomial for which X has order q - 1), finds a Hamilton cycle of G(q, a0)
by rotation-extension in exponent coordinates (i ~ j iff a0 + g^{i+j} primitive), and checks
it with direct field arithmetic. (11, 2) is the one failure (forced 4-cycle; also an exhaustive
search).
- In CI: every exceptional q <= 1100 (44 of the 52 fields; about 16 s).
- Outside CI, same script: `verify_proof.py --all-cycles` checks all 52 fields (run time in
  RESULT.md).
- Also outside CI: the C search of this folder (cycles.c) dumps cycles for every a0 at the 15
  exceptional q > 500, re-checked by an independent Python checker (helper's check_cycles.py,
  own field construction); all pass.
