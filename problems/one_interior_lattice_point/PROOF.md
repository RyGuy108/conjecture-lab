# Proof: convex sets with one interior lattice point

The question is the Conjecture on p. 150 of P. W. Awyong, P. R. Scott, "Circumradius-diameter and width-inradius relations for lattice constrained convex sets", Bull. Austral. Math. Soc. 59 (1999) 147-152: for a compact convex set K in the plane with exactly one interior point of the lattice Z^2,

    2R - d <= sqrt2 (7/6 - sqrt3/2) = 0.4251...,   w - 2r <= (sqrt2/12)(5 + sqrt3) = 0.7933...,

"with equality when and only when" K is one equilateral triangle, of altitude 2.3802.... Here w is the width, r the inradius, R the circumradius and d the diameter of K.

**Theorem 1.** Both inequalities are false. Let w0 = sqrt(4 + sqrt3) = 2.394170..., and let E* be the equilateral triangle of altitude w0 with outer normals u_C, u_A, u_B, each 120 degrees counterclockwise from the one before, u_C = (-(1 + 2 sqrt3)/2, sqrt3/2)/w0, whose sides pass through p_C = (-1, 0), p_A = (-1, -1), p_B = (0, 1) in this order. Then 0 is the only interior lattice point of E*, and

    w - 2r = w0/3 = 0.798056...,   2R - d = (2/3)(2 - sqrt3) w0 = 0.427677....

**Theorem 2.** For every compact convex set K in the plane with exactly one interior lattice point

    (a)  w - 2r <= sqrt(4 + sqrt3)/3,       (b)  2R - d <= (2/3)(2 - sqrt3) sqrt(4 + sqrt3).

Equality in (a), and equality in (b), holds only for the images of E* under the symmetries of Z^2 (translations by lattice points, and the symmetries of the square).

**What is used from the literature:** only w <= 1 + sqrt2 for these sets (P. R. Scott, Quart. J. Math. Oxford 36 (1985) 105-111, as quoted on p. 151 of the source; the paper itself was not opened). **What is left to a program:** the case check in Lemma 3, done with integers in verify.py. All angles written as numbers in formulas are in radians, except where degrees are named.

## 1. Proof of Theorem 1

u_C is a unit vector, because (1 + 2 sqrt3)^2/4 + 3/4 = 4 + sqrt3 = w0^2. The altitude of an equilateral triangle with outer normals u_i whose sides pass through points p_i is the sum of the u_i . p_i, because the distances of an interior point to the sides add up to the altitude. With u_A = (-x/2 - (sqrt3/2) y, (sqrt3/2) x - y/2) and u_B = (-x/2 + (sqrt3/2) y, -(sqrt3/2) x - y/2) for u_C = (x, y),

    u_C . p_C + u_A . p_A + u_B . p_B = -x + (x + y)/2 + (sqrt3/2)(y - x) - (sqrt3/2) x - y/2 = -(1/2 + sqrt3) x + (sqrt3/2) y = w0.

The corners of E* are (-1.41277, -1.06385), (1.31927, -0.64120), (-0.41277, 1.51349), up to 10^-5. The distances of 0 from the three sides are all positive, and each of the other lattice points in the box spanned by the corners, (-1, 0), (-1, -1), (-1, 1), (0, -1), (0, 1), (1, 0), (1, -1), (1, 1), is on or outside a side: the first two and
(0, 1) are on their sides, and the other five are outside by more than 0.1. For an equilateral triangle of altitude w0, w = w0, r = w0/3, R = 2 w0/3 and d = 2 w0/sqrt3. This gives the two values. (verify.py checks a slightly smaller triangle with integers.) QED

## 2. The general inequalities, and a bound for |sum l_i u_i . p_i|

**Lemma 1.** For every compact convex set K with interior points, w - 2r <= w/3 and 2R - d <= (2/3)(2 - sqrt3) w. Equality in either holds only if K contains an equilateral triangle of altitude w.

These are inequalities (4) and (3) of the source. We need the set-ups of the proofs again.

*Set-up A.* Let z be the centre of a largest disc in K; its radius is r. The outer normals of K at the points where the disc touches the boundary of K have 0 in their convex hull, since otherwise the disc could be moved and enlarged. If 0 is a combination of two of them, they are opposite, K lies in a strip of width 2r, and w = 2r. Otherwise there are three
normals u_1, u_2, u_3 with 0 as a combination with positive coefficients, and K lies in the triangle T with these outer normals and with the disc as its incircle. Let H_i be the altitudes of T, d_i(x) the distance of x from side i (negative outside), and a_i = d_i/H_i the barycentric coordinates. As side i touches K, the width of K in the direction u_i is the largest
value of d_i on K, so there is a point A_i in K with

    (1)   d_i(A_i) >= w,  and  H_i >= w.

Put y_i = w/H_i, e_i = 1 - y_i >= 0, s = e_1 + e_2 + e_3. As the 1/H_i add up to 1/r,

    (2)   w/r = y_1 + y_2 + y_3 = 3 - s.

So w <= 3r, which is the first inequality. If w = 3r, then s = 0, H_i = w for all i, T is equilateral, and by (1) A_i is a corner of T.

*Set-up B.* The smallest disc containing K has radius R, and K meets its boundary in two opposite points, and then 2R = d, or in the corners of a triangle S with no obtuse angle. In the second case let V be the largest angle of S, 60 <= V <= 90 degrees. The longest side of S is 2R sin V <= d. The width of S is its altitude on the longest side, 2R sin(B) sin(C) with the
other two angles B and C. Their sum is fixed, so sin(B) sin(C) is least when one of them is as large as possible, that is V; the other is then 180 - 2V degrees. So

    (3)   w >= 2R * 2 sin^2(V) cos(V),   2R - d <= 2R (1 - sin V),   (2R - d)/w <= h(V) := (1 - sin V)/(2 sin^2(V) cos(V))   (V < 90 degrees).

(For V = 90 degrees d = 2R.) The derivative of log h is -tan(45 degrees + V/2) - 2 cot V + tan V < 0, as 45 degrees + V/2 > V. So h(V) <= h(60 degrees) = (2/3)(2 - sqrt3), with equality only for V = 60 degrees, when S is equilateral and w is its altitude. QED

**Lemma 2.** Let l_1, l_2, l_3 > 0 be the sides of a triangle of area F, let u_1, u_2, u_3 be its outer unit normals in counterclockwise order, so that the sum of the l_i u_i is 0, and let p_1, p_2, p_3 be points with signed area D. With d_k = |p_i - p_j|, {i, j, k} = {1, 2, 3},

    (4)   (sum l_i u_i . p_i)^2 <= (1/2) sum_k (l_i^2 + l_j^2 - l_k^2) d_k^2 + 8 F D,

and the right side is the largest value of the left side when the points are turned together.

*Proof.* Write vectors as complex numbers. sum l_i u_i . p_i is the real part of Q = sum l_i u_i conj(p_i), and turning the points multiplies Q by a number of absolute value 1. So the largest value of the square is |Q|^2. As the l_i u_i add up to 0, Q does not change when the points are translated. Now
|Q|^2 = sum_i l_i^2 |p_i|^2 + 2 sum_{i<j} l_i l_j Re(u_i conj(u_j) conj(p_i) p_j). Let g_k be the angle of the triangle opposite l_k. The real part of u_i conj(u_j) is -cos(g_k), with 2 l_i l_j cos(g_k) = l_i^2 + l_j^2 - l_k^2, and its imaginary part is -sin(g_k) for j following i, with l_i l_j sin(g_k) = 2F. The real part of conj(p_i) p_j is
(|p_i|^2 + |p_j|^2 - d_k^2)/2, its imaginary part is the cross product p_i x p_j. The terms with |p_i|^2 cancel: l_i^2 - (1/2)(l_i^2 + l_j^2 - l_k^2) - (1/2)(l_i^2 + l_k^2 - l_j^2) = 0. The terms with d_k^2 give the first sum in (4), and the cross products give 2 * 2F * (p_1 x p_2 + p_2 x p_3 + p_3 x p_1) = 8 F D. QED

We use it for three points with d_A^2 = 2, d_B^2 = 1, d_C^2 = 5, D = 1/2, as p_A = (-1, -1), p_B = (0, 1), p_C = (-1, 0) (in the order C, A, B). If l_A + l_B + l_C = 1, then F <= sqrt3/36, and (4) becomes

    (5)   (sum l_i u_i . p_i)^2 <= 2 l_A^2 + 3 l_B^2 - l_C^2 + sqrt3/9.

## 3. The lattice points next to a set that is almost an equilateral triangle

Let rho = 0.80307, and let E be an equilateral triangle with inradius rho, incentre z and outer normals u_0, u_1, u_2 (counterclockwise). The depth of a point p below side i is rho - u_i . (p - z). The projection of p to the direction of side i is a mean of the projections of the corners i + 1 and i + 2 of E, with two weights that add up to 1 (they need not be between 0 and 1):

    (6)   1/2 + (u_iy, -u_ix) . (p - z)/(2 sqrt3 rho)  for the corner i + 1,   and 1 minus this for the corner i + 2   (indices mod 3).

**Lemma 3** (checked by verify.py). Let z be in [-1/2, 1/2]^2, and let u_0 have an angle between 0 and 30 degrees. Then either

  - a lattice point p != 0 has |p - z| < 0.796 or has depth more than 0.07 below all three sides of E; or
  - there are lattice points p_0, p_1, p_2, not 0, in counterclockwise order, with squared distances 1, 2, 5 and |p_i - z| <= 1.6, such that p_i has depth more than 0.07 below the two sides other than i. Name the sides A, B, C so that the squared distances of the two points not named are d_A^2 = 2, d_B^2 = 1, d_C^2 = 5. The corners of E are named like the
    opposite sides. Then the weights of the corners A, B, C in the points p_i (two weights for each corner) are at most 0.90, 0.96 and 0.36.

The restriction on z and on the angle is no loss: a translation by a lattice point brings z into the square, and the symmetries of the square together with the numbering of the sides change the angle by multiples of 30 degrees. (Reflections are not needed for this.) verify.py cuts the set of all (angle, z) into 24,000 boxes and cuts a box further where needed; this gives 24,096 boxes, 22,782 with the first case and 1,314 with the second.

(With 1/2 in place of 0.796 the check passes too, because a point so close to z is deep below all three sides; so the first of the two conditions is not needed.)

**Lemma 4** (from E to the sets we need). Let K be a compact convex set with exactly one interior lattice point, let T be a triangle with inradius r' and incentre z, and let A_1, A_2, A_3 be points of K in T. Assume that

  - |r' - rho| <= 0.0065, the angles of T differ from 60 degrees by at most 0.0149, and |r' - rho| + 1.6 * (largest difference of an angle) <= 0.029;
  - the barycentric coordinates of A_i in T other than a_i add up to at most e_i <= 0.0125;
  - every lattice point other than the one in the interior of K has distance at least 0.796 from z.

Then, after a symmetry of Z^2 and with the names A, B, C for the sides of T (and the A_i), there are lattice points p_A, p_B, p_C with the distances and the orientation of Lemma 3 such that p_i lies on or beyond the line through A_j and A_k, seen from A_i. Moreover, write the point of this line that has the same projection to the direction of side i of T as p_i as g A_j + (1 - g) A_k. Let G_j be the
largest of 0 and the two weights of A_j that arise (from i and from k). Then G_A <= 0.99, G_B <= 1.05, G_C <= 0.45.

*Proof.* Some lattice point has distance at most sqrt2/2 < 0.796 from z. By the third assumption it is the interior lattice point of K, and no other one is so close. Move it to 0; then z is in [-1/2, 1/2]^2, because 0 is the lattice point nearest to z. Let E have incentre z and one normal in common with T. The other two normals of E and T differ by the
difference of an angle of T from 60 degrees. So for |p - z| <= 1.6 the depths of p below corresponding sides of E and T differ by at most 0.029.

The corners of T have distance less than 1.4273 from the points where the incircle touches the sides next to them (see below), so the sides of T are shorter than 2.86, and its altitudes H_i are at most 2.5. The points of the segment A_j A_k have depth at most 0.0125 * 2.5 < 0.0313 below side i. The slope of this line against side i is less than 0.0313/2.6 < 0.0121, and beyond
the ends of the segment it leaves T, and also the disc |p - z| <= 1.6, within a distance of 0.1. So inside T and inside that disc the line has depth less than 0.033 below side i. Hence

  - a lattice point p != 0 with depth more than 0.07 below all three sides of E has depth more than 0.041 below the three sides of T, so it is strictly inside the triangle A_1 A_2 A_3 and interior to K. This is impossible. (Such a p has |p - z| <= 1.6: the corners of E have distance 2 rho < 1.6062 from z, and the points of E with larger distance than 1.6 are within 0.01 of a corner,
    where the depth below two sides is less than 0.07.)
  - a lattice point p != 0 with depth more than 0.07 below the two sides j and k of E and |p - z| <= 1.6 has depth more than 0.041 below the sides j and k of T, so it is strictly on the inner side of the lines A_i A_k and A_i A_j. As it is not interior to K, it is on or beyond the third line A_j A_k.

After a rotation of the lattice by a multiple of 90 degrees and a renumbering, a normal of E has an angle between 0 and 30 degrees. The first case of Lemma 3 would give a second interior lattice point of K or contradict the third assumption. So the second case holds, and gives p_A, p_B, p_C.

*The weights.* Let v be the unit vector along side i of T, M = (A_j - A_k) . v and N = (p_i - A_k) . v, so that g = N/M, and let M' = 2 sqrt3 rho = 2.7819..., N' and g' = N'/M' be the same for E and its corners. The corner j of T has the coordinate +- r' cot(half its angle) along v with respect to z. This differs from +- sqrt3 rho, the value for E, by at most
0.0065 * 1.7321 + 0.8096 * (0.0149/2)/sin^2(29.5 degrees) < 0.0362, so it is less than 1.4273. A_j is within 2.86 * 0.0125 < 0.0363 of the corner j along v. So |M - M'| < 0.145 and |N - N'| < 1.6 * 0.0149 + 0.0725 < 0.0964. By Lemma 3 both weights of the corners of E in p_i are at most 0.96, so 0 < g' <= 0.96, and
|g - g'| = |(N - N') - g' (M - M')|/M < (0.0964 + 0.96 * 0.145)/2.6369 < 0.09. This gives the bounds for G_A, G_B, G_C. QED

## 4. Proof of (a)

Let K be compact and convex with exactly one interior lattice point and w - 2r >= w0/3. By Lemma 1, w >= w0. Write w = w0 (1 + q); by Scott's theorem w <= 1 + sqrt2, so 0 <= q < 0.00838. Take set-up A; w = 2r is impossible. By (2) and 2r <= w - w0/3,

    (7)   s = 3 - w/r <= 3 - 2w/(w - w0/3) = (w - w0)/(w - w0/3) = q/(2/3 + q) <= 1.5 q,   and s < 0.01242.

*Lemma 4 applies to T.* By (1) the barycentric coordinate a_i(A_i) is at least w/H_i = 1 - e_i, so the other two add up to at most e_i <= s. By (2) the inradius r = w/(3 - s) is between w0/3 > 0.7980 and (1 + sqrt2)/2.98758 < 0.8081, so |r - rho| < 0.0051. The sides of T are proportional to the 1/H_i, that is, to y_1, y_2, y_3, which lie in [1 - s, 1]; so its angles differ
from 60 degrees by less than 0.0149, and 0.0051 + 1.6 * 0.0149 < 0.029. The open disc of radius r about z is interior to K and holds one lattice point at most, so all others have distance at least r > 0.796 from z.

Take p_A, p_B, p_C from Lemma 4, and let l_i = y_i/(3 - s) = r/H_i, so that l_A + l_B + l_C = 1 and the sum of the l_i u_i is 0. For the points of T and also outside T, d_i(x) = r - u_i . (x - z). Let q_i be the point of the line A_j A_k with the same projection to side i as p_i. As p_i is on or beyond the line, d_i(p_i) <= d_i(q_i) = g d_i(A_j) + (1 - g) d_i(A_k). Hence

    r - sum l_i u_i . p_i = sum l_i d_i(p_i) <= r sum_i (g a_i(A_j) + (1 - g) a_i(A_k)) <= r (G_A e_A + G_B e_B + G_C e_C) =: r X,

because A_j occurs with its coordinates a_i and a_k only, and these are not negative and add up to at most e_j. X is less than 1, so (5) and r = w/(3 - s) give

    (8)   w^2 (1 - X)^2 <= 2 y_A^2 + 3 y_B^2 - y_C^2 + (sqrt3/9)(3 - s)^2 <= w0^2 - 5.154 e_A - 7.154 e_B + 0.846 e_C + 3.2 s^2.

(With y = 1 - e the constant term is 4 + sqrt3 = w0^2, the linear terms are -4 e_A - 6 e_B + 2 e_C - (2 sqrt3/3) s, and 2 sqrt3/3 = 1.1547...; the squares add at most 3 s^2 + (sqrt3/9) s^2.) On the other side w^2 (1 - X)^2 = w0^2 ((1 + q)(1 - X))^2 >= w0^2 (1 + 2(q - X - qX)) >= w0^2 + 11.464 q - 11.561 X, since 2 w0^2 = 11.4641... and
q < 0.00838. With the bounds for G_A, G_B, G_C,

    (9)   11.464 q <= (11.561 * 0.99 - 5.154) e_A + (11.561 * 1.05 - 7.154) e_B + (11.561 * 0.45 + 0.846) e_C + 3.2 s^2 <= 6.30 s + 3.2 s^2 <= 9.45 q + 7.2 q^2 <= 9.52 q.

So q = 0, and s = 0 by (7). Then w = w0, T is equilateral with altitude w0, and the A_i are its corners, so K = T. This proves (a), as w - 2r = w0/3 then. In the case of equality there is equality in (5) with l_i = 1/3 and in d_i(p_i) <= 0: the sides of T pass through the p_i, and their directions are the ones for which the left side of (4) is largest; there is one such position. All lattice triangles with squared
sides 1, 2, 5 are images of one another under the symmetries of Z^2, so we may take the points of Theorem 1; E* has its sides through them and the largest altitude, w0. So K is E* or its image under a symmetry of Z^2. QED

## 5. Proof of (b)

Let c = (2/3)(2 - sqrt3) w0 = 0.427677..., and let K be compact and convex with exactly one interior lattice point and 2R - d >= c. By Lemma 1, w >= w0. Take set-up B; 2R = d is impossible. By (3) and Scott's theorem c <= h(V)(1 + sqrt2). As h is decreasing and (1 + sqrt2) h(60 degrees + 0.0028) < 0.42747 < c, the largest angle of S is 60 degrees + x with 0 <= x < 0.0028, and all angles of S lie
between 60 degrees - 2x and 60 degrees + x.

*Lemma 4 applies to T = S, with the A_i its corners and e_i = 0.* The smallest altitude of S is the width of S, at most w <= 1 + sqrt2; by the proof of (3) it is at least (2R - d)/h(V) >= c/h(60 degrees) = w0. The altitudes of S are inversely proportional to its sides, so the largest one is at most sin(60 degrees + 0.0028)/sin(60 degrees - 0.0056) < 1.0050 times the smallest. So all three are between 2.3941
and 2.4264, and the inradius r', with 1/r' the sum of the 1/H_i, is between 0.7980 and 0.8089. So |r' - rho| < 0.0065, and 0.0065 + 1.6 * 0.0056 < 0.029. The open incircle of S is interior to K, so all lattice points but one have distance at least 0.7980 from its centre.

Take p_A, p_B, p_C from Lemma 4; they are on or beyond the sides of S. Let s_A, s_B, s_C be the sines of the angles of S, so that its sides are 2R s_i, and P = s_A s_B s_C. The area F of S is 2R^2 P, and 2F = sum 2R s_i u_i . (a point of side i) <= sum 2R s_i u_i . p_i. So (4) with D = 1/2 gives

    4R^2 P^2 <= N := 2 s_A^2 + 3 s_B^2 - s_C^2 + 2P,

    (10)   c <= 2R - d <= 2R (1 - s_max) <= f := (1 - s_max) sqrt(N)/P,     s_max = sin(60 degrees + x).

For three angles of 60 degrees N = (3/4)(4 + sqrt3) and P = 3 sqrt3/8, so f = (1 - sqrt3/2)(4/3) w0 = c. We show that f < c if x > 0. Let the angles A, B, C of S be 60 degrees plus a, b and -a - b; these three numbers are at most x, one of them is x, so they are at least -2x and their absolute values add up to at most 4x. Move along the segment from (0, 0) to (a, b). At a point of it, with the angles A, B, C there and the largest angle V there,
the derivative of log f in the direction (a, b, -a - b) is

    (11)   -x cos(V)/(1 - sin V) + N'/(2N) - (a cot A + b cot B - (a + b) cot C),
           N' = 2a sin(2A) + 3b sin(2B) + (a + b) sin(2C) + 2P (a cot A + b cot B - (a + b) cot C).

At 60 degrees the brackets with cot vanish, and (11) is -(2 + sqrt3) x + 0.10072... (3a + 4b) <= -3.732 x + 0.706 x. All angles on the segment are within 0.0056 of 60 degrees. There cos(V)/(1 - sin V) >= 2 + sqrt3; the cotangents are within 0.0076 of cot(60 degrees), so the brackets are at most 0.0076 * 4x < 0.031 x; sin(2A) and the like change by at most 0.0057, so N' changes by at most
0.0057 * 9x + 1.32 * 0.031 x < 0.1 x; and N stays between 4.27 and 4.33. So N'/(2N) changes by less than 0.02 x, and (11) is at most (-3.732 + 0.706 + 0.02 + 0.031) x < -2.9 x. Hence log f decreases along the segment, and f < c for x > 0, against (10).

So x = 0, S is equilateral, and (10) holds with equality throughout. In particular 2R = (4/3) w0, S has altitude w0, and as in section 4 S is E* or its image under a symmetry of Z^2; assume S = E*. If K had a point y outside E*, then y would be strictly beyond a side of E*. This side has one of p_A, p_B, p_C in its relative interior (section 1; the points are not corners), and such a point is interior to the convex hull
of E* and y, so to K. But 0 is interior to E* and K, and K has only one interior lattice point. So K = E*, and (b) is proved with its case of equality. QED

## 6. What the programs check

verify.py: Theorem 1 with integers for a triangle that is smaller by the factor 1 - 10^-6, and Lemma 3. check_lemmas.py: from the definitions, on random examples in floating point, Theorem 1, Lemma 1 with (1) to (3), Lemma 2 with (5), the numbers in Lemma 4, the chain that leads to (8), (9), (10) and (11), and both statements of Theorem 2 on random triangles and polygons with one interior lattice point. Not checked by any program: the argument
of Lemma 4 from depths to interior points (only its numbers are), the two discussions of equality, and Scott's theorem.
