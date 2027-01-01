# Proof: the ratio c(n) = #S(n)/#D(n) has a continuous limit law

The questions are those of D. Eichhorn, M. R. Khan, A. H. Stein, C. L. Yankov, "Sums and differences of the coordinates of points on modular hyperbolas", INTEGERS 9 Supplement (2009), Article 3 (EKSY below), Section 4.1, p. 20, and of M. R. Khan, "Modular hyperbolas and the coefficients of (x^(-1)+6+x)^k", INTEGERS 11A (2011), Article 13, p. 2.

## Definitions

For n >= 2 let H_n = {(x, y) : x y = 1 mod n, 1 <= x, y <= n - 1}, S(n) = {(x + y) mod n : (x, y) in H_n}, D(n) = {(x - y) mod n : (x, y) in H_n} (EKSY's S-bar(n) and D-bar(n)), and c(n) = #S(n)/#D(n); put c(1) = 1. Khan's D(Z_n^*) is #S(n) - #D(n), so D(Z_n^*) <= 0 exactly when c(n) <= 1. A set A of positive integers has density d if #(A ∩ [1, x])/x -> d; lower density is the liminf. A positive function F is a normal order of c if for every epsilon > 0 the inequality (1 - epsilon) F(n) <= c(n) <= (1 + epsilon) F(n) holds for all n outside a set of density 0.

## 1. Facts

- **F1** (EKSY, Proposition 2; the Chinese remainder theorem): #S and #D are multiplicative, hence so is c.
- **F2**: c(p^k) = 1 for every prime p = 1 mod 4 and k >= 1 (for k = 1, EKSY, Theorem 13; for all k, A. Bower, R. Evans, V. Luo, S. J. Miller, INTEGERS 13 (2013), A31, Corollary 3.7, with a = 1).
- **F3** (EKSY, Theorem 13): for a prime p = 3 mod 4, #S(p) = (p + 1)/2 and #D(p) = (p - 1)/2, so c(p) = (p + 1)/(p - 1).
- **F4** (EKSY, Theorem 13): #S(9) = 2 and #D(9) = 3, so c(9) = 2/3.
- **F5**: c(2) = c(4) = 1.

F1 is the Chinese remainder theorem: x -> (x mod a, x mod b) maps Z_(ab)^* onto Z_a^* x Z_b^* for coprime a, b and carries x + x^(-1) and x - x^(-1) to the pairs of their reductions. F3 has a two-line proof: x - x^(-1) = d has a solution exactly when d^2 + 4 is a non-zero square mod p (it is never 0 for p = 3 mod 4), and the p - 1 points of the conic e^2 - d^2 = 4 give (p - 1)/2 such d; x + x^(-1) = s needs s^2 - 4 to be a square, s = ±2 give one value each, and the other p - 3 points of s^2 - e^2 = 4 give (p - 3)/2 more. The prime case of F2 is the same count: for p = 1 mod 4 both #S(p) and #D(p) equal (p + 1)/2, because now d^2 + 4 = 0 has the two roots d = ±2i, each giving one value with a single x. F4 and F5 are finite statements, checked by program below. F2 for k >= 2 is cited and is used only through the Erdős–Wintner theorem, which looks at the primes alone; sections 3 and 4 use F2 only for primes.

Let g(n) = ln c(n). By F1, g is additive: g(m n) = g(m) + g(n) for coprime m, n. By F2, F3 and F5, g(2) = 0, g(p) = 0 for p = 1 mod 4, and for p = 3 mod 4

    0 < g(p) = ln(1 + 2/(p - 1)) <= 2/(p - 1) <= 3/p.     (1)

## 2. Theorem

**Theorem.**

- (a) There is a continuous distribution function G with #{n <= x : c(n) <= e^t}/x -> G(t) for every real t.
- (b) The set {n : c(n) = 1} has density 0. This answers EKSY's first question.
- (c) The set {n : c(n) < 1} has a density, equal to G(0), and its lower density is at least (delta - 0.074)/9 > 0.012 with delta defined in section 3. So the density is positive; EKSY's second question asks "What is the density ...? Is it non-zero?", and this answers the second part and says that the density exists. Hence the set {n : D(Z_n^*) <= 0} of Khan has positive density, also G(0), and {n : c(n) > 1} has density 1 - G(0).
- (d) c has no non-decreasing normal order: there is no non-decreasing positive F with c(n) = (1 + o(1)) F(n) for all n outside a set of density 0. This answers EKSY's third question in this sense.

The value of G(0) is not determined; numerically it is about 0.138 (RESULT.md).

**Cited results.** The original papers were not opened (STATEMENT.md).

- *Erdős–Wintner theorem* (P. Erdős, A. Wintner, "Additive arithmetical functions and statistical independence", Amer. J. Math. 61 (1939) 713-721): a real additive function f has a limiting distribution if and only if the three series sum over |f(p)| > 1 of 1/p, sum over |f(p)| <= 1 of f(p)/p and sum over |f(p)| <= 1 of f(p)^2/p converge; the limit law is then the law of the almost surely convergent sum over primes p of independent random variables X_p that take the value f(p^k) with probability (1 - 1/p) p^(-k), k = 0, 1, 2, ... (with f(1) = 0; where several f(p^k) are equal, their probabilities are added).
- *Lévy's theorem* (P. Lévy, "Sur les séries dont les termes sont des variables éventuelles indépendantes", Studia Math. 3 (1931) 119-155; see also the continuity criterion for additive functions of P. Erdős, J. London Math. Soc. 13 (1938) 119-127): the law of an almost surely convergent series of independent discrete random variables X_p is continuous if and only if the product over p of max_x P(X_p = x) is 0.
- *Pólya's lemma*: if distribution functions converge pointwise to a continuous distribution function, the convergence is uniform.

*Proof of (a).* By (1), no |g(p)| exceeds 1, sum g(p)/p <= sum 3/p^2 < infinity and sum g(p)^2/p <= sum 9/p^3 < infinity, so by the Erdős–Wintner theorem g has a limiting distribution G, the law of sum X_p. For p = 3 mod 4 the value 0 has P(X_p = 0) <= (1 - 1/p)(1 + sum_{k >= 2} p^(-k)) = 1 - 1/p + 1/p^2 (it is taken at k = 0, and possibly at some k >= 2), and every other value has probability at most P(X_p != 0) <= 1/p; so max_x P(X_p = x) <= 1 - 1/p + 1/p^2. The product of these over p = 3 mod 4 is 0 because the sum of 1/p over those primes diverges (Dirichlet). By Lévy's theorem G is continuous, so the convergence holds at every t. QED

*Proof of (b).* For every epsilon > 0, {g = 0} lies in {-epsilon < g <= 0}, whose density is G(0) - G(-epsilon). This tends to 0 as epsilon -> 0 by continuity, so the upper density of {g = 0} is 0. QED

## 3. A positive lower density, explicitly

*Existence of the density in (c).* {c < 1} = {g < 0} lies between {g <= -epsilon} and {g <= 0}, whose densities G(-epsilon) and G(0) differ by o(1) as epsilon -> 0. So its density exists and equals G(0); the same holds for {c <= 1} = {g <= 0}.

*Positivity.* Fix y = 100 and E = {2, 3} together with the primes p = 3 mod 4 with 7 <= p <= y. Let M be the set of squarefree m with no prime factor in E. Its density is

    delta = prod over p not in E of (1 - 1/p^2) times prod over p in E of (1 - 1/p) = (6/pi^2) prod over p in E of p/(p + 1).

For m in M the number 9 m has, by F1 to F4 and the squarefreeness of m,

    c(9 m) = (2/3) prod over p | m, p = 3 mod 4 of (p + 1)/(p - 1),

and every such p exceeds y. With h(m) = sum over those p of g(p) we have c(9 m) < 1 exactly when h(m) < ln(3/2), and by (1), h(m) <= sum over p | m, p = 3 mod 4, p > y of 3/p. So

    sum over m <= X, m in M of h(m) <= sum over p > y of (3/p) floor(X/p) <= 3 X sum_{k > y} 1/k^2 <= 3X/y,

and by Markov's inequality the number of m <= X in M with h(m) >= ln(3/2) is at most 3X/(y ln(3/2)) <= 0.074 X, because ln(3/2) > 2(1/5 + 1/375 + 1/15625) = 0.405461... Hence

    #{n <= 9X : c(n) < 1} >= #{m <= X : m in M, h(m) < ln(3/2)} >= (delta - 0.074 - o(1)) X,

and the lower density of {c < 1} is at least (delta - 0.074)/9. With pi < 355/113 one gets delta > 0.1918 > 0.19, so this is more than 0.012. QED

## 4. No normal order

*Proof of (d).* Suppose F is positive, non-decreasing and a normal order of c. G is a continuous distribution function, hence uniformly continuous on the real line, so the supremum over t of G(t + eta) - G(t - eta) tends to 0 as eta -> 0. Fix epsilon in (0, 1/4) so small that this supremum is below 1/2 for eta = -ln(1 - epsilon); a normal order satisfies its condition for every epsilon, so also for this one. Note that ln(1 + epsilon) <= eta. Put tau_x = ln F(3x/4), where F(3x/4) is F at the integer part of 3x/4. Outside a set of density 0, |g(n) - ln F(n)| <= eta. Every n in (x/2, 3x/4] has F(n) <= F(3x/4), so all but o(x) of them have g(n) <= tau_x + eta; every n in (3x/4, x] has F(n) >= F(3x/4), so all but o(x) of them have g(n) >= tau_x - eta. By (a) and Pólya's lemma, #{n <= z : g(n) <= t} = G(t) z + o(z) uniformly in t, so the count in an interval (a x, b x] is G(t)(b - a) x + o(x) uniformly in t. The first window gives G(tau_x + eta) >= 1 - o(1). In the second window only o(x) numbers have g(n) < tau_x - eta, so for every t < tau_x - eta the count gives G(t) <= o(1), with a bound that does not depend on t; as G is continuous, G(tau_x - eta) <= o(1). Hence

    G(tau_x + eta) - G(tau_x - eta) >= 1 - o(1),

which is more than 1/2 for large x. This contradicts the choice of epsilon. QED

*Remarks.* The ratio c_2(a; n) of A. Bower, R. Evans, V. Luo, S. J. Miller (INTEGERS 13 (2013), A31) is defined only for n prime to a, so for it the argument would have to be carried out inside the set of these n; this is not done here. EKSY show that {c(n) >= L} has positive lower density for every L > 0; (a) explains this, since G(t) < 1 for every t (the X_p for p = 3 mod 4 are unbounded in sum).

## 5. What is checked by program, and what only here

`verify.py` computes #S(n) and #D(n) from the definition for 2 <= n <= 3000 and checks F1 (all coprime products in the range), F2 (prime powers up to 3000), F3 (primes up to 3000), F4 and F5, and the numbers of n with c(n) < 1, = 1, > 1 (412, 664, 1923).

`check_lemmas.py` computes the sizes from the definition again, with its own code, and checks:

- F1 for coprime m k <= 1200; F2 for prime powers up to 1200; F3 for primes up to 1200 and the six primes 1009 to 1033; F4; F5; the identity c(p) = 1 + 2/(p - 1) and the rational part 2/(p - 1) <= 3/p of (1) for p = 3 mod 4 up to 1200.
- The constants of section 3 as exact rationals: an upper bound for pi from Machin's formula with alternating series (between 3.14159 and 3.141593), delta > 0.19 from it, ln(3/2) > 2(1/5 + 1/375 + 1/15625) by a series with positive terms, 3/(y ln(3/2)) <= 0.074, the tail sum_{k = y+1}^{K} 1/k^2 <= 1/y - 1/K for K < 3000, and (delta - 0.074)/9 > 0.012.
- For m <= 60000: membership in M, c(9 m) from F1 to F4 equal to c(9 m) from the definition for 9 m <= 3600, that the rational bound h~(m) = sum 3/p < 2(1/5 + 1/375 + 1/15625) forces c(9 m) < 1, sum of h~ over M at most 3X/y, and, as finite-X sanity checks only, #M within X/100 of delta X and #{m in M : c(9 m) < 1} >= (delta - 0.074) X. The last check cannot fail in any range that a program reaches: the smallest m in M with c(9 m) >= 1 is the product of the 72 primes p = 3 mod 4 from 103 to 971, a number of 191 digits. So the step with Markov's inequality rests on the argument in section 3.

`--self-test` changes one statement in each part and must see it fail: F1 for non-coprime factors, #D(p) = (p + 1)/2, c(9) = 3/2, ln(3/2) replaced by 2/5 (then the bound is 0.075 > 0.074), y = 50, the ratio (p - 1)/(p + 1) in place of (p + 1)/(p - 1), and p/(p - 1) in place of p/(p + 1) in delta.

Not checked by program: the Erdős–Wintner theorem, Lévy's theorem, Pólya's lemma (all cited); the divergence of the sum of 1/p over p = 3 mod 4 (Dirichlet); ln(1 + x) <= x; the density (6/pi^2) prod p/(p + 1) of M as a limit; F2 for prime powers above 1200 (cited; only the prime case is used); and the limit arguments of (b), (c) and (d). These rest on this text and the cited sources.
