# Proof: when the steps 1 + D^2/(2 pi k)^2 turn a closed curve into an ellipse

The conjecture is on p. 65 of W. Schuster, "Die Transformation einer geschlossenen Kurve in eine Ellipse", Elem. Math. 53 (1998) 61-72, called [S] below. STATEMENT.md has the quotations.

## 0. Conventions

A curve is a 1-periodic function z: R -> C. D is the derivative by t, e_l(t) = exp(2 pi i l t), and a_l is the l-th Fourier coefficient of z. For k >= 1

  P_k = 1 + D^2/(2 pi k)^2.

For a finite set S of whole numbers k >= 2 let T_S be the product of the P_k with k in S; the P_k commute, so the order plays no part in T_S. T_m is T_S for S = {2, ..., m}, and T_1 is the identity. [S] studies z_m = T_m z. If all steps are to be applied, z must have derivatives of every order; so curves are C^infinity from here on, if nothing else is said. The **ellipse part** of z is

  Ez = a_0 + (1/2)(a_1 e_1 + a_(-1) e_(-1)).

It is an ellipse, a segment run through twice, or a point, and it is the limit that [S] expects. Since P_k e_l = (1 - l^2/k^2) e_l, the l-th coefficient of T_S z is a_l times the product of 1 - l^2/k^2 over k in S. For l >= 1 put

  c(l, S) = prod_(k in S) |1 - l^2/k^2|, and c(l, m) = c(l, {2, ..., m}).

c(l, S) = 0 exactly if l is in S. Sets S_1, S_2, ... **exhaust** if they are finite, each is contained in the next, and their union is {2, 3, 4, ...}. Convergence "as distributions" means convergence of the integrals against each smooth function with compact support; this is the weakest usual meaning, and uniform convergence implies it. For 1-periodic functions it is the same to test with smooth 1-periodic functions.

**(1)** If S_1, S_2, ... exhaust and T_(S_j) z converges as distributions, then the limit is Ez.

Proof. The coefficient at l = 0 is always a_0. At l = 1 and l = -1 it is a_l times a product that tends to prod_(k >= 2) (1 - 1/k^2) = 1/2. For |l| >= 2 it is 0 as soon as |l| is in S_j. A distribution is determined by its Fourier coefficients. QED

**Arc length.** A closed curve of length L with the arc length s as its parameter is an L-periodic function of s, and [S], p. 72, uses the steps 1 + (L D_s)^2/(2 pi k)^2. With t = s/L these are the P_k. So everything below holds for the arc-length parameter when t stands for s/L.

## 1. A straight piece never changes

**Theorem 1.** (a) Let z be a C^infinity closed curve with z(t) = u + v t on an open interval I, v != 0. Then T_S z = z on I for every S, and for no exhausting sequence does T_(S_j) z converge, not even as distributions. This covers every regular C^infinity closed curve that contains a straight piece, in its arc-length parameter.
(b) If numbers C_j, d_j are such that C_j T_(S_j) z + d_j converges as distributions, the limit is a constant.
(c) The sets T_(S_j) z(R) do not converge in the Hausdorff distance to an ellipse with two positive axes.
(d) There are also divergent examples that are strictly convex, regular, simple C^infinity closed curves.

*Proof.* (a) On I we have D^2 z = 0, so P_k z = z on I, and z = u + v t on I also holds for P_k z in place of z. So T_S z = z on I. If T_(S_j) z converges, the limit is Ez by (1), and on I it is u + v t. Both Ez and u + v t are entire functions of t, so they agree on all of R. But Ez is bounded on R and u + v t is not, as v != 0. In the arc-length parameter a straight piece is run through with a constant velocity, of length 1 in s and of length L in t = s/L.

(b) On I the functions C_j (u + v t) + d_j converge as distributions. Testing with a function that has integral 0 and for which the integral of t times it is not 0 shows that C_j converges, to C say. For l != 0 the coefficients of the limit w are those of C Ez, by the computation for (1). So w - C Ez is constant, and w - C v t is constant on I. So C (Ez - v t) is constant on I, hence on R, and as before C = 0. So w is constant.

(c) Every set T_(S_j) z(R) contains the segment z(I), so a limit K in the Hausdorff distance contains it too. An ellipse with two positive axes contains no segment.

(d) Let g be a real C^infinity 1-periodic function with mean 1 that vanishes on an open interval J. If T_(S_j) g converged, the limit Eg would vanish on J, because T_S g = 0 there. Eg is a trigonometric polynomial, so it would vanish everywhere, but its mean is 1. So T_(S_j) g diverges for every exhausting sequence.   (2)
Put z = A e_1 + g with A > 0. T_(S_j) (A e_1) converges, so T_(S_j) z diverges. For large A the curve z is regular, its tangent z' = 2 pi i A e_1 + g' turns once around 0 in a period, and Im(conj(z') z'') = (2 pi)^3 A^2 + O(A) is positive, so its curvature is positive. A regular closed curve with positive curvature whose tangent turns once is simple and strictly convex. QED

Regular C^infinity closed curves with straight pieces exist. Take a C^infinity function kappa >= 0 on R with period 1/4 and integral pi/2 over a period that vanishes on an interval, let theta be an antiderivative, and let z be an antiderivative of exp(i theta). Then theta(s + 1/4) = theta(s) + pi/2, so the four differences z(s + (j+1)/4) - z(s + j/4), j = 0, 1, 2, 3, are i^j times the first one; their sum is 0, and z has period 1.

## 2. The steps in the natural order

Let rho = (1 + sqrt 2)^2 = 3 + 2 sqrt 2 = 5.828... and sigma_0 = log(1 + sqrt 2)/pi = 0.28055..., so that exp(2 pi sigma_0) = rho.

**Theorem 2.** Let z be a C^infinity closed curve.
(a) If z extends to a holomorphic function on |Im t| < sigma for some sigma > sigma_0, then T_m z tends to Ez uniformly, together with all derivatives.
(b) T_m z converges as distributions if and only if there are C, N with |a_l| <= C |l|^N rho^(-|l|) for all l != 0. In particular z then extends to a holomorphic function on |Im t| < sigma_0.
(c) If |a_l| <= C rho^(-|l|) for all l, then T_m z tends to Ez uniformly.

Satz 2 of [S] says that T_m z converges uniformly if z(t) = f(e_1(t)) with f holomorphic on a region that contains the closed ring e^(-2) <= |w| <= e^2. By (a), e^2 = 7.389... may be replaced by rho = 5.828..., because a region that contains a closed ring contains a slightly larger one. By (b) it may be replaced by no smaller number: for a_l = r^|l| with 1/rho < r < 1 the curve is real-analytic, f is holomorphic for r < |w| < 1/r, and T_m z diverges.

*Proof.* **The coefficients.** For 1 <= m < l

  prod_(k=1)^m (l^2 - k^2) = [(l-1)!/(l-m-1)!] [(l+m)!/l!] = (l+m)!/((l-m-1)! l).

Divide by l^2 - 1 and by (m!)^2:

  c(l, m) = t_m (l - m)/(l (l^2 - 1)), where t_m = (l+m)!/((l-m)! m! m!).   (3)

*Upper bound.* Let p = sqrt 2 - 1. Then 2p + p^2 = 1. The number t_m is a multinomial coefficient, and t_m p^m p^m (p^2)^(l-m) is one of the terms in the expansion of (p + p + p^2)^(l+m) = 1. So t_m <= p^(-2l) = rho^l, and

  c(l, m) <= rho^l/(l^2 - 1) for 1 <= m < l.   (4)

*Lower bound.* t_m = binom(l, m) binom(l+m, m), and the sum of t_m over 0 <= m <= l is the value P_l(3) of the Legendre polynomial. By Laplace's integral it is (1/pi) int_0^pi (3 + 2 sqrt 2 cos phi)^l dphi. For 0 <= phi <= l^(-1/2) we have 3 + 2 sqrt 2 cos phi >= rho - sqrt 2 phi^2 >= rho (1 - sqrt 2/(rho l)), and the l-th power of the last bracket is at least 1 - sqrt 2/rho > 3/4. So

  t_0 + t_1 + ... + t_l >= (3/(4 pi)) l^(-1/2) rho^l.   (5)

Here t_0 = 1 and t_l = binom(2l, l) <= 4^l. As 4 < rho, for all large l there is an m = m(l) with 1 <= m <= l - 1 and t_m >= c' l^(-3/2) rho^l, with a constant c' > 0, and by (3)

  c(l, m(l)) >= c' l^(-9/2) rho^l.   (6)

**(a)** z is bounded on |Im t| <= sigma' for each sigma' < sigma. Take sigma_0 < sigma' < sigma and shift the path of integration: |a_l| <= C R^(-|l|) with R = exp(2 pi sigma') > rho. The function T_m z - Ez has the coefficient 0 for l = 0 and for 2 <= |l| <= m. For l = 1, -1 it is a_l times prod_(k=2)^m (1 - 1/k^2) - 1/2, which tends to 0. For |l| > m it is at most C (rho/R)^|l| by (4). The sum of |2 pi l|^s (rho/R)^|l| over |l| > m tends to 0 for every s.

**(c)** In the same way the coefficients with |l| > m are at most C/(l^2 - 1), and the sum of these over |l| > m tends to 0.

**(b)** Let |a_l| <= C |l|^N rho^(-|l|). By (4) the coefficients of T_m z are at most C'(1 + |l|)^N, with C' independent of m, and each of them converges as m grows. The coefficients of a smooth periodic test function decrease faster than every power of |l|, so the integrals converge, by dominated convergence of the sum over l. For the converse let T_m z converge as distributions. By the uniform boundedness principle the distributions T_m z are bounded in one fixed order: there are C, N such that the l-th coefficient of T_m z is at most C (1 + |l|)^N for all l and m. For large l take m = m(l) from (6): |a_l| and |a_(-l)| are at most C' l^(N+5) rho^(-l). Then the Fourier series of z converges locally uniformly on |Im t| < sigma_0. QED

## 3. Ellipses in the arc-length parameter

For 0 < b < 1 let K(b) and E(b) be the complete elliptic integrals with the modulus b, that is, the integrals over (0, pi/2) of (1 - b^2 sin^2)^(-1/2) and (1 - b^2 sin^2)^(1/2), and b' = sqrt(1 - b^2).

**Theorem 3.** Let b* be the solution of (K(b) - E(b))/(4 E(b')) = sigma_0 in (0, 1); there is exactly one, b* = 0.96862... Let z be an ellipse with the ratio b < 1 of its axes, in its arc-length parameter. If b < b*, then T_m z diverges, even as distributions. If b = b*, then T_m z tends to Ez uniformly. If b > b*, it does so with all derivatives.

So in the arc-length parameter the procedure fails even for ellipses, unless they are close to a circle. (For a circle, b = 1, only the coefficients at l = 0 and l = 1 or l = -1 are not 0, and T_m z converges trivially.)

*Proof.* We may take z(phi) = cos phi + i b sin phi. Put w(phi) = sin^2 phi + b^2 cos^2 phi, so that ds/dphi = sqrt(w), and let L be the length. As w = 1 - b'^2 cos^2 phi, L = 4 E(b').

**The number h.** For real y, w(iy) = g(y) = b^2 cosh^2 y - sinh^2 y. Let y_0 = artanh b. Then g > 0 for |y| < y_0, g(y_0) = 0, and g < 0 for |y| > y_0. Let H(y) = int_0^y sqrt(g) for |y| <= y_0, and h = H(y_0). With tanh y = b sin theta we get g = b^2 cos^2 theta/(1 - b^2 sin^2 theta) and dy = b cos theta dtheta/(1 - b^2 sin^2 theta), so

  h = int_0^(pi/2) b^2 cos^2 theta (1 - b^2 sin^2 theta)^(-3/2) dtheta = K(b) - E(b),   (7)

since b^2 cos^2 theta = (1 - b^2 sin^2 theta) - b'^2 and int_0^(pi/2) (1 - b^2 sin^2)^(-3/2) = E(b)/b'^2.

**The number b*.** Write K, E for K(b), E(b) and K', E' for K(b'), E(b'). From dK/db = (E - b'^2 K)/(b b'^2) and dE/db = (E - K)/b one gets d(K - E)/db = b E/b'^2 and dE'/db = b (K' - E')/b'^2. So

  d/db [(K - E)/(4E')] = b [E E' - (K - E)(K' - E')]/(4 b'^2 E'^2) = b [E K' + E' K - K K']/(4 b'^2 E'^2) = pi b/(8 b'^2 E'^2) > 0,   (8)

by Legendre's relation E K' + E' K - K K' = pi/2. So h/L increases with b. It tends to 0 for b -> 0 and to infinity for b -> 1. So h = sigma_0 L has exactly one solution b*, and h < sigma_0 L exactly for b < b*.

**b < b*.** Write Z(s) for z as a function of the arc length. Suppose that T_m z converges as distributions. By Theorem 2 (b), with t = s/L, Z extends holomorphically to |Im s| < sigma_0 L, a strip that contains the segment from -ih to ih. Near the real line Z(s(phi)) = z(phi), and s(phi) = int_0^phi sqrt(w) is holomorphic near the open segment from -i y_0 to i y_0, with s(iy) = i H(y). So Z(s(phi)) = z(phi) holds near this segment, and Z'(s(phi)) = z'(phi)/sqrt(w(phi)) there. At phi = -iy we have z'(phi) = -sin phi + i b cos phi = i (sinh y + b cosh y), which stays away from 0 as y -> y_0, while sqrt(w) = sqrt(g(y)) -> 0. So Z' is unbounded near -ih, a contradiction.

**b >= b*.** We show that Z extends to a bounded holomorphic function on |Im s| < h.   (9)
Then a shift of the path of integration gives |a_l| <= C exp(-2 pi |l| h/L), since (9) allows every height below h with the same bound. For b = b* this is |a_l| <= C rho^(-|l|), and Theorem 2 (c) applies. For b > b* we have h/L > sigma_0, and Theorem 2 (a) applies.

*Proof of (9).* We have w(phi) = (1 + b^2)/2 - (1 - b^2)/2 cos 2 phi. So w(phi) is a real number <= 0 only if cos 2 phi is real and at least (1 + b^2)/(1 - b^2) = cosh 2 y_0, that is, only if phi = k pi + i y with k whole and |y| >= y_0. Let G be the plane without these half-lines. G is simply connected, and on G we take the root sqrt(w) with positive real part. Let S(phi) = int_0^phi sqrt(w) on G. S extends the arc length, S(phi + pi) = S(phi) + L/2, and Re S' > 0 on G.

Let Q = {0 < Re phi < pi}. Q is convex, so S is one-to-one on Q. We need the values of S at the boundary of Q. On the left side S(iy) = i H(y) for |y| <= y_0. For y > y_0, as phi = x + iy with x -> 0+, Im cos 2 phi = -sin 2x sinh 2y < 0, so Im w > 0 and sqrt(w) tends to i sqrt(|g(y)|). So S extends continuously to the closed strip, with S(iy) = ih - int_(y_0)^y sqrt(|g|) for y > y_0: these values lie on the half-line to the left of ih. By symmetry (S(conj phi) = conj S(phi)) the values for y < -y_0 lie on the half-line to the left of -ih. By S(pi - conj phi) = L/2 - conj S(phi) the values on the right side Re phi = pi have real part >= L/2. At the two ends of Q, |S| tends to infinity: for Im phi -> +infinity, w = -(1 - b^2)/4 e^(-2 i phi) (1 + O(e^(-2 Im phi))), so S(phi) = C_1 e^(-i phi) + O(1) with C_1 != 0, uniformly in Q, and the same holds at the other end by symmetry.

Let R_0 = {0 < Re s < L/2, |Im s| < h}. The set S(Q) is open and contains the real interval (0, L/2). It is also closed in R_0: if S(phi_n) tends to a point of R_0, then the phi_n are bounded, and a limit point phi of them lies in Q, because the values of S on the two sides of Q are not in R_0; so S(phi) is that point. R_0 is connected, so R_0 is contained in S(Q). Let Phi: R_0 -> Q be the inverse of S. It is holomorphic, and its values have bounded imaginary parts, because |S| -> infinity at the ends of Q.

Phi extends over the segment Re s = 0, |Im s| < h: let |y_1| < y_0. Near i y_1 the function S has a local inverse Phi_1, as S' = sqrt(g(y_1)) > 0. It maps the imaginary axis to the imaginary axis, and for s near i H(y_1), Re s > 0 holds exactly if Re Phi_1(s) > 0. So for such s the point Phi_1(s) is in Q, and Phi_1 = Phi because S is one-to-one on Q. Now put Phi(s + L/2) = Phi(s) + pi. At the segment Re s = L/2 the function Phi_1(s - L/2) + pi is a local inverse of S; for Re s > L/2 it is Phi(s - L/2) + pi, and for Re s < L/2 it has values in Q, so it is Phi(s). So Phi is holomorphic on the strip |Im s| < h, its imaginary part is bounded, and it is the inverse of the arc length on the real line. Z(s) = cos Phi(s) + i b sin Phi(s) is the function of (9). QED

## 4. The steps in another order

Let omega: [1, infinity) -> (0, infinity) satisfy

 (i) phi(x) = omega(e^x) is nondecreasing and convex on [0, infinity);
 (ii) omega(t)/t is nonincreasing.

Let C(omega) be the class of the C^infinity closed curves with sup_(l != 0) |a_l| |l|^N exp(omega(|l|)) < infinity for every N.

**Theorem 4.** The following are equivalent.
(a) There is an enumeration k_1, k_2, ... of {2, 3, 4, ...} such that, for every z in C(omega), P_(k_n) ... P_(k_1) z tends to Ez uniformly with all derivatives.
(b) There are sets S_1, S_2, ... that exhaust such that T_(S_j) z converges as distributions for every z in C(omega).
(c) The integral of omega(t)/t^2 over [1, infinity) is infinite.

(c) is the Denjoy-Carleman condition for these classes, and it says that C(omega) is quasi-analytic.

*(a) => (b):* take S_j = {k_1, ..., k_j}.

*(b) => (c).* Let the integral in (c) be finite. Put eps(t) = omega(t)/t + t^(-1/2). It is nonincreasing and the integral of eps(t)/t is finite, so eps(t) -> 0. Let r_n = e eps(n)/n. The sum of the r_n is finite. Choose n_0 >= 2 with r_(n_0) + r_(n_0+1) + ... < 1/4 and eps(n_0) <= 1. Let g be the density of the sum of independent random numbers, one for each n >= n_0, uniformly distributed on [-r_n/(2 pi), r_n/(2 pi)]. It lives in (-1/8, 1/8), and

  ghat(y) = int g(t) exp(-2 pi i y t) dt = prod_(n >= n_0) sin(r_n y)/(r_n y).

Each factor is at most 1/(r_n |y|) and at most 1 in absolute value. So ghat decreases faster than every power, and g is C^infinity. Let y >= n_0. For whole n with n_0 <= n <= y eps(y), a number that is at most y, we have r_n y = e eps(n) y/n >= e eps(y) y/n >= e. There are at least y eps(y) - n_0 such n, so |ghat(y)| <= e^(n_0) exp(-y eps(y)) = e^(n_0) exp(-omega(y) - sqrt y). The curve z(t) = sum_n g(t + n) has the coefficients a_l = ghat(l). So z is in C(omega). It vanishes for 1/8 < t < 7/8 and has mean 1. By (2), T_(S_j) z diverges for all sets that exhaust, and (b) fails. (This way of building g is classical and is usually named after Ingham.)

*(c) => (a).* Let phi' be the right derivative of phi. It is nonnegative and nondecreasing, and (ii) says that e^(-x) phi(x) is nonincreasing, so

  phi' <= phi, and e^(-x) phi'(x) <= e^(-x) phi(x) <= phi(0).

Let dphi' be the measure on (0, infinity) with dphi'((x, y]) = phi'(y) - phi'(x). With t = e^x, (c) says that the integral of phi(x) e^(-x) over [0, infinity) is infinite. Integrating by parts twice, with boundary terms that are bounded by the line above, we get

  int_((X, infinity)) e^(-x) dphi'(x) = infinity for every X >= 0.   (10)

**Step 1, a density.** Put G(x) = int_0^x log|1/s^2 - 1| ds. Then

  G(x) = (1+x) log(1+x) - (1-x) log|1-x| - 2x log x,   (11)

and the power series of the logarithm gives

  G(x) = 2x (1 + log(1/x)) - sum_(j >= 1) x^(2j+1)/(j (2j+1)) for 0 < x <= 1, and G(x) = sum_(j >= 1) x^(1-2j)/(j (2j-1)) for x >= 1.

As the sum of 1/(j(2j+1)) is 2 - 2 log 2 < 2 and that of 1/(j(2j-1)) is 2 log 2 < 2,

  G >= 0, G(x) <= 2x (1 + log(1/x)) for x <= 1, G(x) <= 2/x for x >= 1.   (12)

Let B >= 2 be a whole number and X_0 = log B. By (10) there is a measure nu on the open half-line (X_0, infinity) with total mass 1 and bounded support and with nu <= (1/16) e^(-x) dphi'(x): restrict the right side to a bounded interval on which its mass is at least 1, and multiply by a constant. Put F(t) = nu({x > log t}) for t >= 1. Then F is nonincreasing, 0 <= F <= 1, F = 1 on [1, B], and F = 0 from some point on. For whole l >= 2 let

  I(l) = int_1^infinity F(t) log|l^2/t^2 - 1| dt.

By Fubini's theorem and t = l s, I(l) = int l [G(e^x/l) - G(1/l)] dnu(x) <= int l G(e^x/l) dnu(x). Let X = log l. By (12), the part x <= X is at most

  (1/8) int_((X_0, X]) (1 + X - x) dphi'(x) = (1/8) [phi'(X) - phi'(X_0) + int_(X_0)^X (phi'(x) - phi'(X_0)) dx] <= (1/8) [phi'(X) + phi(X)] <= phi(X)/4

(and 0 if X <= X_0), and the part x > X is at most

  (1/8) e^(2X) int_((X, infinity)) e^(-2x) dphi'(x) <= (1/4) e^(2X) int_X^infinity e^(-2x) phi'(x) dx <= (1/4) e^(2X) e^(-X) phi(X) int_X^infinity e^(-x) dx = phi(X)/4,

where the first inequality drops the term -e^(-2X) phi'(X) of an integration by parts, and the second uses phi' <= phi and that e^(-x) phi(x) is nonincreasing. Together

  I(l) <= omega(l)/2 for all l >= 2.   (13)

**Step 2, a set.** Let V(t) = int_1^t F and S = {k >= 2: floor V(k) > floor V(k-1)}. S is finite, because V is constant from some point on. For k <= B we have V(k) = k - 1, so S contains 2, ..., B. We claim

  c(l, S) <= e^2 l^17 exp(I(l)) for every whole l >= 2 that is not in S.   (14)

This uses only that F is measurable with values in [0, 1] and has bounded support. Since F <= 1, floor V(k) - floor V(k-1) is 0 or 1. So the number n(t) of elements of S in [1, t] is floor V(floor t), and u(t) = n(t) - V(t) has |u| <= 2 and u(1) = 0. Let g(t) = log|l^2/t^2 - 1|, so that log c(l, S) is the sum of g over S. No element of S lies in the interval from alpha = l - 1/2 to beta = l + 1/2.
On [1, alpha] g is decreasing, with g(1) = log(l^2 - 1) <= 2 log l and |g(alpha)| <= log l, because exp(g(alpha)) = (l - 1/4)/(l - 1/2)^2 lies between 1/l and 1. So

  |sum_(k in S, k < l) g(k) - int_1^alpha F g dt| = |g(alpha) u(alpha) - int_1^alpha u dg| <= 2 log l + 2 (3 log l) = 8 log l.

On [beta, infinity) g is increasing and tends to 0, and |g(beta)| <= log(2l) <= 2 log l, because exp(g(beta)) = (l + 1/4)/(l + 1/2)^2 lies between 1/(2l) and 1. So the difference of the sum over k > l and the integral is at most 2 |g(beta)| + 2 |g(beta)| <= 8 log l.
On [alpha, beta], |g(t)| <= |log|l - t|| + |log((l + t)/t^2)|. The integral of the first term is 1 + log 2, and the second is at most log l, because (l + t)/t^2 lies between 1/l and l there. Adding the three parts, log c(l, S) <= I(l) + 17 log l + 1 + log 2, which gives (14).

With (13),

  c(l, S) <= e^2 l^17 exp(omega(l)/2) for every whole l >= 2 that is not in S.   (15)

**Step 3, one element after the other.** Let S be contained in S', both finite, and add the elements of S' \ S to S one at a time in **decreasing** order. Let S'' be one of the sets on the way, l >= 2 and l not in S''. Then

  l is not in S and c(l, S'') <= c(l, S), or l is not in S' and c(l, S'') <= c(l, S').   (16)

Let x be the last element added, so S'' consists of S and of the elements of S' that are at least x. The factor |1 - l^2/k^2| is at least 1 for k <= l/sqrt 2 and at most 1 for k >= l/sqrt 2. If x > l/sqrt 2, all added elements have factors at most 1, so c(l, S'') <= c(l, S), and l is not in S. If x <= l/sqrt 2, then l > x; so l is not in S', as it would be in S'' otherwise. The elements of S' that are not in S'' are smaller than x, so their factors are at least 1, and c(l, S'') <= c(l, S').

**Step 4, the order.** Let S_0 be empty. Given S_j, let B_j be a whole number >= 2 + j that is larger than all elements of S_j, and let S_(j+1) be the set of steps 1 and 2 for B = B_j. It contains 2, ..., B_j and so S_j. The sets S_1, S_2, ... exhaust. Write down the elements of S_1, then those of S_2 \ S_1, then those of S_3 \ S_2 and so on, each of these blocks in decreasing order. This is the enumeration k_1, k_2, ...

Let z be in C(omega) and let S'' = {k_1, ..., k_n} with S_j contained in S'' contained in S_(j+1), j >= 1. T_(S'') z - Ez has the coefficient 0 at l = 0. At l = 1, -1 it is a_l times prod_(k in S'') (1 - 1/k^2) - 1/2, which tends to 0 as j grows, because S'' contains 2, ..., B_(j-1). For |l| >= 2 it is 0 if |l| is in S''. Otherwise |l| > B_(j-1), and by (16) and (15) it is at most

  e^2 |l|^17 exp(omega(|l|)/2) |a_l| <= C_N |l|^(17 - N) for every N.

Multiplied with |2 pi l|^s and summed over |l| > B_(j-1) this tends to 0 as j grows, for every s. So T_(S'') z tends to Ez with all derivatives. QED

**Corollary 5.** There is one enumeration k_1, k_2, ... of {2, 3, 4, ...} such that P_(k_n) ... P_(k_1) z tends to the ellipse part Ez, uniformly with all derivatives, for every real-analytic closed curve z, and so also for every regular real-analytic closed curve in its arc-length parameter. In the natural order this is false (Theorems 2 and 3). No enumeration works for all C^infinity closed curves (Theorem 1).

*Proof.* Take omega(t) = t/(2 + log t). Then phi(x) = e^x/u with u = 2 + x, phi' = e^x (u - 1)/u^2 > 0 and phi'' = e^x (u^2 - 2u + 2)/u^3 > 0. omega(t)/t is decreasing, and the integral of 1/(t (2 + log t)) is infinite. A real-analytic z has |a_l| <= C exp(-delta |l|) with some delta > 0 and lies in C(omega). For a regular real-analytic closed curve the arc length is a real-analytic function of the parameter with a positive derivative, so the curve is real-analytic in its arc length. QED

## 5. Remarks

1. Satz 1 of [S], on polygons with an odd number of corners, says that the order of the steps does not matter. It does not matter for curves with finitely many Fourier coefficients either. By Corollary 5 it does matter for real-analytic curves.
2. The order of step 4 is of no practical use. For omega(t) = t/(2 + log t) the density of (1/16) e^(-x) dphi' is less than 1/(16 u). So at most half of the mass of nu lies in u <= 2 e^8, already for B = 2, and F >= 1/2 up to exp(2 e^8 - 2), a number with more than 2000 digits. So already the first block contains numbers of that size. For a smaller class a short order can be written down: result.json has one of 155 steps for the curve with a_l = 5^(-|l|).
3. T_S z(t_0) is a combination of derivatives of z at the one point t_0. So Theorem 4 says that a curve in a quasi-analytic class is found from its derivatives at one point by finite sums that do not depend on the curve. That is the theme of Carleman's reconstruction formula (T. Carleman, C. R. Acad. Sci. Paris 176 (1923) 64-65, and his book "Les fonctions quasi analytiques", 1926). Both are known to us from citations only, and nothing above uses them.
4. In the other direction, (c) => (a) proves that C(omega) is quasi-analytic if (c) holds. Let z in C(omega) vanish on an interval. Then so do all T_S z, hence Ez, so a_0 = a_1 = a_(-1) = 0. By (ii), omega(s + t) <= omega(s) + omega(t), so z e_n is in C(omega) too, for every whole n. So all a_l are 0.

## 6. What no program checks

check_lemmas.py computes both sides of (3), (4), (5), (7), (8), (11) to (14) and (16) on examples, the locality in (a) and (2), the coefficients of ellipses, the bound for ghat, and the derivatives in Corollary 5. No program reaches: the statements about convergence of infinite sequences in Theorems 1 to 4, which rest on the written estimates; the covering argument for (9), of which only the boundary values of S and the size of the coefficients are tested; (10); the existence of nu in general. The uniform boundedness principle, Laplace's integral, Legendre's relation and the theorem on closed curves with positive curvature are textbook facts.
