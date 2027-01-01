# Proof: neighbourhoods in line graphs

The source is L. Soltes, "Neighbourhoods in line graphs", Math. Slovaca 42 (1992) 427-436, http://dml.cz/dmlcz/136562, Problems 1 and 2 on pp. 434-435.

All graphs are finite, without loops and multiple edges. The **neighbourhood** N(v) of a vertex v of G, also written N_G(v), is the subgraph of G induced by the vertices adjacent to v. For an isolated vertex this is the empty graph. (The source defines it for vertices that are not isolated. Isolated vertices play no part in the constructions below, and the statements that say "none" hold with them.) We say that two graphs G and H with the same number of vertices have **the same neighbourhoods** if there is a bijection of the vertices such that corresponding vertices have isomorphic neighbourhoods. L(R) is the line graph of R: its vertices are the edges of R, and two of them are adjacent if they have a common end. If G = L(R) we call R a root of G. The degree of a vertex v is d(v), and a leaf is a vertex of degree 1.

For integers 0 <= t <= r <= s let K_r ∪_t K_s be the graph that consists of a K_r and a K_s without common vertices and of t independent edges between them. We leave out t if it is 0. As in the source let

  f = {K_r ∪_t K_s : r = 2 or s = 2} without K_2, P_3 and C_4.

So f consists of K_2 ∪ K_s for s >= 1 (this is K_1 ∪ K_2 for s = 1), K_2 ∪_1 K_s for s >= 2 (this is the path P_4 for s = 2) and K_2 ∪_2 K_s for s >= 3. Theorem 5 of the source says, in its case (C2): if G has no isolated vertices and no neighbourhood in f, then G is a line graph if and only if every neighbourhood in G is some K_r ∪_t K_s. So among graphs without neighbourhoods in f the neighbourhoods decide whether a graph is a line graph.

## Results

**Theorem A (Problem 1).** For every n >= 7 there are connected graphs G and H with n vertices and the same neighbourhoods, where G is a line graph and H is not. There are none, connected or not, with at most 6 vertices, and for n = 7 there is only one such pair up to isomorphism.

**Theorem B (Problem 2).** Let n >= 2. There is a line graph with n vertices and pairwise nonisomorphic neighbourhoods if and only if n >= 7. For n >= 7 there is a connected one.

**Theorem C (condition (C2) cannot be weakened).** For every τ in f there are graphs G and H with the same neighbourhoods, where G is a line graph and H is not, such that τ is the only member of f that occurs as a neighbourhood in G and H. If τ is not P_4, both can be taken connected. For τ = P_4 there is no such pair in which G is connected.

The statements for at most 7 vertices, and 18 small graphs used for Theorem B, are checked by program (verify.py). All else is proved here.

## 1. Two lemmas

**Lemma 1.** Let uv be an edge of a graph R that lies in t triangles, and let d(u) <= d(v). In L(R) the vertex uv has the neighbourhood K_(d(u)-1) ∪_t K_(d(v)-1). The graphs K_r ∪_t K_s with s >= 1 are pairwise nonisomorphic for different (r, s, t), with the one exception K_0 ∪ K_2 = K_1 ∪_1 K_1 = K_2.

*Proof.* The first part is Lemma 1 of the source: the neighbours of uv are the d(u) - 1 other edges at u and the d(v) - 1 other edges at v. The edges at u are pairwise adjacent, and so are those at v. An edge uw and an edge vw' are adjacent exactly if w = w', that is, if uvw is a triangle. For the second part let s >= 2 first. Every vertex has at most one neighbour in the other part, so a complete subgraph with vertices in both parts has only two vertices, and the largest complete subgraph has s vertices. So the graph gives s, then r from the number of vertices, then t from the number of edges. For s = 1 we have the three graphs K_1, two isolated vertices, and K_2. The only graph in both lists is K_2. QED

If d(u) = d(v) = 1, the neighbourhood is empty, and only then. We call ({d(u), d(v)}, t) the **type** of the edge uv of R. We say that **the types in R are different** if no two edges of R have the same type. By Lemma 1 this holds if L(R) has pairwise nonisomorphic neighbourhoods. The converse is also true: by Lemma 1 it could fail only if R had an edge uv of type ({2, 2}, 1) and one of type ({1, 3}, 0). But then u, v and a third vertex w form a triangle, u and v have no other neighbours, and the edges uw and vw have the same type ({2, d(w)}, 1). So the exception in Lemma 1 plays no part here.

**Lemma 2.** Let a graph have triangles abc and abd, where c and d are different and not adjacent. Suppose that some vertex outside abc is adjacent to exactly one or exactly three of a, b, c, and that some vertex outside abd is adjacent to exactly one or exactly three of a, b, d. Then the graph is not a line graph.

(This is the observation about odd triangles behind the theorem of A. C. M. van Rooij and H. S. Wilf, "The interchange graph of a finite graph", Acta Math. Acad. Sci. Hungar. 16 (1965) 263-269, which the source cites as [11]. That paper was not opened, and nothing here rests on it.)

*Proof.* Suppose that it is L(R). Three pairwise adjacent vertices are three edges of R that either have a common end or form a triangle of R. If a, b, c form a triangle of R, then any other edge of R has 0 or 1 end in this triangle, since R has no multiple edges. So it is adjacent to 0 or 2 of a, b, c, against the assumption. So a, b, c have a common end, and in the same way a, b, d have a common end. The edges a and b have only one common end. So c and d both contain it and are adjacent. Contradiction. QED

## 2. Proof of Theorem A

Let R be a connected graph with a leaf y that is joined to a vertex x with d(x) >= 2. Let U = L(R), let u be the vertex xy of U, and let r = d(x) - 1 >= 1. By Lemma 1, N_U(u) = K_r. We add five new vertices to U in two ways.

- H has the new vertices a, b, d, e, g and the new edges ua, ub, ab, ad, bd, de, dg, eg.
- G has the new vertices a, b, c, e, g and the new edges ug, uc, gc, ca, cb, ab, ae, be.

*The neighbourhoods agree.* The vertices of U other than u keep their neighbourhoods. In H we have N(u) = K_r ∪ K_2, N(a) = N(b) = P_3 (for a the path u, b, d; for b the path u, a, d), N(d) = K_2 ∪ K_2 and N(e) = N(g) = K_2. In G we have N(u) = K_r ∪ K_2, N(a) = N(b) = P_3 (for a the path c, b, e; for b the path c, a, e), N(c) = K_2 ∪ K_2 with the parts {u, g} and {a, b}, and N(e) = N(g) = K_2. So H and G have the same neighbourhoods.

*H is not a line graph.* Use Lemma 2 with the triangles abu and abd. The vertices u and d are not adjacent. A neighbour of u in U is adjacent to u only, and e is adjacent to d only.

*G is a line graph.* Extend R at its leaf y by new vertices y', z, z', z'' and the edges g = yy', c = yz, a = zz', b = zz'', e = z'z''. Then u, g, c meet in y, the edges c, a, b meet in z, the edge e meets a in z' and b in z'', and there are no other new adjacencies. So the line graph of this root is G.

Both graphs are connected. They have |E(R)| + 5 vertices, and R can be a path with 2, 3, 4, ... edges. This gives all n >= 7. For n <= 7 verify.py lists all graphs with at most 7 vertices and all pairs. There is none for n <= 6 and one for n = 7, the one above for the path with two edges. QED

Remark. R can be any connected graph with n - 5 >= 2 edges and a leaf. So there are many pairs for larger n. It is needed that u comes from an edge at a leaf of the root: it would not be enough that N_U(u) is complete. For example, let R be a triangle xyz with two leaves at z, let u be the edge xy, and add the five new vertices to U = L(R) as above. Then N_U(u) = K_2, but G is not a line graph. For let p = xz and p' = yz, and let q, q' be the two leaf edges at z. Lemma 2 applies to the triangles p p' u and p p' q: u and q are not adjacent, the new vertex g is adjacent to u and not to p, p', and q' is adjacent to p, p' and q.

## 3. Proof of Theorem B

By Lemma 1 we need graphs R with n edges in which the types are different.

**The block B_k.** Let k >= 2. The vertices are x_1, ..., x_k, w, r, q, y, l_1, ..., l_k. The edges are

- all pairs from x_1, ..., x_k, w;
- r x_1, ..., r x_k, r w;
- q x_1, ..., q x_k, q y;
- y w;
- l_j x_i for 1 <= i <= j <= k.

**Lemma 3.** B_k is connected and has b_k = k^2 + 3k + 3 edges. Its degrees are d(x_i) = 2k + 3 - i, d(w) = k + 2, d(r) = d(q) = k + 1, d(y) = 2, d(l_j) = j. Every edge has an end of degree at least k + 1. The types in B_k are different.

*Proof.* The number of edges is k(k+1)/2 + (k+1) + (k+1) + 1 + k(k+1)/2. The vertex x_i has the k neighbours in the list x_1, ..., x_k, w, then r and q, and the k + 1 - i vertices l_i, ..., l_k. The other degrees are clear. The degrees of the x_i run from k + 3 to 2k + 2, and each edge has one of its ends among the x_i, w, r and q.

So the only pairs of different vertices with the same degree are {r, q} and {y, l_2}. The two vertices of such a pair are not adjacent. So the two ends of an edge have different degrees. Let e and e' be two different edges with the same pair of degrees, and let e = uv and e' = u'v' with d(u) = d(u') and d(v) = d(v').

- If u = u' or v = v', then the two other ends are different and are one of the two pairs, and their vertices have a common neighbour.
- If not, then {u, u'} and {v, v'} are the two pairs. So e and e' are two edges between {r, q} and {y, l_2}. But only qy is there.

The common neighbours of r and q are the x_i. The edge r x_i lies in k triangles, whose third vertices are the other x_j and w. The edge q x_i lies in k - 1 triangles, whose third vertices are the other x_j, because q is not joined to w and y is not joined to x_i. So these types differ. The vertices y and l_2 have no common neighbour, since y is joined to q and w and l_2 to x_1 and x_2. QED

Write T = x_1. This is the only vertex of degree 2k + 2, the largest degree. The vertex l_1 is a leaf that is joined to T. For j >= 2 the edge T l_j lies in j - 1 >= 1 triangles.

**Lemma 4.** Let k >= 3.

(i) Let 0 <= m <= 5, or let m = 6 and k >= 4. Then there is a connected graph with b_k + m edges, a leaf and largest degree at most 2k + 3 in which the types are different.

(ii) Let F be a connected graph with m >= 2 edges, a leaf and largest degree at most k in which the types are different. Then there is a connected graph with b_k + m edges, a leaf and largest degree at most 2k + 3 in which the types are different.

*Proof of (i).* For m = 0 take B_k. For m = 1 join a new vertex z to l_1. Then l_1 has degree 2. The new edge has type ({1, 2}, 0), and it is the only edge without an end of degree at least k + 1. The type of T l_1 is now ({2, 2k+2}, 0). The other edges at T have an end of degree at least k + 1 besides T, or are T l_j with j >= 2 and lie in a triangle. No other type changes.

For 2 <= m <= 6 add a new vertex h_0 and the edge T h_0, and also

- m = 2: h_0 z;
- m = 3: h_0 g, g z;
- m = 4: h_0 z, h_0 g, g u;
- m = 5: h_0 z, h_0 g, g h, h u;
- m = 6: h_0 z, h_0 g, h_0 h, g h, g u.

All letters stand for new vertices. The types of the new edges other than T h_0 are

- m = 2: ({1,2}, 0);
- m = 3: ({2,2}, 0), ({1,2}, 0);
- m = 4: ({1,3}, 0), ({2,3}, 0), ({1,2}, 0);
- m = 5: ({1,3}, 0), ({2,3}, 0), ({2,2}, 0), ({1,2}, 0);
- m = 6: ({1,4}, 0), ({3,4}, 1), ({2,4}, 1), ({2,3}, 1), ({1,3}, 0).

They are different from each other. The degrees in them are at most 3 for m <= 5 and at most 4 for m = 6, so at most k. So these types are different from those of all edges of B_k, which have an end of degree at least k + 1. The degree of T is now 2k + 3, still larger than all others. This changes the types of the edges of B_k at T, but they stay different from each other and from those of the other edges. For two edges of B_k at T differ in B_k in the degree of the other end or in the number of triangles, and both stay as they are: the only new edge at a vertex of B_k is T h_0, and it lies in no triangle, because h_0 has no neighbour in B_k but T. And an edge that is not at T has no end of degree 2k + 3. The edge T h_0 has type ({d(h_0), 2k+3}, 0) with 2 <= d(h_0) <= k. The other edges at T are T l_1 with the degrees 1 and 2k + 3, the edges T l_j with j >= 2, which lie in a triangle, and edges whose other end has degree at least k + 1. So the type of T h_0 is different from all others. The leaf is l_1.

*Proof of (ii).* Let z be a leaf of F and h_0 its neighbour. Since F is connected and has at least 2 edges, d(h_0) >= 2. Take disjoint copies of B_k and of F without z, and add the edge T h_0. The number of edges is b_k + (m - 1) + 1. In the new graph h_0 has the same degree as in F. The leaf z lies in no triangle of F, and T h_0 lies in no triangle, because T has no other neighbour in F. So the edges of F without z keep their types. All their ends have degree at most k. So these types are different from those of the edges of B_k. The edge T h_0 is treated as in (i). The graph is connected and has the leaf l_1. QED

**The induction.** We show that for every n >= 7 there is a connected graph F(n) with n edges and a leaf in which the types are different.

For 7 <= n <= 20 and 27 <= n <= 30 such graphs are listed in result.json (roots), and verify.py checks them. Their largest degree is at most 4 for n <= 11, at most max(4, ceil((n-3)/2)) for 12 <= n <= 20, and at most 12 for 27 <= n <= 30.

Let n be one of the other numbers, so 21 <= n <= 26 or n >= 31, and suppose that F(m) is there for all smaller m >= 7. Since b_3 = 21 there is a k >= 3 with b_k <= n < b_(k+1). Let m = n - b_k. Since b_(k+1) - b_k = 2k + 4, we have 0 <= m <= 2k + 3. If k = 3, then n <= 26 and m <= 5, and Lemma 4 (i) gives F(n). Let k >= 4, which holds for n >= 31 = b_4. For m <= 6 use Lemma 4 (i) again. For m >= 7 we want to use Lemma 4 (ii) with F = F(m), where m < b_k <= n. We have to show that the largest degree of F(m) is at most k. We know that k >= (m - 3)/2.

- If m <= 11, the largest degree is at most 4 <= k.
- If 12 <= m <= 20, it is at most max(4, ceil((m-3)/2)) <= k.
- If 27 <= m <= 30, then k >= 12, and the largest degree is at most 12.
- Otherwise F(m) was built from some B_k' with k' >= 3 by Lemma 4, so its largest degree is at most 2k' + 3, and m >= k'^2 + 3k' + 3. So k >= (m - 3)/2 >= k'(k' + 3)/2 >= 2k' + 3. The last step holds because k'^2 - k' - 6 = (k' - 3)(k' + 2) >= 0.

So Lemma 4 (ii) gives F(n). By Lemma 1 the line graph of F(n) has n vertices and pairwise nonisomorphic neighbourhoods. It is connected.

**Few vertices.** For 2 <= n <= 6 verify.py goes through all graphs with n vertices and finds no line graph with pairwise nonisomorphic neighbourhoods. QED

## 4. Proof of Theorem C

In each construction H contains triangles as in Lemma 2, and G is given by a root.

**(a) τ = K_2 ∪ K_s with s >= 1 (K_1 ∪ K_2 for s = 1). Connected graphs with 3s + 7 vertices.** Let R_0 have a vertex O with three neighbours m_1, m_2, m_3, and let each m_i have s leaves. In L(R_0) the vertices O m_i have the neighbourhood K_2 ∪ K_s = τ. The leaf edges have the neighbourhood K_s, which is not in f. Let p_i be one of the leaf edges at m_i. The vertices p_1, p_2, p_3 of L(R_0) are pairwise not adjacent.

- H is L(R_0) with new vertices a, b, e, g and the edges ab, a p_1, b p_1, a p_2, b p_2, eg, e p_3, g p_3.
- G is L(R_0) with new vertices a, b, e, g and the edges ab, a p_1, b p_1, ae, be, g p_2, g p_3, p_2 p_3.

In both graphs p_1, p_2, p_3 have the neighbourhood K_s ∪ K_2 = τ, a and b have P_3, e and g have K_2, and the other vertices keep their neighbourhoods. So the neighbourhoods are the same, and τ is the only one in f.

H is not a line graph by Lemma 2 with the triangles a b p_1 and a b p_2: p_1 and p_2 are not adjacent, and O m_1 and O m_2 are the vertices with exactly one neighbour. G is a line graph: in R_0 add two new vertices v, v' joined to the leaf of p_1 and to each other, which gives a, b, e, then identify the leaves of p_2 and p_3 and join a new vertex to the common vertex, which gives g. No new triangle contains one of the edges p_i.

**(b) τ = K_2 ∪_1 K_s with s >= 2.**

*The core.* Let P and Q be disjoint complete graphs with s + 1 vertices, let v_1 and x be two vertices of P, let v_2 and v_3 be two vertices of Q, and add the edges v_1 v_2, v_1 v_3 and v_2 x. The neighbourhood of v_1 consists of the K_s on P without v_1 and the K_2 on v_2, v_3, and between them there is only the edge x v_2. So it is τ. The neighbourhood of v_2 consists of the K_s on Q without v_2 and the K_2 on v_1, x, with only the edge v_3 v_1 between them. So it is also τ. The neighbourhood of x is the K_s on P without x together with v_2, which is joined to v_1 only, and that of v_3 is the K_s on Q without v_3 together with v_1, which is joined to v_2 only. Both are K_1 ∪_1 K_s, which is P_3 for s = 2 and is not in f. The other vertices, s - 1 in P and s - 1 in Q, have the neighbourhood K_s.

A graph that contains the core as an induced subgraph is not a line graph, by Lemma 2 with the triangles v_1 v_2 v_3 and v_1 v_2 x. The vertices v_3 and x are not adjacent. A third vertex of P (there is one, as s >= 2) is adjacent to v_1 and not to v_2, v_3. A third vertex of Q is adjacent to v_2 and not to v_1, x.

*Disconnected graphs with 2s + 6 vertices.* H is the disjoint union of the core and the line graph of a triangle with one leaf. By Lemma 1 the latter has the neighbourhoods P_3, P_3, K_2, K_2. G consists of two copies of L(R_1), where R_1 is a triangle p q B with one leaf at p and s - 1 leaves at B. In L(R_1) the vertex pB has τ, qB has K_1 ∪_1 K_s, pq has P_3, the leaf edge at p has K_2, and the s - 1 leaf edges at B have K_s. Two copies give the same list as H. For s = 2 this is the case τ = P_4.

*Connected graphs with 6s + 22 vertices, for s >= 3.* The **frame** has a vertex O with six neighbours c_1, ..., c_6. Each c_i has two leaves and is joined to a vertex B_i. We add edges between the B_i and further vertices as described below, and then we give each B_i as many leaves as it needs to have degree s + 1. The edges O c_i, c_i B_i and the leaf edges at c_i have in the line graph the neighbourhoods K_3 ∪ K_5, K_3 ∪ K_s and K_3. These are not in f and are the same in G and H. The leaf edges at the B_i have K_s.

- H is the line graph of the frame with a triangle q r B_1 and a triangle B_2 B_3 B_4, in which we add the core between two leaf edges v_1, x at B_5 and two leaf edges v_2, v_3 at B_6. (The s + 1 edges at B_5 are the complete graph P, and those at B_6 are Q.)
- G is the line graph of the frame with triangles p B_1 B_2, q B_3 B_4 and r B_5 B_6 and one leaf at p.

Neighbourhoods apart from the frame, by Lemma 1 and the computation for the core:

- In H: qr has K_2. The vertices q B_1, r B_1, x and v_3 have K_1 ∪_1 K_s. The three edges of the triangle B_2 B_3 B_4 have K_s ∪_1 K_s. The vertices v_1 and v_2 have τ. Leaf edges at the B_i with K_s: s - 2 at each of B_1, ..., B_4, and s - 2 at each of B_5, B_6, together 6(s - 2).
- In G: the leaf edge at p has K_2. The vertices q B_3, q B_4, r B_5, r B_6 have K_1 ∪_1 K_s. The edges B_1 B_2, B_3 B_4, B_5 B_6 have K_s ∪_1 K_s. The vertices p B_1 and p B_2 have τ. There are s - 2 leaf edges at each B_i with K_s, together 6(s - 2).

The lists are the same. Since s >= 3, K_s ∪_1 K_s and K_1 ∪_1 K_s are not in f. Both graphs are connected. H contains the core as an induced subgraph, with P and Q as described, so it is not a line graph. The number of vertices is 24 for the frame and 1 + 4 + 3 + 2 + 6(s - 2) for the others.

**(c) τ = K_2 ∪_2 K_s with s >= 3.**

*The core.* Let P and Q be disjoint complete graphs with s + 1 vertices, let p_1, p_2, p_3 be in P and q_1, q_2, q_3 in Q, and add the six edges p_i q_j with i not equal to j. The neighbourhood of p_1 consists of the K_s on P without p_1 and the K_2 on q_2, q_3, and the edges between them are p_3 q_2 and p_2 q_3. So it is τ, and by symmetry the same holds for all six vertices. The other 2(s - 2) vertices have K_s. A graph that contains the core as an induced subgraph is not a line graph, by Lemma 2 with the triangles p_1 q_2 q_3 and p_1 q_2 p_3, whose common edge is p_1 q_2. The vertices q_3 and p_3 are not adjacent. A fourth vertex of P is adjacent to p_1 and not to q_2, q_3. A fourth vertex of Q is adjacent to q_2 and not to p_1, p_3.

*Disconnected graphs with 2s + 8 vertices.* H is the disjoint union of the core and L(K_4), in which all six neighbourhoods are C_4. G consists of two copies of the line graph of a K_4 with s - 2 leaves at one of its vertices. Each copy has three times τ, three times C_4 and s - 2 times K_s.

*Connected graphs with 6s + 18 vertices.* We use the same frame.

- H is the line graph of the frame with all six edges between B_1, B_2, B_3, B_4, in which we add the core between three leaf edges at B_5 and three at B_6.
- G is the line graph of the frame with all edges between p, B_1, B_2, B_3 and all edges between q, B_4, B_5, B_6.

In H the six edges between B_1, ..., B_4 have K_s ∪_2 K_s, which is not in f as s >= 3, the six vertices of the core have τ, and s - 3 leaf edges at each B_i have K_s. In G the vertices p B_i and q B_i have τ, the six edges B_i B_j have K_s ∪_2 K_s, and s - 3 leaf edges at each B_i have K_s. So the neighbourhoods are the same. Both graphs are connected, and H contains the core as an induced subgraph.

**(d) τ = P_4: there is no such pair with G connected.** Suppose that G = L(R) is connected, H is not a line graph, G and H have the same neighbourhoods, and P_4 is the only member of f among them. We may assume that R is connected. By Lemma 1, P_4 = K_2 ∪_1 K_2 is the neighbourhood of an edge pB of R with d(p) = d(B) = 3 that lies in exactly one triangle pBq.

Let an edge of R have an end of degree 3, and let its other end have degree e. By Lemma 1 its neighbourhood is made of a K_2 and a K_(e-1). It is not in f, or it is P_4. So it is K_2, P_3, C_4 or P_4. Hence e = 1 (K_2), or e is 2 or 3 and the edge lies in a triangle (P_3, C_4, P_4). (*)

Let pw be the third edge at p and Bz the third edge at B. Since pB lies in one triangle only, w is not adjacent to B and z is not adjacent to p. In particular w and z are different. If w is not a leaf, then by (*) pw lies in a triangle. Its third vertex is a neighbour of p, and it is not B, as B is not adjacent to w. So it is q. In the same way, if z is not a leaf, then Bzq is a triangle. If neither w nor z is a leaf, then q is adjacent to p, B, w and z. But then the edge pq has an end p of degree 3 and an end of degree at least 4, against (*). So one of w, z is a leaf. By symmetry let z be a leaf.

*Case 1: w is a leaf.* By (*) for the edge pq, d(q) is 2 or 3. If d(q) = 3, let qv be the third edge at q. It lies in no triangle, since the neighbours of p other than q are B and w, those of B are p and z, and w and z are leaves. So by (*) v is a leaf. So R has 5 or 6 edges.

*Case 2: w is not a leaf.* Then w is adjacent to q, and by (*) for pq we have d(q) = 3. By (*) for pw, d(w) is 2 or 3. If d(w) = 3, let wv be the third edge at w. A triangle on wv would have p or q as its third vertex. The neighbours of p are B, q, w and those of q are p, B, w, and v would have to be B, which is not adjacent to w. So wv lies in no triangle, and by (*) v is a leaf. So R has 6 or 7 edges.

So G has at most 7 vertices. By Theorem A it is the graph with 7 vertices of the only pair, which has the neighbourhoods K_1 ∪ K_2 and K_2 ∪ K_2 from f. This is a contradiction. QED

(In (d) the vertices of G and H are not isolated, since G is connected and has more than one vertex. Part (d) rests on the list of pairs with at most 7 vertices, which is checked by program.)

## 5. What was checked by program

verify.py (in CI) makes all graphs with at most 7 vertices, proves by counting that none is missing, and checks the statements for at most 7 vertices in Theorems A and B and the 18 graphs that start the induction.

check_lemmas.py computes from the definitions, with networkx: Lemma 1 for all roots with at most 6 vertices and all s <= 5; Lemma 2 on all graphs with at most 7 vertices; the exchange of section 2 for 137 roots; Lemma 3 for k = 2 to 7, Lemma 4 (i) for these k; the graphs of the induction for n = 7 to 90 on the line graphs themselves; all constructions of section 4 for s up to 5 or 6, with the test that τ is the only member of f; and in part (d) the four roots of the two cases, by going through all connected graphs with at most 8 edges.
