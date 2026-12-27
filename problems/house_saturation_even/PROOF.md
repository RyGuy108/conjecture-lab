# House-saturated graphs with (3n − 2)/2 edges: proofs

Written on 2026-12-27 by account D for this folder. Reviewed for correctness on the same day by account A, on another model (RESULT.md, Review); that review corrected item 2 of the Corollary. Section 7 says which steps a program has tested and which it has not.

The definitions (house, house-saturated, sat) are those of STATEMENT.md. "PROOF-odd" means `problems/house_saturation/PROOF.md`, the proof of sat(n, house) = ceil(3(n−1)/2) and of the extremal graphs for odd n; statements of it are cited by their numbers there (2.1, 2.2, 3.1, ...). All statements of PROOF-odd used here hold for every house-saturated graph on at least 5 vertices; none of them assumes a number of edges.

## 1. Statements

All graphs are finite and simple. For a graph G with n vertices and e edges put

    x(G) = 2e − 3(n − 1).

For n ≥ 5 a house-saturated graph has x(G) ≥ 0, except the 5-cycle (x = −2) and K_4 with a leaf at each vertex (x = −1) (PROOF-odd, Theorem A). For even n, x(G) is odd, and x(G) = 1 means e = (3n − 2)/2. For even n ≥ 10, and for n = 6, this is sat(n, house), so the graphs with x = 1 are the extremal graphs; for n = 8 they have 11 edges, one more than the single extremal graph.

A **pendant triangle at h** in G is a pair of adjacent vertices s, t of degree 2 that are both adjacent to h. (PROOF-odd calls this "a triangle at h".) G is **primitive** if it has no pendant triangle. "Add a pendant triangle at h" means: add two new vertices s, t and the edges sh, th, st.

A vertex h of G is **eligible** if (i) every vertex of G is at distance at most 2 from h, and (ii) every edge hy of G lies in a triangle or in a 4-cycle of G.

**Lemma 1 (taking a pendant triangle away).** Let G be house-saturated and let s, t be a pendant triangle at h. Then G − {s, t} is house-saturated, and x(G − {s, t}) = x(G).

**Lemma 2 (adding one).** Let G be house-saturated, h a vertex of G, and G' the graph made from G by adding a pendant triangle at h. Then G' has no house, and G' is house-saturated if and only if h is eligible in G.

**Lemma 3 (adding several).** Let G be house-saturated and let G' be made from G by adding m(h) ≥ 0 pendant triangles at each vertex h of G, with m not identically 0. Then G' is house-saturated if and only if the vertices h with m(h) ≥ 1 are eligible in G and pairwise adjacent.

**The four families.** Each consists of a base graph with i pendant triangles added at one vertex and j at another, i ≥ j ≥ 0.

- *D(i, j)*: base D with the vertices h, g, r1, r2, r3, l and the edges hg, h r_k, g r_k (k = 1, 2, 3), r1 l. Triangles at h (i) and g (j). (D with triangles at h only is the graph of PROOF-odd, 7.5.)
- *Q(i, j)*: base Q, the complete graph on z1, z2, z3, z4 with a leaf l1 at z1 and a leaf l2 at z2. Triangles at z3 (i) and z4 (j).
- *R(i, j)*: base R with the vertices p, q, c1, c2, y1, y2 and the edges pq, p c1, p c2, q c1, q c2, c1 y1, y1 y2, y2 c2. Triangles at p (i) and q (j).
- *B'(i)*, i ≥ 0: base B' with the vertices w, y, h1, h2, h3, h4, x1, x2 and the edges w h_k, y h_k (k = 1, ..., 4), w x1, x1 x2, x2 y. Triangles at h1 (i).

D(i, j), Q(i, j), R(i, j) have n = 6 + 2(i + j) vertices and 8 + 3(i + j) edges; B'(i) has n = 8 + 2i vertices and 11 + 3i edges. In all cases x = 1.

**Theorem 1.** All graphs D(i, j), Q(i, j), R(i, j) (i ≥ j ≥ 0) and B'(i) (i ≥ 0) are house-saturated with x = 1, and no two of them are isomorphic. So for even n ≥ 10 there are at least 3(floor((n − 6)/4) + 1) + 1 house-saturated graphs on n vertices with sat(n, house) edges.

**Theorem 2 (graphs with a vertex of degree 1).** Let n ≥ 6 be even and let G be a house-saturated graph on n vertices with x(G) = 1 and a vertex of degree 1. Then G is D(i, j) or Q(i, j) with i ≥ j ≥ 0 and i + j = (n − 6)/2. So there are exactly 2(floor((n − 6)/4) + 1) such graphs, and for even n ≥ 10 these are exactly the extremal graphs with a vertex of degree 1.

The proof of Theorem 2 uses one computation: the list of all house-saturated graphs with 6 vertices and 8 edges and with 8 vertices and 11 edges (Section 7).

**Theorem 3 (minimum degree 2: what is proved).** Let n ≥ 10 be even and let G be a house-saturated graph on n vertices with x(G) = 1 and minimum degree at least 2. Then one of the following holds:

1. G is R(i, j) with i + j = (n − 6)/2, or B'(i) with i = (n − 8)/2;
2. taking pendant triangles away from G, one after the other, as long as there is one, ends in a primitive house-saturated graph with x = 1, minimum degree 2 and an even number m of vertices, 10 ≤ m ≤ n.

By computation there is no graph as in 2 with m = 10, 12 or 14 (Section 7; for m = 12 and 14 the computation is not run in CI). So for n = 10, 12, 14 the graphs R(i, j) and B'(i) are all, and with Theorem 2 the four families are all extremal graphs for n = 10, 12, 14.

**Corollary (blocks).** A *block* is a maximal connected subgraph without a cut vertex. Let G be a house-saturated graph with x(G) = 1 on an even number n >= 6 of vertices.

1. If G has a vertex of degree 1, its blocks are: one or two single edges; (n − 6)/2 triangles; and exactly one more block, which is K_4 or the graph K_{1,1,3} on 5 vertices (two adjacent vertices with three common neighbours).
2. If n ≥ 10 and G has minimum degree at least 2 and is in case 1 of Theorem 3 (in particular if n ≤ 14), its blocks are (n − 6)/2 triangles and the base graph R on 6 vertices, or (n − 8)/2 triangles and the base graph B' on 8 vertices.
3. In every case each pendant triangle is a block, and the other blocks are the blocks of the primitive graph that is left when the pendant triangles are taken away.

**Not proved.** That no primitive house-saturated graph with x = 1 and minimum degree 2 has 16 or more vertices. If that holds, the four families are the extremal graphs for every even n ≥ 10. Section 6 says what is known about primitive graphs.

## 2. Lemmas 1 to 3

We use PROOF-odd 2.1: if G has no house and uv is a non-edge, then G + uv has a house if and only if

- (P) G has a path u x1 x2 x3 v with four edges and at least one of the pairs u x2, u x3, x1 x3, x1 v, x2 v is an edge (a *chord*), or
- (Q) u and v have a common neighbour c, and G has a path u p q v with three edges that avoids c.

A house is a 5-cycle with a chord, so it has a Hamiltonian cycle and stays connected when one vertex is removed.

**Proof of Lemma 1.** G − {s, t} is a subgraph of G, so it has no house. Let xy be a non-edge of G − {s, t}. G + xy has a house H. Suppose s is in H. The neighbours of s in G + xy are t and h (x and y are not s or t), and every vertex of H has degree at least 2 in H, so t and h are in H. H − h is connected and has four vertices, two of which are s and t. But in G + xy − h the vertices s and t are adjacent only to each other. So s is not in H, and likewise t is not. So H is a house of (G − {s, t}) + xy.
The graph loses 2 vertices and 3 edges, and 2·3 − 3·2 = 0. ∎

**Proof of Lemma 2.** *No house.* A house has no cut vertex, so it lies in one block of G'. The blocks of G' are those of G, which have no house, and the triangle s t h.

*Non-edges.* For a non-edge xy of G, G + xy has a house, and so has G' + xy. The other non-edges are sy and ty with y a vertex of G other than h. By the symmetry of s and t it is enough to look at sy.

Let h be eligible. If y is at distance 2 from h, take a path h z y; the path s t h z y has the chord sh: (P). Let y be adjacent to h. If hy lies in a triangle h y z, the path s t h z y has the chord sh. If hy lies in a 4-cycle h y a b (with a adjacent to y and b adjacent to h), the path s h b a y has the chord hy. So G' + sy has a house in every case.

Conversely let G' + sy have a house, for a vertex y ≠ h of G. N(s) = {t, h} and N(t) = {s, h} in G'.
(Q): a common neighbour of s and y is h (t has no neighbour in G − h). A path s p q y that avoids h has p = t, and then q would be a neighbour of t other than s and h. So (Q) fails, and (P) holds with a path s x1 x2 x3 y.
If x1 = t, then x2 = h and x3 is a common neighbour of h and y in G. So y is at distance at most 2 from h, and if y is adjacent to h, the edge hy lies in the triangle h x3 y.
If x1 = h, then h x2 x3 y is a path of G. The chords s x2 and s x3 are no edges. If h x3 is an edge, then again x3 is a common neighbour of h and y. If x2 y is an edge, then x2 is a common neighbour of h and y. If hy is an edge, then h x2 x3 y is a 4-cycle through hy.
So in every case y is at distance at most 2 from h, and if y is adjacent to h then hy lies in a triangle or a 4-cycle. As y was any vertex other than h, h is eligible. ∎

**Proof of Lemma 3.** Let H be the set of vertices with m(h) ≥ 1.

Let the vertices of H be eligible and pairwise adjacent. Add the triangles one at a time. Suppose that G'' is made from G by adding some of them and is house-saturated, and that the next triangle is added at h in H. In G'' every vertex of G is at distance at most 2 from h; a vertex of a pendant triangle at h is adjacent to h; and a vertex of a pendant triangle at another vertex h' of H is at distance 2, because h' is adjacent to h. An edge of G at h lies in a triangle or 4-cycle of G, and an edge from h to a vertex of a pendant triangle at h lies in that triangle. So h is eligible in G'', and Lemma 2 applies.

Conversely let G' be house-saturated. By Lemma 1 every graph made from G' by taking away some of the added triangles is house-saturated (taking one away leaves the others pendant triangles). For h in H, leave one triangle at h only: by Lemma 2, h is eligible in G. For different h, h' in H, leave one triangle at each. The result is made from G plus the triangle at h' by adding a triangle at h, so by Lemma 2 the vertices of the triangle at h' are at distance at most 2 from h. Their only neighbours are each other and h', so h' is adjacent to h. ∎

**Lemma 4 (a vertex of a pendant triangle is rarely eligible).** Let s, t be a pendant triangle at h in a graph in which some vertex is at distance 2 from h. Then s is not eligible. *Proof.* That vertex is at distance 3 from s, since N(s) = {t, h}. ∎

## 3. The four families: Theorem 1

**3.1 The base graphs are house-saturated.**

*D*: PROOF-odd 7.5 (the case with no triangle).

*Q*: the blocks are the complete graph on z1, ..., z4 and two edges, with at most 4 vertices: no house. Non-edges ({a, b} denotes the two indices other than the ones named): l1 l2: the path l1 z1 z3 z2 l2 has the chord z1 z2. l1 z_j for j = 2, 3, 4: the path l1 z1 z_a z_b z_j has the chord z1 z_j. The same for l2.

*R*: a house has 5 of the 6 vertices and a 5-cycle. Without y1, the vertex y2 has degree 1; without y2 the same for y1; without c1, y1 has degree 1; without c2, y2 has degree 1. Without p the five vertices q, c1, y1, y2, c2 have exactly five edges, a 5-cycle with no chord; the same without q. So there is no house. The 7 non-edges: c1 c2: (Q) with p and the path c1 y1 y2 c2. y1 c2: (Q) with y2 and the path y1 c1 p c2; y2 c1 by symmetry. y1 p: (Q) with c1 and the path y1 y2 c2 p; y1 q, y2 p, y2 q in the same way.

*B'*: it has no triangle (h1, ..., h4 are pairwise non-adjacent, w and y are not adjacent, and x1, x2 have no common neighbour), and a house contains one. The 17 non-edges: w y: (Q) with h1 and the path w x1 x2 y. w x2: (Q) with x1 and the path w h1 y x2; y x1 by symmetry. h_a h_b: the path h_a w h_c y h_b, with c different from a and b, has the chord w h_b. h_a x1: (Q) with w and the path h_a y x2 x1; h_a x2 by symmetry.

**3.2 The eligible vertices of the base graphs.**

*D*: h and g. For h: N(h) = {g, r1, r2, r3}, l is at distance 2, and every edge h r_k and hg lies in a triangle h g r_k; the same for g. Not eligible: r1 (the edge r1 l lies in no cycle), r2 and r3 (l is at distance 3 from them), l (r2 is at distance 3).

*Q*: z3 and z4 (the leaves are at distance 2, the edges lie in triangles). Not eligible: z1, z2 (an edge to a leaf), l1, l2 (at distance 3 from each other).

*R*: p and q. For p: N(p) = {q, c1, c2}, y1 and y2 are at distance 2, and the edges lie in the triangles p q c1 and p q c2. Not eligible: c1, because the edge c1 y1 lies in no triangle (N(y1) = {c1, y2}) and in no 4-cycle (it would be c1 y1 y2 b with b adjacent to y2 and c1, and N(y2) − y1 = {c2} is not adjacent to c1); c2 by symmetry; y1, because the edge y1 c1 lies in no triangle and no 4-cycle, as just shown; y2 by symmetry.

*B'*: h1, ..., h4. For h1: N(h1) = {w, y}, the other h_k and x1 are adjacent to w, x2 is adjacent to y, and the edges h1 w, h1 y lie in the 4-cycle h1 w h2 y. Not eligible: w, because the edge w x1 lies in no triangle and in no 4-cycle (it would be w x1 x2 b with b adjacent to x2 and w, and N(x2) − x1 = {y}); y by symmetry; x1 and x2, because the edge x1 w lies in no 4-cycle, as just shown, and by symmetry.

h and g are adjacent, and so are z3 and z4, and p and q. h1, ..., h4 are pairwise non-adjacent.

**3.3 Proof of Theorem 1.** By 3.1, 3.2 and Lemma 3 the graphs are house-saturated; x = 1 for the base graphs (2·8 − 15 and 2·11 − 21) and Lemma 1 keeps it.
They are pairwise non-isomorphic: D(i, j) has exactly one vertex of degree 1, Q(i, j) exactly two, R(i, j) and B'(i) none. R(i, j) has i + j + 2 = (n − 2)/2 triangles and B'(i) has i = (n − 8)/2. In D(i, j) the vertices of degree at least 4 are h and g, of degrees 4 + 2i and 4 + 2j; in Q(i, j) the vertices of odd degree at least 3 are z3 and z4, of degrees 3 + 2i and 3 + 2j; in R(i, j) the vertices of odd degree are c1, c2 (degree 3), p (3 + 2i) and q (3 + 2j). So {i, j} is determined by the graph.
For even n ≥ 10 the number of pairs i ≥ j ≥ 0 with i + j = (n − 6)/2 is floor((n − 6)/4) + 1, and sat(n, house) = (3n − 2)/2 (PROOF-odd, Theorem A). ∎

**3.4 The graphs that arise from the families by one more triangle.** *Let G0 be D(i, j), Q(i, j), R(i, j) or B'(i), and let G be made from G0 by adding a pendant triangle at a vertex v. If G is house-saturated, then G is in the same family.*
G is made from the base graph by adding pendant triangles. If v is a vertex of the base graph, Lemma 3 says that v is eligible in the base graph, hence one of the vertices listed in 3.2, and adjacent to the other vertices that carry triangles. For D, Q, R this gives v in {h, g}, {z3, z4}, {p, q}, so G is in the family. For B' with i ≥ 1, v is some h_k adjacent to h1 or equal to it, so v = h1; for i = 0, v is some h_k, and the four choices give isomorphic graphs.
If v is a vertex of a pendant triangle at a vertex h', then by Lemma 2 v is eligible in G0. In each base graph some vertex is at distance 2 from each vertex that may carry triangles (l from h and g; l1 from z3 and z4; y1 from p and q; x1 from h1). This contradicts Lemma 4. ∎

## 4. A vertex of degree 1 and no pendant triangle: at most 8 vertices

**Lemma 5.** Let G be a primitive house-saturated graph on n ≥ 5 vertices with x(G) = 1 and a vertex of degree 1. Then n ≤ 8.

The rest of this section is the proof. We use the setting of PROOF-odd, Sections 2.4 and 3. u is a vertex of degree 1 and a is its neighbour; V_1 = {a}, V_2 = N(a) − u, V_3 is the rest (PROOF-odd 2.2: all distances are at most 3). For x in V_3, k(x) is the number of its neighbours in V_2 (its *upper neighbours*), and a *child* of z in V_2 is a neighbour of z in V_3. With S(x) = up(x) + lev(x)/2 − 3/2 as in PROOF-odd 2.4, the sum of S(x) over all x ≠ u is e − 3(n − 1)/2 = x(G)/2 = 1/2.

From PROOF-odd, for every house-saturated graph with n ≥ 5 and a vertex u of degree 1:

- (3.1) Two vertices of degree 1 have different neighbours, and these are adjacent. There are at most four vertices of degree 1.
- (3.3, 3.4) Every component of G[V_2] is a K_2 or a K_3, and the two vertices of a component K_2 have a common child.
- (3.5) For a component K of G[V_3] let s(K) be the sum of S over K. Then s(K) = (sum over K of (k(x) − 1/2)) − 1 + cyc(K), where cyc(K) = e(K) − |K| + 1 ≥ 0.
- (3.6) Every vertex of degree 1 in V_3 hangs on a vertex of a component K_3 of G[V_2], all of them on the same component, at most one on each vertex.
- (H) If p q r s is a 4-cycle and a fifth vertex is adjacent to two consecutive vertices of it, G has a house.

S(a) = −1/2. A vertex of a component K_2 of G[V_2] has S = 0, one of a component K_3 has S = 1/2. Let m_2 and m_3 be the numbers of components K_2 and K_3 of G[V_2], and l the number of vertices of degree 1 in V_3 (each is a component K with s(K) = −1/2). By (3.1), l ≤ 3. Let Σ be the sum of s(K) over the other components K of G[V_3], the *proper* components. Then

    (3/2) m_3 − l/2 + Σ = 1.      (1)

**4.1 The values of s(K) for a proper component K.** s(K) is a multiple of 1/2, and by (3.5):

- |K| = 1: s = k − 3/2, so s = 1/2 for k = 2 and s ≥ 3/2 for k ≥ 3 (k = 1 is a vertex of degree 1).
- |K| = 2: s = k(x) + k(x') − 2. So s = 0 exactly if k(x) = k(x') = 1; call this a **Z-component**. Otherwise s ≥ 1, with s = 1 exactly for k = 2 and 1.
- |K| ≥ 3: s ≥ |K|/2 − 1 ≥ 1/2, and s = 1/2 exactly if K is a path on three vertices with k = 1 for each.
- If K has a vertex with k ≥ 2, then s(K) ≥ |K|/2. If K has two such vertices, s(K) ≥ 2.

So Σ ≥ 0, every proper component that is not a Z-component has s ≥ 1/2, and a proper component with s ≤ 1 has at most 4 vertices.

By (1), Σ ≥ 0 and l ≤ 3: m_3 ≤ 1 (m_3 ≥ 2 would give at least 3 − 3/2), and

- m_3 = 0: then l = 0 by (3.6), and Σ = 1;
- m_3 = 1: then Σ = (l − 1)/2, so l ≥ 1.

In both cases Σ ≤ 1. Each component K_2 of G[V_2] has a common child, which has k ≥ 2. One vertex cannot be the common child of two components (k ≥ 4 gives s ≥ 5/2), and two common children are in different components of G[V_3] (two vertices with k ≥ 2 give s ≥ 2). So

    m_2 ≤ (number of proper components with a vertex with k ≥ 2) ≤ 2Σ.      (2)

**4.2 The two upper neighbours of a Z-component are in different components of G[V_2].** Let {x, x'} be a Z-component, N(x) = {z, x'}, N(x') = {z', x} with z, z' in V_2. If z = z', then x, x' is a pendant triangle at z. If z ≠ z' are adjacent, the 4-cycle x z z' x' and a, adjacent to z and z', give a house by (H). ∎

**4.3** *Let {x, x'} be a Z-component with N(x) = {z, x'}, and let z lie in a component {z, y} = K_2 of G[V_2]. Then Σ ≥ 1; more exactly, the proper components that contain the common child c_0 of z, y or a vertex of the pair c, t below have s adding up to at least 1.*

Consider the non-edge xy. By 4.2 the other upper neighbour z' of x' is not in {z, y}. The only common neighbour of x and y is z (x' is not adjacent to y).
(Q): a path x p q y that avoids z has p = x', q = z', and z' is not adjacent to y. No.
(P): a path x p q r y with a chord.
If p = x', then q = z' and r is a common neighbour of z' and y. The chords: x z' is no edge; x r is none (N(x) = {z, x'}, and z is not adjacent to z'); x' r and x' y are none (N(x') = {z', x}); z' y is none. So p = z.
Then q is a neighbour of z other than x and y, and r is a common neighbour of q and y other than z. If q = a, then r is a neighbour of a and of y: r is in V_2 and adjacent to y, so r = z. No. q is not in V_2, as y is the only neighbour of z there. So q = c is a child of z, c ≠ x, and r is not a (a is adjacent to no child) and not in V_2 (it would be z). So r = t is in V_3: **c is a child of z other than x, t is a child of y, and c, t are adjacent.**
Let K' be the component of G[V_3] that contains c and t, and K_0 the one that contains c_0. K' is not a Z-component: by 4.2 its upper neighbours z and y would be in different components of G[V_2]. If K' = K_0, it has at least two vertices and a vertex with k ≥ 2, so s ≥ 1 by 4.1. If K' ≠ K_0, each has s ≥ 1/2. ∎

**4.4 There is no Z-component.** Suppose {x, x'} is one, with upper neighbours z, z' in different components C, C' of G[V_2] (4.2). Both are not K_3, since m_3 ≤ 1. Let C = {z, y} be a K_2. By 4.3, Σ ≥ 1, so Σ = 1, and all of it is used by the components named in 4.3.
If C' is also a K_2, its common child c_0' has k ≥ 2 and lies in a proper component with s ≥ 1/2. If that component is none of those named in 4.3 for C, then Σ ≥ 3/2. If it is K_0, then K_0 has two vertices with k ≥ 2 (c_0' ≠ c_0, as a common child of two components has k ≥ 4), and s(K_0) ≥ 2. If it is K' ≠ K_0, then K' has at least two vertices, one of them with k ≥ 2, so s(K') ≥ 1, and with s(K_0) ≥ 1/2 again Σ ≥ 3/2. Contradiction.
So C' is the K_3, hence m_3 = 1, and Σ = 1 gives l = 3: by (3.6) each vertex of C' carries a vertex of degree 1. Let l' be the one at z'. Apply (3.3, 3.4) with l' in the place of u and z' in the place of a: every component of G[N(z') − l'] is a K_2 or a K_3. But x' is in N(z') − l', and its only other neighbour x is not adjacent to z' (N(x) = {z, x'}). So x' alone is a component. Contradiction. ∎

So every proper component has s ≥ 1/2.

**4.5 The case m_3 = 0.** Then l = 0, Σ = 1, and m_2 ≥ 1 because V_2 is not empty (n > 2). By (2), m_2 ≤ 2.
- m_2 = 2: two proper components with a vertex with k ≥ 2 and s = 1/2 each, so each is a single vertex, and there is no other proper component. n = 2 + 4 + 2 = 8.
- m_2 = 1: the component K_0 of the common child has s(K_0) ≥ |K_0|/2. If s(K_0) = 1/2, then K_0 is one vertex and there is exactly one more proper component, with s = 1/2 and so at most 3 vertices: n ≤ 2 + 2 + 1 + 3 = 8. If s(K_0) = 1, then |K_0| ≤ 2 and there is no other proper component: n ≤ 2 + 2 + 2 = 6.

**4.6 The case m_3 = 1.** Let {z_1, z_2, z_3} be the component K_3; Σ = (l − 1)/2 and m_2 ≤ l − 1 by (2). If z_i carries a vertex l_i of degree 1, every vertex is at distance at most 3 from l_i (PROOF-odd 2.2), hence at distance at most 2 from z_i.

- *l = 1.* Σ = 0, so there is no proper component, and m_2 = 0 (a K_2 needs a common child). n = 2 + 3 + 1 = 6.
- *l = 2.* Σ = 1/2: exactly one proper component K, with s(K) = 1/2, and m_2 ≤ 1.
  If m_2 = 1, K is the common child c_0 alone, with N(c_0) = {z, y}, the component K_2. Let z_1 carry a vertex of degree 1. z_1 is not adjacent to z or y, so c_0 is at distance at least 3 from z_1. Contradiction.
  If m_2 = 0, then n = 2 + 3 + 2 + |K| with |K| ≤ 3 (4.1), and |K| = 3 only if K is a path x_1 x_2 x_3 with one upper neighbour each. Suppose so. Two adjacent vertices of K have the same upper neighbour: otherwise the upper neighbours z_i ≠ z_j are adjacent and the 4-cycle x z_i z_j x' with a gives a house by (H). So N(x_1) = {z_i, x_2}, N(x_3) = {z_i, x_2}, N(x_2) = {z_i, x_1, x_3}. Consider the non-edge x_1 x_3 with the common neighbours x_2 and z_i. (Q), avoiding x_2: the path would be x_1 z_i q x_3 with q in N(x_3) − x_2 = {z_i}. Avoiding z_i: x_1 x_2 q x_3 with q in N(x_3) − z_i = {x_2}. (P): the path x_1 p q r x_3 has {p, r} = {x_2, z_i}, and q is a common neighbour of x_2 and z_i other than x_1 and x_3; there is none. Contradiction. So |K| ≤ 2 and n ≤ 9.
- *l = 3.* Σ = 1 and m_2 ≤ 2; each z_i carries a vertex l_i of degree 1.
  *m_2 = 0.* Suppose {z, y} is a component K_2 with common child c_0, and let K_0 be the component of c_0 in G[V_3]. If c_0 is adjacent to some z_i, then k(c_0) ≥ 3 and s(K_0) ≥ 3/2. So c_0 is adjacent to no z_i. It is at distance at most 2 from z_1 and from z_2, so it has a common neighbour w_1 with z_1 and a common neighbour w_2 with z_2. These are not a, not l_i, and not a vertex of the K_3 (c_0 is adjacent to none), so w_1 is a child of z_1 and w_2 a child of z_2, both in K_0 and different from c_0. If w_1 = w_2, K_0 has two vertices with k ≥ 2 and s(K_0) ≥ 2; if not, K_0 has at least three vertices, one with k ≥ 2, and s(K_0) ≥ 3/2 by 4.1. Contradiction with Σ = 1.
  *Every vertex of V_3 has k = 1.* Now V_2 = {z_1, z_2, z_3}. For each i, by (3.3, 3.4) with l_i in the place of u and z_i in the place of a, every component of G[N(z_i) − l_i] is a K_2 or a K_3. The vertices a, z_j, z_k (the other two) form a triangle in it, hence a component. So no child of z_i is adjacent to z_j or z_k.
  *No proper component.* Adjacent vertices of V_3 have the same upper neighbour (as in the case l = 2). So a proper component K consists of children of one z_i, none of them adjacent to a, z_j or z_k, and K is a component of G[N(z_i) − l_i], hence a K_2 or a K_3. A K_2 is a pendant triangle at z_i. A K_3 has s = 3/2 − 1 + 1 = 3/2 > 1. So there is no proper component and Σ = 0, against Σ = 1.

x(G) is odd, so n is even. In all cases n ≤ 8. ∎

## 5. Theorems 2 and 3

**5.1 Small cases, by computation.** (a) The house-saturated graphs with 6 vertices and 8 edges are D(0,0), Q(0,0) and R(0,0). (b) The house-saturated graphs with 8 vertices and 11 edges are D(1,0), Q(1,0), R(1,0), B'(0) and two more, called N_1 and N_2 in Section 6. The last three are primitive and have minimum degree 2; N_1 and N_2 have no eligible vertex.

**5.2 Proof of Theorem 2.** By induction on n. For n = 6 and n = 8 this is 5.1: the graphs with a vertex of degree 1 are D(0,0), Q(0,0), and D(1,0), Q(1,0). Let n ≥ 10. By Lemma 5, G has a pendant triangle s, t at some h. G_0 = G − {s, t} is house-saturated with x = 1 on n − 2 ≥ 8 vertices (Lemma 1). The vertex of degree 1 of G is not s, t, and it is not h (h has degree at least 3 in G, as G is connected with more than 3 vertices), so it has degree 1 in G_0. By the induction hypothesis G_0 is a D(i, j) or Q(i, j), and by 3.4 so is G. The number of graphs is the one counted in 3.3. ∎

**5.3 Proof of Theorem 3.** Let 𝓜 be the class of house-saturated graphs with x = 1 and minimum degree at least 2. If G in 𝓜 has a pendant triangle s, t at h, then G − {s, t} is in 𝓜: it is house-saturated with x = 1 by Lemma 1, and h is eligible in it by Lemma 2. h has a neighbour in it (G is connected and has more than 3 vertices), and every edge at h lies in a cycle there, so h has degree at least 2.
Take pendant triangles away from G until a primitive graph P in 𝓜 is left, on m vertices; G is then made from P by adding pendant triangles one at a time, through house-saturated graphs. If m ≥ 10 this is case 2. m is even, because x(P) = 1 is odd, and m is not 2 or 4: x = 1 would mean 2 edges on 2 vertices or 5 edges on 4 vertices, but a house-saturated graph on fewer than 5 vertices is complete (no added edge can make a house). If m = 6 or 8, then by 5.1 P is R(0,0), B'(0), N_1 or N_2. N_1 and N_2 have no eligible vertex, so by Lemma 2 nothing can be added to them, and P is one of them only if G = P, which has 8 vertices. So P is R(0,0) or B'(0), and by 3.4, used once for each added triangle, G is R(i, j) or B'(i). ∎

**5.4 Proof of the Corollary.** A pendant triangle s, t at h is a block of G: it has no cut vertex, and a connected subgraph that contains it and another vertex has the cut vertex h, because s and t have no other neighbour. Every other block of G avoids s and t, so it is a block of G − {s, t}, and every block of G − {s, t} is one of G. This gives 3. For 1 and 2 it remains to find the blocks of the base graphs. D: the edge r1 l, and the rest, which is K_{1,1,3} (h and g adjacent, with common neighbours r1, r2, r3) and has no cut vertex. Q: the two edges at the leaves and K_4. R has no cut vertex: it has the Hamiltonian cycle p c1 y1 y2 c2 q. B' has no cut vertex: w x1 x2 y h1 is a 5-cycle, and each of h2, h3, h4 is adjacent to both w and y, so the graph stays connected when one vertex is removed. With Theorems 2 and 3 this is the Corollary. ∎

## 6. What is known about primitive graphs

- With a vertex of degree 1 and x = 1: at most 8 vertices (Lemma 5); by 5.1 the only ones are D(0,0) and Q(0,0), on 6 vertices.
- With minimum degree 2 and x = 1: R(0,0) on 6 vertices; B'(0), N_1 and N_2 on 8 vertices; none on 10, 12 and 14 vertices (computation, Section 7); 16 and more vertices are open.
  N_1 has the vertices 0, ..., 7 and the edges 01, 02, 03, 04, 07, 15, 27, 37, 47, 56, 67 (two adjacent vertices 0, 7 with three common neighbours, and a path 0 1 5 6 7).
  N_2 has the edges 01, 02, 03, 05, 07, 14, 25, 27, 36, 46, 57 (a complete graph on 0, 2, 5, 7 and a 5-cycle 0 1 4 6 3 through 0).
- For odd n and x = 0 the primitive graphs are K(0), B(0) and F of PROOF-odd, Theorem B, on 7 vertices (the triangle T(0,0,0) aside). This is read off from Theorem B; it is not used here.
- Primitive graphs with larger x exist on more vertices: by the enumeration of Section 7 there are 6 with x = 2 on 9 vertices and 32 with x = 3 on 10 vertices, and off CI (`offci_enumerate.py 11 2`) 5 with x = 2 on 11 vertices. So "primitive" alone does not bound the order; the open case needs x = 1.

The method of Section 4 could be tried for minimum degree 2 with the counts of PROOF-odd, Sections 4 and 5 (identity (1) of 4.4 and identity (3) of 5.3, which hold for all house-saturated graphs). This was not done: the vertices of degree 1 give Section 4 its short proof through (3.3), (3.4) and (3.6), and there is nothing like them for minimum degree 2.

## 7. What has been checked by program, and what has not

`check_lemmas.py` (in CI through the tests, 25 s) tests "house-saturated" from the definition every time. Its pool is every house-saturated graph with 5 to 10 vertices and x ≤ 3, from the enumeration of `search.py` (124 graphs), and for Section 4 also 204 random house-saturated graphs with a vertex of degree 1 on 8 to 14 vertices, with any x.

- Lemma 1 on every pendant triangle of every graph of the pool (100 cases). Lemma 2 on every vertex of every graph of the pool (1099 cases): the graph with a triangle added at h is tested from the definition and compared with "h is eligible". Lemma 4 (79 cases).
- Lemma 3: all ways to put up to three triangles on the vertices of a base graph, and up to two on the vertices of a pool graph with at most 8 vertices (1955 cases).
- 3.1, 3.2 and Theorem 1: the base graphs and their eligible vertices; the family members up to 22 vertices are house-saturated with (3n − 2)/2 edges and pairwise non-isomorphic, and their number is counted from the pairs i ≥ j. 3.4 for the members with at most 14 vertices and every vertex. The Corollary's blocks for the members with at most 12 vertices, with blocks computed from cycles.
- 5.1 and Theorems 2 and 3 for n = 6, 8, 10: the complete lists of house-saturated graphs with x = 1 are the family members, with N_1 and N_2 for n = 8; the ones with a vertex of degree 1 are the D and Q; there is no primitive graph with x = 1 on 10 vertices.
- Section 4, from every vertex of degree 1 of every such graph (264 cases): the layers, the sum of S, which is x/2; (3.3), (3.4), (3.5), (3.6) as cited; the values of 4.1; equation (1) in the form (3/2) m_3 − l/2 + Σ = (x + 1)/2; 4.2 in the form "the two upper neighbours of a Z-component are equal, and then it is a pendant triangle (91 cases), or they are in different components of G[V_2] (2 cases)"; and, for the three cases with x = 1 and no pendant triangle (D(0,0) from its vertex of degree 1 and Q(0,0) from each of its two), 4.4, inequality (2) and Lemma 5.
- For n = 12 and 14: every graph of the recorded lists of extremal graphs of `problems/house_saturation/result.json` is a family member, and the families give 7 and 10 graphs. That those lists are complete is not checked in CI: it rests on the off-CI enumeration recorded in `problems/house_saturation/RESULT.md` (nauty's geng and two filter programs), and for n = 12 also on `offci_enumerate.py 12` of this folder (no geng; RESULT.md has the run).

**Not checked by any program:**

- Statement 4.3. Its hypothesis (a Z-component with different upper neighbours, one of them in a component K_2 of G[V_2]) holds in no graph of the pool; a second random search aimed at it (RESULT.md, Dead ends) found none either. The script would test its conclusion if a case came up.
- The case analysis of 4.4 to 4.6. Lemma 5 says that certain graphs do not exist, so beyond the statements above it can be tested only where its hypotheses hold: three cases, all on 6 vertices. The enumeration confirms its conclusion up to 10 vertices (no primitive graph with x = 1 and a vertex of degree 1 on 8 or 10 vertices), and the recorded lists up to 14.
- That the lists for n = 12 and 14 are complete (off CI only), and anything about primitive graphs with x = 1 on 16 or more vertices.
