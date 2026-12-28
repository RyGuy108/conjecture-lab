# Proof: the least sum of squared distances in a convex polygon

The question is remaining open problem 1 on p. 354 of G. Larcher, F. Pillichshammer, "The Sum of Distances Between Vertices of a Convex Polygon with Unit Perimeter", Amer. Math. Monthly 115 (2008) 350-355: "Give a best possible lower bound for T_n and a corresponding convex polygon."

**Theorem 1.** Let n >= 3 and let x_1, ..., x_n be the vertices of a convex n-gon of perimeter P. Then

    (1)   T_n = sum_{i<j} |x_i - x_j|^2  >=  (n^2 - 1)/(8n) * P^2,

and the constant is best possible for every n. For n = 3 equality holds only for the equilateral triangle. For n >= 4 equality never holds for a strictly convex polygon (with an angle of 180 degrees allowed, n = 4 has equality); polygons whose ratios T_n/P^2 tend to the constant tend, after scaling to P = 1 and moving, to the isosceles triangle with base (n-1)/(2n), with the other n - 3 vertices at the midpoint of the base.

**Theorem 2** (closed polygons that need not be convex). Let n >= 3. For any points x_1, ..., x_n in a Euclidean space, not all equal, with P = sum |x_{i+1} - x_i| (indices mod n):

  - T_n >= t(n) P^2 with t(n) = 1/4 for n even and t(n) = 1/(4 cos^2(pi/(2n))) for n odd;
  - sum_{i<j} |x_i - x_j| >= s(n) P with s(n) = n/4 for n even and s(n) = (n+1)/4 for n odd.

Both are best possible in the plane and in higher dimensions. A. Dumitrescu, "Metric inequalities for polygons" (arXiv:0912.3929v4), proves s(n) >= n/4 and t(n) >= 1/8. All examples with equality are there: for s(n) with its Theorem 1, for t(n) with n even in its Introduction, and for t(n) with n odd, the star polygon of section 5, in the Remark after the proof of its Theorem 3. What is proved here beyond that paper are the lower bounds for t(n), and for s(n) with n odd.

Sections 1 to 4 prove Theorem 1, section 5 proves Theorem 2.

## 1. Set-up

Let D be the set of all (K; x_1, ..., x_n), where K is a compact convex set in the plane, K is the convex hull of the x_i, every x_i lies on the boundary of K, and K has perimeter 1. The points may coincide or lie on a side, and their order does not matter. A segment has no interior; all of it is boundary, and its perimeter
is twice its length. The vertices of a strictly convex n-gon of perimeter 1 give a member of D with the same T_n.

Let g be the centroid of the x_i and S = sum |x_i - g|^2. Then T_n = nS, and S is the least value of sum |x_i - z|^2 over all z, taken only at z = g. Up to translation D is compact, for three reasons. As the perimeter is 1, any two of the points are at most 1/2 apart; so after translations every sequence in D has a subsequence for which each x_i converges. The convex hull depends continuously on the points (in the Hausdorff distance), and the perimeter continuously on the hull, where a segment counts twice; so the limit hull has perimeter 1.
And a line through x_i that has K on one side has, along a further subsequence, a limit, which is a line through the limit of x_i with the limit hull on one side; so the limit points lie on the boundary. S is continuous in the points, so S has a minimum on D. We show

    (2)   S >= (1 - 1/n^2)/8   on D.

Fix a member of D where S is least. Let k be the number of extreme points (corners) of K. Take one of the x_i at each corner; the other m = n - k points are called extra. As the perimeter is 1, k >= 2.

**k = 2.** K is a segment of length 1/2, and its two ends alone give S >= (1/2)^2/2 = 1/8.

**The extra points for k >= 3.** Now g is in the interior of K, because it is a mean with positive weight at every corner. Let d be the distance from g to the boundary of K. If an extra point were not at a boundary point nearest to g, we could move it to one; K stays the same, sum |x_i - g|^2 falls, and so does S. This contradicts
minimality. So all extra points have distance d from g. A nearest boundary point is never a corner, since the disc of radius d about g lies in K and touches the boundary there; so it lies in the relative interior of a side and is the foot of the perpendicular from g to that side. Moving all extra points to one such foot H does not change
sum |x_i - g|^2, so S does not grow. As S was the minimum, it is the same, and g is also the centroid of the new points, because the least value of sum |x_i - z|^2 is taken only at the centroid. From now on all extra points are at H. If m = 0, let H be any nearest boundary point. Let v_1, ..., v_k be the corners in cyclic order, with H on the side v_1 v_2.

## 2. Three corners

Let k = 3, so m = n - 3. Take H as the origin, v_1 = (-a, 0), v_2 = (b, 0), v_3 = (x, y) with y > 0, and g = (0, d). Put c = a + b, R = 1 - c = |v_3 - v_1| + |v_3 - v_2|, t_1 = x + a, t_2 = b - x and u = t_1 - t_2. Then

    S = a^2 + b^2 + x^2 + (n-1) d^2 + (y - d)^2.

The least value of (n-1) d^2 + (y-d)^2 over d is (1 - 1/n) y^2. With a = t_1 - x and b = t_2 + x we get a^2 + b^2 + x^2 = t_1^2 + t_2^2 - 2xu + 3x^2 >= t_1^2 + t_2^2 - u^2/3 = c^2/2 + u^2/6. The corner v_3 lies on the ellipse with foci v_1, v_2 and distance sum R, at distance |u|/2 from its short axis, so
y^2 = (R^2 - c^2)(1 - u^2/R^2)/4, where R^2 - c^2 = 1 - 2c and c < 1/2. Hence

    (3)   S >= c^2/2 + u^2/6 + (1 - 1/n)(1 - 2c)(1 - u^2/R^2)/4.

The right side is linear in u^2, which lies in [0, R^2], so it is at least the smaller of its values at the ends.

  - u^2 = R^2: c^2/2 + (1-c)^2/6 = 1/8 + (2/3)(c - 1/4)^2 >= 1/8.
  - u = 0: with q = 1 - 1/n, c^2/2 + q(1 - 2c)/4 = (c - q/2)^2/2 + q(2 - q)/8 >= q(2-q)/8 = (1 - 1/n^2)/8.

This proves (2) for k = 3. If S = (1 - 1/n^2)/8, then u = 0 (the end u^2 = R^2 has a larger value), c = q/2 = (n-1)/(2n), x = u/3 = 0 and d = y/n: the triangle is isosceles with base (n-1)/(2n), and H is the midpoint of the base.

## 3. Four or more corners: the equations at the minimum

Let k >= 4. We show S >= 1/8, which is more than (2) asks for. For points v_1, ..., v_k and z near the corners and g put

    F(v, z) = sum_j |v_j - z|^2 + m dist(z, line v_1 v_2)^2,   P(v) = perimeter of v_1 v_2 ... v_k.

For all (v, z) near (corners, g), the polygon v is still strictly convex and the foot of the perpendicular from z to the line v_1 v_2 is still inside the side v_1 v_2 (for m > 0; for m = 0 it does not matter). So v together with m points at this foot is, after scaling, a member of D, and its value of S is at most F(v, z)/P(v)^2. Hence
F/P^2 has a local minimum at (corners, g), where P = 1 and F = S. So there grad F = L grad P with L = 2F/P. Now scale the picture so that L = 1. (Scaling lengths by w multiplies F by w^2 and P by w, so L by w.) Then S/P^2 in the old scale is F/P^2 = 1/(2P), and

    (4)   it is enough to show P <= 4.

Let theta_j in (0, pi) be the interior angle at v_j, c_j = cos theta_j, s_j = sin theta_j > 0. The derivative of P with respect to v_j is the sum of the two unit vectors that point from the neighbours of v_j to v_j; it points outward along the bisector of the angle and has length 2 cos(theta_j/2).

*Corners v_j with j >= 3, and all corners if m = 0.* The equation is 2(v_j - z) = grad_j P. So z lies on the bisector at v_j, |v_j - z| = cos(theta_j/2), and z has distance cos(theta_j/2) sin(theta_j/2) = s_j/2 from both sides at v_j. Two corners that follow each other share a side. Hence

    (5)   s_j = 2r for all these j, with one number r > 0.

*The corners v_1 and v_2 if m > 0.* Use the coordinates of section 2, so v_1 = (-a, 0), v_2 = (b, 0), z = (0, d), a, b, d > 0, c = a + b. If v_1 moves up by e, the line v_1 v_2 moves up by eb/c at H to first order, and by nothing if v_1 moves sideways; the tilt of the line changes the distance from z only to second order. So the equation at v_1 is 2(-a, -d) + (0, -2mdb/c) = (-1 - c_1, -s_1), and likewise at v_2. This gives

    (6)   2a = 1 + c_1,   2b = 1 + c_2,   2d(1 + mb/c) = s_1,   2d(1 + ma/c) = s_2,

so 2d <= s_1 and 2d <= s_2. The distance from z to the side v_k v_1 is a s_1 - d c_1, and this is r by (5) for v_k; the same holds for v_2 v_3. So

    (7)   2r = s_1 + c_1(s_1 - 2d) = s_2 + c_2(s_2 - 2d).

*The perimeter.* P is homogeneous of degree 1 and invariant under translations, so P = sum_j (v_j - z) . grad_j P. For the corners with (5) the term is 2 cos^2(theta_j/2) = 1 + c_j. For i = 1, 2 and m > 0 it is (1 + c_i)^2/2 + d s_i <= (1 + c_i)^2/2 + s_i^2/2 = 1 + c_i. With the exterior angles f_j = pi - theta_j, whose sum is 2 pi, we have

    (8)   P <= Q := sum_{j=1}^k (1 - cos f_j).

## 4. Four or more corners: Q <= 4

Let h(x) = (1 - cos x)/x on (0, pi]. The sign of h' is that of x cos(x/2) - sin(x/2), hence on (0, pi) that of x - tan(x/2). This is a concave function that is 0 at 0 and has slope 1/2 there and tends to -infinity, so h first rises and then falls. As h(pi/2) = h(pi) = 2/pi,

    (9)   h(x) <= h(y)   if 0 < x <= pi/2 and x <= y <= pi;   in particular h(x) <= 2/pi for 0 < x <= pi/2.

Indeed the maximum of h lies between pi/2 and pi. If y comes before it, h rises from x to y; if y comes after it, h(y) >= h(pi) = h(pi/2) >= h(x).

Let f in (0, pi/2] be the number with sin f = 2r. By (5) every f_j with j >= 3 (every f_j if m = 0) is f or pi - f. Let p be the number of these j with f_j = pi - f, where we take p = 0 if f = pi/2.

**m = 0.** The sum of the angles is p(pi - f) + (k - p) f = 2 pi.

  - p = 0: f = 2 pi/k <= pi/2 and Q = 2 pi h(f) <= 4.
  - p = 1: (k-2) f = pi and Q = (1 + cos f) + (k-1)(1 - cos f) = 2 + pi h(f) <= 4.
  - p = 2: (k-4) f = 0, so k = 4 and Q = 2(1 + cos f) + 2(1 - cos f) = 4.
  - p = 3: (6-k) f = pi with f < pi/2, so 6 - k > 2, against k >= 4.
  - p >= 4: each of the p angles pi - f is more than pi/2, so the sum is more than 2 pi. Impossible.

**m > 0.** By (6), s_1 - s_2 = 2dm(b-a)/c = dm(c_2 - c_1)/c. So theta_1 = theta_2, or, up to a reflection, theta_1 < theta_2 and s_1 < s_2. In the second case theta_1 + theta_2 < pi, because sin does not rise from theta_1 to theta_2 if theta_1 >= pi/2 or theta_2 >= pi - theta_1. Put M = k - 2 >= 2 and
G = sum_{j>=3} f_j = 2 pi - f_1 - f_2 = theta_1 + theta_2 < 2 pi. Then c_1 + c_2 = 2 cos(G/2) cos((theta_1 - theta_2)/2) <= 2 cos(G/2): in the first case there is equality, in the second cos(G/2) > 0. So Q <= 4 follows from

    (10)   sum_{j>=3} (1 - cos f_j)  <=  2 - 2 cos(G/2).

  - p = 0: f = G/M <= G/2 < pi and f <= pi/2, so by (9) the left side is G h(f) <= G h(G/2), which is the right side.
  - p = 1: G = pi + Nf with N = M - 2 >= 0 and Nf < pi. The left side is 2 + N(1 - cos f), the right side 2 + 2 sin(Nf/2). N = 0 is clear. N = 1: 2 sin^2(f/2) <= 2 sin(f/2). N = 2: 1 - cos f <= sin f, that is tan(f/2) <= 1. N >= 3: f < pi/3, N(1 - cos f) <= Nf^2/2, 2 sin(Nf/2) >= 2Nf/pi, and
    f/2 < 2/pi.
  - p = 2: G = 2 pi + (M-4) f < 2 pi, so M is 2 or 3. M = 2: both sides are 2 + 2 cos f. M = 3: G = 2 pi - f, the left side is 3 + cos f = 2 + 2 cos^2(f/2), the right side 2 + 2 cos(f/2).
  - p = 3: 3 pi + (M-6) f = G < 2 pi with f < pi/2 gives 6 - M > 2, so M < 4, and M >= p = 3. Let x = pi - f; then G = 3x with x in (pi/2, 2 pi/3). As G > pi, we have theta_1 = theta_2 = 3x/2 in (3 pi/4, pi). So c_1 < 0, and (7) and 2d <= s_1 give sin x = 2r <= s_1 = sin(3x/2) < sin(3 pi/4) < 0.71, while
    sin x > sin(2 pi/3) > 0.86. Impossible.
  - p >= 4: G > 4 pi/2 = 2 pi. Impossible.

So P <= Q <= 4, and S >= 1/8 by (4). This proves (2), and with it (1).

**Equality and sharpness.** By sections 1 to 4, equality in (2) needs k = 3, and after moving the extra points it is the configuration at the end of section 2. For n = 3 there are no extra points and c = 1/3: the equilateral triangle. Let n >= 4. The distances e from g to the two equal sides satisfy, by areas,
cd + 2e(1-c)/2 = cy with c = (n-1)/(2n) and d = y/n, so e = y(n-1)^2/(n(n+1)) > y/n = d since (n-1)^2 > n + 1 for n >= 4. So H is the only boundary point nearest to g, and all extra points were at H from the start (K and g did not change when we moved them). So the minimum on D is taken by one configuration only, up to congruence, and it is not strictly convex. By compactness, near-minimal
polygons are near it. It is a limit of strictly convex n-gons: move the n - 3 points apart, onto a very flat arc just outside the base. So the constant in (1) is best possible. QED

## 5. Proof of Theorem 2

**Squares.** Let the centroid be 0. Then T_n = n sum |x_i|^2, and by Cauchy-Schwarz P^2 <= n sum |x_{i+1} - x_i|^2 <= n mu sum |x_i|^2 = mu T_n, where mu is the largest eigenvalue of the Laplace matrix of the n-cycle: mu = max_j (2 - 2 cos(2 pi j/n)), which is 4 for n even and 2 + 2 cos(pi/n) = 4 cos^2(pi/(2n)) for n odd. Equality: for n even two
different points in turn; for n odd the star polygon x_i = (cos(i pi (n-1)/n), sin(i pi (n-1)/n)), whose sides are equal and whose coordinates are eigenvectors for mu.

**Distances.** Let n be odd. Project to a random direction: the length of a segment is a constant times the mean, over directions, of the length of its projection, so it is enough to treat points on a line. There, count for each real number y that is none of the points how many sides and how many of the segments x_i x_j contain it. If j points are
on one side of y, with 0 < j < n, at most 2 min(j, n-j) sides cross y, and exactly j(n-j) segments do. As j(n-j) = min(j, n-j) max(j, n-j) and max(j, n-j) >= (n+1)/2, the second number is at least (n+1)/4 times the first. Integrate over y. Equality: x_i takes two values in turn, with one value twice in a row; then P = (n-1) times their distance, and
the sum is (n-1)(n+1)/4 times it. For n even the same count gives n/4, with two values in turn. QED
