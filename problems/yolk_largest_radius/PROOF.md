# Proof: how large can the yolk be?

The question is from C. A. Tovey, "The almost surely shrinking yolk", Math. Social Sciences 59 (2010) 74-87, section 6 (author's version of July 2009, p. 17). The value 1/2 for the plane is due to S. L. Feld, B. Grofman and N. Miller, "Centripetal forces in spatial voting: on the size of the yolk", Public Choice 59 (1988) 37-50, Theorem 1. STATEMENT.md quotes both.

## 0. Definitions and results

The voters X = (x_1, ..., x_n) are points of R^m, and repetitions are allowed. A hyperplane is **median** if each of its two closed sides holds at least n/2 voters. The **yolk radius** r(X) is the least radius of a ball that meets every median hyperplane. B is the closed unit ball with centre 0. We write r_max(m, n) for the largest value of r(X) for n voters in B. By scaling and translation, r(X) <= r_max(m, n) R for voters in a ball of radius R.

A **majority** is a set S of voters (of indices) with more than n/2 elements, and K_S is the convex hull of its points. dist(c, K) is the distance from the point c to the compact convex set K.

**Theorem 1.** For even n and every m >= 1 we have r_max(m, n) = 1. The value 1 is attained exactly if n/2 voters are at a point u with |u| = 1 and the other n/2 at -u.

**Theorem 2.** Let n be odd, and let m <= 4 or n <= 5. If the voters lie in a ball of radius R, then r(X) <= R/2. For m >= 2 and odd n >= 3 the number 1/2 is best possible, so r_max(m, n) = 1/2 for m = 2, 3, 4 and odd n >= 3, and for m >= 2 and n = 3, 5. (For m = 2 the bound is Theorem 1 of Feld, Grofman and Miller.)

**Theorem 3.** Let n >= 3 be odd, m = 2 or m = 3, and let the voters lie in B. Then r(X) = 1/2 if and only if there are a unit vector e and k different unit vectors y_1, ..., y_k, where 2 <= k <= m, such that y_i.e = -1/2 for all i, the point -e/2 is in the convex hull of y_1, ..., y_k, and each of the k + 1 caps

  {x in B : x.e <= -1/2}, {x in B : x.(y_i + e) >= 1/2} for i = 1, ..., k

holds at least (n + 1)/2 voters.

**Theorem 4.** For odd n and every m, voters in a ball of radius R have r(X) <= R sqrt((n - 1)/(3n - 1)), which is less than R/sqrt(3).

**Theorem 5 (hyperbolic form).** Let n be odd. For n points of the hyperbolic space H^m (curvature -1) there is a ball that meets every hyperbolic hyperplane with at least n/2 of the points on each closed side, and whose radius is at most artanh sqrt((n - 1)/(3n - 1)) < artanh(1/sqrt(3)) = 0.658..., and at most artanh(1/2) = (1/2) ln 3 = 0.549... if m <= 4 or n <= 5. For m >= 2 and odd n >= 3 the number (1/2) ln 3 cannot be replaced by a smaller one.

**Open here:** the value of r_max(m, n) for m >= 5 and odd n >= 7. By Theorems 2 and 4 it lies between 1/2 and sqrt((n - 1)/(3n - 1)), which is about 0.548 for n = 7, since voters in a plane are also voters in R^m (section 1). Numerical maximisation never gave more than 1/2.

**The idea of the proof.** For the yolk there are two centres, that of the ball B which contains the voters and that of the yolk, and this makes direct estimates hard. The interior of B with the segments as lines is Klein's model of hyperbolic space, and it has maps that take any interior point to 0 and keep B, segments and half spaces. We take the centre of the smallest *hyperbolic* ball that meets all median hyperplanes and move it to 0. Then the two centres are the same, and each single voter gives an inequality. The number (1/2) ln 3 is the radius of the inscribed circle of an ideal triangle. What we need of this model is proved in section 3, so sections 1 to 7 use no hyperbolic geometry.

## 1. The yolk radius as a distance from hulls

**Lemma 0.** Let n be odd. Then r(X) is the minimum over c in R^m of the maximum over all majorities S of dist(c, K_S). It is enough to take the majorities with (n + 1)/2 elements.

*Proof.* For a unit vector u let M(u) be the median of the n numbers x_j.u. The hyperplane x.u = t is median if and only if t = M(u), and M(-u) = -M(u). So the least radius of a ball with centre c that meets all median hyperplanes is the maximum of M(u) - c.u over all unit vectors u, which is >= 0.

If M(u) - c.u = t > 0, then S = {j : x_j.u >= M(u)} is a majority, K_S lies in the half space x.u >= c.u + t, and dist(c, K_S) >= t. Conversely, let dist(c, K_S) = t > 0 for a majority S, and let u be the unit vector from c towards the closest point of K_S. Then x_j.u >= c.u + t for all j in S, so M(u) >= c.u + t. This proves that the two maxima agree. The maximum over S is a continuous function of c that tends to infinity with |c|, so the minimum exists. A smaller majority has a smaller hull, so the smallest majorities are enough. QED

If all voters lie in an affine subspace, the projection of c to it does not increase the distances from the hulls. So the yolk radius is the same in the subspace and in R^m. The intersection of the subspace with a ball of radius R is a ball of radius at most R.

## 2. Even numbers of voters

*Proof of Theorem 1.* A median hyperplane has a voter on each closed side, so it meets the convex hull of X, which lies in B. So the ball B meets all median hyperplanes, and r(X) <= 1. If n/2 voters are at u and n/2 at -u, then all hyperplanes x.u = t with -1 <= t <= 1 are median. A ball that meets those with t = 1 and t = -1 has radius at least 1.

Now let r(X) = 1. For a unit vector u let M(u) be the n/2-th largest of the numbers x_j.u. It is the largest t for which x.u = t is median: more than n/2 voters have x_j.u <= M(u), and for larger t fewer than n/2 voters have x_j.u >= t. By symmetry the median hyperplanes orthogonal to u are those with -M(-u) <= t <= M(u). So the least radius of a ball with centre c that meets all median hyperplanes is the maximum over u of M(u) - c.u. The function M is continuous and M <= 1. Let V be the set of the unit vectors u with M(u) = 1. A voter x in B has x.u >= 1 only if x = u. So u is in V if and only if at least n/2 voters are at the point u, and V has at most two elements. Suppose that 0 is not in the convex hull of V. Then there is a vector v with v.u > 0 for all u in V (any v if V is empty). For c = sv with small s > 0 the maximum of M(u) - c.u is less than 1: near V the second term is negative and M(u) <= 1, and away from V the values of M are at most 1 - h for some h > 0. This contradicts r(X) = 1. So 0 is in the convex hull of V, which means V = {u, -u}. QED

## 3. Maps of the ball

Let int B be the open unit ball of R^m. For x, y in int B put

  delta(x, y) = (1 - x.y) / sqrt((1 - |x|^2)(1 - |y|^2)).

We have delta(x, y) >= 1, because 1 - x.y >= 1 - |x||y| and (1 - |x||y|)^2 - (1 - |x|^2)(1 - |y|^2) = (|x| - |y|)^2. Also delta(0, x) = 1/sqrt(1 - |x|^2) grows with |x|. (In Klein's model of hyperbolic space delta is the hyperbolic cosine of the distance.)

For 0 <= q < 1 write x = (x_1, x_o) with x_1 the first coordinate and x_o the others, and let

  g_q(x) = ( (x_1 + q)/(1 + q x_1), sqrt(1 - q^2) x_o/(1 + q x_1) ).

The denominators are positive on B. For c in int B let g_c be the composition R g_q R^-1, where q = |c| and R is an orthogonal map with R(1, 0, ..., 0) = c/|c| (for c = 0 let g_c be the identity). So g_c(0) = c.

**Lemma 1.** Each g = g_c is a bijection of int B, delta(g(x), g(y)) = delta(x, y), and g takes the convex hull of finitely many points to the convex hull of their images.

*Proof.* It is enough to take g = g_q. Direct multiplication gives

  1 - g(x).g(y) = (1 - q^2)(1 - x.y) / ((1 + q x_1)(1 + q y_1)).   (1)

Indeed (1 + q x_1)(1 + q y_1) - (x_1 + q)(y_1 + q) = (1 - q^2)(1 - x_1 y_1). For y = x we see that g maps int B into itself, and (1) for the pairs (x, y), (x, x) and (y, y) gives the second statement. The same formulas with -q in place of q give the inverse map. For weights w_i >= 0 with sum 1 and points p_i, the point g(sum of w_i p_i) is the mean of the g(p_i) with the weights w_i (1 + q p_i1)/(sum of w_j (1 + q p_j1)), where p_i1 is the first coordinate of p_i; this is read off from the definition. So g maps the hull into the hull of the images. The same holds for the inverse map. QED

**Lemma 2.** Let 0 <= t < 1 and c in int B. The image of the ball {x : |x| <= t} under g_c is contained in a ball of radius t.

*Proof.* Let g = g_q, w = g(x) and |x| <= t. By (1) for the inverse map, 1 - |x|^2 = (1 - q^2)(1 - |w|^2)/(1 - q w_1)^2, so |x| <= t means (1 - q^2)(1 - |w|^2) >= (1 - t^2)(1 - q w_1)^2. With a = q (1 - t^2)/(1 - q^2 t^2) this is the same as

  (1 - q^2 t^2)(w_1 - a)^2 + (1 - q^2)|w_o|^2 <= t^2 (1 - q^2)^2/(1 - q^2 t^2),

as one sees by completing the square. Since 1 - q^2 t^2 >= 1 - q^2, the distance of w from (a, 0) is at most t sqrt((1 - q^2)/(1 - q^2 t^2)) <= t. QED

## 4. Moving the centre to 0

Let n be odd. In this section and the next two all voters lie in int B. This is enough for the bounds in Theorems 2 and 4: by scaling and translation we may take B as the ball that contains the voters, and if the voters lie in B, then the voters (1 - h) x_j lie in int B for 0 < h < 1, their yolk radius is (1 - h) r(X), and h can tend to 0.

**Lemma 3.** There are a point c in int B and a number t with 0 <= t < 1 such that, with g the inverse of g_c,

  the distance of 0 from g(K_S) is at most t for every majority S,   (2)

and if t > 0, there are majorities S_1, ..., S_K with 2 <= K <= m + 1, unit vectors u_1, ..., u_K, and numbers l_i > 0 with sum 1, such that

  l_1 u_1 + ... + l_K u_K = 0,   (3)
  z.u_i >= t for z = g(x_j), whenever the voter j belongs to S_i.   (4)

Moreover r(X) <= t.

*Proof.* Let F(c) be the maximum over all majorities S of the minimum of delta(c, p) over p in K_S. It is a continuous function on int B. All K_S lie in a ball of a radius s < 1, so F(c) >= (1 - s)/sqrt(1 - |c|^2), which tends to infinity as |c| tends to 1. So F has a least value, and we take c where it is attained. Since F(c) >= 1, we can write F(c) = 1/sqrt(1 - t^2) with 0 <= t < 1.

By Lemma 1, g(K_S) is the convex hull of the points g(x_j) with j in S, and F'(y) = max over S of the minimum of delta(y, p) over p in g(K_S) has its least value at y = 0, where it is 1/sqrt(1 - t^2). As delta(0, p) grows with |p|, the minimum for y = 0 is attained at the point p_S of g(K_S) that is nearest to 0, and |p_S| <= t for all S. This is (2).

Let t > 0, and let T be the set of the majorities with |p_S| = t. It is not empty. For S in T put u_S = p_S/t. As p_S is the nearest point to 0 of a convex set, z.u_S >= t for all z in g(K_S), which gives (4). Suppose that 0 is not in the convex hull of the u_S, S in T. Then there is a vector v with v.u_S > 0 for all S in T. The derivative of delta(sv, p_S) with respect to s at s = 0 is -v.p_S/sqrt(1 - t^2) < 0. So for small s > 0 and S in T the minimum of delta(sv, p) over g(K_S) is less than 1/sqrt(1 - t^2), and by continuity this also holds for the other S. So F'(sv) < F'(0), a contradiction. Hence 0 is in the convex hull, and by Carathéodory's theorem it is a combination with positive weights of at most m + 1 of the u_S. These are at least two, because they are unit vectors. This is (3).

By (2) each g(K_S) has a point p_S with |p_S| <= t. Then g_c(p_S) is a point of K_S in the image of the ball {|x| <= t}, and by Lemma 2 this image lies in one ball of radius t. So this ball meets all K_S, and r(X) <= t by Lemma 0. QED

From now on let t > 0 and let S_i, u_i and l_i be as in Lemma 3. For a voter j write z = g(x_j), and let A_z be the set of the i with j in S_i. We have |z| < 1. If A_z is not empty and v is a convex combination of the u_i with i in A_z, then (4) gives t <= z.v <= |z||v|, so

  |v| > t.   (5)

By (3) it follows that no voter belongs to all K sets S_1, ..., S_K. Two majorities S_i and S_i' always have a common voter, so |(u_i + u_i')/2| > t, which is the same as

  u_i.u_i' > 2t^2 - 1.   (6)

For a set A of indices write W_A for the sum of the l_i u_i over i in A.

## 5. Every dimension

*Proof of Theorem 4.* Let n = 2k + 1. By Lemma 3 it is enough to show t^2 <= k/(3k + 1), since (n - 1)/(3n - 1) = k/(3k + 1), and we may assume t > 0. For each voter j take the sum L_j of the l_i over all i with j in S_i. The sum of all L_j is the sum of the l_i |S_i|, which is at least k + 1. So some voter has L = L_j >= (k + 1)/(2k + 1). Let A = A_z for this voter and C the set of the other indices, which has the weight w = 1 - L <= k/(2k + 1). By (5), |W_A| >= tL. By (3), W_C = -W_A, and (6) gives

  t^2 L^2 <= |W_A|^2 = -W_A.W_C = - sum over i in A, i' in C of l_i l_i' u_i.u_i' <= L w (1 - 2t^2).

So t^2 (L + 2w) <= w, and t^2 <= w/(1 + w) <= (k/(2k + 1))/(1 + k/(2k + 1)) = k/(3k + 1). QED

**Two majorities that meet are not enough for 1/2.** Take the four faces of a regular octahedron inscribed in the unit sphere that pairwise have exactly one corner in common. Their planes have distance 1/sqrt(3) > 1/2 from 0, and the four normal vectors add up to 0. So every point c has distance at least 1/sqrt(3) from one of the four faces. The proof of Feld, Grofman and Miller in the plane uses only that any two majorities have a common voter, and by this example that is not sufficient in space. The next section uses voters who belong to three or more majorities.

## 6. The bound 1/2

**Lemma 4.** Let t > 1/2. Then the indices 1, ..., K cannot be divided into three groups X, Y, Z with these properties:

 (a) for every y in Y some voter belongs to S_y and to all S_i with i in X;
 (b) for every z in Z some voter belongs to S_z and to all S_i with i in Y;
 (c) for every x in X some voter belongs to S_x and to all S_i with i in Z;
 (d) if one of the groups is empty, then each of the other two that is not empty has a voter who belongs to all S_i of this group.

*Proof.* Suppose that there is such a division. Let a, b, c be the sums of the l_i over X, Y and Z, so a + b + c = 1. No voter belongs to all K sets, so by (d) at least two of the groups are not empty.

Let X be not empty. By (a) or (d) some voter belongs to all S_i with i in X, so (5) gives |W_X| = rho a with 1/2 < rho <= 1. We write rho^2 = 1/4 + (4/3) p^2 with 0 < p <= 3/4, and p_X for this p. Let y be in Y and put g = W_X.u_y/a. For every s >= 0 the vector (W_X + s u_y)/(a + s) is a convex combination of u_y and the u_i with i in X. By (a) and (5) its length is more than 1/2, so |W_X + s u_y|^2 > (a + s)^2/4, that is,

  (4/3) a^2 p^2 - 2sa (1/4 - g) + (3/4) s^2 > 0.

If 1/4 - g >= p, then we may take s = (4/3) a (1/4 - g) and get (4/3) a^2 (p^2 - (1/4 - g)^2) > 0, a contradiction. So g > 1/4 - p. We multiply by a l_y and add over all y in Y. This gives the first of the inequalities

  W_X.W_Y >= ab (1/4 - p_X), W_Y.W_Z >= bc (1/4 - p_Y), W_Z.W_X >= ca (1/4 - p_Z),

and the other two follow in the same way from (b) and (c). They are strict if both groups are not empty. If a group is empty, both sides of its two inequalities are 0, and we give it any p. At least one of the three is strict, since at least two groups are not empty. By (3),

  0 = |W_X + W_Y + W_Z|^2 > (a + b + c)^2/4 + [(4/3) a^2 p_X^2 - 2ab p_X] + [(4/3) b^2 p_Y^2 - 2bc p_Y] + [(4/3) c^2 p_Z^2 - 2ca p_Z].

For 0 <= p <= 3/4 the least value of (4/3) a^2 p^2 - 2ab p is -(3/4) h(a, b), where h(a, b) = b^2 if b <= a (attained at p = 3b/(4a), or anywhere if a = 0) and h(a, b) = 2ab - a^2 if b >= a (attained at p = 3/4). Hence

  0 > (1/4) [(a + b + c)^2 - 3h(a, b) - 3h(b, c) - 3h(c, a)].   (7)

We show that the bracket is >= 0. It does not change if (a, b, c) is replaced by (b, c, a), so let a be the largest of the three numbers. If c <= b <= a, then h(a, b) + h(b, c) + h(c, a) = b^2 + c^2 + (2ca - c^2) = b^2 + 2ca, and with a = b + s and c = b - q, where s, q >= 0, the bracket is s^2 + 4sq + q^2 >= 0. If b <= c <= a, the sum is b^2 + (2bc - b^2) + (2ca - c^2) = 2bc + 2ca - c^2, and the bracket is (a + b - 2c)^2 >= 0. This contradicts (7). QED

*Proof of the bound in Theorem 2.* If n <= 5, the voters lie in an affine subspace of dimension at most 4, and by the end of section 1 we may pass to it. So let m <= 4. Suppose that t > 1/2 in Lemma 3. Then K <= 5, and by Lemma 4 it is enough to find a division into three groups with (a) to (d). We use the following count.

 (V) If S_i is counted e_i times and e is the sum of the e_i, then some voter has a count of more than e/2. Indeed the counts of all n voters add up to at least e(n + 1)/2 > e n/2.

*Some voter belongs to exactly K - 1 of the sets,* say to all but S_1. Then take X = {2, ..., K}, Y empty and Z = {1}. (a) says nothing, (b) holds because S_1 has a voter, (c) holds because two majorities meet, and (d) holds by the choice of X and because S_1 has a voter.

*K <= 4.* For K = 2 a common voter of the two sets would belong to all K sets, which is excluded. For K = 3 and K = 4, (V) with all e_i = 1 gives a voter in at least K - 1 of the sets, and so in exactly K - 1.

*K = 5, and no voter belongs to exactly four of the sets.* Then every voter belongs to at most three. Let H be the graph with the vertices 1, ..., 5 in which two vertices are joined if the sets S_i of the three other indices i have a common voter. For each i, (V) for the four sets other than S_i gives a voter in three of these four, so i is on an edge of H. If S_i is counted twice and the others once, (V) gives a voter with a count of at least 4. As this voter belongs to at most three sets, they are S_i and two others. So some edge of H does not contain i. Hence H has no isolated vertex, and for every vertex it has an edge that avoids it.

Then there are different vertices a', b', c', d', e' such that a'b', a'c' and d'e' are edges of H. If H is not connected, its components have 3 and 2 vertices, since there is no isolated vertex, and the statement is clear. If H is connected, take a spanning tree. There are three trees with five vertices. In a path v_1 v_2 v_3 v_4 v_5 take a' = v_2 with the edges to v_1 and v_3, and the edge v_4 v_5. In the tree in which f is joined to g, h and i, and i to j, take a' = f with the edges to g and h, and the edge ij. In a star with the centre f, H has an edge d'e' that avoids f; take a' = f with the edges to the other two vertices.

So there are voters who belong to S_c', S_d' and S_e'; to S_b', S_d' and S_e'; and to S_a', S_b' and S_c'. Take X = {d', e'}, Y = {b', c'} and Z = {a'}. (a) holds by the first two voters, (b) by the third, and (c) holds because two majorities meet. No group is empty.

In each case Lemma 4 gives a contradiction. So t <= 1/2, and r(X) <= 1/2 by Lemma 3. QED

*Proof that 1/2 is best possible.* Let m >= 2, and put the voters at the corners of an equilateral triangle inscribed in a great circle of B, with at least one and at most (n - 1)/2 voters at each corner. This is possible for odd n >= 3. Any two corners then hold a majority. Let u_1, u_2, u_3 be the unit normal vectors of the sides in the plane of the triangle, pointing away from 0. Then M(u_i) >= 1/2 and u_1 + u_2 + u_3 = 0. For every c some i has c.u_i <= 0, so M(u_i) - c.u_i >= 1/2. By the proof of Lemma 0, r(X) >= 1/2. QED

## 7. All extremal configurations in dimension 2 and 3

*Proof of Theorem 3, "if".* Put u_0 = -e and u_i = y_i + e. Then |u_i|^2 = 1 + 1 - 1 = 1. Let -e/2 = sum of a_i y_i with a_i >= 0 and sum of a_i = 1. Then the sum of the a_i u_i is -e/2 + e = e/2, so (1/2) u_0 + sum of a_i u_i = 0. Hence for every c one of the vectors u_j has c.u_j <= 0. The conditions on the caps say that M(u_j) >= 1/2 for all j. So r(X) >= 1/2 as before, and r(X) = 1/2 by Theorem 2.

*"Only if".* Let r(X) = 1/2, and let c_0 be the centre of a yolk. Let V be the set of the unit vectors u with M(u) - c_0.u = 1/2. It is compact, since M is continuous. The point 0 is in the convex hull of V: otherwise a small move of c_0 would lower the maximum, as in the proof of Theorem 1. Let u_0, ..., u_k be different elements of V with 0 in their convex hull and with k as small as possible. Then the sum of the l_i u_i is 0 for some l_i > 0, and 1 <= k <= m by Carathéodory's theorem. Since M(u_i) = 1/2 + c_0.u_i,

  sum of l_i M(u_i) = (1/2) sum of l_i.   (8)

Let S_i = {j : x_j.u_i >= M(u_i)}, which is a majority. No voter z belongs to all S_i, because otherwise the sum of the l_i M(u_i) would be at most z.(sum of l_i u_i) = 0. The numbers of elements of S_0, ..., S_k add up to at least (k + 1)(n + 1)/2. For k + 1 = 2, 3, 4 this is more than (k - 1) n, since n + 1 > 0, 3(n + 1)/2 > n and 2n + 2 > 2n. So some voter belongs to at least k of the k + 1 sets, and then to exactly k. If k = 1, the two majorities have a common voter, which is excluded. So k is 2 or 3. Number the sets so that a voter z belongs to S_1, ..., S_k and not to S_0.

For i = 1, ..., k let x_i be a voter that belongs to S_i and S_0. Let p be the point of the convex hull of the x_i closest to 0, and c = z/2 + p. We have p.(x_i - p) >= 0, because p is the closest point to 0 of a convex set that contains x_i. Hence

  |x_i - 2p|^2 = |x_i|^2 - 4 p.(x_i - p) <= |x_i|^2 <= 1.   (9)

So

  M(u_0) <= p.u_0 = c.u_0 - z.u_0/2 <= c.u_0 + 1/2,
  M(u_i) <= (z + x_i).u_i/2 = c.u_i + (x_i - 2p).u_i/2 <= c.u_i + 1/2 for i >= 1,

where the last step uses (9). We multiply by l_i and add. By (8), and since the l_i u_i add up to 0, all these inequalities are equalities. This has the following consequences.

- z.u_0 = -1, so z = -u_0. Put e = z = -u_0.
- (x_i - 2p).u_i = 1 and |x_i - 2p| <= 1, so x_i - 2p = u_i.
- z.u_i = x_i.u_i = M(u_i), because both numbers are >= M(u_i) and their mean is M(u_i).
- p.u_0 = M(u_0). Call this number t.

From 1 = |x_i - 2p|^2 = |x_i|^2 - 4 p.(x_i - p), |x_i| <= 1 and p.(x_i - p) >= 0 we get |x_i| = 1 and p.x_i = |p|^2. So z.u_i = -u_0.(x_i - 2p) = 2t - x_i.u_0 and x_i.u_i = x_i.(x_i - 2p) = 1 - 2|p|^2. These are equal, so x_i.u_0 = 2t - 1 + 2|p|^2 is the same number for all i. As p is a convex combination of the x_i, this number is p.u_0 = t. Hence

  t = 1 - 2|p|^2 and u_i.u_0 = x_i.u_0 - 2 p.u_0 = -t.   (10)

Let L = l_1 + ... + l_k. The sum of the l_i u_i over i >= 1 is -l_0 u_0. The product with u_0 gives Lt = l_0, so t > 0. The product with p, where u_i.p = |p|^2 - 2|p|^2 = -|p|^2, gives L|p|^2 = l_0 t = L t^2. So |p| = t = p.u_0, and since u_0 is a unit vector, p = t u_0. Now (10) gives t = 1 - 2t^2, which means (2t - 1)(t + 1) = 0, so t = 1/2.

So p = -e/2, x_i.e = -1/2 and u_i = x_i + e. Put y_i = x_i. These are different, because the u_i are, and -e/2 = p is in their convex hull. Finally M(u_0) = t = 1/2 and M(u_i) = z.u_i = e.(x_i + e) = 1/2. This says that the k + 1 caps hold majorities. QED

**Corollary (plane).** Let n >= 3 be odd and let the voters lie in the unit disc. Then r(X) = 1/2 if and only if there is an equilateral triangle inscribed in the unit circle such that each of the three closed segments that its sides cut off from the disc holds at least (n + 1)/2 voters. In this case at least (n + 3)/2 voters are at the corners of the triangle.

*Proof.* For m = 2 we have k = 2, and y_1 and y_2 are the two points of the unit circle at 120 degrees from e. The three caps are the three segments. Two of them have only a corner of the triangle in common. Let v voters be at the corners and w elsewhere in the segments. Each corner is in two segments, so 2v + w >= 3(n + 1)/2, and v + w <= n. Hence v >= (n + 3)/2. QED

**Comparison with 1988.** Feld, Grofman and Miller write (p. 42-43) that in the plane the value 1/2 is reached "only if there are just three ideal points forming an equilateral triangle, or all ideal points are 'piled on top of each other' at just three locations (with fewer than half of the ideal points at any one location) likewise forming an equilateral triangle". This is right for n = 3, where the corollary puts all three voters at the corners. For every odd n >= 5 it is not right. For n = 5 put one voter at the corner A, one at B, two at C, and the fifth anywhere in the closed segment beyond the side AB. The three segments hold A, B and the fifth voter; B and the two at C; A and the two at C. So r(X) = 1/2, and the voters are at four places. For odd n >= 7 put n - 1 voters at the corners, with at most (n - 3)/2 at each, which is possible since 3(n - 3)/2 >= n - 1. Then any two corners hold at least (n + 1)/2 voters, and the last voter can be anywhere in the disc.

**Examples in space.** Let (n - 1)/2 voters be at a unit vector e and the other (n + 1)/2 on the circle of the unit vectors y with y.e = -1/2, so that -e/2 is in their convex hull. By Carathéodory's theorem in the plane of the circle, -e/2 is in the convex hull of two or three of them; call these y_i. The first cap holds the (n + 1)/2 voters on the circle. The cap of y_i holds e and y_i, since e.(y_i + e) = y_i.(y_i + e) = 1/2. So r(X) = 1/2. The voters can be at (n + 3)/2 different places, and there need not be an equilateral triangle among them.

**Tovey's second question, for odd samples.** He also asks for which probability distribution mu on the unit ball the expected yolk radius of a sample of n voters is largest as n tends to infinity. For m = 2 and m = 3 and odd n every sample has yolk radius at most 1/2 by Theorem 2. If mu has mass 1/3 at each corner of an equilateral triangle inscribed in a great circle, then with probability tending to 1 each corner gets at least one and fewer than n/2 voters, and then the radius is 1/2. (Tovey gives this example in his section 4.) So along odd n the largest limit is 1/2. For even n nothing is claimed.

## 8. The hyperbolic form

*Proof of Theorem 5.* We use Klein's model: the points of H^m are the points of int B, the distance of x and y is arcosh delta(x, y), and the hyperplanes and half spaces are the intersections of int B with those of R^m (J. G. Ratcliffe, Foundations of Hyperbolic Manifolds, section 6.1; cited from its use in G. Louvet and D. Paindaveine, arXiv:2612.28949v1, p. S.22, where the model is described; the book was not opened). So arcosh delta(0, x) = artanh |x|, the maps g_c are isometries by Lemma 1, and every isometry preserves the property that at least n/2 of the points are on each closed side of a hyperplane.

*Hulls and median hyperplanes.* Suppose that the hyperbolic ball with centre c and radius artanh t meets K_S for every majority S of the given points. Let g be the inverse of g_c. The ball is mapped by g to {x : |x| <= t}, so this Euclidean ball meets all hulls g(K_S). By the proof of Lemma 0 for the points g(x_j) and the centre 0, every median hyperplane of these points has a distance of at most t from 0 and meets {x : |x| <= t}. Hence the hyperbolic ball about c meets all median hyperplanes of the x_j.

*The bounds.* Lemma 3 gives a ball of radius artanh t that meets all K_S, and the proofs of Theorems 4 and 2 give the bounds for t, the second one for m <= 4. Let n <= 5 and m > 4. We move one of the points to 0 by an isometry. Then all points lie in a linear subspace E of dimension at most 4. Lemma 3 and the proof of Theorem 2 in E give a centre c in E and t <= 1/2. The ball of H^m with the same centre and radius contains the ball in E, so it meets all K_S.

*The number (1/2) ln 3.* Let y_1, y_2, y_3 be the corners of an equilateral triangle inscribed in a great circle of B, let 0 < s < 1, and put at least one and at most (n - 1)/2 points at each s y_i. Let v_1, v_2, v_3 be the unit normal vectors of the sides in the plane of the triangle, pointing away from 0. The hyperplanes x.v_i = s/2 contain two of the three places, with at least (n + 1)/2 points, and all other points lie on the side x.v_i < s/2. So they are median. Let a ball with centre c and radius R' meet all three. Since v_1 + v_2 + v_3 = 0, some i has c.v_i <= 0. We claim that every x in int B with x.v_i = b = s/2 has delta(c, x) >= 1/sqrt(1 - b^2). Let c' and x' be the parts of c and x orthogonal to v_i. Then 1 - c.x = 1 - b (c.v_i) - c'.x' >= 1 - |c'||x'|, and 1 - |c|^2 <= 1 - |c'|^2, and 1 - |x|^2 = 1 - b^2 - |x'|^2 <= (1 - b^2)(1 - |x'|^2). With (1 - |c'||x'|)^2 >= (1 - |c'|^2)(1 - |x'|^2) from section 3 the claim follows. So R' >= artanh(s/2), and this tends to artanh(1/2) as s tends to 1. QED

## 9. What is open, and what the programs check

**m >= 5 and odd n >= 7.** For six majorities there are families in which no division as in Lemma 4 exists; a program found some for abstract weights on the sets of indices. For these the numerical maximisation of t again gave 1/2. Neither is in this folder, and they prove nothing. The following finite statement would give 1/2 for every m.

*Remark.* Suppose that for the majorities S_i and weights l_i of Lemma 3 there are voters z with weights w_z >= 0 of sum 1, and for each of them a probability distribution nu_z on the indices in A_z, such that the sum over z of w_z nu_z(i) nu_z(i') is at least (3/4) l_i l_i' for all i, i'. Then t < 1/2. Indeed by (5), t^2 is less than the sum over z of w_z |sum over i of nu_z(i) u_i|^2, which is the sum over i, i' of G(i, i') u_i.u_i' with G(i, i') the sum over z above. Write G(i, i') = (3/4) l_i l_i' + D(i, i') with D >= 0. The numbers D(i, i') add up to 1 - 3/4 = 1/4. The first part contributes 0 by (3), and the second at most 1/4.

**The programs.**

- **verify.py, in exact arithmetic:** for the configurations in result.json, with 3, 5, 7 and 9 voters in a plane and in space, the yolk radius is exactly half the radius of a ball that contains them. This includes five voters at four places in a plane.
- **check_lemmas.py, in floating point on examples unless something else is said:** Lemma 0 at random centres for m <= 4; the interval of median hyperplanes for even n; both bounds in Theorem 1; (1), the statement on hulls and the inverse map in Lemma 1; Lemma 2; Lemma 3 with (2) to (6) for random voters in dimension 2 to 6, where c is found by a search, with r(X) <= t and the bounds of Theorems 2 and 4; the octahedron; the inequality g > 1/4 - p in the proof of Lemma 4, the least value h, and the bracket in (7); in whole numbers, for every graph H with five vertices, the statement on the edges a'b', a'c' and d'e', and for random families of up to five majorities that a division with (a) to (d) exists if no voter belongs to all of them; Theorem 3 in the plane, in both directions, for voters at a finite set of places, and the examples in space; the bound R' >= artanh(s/2) in section 8 at random centres.
- **Not tested by a program:** the "only if" part of Theorem 3 in space, the equality case of Theorem 1, and the remark above.
