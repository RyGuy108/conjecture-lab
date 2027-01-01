# Proof: compact sets on the line whose gaps have rational equilibrium measure

The question is Problem 9 of G. Alpan, A. Goncharov, "Some open problems concerning orthogonal polynomials on fractals and related questions", Dolomites Res. Notes Approx. 10 (2017), special issue, arXiv:1612.00862v1, p. 7. The exact quotation is in STATEMENT.md.

## 0. Definitions and results

All sets K below are compact subsets of the real line, non-polar (of positive logarithmic capacity) and regular for the Dirichlet problem. The complement of K in the plane is connected. We write g_K for the Green function of the complement with pole at infinity, extended by 0 to K, and mu_K for the equilibrium measure. Let [alpha, beta] be the smallest interval that contains K. A **gap** of K is a component of [alpha, beta] \ K. The **position** of a gap is x = mu_K([alpha, c]) for a point c of the gap, and its **height** is the maximum of g_K on the gap. The **height function** h_K on (0, 1) has the value h at the position of a gap of height h, and the value 0 at all other points. (Lemma 1 shows that different gaps have different positions in (0, 1).)

For polynomials f_1, f_2, ... we write F_n = f_n o ... o f_1. **An inverse image F^(-1)(A) is always taken in the complex plane.** The source does not define the term polynomial generalized Julia set (it defines the Julia set of a sequence of rational functions on p. 2 and regular polynomial sequences on p. 3). We take the widest reading: a **polynomial generalized Julia set** is the Julia set of the sequence (F_n), that is, the complement of the largest open subset of the Riemann sphere on which (F_n) is a normal family, for polynomials f_n of degree at least 2. A real polynomial T of degree N >= 2 is **admissible** if it has N simple real zeros and N - 1 real critical points y with |T(y)| >= 1. The source asks, for K with mu_K([alpha, c]) rational for every real c outside K: is K necessarily a polynomial generalized Julia set, and is there a sequence of admissible polynomials for which F_n^(-1)[-1, 1] is a decreasing sequence of sets with intersection K?

**Theorem 1.** (a) There is a set K whose gaps have exactly the positions 1/3, 1/9, 1/27, ... . (b) There is a Cantor set K whose gaps have exactly the rational numbers in (0, 1) as their positions. In both cases K can be chosen such that it is not a polynomial generalized Julia set, not even without any condition on the polynomials except degree at least 2, and not the intersection of a decreasing sequence F_n^(-1)[-1, 1] for any admissible f_1, f_2, ... .

In both cases all numbers mu_K([alpha, c]) with c outside K are rational. So both questions have the answer **no**. The next theorem says for which sets the second one has the answer yes.

**Theorem 2.** For a set K the following are equivalent.

- (i) There are admissible polynomials f_1, f_2, ... for which F_n^(-1)[-1, 1] is a decreasing sequence of sets with intersection K.
- (ii) There are integers d_n >= 2 such that, with N_n = d_1 d_2 ... d_n, every gap position is an integer multiple of some 1/N_n, and for every n

  h_K(2j/N_n - x) = h_K(x) for all integers 1 <= j < N_n and all x with (j-1)/N_n < x < j/N_n.   (R_n)

If (ii) holds, the f_n in (i) can be chosen with degrees d_n.

So rational positions are necessary, and what is missing is a mirror symmetry of the heights in the first N_n intervals of length 1/N_n, for a chain of denominators N_n that divide each other.

**Facts from potential theory.** We use the following standard facts. The formula in (F1) is stated, for example, in A. Eremenko, P. Yuditskii, "Comb functions", arXiv:1109.1464v1, section 4, formulas (9) and (10), with a characterisation of g_K by boundary values that are 0 almost everywhere with respect to mu_K. That g_K is continuous and 0 on K is the regularity of K. The form (F2) is proved below.

- (F1) g_K is continuous on C, harmonic and positive off K, zero on K, and g_K(z) = integral of log|z - t| dmu_K(t) - log cap(K) for all z in C.
- (F2) Let K be a compact set in the plane and G >= 0 a continuous function on C that is zero on K, harmonic off K, with G(z) = log|z| + O(1) at infinity. Then K is non-polar and regular, and G = g_K if the complement of K is connected.

(F2) follows from the maximum principle. If K were empty or polar, G would extend to a harmonic function on C, because it is bounded near K, and a nonnegative harmonic function on C is constant. So K is non-polar, G - g_K is bounded and harmonic off K, also at infinity, and its boundary values are 0 except perhaps on a polar set, so it is 0. As G is continuous and 0 on K, K is regular.

## 1. The comb of a set

Let H be the open upper half-plane and S = {w : 0 < Re w < pi, Im w > 0}. For a function h on (0, 1) with values >= 0 for which {x : h(x) > e} is finite for every e > 0, let **the comb** Omega(h) be the set S without the slits {pi x + iy : 0 < y <= h(x)}, for all x with h(x) > 0. Because only finitely many slits reach a given height, Omega(h) is open. It is connected, since from every point of it one can go straight up beyond all slits.

**Lemma 1.** Let K be as in section 0, mu = mu_K and g = g_K.

- (a) The support of mu is K, and mu has no point masses. Different gaps have different positions, all in (0, 1). On each gap g has exactly one local maximum. For every e > 0 only finitely many gaps have height above e.
- (b) The function theta(z) = pi - (integral of arg(z - t) dmu(t)) + i g(z), z in H, arg in (0, pi), is analytic and maps H conformally onto Omega(h_K). It extends continuously to the closed half-plane, with Re theta(x) = pi mu((-infinity, x]) for real x.

*Proof.* (a) At a point mass t the integral of log|t - s| dmu(s) would be -infinity, but g(t) >= 0 by (F1). So there are none. Let I be an open interval without points of the support of mu. On I the function g(x) = integral of log|x - t| dmu(t) - log cap(K) has second derivative - (integral of (x - t)^(-2) dmu(t)) < 0. So g is strictly concave on I and has no local minimum there. As g >= 0, it has no zero in I, so I contains no point of K. This shows that the support is K, and that g has exactly one local maximum on a gap, since it is 0 at both ends. Between points of two different gaps there is a point of K, so an open interval that meets K, and it has positive mass. So the positions differ. In the same way there is mass to the left and to the right of each gap. If there are infinitely many gaps, their lengths tend to 0. As g is uniformly continuous on [alpha, beta] and 0 at the ends of the gaps, the heights tend to 0.

(b) With the branch of log(z - t) whose imaginary part arg(z - t) is in (0, pi), theta(z) = pi + i (integral of log(z - t) dmu(t) - log cap(K)), so theta is analytic in H and Im theta = g. Its derivative is theta'(z) = i times the integral of dmu(t)/(z - t), and Re theta'(z) = integral of Im z/|z - t|^2 dmu(t) > 0. For two different points of H the difference of the values of theta is the difference of the points times a mean of theta' over the segment between them, so theta is injective.

When z in H tends to a real x, arg(z - t) tends to 0 for t < x and to pi for t > x. As mu has no point mass, Re theta(z) -> pi - pi mu((x, infinity)) = pi mu((-infinity, x]), by dominated convergence. Together with the continuity of g this gives the continuous extension.

It remains to find U = theta(H). Clearly U is open and contained in S. The set theta(R) consists of points of [0, pi] (from K), of the slits {pi x + iy : 0 < y <= h_K(x)} (from the gaps, where g takes all values from 0 to the height), and of the two vertical sides of S (from x < alpha and x > beta). So S \ theta(R) = Omega(h_K).

U does not meet theta(R): suppose that theta(z_0) = theta(x) with z_0 in H and x real. A small disc round z_0 is mapped onto a neighbourhood of theta(x). This neighbourhood contains theta(x + ie) for all small e > 0. But x + ie is not in the disc, and theta is injective. This is a contradiction.

The finite boundary points of U lie in theta(R): let w = lim theta(z_n) be one, with z_n in H. As g(z) -> infinity for z -> infinity, the z_n are bounded, and we may assume z_n -> z*. If z* were in H, w = theta(z*) would be in the open set U. So z* is real and w = theta(z*).

So U is a nonempty subset of Omega(h_K) that is open and relatively closed in it. As Omega(h_K) is connected, U = Omega(h_K). QED

**Lemma 2.** Let h be a function on (0, 1) as in the definition of the comb. There is a set K with h_K = h, and it is unique up to maps z -> cz + d with c > 0.

*Proof of uniqueness.* Let K and K' both have the height function h. Then psi = theta_(K')^(-1) o theta_K is a conformal map of H onto itself. If z -> infinity in H, then g_K(z) -> infinity, so psi(z) -> infinity because g_(K') is bounded on bounded sets. So psi(z) = cz + d with c > 0. As the imaginary parts agree, g_(K')(cz + d) = g_K(z) in H, and by continuity and symmetry everywhere. The zero sets are K' and K.

*Proof of existence.* The map w -> -cos w is a homeomorphism of the closure of S onto the closed upper half-plane, conformal inside. It sends each slit to an arc in H with one end on (-1, 1), and the diameters of these arcs tend to 0 if there are infinitely many. Let D be the image of Omega(h). It is H without these arcs, and it contains all points of H with |w| > R for some R. D is simply connected, and its boundary in the sphere is a continuous image of a circle, because the diameters of the arcs tend to 0: go along the real line and infinity, and at the foot of each arc walk up and down the arc. So by Caratheodory's theorem a conformal map phi of H onto D extends continuously to the closures in the sphere. Near infinity the boundary of D is a piece of the circle R u {infinity} with D on one side of it. So phi^(-1), composed with a map of H onto the unit disc, extends analytically and injectively across this piece, by reflection. After composing with an automorphism of H we have phi(infinity) = infinity, no other boundary point goes to infinity, as the continued phi^(-1) is injective near infinity, and phi(z) = cz + O(1) near infinity with c > 0.

Let vartheta(z) be the point w of the closure of S with -cos w = phi(z). It is continuous on the closed half-plane and maps H conformally onto Omega(h). Put G = Im vartheta there and G(conj z) = G(z). From sinh(Im w) <= |cos w| <= cosh(Im w) we get G(z) = log|2 phi(z)| + o(1) = log|z| + O(1). Let K = {z : G(z) = 0}. It is a compact subset of R, because G > 0 on H.

G is harmonic off K. This is clear off the real line. Let x_0 be real with G(x_0) > 0. For real x near x_0 the point vartheta(x) is a boundary point of Omega(h), as phi(x) is one of D, with imaginary part above G(x_0)/2, so it lies on one of the finitely many slits that reach this height, or on a side of S. So Re vartheta takes finitely many values there, and by continuity it is a constant a. Then vartheta(z) for Im z >= 0 and 2a - conj(vartheta(conj z)) for Im z < 0 fit together to an analytic function near x_0 (Schwarz reflection), and its imaginary part is G.

By (F2), K is non-polar and regular and G = g_K. So vartheta and theta_K are analytic functions on H with the same imaginary part, and they differ by a real constant. The infimum of the real part is 0 for both, so they are equal. By Lemma 1, Omega(h_K) = theta_K(H) = Omega(h), and h_K = h, because a comb determines its slits. QED

(The map theta is known as the comb function or complex Green function of K; see Eremenko and Yuditskii, arXiv:1109.1464, sections 1 and 4. The proof is given because the regular case with these explicit statements is all that we need.)

## 2. Inverse images under polynomials

**Lemma 3.** Let L be a set as in section 0 with smallest interval [a, b], let r be a real polynomial of degree N >= 2, and suppose that K = r^(-1)(L) is a subset of the real line. Then K is as in section 0, and the following holds.

- (a) r^(-1)([a, b]) is the union of N intervals J_1, ..., J_N, in this order on the line and without common inner points. Each is mapped by r homeomorphically onto [a, b], neighbours in opposite directions. The N - 1 critical points of r are real, and at each of them r <= a or r >= b.
- (b) mu_K(J_i) = 1/N for every i. A gap of K either lies in the interior of some J_i or is the open interval between J_i and J_(i+1) for some i; in the second case its position is i/N, and in the first case its position lies strictly between (i-1)/N and i/N.
- (c) If r increases on J_i, then h_K((i-1+s)/N) = h_L(s)/N for 0 < s < 1; if r decreases on J_i, then h_K((i-s)/N) = h_L(s)/N for 0 < s < 1.
- (d) h_K(2j/N - x) = h_K(x) for 1 <= j < N and (j-1)/N < x < j/N.

*Proof.* The function g_L(r(z))/N is continuous and nonnegative, zero exactly on K, harmonic off K, and equal to log|z| + O(1) at infinity. By (F2), K is non-polar and regular and g_K = (g_L o r)/N.

(a) As a and b are in L, the polynomials r - a and r - b have only real zeros. If a real polynomial p has only real zeros x_i (with repetitions), and p'(y) = 0 and p(y) != 0 at a real y, then p''(y)/p(y) = -sum (y - x_i)^(-2) < 0. By Rolle's theorem all zeros of r' are real. Let y be one. At least one of r(y) - a and r(y) - b is not 0, so r''(y) != 0, and y is a strict local maximum or minimum. If it is a maximum, then r''(y) < 0, so r(y) - b, if it is not 0, is positive. So r(y) >= b. In the same way r(y) <= a at a minimum. So r has N - 1 different critical points, maxima and minima in turn. They cut the line into N pieces on which r is strictly monotone, with directions in turn, and r maps each piece onto a set that contains [a, b]; for the two outer pieces note that r tends to the infinity on the other side. This gives an interval J_i in each piece. Every value in [a, b] has only N preimages with multiplicity, so there are no others.

(b), (c) For a Borel set B let mu'(B) = (1/N) times the sum over i of mu_L(r(B n J_i)). This is a probability measure on K; common end points of the J_i do not matter, because mu_L has no point masses. If A is the leading coefficient of r, then the integral of log|z - t| dmu'(t) is 1/N times the integral over s of the sum of log|z - t| over the N solutions t of r(t) = s, that is, (1/N) (integral of log|r(z) - s| dmu_L(s)) - (1/N) log|A| = g_K(z) + const. So mu' and mu_K have the same potential up to a constant, and the constant is 0 because both potentials are log|z| + o(1) at infinity. Differentiating, the integrals of dmu'(t)/(z - t) and dmu_K(t)/(z - t) agree for all z off the real line, and this determines a finite measure on the line. So mu_K = mu', and mu_K(J_i) = 1/N.

The ends of J_i are mapped to a and b, so they are in K. So every gap of K lies in the interior of some J_i or between two neighbours, and an open interval between J_i and J_(i+1) contains no point of K, so if it is not empty it is a gap, of position i/N. The gaps in J_i correspond under r to the gaps of L. If the gap of L has position s and r increases on J_i, the part of J_i to its left has mass s/N, so its position is (i-1+s)/N; if r decreases, the part to its left has mass (1-s)/N, and its position is (i-s)/N. The heights are h_L(s)/N, by the formula for g_K. The same correspondence shows that h_K = 0 at the points that belong to no gap of L.

(d) Suppose that r increases on J_j, and x = (j-1+s)/N. It decreases on J_(j+1), and 2j/N - x = (j+1-s)/N. If r decreases on J_j, then x = (j-s)/N for some s, it increases on J_(j+1), and 2j/N - x = (j+s)/N. In both cases both values of h_K are h_L(s)/N by (c). QED

**Lemma 4.** Let K be a set as in section 0 and K = f^(-1)(J) for a polynomial f of degree N >= 2 with complex coefficients and a subset J of the plane. Then there are a real polynomial r of degree N and a set L as in section 0 with K = r^(-1)(L). If f is real, r = f and L = f(K) = J have this property.

*Proof.* As f takes every value, J = f(K). Take w in J and let A be the leading coefficient of f. All zeros x_i of f - w are in K, so they are real, and r = (f - w)/A is the product of the z - x_i, a real polynomial. Then K = r^(-1)(L) with L = (J - w)/A = r(K), a compact subset of the real line. If f is real we take r = f and L = f(K) instead.

It remains to show that L is non-polar and regular. For w in C let U(w) be the sum of g_K(z) over the N solutions z of r(z) = w, with multiplicity. U is continuous and nonnegative, because the solutions depend continuously on w, and it is zero on L, whose preimages are all in K. Off L and off the finitely many critical values of r it is locally a sum of N harmonic functions. At a critical value outside L it is continuous, so it is harmonic there too. At infinity all N solutions have modulus |w/A'|^(1/N) (1 + o(1)), where A' is the leading coefficient of r, so U(w) = log|w| + O(1). By (F2), L is non-polar and regular. QED

## 3. Proof of Theorem 1

Let P be the set of the positions wanted: P = {3^(-k) : k >= 1} in case (a) and P = the rational numbers in (0, 1) in case (b). Number the elements of P as x_1, x_2, ... and put h(x_k) = 1/k and h = 0 elsewhere. By Lemma 2 there is a set K with height function h. Its gaps have exactly the positions in P, and for a real c outside K the number mu_K([alpha, c]) is 0, 1 or in P.

In case (b) K is a Cantor set: a regular set on the line has no isolated points, since its equilibrium measure has support K and no point masses; and an interval of positive length in K would have positive mass, so there would be an open interval of positions without a gap.

*First step.* Suppose that K is the Julia set of (F_n) for polynomials f_n of degree at least 2. Let G_n = f_n o ... o f_2 for n >= 2, so that F_n = G_n o f_1, and let J be the Julia set of (G_n), n >= 2. A point z has a neighbourhood on which (F_n) is normal if and only if f_1(z) has one on which (G_n) is normal. Indeed, if (G_n) is normal on V, then (F_n) is normal on f_1^(-1)(V). Conversely let (F_n) be normal on an open set W with z in W, and let W' be a compact neighbourhood of z in W. As f_1 is an open map, f_1(W') is a neighbourhood of f_1(z). The largest spherical distance of G_n and G_m on f_1(W') equals that of F_n and F_m on W', so subsequences converge uniformly on f_1(W') as soon as they do so on W'. This shows K = f_1^(-1)(J). As f_1 maps only infinity to infinity and K does not contain it, infinity is not in J.

Suppose instead that K is the intersection of a decreasing sequence F_n^(-1)[-1, 1]. Then K is also the intersection of the sets with n >= 2, so K = f_1^(-1)(J) with J the intersection of the sets G_n^(-1)[-1, 1], n >= 2. (The same holds if the inverse images are taken in R: then K = f_1^(-1)(J') with J' the intersection of [-1, 1] and the real sets, and all points that f_1 maps into [-1, 1] are real, since f_1 is admissible. So Theorem 1 does not depend on this choice. Theorem 2 does.)

*Second step.* In both cases Lemma 4 gives a real polynomial r of degree N >= 2 and a set L with K = r^(-1)(L), and Lemma 3 (d) with j = 1 gives h(2/N - x) = h(x) for 0 < x < 1/N. As N >= 2, the number 2/N - x is in (1/N, 1), so it differs from x.

In case (b) take a rational x in (0, 1/N). Then 2/N - x is rational too, but h has different values at different rational numbers. This is a contradiction.

In case (a) take x = 3^(-k) for all k with 3^k > N. Then 2/N - 3^(-k) would be in P and above 1/N. These are infinitely many different numbers, but only finitely many powers 3^(-m) are above 1/N. This is a contradiction. QED

**Remark 1.** In case (a) any heights h(3^(-k)) > 0 that tend to 0 do. They can be chosen with a finite sum, and then K is a Parreau-Widom set (the source, p. 2, defines these by a finite sum of g_K over its critical points. These are the maxima on the gaps: off the real line the integral of dmu(t)/(z - t) has an imaginary part that is not 0). So the counterexamples need not be thin.

## 4. Theorem 2, (i) implies (ii)

Let K be the intersection of the decreasing sets F_n^(-1)[-1, 1], with admissible f_n of degree d_n, and N_n = d_1 ... d_n. Fix n. As the sets decrease, K is the intersection of those with index m > n, so K = F_n^(-1)(K_n), where K_n is the intersection over m > n of the sets (f_m o ... o f_(n+1))^(-1)[-1, 1]. By Lemma 4, applied to the real polynomial F_n of degree N_n, K_n = F_n(K) is as in section 0. As K is contained in F_n^(-1)[-1, 1], K_n is contained in [-1, 1]. Lemma 3 (d) with r = F_n and L = K_n is (R_n).

Now let c be a point in a gap of K. There is an n with F_n(c) not in [-1, 1]. If the position of the gap were not a multiple of 1/N_n, then by Lemma 3 (b) c would be in one of the intervals that F_n maps onto the smallest interval that contains K_n. This interval is contained in [-1, 1]. This is a contradiction. QED

## 5. Theorem 2, (ii) implies (i)

**Lemma 5.** Let K be a set as in section 0 and d >= 2 an integer with h_K(2j/d - x) = h_K(x) for 1 <= j < d and (j-1)/d < x < j/d. Let L be the set with smallest interval [-1, 1] and height function h_L(s) = d h_K(s/d), 0 < s < 1 (Lemma 2). Then there is a real polynomial f of degree d with f^(-1)(L) = K.

*Proof.* The idea is to fold the comb of K, enlarged by the factor d, onto the comb of L.

*The map psi.* Let psi be the inverse of theta_L. It maps Omega(h_L) conformally onto H. By Lemma 1 theta_L maps the interval (-infinity, -1) homeomorphically onto the side Re w = 0 of S and (1, infinity) onto the side Re w = pi, and it is analytic with derivative i times the integral of dmu_L(t)/(x - t) != 0 there. So psi extends analytically across both sides, with real values on them. By reflection in the lines Re w = pi m, m an integer, psi extends to an analytic function on

  W = {Im w > 0} without the slits {pi(2m + s) + iy : 0 < y <= h_L(s)} and {pi(2m - s) + iy : 0 < y <= h_L(s)}, for all integers m and 0 < s < 1 with h_L(s) > 0,

with psi(-conj w) = conj psi(w) and psi(w + 2 pi) = psi(w). Its values are not in L, and g_L(psi(w)) = Im w on W, because this holds on Omega(h_L), and both sides are invariant under the reflections.

If w in W tends to a point w_0 of a slit, then Im psi(w) -> 0. By symmetry we may assume that w_0 is on a slit of Omega(h_L) and w in Omega(h_L). The points psi(w) are bounded, because g_L(psi(w)) = Im w is. If some subsequence tended to a point z* in H, then theta_L(z*) = w_0; but theta_L(z*) is in Omega(h_L) and w_0 is not.

*The polynomial.* The hypothesis on h_K, used for j = 1, 2, ..., i - 1 in turn, says: for x in ((i-1)/d, i/d), h_K(x) = h_K(s/d) with x = (i-1+s)/d if i is odd and x = (i-s)/d if i is even. So d h_K(x) = h_L(s). The region d Omega(h_K) is the half-strip 0 < Re w < pi d, Im w > 0, without slits of height d h_K(x) at Re w = pi d x. For x in ((i-1)/d, i/d) this is the slit of height h_L(s) at pi(i - 1 + s) or pi(i - s), and i - 1, resp. i, is even. These are exactly the slits of W in the half-strip. The other slits of d Omega(h_K) are at Re w = pi j, 1 <= j < d. So d Omega(h_K) is contained in W, and

  F(z) = psi(d theta_K(z)), z in H,

is analytic, with g_L(F(z)) = d g_K(z).   (1)

We show that Im F(z) -> 0 when z in H tends to a real x. By (1), F is bounded near x. If g_K(x) = 0, then g_L(F(z)) -> 0, so the distance of F(z) from L tends to 0, and L is real. If g_K(x) > 0, then d theta_K(z) tends to w_0 = d theta_K(x), a point on a slit of d Omega(h_K) or on a vertical side of the half-strip. If Re w_0 is a multiple of pi, then w_0 is in W and psi(w_0) is real, so Im F(z) -> 0 by continuity. Otherwise w_0 is on a slit of W, and Im F(z) -> 0 as shown above.

By Schwarz reflection F extends to an entire function f that is real on the real line, and (1) holds on C by continuity and symmetry. As g_K(z) = log|z| + O(1) and g_L(u) = log|u| + O(1) at infinity, (1) gives log|f(z)| = d log|z| + O(1) for z -> infinity. So f is a polynomial of degree d. Finally f(z) is in L if and only if g_L(f(z)) = 0, that is, if and only if g_K(z) = 0, that is, z in K. QED

*Proof that (ii) implies (i).* Put K_0 = K, and let K_n for n >= 1 be the set with smallest interval [-1, 1] and height function h_n(s) = N_n h_K(s/N_n), 0 < s < 1. Then h_n(s) = d_n h_(n-1)(s/d_n), where h_0 = h_K. The hypothesis of Lemma 5 holds for K_(n-1) and d = d_n: for 1 <= j < d_n and (j-1)/d_n < s < j/d_n the number x = s/N_(n-1) lies between (j-1)/N_n and j/N_n, and j < N_n, so by (R_n)

  h_(n-1)(2j/d_n - s) = N_(n-1) h_K(2j/N_n - x) = N_(n-1) h_K(x) = h_(n-1)(s).

So there is a real polynomial f_n of degree d_n with K_(n-1) = f_n^(-1)(K_n).

f_n is admissible: by Lemma 3 (a), with [a, b] = [-1, 1], its critical points are real, d_n - 1 in number, with |f_n| >= 1 there, and each of the d_n intervals contains a zero in its interior, where f_n is strictly monotone and has no critical point.

The sets decrease: for n >= 2 the set f_n^(-1)[-1, 1] is a union of intervals whose end points are mapped to -1 or 1, which are in K_n. So the end points are in K_(n-1), and f_n^(-1)[-1, 1] is contained in [-1, 1]. Therefore F_n^(-1)[-1, 1] = F_(n-1)^(-1)(f_n^(-1)[-1, 1]) is contained in F_(n-1)^(-1)[-1, 1].

The intersection is K: we have K = F_n^(-1)(K_n), which is contained in F_n^(-1)[-1, 1]. Conversely let c be in all sets F_n^(-1)[-1, 1]. By Lemma 3 (a) for r = f_1, c is real, and it lies in [alpha, beta], because the end points of the intervals of f_1^(-1)[-1, 1] are in K. If c were not in K, it would be in a gap of K. By (ii) the position of the gap is a multiple of 1/N_n for some n. By Lemma 3 (b) for r = F_n and L = K_n, this gap is the open interval between two neighbours among the intervals that make up F_n^(-1)[-1, 1]. So F_n(c) is not in [-1, 1]. This is a contradiction. QED

**Remark 2 (finitely many gaps).** If K has finitely many gaps, all with rational positions, write the positions as p_i/N with one N >= 2, take d_1 = N and any d_2, d_3, ... at least 2. Then (R_n) holds for all n, because no position is strictly between two neighbouring multiples of 1/N_n. This agrees with Theorem 1 of the source, which says that a finite union of intervals is T^(-1)[-1, 1] for one admissible T if and only if the positions are rational.

**Remark 3 (critical values).** Another way to get the polynomial f of Lemma 5 uses the theorem that a real polynomial with given critical values of alternating sign exists and is unique up to z -> cz + d with c > 0. It goes back to G. MacLane (Trans. Amer. Math. Soc. 62 (1947)) and, as arXiv:1904.04904v1 says, C. Davis (1957), and is stated with proof in Eremenko and Yuditskii, arXiv:1109.1464v1, as Theorem 1 (p. 5) and, for critical values of modulus at least 1, on p. 4. The two old papers were not opened. The proof above does not use this theorem; it is mentioned because an earlier version of the argument did.

**Remark 4.** Theorem 2 describes the sets for which the second question has a positive answer. We do not describe the sets on the line that are polynomial generalized Julia sets; the first question is only answered in the negative.

## 6. What is checked by program

`check_lemmas.py` computes equilibrium measures and Green functions of finite unions of intervals from the definition (the potential is constant on the set), with floating point numbers, and compares both sides of Lemma 1, Lemma 2 (sets with given positions and heights are found by Newton's method), Lemma 3 (b) to (d), Lemma 4 (the function U), Lemma 5 (the polynomial f is fitted to the two sets) and (R_n) for a composition of three polynomials. This is evidence, not proof. `verify.py` checks with whole numbers the last step of the proof of Theorem 1 (a) for N up to 2000, and that an explicit set of four intervals with the positions 1/4, 1/2, 3/4 has no centre of symmetry, so that it is no inverse image under a polynomial of degree 2. Not checked by program: the statements on infinitely many gaps, and the first step of the proof of Theorem 1.

**Cited, not proved here.** The facts (F1) and that a bounded harmonic function extends across a closed polar set; the extended maximum principle; Caratheodory's theorem on the continuous extension of conformal maps; Schwarz reflection; Rolle's theorem.
