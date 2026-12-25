# Written proof: small claw-free subcubic graphs and (1,1,3,3,4)-packing colourings

Everything marked **[program]** is recomputed by `verify.py`; everything else rests on the text below, which was reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review: no error found) and by no person. `check_lemmas.py` tests the statements on small cases from the definitions.

## 0. Definitions

Graphs are finite and simple; *multigraphs* may have parallel edges and loops, and a loop adds 2 to the degree. *Subcubic*: maximum degree at most 3. *Claw-free*: no induced K_{1,3}. d_G is the distance in G, infinite between components.

A **colouring** of G is a triple (A, B, C) of pairwise disjoint vertex sets such that distinct vertices of A are at distance > 3, distinct vertices of B are at distance > 3, distinct vertices of C are at distance > 4, and G − (A ∪ B ∪ C) is bipartite. Write T_A = T_B = 3, T_C = 4 and S = A ∪ B ∪ C; vertices outside S are *free*. G has a colouring exactly when it has a (1,1,3,3,4)-packing colouring: the two 1-packings are the two sides of the bipartite graph. A **forest colouring** is a colouring for which G − S is a forest.

T(H) is the triangle expansion of a multigraph H: a triangle for each vertex and a link for each edge. T(K_4) has 12 vertices.

**Theorem.** Let G be a connected claw-free subcubic graph with at most 36 vertices and without a colouring. Then G is T(K_4), or one of the four graphs of order 36 in `result.json`. These five graphs have no colouring.

So the least order of a connected claw-free subcubic graph other than T(K_4) without a colouring is 36, and exactly four graphs have that order.

*Remarks.* "Connected" cannot be left out: a graph has a colouring if and only if each component has one, so T(K_4) with an isolated vertex has none, and it has 13 vertices. Nothing else is left out: vertices of degree 0, 1 and 2, bridges, diamonds and K_4 (which has a colouring) are all covered. That T(K_4) and T(R_3), which is one of the four, have no colouring is in the source, Romaniello, arXiv:2610.33803v1 (T(R_3): Theorems 1.2 and 4.3; T(K_4): Theorem 5.1, through Theorem 4.2).

## 1. Structure

**Lemma 1.** Let G be connected, claw-free, subcubic, with all degrees at least 2 and G ≠ K_4. Then the vertex set of G splits into *units* of three kinds: a *path vertex* p, which has degree 2 and lies in no triangle; a *triangle* that shares no vertex with another triangle; a *diamond* K_4 − e, an induced subgraph, which contains two triangles and no vertex of any other triangle. Call an edge between two units a *link*. Each corner of a triangle and each of the two degree-2 vertices (*terminals*) of a diamond is in at most one link; the other two vertices of a diamond (*centres*) are in none; a path vertex is in exactly two links, which go to different vertices.

*Proof.* If v has degree 3 then two of its neighbours are adjacent, as G has no claw; so v is in a triangle, and a vertex in no triangle has degree 2. Let two different triangles share a vertex v. If they shared only v, then v would have degree 4. So they share an edge bc; call them abc and bcd. If ad is an edge, then a, b, c, d all have degree 3 and G = K_4. Otherwise a, b, c, d induce a diamond, and b, c have all their neighbours in it. Suppose a third triangle contains one of a, b, c, d. A triangle that contains b lies in {b} ∪ N(b) = {a, b, c, d}, and there abc, bcd are the only triangles; the same holds for c. A triangle that contains a but not b or c consists of a and two neighbours of a other than b, c, but a has at most one. The same holds for d. So the units are disjoint, and they cover V(G). The numbers of links follow from the degrees. ∎

A *port* of a unit is a vertex that is in a link (a path vertex counts as two ports, one for each link). We name units by a letter: p for a path vertex, t for a triangle with exactly two links, D for a diamond with exactly two links. A triangle with three links is *full*. A triangle with one link is an *end triangle* t', a diamond with one link is an *end diamond* D'.

A *word* over {p, t, D} stands for a *string*: its units in this order, consecutive ones joined by a link between ports. If u, v are distinct vertices of a graph K, then K[u, w, v] is the graph made from K and the string w by adding a link from u to the first port of w and one from the last port to v; for the empty word ε it is K + uv, and is used only when uv is not an edge of K. The *through length* θ(w) is the distance from u to v along the string when K has no edges; so θ(ε) = 1, p adds 1, t adds 2, D adds 3. The word w read backwards gives the same graphs with u and v exchanged.

A *pendant piece* (P, r) is a graph P with a vertex r; K[u, P] is K and P joined by the link ur.

## 2. Exchange of strings and of pendant pieces

Fix a word w ≠ ε and a colouring (A, B, C) of the string w alone, with ports l (joined to u) and l' (joined to v). For x in the string put d(u, x) = 1 + d_w(l, x) and d(x, v) = 1 + d_w(x, l'). Its *profile* consists of

- for X ∈ {A, B, C}: a_X = min d(u, x) over x ∈ X, but at most T_X + 1; b_X = min d(x, v), but at most T_X + 1; c_X = min of d(u, x) + d(x', v) over distinct x, x' ∈ X, but at most T_X (minima over empty sets are the given bound);
- the *joint* j: 0 or 1 if l and l' are free and in the same component of the free part, according to the parity of the number of edges of a free path from l to l' (well defined, as the free part is bipartite; adding the two links does not change it); "none" otherwise.

The word ε has the single profile with a, b, c at their bounds and j = 1. A profile π' is *at least as good as* π if all a, b, c of π' are at least those of π, and j' = none or j' = j. The same definitions are used for any graph s with two chosen vertices l, l' in place of the string w (needed once, for Lemma 4(b)). For a word w ≠ ε and a word w_0 we say that w **dominates** w_0 if θ(w) ≥ θ(w_0) and for every colouring of the string w_0 there is a colouring of w whose profile is at least as good.

**Lemma 2.** Let w dominate w_0, let K be any graph and u ≠ v vertices of K, not adjacent if w_0 = ε. If K[u, w_0, v] has a colouring, then so has K[u, w, v].

*Proof.* (Of w only the two ports are used, so the proof holds for the graph s of Lemma 4(b) as well.) Let G_0 = K[u, w_0, v], G = K[u, w, v], let (A_0, B_0, C_0) be a colouring of G_0. Its restriction to the string w_0 is a colouring of the string: distances inside the string alone are at least those in G_0. Choose a colouring of the string w with a profile π at least as good as the profile π_0 of that restriction, and let X be the union of X_0 ∩ V(K) and the class X of the string, for X = A, B, C. We check that (A, B, C) is a colouring of G.

*Distances.* Let x ≠ x' be in the same class X; we need d_G(x, x') > T_X.

(i) Both in K. A shortest path in G either stays in K, or passes the whole string once, since the string is attached only at u and v by one link each. In the first case d_G(x, x') = d_K(x, x') ≥ d_{G_0}(x, x') > T_X. In the second, d_G(x, x') = d_K(x, u) + θ(w) + d_K(v, x'), up to exchanging x and x'. As θ(w) ≥ θ(w_0) this is at least the length of a walk from x to x' in G_0, so more than T_X.

(ii) x in K, x' in the string. A shortest path from x to x' enters the string through u or v for the last time and then stays in it; before that it stays in K, for to pass the string and come back it would have to use a port of the string twice. So d_G(x, x') = min(d_K(x, u) + d(u, x'), d_K(x, v) + d(x', v)). If d(u, x') ≥ T_X + 1 the first term is large enough. Otherwise a_X(π) ≤ T_X, so a_X(π_0) ≤ a_X(π) ≤ d(u, x') ≤ T_X, and there is a vertex y of X_0 in the string w_0 with d(u, y) = a_X(π_0). Then d_K(x, u) + d(u, x') ≥ d_K(x, u) + d(u, y) ≥ d_{G_0}(x, y) > T_X. The second term is treated in the same way with b_X.

(iii) Both in the string. A shortest path stays in the string, where the distance is more than T_X, or leaves it at one end and comes back at the other, and then its length is d(u, x) + d_K(u, v) + d(x', v), up to exchanging x and x', with d_K(u, v) ≥ 1. If d(u, x) + d(x', v) ≥ T_X this is more than T_X. Otherwise c_X(π_0) ≤ c_X(π) ≤ d(u, x) + d(x', v) < T_X, so there are distinct y, y' ∈ X_0 in the string w_0 with d(u, y) + d(y', v) = c_X(π_0), and the length is at least d(u, y) + d_K(u, v) + d(y', v) ≥ d_{G_0}(y, y') > T_X.

*Bipartite.* A cycle of free vertices of G lies in K, or in the string, or consists of a free path from u to v in K, and a free path through the string. The first two are even. In the third case the joint j(π) is not none, hence the joint of π_0 is the same (0 or 1), so in G_0 there is a free path from u to v through w_0 whose length has the same parity (for w_0 = ε the edge uv, which has length 1 and joint 1; for a nonempty word the free path in the string and two links). Together with the same path in K it is a closed walk of free vertices of G_0, so its length is even, and so is the length of the cycle in G. ∎

For a pendant piece (P, r) the *profile* of a colouring of P is (a_A, a_B, a_C), with a_X = min(T_X + 1, 1 + min d_P(r, x) over x ∈ X). (P, r) *dominates* (P_0, r_0) if for every colouring of P_0 there is one of P with all a_X at least as large.

**Lemma 3.** Let (P, r) dominate (P_0, r_0), and let u be a vertex of a graph K. If K[u, P_0] has a colouring, then so has K[u, P].

*Proof.* As for Lemma 2, but simpler: the link is a bridge, so distances within K and within P do not change, d(x, x') = d_K(x, u) + d(u, x') for x in K and x' in P, and every cycle lies in K or in P. ∎

**Lemma 4 [program].** (a) In Table 1 each word dominates the shorter word beside it, and so do the reversed words. (b) Let s be a triangle with corners x, y, z and an end triangle joined to z; as a string with first port x and last port y, s dominates t (both have through length 3). (c) In Table 2 each pendant piece dominates the one beside it. Here t' and D' are a triangle and a diamond with root a corner and a terminal, wt' is the string w followed by an end triangle, and L(w) is a triangle with corners x, y, z, root z, and the string w from x to y.

| Table 1: word | dominates |
| --- | --- |
| pp | ε |
| pt (and tp) | t |
| pDp | D |
| Dt (and tD) | tt |
| pDDp | DD |
| DDD | t |
| tttt | tt |
| DDpD (and DpDD) | t |

| Table 2: piece | dominates |
| --- | --- |
| D', pt', tt', Dt' | t' |
| L(pp), L(t), L(D), L(Dp), L(DDp), L(DpD), L(ttt) | t' |
| L(DD) | L(tt) |

`verify.py` lists all colourings of each string and compares profiles as defined above. L(w) and L(w reversed) are isomorphic. In each row the word or piece has more vertices than the one it dominates.

**Lemma 5 [program].** Let W be the set of the 12 words ε, p, t, D, Dp, pD, tt, DD, DDp, pDD, DpD, ttt. A word that contains none of the words of the first column of Table 1, nor a reversed one, as a factor (a block of consecutive letters) is in W.

*Proof.* Check all words of at most 4 letters: those without such a factor are the 12 listed, and they have at most 3 letters. A longer word contains a factor of 4 letters, and this contains one of the listed factors. ∎

## 3. Reduction

Let 𝓛 be the set of T(K_4) and the four recorded graphs. Suppose the Theorem fails, and let G be a connected claw-free subcubic graph without a colouring, |V(G)| ≤ 36, G ∉ 𝓛, with the least number of vertices. We use:

(R) *If G' is a connected claw-free subcubic graph with fewer vertices than G, such that a colouring of G' gives one of G, then G' = T(K_4).* For G' has no colouring, so G' ∈ 𝓛 by the choice of G, and |V(G')| < 36.

When a string or a piece is exchanged as in Lemmas 2 and 3, the new graph G' is connected and subcubic, and it is claw-free: a vertex of K keeps its degree and its neighbours in its own unit, so a vertex of degree 3 of K, which has two adjacent neighbours in its unit, keeps them; and a vertex of degree 3 in the new string is in a triangle of its unit. It is simple when u ≠ v and, if ε is put in, u and v are not adjacent in K. T(K_4) is cubic and has no two triangles with a common edge. A string that contains p or t has a vertex of degree 2 in G' (the path vertex, or the third corner of the triangle), a string that contains D has two triangles with a common edge, and so have the pieces t' and L(tt) a vertex of degree 2. So G' = T(K_4) can occur only when pp is replaced by ε.

**Lemma 6.** G has no vertex of degree at most 1, G ≠ K_4, G has a full triangle, G has no end triangle and no end diamond.

*Proof.* A single vertex has a colouring. Let x have degree 1. G − x is connected, claw-free, subcubic, and a colouring of G − x is one of G: x is not on a path between two other vertices, and as a new vertex of degree at most 1 in the free part it is on no cycle. By (R), G − x = T(K_4), which is impossible, since the neighbour of x has degree at most 2 in G − x. K_4 has a colouring **[program]**. So Lemma 1 applies.

*No end units.* Let e be an end unit, g the vertex outside e to which it is linked. If e is a diamond, exchange D' for t' (Table 2, K = G − e, u = g). By (R) this is impossible. So all end units are triangles. Let U be the unit of g. If U has two links it is p, t or D, and U with e is one of the pieces pt', tt', Dt', joined by a link to a vertex of the rest K = G − U − e; exchange it for t', contradiction. If U has one link, then G consists of two triangles and a link, and has a colouring **[program]**. So U is a full triangle x, y, z with g = z. Let x and y be linked to u and v. The links from x and y go out of U, and not to e, whose only link goes to z; so u, v ∈ K = G − U − e. If u = v, then u has two links, so it is a path vertex; but x, y, u is a triangle, contradiction. So u ≠ v, and U with e is the string s of Lemma 4(b) between u and v. Exchange it for t; contradiction by (R).

*A full triangle.* Suppose there is none. By what was shown each unit has 0 or 2 links. A unit with 0 links is all of G, which is then a triangle or a diamond, and these have colourings **[program]**. So all units have two links and G is a *ring*: units U_1, …, U_m in cyclic order, consecutive ones linked, m ≥ 2 (a link joining the two ports of one unit would be a parallel edge or give K_4). For m ≤ 5 every ring has a colouring **[program:** all words of 2 to 5 letters closed to a ring; the words pp, pt, tp do not give a ring of two units, as they would give a parallel edge or another triangle, and ppp gives a triangle, not a ring of three path vertices**]**. If m ≥ 6, four consecutive units contain a factor f of Table 1 (Lemma 5). Let u, v be the ports before and after f; they lie in different units, and at least two units are outside f. If f is pp, at least four units are outside f, so u and v are not adjacent. Exchange f for the shorter word. If the new graph G' has no colouring, G' = T(K_4), which is no ring; contradiction. ∎

**Lemma 7.** There is a connected cubic multigraph H such that G arises from T(H) by putting the word tt into each link that comes from a loop and a word of W into each other link. (For a loop the link itself, which would join two adjacent corners, is not drawn; only the word tt between the two corners is.)

*Proof.* The full triangles of G are the vertices of H. Start at a corner of a full triangle and follow its link: we pass units with two links, and as G is finite and has no end units (Lemma 6) we come to a full triangle. So the units with two links form *chains* between corners x ≠ y of full triangles, each with a word w; the chains are the edges of H, and H is cubic. H is connected as G is. We number a chain x, U_1, …, U_m, y.

*Exchange inside a chain.* Let f be a factor of w listed in Table 1 (or reversed), and let u and v be the vertices to which f is linked, u on the side of x and v on the side of y. So u is x or in a unit before f, v is y or in a unit after f, and u ≠ v. Suppose f = pp and u, v are adjacent. They are not adjacent by a link: the links at u go to f and, if u is a path vertex, to the vertex before u in the chain, which is x or in a unit before f. So they are in the same unit, which is only possible if u = x, v = y are corners of the same full triangle and w = pp. Except in this case f can be exchanged for the shorter word (if x and y are corners of the same full triangle, as with the word ppp, the new graph may have a diamond in place of that triangle; it is still simple, connected, subcubic and claw-free, which is all that (R) needs), and by (R) this is only possible if f = pp and G' = T(K_4). Then G is T(K_4) with an edge uv replaced by a path u, p_1, p_2, v. If uv were an edge of a triangle uvz of T(K_4), then u would be adjacent in G to p_1, to z and to a vertex in another triangle, no two of them adjacent, a claw. So uv is a link of T(K_4), and G has a colouring **[program:** each of the six links**]**, contradiction. Hence, by Lemma 5, every word w is in W, except that w = pp is possible if x and y are corners of the same full triangle.

*Loops.* Let x and y be corners of the same full triangle Q = xyz. Then w ≠ ε, because xy is already an edge, and w ≠ p, because Q shares no vertex with another triangle. The link at z leads to a vertex g outside Q; it is outside the chain too, because the links of the units of the chain are used up in it. So G consists of the pendant piece (L(w), z), joined to g, and of the rest K. By the above w is pp or one of t, D, Dp, pD, tt, DD, DDp, pDD, DpD, ttt. For w ≠ tt exchange L(w) for t' or, if w = DD, for L(tt) (Table 2; L(pD) ≅ L(Dp), L(pDD) ≅ L(DDp)); this contradicts (R). So w = tt. ∎

If H has f vertices and ℓ loops, G has 3f + 6ℓ + Σ |w| vertices, where |w| is the number of vertices of the string w and the sum is over the edges that are not loops. As |V(G)| ≤ 36, f ≤ 12, and f is even because H is cubic.

## 4. The finite check

**Lemma 8 [program].** `multigraphs.txt` holds exactly one multigraph from each isomorphism class of connected cubic multigraphs on 2, 4, 6, 8, 10 and 12 vertices (2, 5, 17, 71, 388 and 2592 of them).

*Proof.* The program checks that each one is cubic and connected and that their canonical forms differ, so they are pairwise non-isomorphic. It remains to see that none is missing. Give each of n vertices three labelled half-edges and consider all perfect matchings on the 3n half-edges whose multigraph is connected. The group of order n!·6^n that permutes the vertices and the three half-edges at each vertex acts on them, and the orbits are the isomorphism classes. The stabiliser of a matching with multigraph H has order |Aut(H)| · Π m_ij! · Π 2^{ℓ_i} ℓ_i!, where Aut(H) is the group of vertex permutations that keep all multiplicities, m_ij is the number of edges between i and j, and ℓ_i the number of loops at i. So the sum over all classes of 1/(order of the stabiliser), times n!·6^n, is the number c_n of connected matchings. With t_n = (3n − 1)!! matchings in all (0 for odd n), c_n = t_n − Σ_{k=1}^{n−1} C(n−1, k−1) c_k t_{n−k}, by the size k of the component of vertex 1. The program finds that the sum over the list equals c_n; every term is positive, so no class is missing. ∎

The canonical form: refine the colouring of the vertices by the number of loops until it is stable, choose a class with more than one vertex, single out each of its vertices in turn, and repeat; take the smallest of all edge lists obtained. Every choice made is described in terms of the colouring and the multiplicities only, and nothing is pruned; so renumbering H by a permutation permutes the numberings obtained, and the smallest list does not depend on the numbering of H. Two obtained numberings with the same list differ by an automorphism, and an automorphism carries an obtained numbering to an obtained numbering with the same list. So the numberings that give the smallest list are one for each automorphism. (The program also checks that each one found is an automorphism and that they are distinct. An automorphism that was missed, or a pair of isomorphic multigraphs that was not noticed, would make the sum in Lemma 8 too large.)

**Lemma 9 [program].** Let H be a connected cubic multigraph, and let each edge of H that is not a loop get one of the words ε, t, D, tt, DD, ttt, and each loop the word tt. If the resulting graph has at most 36 vertices, then it has a forest colouring, or it is T(K_4) or one of the four recorded graphs.

*Proof.* The six words read the same backwards, as graphs with two ports, and the corners of a triangle are interchangeable, so the graph depends only on the words on the edges (for parallel edges only on the multiset of their words), and automorphisms of H give isomorphic graphs. The program goes through one assignment from each orbit of Aut(H) (38,467 in all) and checks the recorded forest colouring from the definition. ∎

*End of the proof of the Theorem.* Let G, H be as in Lemma 7, and let G° be the graph in which every p is deleted from every word on an edge that is not a loop. The words of W become ε, t, D, tt, DD or ttt, so Lemma 9 applies to G°, which has at most 36 vertices. G arises from G° by subdividing links.

If G° has a forest colouring, the same three sets are a colouring of G: subdividing edges does not shorten distances between old vertices, and the free part is still a forest: the new vertices are free, a new vertex between two free vertices subdivides an edge of the forest, and one with a neighbour in S has degree at most 1 in the free part. Contradiction.

If G° is one of the four recorded graphs, it has 36 vertices, so G = G° ∈ 𝓛, contradiction.

If G° = T(K_4), then H = K_4, because H is determined by the full triangles and their links, and every word is ε or p, because these are the only words of W that become ε. If all are ε then G = T(K_4) ∈ 𝓛. In the other 63 cases G has a colouring **[program]**. Contradiction.

It remains to see that the five graphs have no colouring.

**Lemma 10.** Let G be a graph whose vertex set is the disjoint union of triangles Q_1, …, Q_m that are all the triangles of G, where every vertex has at most one neighbour outside its triangle. If G has a colouring, then it has one with exactly one vertex of S in each Q_i.

*Proof.* Each Q_i meets S, as the free part is bipartite. Keep one vertex of S in each Q_i and free the others. The distance conditions still hold. The free part now has two vertices in each Q_i, so its edges form two matchings, one of edges within the triangles and one of edges between them, and a union of two matchings is bipartite. ∎ (This is the argument of Romaniello, arXiv:2610.33803, proof of Theorem 4.2.)

**[program]** The five graphs satisfy the hypothesis, and no choice of one vertex and one of the classes A, B, C in each triangle satisfies the distance conditions; the program goes through all choices by backtracking. It also checks that the four recorded graphs are connected, claw-free, subcubic, have 36 vertices and are pairwise non-isomorphic. ∎

## 5. What is not covered by a program, and a second route

By hand only: the equivalence in Section 0, Lemma 1, Lemmas 2 and 3 (that domination allows an exchange), the last step of Lemma 5, the reduction in Section 3, the counting argument in Lemma 8, the choice of one assignment per orbit in Lemma 9, the end of the proof (a forest colouring survives when links are subdivided; G° = T(K_4) forces H = K_4), and Lemma 10. They were reviewed by account D on another model (RESULT.md, Review) and by no person.

`direct.cpp` avoids Lemmas 2 to 10. By Lemma 1 every connected claw-free subcubic graph with minimum degree at least 2, other than K_4, is a ring, a single unit, or comes from a connected loopless multigraph M with all degrees 1 or 3 on m ≥ 2 vertices: a vertex of degree 3 becomes a full triangle; a vertex of degree 1 becomes an end triangle, an end diamond, or a full triangle two corners of which are joined by a string (a loop); and each edge gets any word over {p, t, D}. (If there is no full triangle and no end unit, G is a ring or a single unit, as in the proof of Lemma 6. Otherwise contract each full triangle and each end unit to a vertex and each chain between them to an edge, and remove the loops. A full triangle has at most one loop, since it has three links, and the link at its third corner then leads to another vertex; so m ≥ 2.) As each vertex of M uses at least 3 vertices of G, m ≤ 12 for order at most 36. The program builds all of these, many of them several times, and looks for a (1,1,3,3,4)-packing colouring as defined, with five classes. The multigraphs come from nauty (geng, multig). Minimum degree 1 needs only the first lines of the proof of Lemma 6. It was completed for all orders up to 32, not for 33 to 36, and found only T(K_4); details are in RESULT.md.
