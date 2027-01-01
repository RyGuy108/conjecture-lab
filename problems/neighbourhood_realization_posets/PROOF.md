# Proof: finite neighbourhood realizations of posets

The question is the problem at the end of B. Zelinka, "Every connected acyclic digraph of height 1 is neighbourhood-realizable", Arch. Math. (Brno) 27 (1991) 133-135, p. 134: "Has every finite connected acyclic digraph of height 1 a finite neighbourhood realization?"

Digraphs have no loops and no double arcs; two opposite arcs are allowed, but the realizations below have none if the parts have none. N+(v) is the set of out-neighbours of v. A digraph G with at least one vertex *realizes* a digraph H if for every vertex v of G the subgraph induced by N+(v) is isomorphic to H. The height of an acyclic digraph is the largest number of arcs in a directed path. Finite transitive acyclic digraphs are the same as finite posets: p -> q if and only if p < q.

Zelinka had finite realizations for some posets: the digraph with p sources, q sinks and all arcs between them, acyclic tournaments, and all posets with at most 3 points. He also showed that a digraph with a finite realization keeps one when a point is added that receives arcs from all others, or sends arcs to all others. These are the cases of Theorem 1 below where P has two points and one of the parts is a single point (Arch. Math. (Brno) 23 (1987) 69-70, Theorems 2 and 3). The other sources are in STATEMENT.md.

## 1. Posets have finite realizations

**Theorem 1.** Let P be a finite poset, and for every p in P let H_p be a digraph with a finite realization G_p. Let P[H_p] be the disjoint union of the H_p together with all arcs from H_p to H_q for p < q. Then P[H_p] has a finite realization.

*Proof.* Let G_p* be G_p with one more vertex, written *, which no arc enters and which has the same out-neighbours as some fixed vertex of G_p. For every vertex u of G_p*, the set N+(u) lies in G_p and induces a copy of H_p.

Let V be the product of the vertex sets of all G_p*. For y in V, p in P and u in N+(y_p) let y[p,u] be the element of V with

- coordinate p equal to u,
- coordinate q equal to * for all q < p,
- all other coordinates as in y.

The arcs of G are y -> y[p,u], for all such y, p, u. We fix y and show that N+(y) induces P[H_p], where y[p,u] stands for the point u of the copy N+(y_p) of H_p.

*Different vertices.* The y[p,u] are different from y and from each other, so G has no loops, and N+(y) has one vertex for each point of P[H_p]. Indeed y[p,u] differs from y in coordinate p, because u is not y_p. Let (p,u) and (q,w) be different. If p = q, the vertices y[p,u] and y[q,w] differ in coordinate p. If p != q, we may assume that p < q does not hold. Then coordinate p of y[q,w] is y_p, and that of y[p,u] is u.

*Arcs that must be there.* Let p < q and w in N+(y_q). Coordinate q of y[p,u] is y_q, so y[p,u][q,w] is defined. It equals y[q,w]: all coordinates below q become *, among them p and all below p. Now let p = q and let u -> w be an arc with w in N+(y_p). Then y[p,u][p,w] = y[p,w].

*No other arcs.* Suppose y[p,u][r,t] = y[q,w] with (p,u) different from (q,w).

If r != q, look at coordinate q. On the right it is w, which is neither * nor y_q. On the left it is *, or the coordinate q of y[p,u], which is *, or y_q, or, if q = p, u. So q = p and w = u, which was excluded.

So r = q, and then t = w. If p = q, then w is an out-neighbour of coordinate p of y[p,u], that is, u -> w. If p != q and p < q does not hold, then coordinate p is u on the left and y_p on the right, which is impossible. So p < q. QED

**Remark.** If no G_p has two opposite arcs, then G has none. Let y[p,u][r,t] = y. If r = p, then t = y_p, so y_p -> u -> y_p; here y_p is not *, as no arc enters *, so G_p has opposite arcs. If r != p, coordinate p on the left is u or *. It is not u, since u != y_p. So it is * and p < r; but coordinate r on the left is t, an out-neighbour of the coordinate r of y[p,u], which is y_r, so it is not y_r.

**Corollary (Zelinka's problem: yes).** *Every finite transitive acyclic digraph has a finite realization, in which no two arcs are opposite. This holds in particular for every finite acyclic digraph of height 1.*

*Proof.* A digraph with one point is realized by a directed triangle. Take P for the digraph and all H_p with one point. G then has 4^n vertices, where n is the number of points. In a digraph of height 1 no two arcs follow each other, so it is transitive. If H is connected and a connected realization is wanted, take a component of G: with a vertex it has all its out-neighbours. QED

## 2. A digraph of height 2 can have none

**Theorem 2.** The acyclic digraph H with the points j, k, k', a, b, c and the arcs

    j -> k, k', a, b      k -> a, b, c      k' -> b, c

has no realization, finite or infinite.

*Proof.* The pairs of points without an arc are jc, kk', k'a, ab, ac, bc. From this list:

(i) {a, b, c} is the only set of three points without arcs between them.

(ii) Let D be the subgraph induced by {k, k', a, b}; its arcs are k -> a, k -> b, k' -> b. Every map from D to H that is one-to-one and keeps arcs and non-arcs sends k to k. Indeed the pairs without an arc in D form the path k, k', a, b. So the image is an induced path x1, x2, x3, x4 in the graph of pairs without an arc of H, with x1 -> x3, x1 -> x4 and x2 -> x4. This graph has the edges jc, kk', k'a, ab, ac, bc, so its induced paths with four points are k k' a b, k k' a c, k' a c j and their reversals. The path k' a c j fails, as there is no arc from k' to j. The reversals start with b, c or j; b and c have no out-neighbours, and j c a k' fails, as there is no arc from c to k'.

Let G realize H. Take a vertex v, let y be its out-neighbour in the role of j and x the one in the role of k. Then y -> x. The four vertices of N+(v) in the roles k, k', a, b are those of N+(v) that lie in N+(y). Send each of k, k', a, b to the role that the vertex with this role in N+(v) has in N+(y). This is a map from D to H. It is one-to-one and keeps arcs and non-arcs, because N+(v) and N+(y) both induce their subgraphs in G. By (ii) it sends k to k, so x has the role k also in N+(y).

So N+(x) contains the three vertices in the roles a, b, c of N+(v), and also the three in these roles of N+(y). Both are sets of three vertices without arcs between them, and by (i) N+(x), a copy of H, has only one such set. So they are equal. But the vertex in the role c of N+(v) is not in N+(y), since there is no arc from j to c. This is a contradiction. QED

## 3. What is checked by program

check_lemmas.py compares the arcs inside N+(y) with those in the proof of Theorem 1 for all posets with at most 4 points and one-point parts, and for posets with at most 3 points and some other parts; and it checks (i) and (ii). verify.py checks the 15 realizations for connected posets with at most 4 points from the definition, and shows without use of (i) and (ii) that the digraph of Theorem 2 has no realization.
