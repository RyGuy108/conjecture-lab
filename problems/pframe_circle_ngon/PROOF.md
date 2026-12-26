# Proof: equally spaced lines minimise the p-frame energy for 2⌊N/2⌋ − 2 < p < 2⌊N/2⌋

**Theorem.** Let N ≥ 5, m = ⌊N/2⌋ and 2m − 2 < p < 2m. Among all N points on the circle the p-frame energy is smallest for the N equally spaced lines, and for no other configuration (up to rotation, and up to replacing points by their antipodes).

Written 2026-12-26. Not read by a person or a different model. Lemma 5 (N = 6 to 81) and Lemmas 7, 8, 9 (N = 5) rest on computations that `verify.py` does in exact integer arithmetic. The rest is by hand.
`check_lemmas.py` tests the statements from the definitions.

The approach of bounding all power sums by the first ⌊N/2⌋ of them, with Newton's identities, is D. Riley's (arXiv:2612.29816, Section 2). Different here: the coefficients of the first power sums are compared with binomial coefficients, which confines the configurations that need an argument
to those with very small S_1, ..., S_{m−2}, and N = 5 is treated separately.

## 1. The energy in terms of power sums

Let the points be exp(i a_1), ..., exp(i a_N) and put z_j = exp(2i a_j). Changing a point to its antipode does not change z_j. The lines are equally spaced if and only if the z_j are the vertices of a regular N-gon. With s = p/2,

E(z) = Σ_{i,j} |cos(a_i − a_j)|^p = Σ_{i,j} f(θ_i − θ_j), f(θ) = |cos(θ/2)|^{2s} = y^s, y = cos²(θ/2), z_j = exp(iθ_j).

(The N terms with i = j are constant.) Put S_k = Σ z_j^k, and [N | k] = 1 if N divides k, 0 otherwise.

**Lemma 1.** f(θ) = c_0 + 2 Σ_{k≥1} c_k cos kθ, absolutely convergent, with c_k = 4^{−s} Γ(2s+1) / (Γ(s+k+1) Γ(s−k+1)), so c_{k+1}/c_k = (s − k)/(s + k + 1). Let m − 1 < s < m and d_k = c_k/c_m. Then c_m > 0 and

(1) E(z) − E(N-gon) = 2 c_m Φ, Φ = Σ_{k≥1} d_k (|S_k|² − N² [N | k]);

(2) d_j ≥ w_j := C(2m, m−j) for 1 ≤ j ≤ m; for k > m the sign of d_k is (−1)^{k−m}, and |d_k| < D_k := 1/C(k+m−1, 2m−1).

*Proof.* The formula for c_k is the classical integral of cos^{2s}(u) cos(2ku) (it is Proposition 2.6 of the source in another form); c_k = O(k^{−2s−1}). Summing cos k(θ_i − θ_j) over i, j gives |S_k|², and for the regular N-gon S_k is N·(a number of modulus 1) if N | k and 0 otherwise. That is (1).
For j < m, d_j = Π_{l=j}^{m−1} (s+l+1)/(s−l). Each factor decreases in s, so d_j is at least its value at s = m, which is (2m)!/((m+j)! (m−j)!). For k > m, |d_k| = Π_{l=m}^{k−1} (l−s)/(l+s+1), again decreasing in s, so it is less than the value at s = m − 1, which is
Π_{l=m}^{k−1} (l−m+1)/(l+m) = (k−m)! (2m−1)!/(k+m−1)!. All factors s − l with l ≥ m are negative. ∎

Let B be the set of k > m with either k − m odd and N ∤ k, or k − m even and N | k. These are the terms of Φ that can be negative. Put

Q = Σ_{j=1}^{m} w_j |S_j|², T_k = |S_k|² if N ∤ k, T_k = N² − |S_k|² if N | k. Always 0 ≤ T_k ≤ N².

By Lemma 1, dropping the other terms with k > m (they are not negative; note m < N), Φ ≥ Q − Σ_{k∈B} |d_k| T_k, and so:

(3) If Q > 0 and Σ_{k∈B} D_k T_k ≤ Q, then Φ > 0.

(If some T_k with k ∈ B is not 0, use |d_k| < D_k; otherwise Φ ≥ Q.)

If Q = 0, then S_1 = ... = S_m = 0 and z is a regular N-gon (Lemma 2 below; this is Lemma 2.2 of the source). So for N ≥ 6 it is enough to prove the inequality in (3) for every configuration with Q > 0. This no longer involves p.
Put Q* = N² Σ_{k∈B} D_k. If Q ≥ Q*, the inequality holds because T_k ≤ N². **From now on Q < Q*.**

## 2. Power sums from the first m of them

Rotate so that Π z_j = 1. Let e_k be the elementary symmetric functions of the z_j, e_0 = e_N = 1. Since |z_j| = 1, e_{N−k} is the complex conjugate of e_k.

**Lemma 2.** Let |S_j| ≤ s_j for 1 ≤ j ≤ m. Define E_0 = 1 and k E_k = Σ_{i=1}^{k} s_i E_{k−i} for 1 ≤ k ≤ m, and E_k = E_{N−k} for m < k < N. Then |e_k| ≤ E_k for 0 < k < N, and

- (4) for m < k < N: |S_k| ≤ k E_k + Σ_{j=1}^{k−1} E_j |S_{k−j}|; for k > N with N ∤ k: |S_k| ≤ |S_{k−N}| + Σ_{j=1}^{N−1} E_j |S_{k−j}|; and for n ≥ 1: |S_{nN}| ≥ N − g_n with g_0 = 0, g_n = g_{n−1} + Σ_{j=1}^{N−1} E_j |S_{nN−j}|;
- (5) with σ = Σ_{j=1}^{N−1} E_j, for k = nN + r, n ≥ 1, |r| ≤ m: |S_k| ≤ |S_{|r|}| + nNσ if r ≠ 0, and N² − |S_{nN}|² ≤ (nNσ)².

If S_1 = ... = S_m = 0, then z is a regular N-gon.

*Proof.* Newton's identities are k e_k = Σ_{i=1}^{k} (−1)^{i−1} e_{k−i} S_i for k ≤ N, and S_k = Σ_{j=1}^{N} (−1)^{j−1} e_j S_{k−j} for k > N. The first gives |e_k| ≤ E_k by induction, and, solved for S_k, the first bound in (4). The second gives the others, the term j = N being
±S_{k−N}. For S_{nN}: by induction S_{nN} differs from N·(±1) by at most g_n (n = 1 is the first identity with k = N, whose last term is ±N e_N).
For (5): each z = z_j is a root of Π(x − z_j) = Σ (−1)^k e_k x^{N−k}, so |z^N − ω| ≤ σ with ω = (−1)^{N−1}. Hence |z^{nN} − ω^n| ≤ nσ, and multiplying by z^r and summing over the points gives the first bound (|S_{−r}| = |S_r|). For the second, N² − |Σ_j b_j|² = N Σ_j |b_j − b̄|² ≤ N Σ_j |b_j − ω^n|² ≤ N² (nσ)²
for b_j = z_j^{nN} with mean b̄, since the mean minimises the sum of squares.
If S_1 = ... = S_m = 0, all E_k with 0 < k < N are 0 for s_j = 0, so Π(x − z_j) = x^N ± 1. ∎

We use T_k ≤ 2N g_n for k = nN, or (5).

**Lemma 3 (scaling).** Take s_j = sqrt(Q/w_j), which is allowed by the definition of Q. Let R(Q) be the bound for Σ_{k∈B} D_k T_k obtained from Lemma 2 by inserting the bounds of (4) into each other for k below some limit and using (5) beyond it, without using |S_k| ≤ N for N ∤ k. Then R(Q)/Q does not decrease in Q. So R(q) ≤ q for one q implies Σ_{k∈B} D_k T_k ≤ Q for all
configurations with 0 < Q ≤ q.

*Proof.* Every s_j is a constant times √Q. So E_k (k ≥ 1), and the bounds for |S_k| with N ∤ k, are polynomials in √Q with non-negative coefficients and no constant term, and those for g_n have no term of degree below 2. So every bound for T_k is Q times a function that does not decrease. ∎

**Lemma 4 (sums).** For r ≥ 2 and a ≥ r: Σ_{x≥a} 1/C(x, r) = (r/(r−1))/C(a−1, r−1). For r ≥ 4 and a ≥ r + 1: Σ_{x≥a} x(x−1)/C(x, r) = r(r−1) ((r−2)/(r−3))/C(a−3, r−3).

*Proof.* 1/C(x, r) = (r/(r−1)) (1/C(x−1, r−1) − 1/C(x, r−1)), a telescoping sum. And C(x, r) = x(x−1)/(r(r−1)) · C(x−2, r−2). ∎

With x = k + m − 1 and r = 2m − 1 this gives the tails of Σ D_k and, since n ≤ (k+m)/N = (x+1)/N and (x+1)² ≤ 2x(x−1) for x ≥ 5, a bound for the tails of Σ n² D_k.

## 3. N ≥ 6

**Lemma 5 (6 ≤ N ≤ 81, by computer).** For these N, Σ_{k∈B} D_k T_k ≤ Q for every configuration with 0 < Q < Q*.

`verify.py` shows it as follows, rounding outwards. For N ≠ 7 there are numbers q_0 < q_1 < ... < q_r with q_r ≥ Q* (r = 0 for most N). R(q_0) ≤ q_0, which settles Q ≤ q_0 by Lemma 3. For each i, the bounds of Lemma 2 at Q = q_{i+1}, now also with |S_k| ≤ N and T_k ≤ N², give a sum of at most q_i. The bounds increase with Q, so this
settles q_i ≤ Q ≤ q_{i+1}. For N = 7, Q ≤ 1/10 is settled by Lemma 3, and the rest by cutting the region of (|S_1|, |S_2|, |S_3|) with Q < Q* into boxes: the bounds of Lemma 2 at the largest corner have to give at most the value of Q at the smallest corner. ∎

**Lemma 6 (N ≥ 80, by hand).** For m ≥ 40, Σ_{k∈B} D_k T_k ≤ Q for every configuration with 0 < Q < Q*.

*Proof.* N is 2m or 2m + 1. m + 2 is not in B, since it is not a multiple of N. So by Lemma 4

Q* ≤ (2m+1)² (1/(2m) + 6/((2m+1) 2m (2m−2))) = 2m + 2 + 1/(2m) + 6(2m+1)/(2m(2m−2)) ≤ 2m + 3.

Let q = √Q ≤ sqrt(2m+3), and s_{m−i} = q/sqrt(C(2m, i)) for 0 ≤ i < m. E_1 + ... + E_m is at most e^{σ'} − 1 with σ' = Σ_{k≤m} s_k/k, because Σ E_k x^k are the first coefficients of exp(Σ_{k≤m} s_k x^k/k). Now σ' = κ q/m with

κ = 1 + Σ_{i=1}^{m−1} (m/(m−i))/sqrt(C(2m, i)) ≤ 1 + 0.115 + 0.019 + 0.004 + 0.150 < 1.3:

these are bounds for the terms i = 1, 2, 3 at m = 40, and for i ≥ 4 together, where C(2m, i) ≥ C(2m, 4) and Σ m/(m−i) ≤ m(1 + ln m); all of them decrease in m. So σ' ≤ 1.3 sqrt(2m+3)/m ≤ 0.297, e^{σ'} − 1 ≤ 1.165 σ', σ ≤ 2 · 1.165 · 1.3 q/m ≤ 3.03 q/m and Nσ ≤ (2m+1) · 3.03 q/m ≤ 6.16 q. As w_j ≥ 1,
|S_r| ≤ q for r ≤ m, and (5) gives for all k = nN + r in B

T_k ≤ Q (1 + 6.16 n)².

The numbers k in B with n = 1 are m + 1 and some k ≥ m + 3. They contribute at most Q · 7.16² (1/(2m) + 6/((2m+1) 2m (2m−2))) ≤ 0.643 Q. For n ≥ 2 we have k ≥ 2N − m ≥ 3m, 1 + 6.16 n ≤ 6.66 n and n ≤ (x+1)/(2m) with x = k + m − 1 ≥ 4m − 1, so by Lemma 4 they contribute at most
Q · 6.66² /(4m²) · 2 (2m−1)(2m−2) ((2m−3)/(2m−4)) / C(4m−4, 2m−4) < 0.001 Q. The sum is below 0.65 Q. ∎

Lemmas 5 and 6 with (3) prove the theorem for N ≥ 6.

## 4. N = 5

Here m = 2, 2 < p < 4. Put s = 1 + t, 0 < t < 1. Then d_1 = (3 + t)/t, d_2 = 1, and |d_k| = Π_{l=2}^{k−1} (l−1−t)/(l+2+t) decreases in t. Near t = 0 the numbers D_k decrease only like k^{−3}, and the terms outside B cannot be dropped. With e_5 = 1 the points are given by e_1 and e_2 (e_3 = ē_2, e_4 = ē_1):

S_1 = e_1, S_2 = e_1² − 2e_2, S_3 = e_1S_2 − e_2S_1 + 3ē_2, S_4 = e_1S_3 − e_2S_2 + ē_2S_1 − 4ē_1, S_5 = e_1S_4 − e_2S_3 + ē_2S_2 − ē_1S_1 + 5, and S_k = e_1S_{k−1} − e_2S_{k−2} + ē_2S_{k−3} − ē_1S_{k−4} + S_{k−5} for k ≥ 6.

As before Φ > 0 if Q = 4|S_1|² + |S_2|² ≥ Q*, and Q* < 7.4 (`verify.py`). Otherwise |e_1| < 1.37 and |e_2| ≤ (|S_2| + |e_1|²)/2 < 2.3.

`result.json` lists 14 intervals of t that cover (0, 1), each with a radius ρ. For t in such an interval, Lemma 7 (t ≤ 2/5) or Lemma 8 (t ≥ 2/5) treats |e_1| + |e_2| ≤ ρ and Lemma 9 the rest.

**Lemma 7 (near the pentagon, t ≤ 2/5).** If |e_1| + |e_2| ≤ ρ and z is not the regular pentagon, then E(z) > E(pentagon).

*Proof.* For x = e^{iθ} the polynomial P(x) = Π(x − z_j) = x⁵ − e_1x⁴ + e_2x³ − ē_2x² + ē_1x − 1 satisfies x^{−5/2} P(x) = 2i [sin(5θ/2) − Im(e_1e^{3iθ/2} − e_2e^{iθ/2})]. The bracket is real and differs from sin(5θ/2) by at most ρ < 1. At θ = 2πj/5 ± π/5 the sine is ±(−1)^j. So there is a root in each of the five arcs between
these points, hence exactly one, z_j = exp(i(2πj/5 + δ_j)), and |sin(5δ_j/2)| ≤ ρ gives |δ_j| ≤ (2/5) arcsin ρ.

Write y^{1+t} = y + t g(θ) with g(θ) = (y^{1+t} − y)/t, y = cos²(θ/2). Since Σ_{i,j} y = (25 + |S_1|²)/2, the first part is smallest for the pentagon. In the second part take the pairs (i, i+1), and the pairs (i, i+2), indices mod 5. The angles are 72° (or 144°) plus δ_{i+1} − δ_i (or δ_{i+2} − δ_i), which is at most a := (4/5) arcsin ρ in absolute
value. By Taylor's formula, and since the sum over i of these differences is 0 (it cancels the first-order terms),

Σ_{i≠j} g(θ_i − θ_j) − (the same for the pentagon) ≥ α_1 A_1 + α_2 A_2, A_1 = Σ_i (δ_{i+1} − δ_i)², A_2 = Σ_i (δ_{i+2} − δ_i)²,

where α_1 and α_2 are the minima of g'' within a of 72° and of 144°. By the discrete Fourier transform A_2 ≤ ((3+√5)/2) A_1: the ratio for the frequency l is 4cos²(πl/5). So the sum is positive unless all δ_i are equal, provided

(6) α_1 > 0 and α_1 + ((3+√5)/2) min(α_2, 0) > 0.

If all δ_i are equal, Π z_j = 1 and |δ_i| < π/5 give δ_i = 0. Differentiating twice (y'' = (1−2y)/2 and (y^s)'' = (s/2) y^{s−1} (2s − 1 − 2sy)),

2g'' = (3 − 4y) + t(2 − 2y) − M · [(1 − 2y) + t(3 − 4y) + t²(2 − 2y)], M = (1 − y^t)/t.

M increases in ln(1/y) and decreases in t, with the limit ln(1/y) for t → 0. `verify.py` bounds 2g'' from below on small cells in (y, t) and confirms (6) for all listed intervals up to 2/5. ∎

**Lemma 8 (near the pentagon, t ≥ 2/5).** If 0 < |e_1| + |e_2| ≤ ρ, then Φ > 0.

*Proof.* Let a = |e_1|, b = |e_2| and t_1 < t ≤ t_2. (The left end belongs to the interval before; t = 2/5 to Lemma 7.) As in (3) it is enough that Σ_{k∈B} |d_k(t_1)| T_k ≤ d_1(t_2) a² + |S_2|², because |d_k| decreases strictly in t for k ≥ 3, and d_1 = (3+t)/t decreases. Bounds for T_k as in Lemma 2, with |e_1|, |e_2| ≤ a, b in place of E_1, E_2, are polynomials in a and b with non-negative coefficients without terms
of degree below 2. On the right, |S_2| ≥ |2b − a²| and b ≤ ρ give at least (d_1 − 4ρ)a² + 4b². So if the inequality holds with (a, b) = (x_1ρ, (1−x_0)ρ) on the left and (x_0ρ, (1−x_1)ρ) on the right, it holds for all (a, b) = λ(xρ, (1−x)ρ) with x_0 ≤ x ≤ x_1, 0 < λ ≤ 1. `verify.py` does this for 40 intervals of x that cover [0, 1], with (4) for k < 40,
(5) for k < 4000, and for the rest (with s = 1 + t_1) the identity

Σ_{k≥K} |d_k| (k² − s²) = |d_K| (K² − s²) (K + s − 1)/(2(s − 1)),

which telescopes because |d_{k+1}|/|d_k| = (k − s)/(k + s + 1). (By (5) the bound for |S_k| or for sqrt(T_k) is at most c + (k+2)σ with c = a + a² + 2b, and (c + (k+2)σ)²/(k² − s²) decreases in k.) ∎

**Lemma 9 (away from the pentagon).** If |e_1| + |e_2| > ρ and Q < Q*, then Φ > 0.

*Proof.* Let K be the number `terms` of the interval [t_1, t_2]. Take the terms k < K of Φ one by one and the rest together: with h(θ) = Σ_{k≥K} d_k cos kθ,

Σ_{k≥K} d_k (|S_k|² − 25 [5 | k]) = Σ_{i≠j} h(θ_i − θ_j) − 10 (h(72°) + h(144°)) ≥ −20 (h̄ − min h), h̄ = (h(72°) + h(144°))/2.

*The tail.* Write h(θ) = |d_K(t)| H_t(φ), φ = 180° − θ, H_t(φ) = Σ_{k≥K} r_k(t) cos kφ, r_k = |d_k|/|d_K|. (The sign of d_k is (−1)^k.) The r_k decrease in k and in t, r_K = 1, and Σ_{k≥K} r_k = (K + 1 + t)/(2(1 + t)) =: W(t), by the same kind of telescoping. Hence |H_t − H_{t_1}| ≤ W(t_1) − W(t). By partial summation
|H_t(φ)| ≤ 1/sin(φ/2). At the pentagon φ is 108° and 36°, so h̄/|d_K| ≤ (1/sin 54° + 1/sin 18°)/2 = √5. The minimum of H_{t_1} is bounded from below by 1/sin(φ/2) for φ beyond about 12/K, and before that by the values on a grid, the Lipschitz constant Σ k r_k of the first 7K terms, and Σ r_k for the others. This gives a number L ≥ 20 (h̄ − min h) for all t in the interval.

*The boxes.* The energy does not change if z is multiplied by a fifth root of unity (this keeps e_5 = 1 and turns e_2 by a multiple of 72°, all of which occur) or conjugated. So let the argument of e_2 be in [0°, 36°]. Cover the region by sets a_0 ≤ |e_1| ≤ a_1, |e_2 − c| ≤ r. In each of them the recursion above gives numbers c_k (with c in place of e_2 and 0 in place of e_1) and R_k
with |S_k − c_k| ≤ R_k. So |S_k| lies between |c_k| − R_k and min(5, |c_k| + R_k), and

Φ ≥ d_1(t_2) a_0² + |S_2|² − L + Σ_{3≤k<K} (the smallest value of d_k (|S_k|² − 25[5 | k])),

where |d_k| is between |d_k(t_2)| and |d_k(t_1)|. `verify.py` cuts the region into about 59,000 such sets for the 14 intervals and finds the right side positive in each. ∎

Lemmas 7, 8 and 9 prove the theorem for N = 5. ∎

## 5. The lower end of the range

**Corollary.** For every N ≥ 5 there is ε > 0 such that the equally spaced lines are not a minimum for 2m − 2 − ε < p < 2m − 2.

*Proof.* Take z with e_m = u, e_{N−m} = ū (for N = 2m take u real), and all other e_k with 0 < k < N equal to 0, u ≠ 0 small. By the argument of Lemma 7 (sign changes of x^{−N/2}Π(x − z_j) up to a constant) such z exists on the circle. Newton's identities give S_1 = ... = S_{m−1} = 0 and |S_m| = m|u|. Let F(s) = E(z) − E(N-gon) as a function of
s = p/2; it is real-analytic for s > 0. At s = m − 1 all c_k with k ≥ m are 0, so F(m − 1) = 0. For s = m − 1 + t with t ↓ 0, c_m/t has a positive limit, and Φ stays above a positive number: for N ≥ 6, R(Q)/Q is strictly increasing in Q, so by Lemmas 5 and 6 it is below 1 by a fixed amount at Q = |S_m|² if u is small; for N = 5, (6) holds on the whole
interval [0, 1/50] including t = 0, and A_1 > 0. So F'(m − 1) > 0, and F < 0 just below m − 1. ∎

With the theorem and Theorems 1.1 and 1.2 of the source, a preprint, and the earlier results quoted there (STATEMENT.md) the picture for N ≥ 5 is: the equally spaced lines are the only minimum for every p > 2m − 2, one of uncountably many for p = 2m − 2, and no minimum just below.
