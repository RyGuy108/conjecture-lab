# Proof: Kwong's constants t_n and alternating sign matrices

A is a positive definite and B a positive semidefinite Hermitian n x n matrix, t > -2, and X is the solution of

  A^2 X + X A^2 + t A X A = B.

t_n is the least upper bound of the numbers t for which X is positive semidefinite for all such A and B of order n. For n = 2 it is infinite (section 1).

An alternating sign matrix (ASM) is a square matrix with entries 0, 1 and -1 in which the entries different from 0 alternate in sign in every row and column and every row and column has the sum 1. For an ASM M let mu(M) be the number of its entries -1. Let A_n(x) be the sum of x^mu(M) over all ASMs M of order n, and let s_n be the least positive zero of A_n(-s), n >= 3. For example A_3(-s) = 6 - s, A_4(-s) = 24 - 16s + 2s^2 and A_5(-s) = (s-2)(s^3 - 12s^2 + 70s - 60), so s_3 = 6, s_4 = 2 and s_5 = 1.02048506....

**Theorem 1.** t_n = 2 + s_n for every n >= 3, and s_n < s_(n-1) for every n >= 4.

**Theorem 2.** n^2 (t_n - 2) tends to pi^2. In particular t_n tends to 2.

**Theorem 3.** Let n >= 2, and let -2 < t <= t_n (t finite). Then X is positive definite if and only if no eigenvector of A is in the null space of B.

**Theorem 4.** Let c >= 1 and n >= 3. The kernel 1/(x^2 + 2c xy + y^2), x, y > 0, is totally positive of order n if and only if 2c <= 2 + s_n. In this case all its minors of order at most n are positive.

What of this was known or may have been known is in STATEMENT.md. In short: t_3 = 8, t_4 = 4 and the upper bounds for n = 5 to 8 are Kwong's and Dever's; the limit 2 alone follows from a known result on all n at once; Theorem 3 may be contained in a theorem of Kwong (1988) that we could not read.

**How the proof goes.** Sections 1 to 4 reduce the question to the kernel f(x - y), f(x) = 1/(cosh x + t/2), and give t_n <= 2 + s_n. Here s_n says when certain determinants W_k(x) of derivatives of f are positive at x = 0. Section 6 shows that t is good if W_k(x) > 0 for all x and k <= n. So one has to go from x = 0 to all x. For n <= 14 a finite certificate does it (section 5). For n >= 15 we write f as the end of a chain of functions f_l, l = ..., 2, 1, 0, in which each step is a polynomial factor of degree 2 on the side of the Fourier transform (section 7). If the function f_1 has a certain property (H), then the last step from f_1 to f_0 has its worst point at x = 0 (section 8, Lemma 2). Sections 9 to 12 prove (H) by following bounds along the chain.

Programs: verify.py checks the certificate of section 5 and verify_chain.py the computations of sections 11 and 12, both with whole numbers. check_lemmas.py compares the lemmas with the definitions. Section 14 says what is not checked by program.

## 1. Reduction to a kernel

We may take A = diag(a_1, ..., a_n) and write a_i = e^(x_i). Then X is the entrywise product of B and the matrix with the entries 1/(a_i^2 + a_j^2 + t a_i a_j). By Schur's product theorem, and with B = the matrix of ones, X is positive semidefinite for all B if and only if this second matrix is. Dividing by positive numbers that depend on i or on j alone, we get the matrix

  K_t(x) = [f(x_i - x_j)],  f(x) = f_t(x) = 1/(cosh x + c),  t = 2c.

So t is good, that is, X >= 0 for all A and B, if and only if K_t(x) is positive semidefinite for all real x_1, ..., x_n. For t = 2 it is so, because f(x) = 1/(2 cosh^2(x/2)) has a positive Fourier transform.

For n = 2 the matrix is positive definite for x_1 != x_2 and every t > -2, because f(0) > f(x) > 0 for x != 0. So t_2 is infinite. From here on n >= 3 unless we say something else.

## 2. The good t form an interval

Let -2 < t' < t and δ = (t - t')/2. Then f_t' = f_t/(1 - δ f_t) and δ f_t <= δ/(1 + c) < 1. So f_t' is the sum of δ^m f_t^(m+1) over m >= 0, and K_t' is a sum of entrywise powers of K_t with positive factors. By Schur's theorem K_t >= 0 implies K_t' >= 0.

## 3. Nodes that merge: t_n <= 2 + s_n

Let M_n(t) be the matrix [(-1)^j f^(i+j)(0)] for 0 <= i, j < n. It is symmetric because f is even. It is a limit of matrices S K_t(x) S^T for x_i -> 0, where S takes divided differences, the i-th one multiplied by i!. So if t is good, M_n(t) >= 0.

**(1)** If M_n(t) >= 0 and -2 < t' < t, then M_n(t') is positive definite.

*Proof.* M_n(t) >= 0 says that f_t(x - y), modulo x^n and y^n, is a sum of products u(x) u(y) with real polynomials u. Products of such sums are again such sums. So every power of f_t also has a matrix >= 0. By section 2 the matrix M_n(t') is the sum of these matrices with positive factors. Suppose that its quadratic form is 0 at p. Then the forms of all the powers f_t^(m+1) are 0 at p, and by linearity so is the form of G(f_t) for each polynomial G with G(0) = 0. Now f_t(x) = f_t(0) - k x^2 + ... with k > 0. So every even power series agrees up to the order 2n with a polynomial in f_t(x) - f_t(0), and adding a multiple of (f_t(x) - f_t(0))^(2n) we can make this polynomial 0 for f_t(x) = 0. So the form of exp(-x^2) is 0 at p too. But the form of a function with a positive Fourier transform w is the integral of |sum of p_j (i omega)^j|^2 w(omega), which is positive unless p = 0. QED

By the last sentence of this proof M_n(2) is positive definite, as f_2 has a positive Fourier transform. By section 4, det M_n(t) is a positive number times A_n(2 - t), so its first zero after t = 2 is 2 + s_n, if there is one. M_n(t) stays positive definite up to this zero, and by (1) it is not >= 0 for any larger t. For n = 3 there is a zero, s_3 = 6. For n > 3 there is one too, because M_3(t) is a leading submatrix of M_n(t), and in the same way s_n <= s_(n-1). So we have

**(3.1)** M_n(t) is positive definite for 2 <= t < 2 + s_n, and it is not positive semidefinite for t > 2 + s_n. Therefore t_n <= 2 + s_n, and s_n <= s_(n-1).

## 4. The determinant

For an entry 0 of an ASM M let h be the sum of the entries to the left of it and v the sum of the entries above it; both are 0 or 1. Let d(M) be half of the number of zeros with h = v minus half of the number of zeros with h != v. Put

  E_n = sum over all ASMs M of order n of e^(y d(M)) (2 cosh y - t)^mu(M).

Turning M upside down changes the sign of d(M) and keeps mu(M), so E_n is a polynomial in cosh y and t. For cosh y = 1 it is A_n(2 - t).

**(2)** Let W_n(x) = (-1)^(n(n-1)/2) det[f^(i+j)(x)] for 0 <= i, j < n. Then

  W_n(x) = (0! 1! ... (n-1)!)^2 2^(-n(n-1)/2) (cosh x + c)^(-n(n+1)/2) E_n with cosh y = (c cosh x + 1)/(cosh x + c).

*Proof.* This is the formula of Izergin and Korepin for the six-vertex model with domain wall boundary, in the homogeneous case (A. G. Izergin, D. A. Coker, V. E. Korepin, "Determinant formula for the six-vertex model", J. Phys. A: Math. Gen. 25 (1992) 4315-4334, https://doi.org/10.1088/0305-4470/25/16/010; quoted, the paper was not read here). Let the weights of the vertices be a = sinh(u - g), b = sinh(u + g) and w = sinh 2g, and let Z_n be the sum over all states. The states of the model correspond to the ASMs of order n; entries 1 and -1 are the vertices of the third kind, zeros with h = v and with h != v are those of the first and second kind (or the other way round, which changes nothing, since E_n is even in y). The formula is

  Z_n = (ab)^(n^2) / (0! 1! ... (n-1)!)^2 * det[ (d/du)^(i+j) phi(u) ],  phi = w/(ab).

Put g = alpha/2 with c = cosh alpha and u = (x + i pi)/2. Then a = i cosh((x - alpha)/2), b = i cosh((x + alpha)/2), ab = -(cosh x + c)/2, w = sinh alpha, and phi = -2 sinh(alpha) f(x). As d/du = 2 d/dx, the determinant is (-2 sinh alpha)^n 2^(n(n-1)) det[f^(i+j)(x)], so

  Z_n = (cosh x + c)^(n^2) (sinh alpha)^n det[f^(i+j)(x)] / (0! 1! ... (n-1)!)^2.

On the other side, an ASM M has n + 2 mu(M) entries 1 and -1, so n(n-1) - 2 mu(M) zeros. So its state has the weight (sinh alpha)^(n + 2 mu) (ab)^(n(n-1)/2 - mu) (a/b)^(d) with d = d(M) or -d(M). Put e^y = a/b. Then cosh y = (a^2 + b^2)/(2ab) = (1 + c cosh x)/(cosh x + c), and 2 cosh y - 2c = -2 sinh^2(alpha)/(cosh x + c) = sinh^2(alpha)/(ab). So Z_n = (sinh alpha)^n (ab)^(n(n-1)/2) E_n. Comparison gives (2) for c > 1. Both sides are rational in c, cosh x and sinh x, so (2) holds for all c. QED

At x = 0 we have cosh y = 1 and E_n = A_n(2 - t), and det M_n(t) = (-1)^(0 + 1 + ... + (n-1)) det[f^(i+j)(0)] = W_n(0). This was used in section 3. For c = 1 we have cosh y = 1 and t = 2 for all x, and A_n(0) = n!, the number of permutation matrices. So

**(4.1)** W_n(x) > 0 for all x and n, if t = 2; it is a positive constant times (1 + cosh x)^(-n(n+1)/2).

*Remark (common factors).* As f is even, f^(i+j)(0) = 0 for odd i + j, and det M_n(t) is the product of the determinants of its rows and columns with even numbers and of those with odd numbers, of the orders ceil(n/2) and floor(n/2). From n to n + 1 only one of the two changes. So A_n and A_(n+1) have the other one as a common factor, and the determinant that is replaced in the step from n to n + 1 stays for n + 2. Kwong and Dever saw this for small n and conjectured the next cases (1990, p. 95 for n = 7, which they then confirmed, and p. 104 for n = 9). In the step to n = 9 their polynomial (2.16), t^6 - 24 t^5 + 243 t^4 - 1320 t^3 + 4002 t^2 - 6352 t + 4096, is up to a constant the odd determinant of order 4, and it divides A_8(2 - t) and A_9(2 - t). That counts of alternating sign matrices split like this is known in the literature on them; we did not look up where it was first shown.

## 5. The certificate for n <= 14

With s = t - 2 and h = cosh y - 1 (not the h of section 4) we write E_n = e_(n,0)(s) + e_(n,1)(s) h + e_(n,2)(s) h^2 + .... So e_(n,0)(s) = A_n(-s). For 3 <= m <= 14 verify.py computes all polynomials e_(m,k)(s) from the ASMs and checks for rational numbers lo_m < up_m with up_m - lo_m = 10^(-8):

- e_(m,0) > 0 on [0, lo_m] and e_(m,0)(up_m) <= 0, so lo_m < s_m <= up_m;
- e_(m,k) > 0 on [0, up_m] for k = 1, ..., m(m-1)/2, and there are no terms with larger k;
- up_m < lo_(m-1) for m >= 4, so s_m < s_(m-1).

A polynomial q of degree d is positive on [0, 1] if all coefficients of (1 + y)^d q(1/(1 + y)) are positive. This is the test, if necessary after cutting the interval in two again and again.

**(P_n)** is the following property of a number t: W_k(x) > 0 for all real x and all k < n, and W_n(x) > 0 for all x != 0.

**(5.1)** For 3 <= n <= 14, (P_n) holds for all t with 2 <= t <= 2 + s_n.

*Proof.* By (2), W_k(x) is a positive number times E_k with h = (c - 1)(cosh x - 1)/(cosh x + c) >= 0. E_1 = 1 and E_2 = 2 cosh y are positive. Let 3 <= k <= n. If s < s_k, then e_(k,0)(s) > 0 and all other e_(k,j)(s) > 0, so W_k(x) > 0 for all x. This covers all cases but k = n, s = s_n. There e_(n,0) = 0 and all other e_(n,j) > 0, and h > 0 for x != 0 because c > 1. QED

## 6. From merged to distinct nodes

**Lemma A (Polya).** Let g_0, ..., g_(r-1) be smooth functions on the real line and w_m the Wronskian of the first m of them, w_0 = 1. Let w_m > 0 everywhere for m < r, and let w_r > 0 everywhere, or, if r >= 2, everywhere but at one point. Then no non-trivial real linear combination of g_0, ..., g_(r-1) has r distinct zeros.

*Proof.* For r = 1 this is clear. Let r >= 2 and let u = c_0 g_0 + ... + c_(r-1) g_(r-1) have r distinct zeros. Let u_k be the Wronskian of g_0, ..., g_(k-2), u divided by w_k, for k = 1, ..., r-1; so u_1 = u/g_0. By Sylvester's identity the derivative of u_k is w_(k-1)/w_k^2 times the Wronskian of g_0, ..., g_(k-1), u. So u_(k+1) = w_k^2/(w_(k-1) w_(k+1)) u_k' for k <= r - 2. By Rolle's theorem u_k has at least r + 1 - k distinct zeros, and u_(r-1) has two. But u_(r-1)' = c_(r-1) w_(r-2) w_r/w_(r-1)^2. If c_(r-1) != 0, this has one sign and at most one zero, and u_(r-1) is strictly monotone, a contradiction. So c_(r-1) = 0, and by induction all c_j are 0. QED

**(6.1)** Let n >= 3 and let (P_n) hold for t. Then det[f(x_i - y_j)] > 0 for all x_1 < ... < x_r and y_1 < ... < y_r, r <= n. In particular K_t(x) is positive definite for distinct x_1, ..., x_n, and t is good.

*Proof.* (i) Fix y. For j = 0, ..., r-1 let g_j(x) be the j-th derivative of f(x - y) by y, which is (-1)^j f^(j)(x - y). The Wronskian of the first m of them is (-1)^(m(m-1)/2) det[f^(i+j)(x - y)] = W_m(x - y). By (P_n) Lemma A holds for them. So for x_1 < ... < x_r the determinant D_r(y) = det[g_j(x_i)] is not 0. The set of these (x_1, ..., x_r) is connected, and when all x_i tend to one x != y, D_r(y) divided by the product of the x_j - x_i, i < j, tends to a positive multiple of W_r(x - y) > 0. So D_r(y) > 0.

(ii) Fix x_1 < ... < x_r. The functions y -> f(x_i - y) have the Wronskians D_m(y) > 0 for m = 1, ..., r. By Lemma A det[f(x_i - y_j)] is not 0 for y_1 < ... < y_r. Divided by the product of the y_j - y_i, i < j, it tends to a positive multiple of D_r(y) when all y_j tend to y. So it is positive.

With y_j = x_j all leading principal minors of K_t(x) are positive. For x_i that are not distinct K_t(x) is positive semidefinite by continuity. QED

With (3.1), (5.1) gives Theorem 1 for n <= 14. The rest of the proof shows (P_n) for n >= 15.

## 7. A chain of functions

From here on t > 2. We write t = 2 cosh a with a > 0, and r = pi/a. So t is smaller when r is larger. Let r_n be the number r that belongs to t = 2 + s_n. For x >= 0 put T = tanh(x/2), so 0 <= T < 1.

Let f_*(x) = 1/(1 + cosh x), and for l = 0, 1, 2, ...

**(7.1)** f_l(x) = the integral of g_l(θ) f_*(x + θ/r) over -pi <= θ <= pi, g_l(θ) = C_l cos^(2l)(θ/2),

where C_l > 0 is the number for which g_l has the integral 1. All f_l are smooth and even.

*f_0 is a multiple of f_t.* As tanh(x/2) has the derivative f_*, f_0(x) = (r/(2 pi)) (tanh((x + a)/2) - tanh((x - a)/2)) = (1/(2a)) sinh a/(cosh((x + a)/2) cosh((x - a)/2)) = (sinh a/a) f_t(x).

**(7.2)** f_(l-1) = f_l + f_l''/(l r)^2 for l >= 1.

*Proof.* Integrate by parts twice: f_l''(x) is r^2 times the integral of g_l''(θ) f_*(x + θ/r), because g_l and g_l' are 0 at pi and -pi. And g_l'' = -l^2 g_l + C_l l(2l-1)/2 cos^(2l-2)(θ/2). So g_l + g_l''/l^2 is a multiple of g_(l-1), and as g_l'' has the integral 0, it has the integral 1 and is g_(l-1). QED

For l -> infinity the mass of g_l moves to θ = 0. So f_l tends to f_* with all derivatives, uniformly on bounded sets. We say that f_l belongs to the *stage* l and f_* to the stage infinity.

*Determinants and polynomials.* Fix a real smooth even function F (one of the f_l, or f_*) and a real x. Let L be the linear functional on polynomials with L(w^m) = (-i)^m F^(m)(x). (If F is the Fourier transform of v, then L(q) is the integral of q(w) v(w) e^(iwx).) Put

  W_k = det[L(w^(i+j))] for 0 <= i, j < k, W_0 = 1. This is (-1)^(k(k-1)/2) det[F^(i+j)(x)], as in (2).

Where W_1, ..., W_(k+1) are not 0, the monic polynomials p_0, ..., p_(k+1) that are orthogonal for L exist, and L(p_j^2) = W_(j+1)/W_j. We put

  S_k = -(log |W_k|)',  α_k = S_(k+1) - S_k,  b_k = W_(k+1) W_(k-1)/W_k^2 (k >= 1),  b_0 = 0.

(In the programs α_k is called al_k.) The following formulas are well known (Toda lattice):

**(7.3)** p_(k+1) = (w - i α_k) p_k - b_k p_(k-1),  dp_k/dx = -i b_k p_(k-1),  b_k = -(log |W_k|)'' = S_k'.

*Proof.* dL(q)/dx = L(i w q). Differentiate L(p_k w^j) = 0 for j < k: dp_k/dx has degree < k and is orthogonal to w^j for j < k - 1, and L((dp_k/dx) w^(k-1)) = -i L(p_k w^k) = -i L(p_k^2). So dp_k/dx = -i b_k p_(k-1). Let p_(k+1) = (w - i α) p_k - b_k p_(k-1) be the usual recursion. Then L(p_k^2)' = L(i w p_k^2) = -α L(p_k^2), so α = -(log |W_(k+1)/W_k|)' = α_k. The coefficient of w^(k-1) in p_k is -i(α_0 + ... + α_(k-1)) = -i S_k, and its derivative is -i b_k. QED

Since F is real, the conjugate of L(w^m) is (-1)^m L(w^m). So for real w the conjugate of p_k(w) is (-1)^k p_k(-w). Since F is even, W_k is even in x, and S_k and α_k are odd; they are 0 at x = 0.

*Stage infinity.* By (4.1) W_k is a positive constant times (1 + cosh x)^(-k(k+1)/2) for F = f_*. So

**(7.4)** at the stage infinity S_k = k(k+1)T/2, α_k = (k+1)T and b_k = k(k+1)(1 - T^2)/4.

We write W_k^(l) and so on for the numbers of the stage l. As f_0 is a positive multiple of f_t, the signs of W_k^(0)(x) are those of the W_k(x) of sections 4 to 6.

## 8. One step

**Lemma 1.** Let l >= 1 and ρ = l r. Let W_1, ..., W_(K+1) > 0 at the stage l and the point x >= 0. Define r_0 = ρ - i α_0 and r_k = ρ - i α_k - b_k/r_(k-1), and write r_k = R_k - i R_k τ_k with real R_k and τ_k, as long as R_0, ..., R_(k-1) > 0. Then p_k(ρ) = r_0 r_1 ... r_(k-1), and with "new" for the stage l - 1

  W_k^new = ρ^(-2k-1) W_k |p_k(ρ)|^2 R_k.

Put e_k = ρ - R_k. Then e_0 = 0 and, for k >= 1,

**(8.0)** e_k = b_k/(R_(k-1)(1 + τ_(k-1)^2)),  R_k τ_k = α_k + e_k τ_(k-1)  (R_0 τ_0 = α_0).

If R_0, ..., R_K > 0, then, with G_k = e_k(τ_(k-1) + τ_k) and G_0 = 0,

- (a) S_k^new = S_k - G_k for k <= K, so α_k^new = α_k + G_k - G_(k+1) for k < K;
- (b) α_k^new = R_(k+1) τ_k - e_(k+1) τ_(k+1) for k < K;
- (c) b_k^new = b_k R_(k+1) (1 + τ_k^2)/(R_(k-1) (1 + τ_(k-1)^2)) for 1 <= k < K.

*Proof.* By (7.3) r_k = p_(k+1)(ρ)/p_k(ρ). Taking real and imaginary parts of the recursion gives (8.0).

*The formula for W_k^new.* By (7.2) the functional of the stage l - 1 is L^new(q) = L(q(w)(1 - w^2/ρ^2)). For a number λ let L_λ(q) = L(q(w)(w - λ)) and D_k(λ) = det[L_λ(w^(i+j))]_(i,j<k). In W_k p_k(λ) = det of the matrix with the rows (L(w^i), ..., L(w^(i+k))), i < k, and the last row (1, λ, ..., λ^k), subtract λ times each column from the next one. This gives D_k(λ) = (-1)^k W_k p_k(λ). If p_k(λ) != 0, the monic orthogonal polynomial of degree k for L_λ is (p_(k+1)(w) - p_(k+1)(λ)/p_k(λ) p_k(w))/(w - λ). Applying the same formula to L_λ and a number μ, we get for λ != μ

  det[L(w^(i+j)(w - λ)(w - μ))]_(i,j<k) = W_k (p_(k+1)(λ) p_k(μ) - p_k(λ) p_(k+1)(μ))/(λ - μ).

Take λ = ρ, μ = -ρ. As p_k(-ρ) is (-1)^k times the conjugate of p_k(ρ), the right side is W_k (-1)^k Re(p_(k+1)(ρ) conj p_k(ρ))/ρ. Dividing by (-ρ^2)^k we get W_k^new = ρ^(-2k-1) W_k Re(p_(k+1)(ρ) conj p_k(ρ)), and p_(k+1)(ρ) conj p_k(ρ) = r_k |p_k(ρ)|^2.

*(a).* By (7.3) the derivative of p_(k+1)(ρ) conj p_k(ρ) has the real part -b_k Im(p_(k+1) conj p_(k-1)), because the other term is purely imaginary. Divided by R_k |p_k|^2 it is -b_k Im(r_k r_(k-1))/(R_k |r_(k-1)|^2) = b_k (τ_k + τ_(k-1))/(R_(k-1)(1 + τ_(k-1)^2)) = G_k. (The other term has the factor b_(k+1). For k = K this contains W_(K+2), which need not be different from 0 for it: (7.3) for dp_(K+1)/dx needs only W_1, ..., W_(K+1) different from 0. The same holds for k = n in (8.1) below.) *(b).* α_k + G_k = R_k τ_k + e_k τ_k = ρ τ_k by (8.0). Subtract G_(k+1) and use ρ - e_(k+1) = R_(k+1). *(c).* Put the formula for W^new into b_k^new = W_(k+1)^new W_(k-1)^new/(W_k^new)^2 and use |p_(k+1)|^2 |p_(k-1)|^2/|p_k|^4 = |r_k|^2/|r_(k-1)|^2. QED

**(H)** is the following property of r and n: at the stage 1, W_k > 0 for all x and k <= n + 1, and α_k > 0 for all x > 0 and k <= n.

**Lemma 2 (the last step).** Let (H) hold, let W_k^(0)(0) > 0 for k < n and W_n^(0)(0) >= 0. Then W_k^(0)(x) > 0 for all x and k < n, and W_n^(0)(x) > 0 for all x != 0; if W_n^(0)(0) > 0, also for x = 0.

*Proof.* As W_k is even, let x >= 0. Take l = 1 in Lemma 1, so ρ = r, and write r_k = R_k + i I_k. We show by induction on k <= n that R_k > 0 on [0, infinity), for k = n with the possible exception of x = 0. Lemma 1 then gives the claim. R_0 = r. Let k >= 1 and R_j > 0 on [0, infinity) for j < k. Then p_k(r) is not 0, r_k is a smooth function, and R_k(0) > 0 or, for k = n, R_n(0) >= 0, by the formula for W_k^new. By (8.0) -I_0 = α_0 and -I_j = α_j + e_j τ_(j-1), where e_j > 0 since b_j > 0. So I_j < 0 for x > 0 and all j <= k. By (7.3), r_k' = -i b_(k+1) + i b_k r_k/r_(k-1), and b_k/r_(k-1) = ρ - i α_k - r_k. The real part is

**(8.1)** R_k' = (α_k + 2 I_k) R_k - ρ I_k.

So with the positive function m(x) = exp(-(integral from 0 to x of α_k + 2 I_k)) the product m R_k has the derivative -ρ I_k m > 0 for x > 0. It is >= 0 at x = 0, so it is > 0 for x > 0. QED

Without the last factor of the product, 1 - w^2/r^2, the next zeros are at 2r, which is far from the zeros of the polynomials p_k. This is why (H) can be proved with rough bounds. They are the subject of the next four sections.

## 9. What holds without any computation

**Lemma 3.** Let l >= 1 and 1 <= k <= 2l + 2. At the stage l:

- W_k > 0 for all x, and b_k <= k(k+1)/4; also b_k > 0 if k <= 2l + 1;
- for x >= 0, S_k <= (1 + a/2) k(k+1)T/2, and S_k >= 0 if k <= 2l + 1. So |α_k| <= (1 + a/2)(k+1)(k+2)T/2 for 0 <= k <= 2l.

*Proof.* We use a theorem of Schoenberg (Ann. of Math. 62 (1955) 447-471, Theorems 4 and 5; we read it as Theorem 1.5 of Khare, arXiv:2008.05121): for α > 0 the kernel V(x - y), V = cos^α on (-pi/2, pi/2) and 0 elsewhere, is totally nonnegative of order p if and only if α >= p - 2.

Let χ(u) = r g_l(r u) for |u| < a and 0 elsewhere. By the theorem the kernel χ(z - y) is totally nonnegative of order 2l + 2, and by (7.1) f_l(x - y) is the integral of f_*(x - z) χ(z - y) over z. Let y_1 < ... < y_k. By the formula of Cauchy and Binet for integrals

  D(x) := det[(d/dx)^i f_l(x - y_j)] = integral over z_1 < ... < z_k of det[(d/dx)^i f_*(x - z_j)] det[χ(z_i - y_j)],  0 <= i < k.

With T_j = tanh((x - z_j)/2), the i-th derivative of f_*(x - z_j) is (1 - T_j^2) times a polynomial of degree i in T_j whose leading coefficient has the sign (-1)^i. So the first determinant is, up to a positive constant, (-1)^(k(k-1)/2) times the product of the 1 - T_j^2 and of the T_j - T_i, i < j. Since T_i - T_j = sinh((z_j - z_i)/2)/(cosh((x - z_i)/2) cosh((x - z_j)/2)),

  D(x) = integral of e^(-φ(x)) dν(z),  φ(x) = (k+1) sum over j of log cosh((x - z_j)/2),

with a measure ν >= 0 that does not depend on x and lives on y_1 - a <= z_j <= y_k + a. So D >= 0 and either D = 0 for all x or D > 0 for all x. We have |φ'| <= k(k+1)/2 and 0 <= φ'' <= κ(x), where κ(x) is the maximum of k(k+1)/4 sech^2((x - z)/2) over the allowed z. In the second case -(log D)'' is the mean of φ'' minus the variance of φ' for the measure e^(-φ) dν, so at most κ(x), and |(log D)'| <= k(k+1)/2. So in both cases

  D D'' - D'^2 >= -κ(x) D^2,  |D'| <= k(k+1)/2 D.

Divide D by the product of the y_j - y_i, i < j, and let all y_j tend to 0. By Taylor's formula in the y_j the quotient and its derivatives by x tend to those of W_k/(0! 1! ... (k-1)!). So both inequalities and W_k >= 0 hold for W_k with κ(x) = k(k+1)/4 sech^2((|x| - a)_+/2), where (q)_+ = max(q, 0). The second one shows that W_k is 0 everywhere or nowhere. For x > a we have f_*(x + θ/r) = 2 sum_(m>=1) (-1)^(m-1) m e^(-m(x + θ/r)), so f_l(x) = sum_(m>=1) (-1)^(m-1) c_m e^(-mx) with c_m > 0. In det[f_l^(i+j)(x)] the leading term comes from m = 1, ..., k. It is (-1)^(0 + 1 + ... + (k-1)) c_1 ... c_k times the square of a Vandermonde determinant times e^(-k(k+1)x/2). So W_k > 0 for large x, and then for all x. This gives b_k = -(log W_k)'' <= κ(x). If k + 1 <= 2l + 2, then b_k > 0 by definition.

Let x >= 0 and u = x/2, q = a/2. As S_k(0) = 0, S_k is the integral of b_k from 0 to x. So S_k >= 0 for k <= 2l + 1, and S_k <= k(k+1)/2 (min(u, q) + tanh((u - q)_+)). We show that the bracket is at most (1 + q) tanh u. For u <= q this is u <= (1 + u) tanh u, which is well known. For u > q we have tanh u - tanh(u - q) >= q/cosh^2 u = q(1 - tanh u)(1 + tanh u) >= q(1 - tanh u). The bound for α_k = S_(k+1) - S_k follows, as both numbers are >= 0 for k + 1 <= 2l + 1. QED

## 10. The start

Fix x >= 0 and let M be a whole number. In this section i runs over the stages i >= M, and 0 <= k <= 2M. Define numbers ε_0 = 0 and

  ε_k = (k(k+1)/(4 M^2 r^2))/(1 - ε_(k-1)), and suppose that all ε_k < 1/2 for k <= 2M.

**(10.1)** At each stage i >= M, with ρ = i r, we have 0 <= e_k/ρ <= (M/i)^2 ε_k and R_k >= ρ(1 - ε_k) > 0 for k <= 2M.

This follows by induction from e_k <= b_k/R_(k-1) and b_k <= k(k+1)/4 (Lemma 3, k <= 2M <= 2i). So Lemma 1 can be used, with K = 2M, for the step from the stage i to i - 1: W_k > 0 for k <= 2M + 1 and b_k > 0 for k <= 2M are also in Lemma 3, as 2M + 1 <= 2i + 1. For i -> infinity all numbers tend to those of (7.4). So, adding up (a) over all stages i > l,

**(10.2)** α_k^(l) = (k+1)T - sum over i > l of (G_(k+1)^(i) - G_k^(i)),  l >= M, k < 2M.

Suppose that |α_j| <= A_j (j+1)T at all stages i >= M for j <= k + 1. By (8.0) |τ_j| <= t_j T/(i r) with t_0 = A_0, t_j = (A_j (j+1) + ε_j t_(j-1))/(1 - ε_j). So |G_j| <= (M/i)^2 ε_j (t_(j-1) + t_j) T. The sum of 1/i^2 over i > l is less than 1/(l + 1/2), because 1/i^2 < 1/(i - 1/2) - 1/(i + 1/2). So at every stage l >= M

**(10.3)** |α_k - (k+1)T| <= T M^2/(M + 1/2) (ε_(k+1)(t_k + t_(k+1)) + ε_k(t_(k-1) + t_k)),

with ε_0(...) = 0. This gives a better number A_k. We begin with A_k = (1 + a/2)(k+2)/2 from Lemma 3 for k <= 2M and repeat this; each round loses the largest index.

For b_k multiply (c) over the stages i > M. As R_(k+1) <= i r and R_(k-1) >= i r(1 - (M/i)^2 ε_(k-1)),

**(10.4)** b_k^(M) <= k(k+1)/4 (1 - T^2) β_k e^(γ_k T^2), β_k = exp(M^2/(M + 1/2) ε_(k-1)/(1 - ε_(k-1))), γ_k = (t_k/r)^2/(M + 1/2).

## 11. From the stage M to the stage 1, for one order n

Put K_l = n + l - 1. At the stage l, M >= l >= 1, we keep numbers λ_k, Λ_k, β_k, γ_k that do not depend on x, such that for all x >= 0

**(11.1)** W_k > 0 for k <= K_l + 1;  λ_k (k+1)T <= α_k <= Λ_k (k+1)T for k <= K_l;  0 < b_k <= k(k+1)/4 (1 - T^2) β_k e^(γ_k T^2) for 1 <= k <= K_l.

*Start.* Let M >= n + 7. Section 10 with 8 rounds gives these numbers at the stage M for k <= 2M - 8, and K_M = n + M - 1 <= 2M - 8. W_k > 0 for k <= 2M + 2 is in Lemma 3.

*Step from l to l - 1, l >= 2.* Suppose that all λ_k >= 0. For 0 <= y <= 1 the number (1 - y)e^(γy) is at most 1 if γ <= 1, and at most e^(γ-1)/γ if γ > 1. So b_k <= B_k k(k+1)/4 with B_k = β_k or β_k e^(γ_k - 1)/γ_k. If k <= 2l + 2 we take B_k = 1 by Lemma 3. Put ρ = l r, ε_0 = 0, t_0 = Λ_0 and for 1 <= k <= K_l

  ε_k = (B_k k(k+1)/(4ρ^2))/(1 - ε_(k-1)),  t_k = (Λ_k (k+1) + ε_k t_(k-1))/(1 - ε_k).

If all ε_k < 1/2, then by (8.0) and induction e_k <= ρ ε_k, R_k >= ρ(1 - ε_k) > 0 and 0 <= τ_k <= t_k T/ρ, and also τ_k >= α_k/ρ >= λ_k (k+1)T/ρ, because 0 < R_k <= ρ. By Lemma 1, W_k^(l-1) > 0 for k <= K_l = K_(l-1) + 1, and (b) and (c) give (11.1) at the stage l - 1 for k <= K_l - 1 = K_(l-1) with

**(11.2)** λ_k^new = λ_k (1 - ε_(k+1)) - ε_(k+1) t_(k+1)/(k+1),  Λ_k^new = t_k/(k+1),  β_k^new = β_k/(1 - ε_(k-1)),  γ_k^new = γ_k + max(0, t_k^2 - λ_(k-1)^2 k^2)/ρ^2.

For λ_k^new: R_(k+1) τ_k >= ρ(1 - ε_(k+1)) α_k/ρ. For Λ_k^new: R_(k+1) τ_k <= ρ τ_k. For γ_k^new: with U = (t_k/ρ)^2 and V = (λ_(k-1) k/ρ)^2 we have (1 + U T^2)/(1 + V T^2) <= 1 + max(0, U - V) T^2 <= e^(max(0, U - V) T^2).

At the stage 1 we have K_1 = n. So if the λ_k were >= 0 at all stages l >= 2, and λ_k > 0 at the stage 1 for k <= n, then (H) holds.

*Monotonicity in r.* r enters all these bounds only through upper bounds for a, 1/r and 1/r^2. So numbers computed with some R in place of r are valid for all r >= R.

*The lower bound for r.* We need it for all t <= 2 + s_n, that is, for r >= r_n. Let R > 0 and let c be a rational number with c <= cosh(pi/R). If M_n(2c) is not positive semidefinite, then 2c > 2 + s_n by (3.1), so R < r_n. Now let f = 1/(cosh x + c) and let P be a polynomial of degree less than n with only even or only odd powers. With L(w^m) = (-i)^m f^(m)(0), L(P^2) is the value of the quadratic form of M_n(2c) at the vector of the coefficients of P, each multiplied by (-1)^(floor(i/2)) for the power w^i. So L(P^2) < 0 is enough.

**(11.3)** For 15 <= n <= 99, (H) holds for all t with 2 < t <= 2 + s_n.

verify_chain.py checks this. For each n the record chain.json has a number R. The script finds P with L(P^2) < 0 and computes L(P^2) exactly. Then it computes the numbers of this section with M = n + 10 and R in place of r, in whole numbers with the unit 2^(-120) and all roundings to the safe side. All conditions hold. At the stage 1 all λ_k are above 0.05 for n = 15, above 0.09 for n = 16, and above 0.12 for larger n. For n = 14 a λ_k becomes negative with these choices, so we start at n = 15.

## 12. All n >= 100

Let N = 100 and η = 21/25. In this section n >= N.

**(12.1)** r_n > η n, and (H) holds for all r >= η n, so for all t with 2 < t <= 2 + s_n.

*Step with numbers that do not depend on k.* Let the numbers λ, Λ, β, γ be valid in (11.1) for all k, and λ >= 0. Let q >= ((n + l)/(l r))^2, B = β or β e^(γ-1)/γ as above, and let ε be the smaller root of ε(1 - ε) = Bq/4. For k <= K_l we have k(k+1)/(4ρ^2) <= q/4, and by induction ε_k <= (Bq/4)/(1 - ε) = ε and t_k <= Λ(k+1)/(1 - 2ε). For k <= K_l - 1 = n + l - 2, ε_(k+1)(k+2)/(k+1) <= (B(k+2)^2/(4ρ^2))/(1 - ε) <= ε. So (11.2) gives the valid numbers

**(12.2)** λ^new = λ(1 - ε) - εΛ/(1 - 2ε),  Λ^new = Λ/(1 - 2ε),  β^new = β/(1 - ε),  γ^new = γ + Λ^2 q/(1 - 2ε)^2.

*Start at M = n + 6.* Let C = (M/r)^2 (1 + 1/(2M)), so k(k+1)/(4 i^2 r^2) <= C/i^2 for k <= 2M. Let ε_* be the smaller root of ε(1 - ε) = C/M^2 and C' = C/(1 - ε_*). In section 10 we then have e_k/ρ <= C'/i^2 at the stage i. If all A_j <= A, then t_j <= A(j+1)/(1 - 2ε_*) and |G_j| <= (C'/i^2) A(2j+1)T/(1 - 2ε_*), and (10.3) becomes

  |α_k - (k+1)T| <= κ A (k+1)T/(M + 1/2),  κ = 4C'/(1 - 2ε_*).

We begin with A = (1 + a/2)(M + 1) and do 4 rounds: A -> 1 + κA/(M + 1/2) three times, and then λ, Λ = 1 -+ κA/(M + 1/2). This is valid for k <= 2M - 4 = 2n + 8, and K_M = 2n + 5. Further β = exp(C'/((1 - ε_*)(M + 1/2))) and γ = (A(2n + 6)/(r(1 - 2ε_*)))^2/(M + 1/2). All these numbers are largest (λ smallest) for n = N and r = ηN, since M/r, 1/M, a, (M + 1)/(M + 1/2) and (2n + 6)/r are at most their values there.

*From the stage n + 6 to the stage N + 6, if n > N.* Here q = q_l = ((1/l + 1/n)/η)^2. The sum of (1/l + 1/n)^2 over N + 7 <= l <= n + 6 is at most

  1/(N + 13/2) + (2/n) log(n/N) + (n - N)/n^2 <= 1/(N + 13/2) + (2/e + 1/4)/N,

because the sum of the 1/l is at most log((n + 13/2)/(N + 13/2)) <= log(n/N), log(u)/u <= 1/e and (u - 1)/u^2 <= 1/4. Let Q be this bound divided by η^2, and let ε' be the smaller root of ε(1 - ε) = (6/5) q_(N+7)/4, with n = N in q. As long as B <= 6/5, each ε is at most ε' and at most (6/5)(q_l/4)/(1 - ε'), so the sum of all ε is at most E = (6/5)(Q/4)/(1 - ε'). At the stage N + 6 we therefore have the valid numbers

  Λ_1 = Λ exp(2E/(1 - 2ε')),  λ_1 = λ - E(λ + Λ_1/(1 - 2ε')),  β_1 = β exp(E/(1 - ε')),  γ_1 = γ + Λ_1^2 Q/(1 - 2ε')^2.

verify_chain.py finds β_1 <= 6/5 and γ_1 <= 1, so B <= 6/5 was right at all these stages. It also finds λ_1 > 0, and λ does not increase, so λ >= 0 held too.

*From the stage N + 6 to the stage 1.* Here we use (12.2) with q = ((1/l + 1/N)/η)^2. verify_chain.py computes the numbers with roundings to the safe side. At the stage 1 λ > 0.14. So (H) holds for all n >= N and r >= ηn.

*The point x = 0.* For r_n > ηn we need good bounds for b_k at x = 0 from both sides. There T = 0, all α_k and τ_k are 0, R_k = ρ - e_k, e_k = b_k/R_(k-1), and (c) is b_k^new = b_k R_(k+1)/R_(k-1). Let r >= ηn, and let β- <= 1 and β+ be numbers with β- k(k+1)/4 <= b_k <= β+ k(k+1)/4 for 1 <= k <= K_l. Let ε be the smaller root of ε(1 - ε) = β+ q/4; then e_k <= ερ and R_k >= (1 - ε)ρ as before. Put E_k = (e_(k+1) - e_(k-1))/ρ for k >= 1. We have

  E_k = (b_(k+1) - b_(k-1))/(ρ R_k) + (b_(k-1)/(R_k R_(k-2))) E_(k-1)  (the second term is missing for k = 1),

since 1/R_k - 1/R_(k-2) = (e_k - e_(k-2))/(R_k R_(k-2)). For k <= K_l - 1 = n + l - 2

  b_(k+1) - b_(k-1) <= β-(4k + 2)/4 + (β+ - β-)(k+1)(k+2)/4  and  b_(k+1) - b_(k-1) >= -(β+ - β-) k(k-1)/4.

Let q^(1/2) denote a number >= (n + l)/(l r), and g = β+ q/(4(1 - ε)^2), which is an upper bound for b_(k-1)/(R_k R_(k-2)). As (k + 1/2)/ρ <= q^(1/2), induction on k gives -D- <= E_k <= D+ with

  D+ = (β- q^(1/2)/ρ + (β+ - β-)q/4)/((1 - ε)(1 - g)),  D- = ((β+ - β-)q/4)/((1 - ε)(1 - g)).

So b_k^new/b_k = 1 - E_k ρ/R_(k-1) gives the valid numbers

**(12.3)** β-^new = β-(1 - D+/(1 - ε)),  β+^new = β+(1 + D-/(1 - ε)).

At the start β+ = β from above and β- = 1 - C'/(M + 1/2), because R_(k+1)/R_(k-1) >= 1 - C'/i^2 at the stage i. Between the stages n + 6 and N + 6 we add up as before. The sum of q^(1/2)/ρ = (1/l^2 + 1/(l n)) /(η^2 n) is at most Q' = (1/(N + 13/2) + 1/(eN))/(η^2 N). With ε' from above, g' = (6/5) q_(N+7)/(4(1 - ε')^2) and z = 1/((1 - ε')^2 (1 - g')) we get at the stage N + 6, as long as β+ - β- <= 1/10 and β+ <= 6/5, the numbers β+ exp(zQ/40) and β- - z(β+ exp(zQ/40) Q' + Q/40). They satisfy both conditions, so the conditions held before. From N + 6 to 1 we use (12.3) with q^(1/2) = (1/l + 1/N)/η and 1/ρ <= 1/(ηlN). The result is β- > 0.959 and β+ < 1.031 at the stage 1.

*The end.* Let J be the symmetric matrix of order n + 1 with the diagonal 0 and the entries b_1^(1/2), ..., b_n^(1/2) next to it, at the stage 1 and x = 0. By (7.3) p_k(w) is the determinant of w - J_k, where J_k is the part of J with the first k rows and columns. The last 9 rows and columns of J have entries >= (β-)^(1/2)(n - 7)/2 next to the diagonal, since b_k >= β- k^2/4. The matrix of order 9 with the entries 1 next to the diagonal has the largest eigenvalue 2 cos(pi/10). So, by the theorem of Perron and Frobenius, the largest eigenvalue of J is at least (β-)^(1/2)(n - 7)cos(pi/10), and

**(12.4)** for r >= ηn the largest eigenvalue of J is larger than ηn.

This is checked with cos^2(pi/10) = (5 + 5^(1/2))/8; the number is above 0.866 n. Suppose now that r_n <= ηn. Let r > ηn. Then t < 2 + s_n, and W_k^(0)(0) > 0 for k <= n by section 4, because s_n <= s_k. By Lemma 1 (as in the proof of Lemma 2) R_k(0) > 0 for k <= n. So p_k(r) > 0 for k <= n + 1, all leading principal minors of r - J are positive, and the largest eigenvalue of J is less than r. J depends continuously on r, because f_1 and its derivatives do by (7.1) and the W_k are positive at the stage 1. For r -> ηn we see that for r = ηn the largest eigenvalue is at most ηn. This contradicts (12.4). So r_n > ηn, which proves (12.1).

## 13. End of the proofs

**Proposition.** For every n >= 3, (P_n) holds for all t with 2 <= t <= 2 + s_n. And s_n < s_(n-1) for n >= 4.

*Proof.* For n <= 14 this is section 5. Let n >= 15. For t = 2 use (4.1). Let 2 < t <= 2 + s_n. Then (H) holds by (11.3) and (12.1). If t < 2 + s_n, then W_k^(0)(0) > 0 for k <= n by section 4, since s_n <= s_k, and Lemma 2 gives (P_n).

Let t = 2 + s_n, so r = r_n. By continuity W_k^(0)(0) >= 0 for k <= n, and W_n^(0)(0) = 0 because A_n(-s_n) = 0. Let P_k = p_k(r) for the stage 1 and x = 0; these are real numbers and continuous functions of r. By Lemma 1 (its formula with Re(p_(k+1) conj p_k)) W_k^(0)(0) is a positive number times P_k P_(k+1). Let j be the least k with W_k^(0)(0) = 0. As P_0 = 1, we have P_1, ..., P_j > 0 and P_(j+1) = 0. If j < n, then P_(j+2) = r P_(j+1) - b_(j+1) P_j = -b_(j+1) P_j < 0 by (7.3). But for t < 2 + s_n all P_k with k <= n + 1 are positive, and so P_(j+2) >= 0 in the limit, a contradiction. So j = n, and Lemma 2 gives (P_n). Moreover W_(n-1)^(0)(0) > 0, so A_(n-1)(-s_n) != 0. With s_n <= s_(n-1) this is s_n < s_(n-1). QED

**Theorem 1.** By (3.1) t_n <= 2 + s_n. By the Proposition and (6.1), t = 2 + s_n is good. So t_n = 2 + s_n. QED

**Theorem 2.** (This argument is written out by hand only; no program checks it and it has no certificate.) As 2 + s_n = 2 cosh(pi/r_n), it is enough to show that r_n/n tends to 1. We use the recursion for x = 0 of section 12 for r >= ηn. At the start β+ and β- are 1 + O(1/n). In one step β+ - β- grows at most by C(β+ - β-)q_l + C q_l^(1/2)/ρ with a constant C, because ε and g stay below fixed numbers smaller than 1 (for n >= 100 they are bounded by the numbers for N = 100). The sum of the q_l over all l is bounded, and the sum of the q_l^(1/2)/ρ is O(1/n). So at the stage 1

  4 b_k/(k(k+1)) = 1 + O(1/n), uniformly for 1 <= k <= n and r >= ηn.

Hence the largest eigenvalue of J, which is at most twice the largest b_k^(1/2), is at most n(1 + O(1/n)). Taking the last L = floor(n^(1/2)) rows in place of 9, it is at least n(1 - o(1)), uniformly in r >= ηn. Let η < h < 1. If r_n <= hn, then as at the end of section 12 the largest eigenvalue of J for r = hn is at most hn, which is false for large n. So r_n > hn for large n. Let h > 1. For large n the largest eigenvalue is less than hn <= r for all r >= hn, so r - J is positive definite, P_1, ..., P_(n+1) > 0, and W_k^(0)(0) > 0 for k <= n. So A_n(2 - t) > 0 for all t with 2 < t <= 2 cosh(pi/(hn)), and r_n < hn. QED

**Theorem 3.** If Bv = 0, Av = a_1 v and v != 0, then 0 = v*Bv = (2 + t) a_1^2 v*Xv, so X is not positive definite.

For the converse we first show that K_t(x) is positive definite for distinct x_1, ..., x_m, m <= n. For n = 2 this is f(0) > f(x) > 0 for x != 0. Let n >= 3. For 2 <= t <= t_n it is (6.1). For t < 2 it follows from section 2 with 2 in place of t and t in place of t': K_t is the sum of K_2, which is positive definite, and of matrices >= 0.

Let a_1 < ... < a_m be the distinct eigenvalues of A (as in section 1, a_i = e^(x_i)), and v = v_1 + ... + v_m with v_i in the eigenspace of a_i. Then v_i* X v_j = κ_ij v_i* B v_j with κ_ij = 1/(a_i^2 + a_j^2 + t a_i a_j). The matrix κ = [κ_ij] is positive definite by what we have shown, so κ - δI >= 0 for some δ > 0. The matrix G = [v_i* B v_j] is >= 0. As the sum of the entries of an entrywise product of two matrices >= 0 is >= 0, v*Xv >= δ (v_1* B v_1 + ... + v_m* B v_m). If v*Xv = 0, then B v_i = 0 for all i. If v != 0, some v_i != 0 is an eigenvector of A in the null space of B. So if there is none, X is positive definite. QED

*Remark.* For t < t_n Theorem 3 does not need the long part of the proof. Take a good t* > t and δ = (t* - t)/2. By section 2, K_t is the sum of δ^m K_t*^(m+1) (entrywise powers), all >= 0. If p* K_t p = 0, then p*[G(f_t*(x_i - x_j))]p = 0 for every polynomial G with G(0) = 0. As 0 < f_t*(x) < f_t*(0) for x != 0, we can take G = 1 at f_t*(0) and G = 0 at 0 and at the other values, and get p = 0.

**Theorem 4.** With x = e^u and y = e^v the kernel is e^(-u-v) f(u - v)/2 with f = 1/(cosh + c), so we may take f(u - v). If it is totally positive of order n, then the matrices K_t(x), t = 2c, have only principal minors >= 0. So they are positive semidefinite, t is good and 2c <= t_n = 2 + s_n. If 2c <= 2 + s_n, then all minors of order at most n are positive by the Proposition and (6.1). QED

For 2c < 2 + s_n the minors stay positive, after division by the differences, when nodes merge. For 2c = 2 + s_n this fails when all x_i and all y_j merge into the same point, because W_n(0) = 0.

## 14. What the programs check

- verify.py: the certificate of section 5 for 3 <= n <= 14, from the alternating sign matrices, and matrices that show t_n < t for t a little above 2 + s_n, n <= 8.
- verify_chain.py: the numbers of sections 11 and 12.
- check_lemmas.py, from the definitions: the counts of ASMs; (2); the remark in section 4; the signs of W_k, the total positivity and the criterion of Theorem 3 at t_3 = 8 and t_4 = 4 with fractions; (7.2), Lemma 1, (8.1) and Lemma 3 at random points, with the f_l computed from (7.1); the order in Schoenberg's theorem for l = 1 and 2 by random minors; the bounds (11.1) against the true α_k and b_k for n = 15 at the stages 3 and 1; the bounds of (12.3) against the true b_k for n = 100, r = 84.
- Not checked by program: Lemma A, the limits in the proof of Lemma 3, the estimates of section 12 between the stages n + 6 and N + 6 for n > N as inequalities, and Theorem 2 as a limit.

The numbers α_k and b_k seem to satisfy α_k <= (k+1)T and b_k <= k(k+1)/4 at every stage. With a proof of this the long computation of section 11 would become much shorter. We have none.
