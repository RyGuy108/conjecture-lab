# Proof: convex polygons with fewer vertices inside and around a convex polygon

The question is the one of R. Fleischer, K. Mehlhorn, G. Rote, E. Welzl, C. Yap (1992), quoted in section 1 of D. Ismailescu, M. J. Kim, E. Wang, "On the maximum area of inscribed polygons", Elem. Math. 76 (2021) 45-61, arXiv:2104.12172: P is a convex n-gon and Q a largest convex m-gon in P; "How small can Delta(Q)/Delta(P), the ratio of the areas of these two polygons, be?" The version for polygons around P
is asked by S. Hong, D. Ismailescu, A. Kwak, G. Y. Park, Period. Math. Hungar. 87 (2023) 394-403, arXiv:2108.00326. Here m = n - k: k vertices, or k sides, fewer.

**Notation.** A convex n-gon has n vertices, all of them corners (no angle of 180 degrees). For n >= 3 and m >= 3

    f(n, m) = the infimum over convex n-gons P of (largest area of a convex polygon with at most m vertices inside P)/(area of P),
    g(n, m) = the supremum over convex n-gons P of (least area of a convex polygon with at most m sides around P)/(area of P),
    eps(n) = (4/n) sin^2(pi/n),        c(n) = tan(pi/n) tan(2 pi/n)/n   (n >= 5).

In a regular n-gon of area A the triangle of three consecutive vertices has area eps(n) A, and the triangle that a side forms with the extensions of the two sides next to it has area c(n) A. Affinely regular means: the image of a regular polygon under an invertible affine map.

**Theorem 1 (inside).** Let n >= 4, k >= 1 and 24k <= 7n. Then every convex n-gon P of area A contains a convex polygon with n - k vertices and area at least A (1 - k eps(n)), and there is one with larger area unless P is affinely regular. For affinely regular P the largest area is A (1 - k eps(n)). So

    f(n, n - k) = 1 - (4k/n) sin^2(pi/n)    for all n >= 24k/7.

The same holds for n >= N_k, k = 1, ..., 12, with N_k = 4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41.

For k = 2 only n = 5 is left (n >= 5 is needed for a polygon with three vertices), and there the formula gives 1/sqrt5, which is the value of f(5, 3) proved by Ismailescu, Kim and Wang. So f(n, n - 2) = 1 - (8/n) sin^2(pi/n) for all n >= 5. For n = 6 the value 2/3 is due to Ismailescu, Kim and Wang, and the statement that only affinely regular hexagons reach it is in D. Ireland's paper of 24 December 2026 (Theorem 1.2 there, with another proof; reference after Theorem 2).

**Theorem 2 (the range cannot be n >= 3k + const).**

  (a) If 2k < n <= 3k - 2, then f(n, n - k) < 1 - k eps(n).
  (b) The same holds for (n, k) = (77, 26), (89, 30) and (135, 45), so at n = 3k - 1 and at n = 3k.
  (c) There is an n_0 such that f(n, n - k) < 1 - k eps(n) for all n >= n_0 and all k with 2k <= n <= 3.098 k. In particular, for every integer c, the formula fails at n = 3k + c for all large k.

So if C is the infimum of the numbers C' such that the formula of Theorem 1 holds for all k >= 1 and n >= C' k with finitely many exceptions, then 3.098 <= C <= 24/7 = 3.4285....

*Earlier work on (a).* Theorem 2 (a) is a short step from published values. Its proof cuts a small corner off a regular (n-1)-gon and compares two regular polygons, and the largest m-gons in regular n-gons are in Y. Du, H. Feng, H. Tan, Int. J. Appl. Math. 26 (2013) 701-712, Lemma 1, for m = 4 already in Y. Du, R. Ding, Elem. Math. 63 (2008) 88-96, Lemma A. They conclude only that f(n, m) is at most the value of the regular n-gon. D. Ireland, "Regular polygons and the convex hull of two touching copies",
github.com/dylanireland/convex-hull-second-copy (24 December 2026), section 1.2, draws this conclusion for m = 4: among the pairs of (a) this is (n, k) = (7, 3), and it also gives the failure at (n, k) = (8, 4), where n = 2k. For m = 4 and n >= 9, which is n < 2k and outside the ranges here, the paper shows that the regular n-gon is not the worst one unless n = 4j + 2. Parts (b) and (c) do not follow in this way (remark in section 6).

**Theorem 3 (outside).**

  (a) Let k >= 2 and n >= 5k - 1, or k = 1 and n >= 8. Then g(n, n - k) = 1 + (k/n) tan(pi/n) tan(2 pi/n). A convex n-gon P of area A lies in a convex polygon with at most n - k sides and area less than A (1 + k c(n)) unless P is affinely regular, and then A (1 + k c(n)) is the least area.
  (b) If 2k < n <= 3k - 2 and n >= 11, then g(n, n - k) > 1 + k c(n).

The case k = 1 of (a) is known, for n = 6 and 7 too (Gronchi and Longinetti 2008, as quoted in Theorem 2.2 of the journal version of Hong and others, which was seen in excerpts only; neither was opened in full. In arXiv:2108.00326v1 it is still a conjecture, 2.2, whose formula has a misprint, see STATEMENT.md). For n = 6, 7 only the upper bound is proved here.

**What is used from the literature.** Theorems 1 and 2, and Theorem 3 (b), use only standard facts: John's theorem in the plane, linear programming duality, Hoelder's inequality. Theorem 3 (a) uses in addition the Brunn-Minkowski inequality in the plane. The value f(5, 3) is quoted. Lemma 1 below is not ours: see the remark after it.
**What is left to programs** (verify.py, whole numbers and fractions only): the ten extra pairs (N_k, k) in section 4, the polygons of Theorem 2 (b), the value D of one defect in Theorem 2 (c), and the inequality of Lemma 10 for 9 <= n <= 40.

**Conventions.** [x, y] is the determinant of two plane vectors. P has the vertices v_1, ..., v_n in counterclockwise order, indices mod n, and the edges e_i = v_(i+1) - v_i, so v_i lies between e_(i-1) and e_i. Put

    a_i = [e_(i-1), e_i] = 2 E_i,    b_i = [e_(i-1), e_(i+1)],    d_i = e_(i-1) + e_i = v_(i+1) - v_(i-1).

E_i > 0 is the area of the ear at v_i, the triangle v_(i-1) v_i v_(i+1). For three vectors x, y, z of the plane [x,y] z + [y,z] x + [z,x] y = 0; with e_(i-1), e_i, e_(i+1) this is

    (0)   a_i e_(i+1) + a_(i+1) e_(i-1) = b_i e_i.

## 1. The cube roots of the ears

**Lemma 1.** For every convex n-gon of area A, n >= 3, sum_i E_i^(1/3) <= n (eps(n) A)^(1/3). For n >= 4 equality holds only for affinely regular polygons.

*Remark (earlier work).* This is an inequality of L. Fejes Toth on affine perimeters. Put into every corner the arc of a parabola that touches the two sides at their midpoints. The affine perimeter of the convex curve is sum (2E_i)^(1/3), and by Fejes Toth (Lagerungen in der Ebene, 2nd edition 1972, chapter II, section 6, (1)) it is at most (8 n^2 sin^2(pi/n) A)^(1/3). The book was not opened; this is how
D. Trela, "The smallest vertex triangle in a fixed polygon", arXiv:2611.33233 (24 November 2026), Proposition 4.1, uses it, and derives Theorem 1 for k = 1 from it. Another proof, through the volume product of polygons, is in Appendix B of results/erdos-purdy-straus-areas/PROOF.md of the repository 1337isnot1337/solved-conjectures (26 December 2026). The proof here is self-contained and gives weights:

**Lemma 2.** For every convex n-gon of area A there are weights tau_i > 0 (tau_i belongs to e_i) with

    (sum_i E_i/(tau_(i-1) tau_i)) (sum_i tau_i)^2 <= n^3 eps(n) A = 4 n^2 sin^2(pi/n) A.

For n >= 4 there are weights with strict inequality unless P is affinely regular.

*Lemma 1 follows.* By Hoelder's inequality with three exponents 3

    sum E_i^(1/3) = sum (E_i/(tau_(i-1) tau_i))^(1/3) tau_(i-1)^(1/3) tau_i^(1/3) <= (sum E_i/(tau_(i-1) tau_i))^(1/3) (sum tau_i)^(2/3) <= n (eps(n) A)^(1/3),

with strict inequality at the end for suitable weights unless P is affinely regular (n >= 4). QED

*Proof of Lemma 2.* Write M_n = 4 n^2 sin^2(pi/n). This increases with n, because (sin x)/x decreases on (0, pi). M_3 = 27.

*The set-up.* Let K_n be the set of all lists (v_1, ..., v_n) of points that are limits of vertex lists of convex n-gons in counterclockwise order and whose convex hull has positive area. In such a list points may coincide and angles may be 180 degrees; e_i, E_i >= 0 and the area A > 0 are defined as before and are continuous. For P in K_n and tau in the open simplex T = {tau_i > 0, sum tau_i = 1} put

    phi(P, tau) = (1/A) sum_i E_i/(tau_(i-1) tau_i),     Psi(P) = the infimum of phi(P, tau) over tau in T.

We show Psi <= M_n on K_n by induction on n, and then look at equality. For n = 3 all E_i are A, and tau_i = 1/3 gives phi = 3 * 9 = 27 = M_3.

*Psi has a maximum.* Psi does not change under affine maps that preserve the orientation, nor when the area is scaled. By John's theorem every P in K_n has an affine image of area 1 whose convex hull contains the closed disc of some radius r about 0 and lies in the closed disc of radius 2r (all discs here are closed). Then pi r^2 <= 1 <= 4 pi r^2. The set of all lists of area 1 that have such a disc is bounded. It is also closed: let lists P_j in it, with the radii r_j, converge to P. Then P is a limit of vertex lists of convex n-gons (a limit of limits is a limit), and its area is 1, because the area is continuous. The r_j lie between 1/(2 sqrt(pi)) and 1/sqrt(pi), so a subsequence of them converges to a number r. The convex hulls converge too, so the hull of P contains the disc of radius r about 0 and lies in the disc of radius 2r. So the set is compact. As an infimum of
continuous functions Psi is upper semicontinuous. So Psi has a maximum on K_n. Let n >= 4, let the statement be true for n - 1, and let P be a list where Psi is largest.

*(i) Some E_i is 0.* If e_(i-1) and e_i were both nonzero and opposite, the angles at v_i of the approximating convex polygons, which lie in a bounded set, would tend to 0, and so would their areas; but A > 0. So with f = v_(i+1) - v_(i-1) either e_(i-1) = x f and e_i = (1 - x) f with 0 <= x <= 1 and f != 0, or e_(i-1) = e_i = f = 0. Leave out v_i. The list P' is a limit of convex (n-1)-gons, and its area is A > 0. So P' is in K_(n-1).
Let tau' be weights for P', and let T' be the weight of the edge f.

  - If 0 < x < 1, take tau_(i-1) = x T', tau_i = (1 - x) T' and all other weights as in tau'. The ear at v_(i-1) is x times the one in P', and its denominator is x times the old one; the same holds at v_(i+1) with 1 - x. The term at v_i is 0, and sum tau_i is unchanged. So the value of phi (sum tau)^2 is the same.
  - If x = 0 or f = 0, then e_(i-1) = 0. Take tau_(i-1) = delta > 0, tau_i = T' and the other weights as in tau'. The terms that contain e_(i-1), those at v_(i-1) and v_i, are 0, and the others are terms of P'. The sum of the weights grows by delta, which tends to 0.
  - x = 1 is the mirror image of x = 0.

So Psi(P) <= Psi(P') <= M_(n-1) < M_n.

*(ii) All E_i are positive.* Then P is the vertex list of a convex n-gon: consecutive edges turn by angles between 0 and pi, and these add up to 2 pi, as they do for the approximating polygons. If a vertex moves a little, P stays a convex n-gon.

The function tau -> phi(P, tau) is strictly convex on T, because 1/(xy) is strictly convex for x, y > 0 (its second derivatives have the determinant 3/(xy)^4 > 0) and every weight occurs. It tends to infinity at the boundary of T, because the term at v_i is at least E_i/tau_i and at least E_i/tau_(i-1). So it has exactly one minimiser tau in T.

For this fixed tau all derivatives of phi(., tau) at P with respect to the vertices are 0. Otherwise let P(s) = P + s delta be a motion of one vertex along which the derivative is q > 0. For small s >= 0 the ears of P(s) are bounded below by a positive number, so the minimisers tau(s) of phi(P(s), .) stay in a compact part of T, and as tau is the only minimiser at s = 0, tau(s) tends to tau. Then
Psi(P(s)) = phi(P(s), tau(s)) >= phi(P, tau(s)) + s q/2 >= Psi(P) + s q/2 for small s > 0, against the choice of P.

Put p_i = 1/(tau_(i-1) tau_i), X_i = p_i E_i, S = sum X_i and lambda = S/A > 0. If v_i moves by delta, then e_(i-1) changes by delta and e_i by -delta, so

    dA = dE_i = -[d_i, delta]/2,    dE_(i+1) = [e_(i+1), delta]/2,    dE_(i-1) = [e_(i-2), delta]/2,

and the other ears do not change (n >= 4). The derivative of S/A is 0 exactly if dS = lambda dA for all delta, that is

    (1)   p_i d_i - p_(i+1) e_(i+1) - p_(i-1) e_(i-2) = lambda d_i        for all i.

Take the determinant of (1) with e_i as the second vector, then write i + 1 for i; and take the determinant with e_(i-1) as the first vector:

    (2)   2 X_(i+1) + 2 X_(i+2) - p_i b_i = 2 lambda E_(i+1),
    (3)   2 X_i + 2 X_(i-1) - p_(i+1) b_i = 2 lambda E_i.

Multiply (2) by p_(i+1) and (3) by p_i. The terms with b_i are then equal, so

    (4)   p_(i+1) (X_(i+1) + X_(i+2)) - lambda X_(i+1) = p_i (X_(i-1) + X_i) - lambda X_i.

The weights minimise sum E_i/(tau_(i-1) tau_i) for sum tau_i = 1. The derivative with respect to tau_i is -(X_i + X_(i+1))/tau_i, so there is a c > 0 with

    (5)   X_i + X_(i+1) = c tau_i        for all i.

By (5) p_(i+1) (X_(i+1) + X_(i+2)) = c tau_(i+1)/(tau_i tau_(i+1)) = c/tau_i and p_i (X_(i-1) + X_i) = c tau_(i-1)/(tau_(i-1) tau_i) = c/tau_i. So (4) says X_(i+1) = X_i. Hence all X_i are equal, by (5) all tau_i, then all E_i = X_i tau_(i-1) tau_i, and by (3) all b_i. With a = a_i and b = b_i, (0) reads

    e_(i+1) = (b/a) e_i - e_(i-1).

*P is affinely regular.* Let L be the linear map with L e_1 = e_2 and L e_2 = e_3. By the recursion L e_i = e_(i+1) for all i, and det L = 1 because all [e_(i-1), e_i] are equal. L^n is the identity, so L is conjugate, by a linear map of positive determinant, to a rotation by an angle alpha with n alpha a multiple of 2 pi. After this map each edge arises from the one before by the rotation; as consecutive edges turn by angles between
0 and pi that add up to 2 pi, alpha = 2 pi/n. So P is the affine image of a regular n-gon. There tau_i = 1/n and phi = n * eps(n) * n^2 = M_n.

This proves Psi <= M_n on K_n, and also that a list with Psi = M_n and only positive ears is affinely regular (n >= 4). A convex n-gon has positive ears, and the infimum in Psi is attained, by weights as in (ii). QED

## 2. Sets of k vertices, no two of them adjacent

**Lemma 3.** Let 1 <= k < n/2, let t_i >= 0 be given for i in Z_n (indices mod n), and let mu be the least value of sum_(i in I) t_i over all sets I of k elements of Z_n no two of which are adjacent. Then there are a real number lambda and y_i >= 0 with

    t_i >= lambda - y_(i-1) - y_i   for all i,        k lambda - sum_i y_i = mu.

*Proof.* Let R be the set of all x in R^n with x_i >= 0, x_i + x_(i+1) <= 1 for all i, and sum x_i = k. The points of R with entries 0 and 1 are the indicators of the sets I. We show that all extreme points of R are of this kind. Then mu is the least value of sum t_i x_i on R, and the statement is the duality theorem of linear programming (y_i is the variable of x_i + x_(i+1) <= 1, lambda that of the equation).

Let x be an extreme point of R, and suppose that F = {i : 0 < x_i < 1} is not empty. Link i and i + 1 if both are in F and x_i + x_(i+1) = 1. If all of Z_n is linked to one cycle, then either n is odd and all x_i are 1/2, so sum x_i = n/2 is no integer, or n is even and sum x_i = n/2 > k; both are impossible. So the linked parts of F are paths of consecutive indices. Adding +s and -s in turn along a path keeps the sums x_i + x_(i+1) on the path;
the other sums that contain an entry of the path are smaller than 1. So for small |s| all inequalities remain true. If the path has an even number of members, sum x_i does not change either, and x is the midpoint of two other points of R, a contradiction. If two paths have an odd number of members, change both, with opposite signs in the effect on the sum: the same contradiction. If there is exactly one path, with 2j + 1 members, its entries are x', 1 - x', x', ..., x'
with sum j + x', and all other entries of x are 0 or 1, so sum x_i is no integer, a contradiction. QED

In the notation of Lemma 3 put z_i = y_(i-1) + y_i >= 0 and Y = sum y_i. Then sum z_i = 2Y and Y = k lambda - mu. We use the lemma when mu >= k. Then

    (6)   0 <= Y <= k (lambda - 1),   lambda >= 1,   t_i >= lambda - z_i,   sum_i z_i = 2Y <= 2k (lambda - 1).

## 3. Proof of the bound in Theorem 1

For a convex n-gon put t_i = E_i/(eps(n) A). Lemma 1 says sum t_i^(1/3) <= n, with equality (n >= 4) only for affinely regular polygons. Dropping the vertices of a set I with no two adjacent members, |I| = k <= n - 3, leaves a convex (n-k)-gon of area A - sum_(i in I) E_i = A (1 - eps(n) sum_(i in I) t_i), because the ears at non-adjacent vertices do not overlap.

*k = 1.* By Lemma 1 the least t_i is at most 1, and less than 1 unless P is affinely regular. Drop v_i.

*k >= 2.* Induction on k. From 24k <= 7n we get n >= 7 and 24(k - 1) <= 7n - 24 < 7(n - 1), so the bound is known for k - 1 vertices of an (n-1)-gon. Define s by

    (1 - s eps(n)) (1 - (k-1) eps(n-1)) = 1 - k eps(n),   that is   s = (k - (k-1) rho)/(1 - (k-1) eps(n-1)),   rho = eps(n-1)/eps(n).

*Claim: s > 1/8.* For real x > 1 the function eps(x) = (4/x) sin^2(pi/x) has -(d/dx) ln eps(x) = (1/x)(1 + 2 (pi/x) cot(pi/x)) <= 3/x, as u cot u <= 1. So rho <= (n/(n-1))^3, and with m = n - 1

    rho - 1 <= 3/m + 3/m^2 + 1/m^3,     k - 1 <= (7n - 24)/24 = (7m - 17)/24,
    (k-1)(rho - 1) <= (7m - 17)(3 + 3/m + 1/m^2)/(24 m) = (21 - 30/m - 44/m^2 - 17/m^3)/24 < 7/8.

So k - (k-1) rho = 1 - (k-1)(rho - 1) > 1/8. And (k-1) eps(n-1) < (7/24)(n-1) eps(n-1) = (7/6) sin^2(pi/(n-1)) <= 7/24 since n - 1 >= 6; so the denominator of s is between 0 and 1, and s > 1/8.

*Case 1: some t_i < s.* Drop v_i. The remaining (n-1)-gon has area more than A (1 - s eps(n)) and, by induction, contains a convex polygon with (n-1) - (k-1) = n - k vertices and area more than A (1 - s eps(n)) (1 - (k-1) eps(n-1)) = A (1 - k eps(n)).

*Case 2: t_i >= s for all i.* Let mu be as in Lemma 3 (2k < n holds). We show that mu <= k, with equality only if P is affinely regular; dropping a set I with sum t_i = mu then proves the theorem. So let mu >= k. We show sum t_i^(1/3) >= n. By Lemma 1 there is then equality, P is affinely regular, all t_i are 1 and mu = k.

Take lambda and z_i from (6). If s >= lambda, then all t_i >= s >= lambda >= 1, and we are done. Let s < lambda, and put l = lambda^(1/3) >= 1 and a = s^(1/3), so 1/2 < a < l. We have t_i >= max(s, lambda - z_i). The function z -> max(s, lambda - z)^(1/3) is concave for 0 <= z <= lambda - s, with the values l and a at the ends, and it is equal to a for larger z. So for all z >= 0 it is at least l - z (l - a)/(lambda - s). With (6)

    sum t_i^(1/3) >= n l - 2k (lambda - 1)(l - a)/(lambda - s) = n l - 2k (l - 1)(l^2 + l + 1)/(l^2 + l a + a^2),

because lambda - 1 = l^3 - 1 and lambda - s = l^3 - a^3. The right side minus n is (l - 1) G(l)/(l^2 + l a + a^2) with

    G(l) = n (l^2 + l a + a^2) - 2k (l^2 + l + 1).

It is enough that G(l) >= 0 for l >= 1. First, G(1) = n (1 + a + a^2) - 6k > (7/4) n - 6k >= 0, as a > 1/2. Second, for l >= 1

    G'(l) = 2 (n - 2k) l + n a - 2k >= n (2 + a) - 6k,

which is positive: if a <= 1, it is at least n (1 + a + a^2) - 6k = G(1) > 0; if a > 1, it is more than 3n - 6k > 0. This proves the bound in Theorem 1 and the statement on strictness. QED

## 4. The extra pairs (n, k) in Theorem 1

The proof in section 3 used 24k <= 7n only for: the case (n - 1, k - 1); 2k < n; 0 < 1 - (k-1) eps(n-1) <= 1; s > 0; and G(1) = n (1 + a + a^2) - 6k >= 0 with a = s^(1/3) (then G' >= 0 as well, and that is enough). For k = 2, ..., 12 the integers n with N_k <= n < 24k/7 are

    (n, k) = (6, 2), (10, 3), (13, 4), (17, 5), (20, 6), (27, 8), (30, 9), (34, 10), (37, 11), (41, 12),

and none for k = 7. For each of them n - 1 >= N_(k-1), and verify.py proves the conditions with fractions that enclose sin^2(pi/n) and the cube root. (For each k = 2, ..., 12 the number n = N_k - 1 fails this test, so the method ends there; this says nothing about f.) So the bound and the strictness hold for all n >= N_k, k <= 12. The next section covers these pairs too.

## 5. Regular polygons, inside: end of the proof of Theorem 1

**Lemma 4.** Let F be a finite set of points in the plane. The area of the convex hull of F and x is a convex function of x.

*Proof.* If the hull H of F has interior points, the area is that of H plus, for each side of H, the larger of 0 and the signed area of the triangle formed by the side and x, counted positive on the outer side; each summand is a maximum of affine functions of x. If H is a segment, the area is half its length times the distance of x from its line; if H is a point, it is 0. QED

So a convex polygon with at most m vertices in a polygon P can be replaced, one vertex after another, by the hull of at most m vertices of P, without loss of area. A largest polygon with at most m vertices exists, and it is the hull of exactly m vertices of P if m <= n (adding points does not lower the area).

**Lemma 5.** Let P be the regular n-gon in the unit circle, 1 <= k <= n/2, m = n - k >= 3. If the number A (1 - k eps(n)), with A = (n/2) sin(2 pi/n), is at least pi/2, it is the largest area of a convex polygon with at most m vertices in P.

*Proof.* Put theta = 2 pi/n. Take the hull of m vertices of P, and let the steps between consecutive ones be r_1, ..., r_m, positive integers with sum n. If some r_j theta > pi, the hull lies in a half disc and does not contain the centre, so its area is less than pi/2. Otherwise the centre is in the hull, and the area is (1/2) sum sin(r_j theta) with all r_j theta in [0, pi]. There sin is concave. So if r_i >= r_j + 2, replacing r_i, r_j by
r_i - 1, r_j + 1 does not lower the sum. After finitely many such steps any two r_j differ by at most 1, and because m < n <= 2m all are 1 or 2: n - 2k ones and k twos. This choice (all steps are at most pi, as n >= 4) gives the area

    (1/2) ((n - 2k) sin theta + k sin 2 theta) = A - k sin(theta) (1 - cos theta) = A (1 - k eps(n)),

because eps(n) A = 2 sin^2(theta/2) sin(theta). QED

*The condition of Lemma 5 in Theorem 1.* For n >= 6 and k <= n/3 (this holds for 24k <= 7n and for the ten pairs of section 4)

    A (1 - k eps(n)) >= (n/2) sin(2 pi/n) (1 - (4/3) sin^2(pi/n)),

which increases with n and is sqrt3 = 1.732... > pi/2 for n = 6. For n = 5, k = 1 it is 1.7204..., and for n = 4, k = 1 every triangle of vertices has half the area, 1 - eps(4) = 1/2. As areas are multiplied by a constant under affine maps, Theorem 1 is proved. QED

## 6. Proof of Theorem 2 (a)

Let 2k < n <= 3k - 2. Then k >= 3 and n >= 7. Put N = n - 1 >= 6. Cut a very small triangle off one corner of a regular N-gon R. This gives convex n-gons in R whose areas tend to that of R. So f(n, n - k) is at most the largest area of a convex polygon with at most n - k = N - (k-1) vertices in R, divided by the area of R. By Lemma 5 this is 1 - (k-1) eps(n-1), if the condition of the lemma holds: k - 1 <= (N-1)/2 is clear, and for R in the unit circle the area is
(1/2)((N - 2(k-1)) sin theta + (k-1) sin 2 theta) with theta = 2 pi/N, which is at least (N/4) sin(4 pi/N), because sin theta >= (1/2) sin 2 theta. For N >= 7 this is at least (7/4) sin(4 pi/7) = 1.706... > pi/2, since x sin(4 pi/x) increases. For N = 6 we have n = 7, k = 3, and the area is (1/2)(2 sin 60 + 2 sin 120 degrees) = sqrt3.

It remains to show (k-1) eps(n-1) > k eps(n). First, k >= (n+2)/3 gives (k-1)/k >= (n-1)/(n+2). Second, for 0 < u <= 1 we have u cot u >= 1 - u^2/2, so -(d/dx) ln eps(x) >= 3/x - pi^2/x^3 for x >= 6 and

    eps(n-1)/eps(n) >= (n/(n-1))^3 exp(-(pi^2/2)(1/(n-1)^2 - 1/n^2)).

As (n-1)^2 (n+2) = n^3 - 3n + 2, the product of the two lower bounds is

    (1 - (3n-2)/n^3)^(-1) exp(-(pi^2/2)(2n-1)/(n^2 (n-1)^2)),

and this is larger than 1 if (3n-2)/n^3 >= (pi^2/2)(2n-1)/(n^2 (n-1)^2), that is, if (3n-2)(n-1)^2 >= (pi^2/2) n (2n-1). For n >= 7 this is true, because (3n-2)/(2n-1) >= 19/13, (n-1)^2/n >= 36/7, and (19/13)(36/7) = 7.5... > 4.94 > pi^2/2. QED

*Remark.* For n >= 3k - 1 the comparison goes the other way: (k-1)/k <= (n-2)/(n+1) and eps(n-1)/eps(n) <= (n/(n-1))^3, and (n-2) n^3 < (n+1)(n-1)^3 = n^4 - 2n^3 + 2n - 1. So polygons close to the regular (n-1)-gon do not contradict the formula for n >= 3k - 1. Other polygons do, as the next two sections show.

## 7. Proof of Theorem 2 (b)

Let P be a convex n-gon and 1 <= k <= n - 3. By section 5 it is enough to consider the hulls of n - k vertices, and we write loss(S) for the area of P minus the area of the hull of the vertices not in S. If the vertices v_(i+1), ..., v_(i+r) are dropped and v_i, v_(i+r+1) are kept, this run costs the area C(i, r) of the polygon v_i v_(i+1) ... v_(i+r+1), and loss(S) is the sum over the runs of S. So for any number q >= 0

    loss(S) >= q k + V(q),   V(q) = the least value of sum over runs (C(i, r) - q r), over all S whose runs have at most k members,

and V(q) is found by a shortest-path computation around the polygon, starting from one of the first k + 1 vertices, one of which is kept.

result.json has three polygons with integer coordinates, with (n, k) = (77, 26), (89, 30), (135, 45), and for each a number q. verify.py checks that they are strictly convex and that q k + V(q) > k U A, with a fraction U >= eps(n). It does this in whole numbers. So every convex polygon with at most n - k vertices in P has area less than A (1 - k eps(n)). The margins, loss(S)/(k eps(n) A) for the best S, are at least

    1.00002 for (77, 26),     1.00013 for (89, 30),     1.000004 for (135, 45).     QED

The polygons are, up to rounding to ten digits, of the following shape, which also explains why they work. With f = 2 pi/(n - d - 1 + G) take n - d points on the unit circle at the angles pi/2 + Gf/2 + jf, j = 0, ..., n - d - 1, and in the remaining gap, of angle Gf, the d points (+-X f, 1 - Y f^2):

| n | k | d | G | (X, Y) |
| --- | --- | --- | --- | --- |
| 77 | 26 | 6 | 4.793 | (1.416, 1.0411), (0.8266, 0.4562), (0.381, 0.1219) |
| 89 | 30 | 4 | 2.79 | (0.82, 0.39), (0.38, 0.05) |
| 135 | 45 | 6 | 4.7765 | (1.4111, 1.0326), (0.8373, 0.4645), (0.3727, 0.1205) |

## 8. Polygons with one defect, and proof of Theorem 2 (c)

*In words.* Most vertices are equally spaced on a circle. In one place, the defect, d + 1 short edges take only the room of G < d + 1 steps. So all other ears are larger than in the regular n-gon, by the factor (1 + (d+1-G)/n)^3 about, and this counts for each of the k dropped vertices. In the defect some vertices are cheap to drop, but the total gain there is at most a constant number D of ears. If k is large compared with D/(d+1-G), the first effect wins.

**Lemma 6.** Let d >= 1, G >= 1 and n >= 2d + 3, and put m = n - d and f = 2 pi/(m - 1 + G). Let P be a convex n-gon with the vertices a_1, ..., a_m on the unit circle, in counterclockwise order with steps f, and d further vertices, the defect, between a_m and a_1. Let e = sin f (1 - cos f), the area of the ears at a_2, ..., a_(m-1). Let W consist of a_m, the defect and a_1, and let D_P be the largest value of |T| - loss(T)/e over all subsets T of W. Then for k <= n/2 every set S of k vertices has

    loss(S) >= e (k - D_P).

*Proof.* Note that m >= d + 3 >= 4. The number of kept vertices is n - k >= n/2 > d + 1, so it is at least d + 2, and this remains true when vertices are put back. We show: if S contains one of a_2, ..., a_(m-1) (call these the inner vertices), then one of them can be put back so that the area of the hull grows by at least e. Then |S| - loss(S)/e does not get smaller; we repeat this until a subset T of W is left, so that k - loss(S)/e <= |T| - loss(T)/e <= D_P.

Consider a maximal run of consecutive dropped vertices that contains an inner vertex; z and w are the kept vertices just before and after it. Putting back a vertex a of the run adds the triangle z a w to the hull.

*First case: the run does not contain all inner vertices.* Then there are two neighbours a_q, a_(q+1), 2 <= q < q + 1 <= m - 1, one in the run and the other not, and the other is z or w. By symmetry let a_(q+1) be in the run and z = a_q. Put back a_(q+1). The vertex w lies on the boundary of P on the way from a_(q+2) counterclockwise to a_(q-1); here q + 2 <= m and q - 1 >= 1. The distance of a boundary point from the line of the edge a_q a_(q+1)
first grows and then falls along this way, because P is convex. So it is at least the smaller one of the values at the ends a_(q+2) and a_(q-1). For these two points the triangle with a_q and a_(q+1) is an ear at an inner vertex, a_(q+1) or a_q, with area e. So the triangle z a_(q+1) w has area at least e.

*Second case: the run contains all inner vertices.* Then all kept vertices are in W, which has d + 2 members. At least d + 2 vertices are kept, so all of W is kept, the run is a_2, ..., a_(m-1), and z = a_1, w = a_m. Put back a_2.
The arcs between a_1, a_2, a_m are f, (m-2) f and Gf, with sum 2 pi, and a triangle in the unit circle with arcs alpha, beta, gamma has area 2 sin(alpha/2) sin(beta/2) sin(gamma/2). So the area gained is

    2 sin(f/2) sin((G+1) f/2) sin(G f/2) >= 2 sin(f/2) sin(f) sin(f/2) = e.

Here G >= 1 is used: Gf/2 lies between f/2 and pi - f/2, because (G + 1) f <= 2 pi, and (G+1) f/2 lies between f and pi - f, because (G + 3) f <= (G + m - 1) f = 2 pi. QED

(verify.py does not use Lemma 6; for the polygons of section 7 it gives the same margins.)

**The limit.** Let a defect be given by G >= 1, g = G/2, and d points (X_i, Y_i) with -g < X_1 < ... < X_d < g such that the chain

    Q:  (-g-1, (g+1)^2/2), (-g, g^2/2), (X_1, Y_1), ..., (X_d, Y_d), (g, g^2/2), (g+1, (g+1)^2/2)

is strictly convex (every turn is to the left, and the chain runs from left to right; the four outer points are on the parabola Y = X^2/2). For a subset T of the d + 2 inner points of Q let cut(T) be the area between Q and the chain without T. Put

    delta = d + 1 - G,      D = the largest value of |T| - 2 cut(T) over all T.

**Lemma 7.** Let delta > 0 and D > 0. If 0 < r < 3 delta/D, then there is an n_0 such that f(n, n - k) < 1 - k eps(n) for all n >= n_0 and all k with 2k <= n <= r k.

(Both hold for the defects used here. T empty gives D >= 0 in any case.)

*Proof.* The defect is fixed and n grows. Let P_n be the polygon of the shape described in section 7, with f = 2 pi/(n - delta): the points on the unit circle and the points (X_i f, 1 - Y_i f^2). All constants in O(...) below depend only on the defect. In the coordinates X = x/f, Y = (1 - y)/f^2 the last two and the first two points of the arc are (sin t/f, (1 - cos t)/f^2) with t = +-g f, +-(g+1) f, so they differ from the four outer points of Q by O(f^2).
So for large n all turns of P_n at a_m, the defect and a_1 are to the left; at the other vertices they are too, and seen from 0 the vertices come in counterclockwise order. So P_n is a convex n-gon.

*Areas.* The change of coordinates multiplies areas by 1/f^3. So loss(T) = f^3 (cut(T) + O(f^2)) for the subsets T of W, and e = sin f (1 - cos f) = (f^3/2)(1 + O(f^2)). Hence D_(P_n) = D + O(f^2). The area A of P_n is (m - 1)(sin f)/2 plus the area of the triangles that 0 forms with the edges in the gap. A step from (x, y) to (x', y') in the gap has x, x' = O(f) and y, y' = 1 + O(f^2), so its triangle has the area (|x - x'|/2)(1 + O(f^2)), and these add up to
(Gf/2)(1 + O(f^2)). So A = ((m - 1 + G) f/2)(1 + O(f^2)) = pi (1 + O(f^2)). Finally eps(n) = (4 pi^2/n^3)(1 + O(n^(-2))). So

    e/(eps(n) A) = (n f/(2 pi))^3 (1 + O(n^(-2))) = (n/(n - delta))^3 (1 + O(n^(-2))) = 1 + 3 delta/n + O(n^(-2)).

*End.* Let 2k <= n <= r k and n >= 2d + 3. By section 5 and Lemma 6 every convex polygon with at most n - k vertices in P_n has area at most A - e (k - D_(P_n)), and with 1/k <= r/n

    e (k - D_(P_n))/(k eps(n) A) >= (1 + 3 delta/n + O(n^(-2))) (1 - r D/n - O(n^(-3))) = 1 + (3 delta - r D)/n + O(n^(-2)).

As 3 delta > r D, this is larger than 1 for all large n, for all these k at once. QED

*Proof of Theorem 2 (c).* A small example is d = 4, G = 69/25 with the points (+-21/25, 2/5), (+-9/25, 1/25). There delta = 56/25 and D = 221/100, attained by dropping a_1, a_m and the two inner points (+-9/25, 1/25) (then 2 cut(T) = 0.463 + 0.463 + 0.864), so 3 delta/D = 672/221 = 3.0407.... This proves (c) with 3.04 in place of 3.098. The second defect in
result.json has d = 24, G = 14.4231 and twelve pairs of points (+-X, Y) with four decimals. There delta = 10.5769, D = 10.2397... and 3 delta/D = 3.09877... > 3.098.

For both, verify.py checks G >= 1 and the convexity of Q, and computes D exactly, as a shortest path through the points of Q. The last statement of (c): for n = 3k + c we have n <= 3.098 k if k >= c/0.098, and 2k <= n if k >= -c. QED

*Remark (not proved).* Longer defects seem to give more: the largest values of 3 delta/D found with floating-point numbers are 3.049, 3.065, 3.074, 3.086, 3.093 for d = 4, 6, 8, 12, 16, and a heuristic for one long dense stretch gives about 3.114. Where between 3.098 and 24/7 the true constant lies is open.

## 9. The triangles outside

Let P be a convex n-gon, n >= 5, l_i the length of e_i, u_i its outer unit normal, and alpha_i in (0, pi) the angle from e_(i-1) to e_i; the alpha_i add up to 2 pi. Put

    kappa_i = 2 b_i/(a_i a_(i+1)) = 2 sin(alpha_i + alpha_(i+1))/(l_i^2 sin(alpha_i) sin(alpha_(i+1))).

(b_i = l_(i-1) l_(i+1) sin(alpha_i + alpha_(i+1)) and a_i = l_(i-1) l_i sin(alpha_i).) If alpha_i + alpha_(i+1) < pi, the extensions of e_(i-1) and e_(i+1) meet beyond e_i. The triangle over e_i so formed has the angles alpha_i and alpha_(i+1) at e_i, and its area is T_i = l_i^2 sin(alpha_i) sin(alpha_(i+1))/(2 sin(alpha_i + alpha_(i+1))) = 1/kappa_i. Otherwise kappa_i <= 0, and we put T_i = infinity and 1/T_i = 0. So 1/T_i = max(kappa_i, 0).
In a regular n-gon all T_i are c(n) A, and

    (7)   c(n) = tan(pi/n) tan(2 pi/n)/n = 2 sin^2(pi/n)/(n cos(2 pi/n)) = eps(n)/(2 cos(2 pi/n)).

**Lemma 8.** If z_1 + ... + z_n = 0, then sum_i kappa_i z_i^2 >= 2 sum_i z_(i-1) z_i/E_i.

*Proof.* Move the line of side i outwards by s eta_i, for real eta_i and small |s|. The area is then A + s sum l_i eta_i + s^2 q with

    2q = sum_i (2 eta_(i-1) eta_i/sin(alpha_i) - (cot(alpha_i) + cot(alpha_(i+1))) eta_i^2),

because the length of side i becomes l_i + s (eta_(i+1)/sin(alpha_(i+1)) + eta_(i-1)/sin(alpha_i) - (cot(alpha_i) + cot(alpha_(i+1))) eta_i) and the area is half the sum of the side lengths times the support numbers. The polygon for (s + s')/2 contains the mean of the polygons for s and s' (the vector sum, divided by 2), so by the Brunn-Minkowski inequality the square root of the area is a concave function of s. Its second derivative at 0 has the sign
of 4Aq - (sum l_i eta_i)^2, so (sum l_i eta_i)^2 >= 4Aq. Put eta_i = z_i/l_i. Then sum l_i eta_i = 0, so q <= 0. With l_(i-1) l_i sin(alpha_i) = 2 E_i and (cot(alpha_i) + cot(alpha_(i+1)))/l_i^2 = kappa_i/2 this says sum z_(i-1) z_i/E_i - (1/2) sum kappa_i z_i^2 <= 0. QED

**Lemma 9.** sum_i 1/T_i >= n/(c(n) A). Equality holds only for affinely regular polygons.

*Proof.* Put theta = 2 pi/n. The numbers z_i = cos(i theta) add up to 0, and so do z_i = sin(i theta). Add the two inequalities of Lemma 8: sum kappa_i >= 2 cos(theta) sum 1/E_i. By Lemma 1 the t_i = E_i/(eps(n) A) have sum t_i^(1/3) <= n, so by the inequality between means of powers sum 1/t_i >= n, with equality only for affinely regular polygons. As cos theta > 0 for n >= 5, with (7)

    sum 1/T_i >= sum kappa_i >= 2 cos(theta) n/(eps(n) A) = n/(c(n) A). QED

## 10. Proof of the upper bound in Theorem 3 (a)

We show: if k = 1 and n >= 5, or k >= 2 and n >= 5k - 1, then a convex n-gon P of area A lies in a convex polygon with n - k sides and area at most A (1 + k c(n)), and in one with smaller area unless P is affinely regular.

*Dropping sides.* Let I be a set of k <= n - 3 sides, no two adjacent, with all T_i, i in I, finite. If the lines of these sides are left out, the polygon bounded by the other lines is P together with the triangles over the sides in I: going around, it turns by alpha_i + alpha_(i+1) < pi at the new corners, and the total turn is still 2 pi, so it is a convex (n-k)-gon. Its area is A + sum_(i in I) T_i.

*k = 1.* By Lemma 9 the least T_i is at most c(n) A, and it is smaller unless P is affinely regular.

*k >= 2.* Induction on k; n >= 9. Then n - 1 >= 5k - 2 > 5(k-1) - 1 and n - 1 >= 8, so the statement is known for (n - 1, k - 1). Put t_i = T_i/(c(n) A) in (0, infinity] and define s by

    (1 + s c(n)) (1 + (k-1) c(n-1)) = 1 + k c(n),   that is   s = (k - (k-1) c(n-1)/c(n))/(1 + (k-1) c(n-1)).

**Lemma 10.** For k >= 2 and n >= 5k - 1 we have 2k/n <= s < 1.

*Case 1: some t_i < s.* Leaving out the side i gives an (n-1)-gon around P with area less than A (1 + s c(n)). By induction it lies in a convex polygon with n - k sides and area less than A (1 + s c(n))(1 + (k-1) c(n-1)) = A (1 + k c(n)).

*Case 2: t_i >= s for all i.* Put t'_i = min(t_i, k + 1), and let mu be the least value of sum_(i in I) t'_i over the sets I of k pairwise non-adjacent sides. If mu <= k, then the t'_i of the best set are all smaller than k + 1, so t'_i = t_i and T_i is finite there, and leaving out these sides gives a polygon of area A (1 + mu c(n)). So we have to show that mu >= k is possible only if P is affinely regular, and then mu = k.

Let mu >= k. Take lambda and z_i from (6), for the t'_i. Then t'_i >= max(s, lambda - z_i), as s < 1 < k + 1, and s < 1 <= lambda. The function z -> 1/max(s, lambda - z) is convex for 0 <= z <= lambda - s, with the values 1/lambda and 1/s at the ends, and equal to 1/s for larger z. So for all z >= 0 it is at most 1/lambda + z/(s lambda), the line through the two end points. Hence with (6) and 2k/s <= n

    sum 1/t_i <= sum 1/t'_i <= n/lambda + 2k (lambda - 1)/(s lambda) <= n/lambda + n (lambda - 1)/lambda = n.

By Lemma 9 sum 1/t_i >= n. So there is equality, P is affinely regular, all t_i are 1 and mu = k. QED

*Proof of Lemma 10.* Write delta = c(n-1)/c(n) - 1. As c decreases, delta > 0, so s < 1. The inequality s >= 2k/n says

    (8)   n (1 - (k-1) delta) >= 2k (1 + (k-1) c(n-1)).

The left side decreases and the right side increases with k. So it is enough to prove (8) for the largest k that n >= 5k - 1 allows, or for the real number k = (n+1)/5.

*9 <= n <= 40.* verify.py checks (8) for the largest integer k <= (n+1)/5, with fractions. The two sides are closest, for small n, at n = 9, k = 2: s = 0.4508... and 2k/n = 0.4444....

*n >= 40.* Put m = n - 1 >= 39, k = (m+2)/5, and u = 2 pi/x for real x >= 39. Then -(d/dx) ln c(x) = (1/x)(1 + u/sin u + 2u/sin 2u). The function (u/sin u + 2u/sin 2u - 2)/u^2 has a power series with positive coefficients, so it increases with u, and at u = 2 pi/39 it is less than 0.843; as 4 pi^2 * 0.843 < 34, the derivative is at most 3/x + 34/x^3. Integrating from m to m + 1, with ln(1 + 1/m) <= 1/m - 1/(2m^2) + 1/(3m^3) and
1/m^2 - 1/(m+1)^2 < 2/m^3,

    ln(c(n-1)/c(n)) <= 3/m - 3/(2m^2) + 35/m^3 =: h < 3/m.

Then delta <= e^h - 1 <= h + h^2/2 + (h^3/6)/(1 - h/4). Here h^2/2 <= 9/(2m^2) - 9/(2m^3) + 106.2/m^4 + 613/m^6 and the last term is at most 4.6/m^3. With 106.2/39 + 613/39^3 < 2.8 this gives

    delta <= 3/m + 3/m^2 + 40/m^3.

Also m^2 tan(pi/m) tan(2 pi/m) decreases with m and is less than 20 at m = 39, so c(n-1) <= 20/m^3. Now k - 1 = (m-3)/5 and (m-3) delta <= 3 + 3/m + 40/m^2 - 9/m = 3 - 6/m + 40/m^2 (we drop negative terms), so

    left side of (8) >= (m+1)(1 - (3 - 6/m + 40/m^2)/5) = 2m/5 + 8/5 - (34/5)/m - 8/m^2,
    right side of (8) <= (2(m+2)/5)(1 + ((m-3)/5)(20/m^3)) <= 2m/5 + 4/5 + (8/5)/m,

because (m+2)(m-3) < m^2. The difference is at least 4/5 - (42/5)/m - 8/m^2, which is positive for m >= 39. QED

## 11. Regular polygons, outside: end of the proof of Theorem 3

**Lemma 11.** Let P be the regular n-gon with inradius 1, n >= 5, 1 <= k <= n/2, m = n - k >= 3, A = n tan(pi/n), and let

    tau = (n - 2k) tan(pi/n) + k tan(2 pi/n) = A (1 + k c(n)).

If tau < 2 + pi/2, then tau is the least area of a convex polygon with at most m sides around P.

*Proof.* The two expressions for tau agree, because tan 2x - 2 tan x = tan^2(x) tan(2x). Leaving out k pairwise non-adjacent sides gives a polygon of area tau. Convex polygons with at most m sides that contain P and have bounded area lie in a bounded set, because P contains a disc; so there is one of least area, Q. Every side of Q touches P, since otherwise it could be moved inwards. Let phi_j in (0, pi) be the angles between consecutive outer normals of Q; their sum is 2 pi.

(a) *All sides of Q lie along sides of P.* Then they touch the unit circle, the area of Q is sum tan(phi_j/2), and phi_j = 2 pi r_j/n with integers r_j >= 1 of sum n; there are at most m of them. On [0, pi/2) tan is convex and tan(x + y) >= tan x + tan y. If there are fewer than m terms, some r_j >= 2, and splitting it into 1 and r_j - 1 does not raise the sum; so we may assume m terms. If r_i >= r_j + 2, replacing them by r_i - 1 and r_j + 1 does not raise the sum. In the end
all r_j are 1 or 2, because m < n <= 2m, and the sum is tau. So the area of Q is at least tau.

(b) *Some side L of Q does not lie along a side of P, and the angle between the normals of its two neighbours, phi_j + phi_(j+1), is less than pi.* L touches P in one vertex v only. The lines of the two neighbours of L meet in a point W beyond L, and Q is a convex region bounded by the other sides of Q minus the triangle that L cuts off at W. Turn L about v by a small angle; for both directions of turning the new line still supports P, and the new polygon contains P and has no more sides.
If v is an interior point of the side L, the area of the triangle cut off at W by a line through v is a function of the angle with only one critical point, a minimum (where v is the midpoint). So turning in at least one of the directions makes the triangle larger and Q smaller. If v is an end point of the side L, then v lies on the line of one of the neighbours. The triangle has the corners W, v and a point w on the other neighbour's line, and |Ww| is strictly monotone in the angle; so
one direction makes the triangle larger. In both cases Q does not have least area, a contradiction.

(c) *Some side of Q has phi_j + phi_(j+1) = psi >= pi.* All sides of Q have distance at least 1 from the centre of P. So Q contains the polygon with the same normals around the unit circle, with area sum tan(phi_j/2). By convexity the two terms next to the side give at least 2 tan(psi/4), and the others at least half their angles, together (2 pi - psi)/2. The sum 2 tan(psi/4) + pi - psi/2 has the derivative (1/2)(tan^2(psi/4)) >= 0, so it is at least 2 + pi/2, its value for psi = pi. So the area
of Q is larger than tau, a contradiction.

One of the three cases holds, since in the absence of (a) some side touches P only in a vertex, and then (b) or (c) applies to it. QED

*End of the proof of Theorem 3 (a).* tau = n tan(pi/n)(1 + k c(n)). For k >= 2, n >= 5k - 1 we have k <= (n+1)/5; n tan(pi/n), c(n) and ((n+1)/5) c(n) decrease with n, so tau is at most the value for n = 9, k = 2, which is 3.4980.... For k = 1 and n >= 8 it is at most the value for n = 8, which is 3.4852.... Both are smaller than 2 + pi/2 = 3.5707.... So Lemma 11 applies, and with section 10 this proves (a). (For k = 1 the value of tau is 4.041... for n = 6 and 3.661... for n = 7, and Lemma 11 says nothing.) QED

*Proof of Theorem 3 (b).* Let 2k < n <= 3k - 2, n >= 11, and N = n - 1 >= 10. Add to a regular N-gon R one more vertex, very close to the midpoint of a side and outside. This gives convex n-gons around R whose areas tend to that of R, and each polygon around them contains R. So g(n, n - k) is at least the least area of a convex polygon with at most n - k = N - (k-1) sides around R, divided by the area of R. By Lemma 11 this is 1 + (k-1) c(n-1), if N tan(pi/N)(1 + (k-1) c(N)) < 2 + pi/2.
Here 2(k-1) <= N - 2, and N tan(pi/N) and (N/2 - 1) c(N) = tan(pi/N) tan(2 pi/N)(1/2 - 1/N) decrease for N >= 10 (the logarithmic derivative of the last product is at most -2/N + 2/(N(N-2)) < 0), and for N = 10, k - 1 = 4 the value is 3.556 < 3.5707. So the condition holds.

As u/sin u >= 1, -(d/dx) ln c(x) >= 3/x for x > 4 (see the proof of Lemma 10). So c(n-1)/c(n) >= (n/(n-1))^3. With (k-1)/k >= (n-1)/(n+2)

    (k-1) c(n-1)/(k c(n)) >= n^3/((n-1)^2 (n+2)) = n^3/(n^3 - 3n + 2) > 1. QED

## 12. What the programs check, and what they do not

verify.py, with whole numbers and fractions only: the ten pairs of section 4; the three polygons of section 7; for the two defects of section 8 the convexity, D and 3 delta/D; inequality (8) for 9 <= n <= 40. The bounds for pi come from two series for the arc tangent.

check_lemmas.py, from the definitions, on examples, in floating point and partly in fractions: Lemma 1 and Lemma 2 (the least value over the weights is computed); the derivatives, (0), (2), (3) and the step to (4) for arbitrary weights; Lemma 3 by listing all extreme points for n <= 7; the estimates of section 3, and Theorem 1 itself on random polygons with n <= 11, by going through all sets of vertices; Lemma 5 by going through all sets; the comparison in section 6 and in its remark, and Theorem 2 (a) on polygons for (7, 3), (9, 4), (10, 4);
the margins for the first two polygons of section 7, with another method (exactly k dropped vertices);
Lemma 6 on random polygons, over all sets S; the limit in section 8 against polygons with up to 10^5 vertices; the length formula, Lemma 8 and Lemma 9 with triangles and areas computed from intersections of lines; the estimates in the proof of Lemma 10; Theorem 3 (a) for (n, k) = (9, 2) on random polygons; the value tau, the numbers in section 11, and the comparison in Theorem 3 (b).

Not checked by any program: the compactness and the limit cases in Lemma 2, the discussion of equality in Theorems 1 and 3, the cases (b) and (c) of Lemma 11 (only the numbers), and the error terms O(...) in section 8 (only their size on examples). The value f(5, 3), and Theorem 3 for k = 1 and n = 6, 7, are quoted and not checked.
