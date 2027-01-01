# Proof: which solution points of a spatial election are unique

The questions are from C. A. Tovey, "The finagle point and the epsilon-core: a comment on Bräuninger's proof", J. Theoretical Politics 23 (2011) 135-139 (author's copy, p. 3), and from Z. Nganmeni's thesis, Université de Cergy-Pontoise 2016, p. 112. STATEMENT.md quotes both.

## 0. Definitions and results

**Voters and winning sets.** The voters are points v_1, ..., v_n of R^m, not necessarily different; |.| is the Euclidean norm. W is a proper simple game on {1, ..., n}: a family of sets, called winning, that contains {1, ..., n}, does not contain the empty set, contains every set that includes a winning one, and never contains both a set and its complement. Hence **any two winning sets have a common voter**: otherwise the complement of the first includes the second and is winning too. The main example is **majority rule**, for odd or even n: a set is winning if it has more than n/2 elements.

The point y **beats** z if {i : |v_i - y| < |v_i - z|} is winning. For a winning set S let Win_S(x) be the set of the points that all voters of S prefer to x, which is the intersection of the open balls about the v_i, i in S, whose spheres pass through x. Win(x) is the set of the points that beat x, so the union of the Win_S(x). It is open and does not contain x. It is bounded, because it lies in the union of the balls about the v_i through x. A **core point** is a point x with empty Win(x). For majority rule, y does not beat x if and only if at least half of the voters v have |v - x| <= |v - y|.

**Three numbers.** D(y, d) and B(y, d) are the closed and the open ball with centre y and radius d.

- The **finagle radius** f(x) is the least d >= 0 such that for every y other than x some point of D(x, d) is not beaten by y. A **finagle point** is a point where f is least.
- vol(x) is the volume (m-dimensional measure) of Win(x). A **strong point** is a point where vol is least.
- The **epsilon radius** eps(x) is the least e >= 0 such that for no y the set {i : |v_i - x| > |v_i - y| + e} is winning. For majority rule this says that for every y at least half of the voters v have |v - x| <= |v - y| + e, which is Tovey's definition. The **eps\*-core** is the set of the points where eps is least.

**Theorem 1.** Let m = 2 and let W be a proper simple game.

 (i) If there is no core point, then there is exactly one finagle point, the eps\*-core is exactly one point, and neither f nor eps has another local minimum.

 (ii) If there are core points, then they are the finagle points and they form the eps\*-core, and every local minimum of f or of eps is a core point.

 (iii) For majority rule with an odd number of voters there is always exactly one finagle point, and the eps\*-core is always exactly one point.

**Theorem 2.** Let m >= 2 and let W be a proper simple game without a core point. Then vol is a convex function and there is exactly one strong point. For majority rule with an odd number of voters there is always exactly one strong point.

**Theorem 3.** For majority rule with the nine voters

  (-96, 0, ±40), (48, 84, ±40), (48, -84, ±40), (8, 0, 0), (-4, 7, 0), (-4, -7, 0)

in R^3 there are at least two finagle points and the eps\*-core has at least two points. The same holds in R^m for every m > 3, with zeros as the further coordinates.

**Theorem 4.** Let m = 2, let W be a proper simple game and let c >= 0. Each of the sets {x : f(x) <= c} and {x : eps(x) <= c} is empty, or compact and connected with a connected complement (it has no holes).

(For majority rule the set {eps <= c} is the epsilon-core for epsilon = c in the sense of Tovey.) Theorem 3 shows that Theorem 4 fails in space. Theorem 3 rests on a finite calculation in whole numbers (section 4, part B), which verify.py does.

In the plane both radii are treated by one theorem on sets of functions on the circle (Theorem 5 in section 2). A printed example in the literature does not agree with Theorem 1; section 5 deals with it.

## 1. The win set and the two radii

For a unit vector u and a winning set S put M_S(u) = min over i in S of v_i.u, and let M(u) = max over S in W of M_S(u). These are continuous functions of u. The set {i : v_i.u > c} is winning if and only if M(u) > c, and {i : v_i.u >= M(u)} is winning. For majority rule with odd n, M(u) is the median of the numbers v_i.u. Put r_x(u) = 2 (M(u) - x.u).

**(1)** For t > 0 the point x + tu is in Win_S(x) if and only if t < 2 (M_S(u) - x.u), and it beats x if and only if t < r_x(u). Indeed |v - x - tu| < |v - x| means v.u > x.u + t/2. More generally, for s > 0, the point y beats y - su if and only if M(u) > y.u - s/2; this is (1) with x = y - su and t = s. (For the plane and majority rule, (1) is in Feld, Grofman and Miller, Public Choice 59 (1988) 37-50, p. 40.)

**(2)** M_S(u) + M_S'(-u) <= 0 for all winning sets S and S', and so M(u) + M(-u) <= 0 and r_x(u) + r_x(-u) <= 0. Indeed S and S' have a common voter v, and M_S(u) <= v.u and M_S'(-u) <= -v.u.

**(3)** r_{x+e}(u) = r_x(u) - 2 e.u, and the same holds for 2 (M_S(u) - x.u).

**(4)** If a closed ball D(y, d) is contained in an open set, then so is D(y, d') for some d' > d, because D(y, d) is compact.

**Lemma 1.** f(x) is the largest d such that some open ball of radius d is contained in Win(x), and f(x) = 0 if Win(x) is empty.

*Proof.* Let d > 0 and let y be different from x. We show that y beats every point of D(x, d) if and only if D(y, d) is contained in Win(x). If |y - x| <= d, both fail: y is in D(x, d) and does not beat itself, and x is in D(y, d) and does not beat itself. Let |y - x| > d. Each point of D(x, d) is y - su for a unit vector u and some s > 0. For a fixed u whose line {y - su} meets D(x, d) with s > 0, these s form an interval [s_1, s_2] with s_1 > 0. The midpoint of the chord is the foot of the perpendicular from x, which is at s = u.(y - x), so s_1 + s_2 = 2 u.(y - x). The reflection in the point (x + y)/2 takes y - su to x + su and D(x, d) to D(y, d). So the points of D(y, d) on the ray from x in direction u are the x + su with the same s_1 <= s <= s_2. By (1), y beats all y - su with s_1 <= s <= s_2 if and only if M(u) > y.u - s_1/2. Here y.u - s_1/2 = x.u + (s_1 + s_2)/2 - s_1/2 = x.u + s_2/2. So the condition is s_2 < r_x(u), which by (1) says that all x + su with s_1 <= s <= s_2 beat x. Every point of either ball occurs for some u. This proves the equivalence.

By definition, a number d > 0 is not admissible for f(x) exactly if some y beats all of D(x, d), so exactly if a closed ball of radius d fits into Win(x). The set of these d is an interval that begins at 0, if it is not empty, and has no last element by (4). So the least admissible d exists and is the supremum of the radii of the closed balls in Win(x). As Win(x) is bounded, some sequence of such balls with radii tending to f(x) has convergent centres, and the open ball of radius f(x) about the limit is contained in Win(x). A larger open ball does not fit, since it contains a closed ball of a radius above f(x). QED

(The equivalence holds for whole balls only. For a single point z it is false that y beats z if and only if x + y - z beats x.)

**Lemma 2.** eps(x) is the largest d such that some open ball of radius d is contained in one of the sets Win_S(x), S in W, and eps(x) = 0 if they are all empty.

*Proof.* Let e > 0. The set {i : |v_i - x| > |v_i - y| + e} is winning if and only if some winning S has |v_i - y| + e < |v_i - x| for all i in S. For each i this inequality says that D(y, e) is contained in the open ball about v_i through x. So e is not admissible for eps(x) exactly if some closed ball of radius e fits into some Win_S(x). There are finitely many S, and the end of the proof of Lemma 1 applies to each of them. QED

So the finagle radius asks for the largest ball in the union Win(x), and the epsilon radius for the largest ball in one of its parts Win_S(x). In particular eps(x) <= f(x). Both are 0 exactly at the core points, because a non-empty open set contains a ball.

**Both radii tend to infinity with |x|.** Let c be the point of the convex hull of the voters nearest to x, D = |x - c| and H the diameter of the hull. For every voter v we have (v - c).(x - c) <= 0, so |v - x|^2 >= |v - c|^2 + D^2, and since |v - x| + |v - c| <= D + 2H,

  |v - x| - |v - c| >= D^2 / (D + 2H).   (5)

So all voters prefer each point of the open ball of radius D^2/(D + 2H) about c to x. This ball is in Win_S(x) for S = {1, ..., n}, and f(x) >= eps(x) >= D^2/(D + 2H).

## 2. The plane

In this section m = 2. A direction is a unit vector. Let G be a non-empty set of continuous real functions on the unit circle that is compact in the maximum norm, such that

  (A) N(u) + N'(-u) <= 0 for all N, N' in G, also for N = N', and all directions u.

For our purpose finite sets G are enough. For N in G and a point x let

  O_N(x) = {x + tu : u a direction, 0 < t < 2 (N(u) - x.u)}.

This set does not contain x. The set of all pairs (x, z) with z in O_N(x) is open, because for z different from x the condition is |z - x| < 2 (N(u) - x.u) with u = (z - x)/|z - x|, and both sides are continuous. In particular O_N(x) is open. The sets O_N(x) are bounded, uniformly for N in G and x in a bounded set. Let F(x) be the supremum of the radii of the open discs that are contained in some O_N(x), N in G, and F(x) = 0 if all these sets are empty.

**Theorem 5.** If x is a local minimum of F and F(x) > 0, then F(x') > F(x) for all x' different from x.

**The two examples.** For G = {M} we have O_M(x) = Win(x) by (1), and F = f by Lemma 1. For G = {M_S : S in W} we have F = eps by (1) and Lemma 2. Condition (A) is (2) in both cases. The voter whom two winning sets have in common is what makes the proof work for the epsilon radius: two discs that lie in the sets of two different coalitions are never seen from x in opposite directions.

**Limits of discs.** (B) Let x_k -> x, N_k -> N in G, y_k -> y and d_k -> d > 0, and let B(y_k, d_k) be contained in O_{N_k}(x_k). Then B(y, d) is contained in O_N(x), and |y - x| >= d.

*Proof.* The point x_k is not in O_{N_k}(x_k), so |y_k - x_k| >= d_k. In the limit |y - x| >= d, and x is not in B(y, d). Let x + tu with t > 0 be in B(y, d). Then x + t'u is in B(y, d) for some t' > t, so x_k + t'u is in B(y_k, d_k) for large k, and t' < 2 (N_k(u) - x_k.u). In the limit t < t' <= 2 (N(u) - x.u). QED

If F(x) > 0, then by (B), with x_k = x, the supremum F(x) is attained: some N in G and some y have B(y, F(x)) contained in O_N(x). We call such a pair (N, y) **critical** for x. By (B) the set of the critical pairs of x is compact.

F is continuous. If x_k -> x and F(x_k) -> d > 0, then (B) gives F(x) >= d. Conversely, let a closed disc D(y, d') be contained in O_N(x). As the set of the pairs (x, z) above is open and D(y, d') is compact, D(y, d') is contained in O_N(x') for all x' near x. So F(x') >= d' for these x'.

**Directions.** Let d = F(x) > 0 and let (N, y) be critical for x. By (B), |y - x| >= d. Let C_y be the set of the directions whose ray from x meets B(y, d). It is an open arc about the direction of y - x with half angle arcsin(d/|y - x|) <= 90 degrees, with equality only for |y - x| = d. For u in C_y let h_y(u) be the distance from x to the far end of the part of the ray in B(y, d). Then

  0 < h_y(u) <= 2 (N(u) - x.u) for u in C_y.   (C)

**Lemma 3.** Let (N, y) be critical for x, d = F(x) > 0, and let e be a vector other than 0 with e.u <= 0 for all u in C_y. Then F(x + e) > F(x).

*Proof.* Since C_y is an open arc contained in the closed half circle e.u <= 0, it is contained in the open half circle e.u < 0. Let O = O_N(x + e) and y_0 = y + e. By (C) and N(u) - (x + e).u = N(u) - x.u - e.u, we have h_y(u) < 2 (N(u) - (x + e).u) for u in C_y.

Which points of D(y_0, d) can be outside O? The points of D(y_0, d) are the x + e + tu with x + tu in D(y, d). On a ray with direction u in C_y all those with t > 0 are in O, because t <= h_y(u). If |y - x| = d, the other rays meet D(y_0, d) only in x + e itself. If |y - x| > d, then x + e is not in D(y_0, d), and the other rays meet D(y_0, d) only in the two points x + e + T u_1 and x + e + T u_2 where the tangents touch; here T = sqrt(|y - x|^2 - d^2) > 0, and u_1 and u_2 are the ends of the arc C_y. By continuity, (C) gives T <= 2 (N(u_j) - x.u_j). So x + e + T u_j is in O if e.u_j < 0. We have e.u_j <= 0 for both j, and since the arc is shorter than 180 degrees, e.u_j = 0 for at most one j. So in all cases at most one point p of D(y_0, d) is outside O, and p lies on the boundary circle.

If there is no such p, then (4) gives a larger disc in O. Otherwise put q = (p - y_0)/d and y_s = y_0 - sq for s > 0. Let z be in D(y_s, d). If |z - y_0| < d, then z is in O. Otherwise |z - y_0| >= d >= |z - y_s|, and |z - y_s|^2 = |z - y_0|^2 + 2s (z - y_0).q + s^2 gives (z - y_0).q <= -s/2 < 0. The point w = y_0 + d (z - y_0)/|z - y_0| then lies in the set E = {w in D(y_0, d) : (w - y_0).q <= 0}, and |z - w| = |z - y_0| - d <= s. The set E is compact and does not contain p, so it is contained in O, and so is a neighbourhood of E. Hence D(y_s, d) is contained in O for small s, and (4) gives a larger disc in O. In both cases F(x + e) > d. QED

**Lemma 4.** Let x be a local minimum of F with F(x) = d > 0, and let e be different from 0. Then C_y is contained in {u : e.u <= 0} for some critical pair (N, y) of x.

*Proof. Step 1: |y - x| > d for all critical pairs.* Suppose that (N, y) is critical and |y - x| = d, and put q = (y - x)/d. Then C_y = {u : q.u > 0} and h_y(u) = 2d q.u, so 2 (N(u) - x.u) >= 2d q.u there by (C). By (A), every N' in G has 2 (N'(u) - x.u) <= -2 (N(-u) + x.u) <= -2d |q.u| for all u with q.u < 0. Put x_s = x + sq with 0 < s < d. Then 2 (N'(u) - x_s.u) <= -2 (d - s) |q.u| < 0 for q.u < 0. For small s we have F(x_s) >= F(x) > 0, so x_s has a critical pair (N', y'), and by (C) for this pair the arc C_{y'} is contained in {u : q.u >= 0}. Lemma 3 for x_s and the vector -sq gives F(x) > F(x_s) >= F(x), a contradiction.

*Step 2: a direction q with q.u > 0 for all directions to the critical discs.* For a critical pair let K_y be the closure of C_y. By Step 1 it is a closed arc shorter than 180 degrees, and it depends continuously on y. The set of the critical pairs is compact, so the union K of all K_y is compact. For a critical pair (N, y) and u in K_y we have N(u) - x.u > 0: on C_y this is (C), and at the ends of the arc 2 (N(u) - x.u) >= T > 0 as in the proof of Lemma 3. So K and -K are disjoint: if u were in K_y and -u in K_{y'} for critical pairs (N, y) and (N', y'), then 0 < N(u) - x.u + N'(-u) + x.u = N(u) + N'(-u), against (A).

Suppose that the lemma is false, so that every C_y meets {u : e.u > 0}. We claim that there is a direction q with q.u > 0 for all u in K. Measure angles in degrees from the direction of e. If neither 90 nor -90 is in K, then every K_y is a connected set that avoids both and meets (-90, 90), so it lies in (-90, 90), and q = e/|e| will do. Otherwise, after a reflection, 90 is in K, and then -90 is not. Let U be the union of those K_y that contain 90. These pairs form a compact set, and each of these arcs is shorter than 180, so U = [90 - b, 90 + a] with 0 <= a, b < 180. If a + b >= 180, then U would contain the opposite directions 90 + a and 90 + a - 180. So a + b < 180. Every other K_y contains neither 90 nor -90 and meets (-90, 90), so it lies in (-90, 90). It is disjoint from -U, which contains [-90, -90 + a], so it lies in (-90 + a, 90). Also 90 - b > -90 + a. So K is contained in (-90 + a, 90 + a]. As K is compact, it is contained in (-90 + a + h, 90 + a + h) for some small h > 0, and we take q in the direction a + h.

*Step 3.* Let x_s = x + sq with s > 0 tending to 0. Then d_s = F(x_s) >= d for small s, and d_s tends to d, as F is continuous. Let (N_s, y_s) be critical for x_s. A sequence of these pairs converges to a pair (N, y), which is critical for x by (B). By Step 1, |y - x| > d. Hence the closures of the arcs C_{y_s} converge to K_y, which is contained in the open half circle q.u > 0, and for small s in the sequence C_{y_s} is contained in it too. Lemma 3 for x_s and the vector -sq gives F(x) > F(x_s) >= F(x), a contradiction. QED

*Proof of Theorem 5.* Let e be different from 0. By Lemma 4 some critical pair (N, y) of x has C_y contained in {u : e.u <= 0}, and Lemma 3 gives F(x + e) > F(x). QED

**Proof of Theorem 1.** Let F be f or eps. Both are continuous, tend to infinity with |x| by section 1, and are 0 exactly at the core points. So F has a least value.

(i) If there is no core point, the least value is positive. By Theorem 5 it is attained at one point only, and any local minimum is this point.

(ii) If there are core points, then F is least, namely 0, exactly at these. A local minimum x with F(x) > 0 would have F(x') > F(x) > 0 for all other x' by Theorem 5, which is false for a core point x'.

(iii) By (1), x is a core point if and only if M(u) <= x.u for all u. For majority rule with odd n we have M(-u) = -M(u), so x.u = M(u) for all u, and there is at most one core point. Now use (i) and (ii). QED

For even n the finagle points can form a segment, and so can the eps\*-core: for two voters every point between them is a core point. By the theorem, uniqueness fails in the plane only if there are at least two core points.

**Proof of Theorem 4.** Let F be f or eps, and let A = {F <= c} be non-empty. It is compact, since F is continuous and tends to infinity.

*A is connected.* Suppose that A is the union of two disjoint non-empty compact sets A_1 and A_2. Then F has a least value on each. Let x_i be a point of A_i where it is attained. Near x_i every point is in A_i or has F > c >= F(x_i), so x_i is a local minimum of F. If F(x_1) > 0, then Theorem 5 gives F(x_2) > F(x_1), so F(x_2) > 0, and Theorem 5 for x_2 gives F(x_1) > F(x_2), a contradiction. In the same way F(x_2) > 0 is impossible. So both are core points. By the proof of (iii) the set of the core points is {x : M(u) <= x.u for all u}. This is a convex set, it is contained in A, and it meets both A_1 and A_2, a contradiction.

*A has no holes.* Suppose that the open set {F > c} has a bounded component G_0. On its boundary F = c, so the maximum of F on the closure of G_0 is attained at a point p of G_0. Let (N, y) be critical for p, and let e = -s (y - p) with s > 0. Every direction u in C_y has an angle of less than 90 degrees with y - p, so e.u < 0, and F(p + e) > F(p) by Lemma 3. For small s the point p + e is in G_0, a contradiction. So the complement of A has no bounded component. As A is bounded, the complement is connected. QED

**Remark (a continuum of voters).** Let the voters be given by a probability measure mu on the plane with compact support Z, and call S winning if mu(S) > 1/2. Any two winning sets meet. The functions M_S(u) = inf of v.u over v in S and Z, S winning, are bounded and satisfy |M_S(u) - M_S(u')| <= C |u - u'| with one constant C, so by the theorem of Arzelà and Ascoli the closure G of their set in the maximum norm is compact, and (A) holds on it. If a closed disc is contained in O_N(x) for a limit N of functions M_S, it is contained in O_{M_S}(x) for some S, by compactness. By the argument of Lemma 2, with a slightly smaller radius where the infimum is not attained, F is the epsilon radius defined by these winning sets. So Theorem 5 applies to it. Nothing below uses this remark.

**Remark (why the plane).** Lemma 3 in the boundary case and Step 2 of Lemma 4 use the plane. In space Step 2 fails: caps on the sphere whose union K is disjoint from -K need not lie in a common open half sphere. Theorem 3 shows that the statement itself is false there.

## 3. The strong point

**Proof of Theorem 2.** By (1), Win(x) is the set of the x + tu with 0 < t < r_x(u). In polar coordinates about x,

  vol(x) = (1/m) ∫ max(r_x(u), 0)^m du = (2^m/m) ∫ max(M(u) - x.u, 0)^m du,   (6)

where the integrals are over the unit sphere. The function g(t) = max(t, 0)^m is convex and M(u) - x.u is affine in x. So the integrand is convex in x for every u, and vol is convex. It is also continuous, and it tends to infinity with |x|, because Win(x) contains a ball of radius D^2/(D + 2H) by (5). So a minimum exists.

Let vol(x_0) = vol(x_1) be the least value, with x_0 different from x_1. By convexity the midpoint x' of x_0 and x_1 has the same value. The integrand is continuous in u, so for every u we have g(t') = (g(t_0) + g(t_1))/2 with t_i = M(u) - x_i.u and t' = (t_0 + t_1)/2. For m >= 2 this happens only if t_0 = t_1 or both are <= 0. Indeed g is strictly convex on [0, ∞), and if t_0 > 0 > t_1, then g(t') <= (t_0/2)^m < t_0^m/2. So M(u) - x_0.u <= 0 for every u with x_0.u different from x_1.u. These u are dense in the sphere, so by continuity M(u) <= x_0.u for all u, and x_0 is a core point. If there is no core point, this is a contradiction, and there is exactly one strong point.

If there are core points, then the strong points are the core points, because a non-empty open set has positive volume. For majority rule with odd n there is at most one core point, as in the proof of Theorem 1. QED

So the win set of x is in general not convex, but its volume is a convex function of x.

## 4. Nine voters in space

Majority rule with odd n = 2k + 1. For given x and y, the number e satisfies the condition in the definition of eps(x) if and only if at most k voters v have |v - x| - |v - y| > e. So eps(x) is the supremum over all y of the (k+1)-th largest of the n numbers |v - x| - |v - y|. For nine voters this is the fifth largest.

**(7)** eps(x) <= f(x), and |eps(x) - eps(x')| <= |x - x'|. The first part is in section 1. (For majority rule it is the first half of Theorem 1 of Tovey 2011, who credits it to T. Bräuninger, J. Theoretical Politics 19 (2007) 173-191.) The second part is clear from the definition. Both radii are continuous and tend to infinity with |x| by section 1, so both have a minimum: |f(x) - f(x')| <= |x - x'| holds because D(x', d + |x - x'|) contains D(x, d): with d = f(x), every y other than x fails to beat some point of D(x, d), and y = x does not beat x itself, which is in D(x, d). So f(x') <= f(x) + |x - x'|, and the same with x and x' exchanged.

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

## 5. A printed example with three local minima

C. A. Tovey, "A finite exact algorithm for epsilon-core membership in two dimensions", Math. Social Sciences 60 (2010) 178-180, read in the author's copy of 16 August 2010, section 5 (p. 4), gives an example for majority rule in the plane, "in which the function eps(x) has at least three local minima". (The journal version was not read.) The voters are (4, 8), (6, 3), (11, 14), (1, 5) and (9, 2.5), and the three places are those in the table. By Theorem 1 there can be only one local minimum, so the example cannot be right as printed in this copy.

This can be checked by hand. If three of the five voters have |v - x| - |v - y| >= b for some y, then eps(x) >= b by definition. The table gives such a y for each of the three places, with the distances of three voters from x and from y. In each row the least of the three differences is well above the printed value.

| x | printed eps(x) | y | three voters v: \|v - x\| - \|v - y\| | eps(x), computed |
| --- | --- | --- | --- | --- |
| (5.504, 4.998) | 0.261 | (3.75, 7.5) | (4, 8): 3.358 - 0.559; (11, 14): 10.547 - 9.737; (1, 5): 4.504 - 3.717 | 0.7988 |
| (6.065, 5.935) | 0.235 | (5.25, 3.5) | (6, 3): 2.936 - 0.901; (1, 5): 5.151 - 4.507; (9, 2.5): 4.518 - 3.881 | 0.6436 |
| (5.469, 4.525) | 0.251 | (3.5, 7.5) | (4, 8): 3.773 - 0.707; (11, 14): 10.971 - 9.925; (1, 5): 4.494 - 3.536 | 1.0059 |

verify_plane.py checks the lower bounds 0.798, 0.643 and 1.005 in whole numbers, with slightly better points y. By our computation in floating point the only local minimum is near (5.1784, 5.7557), with the value 0.44254.

*Where the printed numbers may come from.* The algorithm of the paper (its section 3) decides in four steps whether three discs have a common point. Steps 1 and 2 ask whether every two of them meet and whether the centre of one lies in the other two. Steps 3 and 4 treat the remaining cases. If only steps 1 and 2 are used, the three places get the values 0.2614, 0.2355 and 0.2515 (check_lemmas.py), and these, cut after three digits, are the printed ones. So the coordinates seem to be right, and the numbers seem to come from a test that misses some common points. This is a guess about the numbers only. It does not explain why these three places are printed: also with steps 1 and 2 alone the value is smaller at points next to each of them, so they are not local minima of that function either. The program epscore5.c on the author's page, last modified in June 2010 by its own heading, has all four steps; it was read and not run.

**The other statement of that section is right:** the epsilon radius need not be convex. The same five voters show it: eps(2, 2) <= 3.521 and eps(2, -1) <= 5.221, but eps(2, 0.5) >= 4.415, which is more than the mean 4.371. The two upper bounds follow from pairs of voters: |v - x| - |v - y| + |w - x| - |w - y| <= |v - x| + |w - x| - |v - w| for every y, so v and w cannot both gain more than half of the right side, and among every three voters some pair gives a small enough bound. verify_plane.py checks this. By Theorem 4 the sets {eps <= c} are still connected and without holes, and by Theorem 1 there is no local minimum other than the least value. So a search for the least epsilon, which is what the introduction of that paper wants convexity for, does not need it, if it finds a lower point nearby whenever there is one. A search that tries only a fixed set of directions need not do that: eps is not smooth, and such a search can stop at a point that is not a local minimum.

## 6. What is not settled, and what the programs check

- It is not claimed that nine is the least number of voters for Theorem 3.
- **By verify.py, in whole numbers:** (8), the triangle in Part A, and the list in Part B.
- **By verify_plane.py, in whole numbers:** the bounds of section 5 for the five voters.
- **By check_lemmas.py, in floating point on examples:** (1), (2), (3), and the equivalence in the proof of Lemma 1, for random voters in the plane and in space; Theorem 1 for the finagle radius by descents from different starts; (A), Lemma 2, Lemma 3 (also for the two extreme directions of e), Lemma 4 and Theorem 1 for the epsilon radius of 200 random simple games in the plane, among them majority rule, weighted votes and games without weights; Theorem 4 for the epsilon radius on grids for 60 games; (6) by counting small cubes, and the convexity; the conclusion of Part A at 2000 points of the plane; the first part of (7); f and eps at 0 (about 4.758) and at (0, 0, 4) (about 4.487), by a separate search; and the numbers of section 5.
- **Not tested by a program:** Lemma 4 for the finagle radius, Theorem 4 for the finagle radius, the remark on a continuum of voters, and the step to R^m.
