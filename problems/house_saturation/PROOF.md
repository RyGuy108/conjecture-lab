# The saturation number of the house graph: proof

Status of this text: written by the account that did the work, read line by line by one other agent of the same model family and then by account D on another model (`claude-fable-5-2`, 2026-12-25; Review in RESULT.md), no error found; not read by a person. Section 8
says which steps a program has tested and which it has not.

## 1. Statements

All graphs are finite and simple. The **house** is the 5-cycle with one chord: 5 vertices, 6 edges,
made of a triangle and a 4-cycle that share an edge. A graph G is **house-saturated** if it has no
subgraph (induced or not) isomorphic to the house, but G + uv has one for every non-edge uv. G need
not be connected. sat(n, house) is the least number of edges of a house-saturated graph on n vertices.

**Theorem A.** Let G be a house-saturated graph on n >= 5 vertices. Then e(G) >= 3(n-1)/2, unless G is
the 5-cycle (n = 5, e = 5) or K_4 with one leaf attached to each vertex (n = 8, e = 10). Hence
sat(5, house) = 5, sat(8, house) = 10, and sat(n, house) = ceil(3(n-1)/2) for every other n >= 5.

**Types.** "A triangle at v" means two further vertices of degree 2, adjacent to each other and to v.
- *T(i,j,k)*, i, j, k >= 0: a triangle with i, j, k further triangles at its three vertices. These are exactly
  the connected graphs of diameter at most 3 in which every block is a triangle. n = 3 + 2(i+j+k).
- *K(i)*, i >= 0: K_4 with one leaf at each of three vertices and i triangles at the fourth. n = 7 + 2i.
- *B(i)*, i >= 0: two non-adjacent vertices w, y with three common neighbours h, c, c', a path w x1 x2 y,
  and i triangles at h. n = 7 + 2i.
- *F*: seven vertices u, a, b, v1, v2, v3, v4 and nine edges ua, ub, av1, av4, bv2, bv3, v1v2, v2v3, v3v4.

**Theorem B.** Let n >= 7 be odd. The house-saturated graphs on n vertices with exactly 3(n-1)/2 edges are the
graphs of types T, K and B on n vertices, and for n = 7 also F. Their number up to isomorphism is 5 for n = 7 and
p + 2 for n >= 9, where p is the number of partitions of (n-3)/2 into at most three parts.

Nothing is claimed about the extremal graphs for even n.

## 2. Preliminaries

**2.1 When a new edge makes a house.** Let G have no house and let uv be a non-edge. G + uv has a house if and only
if (P) or (Q) holds:
- (P) G has a path u x y z v with four edges, and at least one of the pairs uy, uz, xz, xv, yv is an edge;
- (Q) u and v have a common neighbour t, and G has a path u p q v with three edges that avoids t.

*Proof.* The six edges of a house are the five edges of a 5-cycle and one chord. If uv is an edge of the 5-cycle (it
can be one of the two outer edges of the triangle, one of the two sides of the 4-cycle, or the floor), the rest of
the cycle is a path u x y z v, and the chord is a pair of cycle vertices that are not consecutive: one of the five pairs in (P).
Every chord of a 5-cycle gives a house, so (P) is also enough. If uv is the chord, the 5-cycle splits
into a path u t v and a path u p q v: this is (Q). []

In (P) the five pairs are called the chords of the path.

**2.2 Distance.** Let G be house-saturated, n >= 5. Then G is connected, two vertices are at distance at most 3, and
if uv is at distance 3 then there is a path u s t v one of whose three edges lies in a triangle.
*Proof.* If u, v were in different components, uv would be a bridge of G + uv, but every edge of a house lies in a cycle; so G is connected.
Let uv be at distance at least 3. Then (Q) fails, so (P) holds. The chords uz and xv would give distance 2.
With xz the path u x z v has its edge xz in the triangle x y z; with uy the path u y z v has its edge uy in the triangle u x y;
with yv the path u x y v has its edge yv in the triangle y z v. In each case the distance is 3. []

We use 2.2 in this form: **if uv is a non-edge without a common neighbour, and no edge of any path u s t v lies in a
triangle (in particular if there is no such path), we have a contradiction.** An edge at a vertex of degree 2 whose two
neighbours are not adjacent lies in no triangle.

**2.3 House lemma (H).** If p q r s is a 4-cycle and a fifth vertex is adjacent to two consecutive vertices of it, G has a house. []

**2.4 The count.** Fix a vertex u and let V_1, V_2, V_3 be the sets of vertices at distance 1, 2, 3 from u. By 2.2 these and u are
all vertices. For x in V_i an *upper neighbour* is a neighbour in V_(i-1); the neighbours in V_3 of a vertex of V_2 are its *children*.
For x != u let up(x) be the number of its upper neighbours, lev(x) the number of its neighbours in its own layer, and

  S(x) = up(x) + lev(x)/2 - 3/2.

Every edge joins consecutive layers or lies in one layer, so the sum of up(x) + lev(x)/2 over x != u is e(G), and

  **Sum := sum over x != u of S(x) = e(G) - 3(n-1)/2.**

Values: in V_1, S = (lev - 1)/2. In V_2 with up = 1, S = (lev - 1)/2. For x in V_3 write k(x) = up(x) and t(x) = lev(x); then S(x) = k - 3/2 + t/2.
Let **W** be the set of x in V_2 with up(x) = 1 and lev(x) = 0. They have S = -1/2, and all other vertices of V_2 have S >= 0.
All values S are multiples of 1/2.

**2.5 Minimum degree.** Let d be the minimum degree of G (d >= 1, since G is connected). If d >= 3 then e(G) >= 3n/2 > 3(n-1)/2,
which gives Theorem A, and equality in Theorem B is impossible. So d is 1 or 2. We always choose u of degree d and distinguish:

- **Case 1** (Section 3): d = 1.
- **Case 2** (Section 4): d = 2 and some vertex of degree 2 lies in a triangle; u is such a vertex.
- **Case 3** (Sections 5, 6): d = 2 and no vertex of degree 2 lies in a triangle; u is any vertex of degree 2.

Every section first shows Sum >= 0 up to the exceptions of Theorem A, then finds all graphs with Sum = 0; for odd n these are the
graphs of Theorem B. (Parity is not used: the lists of graphs with Sum = 0 are complete, and Sum = 0 forces n odd.)

## 3. Case 1: minimum degree 1

u is a leaf with neighbour a. V_1 = {a}, S(a) = -1/2, V_2 = N(a) - u, and every vertex of V_2 has up = 1.

**3.1** *Two leaves have different neighbours, these are adjacent, and G has at most four leaves.*
Let u, u' be leaves with neighbours a, a'. If uu' were an edge, G would be K_2. If a = a', then (P) and (Q) both need a path from u to u'
with at least three edges, which would use a twice. So a != a', (Q) fails, and (P) gives a path u a y a' u' with a chord; no chord is at a leaf, so aa'
is an edge. Five leaves would give five pairwise adjacent vertices, which contain a house. []

**3.2** *(i) For every w in V_2 there is a 4-cycle a y z w with y in V_2, z in V_2 or V_3. (ii) For every x in V_3, either (alpha) some upper neighbour z of x
has a neighbour in V_2, or (beta) x has an upper neighbour z and a neighbour x' in V_3 that are adjacent.*
(i) uw is a non-edge. (Q) is impossible, since a path from u must start with a. (P) gives a path u a y z w.
(ii) (Q) is impossible. (P) gives a path u a y z x with a chord, which is az or yx (u is a leaf and x is not adjacent to a). If az is an edge then z is in V_2 and
y in V_2 is adjacent to it: alpha. If yx is an edge, then y in V_2 is an upper neighbour of x adjacent to z, and z is adjacent to x: z is in V_2, which gives alpha, or in V_3, which gives beta. []

**3.3** *Every component of G[V_2] is K_1, K_2 or K_3, and if {z, z'} is a component K_2 then z and z' have a common child.*
A path p q r s in G[V_2] gives the 5-cycle a p q r s with the chord aq, a house. A connected graph without a path on four vertices is a triangle or a star
(K_1 and K_2 included). Let r be the centre of a star with at least two leaves. Take the 4-cycle a y z r of 3.2(i). If z is in V_2, it is a leaf of the star, and its only neighbour in V_2 is r,
so y = r, impossible. So z is in V_3. Some leaf l of the star is not y; l is adjacent to a and r, consecutive on the 4-cycle, and l is not on it: a house by (H).
Now let {z, z'} be a component K_2. The 4-cycle a y c z of 3.2(i) has c not in V_2 (otherwise c = z' and y = z). If y != z', then z' is adjacent to a and z: a house by (H). So y = z' and c is a common child. []

**3.4** *No component of G[V_2] is K_1; that is, W is empty.*
Let w be such a component, with 4-cycle a y c w from 3.2(i); c is in V_3 since w has no neighbour in V_2. Use 3.2(ii) for c.
alpha: c has an upper neighbour z with a neighbour z' in V_2. Then z != w and z' != w. The 4-cycle a z c w and z', adjacent to a and z, give a house.
beta: c has an upper neighbour z and a neighbour c' in V_3 adjacent to z. Since c has the two upper neighbours y and w, there is one, w', different from z. The 4-cycle a z c w' and c', adjacent to z and c, give a house. []

So the vertices of V_2 have total S = 3/2 for every component K_3 and 0 for every component K_2.

**3.5** *Let K be a component of G[V_3] and s(K) the sum of S over K. Then s(K) = sum over K of (k(x) - 1/2) - 1 + cyc(K), where cyc(K) = e(K) - |K| + 1.
So s(K) = -1/2 if K is a single vertex with k = 1 (a leaf of G), and s(K) >= 0 otherwise; and s(K) >= 1/2 if some k(x) >= 2.*
The formula is the definition. If |K| >= 2, s(K) >= |K|/2 - 1 >= 0; if some k(x) >= 2, s(K) >= 3/2 + (|K|-1)/2 - 1 >= 1/2. []

**3.6** *Every leaf in V_3 hangs on a vertex of a component K_3 of G[V_2], all of them on the same component, at most one on each vertex.*
Let x be a leaf in V_3 with neighbour z in V_2. Suppose {z, z'} is a component K_2 and c is the common child from 3.3. Apply 3.3 and 3.4 with x in the place of u and z in the place of a: every component of G[N(z) - x] is K_2 or K_3.
But a, z', c are in N(z) - x, z' is adjacent to a and to c, and a is not adjacent to c. Contradiction. The rest is 3.1. []

**3.7 Sum >= 0 unless G is K_4 with four leaves.** Let l <= 3 be the number of leaves in V_3. V_2 is not empty, since n > 2.
- l = 0: all s(K) >= 0. If there is a component K_3, Sum >= -1/2 + 3/2. If not, there is a component K_2; its common child lies in some K with s(K) >= 1/2 by 3.5, so Sum >= 0.
- l = 1 or 2: Sum >= -1/2 - l/2 + 3/2 >= 0.
- l = 3: the component K_3 is {z1, z2, z3}, each with a leaf. Sum = -1/2 - 3/2 + 3/2 + (rest), where the rest is the contribution of the other components of G[V_2] and of the K that are not leaves; it is >= 0. If there is another component of G[V_2], the rest
  is >= 1/2 (K_3: 3/2; K_2: its common child). If V_2 = {z1, z2, z3} and the rest is 0, every other K has s(K) = 0, so K is an edge xx' with k(x) = k(x') = 1 (|K| = 1 gives -1/2 or at least 1/2; |K| >= 3 gives at least 1/2). Let z_i, z_j be the upper neighbours of x, x'. If i != j, the 4-cycle x z_i z_j x' and a, adjacent to z_i and z_j,
  give a house. If i = j, then from the leaf at z_i, {x, x'} is a component K_2 of G[N(z_i) - leaf] (x and x' have degree 2), so by 3.3 x and x' have a common neighbour other than z_i, impossible. So there is no other K: G is K_4 with four leaves, n = 8, Sum = -1/2. []

**3.8 Sum = 0 gives type K.** Let m_3 be the number of components K_3 of G[V_2]. Leaves in V_3 need m_3 >= 1.
- m_3 >= 2: Sum >= -1/2 + 3 - 3/2 > 0.
- m_3 = 0: then l = 0, the s(K) add up to 1/2, and the common child of every component K_2 lies in the one K with s(K) = 1/2. By 3.5, sum (k - 1/2) + cyc = 3/2 on this K, which contains some c with k(c) >= 2, so K = {c} and k(c) = 2. Hence V_2 = {z, z'} and N(c) = {z, z'}. Consider the non-edge ac.
  (Q), avoiding z (or z', by symmetry): a path a p z' c with p in N(a) and N(z'), p != z: p would be in V_2, no. (P): a path a x r q c with q in {z, z'}, say q = z. Then x is in N(a) - {z, u}, since u is a leaf, so x = z', and r is adjacent to z and z', r != a, c: r is in V_3 with k(r) >= 2, but c is the only such vertex. Contradiction.
- m_3 = 1: the K_3 is {z1, z2, z3} and Sum = 1 - l/2 + (rest), so l = 2 and the rest is 0, or l = 3 and the rest is 1/2.
  *l = 2, rest 0.* No component K_2 (its common child would give 1/2). So V_2 = {z1, z2, z3}, say with leaves at z1, z2, and as in 3.7 every other K is an edge xx' with both upper neighbours equal to one z_i, and z_i carries no leaf. So these are triangles at z3, and G has type K.
  *l = 3, rest 1/2.* If there is a component {z, z'} = K_2, its common child c has {c} as component of G[V_3], N(c) = {z, z'} and s = 1/2, and every other K that is not a leaf has s = 0, so c is the only vertex of V_3 with k >= 2. The non-edge ac fails as in the case m_3 = 0: in (Q) p is in V_2 and adjacent to z', so p = z; in (P) with q = z, x is in V_2 - z, r is adjacent to x and z; r in V_2 means r = z' and then x = z;
  so r is in V_3 with k(r) >= 2, r != c, no. So V_2 = {z1, z2, z3}, and exactly one K that is not a leaf has s(K) = 1/2. Let x in K have upper neighbour z_i. From the leaf at z_i, the components of G[N(z_i) - leaf] are K_2 or K_3, and a, z_j, z_k form a K_3 there; so x is not adjacent to z_j or z_k, and k(x) = 1. So 1/2 = |K|/2 - 1 + cyc(K), and |K| = 3 with K a path (|K| = 1 with k = 1 is a leaf).
  Adjacent vertices of K have the same upper neighbour (else a house, as in 3.7), so all three have the same z_i, and K is a component of G[N(z_i) - leaf] that is a path on three vertices, against 3.3 and 3.4. Contradiction. []

## 4. Case 2: minimum degree 2, u has degree 2 and lies in a triangle u a b

V_1 = {a, b}, S(a) = S(b) = 0. Let A, B, M be the sets of vertices of V_2 adjacent to a only, to b only, to both.
There are no leaves, so x in V_3 has k(x) + t(x) >= 2. Call x in V_3 **big** if k(x) >= 2 and **small** if k(x) = 1; a small x has t(x) >= 1.

**4.1** *There is no edge between y in B or M and w in A or M.* Otherwise y != w, the 4-cycle a w y b and u, adjacent to a and b, give a house. []
So a vertex of M has no neighbour in V_2 and has S = 1/2, every edge of G[V_2] has both ends in A or both in B, and W has no vertex in M (its vertices have up = 1).

**4.2** *Every w in W has a big child.* Say w is in A. The non-edge wb has the common neighbour a only (the other neighbours of w are in V_3).
(Q) gives a path w c q b avoiding a. Then c is a child of w, q is in V_2 (adjacent to b and to c), q != w: c is big.
(P) gives a path w x y z b with a chord. If x = a: y is in N(a) - {w, b} and z in N(b) - {a, w}, y adjacent to z; y = u or z = u is impossible (N(u) = {a, b}), so y is in A or M and z is in B or M, against 4.1. So x = c is a child of w. If y is in V_2, then y != w and c is big. Otherwise y is in V_3 and z, adjacent to y and b, is in V_2, z != w. The chord is one of
wy, wz, cz, cb, yb. Here wz is no edge since w is in W, and cb, yb are none since c, y are in V_3. With cz, c is big. With wy, y is a child of w and of z, so y is big. []

**4.3** *If M is empty, every w in W has a child that has another upper neighbour on the same side as w (both in A or both in B).* Say w is in A. The non-edge uw has the only common neighbour a. (Q) gives a path u b q w with q in N(b) and N(w); N(w) consists of a and children, none adjacent to b except a, which is excluded. So (P) gives a path u x y z w with a chord, x in {a, b}.
If z = a then x = b and y is in N(a) and N(b), y != u, so y is in M: no. So z is a child of w, y is adjacent to x and to z, so y is in V_2, and y != w. If x = a, y is in A as wanted (M is empty). If x = b, y is in B, and no chord exists: uy, uz (N(u) = {a,b}), bz (z in V_3), bw (w in A), yw (w in W). []

**4.4 Counting.** For a big c let k_W(c) and k_o(c) be the numbers of its upper neighbours in W and not in W, and e(c) = 2k_o(c) + k_W(c) + t(c) - 3. Then 2S(c) = 2k_o + 2k_W + t - 3 = k_W(c) + e(c). Since k_o + k_W >= 2, e(c) >= 0 except when k_o = 0, k_W = 2, t = 0, where e(c) = -1. Call such c **of type P**: it has degree 2 and both its neighbours are in W. Let m be the number of vertices of type P.
For w in W let beta(w) be the number of its big children; beta(w) >= 1 by 4.2. The sum of k_W(c) over big c is the sum of beta(w) over W. So

  2 Sum = R + E' + (sum over W of (beta(w) - 1)) - m,  where
  R = |M| + (sum over V_2 - W - M of (lev - 1)) + (sum over small x of (t(x) - 1)) >= 0, and E' = sum of e(c) over big c not of type P, E' >= 0.

Two vertices c, c' of type P have a common neighbour: otherwise (c, c' are not adjacent) a path c s t c' would need an edge between two vertices of W, so the distance is at least 4. Let W_P be the set of vertices of W with a child of type P. View the type P vertices as edges of a multigraph on W_P; its edges meet pairwise, so without multiplicities
it is a star with r >= 1 edges or a triangle. Hence |W_P| <= m + 1, with equality only for a star without repeated edges. Moreover the sum over W of (beta(w) - 1) equals (2m - |W_P|) + I, where I >= 0 counts the big children not of type P of the vertices of W_P, plus beta(w) - 1 over W - W_P. So

  **2 Sum = R + E' + I + (m - |W_P|) >= -1.**  (1)

**4.5** *Let c1, c2 be of type P with N(c1) = {w1, y}, N(c2) = {w2, y}, w1 != w2. Then w1 has a big child not of type P (and so has w2).*
Suppose all big children of w1 have type P. w1 c2 is a non-edge without common neighbour (N(c2) = {w2, y} lies in V_2, and w1 has no neighbour in V_2). Take a path w1 p q c2. Then q is w2 or y. The edge q c2 is in no triangle, as w2, y are not adjacent. If p is in V_1, no triangle contains w1 p or p q: the neighbours of a vertex of W are its one neighbour in V_1 and its children, and no child is adjacent to p; w1 and q are both in W.
If p is in V_3, it is a common child of w1 and q, so big, so of type P, of degree 2 with the non-adjacent neighbours w1, q: no triangle. Contradiction to 2.2. []

**4.6** *Let M be empty, c of type P with N(c) = {w, y}. Then w or y has a big child other than c.*
Suppose not. By 4.3 for w, the child with a second upper neighbour is c, and y is on the side of w, say both in A. Consider the non-edge ac; the common neighbours are w and y. (Q), avoiding w: a path a p y c with p in N(a) and N(y); N(y) consists of a and children, none adjacent to a. No. The same with w and y exchanged. (P): a path a x m' z c with z in {w, y}; m' is in N(z) - {a, c}, so a child of z, and x is adjacent to a and m', so x is in V_2 (u is adjacent to no child), x != z. So m' is a big child of z other than c. Contradiction. []

**4.7 Sum >= 0.** Otherwise (1) gives R = E' = I = 0 and |W_P| = m + 1: a star without repeated edges. If r >= 2, 4.5 gives I > 0. So m = 1, and its vertex c has N(c) = {w, y} with no other big child at w or y (I = 0); M is empty as R = 0. This contradicts 4.6. []

**4.8 Sum = 0.** By (1), either (i) |W_P| = m and R = E' = I = 0, or (ii) |W_P| = m + 1 and R + E' + I = 1.

*(ii) is impossible.* The multigraph is a star without repeated edges. If r >= 2, each of its r leaves has a big child not of type P by 4.5, so I >= 2. So m = 1; let N(c) = {w, y}.
(As m = 1, any other big child is not of type P.) *First, suppose w and y have no other big child.* By 4.6 M is not empty, so |M| = R = 1, E' = I = 0. Let M = {m0} and consider the non-edge u m0, common neighbours a, b. (Q), avoiding a: a path u b q m0; q is in N(b) and N(m0), not u, a; but N(m0) is {a, b} and children: no. The same avoiding b. (P): a path u s q t m0 with s in {a, b}. If t is in {a, b}, then q is a common neighbour of a and b other than u, m0: no. So t is a child of m0, and q is adjacent to s and t, so q is in V_2, q != m0.
So t is big with k_o(t) >= 1 and e(t) = 0 (E' = 0; t is not of type P), so k_o = k_W = 1, t(t) = 0 and N(t) = {m0, q}. The 4-cycle s m0 t q and the other vertex s' of {a, b}, adjacent to s and m0, give a house. Contradiction.
*So one of w, y, say w, has a big child d not of type P.* Then I = 1, so d is the only one, y has no big child but c, and R = E' = 0, M is empty. By 4.3 for y, w is on the side of y, say both in A. Consider the non-edge ac. As in 4.6, (Q) fails, and (P) gives a path a x d w c, where d is the big child of w other than c, and x in A is another upper neighbour of d, x != w. Also x != y, as d is no child of y. So xc is a non-edge.
c and x have no common neighbour (w, y are in W). Paths c s t x: s = w or y; t is a, or a common child of s and x, which is a big child of s other than c, so s = w and t = d. In c w a x, c y a x and c w d x: the edges cw, cy are in no triangle (N(c) is independent). wa, ya are in none (w, y in W). For ax: a common neighbour of a and x is not b (M is empty), so it is a neighbour x2 of x in V_2, and the 4-cycle a x d w with x2, adjacent to a and x, gives a house (x2 != w, as w is in W). So ax is in no triangle.
wd or dx in a triangle with apex r: the 4-cycle a w d x with r gives a house (r != a, as a is not adjacent to d; r is not x or w, as w is not adjacent to x). So no edge is in a triangle, against 2.2.

*(i).* Now R = E' = I = 0. So M is empty; every vertex of V_2 - W has exactly one neighbour in V_2, so by 4.1 V_2 - W splits into adjacent pairs, each pair on one side; small vertices have t = 1; a big c not of type P has e(c) = 0; vertices of W_P have big children of type P only; every w in W - W_P has exactly one big child, not of type P. If two type P vertices had different neighbourhoods, these share a vertex, and 4.5 would contradict I = 0. So m = |W_P| is 0 or 2, and if it is 2 there are c, c' with N(c) = N(c') = {w, y} and W_P = {w, y}.

*(i.1) W = W_P.* Suppose w1 is in W - W_P, and c is its only big child. By 4.3 c has another upper neighbour on the side of w1, say A. As e(c) = 0 there are three possibilities for (k_o, k_W, t)(c).
 - (1,1,0): N(c) = {z, w1}, z in A - W. z has a neighbour z' in V_2, on the same side. The 4-cycle a z c w1 and z', adjacent to a and z, give a house.
 - (0,3,0): N(c) = {w1, w2, w3} in W. Each w_j has the big child c not of type P, so w_j is not in W_P and c is its only big child. By 4.3 each w_j has a second one of the three on its side, so all are in A. The non-edge ac: (Q): a path a p w_j c, p in N(w_j) and N(a): none, as N(w_j) is a and children. (P): a path a x r w_j c: r is a child of w_j, r != c, and x, adjacent to a and r, is in V_2, x != w_j: r is a second big child of w_j. No.
 - (0,2,1): N(c) = {w1, w2, x} with x in V_3; as before w1, w2 are in A and c is their only big child. x is not adjacent to w1 or w2: otherwise the 4-cycle a w1 c w2 and x give a house. Consider the non-edge w1 w2; its common neighbours are a and c only (a common child is big). (Q): a path w1 s t w2 with s, t in {a, c} or small children of w1, w2; a is adjacent to no child, a and c are not adjacent, and c is adjacent to no child of w1 or w2 (its only neighbour in V_3 is x). So s = x1 and t = x2 are small, x1 adjacent to x2.
   (P): a path w1 s r t w2, r a common neighbour of s and t other than w1, w2. {s, t} = {a, c}: no such r. s = a, t small: N(t) is w2 and one vertex of V_3, not adjacent to a: no. s = c, t small: r = x, but t(x) = 1 is used up by c (x small has t = 1; x big with e = 0 has t <= 1), so x is not adjacent to t: no. s, t both small: r is in V_3 with t(r) >= 2: no. (The same with s and t exchanged.)
   So there are x1, x2 with N(x1) = {w1, x2}, N(x2) = {w2, x1}. Now x1 x is a non-edge without common neighbour (w1 is not adjacent to x; x2 is adjacent only to w2 and x1). The only path x1 s t x is x1 w1 c x: s = x2 would need t = w2 adjacent to x; s = w1 needs a child of w1 adjacent to x or a adjacent to x, and x has only c as neighbour in V_3. The edges: x1 has degree 2 with non-adjacent neighbours; w1 and c have no common neighbour (N(c) = {w1, w2, x}); c and x have none (w1, w2 are not adjacent to x). Against 2.2.

*(i.2) W is empty: type T.* A big c would have k_W = 0 and e(c) = 2k_o + t - 3 >= 1. So all x in V_3 are small with t = 1: G[V_3] consists of disjoint edges xx', N(x) = {z, x'}, N(x') = {z', x}. We show z = z'. Suppose z != z'. If z and z' are adjacent they are on one side, say A, and the 4-cycle x z z' x' and a give a house. Suppose they are not, let z be in A, and let y be the neighbour of z in V_2; y is in A, y != z'. N(y) is a, z and small children. The non-edge xy has the only common neighbour z.
(Q): a path x x' t y avoiding z: t = z', not adjacent to y. No. (P): a path x s r t y with a chord. If s = x', then r = z', and t is adjacent to z' and y: t = z is not adjacent to z', a child is not possible (small), so t = a, and the path x x' z' a y has none of the chords x z', x a, x' a, x' y, z' y. If s = z, then r is a or a small child of z other than x, and t, in N(y) - {z, x}, is a or a small child of y. r and t are adjacent, so both are small children, and the 4-cycle z r t y with a gives a house. No.
So z = z' always. Then G is built from the triangle u a b, triangles at a and at b (the pairs in V_2), and triangles at vertices of V_2: it is connected and every block is a triangle. By 2.2 its diameter is at most 3, so any two cut vertices are adjacent (beyond each cut vertex there is a further block), hence all lie in one triangle: G is a T(i,j,k).

*(i.3) W = {w, y}: type B.* w, y are in A by 4.3 (their only big children are c and c'). Consider the non-edge wy with the common neighbours a, c, c'. N(w) and N(y) consist of a, c, c' and small children, and c, c' have no other neighbours. (Q): a path w s t y: s, t are small children, adjacent (a and c, c' are adjacent to none of them, nor to each other). (P): a path w s r t y with r a common neighbour of s and t other than w, y: s and t are not c, c'; if s = a then t is small and N(t) - y is a vertex of V_3, not adjacent to a; if both are small then r is in V_3 with t(r) >= 2. No. So there are
x1, x2 with N(x1) = {w, x2} and N(x2) = {y, x1}. Any other vertex of V_3 is small, because a big one not of type P has k_W >= 1 (from e = 0) and would be a child of w or y. Suppose there is another edge x3 x4 in V_3, N(x3) = {g, x4}, N(x4) = {g', x3}.
 - g = g' = w: the non-edge x3 x1 has the only common neighbour w. (Q): x3 x4 t x1 avoiding w: t is in N(x4) = {w, x3}: no. (P): x3 s r t x1 with t in {w, x2}, s in {w, x4}. s = x4: r = w, t = x2, not adjacent. s = w: t = x2, r = y, not adjacent to w. No. The case g = g' = y is the same with x2.
 - {g, g'} = {w, y}, say g = w, g' = y: x1 x4 is a non-edge without common neighbour, and in a path x1 s t x4 with s in {w, x2} and t in {y, x3} the middle edge is w x3 or x2 y (w y and x2 x3 are no edges). So every edge has an end in {x1, x2, x3, x4}, vertices of degree 2 with non-adjacent neighbours: no triangle.
 - Otherwise one of g, g', say g', is not w or y. If g = w: N(x4) = {g', x3} and N(x2) = {y, x1}; y is not adjacent to g' (y in W) nor to x3, and x1 is adjacent to neither. So x4, x2 are at distance at least 4. If g = y: the same for x4 and x1. If g is not w or y: the same for x3 and x1 (N(x3) = {g, x4}, N(x1) = {w, x2}).
So V_3 = {c, c', x1, x2}. If there is z in B, then z has one neighbour z' in V_2, also in B, no children (the vertices of V_3 have their upper neighbours in W), and N(z) = {b, z'}, N(x1) = {w, x2} have no edge between them: distance at least 4. So B is empty. The rest of A consists of adjacent pairs v, v' without children: triangles at a. With the triangle u a b, G is B(i), i >= 1, with h = a. []

## 5. Case 3: minimum degree 2, no vertex of degree 2 lies in a triangle

N(u) = {a, b}, a and b are not adjacent, S(a) = S(b) = -1/2. A, B, M are as in Section 4. By the case assumption the two edges at a vertex of degree 2 are in no triangle, and a vertex in a triangle has degree at least 3.

**5.1** *Every x in V_3 satisfies (alpha): some upper neighbour z of x has a neighbour y in V_2 such that y and z have a common neighbour in V_1; or (beta): x lies in a triangle with one of its upper neighbours z; then d(x) >= 3.*
ux has distance 3. By 2.2 there is a path u p z x with an edge in a triangle, not up. If it is pz, the apex y is adjacent to p and z, y != u (N(u) = {a, b}) and y is not in V_1 (a, b are not adjacent), so y is in V_2: alpha. If it is zx: beta. []

**5.2** *A vertex of M has no neighbour in V_2, and |M| != 1.*
If m in M has a neighbour v in V_2, say v adjacent to a, then the 4-cycle u a m b and v, adjacent to a and m, give a house. Now suppose M = {m} and consider the non-edge um (d(u) = 2), with common neighbours a, b. (Q), avoiding a: a path u b q m with q in N(b) and N(m), q != u, a: q would be in V_2 (not in V_3): no. The same avoiding b. (P): a path u s q t m, s in {a, b}. If t is in {a, b}, q is a common neighbour of a and b other than u and m: no. So t is a child of m, and q, adjacent to s and t, is in V_2, q != m.
We show that t violates 5.1. alpha: some upper neighbour z of t and y in V_2 are adjacent and have a common neighbour s' in {a, b}. m is adjacent to s', and z, y != m as m has no neighbour in V_2. The 4-cycle s' z t m and y give a house. beta: t lies in a triangle t z r with an upper neighbour z. If z != m, let s' in V_1 be adjacent to z; the 4-cycle s' z t m and r, adjacent to z and t, give a house (r != s', as s' is not adjacent to t; r != m, as z is not adjacent to m). If z = m, use the 4-cycle s m t q and r, adjacent to m and t (r != s; r != q, as q is not adjacent to m). []

**5.3 Nets.** For a component K of G[V_3] let
  net(K) = (sum of S over K) - (1/2)(number of vertices of W with a child in K).
For x in K let k_o(x), k_W(x) be the numbers of upper neighbours outside W and in W, f(x) = k_o(x) + (k_W(x) - 1)/2, cyc(K) = e(K) - |K| + 1, and coin(K) = the sum over the w in W with children in K of (number of children in K) - 1. Then

  net(K) = sum over K of f(x) - 1 + cyc(K) + coin(K)/2.  (2)

(The sum of S over K is sum (k_o + k_W - 1/2) - 1 + cyc(K), and the number of w touching K is sum k_W - coin(K).)
If k_o(x) = 0 then f(x) >= 0; if k_o(x) >= 1 then f(x) >= 1/2.
Every w in W has a child, since d(w) >= 2. Let touch(w) be the number of components K in which it has children, E the sum of S over V_2 - W plus the sum of all net(K). Then

  **Sum = -1 + E + (1/2) sum over W of (touch(w) - 1) >= -1 + E.**  (3)

*(a) If k_o(x) = 0, then x satisfies beta with some z in W and an r in K; so d(x) >= 3 and coin(K) >= 1.* alpha needs an upper neighbour outside W. In beta, z is in W, so r is in V_3, and x and r are two children of z in K.

*(b) net(K) >= 0. net(K) = 0 exactly for*
 - *S1: K = {x} with one upper neighbour outside W and one in W;*
 - *S2: K an edge x x', each of x, x' with exactly one upper neighbour, not in W.*

*(c) net(K) = 1/2 exactly for (z, z', z_i outside W, not necessarily different; w, w_i in W, different)*
 - *K1: one vertex, upper neighbours z1, z2;   K2: one vertex, upper neighbours z, w1, w2;*
 - *K3: an edge x x', x with upper neighbour z, x' with z', w;   K4: an edge x x', x with w0, w1, x' with w0, w2;*
 - *K5: a path x y y', x with z, y with w0, y' with w0, w1;   K6: a path x y y' x', x with z, y and y' with w0, x' with z';*
 - *K7: a path x1 x2 x3, x_i with one upper neighbour z_i.*

*Proof.* A vertex x with k_o(x) = 0 that is a leaf of a tree K has k_W(x) >= 2 by (a), so f(x) >= 1/2.
 *All k_o = 0.* By (a) |K| >= 2 and coin >= 1. If cyc >= 1, net >= 1/2, with equality only if cyc = 1, coin = 1 and all f = 0; but then by (a) each x is one of the two children in K of a single w, so |K| = 2 and cyc = 0, a contradiction. If K is a tree, it has at least two leaves, so net >= 1 - 1 + 1/2 = 1/2, with equality only if coin = 1, exactly two leaves have f = 1/2 and other vertices f = 0. By (a) again |K| = 2: this is K4 (w1 != w2, since coin = 1).
 *Some k_o = 0, some k_o >= 1.* coin >= 1 by (a), and sum f >= 1/2, so net >= 0. Suppose net <= 1/2, so sum f + cyc + coin/2 <= 3/2. If sum f = 1/2, exactly one vertex has k_o >= 1, and all others have f = 0. If cyc = 0, K has a leaf with k_o = 0 and f = 0, a contradiction; if cyc >= 1, the total is at least 2. So sum f = 1, cyc = 0, coin = 1: net = 1/2. By (a) every vertex with k_o = 0 is one of the two children y, y' of the single w0 with two children in K, and y, y' are adjacent.
  One vertex with k_o >= 1 and f = 1, the others f = 0: a leaf with k_o = 0 and f = 0 exists, no. One vertex x with k_o = 1, k_W = 0 and one with k_o = 0, f = 1/2 (k_W = 2), possibly another with k_o = 0, f = 0: x is no child of w0, so y, y' both have k_o = 0, |K| = 3, the tree has only two leaves, they are x and the one with k_W = 2: K5. Two vertices x, x' with k_o = 1, k_W = 0: y, y' are other vertices, with f = 0, not leaves; |K| = 4, the leaves are x, x', so K is the path x y y' x': K6.
 *All k_o >= 1.* If |K| = 1, d(x) >= 2 gives k_o + k_W >= 2. f = 1 is k_o = k_W = 1: S1, net 0. f = 3/2 is (2,0) or (1,2): K1, K2, net 1/2. Larger f give more. If |K| >= 2, sum f >= |K|/2, so net >= 0. |K| = 2: cyc = 0. sum f = 1 means k_o = 1, k_W = 0 for both, coin = 0: S2. For net = 1/2 with sum f = 1, coin = 1 is impossible; so sum f = 3/2, coin = 0, one vertex has f = 1, so k_o = k_W = 1: K3. |K| = 3: sum f >= 3/2, net = 1/2 only if cyc = coin = 0 and all k_o = 1, k_W = 0: K7. |K| >= 4: net >= 1. []

**5.4** *If M is empty, there is an edge between A and B.* Consider the non-edge ab, whose only common neighbour is u. (Q): a path a p q b avoiding u: p is in A, q in B. (P): a path a x y z b with a chord. u is on it only as x or z (as y it would have x or z in {a, b}), and x = u would give y = b, z = u would give y = a. So x is in A, z is in B. az and xb are no edges. If ay is an edge, y is in A and yz joins A and B; if yb is, xy does; xz itself does. []

From here until the end of 5.7 M is empty. "Side" means A or B; the parent of v in V_2 is its neighbour in V_1.

**5.5 (mates)** *Let M be empty. (a) Let x in V_3 have two upper neighbours z, z' on the same side. Then no vertex other than z' is adjacent to z and x or to z and the common parent. In particular, z has no neighbour on its side except possibly z'.*
*(b) Every w in W has a child with another upper neighbour on the side of w.*
*(c) If {v, y} is a component of G[V_2] with v, y on the same side, then v and y have a common child t, and d(t) >= 3.*
(a) is (H) for the 4-cycle p z x z', p the common parent.
(b), (c): let v be in A, and let v be in W or in a component {v, y} with y in A. The non-edge uv has the only common neighbour a. (Q): a path u b q v avoiding a: q is in N(b) and N(v), but N(v) consists of a, possibly y, and children: no. (P): a path u s r q v with a chord, s in {a, b}. q = a: s = b, r in N(a) and N(b), r != u: no. q = y: r is adjacent to y and s, r != v; r is not in V_1 (s is not adjacent to the other), so r is in V_2 and adjacent to y: r = v, no. So q is a child of v, and r, adjacent to s and q, is in V_2, r != v. If s = b, r is in B and there is no chord: ur, uq, bq, bv are none and rv is none, as v has no neighbour in B. So s = a and r is in A: q is a child of v with another upper neighbour r in A. This is (b).
In (c), if r != y, then y, adjacent to v and a, contradicts (a). So r = y, and q is a common child t; it lies in the triangle t v y, so d(t) >= 3. []

**5.6** *Let M be empty. (a) The two upper neighbours of an S1 are on different sides. (b) If x x' is an S2 with upper neighbours z, z', then z != z', each of z, z' has a neighbour in V_2 on its own side, and z, z' are not adjacent vertices of the same side. (c) If w is in W, it has a child in a component K with net(K) >= 1/2.
(d) If all nets are at most 1/2, G[V_2] has no component {v, y} with v, y on the same side.*
In S1 and S2 every vertex has degree 2, so it satisfies alpha, not beta. (a) Let N(x) = {z, w}. By alpha z has a neighbour y on its side. If w were on this side, 5.5(a) would give y = w, but w has no neighbour in V_2. (b) z = z' would put x in a triangle. alpha gives the neighbours. If z, z' are adjacent and on the same side with parent p, the 4-cycle x z z' x' and p give a house. (c) By 5.5(b) w has a child with two upper neighbours on the same side; by (a) and since vertices of S2 have one upper neighbour, it lies in no S1 or S2. (d) By 5.5(c) there would be t with k_o(t) >= 2 and d(t) >= 3; no component in 5.3(b), (c) has such a vertex. []

**5.7 E >= 1 unless G is the 5-cycle.** So Sum >= 0 unless G = C_5, and Theorem A is proved in Case 3.
If M is not empty, |M| >= 2 by 5.2, and each vertex of M has S = 1/2, so E >= 1. Let M be empty and E <= 1/2. The graph G[V_2 - W] has minimum degree at least 1, and 2S(v) = lev(v) - 1 there. The excess X = sum of (lev(v) - 1) over V_2 - W is 0 or 1. A component of G[V_2 - W] with p vertices and q edges contributes 2q - p >= p - 2. By 5.6(d) no component is an adjacent pair on one side; call a component {p, q}, p in A, q in B, a *cross pair*.

*X = 0.* All components of G[V_2 - W] are cross pairs. So no vertex of V_3 satisfies alpha, and all satisfy beta and have degree at least 3. S1, S2, K1, K5, K6, K7 have a vertex of degree 2 (K3 too, the vertex x). In K2 the upper neighbours z, w1, w2 are pairwise non-adjacent, so no beta. So the only possible component is K4, and at most one, since E <= 1/2. If there is a K4, all children of w1 are in it, so x is the only child of w1, and by 5.5(b) w0 is on the side of w1; but x' is adjacent to w0 and x, against 5.5(a). So V_3 is empty, W is empty (every w has a child), and V_2 consists of cross pairs without children.
Suppose there are two, {p1, q1} and {p2, q2}. p1 q2 is a non-edge, N(p1) = {a, q1}, N(q2) = {b, p2}, no common neighbour, and the paths p1 a p2 q2 and p1 q1 b q2 have every edge at a vertex of degree 2: against 2.2 and the case assumption. There is at least one by 5.4. So G is the 5-cycle u a p1 q1 b.

*X = 1.* Then all nets are 0, so W is empty by 5.6(c), and G[V_2] consists of one path v1 v0 v2 and cross pairs. Let v0 be in A. By 5.6(b), only a vertex with a neighbour on its side has children.
 - v1, v2 in B: v0, v1, v2 have no children, N(v1) = N(v2) = {b, v0}. Non-edge v1 v2: (Q) would need b, v0 adjacent. (P) needs a common neighbour of b and v0 other than v1, v2: no.
 - v1 in A, v2 in B (or the reverse): v1 lies in the triangle a v0 v1, so d(v1) >= 3 and v1 has a child. The S2 containing it has upper neighbours z != z' with neighbours on their sides, so {z, z'} = {v0, v1}, adjacent and on the same side, against 5.6(b).
 - v1, v2 in A: by 5.4 there is a cross pair {p, q}, q in B; p and q have no children, so N(q) = {b, p}. As before v1 has a child x, N(x) = {v1, x'}. v1 is in A and not adjacent to p, and x' is in V_3, so there is no edge between N(x) and N(q) and no common vertex: distance at least 4. Contradiction. []

Together with Sections 2.5, 3.7 and 4.7 this proves the lower bound of Theorem A.

## 6. Case 3 with Sum = 0

By (3) and 5.7, E = 1 and touch(w) = 1 for every w in W (C_5 has Sum = -1). We show that G is B(0) or F.

**6.1 M not empty.** Then |M| >= 2 by 5.2, so |M| = 2, M = {m, m'}, every other vertex of V_2 - W has lev = 1, and all nets are 0. A child t of m or m' would lie in an S1 or S2 and satisfy alpha through its only upper neighbour outside W, m or m', which has no neighbour in V_2: no. So N(m) = N(m') = N(u) = {a, b}. Consider the non-edge ab. (Q): a path a s t b avoiding a common neighbour: s, t are not u, m, m' (these have only the neighbours a, b), so s is in A, t in B. (P): a path a s r t b with a chord. As r is not a or b, none of s, r, t is u, m or m', whose neighbours are a and b. So s is in A, t in B, and as in 5.4 any of the possible chords ar, st, rb gives an edge between A and B (at and sb are no edges).
So there is a cross pair {p, q}, p in A, q in B, a component of G[V_2]; p and q have no children, because a child in an S1 or S2 would need alpha through p or q, whose only neighbour in V_2 has a different parent. So p, q have degree 2.
Let v be another vertex of V_2 - M, say in A (the other side is symmetric, with p in place of q). vq is a non-edge without common neighbour (v is not adjacent to b or p). Take a path v s t q with an edge in a triangle. If t = p, then s = a, and only va can be in a triangle, whose apex is a neighbour of v in A. If t = b, then s is a neighbour of v in B (not u, m, m'), so {v, s} is a component of G[V_2]. bq is in no triangle, as d(q) = 2. The apex of a triangle on vs would be a common parent of v and s, a further neighbour of both in V_2, or a common child of v and s; there is none, since v is in A, s in B, and k_o = 1 in S1 and S2. The apex of a triangle on sb would be a neighbour of s in B; the only neighbour of s in V_2 is v, in A.
So v has a neighbour y in A; in particular W is empty, so all components of G[V_3] are S2. v is in the triangle a v y, so d(v) >= 3 and v has a child x, N(x) = {v, x'}, N(q) = {b, p}. v is not adjacent to b or p, x' not to b, and p has no child: distance at least 4, a contradiction. So V_2 = {m, m', p, q}, V_3 is empty (its vertices would have children of p, q, m, m' or W), and G has the vertices u, a, b, m, m', p, q: a and b have the common neighbours u, m, m' and are joined by the path a p q b. G = B(0).

**From here M is empty.** By 5.6(c) and touch = 1, all children of w in W lie in one K with net(K) >= 1/2; so no S1 occurs. X is the excess from 5.7, and X/2 plus the sum of the nets is 1.

**6.2 X = 2, all nets 0.** W is empty by 5.6(c), all components of G[V_3] are S2, and by 5.6(d) no component of G[V_2] is an adjacent pair on one side. Components that are not cross pairs contribute 2q - p in total 2: one tree on 4 vertices (a path P4 or a star K_{1,3}), or two paths on 3 vertices (a component on p vertices with a cycle has q >= p and contributes at least p >= 3). By 5.6(b) only vertices with a neighbour on their own side have children, and a vertex with one neighbour in V_2, on its own side, has a child, since it lies in a triangle.

*There is no cross pair.* Suppose {p, q} is one; N(p) = {a, q}, N(q) = {b, p}. If V_3 is not empty, take x in it, N(x) = {z, x'}, say z in A. Then N(x) and N(q) have no common vertex and no edge between them, distance at least 4; for z in B use p. So V_3 is empty, and every vertex with one neighbour in V_2 has that neighbour on the other side.
 In a star or a path on 3 vertices with centre v0, say v0 in A, all leaves are in B with neighbourhood {b, v0}. v0 q is a non-edge without common neighbour; paths v0 s t q: v0 v_i b q and v0 a p q. The edges at v_i, p, q are in no triangle, and v0 a is in none (v0 has no neighbour in A). Contradiction.
 In a path v1 v2 v3 v4, v1 and v2 are on different sides, and so are v3 and v4. Let v1 be in A.
 v2 in B, v3 in A, v4 in B: v1 q is a non-edge without common neighbour; paths v1 v2 b q and v1 a p q; edges at v1, p, q are in no triangle, v2 b is in none (v2 has no neighbour in B). Contradiction.
 v2 in B, v3 in B, v4 in A: v1 p is a non-edge with the only common neighbour a, N(v1) = {a, v2}, N(p) = {a, q}. (Q) needs v2 adjacent to q. (P): a path v1 s r t p with {s, t} = {v2, a}, {a, q} or {v2, q}: s = v2, t = a: r is in N(v2) = {b, v1, v3} and N(a): only v1, no. s = a, t = q: r is in N(q) = {b, p} and N(a): only p, no. s = v2, t = q: r = b, and the path v1 v2 b q p has none of the chords v1 b, v1 q, v2 q, v2 p, b p. Contradiction.

So G[V_2] is one of the three.
*Star with centre v0 in A.* By 5.4 some leaf v1 is in B; N(v1) = {b, v0}.
 - All leaves in B: no vertex has a neighbour on its own side, V_3 is empty, and G has the vertices u, a, b, v0, v1, v2, v3, where b and v0 have the common neighbours v1, v2, v3 and are joined by the path b u a v0: G = B(0).
 - Two leaves in B, v3 in A: v3 has a child, and its S2 has the upper neighbours v0, v3, adjacent on one side: against 5.6(b).
 - One leaf in B, v2, v3 in A: v2 has a child x, and by 5.6(b) N(x) = {v2, x'}, N(x') = {v3, x}. N(b) = {u, v1}; u and v1 are not adjacent to v2 or x'. So b, x are at distance at least 4.
*Two paths on 3 vertices.* By 5.4 one of them, v1 v0 v2 with v0 in A, has a vertex in B, say v2; N(v2) = {b, v0}. If v1 is in B, N(v1) = N(v2) = {b, v0} (no children), and v1 v2 fails: (Q) needs b, v0 adjacent, (P) a common neighbour of b and v0 other than v1, v2, but N(v0) = {a, v1, v2}. If v1 is in A, consider the non-edge v1 v2. N(v1) is a, v0 and children, so the only common neighbour is v0. (Q), avoiding v0: v1 s b v2 with s in N(v1) and N(b): none.
 (P): v1 s r t v2. t = b: r is in N(b) - v2, so r = u, s = a, without chord (v1 u, v1 b, a b, a v2, u v2 are no edges), or r is in B, and s is adjacent to r and v1: a is not adjacent to r; v0 is adjacent to no other vertex of B; a child of v1 has only one upper neighbour. t = v0: r is in N(v0) - {v1, v2}: r = a, then s in N(a) and N(v1) is v0, no; or r is a child of v0, then s is its neighbour in V_3 and a child of v1, and this S2 has the adjacent upper neighbours v0, v1 on one side, against 5.6(b). Contradiction.
*Path v1 v2 v3 v4.* Up to reversal and exchange of A and B the sides are AAAB, AABA, AABB, ABBA, ABAB (AAAA has no edge between A and B).
 - AAAB: v1 has a child x; by 5.6(b) its S2 has the upper neighbours v1, v3 (v4 has no neighbour on its side). N(x) = {v1, x'}, N(b) = {u, v4}: no edge between them (x' has the upper neighbour v3 only). Distance at least 4.
 - AABA: v1 has a child, and the upper neighbours of its S2 are v1 and v2 (v3, v4 have no neighbour on their sides), adjacent on one side: no.
 - AABB: v1 and v4 have children. By 5.6(b) every S2 has one upper neighbour in {v1, v2} and one in {v3, v4}. There is only one S2: let x x', y y' be two, with upper neighbours z, z' and g, g', where z, g are in A and z', g' in B. x y' is a non-edge; N(x) = {z, x'}, N(y') = {g', y} have no common vertex, and in a path x s t y' the middle edge is z g' = v2 v3, or z y with z = g, or x' g' with z' = g' (x' y is no edge). All edges other than v2 v3 are at one of x, x', y, y', of degree 2, and v2 v3 is in no triangle (N(v2) is a, v1, v3 and children, N(v3) is b, v2, v4 and children, and no child has two upper neighbours). Contradiction.
   So the only S2 has N(x) = {v1, x'}, N(x') = {v4, x}. Consider the non-edge v1 v3; N(v1) = {a, v2, x}, N(v3) = {b, v2, v4}, N(v2) = {a, v1, v3}, N(v4) = {b, v3, x'}. (Q), avoiding v2, needs an edge between {a, x} and {b, v4}: none. (P): v1 s r t v3. (s,t) = (a,b): r = u, no chord (v1 u, v1 b, a b, a v3, u v3). (a,v4): N(a) = {u, v1, v2} and N(v4) are disjoint. (a,v2): the only common neighbour is v1. (x,b), (x,v2): x' is not adjacent to b or v2. (x,v4): r = x', no chord (v1 x', v1 v4, x v4, x v3, x' v3). (v2,b), (v2,v4): the only common neighbour is v3. Contradiction.
 - ABBA: only v2, v3 have a neighbour on their side, and they are adjacent on one side, so there is no S2 and V_3 is empty: G = F.
 - ABAB: no children, V_3 is empty. N(v1) = {a, v2}, N(v4) = {b, v3}. G has the edges ua, ub, av1, av3, bv2, bv4, v1v2, v2v3, v3v4 and no triangle; v1 v4 is a non-edge without common neighbour: against 2.2.

**6.3 X = 1, one component K* with net 1/2, all other nets 0.** The other components of G[V_3] are S2. By 5.6(d) G[V_2 - W] is a path v1 v0 v2 and cross pairs. By 5.6(c) and touch = 1 all children of vertices of W are in K*. Let P* be the set of those v_i that have a neighbour v_j on their own side: only a vertex of P* can serve in alpha.
*K* is K1, K2 or K7.* K4: the only child of w1 is x, whose other upper neighbour w0 is on the side of w1 by 5.5(b); x' is adjacent to w0 and x, against 5.5(a). K5: the same with w1, y', w0 and y. K6: the children y, y' of w0 have one upper neighbour, against 5.5(b). K3: the only child of w is x', so z' is on the side of w by 5.5(b). x' does not satisfy beta: a triangle with x' and an upper neighbour has as third vertex x, of degree 2, no, or another upper neighbour, but z', w are not adjacent. So alpha holds, through z', which has a neighbour on its own side; it is not w; against 5.5(a).
Let v0 be in A.
 - *v1, v2 in B.* P* is empty, so every vertex of V_3 satisfies beta and has degree at least 3. K1 and K7 have vertices of degree 2, and in K2 the upper neighbours are pairwise not adjacent. Contradiction.
 - *v1 in A, v2 in B.* P* = {v0, v1}. There is no S2 by 5.6(b), so V_3 = K*. v1 is in the triangle a v0 v1, so it has a child in K*.
   K7: x1, x3 have degree 2, so z1, z3 are in P*. x2 satisfies alpha, since a triangle with x2 and z2 would contain x1 or x3; so z2 is in P*. z1 != z2 (else x1 is in a triangle), so {z1, z2} = {v0, v1}, and the 4-cycle x1 z1 z2 x2 with a gives a house.
   K1: N(x) = {v1, z}; z is not adjacent to v1, so z != v0. W is empty. If z is in A, v0 contradicts 5.5(a). If z = v2, the 4-cycle x v1 v0 v2 and a, adjacent to v1 and v0, give a house. So z = q' for a cross pair {p', q'}, q' in B. N(v1) = {a, v0, x}, N(v0) = {a, v1, v2}, N(p') = {a, q'}, N(q') = {b, p', x}. Consider the non-edge xb with the only common neighbour q'. (Q), avoiding q': x v1 s b, s in {a, v0}: not adjacent to b. (P): x s r t b. s = q': r = p', t = a, not adjacent to b. s = v1, r = a: t is in N(a) and N(b), so t = u, and x v1 a u b has none of the chords x a, x u, v1 u, v1 b, a b. s = v1, r = v0: t = v2, and x v1 v0 v2 b has none of the chords x v0, x v2, v1 v2, v1 b, v0 b. Contradiction.
   K2: N(x) = {z, w1, w2}, and v1 is adjacent to x, so z = v1 (v1 is not in W). By 5.5(a) w1, w2 are not in A (v0 is adjacent to v1 and a). So N(w1) = N(w2) = {b, x}. N(v1) = {a, v0, x}, N(v2) = {b, v0}, N(v0) = {a, v1, v2}. Consider the non-edge v1 v2 with the only common neighbour v0. (Q), avoiding v0: v1 s b v2 with s in {a, x}: not adjacent to b. (P): v1 s r t v2. t = v0: r = a, s is in {a, x}, x is not adjacent to a: no. t = b: s = a, r = u: no chord (v1 u, v1 b, a b, a v2, u v2); s = v0: r in N(v0) and N(b) is only v2, no; s = x: r = w1 or w2, no chord (v1 w_i, v1 b, x b, x v2, w_i v2). Contradiction.
   (v2 in A, v1 in B is the same with v1, v2 exchanged.)
 - *v1, v2 in A.* P* = {v0, v1, v2}. By 5.4 there is a cross pair. v1 and v2 lie in triangles, so they have children. By 5.6(b) every S2 has the upper neighbours v1, v2.
   K7: as above z1, z2, z3 are in P* and z1, z2 are different and not adjacent, the same for z2, z3. So no cross pair has a child. W is empty. K2: x does not satisfy beta (its upper neighbours are pairwise not adjacent), so z is in P*; again no cross pair has a child. In both cases let {p, q} be a cross pair, q in B: N(q) = {b, p}. There is x in V_3 with N(x) contained in P* and V_3: in case K7 any vertex of V_3; in case K2 one of v1, v2 is not z, so its child is in an S2. No vertex of N(x) is adjacent to b or p, or equal to one: distance at least 4.
   K1: W is empty, N(x) = {z1, z2}, and alpha gives, say, z1 in P*. z2 is not adjacent to z1 (d(x) = 2) and z1 has a neighbour in A, so by 5.5(a) z2 is not in A. So z2 = q for a cross pair {p, q}, and N(q) = {b, p, x}, N(p) = {a, q}. One of v1, v2 is not z1, so its child is in an S2, which has the upper neighbours v1, v2. Let y be the vertex of this S2 with N(y) = {v1, y'}, N(y') = {v2, y}. y q is a non-edge without common neighbour. In a path y s t q with t in {b, p, x}: s = y' is adjacent to none of them; s = v1 is adjacent to x at most. The path y v1 x q has every edge at y or x, of degree 2. Contradiction to 2.2.

**6.4 X = 0.** All components of G[V_2 - W] are pairs, on one side or cross; the nets are 1/2 twice, or 1 once. There is a cross pair by 5.4.
*Two components with net 1/2.* By 5.6(d) all pairs are cross pairs, so no vertex satisfies alpha, and as in 5.7 every component of G[V_3] is a K4. By touch = 1 the only child of w1 is x, and the contradiction is the same as in 5.7.
*One component K with net(K) = 1,* all others are S2.
(a) *If c in K has k_o(c) >= 2 and d(c) >= 3, then K is L1: K = {c}, k_o(c) = 2, k_W(c) = 1; or L2: K = {c, r}, an edge, k_o(c) = 2, k_W(c) = 0, k_o(r) = 1, k_W(r) = 0.* By (2), sum f + cyc + coin/2 = 2, and f(c) >= 3/2. If K = {c}: f(c) = 2, and k_o = 2, k_W = 1 is the only solution with k_o >= 2. Let |K| >= 2. If some x has k_o(x) = 0, coin >= 1 by 5.3(a), so f(c) = 3/2, cyc = 0 and all other f are 0; the tree K has a leaf other than c; it has f = 0, so k_o = 0, k_W = 1 and degree 2, against 5.3(a). So all other vertices have f >= 1/2, there is just one, r, with f(r) = 1/2, and coin = 0: L2.
(b) *There is no pair {v, y} on one side.* Suppose there is, in A. By 5.5(c) v and y have a common child c with d(c) >= 3, and c is in K, since S2 has k = 1. The same holds for every such pair, and K has only one vertex with k_o >= 2 and k_o(c) = 2; so {v, y} is the only pair on one side.
 L1: N(c) = {v, y, w}, w in W, c is the only child of w, so by 5.5(b) w is in A; but y is adjacent to v and c, against 5.5(a) for v and w. L2: N(r) = {c, z}, d(r) = 2, so r satisfies alpha, so z has a neighbour on its side: z is v or y, and r lies in the triangle r c z. No.
(c) So all pairs are cross pairs, no vertex of V_3 satisfies alpha, all satisfy beta and have degree at least 3. There is no S2, so V_3 = K.
 *All k_o(x) <= 1.* Otherwise K is L1 or L2 by (a). In L2 r has degree 2. In L1, N(c) = {z, z', w}; by beta two of them are adjacent, so {z, z'} is a cross pair. By 5.5(b) w is on the side of one of them, say z; z' is adjacent to z and c, against 5.5(a).
 *W is not empty.* Otherwise all f = 1/2 and |K|/2 + cyc = 2. |K| = 4, cyc = 0: a leaf of the tree K has degree 2, no. |K| = 3 gives cyc = 1/2, and |K| = 2 gives cyc = 1: no. |K| = 1 has degree 1.
 *Claim: if w is in W, then it has a child x with another upper neighbour y on the side of w. For such x there is an upper neighbour t on the other side that lies in a triangle with x, and f(x) >= 1.* The child exists by 5.5(b). x satisfies beta with an upper neighbour t and a third vertex r. If t were on the side of w, choose w' in {w, y}, w' != t, so that t, w' are two upper neighbours of x on one side; by 5.5(a) r = w'. But then t and w' are adjacent and on one side, against (b). So t is on the other side, k(x) >= 3, and with k_o(x) <= 1: f(x) = 1 if k_o = 0, k_W = 3, and f(x) >= 3/2 if k_o = 1, k_W >= 2.
 Take w, x, y, t, r as in the claim. If t is in W, apply the claim to t: it has a child x1 with another upper neighbour on the side of t, and x1 != x, because r is adjacent to t and x: with 5.5(a) r would be the second upper neighbour, adjacent to t in W, no. f(x1) >= 1, and t has two children in K, so coin >= 1: sum f + coin/2 >= 5/2. Contradiction. So t is not in W, k_o(x) = 1, f(x) >= 3/2.
 r is not an upper neighbour of x (r is adjacent to t; if r is in V_2 then r is not in W, and k_o(x) >= 2). So r is in K, a child of t, k_o(r) = 1, f(r) >= 1/2. So sum f = 2, cyc = coin = 0, f(r) = 1/2; a further vertex of K would have f = 0, so k_o = 0 and coin >= 1 by 5.3(a), no. So K = {x, r} and d(r) = 2, although r lies in a triangle. Contradiction. []

So in Case 3 Sum = 0 only for B(0) and F. With 3.8 and 4.8, every house-saturated graph with e(G) = 3(n-1)/2 has type T, K, B or is F. (T(i,j,k) with n = 5 is T(1,0,0).)

## 7. The graphs in the theorems are house-saturated

The house is 2-connected, so a graph has a house only if one of its blocks has one.

**7.1 Type T, n >= 5.** Blocks have 3 vertices: no house. Every edge lies in a triangle. Let xy be a non-edge. At distance 2, x and y have the common neighbour h and lie in different triangles x x' h, y y' h; the path x x' h y' y has the chord xh. At distance 3 there is a path x s t y, and its first edge x s lies in a triangle x x' s; x' is not t or y; the path x x' s t y has the chord xs. So (P) holds. e = 3(n-1)/2, since there are (n-1)/2 triangles.
**7.2 Type K.** Let K_4 = {h, z1, z2, z3}, leaves l_i at z_i, triangles at h. Blocks have at most 4 vertices. l_i l_j: path l_i z_i h z_j l_j, chord z_i z_j. l_i z_j: path l_i z_i h z_k z_j, chord z_i z_j. l_i h: path l_i z_i z_j z_k h, chord z_i h. t in a triangle t t' h: t l_i: path t t' h z_i l_i, chord th. t z_i: path t t' h z_j z_i, chord th. Two such triangles: as in 7.1. e = 9 + 3i, n = 7 + 2i.
**7.3 Type B.** The block on the seven vertices w, y, h, c, c', x1, x2 has no triangle; the others are triangles: no house. The non-edges inside the block: w y: (Q) with h and w x1 x2 y. w x2: (Q) with x1 and w h y x2; y x1 by symmetry. For g in {h, c, c'} and another g' of them: g x1: (Q) with w and g y x2 x1; g x2 by symmetry; g g': (P) with g w g'' y g', chord w g', g'' the third. For t in a triangle t t' h: t w: path t h y c w, chord h w; t y by symmetry. t c: path t t' h w c, chord th; the same for c'. t x1: path t t' h w x1, chord th; t x2 by symmetry. Two triangles: as in 7.1. e = 9 + 3i, n = 7 + 2i.
**7.4 F and the small exceptions.** F has the only triangle b v2 v3, and a house would need a 4-cycle through one of its edges avoiding the third vertex: the 4-cycles would use b v2 (N(b) = {u, v2, v3}, N(v2) = {b, v1, v3}: u, v1 are not adjacent), b v3 (u and v4 are not adjacent) or v2 v3 (v1 and v4 are not adjacent): none. Non-edges, up to the symmetry that exchanges v1, v4 and v2, v3: u v1: (Q) with a, u b v2 v1. u v2: (Q) with b, u a v1 v2. a b: (Q) with u, a v1 v2 b. a v2: (Q) with v1, a v4 v3 v2. b v1: (Q) with v2, b u a v1. v1 v3: (Q) with v2, v1 a v4 v3. v1 v4: (Q) with a, v1 v2 v3 v4. e = 9.
C_5: adding any chord gives a house. K_4 = {z1, ..., z4} with a leaf l_i at each z_i: l_i l_j: path l_i z_i z_k z_j l_j, chord z_i z_j; l_i z_j: path l_i z_i z_k z_m z_j, chord z_i z_j.
**7.5 Even n >= 6.** Let D have the vertices h, g, r1, r2, r3, l and the edges hg, h r_i, g r_i (i = 1, 2, 3), r1 l; add (n-6)/2 triangles at h. e = 8 + 3(n-6)/2 = (3n-2)/2 = ceil(3(n-1)/2). The block {h, g, r1, r2, r3} has no 5-cycle, since r1, r2, r3 are pairwise not adjacent, and a 5-cycle has no three pairwise non-adjacent vertices. The other blocks have at most 3 vertices. Non-edges: r_i r_j: path r_i h r_k g r_j, chord h r_j. l h: path l r1 g r2 h, chord r1 h; l g by symmetry. l r_j (j = 2, 3): path l r1 h g r_j, chord r1 g. For t in a triangle t t' h: t g: path t t' h r2 g, chord th. t r_i: path t t' h g r_i, chord th. t l: path t t' h r1 l, chord th. Two triangles: as in 7.1.

So sat(n, house) <= ceil(3(n-1)/2) for all n >= 5 (odd n: type T), <= 5 for n = 5 and <= 10 for n = 8, which with the lower bound proves Theorem A. (For even n, 3(n-1)/2 is not an integer, so e(G) >= 3(n-1)/2 gives the ceiling.) []

**7.6 The count in Theorem B.** T(i,j,k) has the degrees 2+2i, 2+2j, 2+2k and otherwise 2, so different multisets {i, j, k} give different graphs; there is one graph for each partition of (n-3)/2 into at most three parts. K(i) has leaves, B(i) has a 5-cycle, and T has neither. For n = 7 there are 2 partitions, so 2 + 1 + 1 graphs and F, which has minimum degree 2 and, unlike T, a 5-cycle and, unlike B(0), a triangle. []

## 8. What has been checked by program, and what has not

- Section 7: verify.py tests the constructions for 5 <= n <= 40 and the types T, K, B for odd n from 7 to 21, from the definition.
- Theorem A for n = 5, ..., 9 and the lists of extremal graphs there (so Theorem B for n = 7, 9): verify.py, by complete enumeration. Larger n off-CI: RESULT.md.
- Lemma 5.3(b), (c) and 6.4(a): components.py lists all components by an enumeration whose finiteness is shown in its header; the lists agree with the ones above.
- Statements 2.2, 2.4, 3.1, 3.3 - 3.6, 4.1 - 4.4 with (1), 4.6, 5.1 - 5.5 with (3), and Theorems A and B: check_lemmas.py tests them on complete lists of house-saturated graphs with few vertices and on random ones (counts in RESULT.md). This can find a false lemma, but does not check the arguments.
- Statement 4.5: its hypothesis (two type P vertices with different neighbourhoods) occurs in none of those graphs. check_lemmas.py tests it on one graph with 14 vertices, offci/lemma_4_5_graph.txt, only. The second reader's SAT search
  found no violation of 4.5 for n = 14, 15, 16, no graph with the hypothesis for n = 13, and no violation of 5.6(a), (b) for n <= 12 (solver answers without certificates, program not in this repository).
- Not checked by any program: the written arguments themselves, in particular 3.7, 3.8, 5.6 and the case analyses in 4.8, 5.7, 6.2, 6.3 and 6.4.
