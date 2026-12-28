# Proof: which solution points of a spatial election are unique

The questions are from C. A. Tovey, "The finagle point and the epsilon-core: a comment on Bräuninger's proof", J. Theoretical Politics 23 (2011) 135-139 (author's copy, p. 3), and from Z. Nganmeni's thesis, Université de Cergy-Pontoise 2016, p. 112. STATEMENT.md quotes both.

## 0. Definitions and results

**Voters and winning sets.** The voters are points v_1, ..., v_n of R^m, not necessarily different; |.| is the Euclidean norm. W is a proper simple game on {1, ..., n}: a family of sets, called winning, that contains {1, ..., n}, does not contain the empty set, contains every set that includes a winning one, and never contains both a set and its complement. The main example is **majority rule**, for odd or even n: a set is winning if it has more than n/2 elements.

The point y **beats** z if {i : |v_i - y| < |v_i - z|} is winning. Win(x) is the set of the points that beat x. It is open, because for a fixed winning set the points that this set prefers to x form an intersection of open balls. It does not contain x. It is bounded, because it lies in the union of the balls about the v_i through x. A **core point** is a point x with empty Win(x). For majority rule, y does not beat x if and only if at least half of the voters v have |v - x| <= |v - y|.

**Three numbers.** D(y, d) and B(y, d) are the closed and the open ball with centre y and radius d.

- The **finagle radius** f(x) is the least d >= 0 such that for every y other than x some point of D(x, d) is not beaten by y. A **finagle point** is a point where f is least.
- vol(x) is the volume (m-dimensional measure) of Win(x). A **strong point** is a point where vol is least.
- For majority rule, the **epsilon radius** eps(x) is the least e >= 0 such that for every y at least half of the voters v have |v - x| <= |v - y| + e. The **eps\*-core** is the set of the points where eps is least.

**Theorem 1.** Let m = 2 and let W be a proper simple game without a core point. Then there is exactly one finagle point, and f has no other local minimum. For majority rule with an odd number of voters in the plane there is always exactly one finagle point, also if there is a core point.

**Theorem 2.** Let m >= 2 and let W be a proper simple game without a core point. Then vol is a convex function and there is exactly one strong point. For majority rule with an odd number of voters there is always exactly one strong point.

**Theorem 3.** For majority rule with the nine voters

  (-96, 0, ±40), (48, 84, ±40), (48, -84, ±40), (8, 0, 0), (-4, 7, 0), (-4, -7, 0)

in R^3 there are at least two finagle points and the eps\*-core has at least two points. The same holds in R^m for every m > 3, with zeros as the further coordinates.

Theorem 3 rests on a finite calculation in whole numbers (section 4, part B), which verify.py does. Whether the eps\*-core is always a single point **in the plane** for odd n stays open here.

## 1. The win set and the finagle radius

For a unit vector u put M(u) = max over S in W of min over i in S of v_i.u. This is a continuous function of u. The set {i : v_i.u > c} is winning if and only if M(u) > c, and {i : v_i.u >= M(u)} is winning. For majority rule with odd n, M(u) is the median of the numbers v_i.u. Put r_x(u) = 2 (M(u) - x.u).

**(1)** For t > 0 the point x + tu beats x if and only if t < r_x(u). Indeed |v - x - tu| < |v - x| means v.u > x.u + t/2. More generally, for s > 0, the point y beats y - su if and only if M(u) > y.u - s/2; this is (1) with x = y - su and t = s. (For the plane and majority rule, (1) is in Feld, Grofman and Miller, Public Choice 59 (1988) 37-50, p. 40.)

**(2)** M(u) + M(-u) <= 0, and so r_x(u) + r_x(-u) <= 0. Otherwise the winning sets {i : v_i.u >= M(u)} and {i : v_i.u <= -M(-u)} are disjoint, and then the complement of a winning set is winning, which is excluded.

**(3)** r_{x+e}(u) = r_x(u) - 2 e.u.

**(4)** If D(y, d) is contained in the open set Win(x), then so is D(y, d') for some d' > d, because D(y, d) is compact.

**Lemma 1.** f(x) is the largest d such that some open ball of radius d is contained in Win(x), and f(x) = 0 if Win(x) is empty.

*Proof.* Let d > 0 and let y be different from x. We show that y beats every point of D(x, d) if and only if D(y, d) is contained in Win(x). If |y - x| <= d, both fail: y is in D(x, d) and does not beat itself, and x is in D(y, d) and does not beat itself. Let |y - x| > d. Each point of D(x, d) is y - su for a unit vector u and some s > 0. For a fixed u whose line {y - su} meets D(x, d) with s > 0, these s form an interval [s_1, s_2] with s_1 > 0. The midpoint of the chord is the foot of the perpendicular from x, which is at s = u.(y - x), so s_1 + s_2 = 2 u.(y - x). The reflection in the point (x + y)/2 takes y - su to x + su and D(x, d) to D(y, d). So the points of D(y, d) on the ray from x in direction u are the x + su with the same s_1 <= s <= s_2. By (1), y beats all y - su with s_1 <= s <= s_2 if and only if M(u) > y.u - s_1/2. Here y.u - s_1/2 = x.u + (s_1 + s_2)/2 - s_1/2 = x.u + s_2/2. So the condition is s_2 < r_x(u), which by (1) says that all x + su with s_1 <= s <= s_2 beat x. Every point of either ball occurs for some u. This proves the equivalence.

By definition, a number d > 0 is not admissible for f(x) exactly if some y beats all of D(x, d), so exactly if a closed ball of radius d fits into Win(x). The set of these d is an interval that begins at 0, if it is not empty, and has no last element by (4). So the least admissible d exists and is the supremum of the radii of the closed balls in Win(x). As Win(x) is bounded, some sequence of such balls with radii tending to f(x) has convergent centres, and the open ball of radius f(x) about the limit is contained in Win(x). A larger open ball does not fit, since it contains a closed ball of a radius above f(x). QED

(The equivalence holds for whole balls only. For a single point z it is false that y beats z if and only if x + y - z beats x.)

**f has a minimum.** First, |f(x) - f(x')| <= |x - x'|, because D(x', d + |x - x'|) contains D(x, d). Second, f(x) tends to infinity with |x|: let c be the point of the convex hull of the voters nearest to x, D = |x - c| and H the diameter of the hull. For every voter v we have (v - c).(x - c) <= 0, so |v - x|^2 >= |v - c|^2 + D^2, and since |v - x| + |v - c| <= D + 2H,

  |v - x| - |v - c| >= D^2 / (D + 2H).   (5)

So all voters prefer each point of the open ball of radius D^2/(D + 2H) about c to x. This ball is in Win(x). Hence f has a minimum. If there is no core point, then f > 0 everywhere, since Win(x) is open and not empty.

**Critical balls.** Let f(x) = d > 0. A point y with B(y, d) contained in Win(x) is called critical for x. The set Y of the critical points is not empty (Lemma 1), closed and bounded. As x is not in Win(x), |y - x| >= d. Let C_y be the set of the unit vectors u whose ray from x meets B(y, d). It is an open cap about the direction of y - x with angular radius arcsin(d/|y - x|) <= 90 degrees, with equality only for |y - x| = d. For u in C_y let h_y(u) be the distance from x to the far end of the part of the ray in B(y, d). By (1), 0 < h_y(u) <= r_x(u).

**Lemma 2.** Let y be critical for x and let e be a vector with e.u <= 0 for all u in C_y. Then B(y + e, d) is contained in Win(x + e), and f(x + e) >= f(x).

*Proof.* The point x + e + tu, t > 0, lies in B(y + e, d) only if u is in C_y and t < h_y(u). By (3), h_y(u) <= r_x(u) <= r_{x+e}(u). Now use (1). QED

**Lemma 3.** If moreover m = 2 and e is not 0, then f(x + e) > f(x).

*Proof.* We translate x + e to the origin and y + e to y_0 = y - x. Let O = {tu : u a unit vector, 0 < t < r_{x+e}(u)}, which is an open set by (1). We know that B(y_0, d) is contained in O. The set C_y is an open arc contained in the closed half circle e.u <= 0, and so in the open half circle e.u < 0. Hence h_y(u) <= r_x(u) < r_{x+e}(u) for u in C_y.

Which points of D(y_0, d) can be outside O? On a ray with direction in C_y, none except possibly the origin. If |y_0| = d, the other rays meet D(y_0, d) in the origin only. If |y_0| > d, the origin is not in D(y_0, d), and the only other points of D(y_0, d) are the two points Tu_1 and Tu_2 where the tangents from the origin touch, with T = sqrt(|y_0|^2 - d^2) > 0; here u_1 and u_2 are the ends of the arc C_y. By continuity r_x(u_j) >= T. So Tu_j is in O if e.u_j < 0. We have e.u_j <= 0 for both j, and since the arc is shorter than 180 degrees, e.u_j = 0 for at most one j. So in all cases at most one point p of D(y_0, d) is outside O, and p lies on the boundary circle.

If there is no such p, then (4) gives a larger ball. Otherwise put q = (p - y_0)/d and y_s = y_0 - sq for s > 0. Let z be in D(y_s, d). If |z - y_0| < d, then z is in O. Otherwise |z - y_0| >= d >= |z - y_s|, and |z - y_s|^2 = |z - y_0|^2 + 2s (z - y_0).q + s^2 gives (z - y_0).q <= -s/2 < 0. The point w = y_0 + d (z - y_0)/|z - y_0| then lies in the set E = {w in D(y_0, d) : (w - y_0).q <= 0}, and |z - w| = |z - y_0| - d <= s. The set E is compact and does not contain p, so it is contained in O, and so is a neighbourhood of E. Hence D(y_s, d) is contained in O for small s, and (4) gives a larger ball in O. In both cases f(x + e) > d by Lemma 1. QED

## 2. Uniqueness in the plane

**Lemma 4.** Let m = 2, let x be a local minimum of f with f(x) = d > 0, and let e be different from 0. Then C_y is contained in {u : e.u <= 0} for some critical y.

*Proof. Step 1: |y - x| > d for all critical y.* Suppose |y - x| = d and put q = (y - x)/d. Then C_y = {u : q.u > 0} and h_y(u) = 2d q.u, so r_x(u) >= 2d q.u there. By (2), r_x(u) <= -2d |q.u| for all u with q.u < 0. Put x_s = x + sq with 0 < s < d. By (3), r_{x_s}(u) <= -2(d - s) |q.u| < 0 for q.u < 0. For small s we have f(x_s) >= f(x) > 0, so x_s has a critical point y', and since r_{x_s} > 0 on C_{y'}, this arc is contained in {u : q.u >= 0}. Lemma 3 for x_s and the vector -sq gives f(x) > f(x_s) >= f(x), a contradiction.

*Step 2.* For critical y let K_y be the closure of C_y. By Step 1 it is a closed arc shorter than 180 degrees, and it depends continuously on y in the compact set Y. So K, the union of all K_y, is compact. We have r_x > 0 on K: on C_y this is known, and at the ends of the arc r_x >= T > 0 as in the proof of Lemma 3. By (2), K and -K are disjoint.

Suppose that the lemma is false, so that every C_y meets {u : e.u > 0}. We claim that there is a unit vector q with q.u > 0 for all u in K. Measure angles from the direction of e. If neither 90 nor -90 degrees is in K, then every K_y lies in (-90, 90), and q = e/|e| will do. Otherwise, after a reflection, 90 is in K, and then -90 is not. Let U be the union of those K_y that contain 90. These y form a closed set, so U is a closed arc [90 - b, 90 + a] with a, b >= 0. As U and -U are disjoint, a + b < 180. Every other K_y contains neither 90 nor -90 and meets (-90, 90), so it lies in (-90, 90). It is disjoint from -U, which contains [-90, -90 + a], so it lies in (-90 + a, 90). Also 90 - b > -90 + a. So K is contained in (-90 + a, 90 + a]. As K is compact, it is contained in (-90 + a + h, 90 + a + h) for some small h > 0, and we take q in the direction a + h.

*Step 3.* Let x_s = x + sq with s > 0 tending to 0. Then d_s = f(x_s) >= d for small s, and d_s tends to d. Let y_s be critical for x_s. Some sequence of the y_s converges to a point y. We show that y is critical for x. Let x + tu with t > 0 be in B(y, d). Then x + t'u is in B(y, d) for some t' > t, and for small s in the sequence x_s + t'u is in B(y_s, d_s), so that t' < r_{x_s}(u) by (1). In the limit t < t' <= r_x(u). So x + tu is in Win(x). The point x itself is not in B(y, d), because |y_s - x_s| >= d_s. So y is critical, and |y - x| > d by Step 1. Hence the closures of the arcs C_{y_s} converge to K_y, which is contained in the open half circle q.u > 0, and for small s in the sequence C_{y_s} is contained in it too. Lemma 3 for x_s and the vector -sq gives f(x) > f(x_s) >= f(x), a contradiction. QED

**Proof of Theorem 1.** Let x be a local minimum of f with f(x) > 0, and let e be different from 0. By Lemma 4 some critical y has C_y contained in {u : e.u <= 0}, and Lemma 3 gives f(x + e) > f(x). So x is the only point where f is least, and f has no other local minimum. If there is no core point, then f > 0 everywhere, and a minimum exists by section 1.

If there is a core point, then f = 0 exactly at the core points (Lemma 1), so these are the finagle points. By (1), x is a core point if and only if M(u) <= x.u for all u. For majority rule with odd n we have M(-u) = -M(u), so x.u = M(u) for all u, and there is at most one core point. QED

For even n the finagle points can form a segment: for two voters every point between them is a core point. By the theorem, uniqueness fails in the plane only if there are at least two core points.

## 3. The strong point

**Proof of Theorem 2.** By (1), Win(x) is the set of the x + tu with 0 < t < r_x(u). In polar coordinates about x,

  vol(x) = (1/m) ∫ max(r_x(u), 0)^m du = (2^m/m) ∫ max(M(u) - x.u, 0)^m du,   (6)

where the integrals are over the unit sphere. The function g(t) = max(t, 0)^m is convex and M(u) - x.u is affine in x. So the integrand is convex in x for every u, and vol is convex. It is also continuous, and it tends to infinity with |x|, because Win(x) contains a ball of radius D^2/(D + 2H) by (5). So a minimum exists.

Let vol(x_0) = vol(x_1) be the least value, with x_0 different from x_1. By convexity the midpoint x' of x_0 and x_1 has the same value. The integrand is continuous in u, so for every u we have g(t') = (g(t_0) + g(t_1))/2 with t_i = M(u) - x_i.u and t' = (t_0 + t_1)/2. For m >= 2 this happens only if t_0 = t_1 or both are <= 0. Indeed g is strictly convex on [0, ∞), and if t_0 > 0 > t_1, then g(t') <= (t_0/2)^m < t_0^m/2. So M(u) - x_0.u <= 0 for every u with x_0.u different from x_1.u. These u are dense in the sphere, so by continuity M(u) <= x_0.u for all u, and x_0 is a core point. If there is no core point, this is a contradiction, and there is exactly one strong point.

If there are core points, then the strong points are the core points, because a non-empty open set has positive volume. For majority rule with odd n there is at most one core point, as in the proof of Theorem 1. QED

So the win set of x is in general not convex, but its volume is a convex function of x.

## 4. Nine voters in space

Majority rule with odd n = 2k + 1. For given x and y, the number e satisfies the condition in the definition of eps(x) if and only if at most k voters v have |v - x| - |v - y| > e. So eps(x) is the supremum over all y of the (k+1)-th largest of the n numbers |v - x| - |v - y|. For nine voters this is the fifth largest.

**(7)** eps(x) <= f(x), and |eps(x) - eps(x')| <= |x - x'|. For the first part let y differ from x. Some x' in D(x, f(x)) is not beaten by y, so at least half of the voters have |v - x| <= |v - x'| + f(x) <= |v - y| + f(x). The second part is clear from the definition. (The first part is the first half of Theorem 1 of Tovey 2011, who credits it to T. Bräuninger, J. Theoretical Politics 19 (2007) 173-191. It is repeated because it is short.) By (5) with y = c, eps tends to infinity with |x|. So eps has a minimum.

Let V be the nine voters of Theorem 3 and a = 93/20.

**Part A: eps(x) >= a and f(x) >= a for every x = (x_1, x_2, 0, ..., 0).** Put

  y_1 = (113/10, 0, 0), y_2 = (-561/100, 10, 0), y_3 = (-59/10, -491/50, 0),

with zeros as further coordinates if m > 3. For each k there are five voters v, which form a set S_k, with

  |v - y_k| + a <= |v|.   (8)

This is checked in whole numbers by verify.py. So for v in S_k and every z in B(y_k, a) we have |v - z| < |v|, which is the same as |z|^2 < 2 z.v.

Moreover, for every unit vector w = (w_1, w_2, 0, ..., 0) some k has w.y_k >= a. For the vectors w of this plane with w.y_k <= a for all three k form a triangle, because 0 lies inside the triangle y_1 y_2 y_3. The corner with w.y_j = w.y_k = a has |w| = a |y_j - y_k| / |det(y_j, y_k)|, and verify.py checks that this is less than 1 for all three corners. So the triangle lies inside the unit circle.

Let x = (x_1, x_2, 0, ..., 0). If x is not 0, choose k for w = -x/|x|; if x = 0, choose any k. For z in B(y_k, a) we get w.z > w.y_k - a >= 0, so z.x <= 0. For v in S_k this gives |z|^2 < 2 z.v <= 2 z.(v - x), so

  |v - x - z| < |v - x| for all z in B(y_k, a) and all v in S_k.

The supremum of the left side over z in this ball is |v - x - y_k| + a. Hence |v - x| - |v - (x + y_k)| >= a for five voters, and eps(x) >= a. By (7) also f(x) >= a.

**Part B: f(p) < a for p = (0, 0, 4) in R^3.** If f(p) >= a, then by Lemma 1 some open ball B(y, a) is contained in Win(p). This is excluded by a finite list. Win(p) lies in the union of the balls about the voters through p, and so in the cube with centre 0 and half side 256. This cube is split into halves of the side again and again, until each small cube is of one of two kinds: either at least five voters have no point in it that is closer to them than p, and then it has no point of Win(p) and y cannot be in it; or there is a point z that does not beat p and is less than a away from every point of the cube, and then y cannot be in it, since z would be in B(y, a). The list has 588 cubes of the first kind and 652 of the second. verify.py checks it in whole numbers.

**The step to R^m, m > 3.** We regard R^3 as the set of the points of R^m whose further coordinates are 0, and write f_m and eps_m for the two functions in R^m. For x in R^3 we have f_m(x) <= f_3(x). To see this, let B(y + y', d) in R^m be contained in the win set of x in R^m, with y in R^3 and y' orthogonal to R^3. For z in R^3 with |z - y| < d the point z + y' is in this ball, so |v - z|^2 + |y'|^2 = |v - z - y'|^2 < |v - x|^2 for a winning set of voters v, and z beats x in R^3. So the ball of R^3 with centre y and radius d is contained in the win set of x in R^3. Now use Lemma 1.

**Proof of Theorem 3.** Let F be f_m or eps_m, m >= 3, and p = (0, 0, 4, 0, ..., 0). By Part B, the step to R^m and (7), F(p) < a. The set V does not change if the third coordinate changes its sign, and neither does it if a further one does. So the set of the points where F is least does not change either. If it had only one point, then this point would be of the form (x_1, x_2, 0, ..., 0), where F >= a > F(p) by Part A. This is a contradiction. QED

**More voters.** If every voter of V is replaced by h voters at the same place, more than half of the 9h voters prefer y to x if and only if at least five of the nine places do. So Theorem 3 also holds with 9h voters, for every h >= 1.

**Nearby voters.** Let every voter move by at most h. Then each of the numbers |v - x| - |v - y| changes by at most 2h, and so does eps(x). So for small h the values of eps on the plane x_3 = 0 of R^3 are at least a - 2h, and the values at (0, 0, 4) and (0, 0, -4) are smaller than that. The least value of eps on each of the closed half spaces x_3 >= 0 and x_3 <= 0 is then attained outside the plane x_3 = 0, and eps has at least two local minima. So several local minima are not an accident of the symmetry; only the equality of the two values is.

## 5. What is not settled, and what the programs check

- **The eps\*-core in the plane.** The proof of Theorem 1 does not carry over, since two coalitions that attain eps(x) can have directions that are opposite to each other. Theorem 3 says nothing about the plane.
- It is not claimed that nine is the least number of voters for Theorem 3.
- **By verify.py, in whole numbers:** (8), the triangle in Part A, and the list in Part B.
- **By check_lemmas.py, in floating point on examples:** (1), (2), (3), and the equivalence in the proof of Lemma 1, for random voters in the plane and in space; Theorem 1 by descents from different starts; (6) by counting small cubes, and the convexity; the conclusion of Part A at 2000 points of the plane; the first part of (7); and f and eps at 0 and at (0, 0, 4), about 4.758 and 4.487, by a separate search.
- Lemmas 2, 3 and 4 are not tested one by one, only through Theorem 1. The step to R^m is not tested.
