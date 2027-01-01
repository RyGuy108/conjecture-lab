# Proof: how many edges make every connected graph solvable in merging peg solitaire

The question is from J. Engbers and R. Weber, "Merging peg solitaire on graphs", Involve 11 (2018) 53-66, doi:10.2140/involve.2018.11.53, p. 66.

**Game.** G is a finite simple connected graph. At the start every vertex but one holds a peg. If y is empty and x, z are two different neighbours of y that hold pegs, then x and z may be *merged into y*: the pegs on x and z go away and y gets a peg. So each move takes one peg away. A vertex y is a *good start* of G if one can go from "a peg on every vertex but y" to a position with exactly one peg. G is *solvable* if it has a good start.

For n >= 7 let f(n) = C(n-6,2) + 7, and let X_n be the graph with n vertices that consists of a clique on n - 6 vertices, a path v0 w1 w2 w3 w4 where v0 is in the clique and w1, ..., w4 are not, and two more vertices a, b that are joined only to w4. It is connected and has C(n-6,2) + 6 = f(n) - 1 edges.

**Theorem.** Let n >= 10. Every connected graph with n vertices and at least f(n) edges is solvable, and X_n is not solvable. So f(n) = C(n-6,2) + 7 is the least k >= n - 1 such that every connected graph with n vertices and k edges is solvable. For n = 4, ..., 9 the least k is 4, 5, 6, 7, 9, 11.

(For k < n - 1 there is no connected graph with n vertices and k edges, so the question is about k >= n - 1. Section 2 shows that for every k with n - 1 <= k < f(n) some graph is not solvable.)

**Kind of proof.** The step from n - 2 to n (sections 4 to 6) is a written argument for all n >= 16. The cases n <= 15, the start of the induction and some finite lists for 16 <= n <= 20 are computations. Section 7 lists them all and says which ones run in CI. The theorem rests on them.

## 1. Notation and simple facts

N(v) is the set of neighbours of v, and miss(v) = n - 1 - deg(v) is the number of vertices that v is not joined to, v itself not counted. e(G) is the number of edges. [A] is 1 if A is true and 0 if not. G - {x, p} is G without the vertices x and p. *Spanning* means: on all vertices of G.

**Subgraphs.** A play on a connected spanning subgraph of G is a play on G. So a good start of the subgraph is a good start of G.

**Count modulo 3.** Let G be bipartite with classes A and B. A merge into a vertex of A changes (pegs in A) - (pegs in B) by 1 + 2 = 3, and a merge into B by -3. So this number modulo 3 never changes, and it is 1 or -1 when one peg is left. (This is the first step in the proof of Theorem 2.10 of Engbers and Weber. That theorem is on K_(m,n), but the step uses only the two classes.) So a start y in A is no good start if |A| - 1 - |B| is divisible by 3. Such a start is called *excluded*, and likewise for y in B. In a graph that is not bipartite no start is excluded.

**Return rule.** Let x, u be in N(y) and p in N(u), with x, u, p, y all different. If y is a good start of G - {x, p}, then y is a good start of G.
*Proof.* Begin with y empty. Merge x and u into y. Now x and u are empty. Merge p and y into u. Now exactly x, p and y are empty. Go on as in G - {x, p}. QED

If G - {x, p} is connected and G is bipartite with y in A, then x, u are in B and p is in A. So the rule takes one vertex from each class, and y is excluded in G - {x, p} exactly if it is excluded in G.

**Cut vertices.** A connected graph with n >= 2 vertices and at least k cut vertices has at most C(n-k,2) + k edges.
*Proof.* It has at most n - 2 cut vertices, so k <= n - 2. Induction on k; k = 0 is clear. For k >= 1 take a block that contains only one cut vertex c, and remove its other b >= 1 vertices. This removes at most C(b+1,2) edges. What is left is connected, has m = n - b >= 2 vertices, and every cut vertex of G other than c is still one, so there are at least k - 1. So e(G) <= C(b+1,2) + C(m-k+1,2) + k - 1. The two numbers b + 1 and m - k + 1 are at least 2 and have the sum n - k + 2. As C(.,2) is convex, the sum of the two binomials is largest if one of the numbers is 2, and then it is 1 + C(n-k,2). QED
The bound is convex in k. So for 6 <= k <= n - 2 it is at most the larger of C(n-6,2) + 6 and n - 1. For n >= 14 both are smaller than f(n). So **a connected graph with n >= 14 vertices and at least f(n) edges has at most 5 cut vertices.**

**Statement R(n).** If G is connected with n vertices and at least f(n) edges, and y is a vertex with miss(y) <= 7 that is not excluded, then y is a good start of G.

In R(n) it is enough to look at graphs with exactly f(n) edges. Take a spanning tree that contains all edges at y, and if G is not bipartite, one more edge of G that closes an odd cycle with this tree. This connected graph has at most n edges, f(n) >= n for n >= 14, and y is excluded in it only if it is excluded in G. So we can delete edges of G that are not in it until f(n) are left.

## 2. The lower bound: X_n is not solvable for n >= 7

Let K be the clique and T = {w1, w2, w3, w4, a, b}. We record a position by the set P of the pegs in T and by the state of K: *full* (a peg on every vertex of K), *empty* (no peg in K) or *active* (anything else). The only edge between K and T is v0 w1. So every move is of one of these kinds.

- (i) Two pegs in T are merged into a vertex of T.
- (ii) The pegs on v0 and w2 are merged into w1. K was not empty, and afterwards it is active or empty.
- (iii) The pegs on w1 and on a vertex of K are merged into v0. Before and after this K is active.
- (iv) Two pegs in K are merged into a vertex of K. Before and after this K is active.

Give the player more freedom: (ii) is allowed whenever K is full or active, w2 has a peg and w1 has none, and the player may choose whether K is active or empty afterwards; (iii) is allowed whenever K is active and w1 has a peg. Move (iv) does not change what we record. A play begins with P = T and K active, or with P equal to T without one vertex and K full. (For n = 7 and the start v0, K = {v0} is empty and no move is possible. This play is over with 6 pegs.) At the end with one peg, either P is empty and K is active, or P has one element and K is empty. (P is not empty as long as K is full, because then every move puts a peg on a vertex of T or changes the state of K, and at the start P is not empty.)

A search through all records (P, state) finds at most 18 for each of the seven starts, and no end with one peg. check_lemmas.py does this search. So X_n is not solvable. verify.py checks this for n = 7, ..., 13 by searching all positions of the real game.

If n - 1 <= k <= f(n) - 1, take edges away from X_n without losing the connection until k are left. By the first fact of section 1 this graph is not solvable. So the least k in the theorem is at least f(n) for every n >= 7.

## 3. Small cases by computer

**Lemma 1.** (a) Let G be connected and not solvable. Then there are connected graphs G_(n-1), ..., G_m = G on the same vertices, none of them solvable, where G_e has e edges, G_(n-1) is a tree and G_(e+1) is G_e with one more edge.
(b) Let G be connected and not bipartite, and let y be a vertex that is not a good start. Then there is a spanning tree S of G that contains all edges of G at y, and there are connected graphs G_n, ..., G_m = G that are not bipartite and in which y is not a good start, where G_n is S with one more edge between two vertices at distances from y in S of the same parity, and G_(e+1) is G_e with one more edge that is not at y.
(c) Let G be connected and bipartite, and let y be a vertex that is not excluded and not a good start. Then there is a spanning tree S of G that contains all edges at y, and there are graphs S = G_(n-1), ..., G_m = G in which y is not excluded and not a good start, where G_(e+1) is G_e with one more edge that joins the two classes and is not at y.

*Proof.* Take a spanning tree, in (b) and (c) one that contains all edges at y. In (b) G has an edge between two vertices on the same side of the 2-colouring of S, because G is not bipartite, and it is not at y. Add it. Then add the other edges of G one at a time. All these graphs are connected spanning subgraphs of G, so by section 1 none has a good start in (a), and y is not a good start in (b) and (c). The classes stay the same in (c). QED

So all connected graphs on n vertices without a good start are found by beginning with all trees, adding single edges, and keeping, up to isomorphism, the graphs that a full search of all positions shows to be without a good start. When a list is empty, there is nothing with more edges. The same works for the pairs (G, y) in (b) and (c), up to isomorphisms that fix y. These lists are short, so this is much faster than going through all graphs. Two programs were written for it, growth.cpp and growth_check.cpp, and for n <= 11 also verify.py.

**Computation 1.** The largest number of edges of a connected graph with n vertices that is not solvable, and the number of such graphs with this number of edges, up to isomorphism:

| n | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| most edges | 3 | 4 | 5 | 6 | 8 | 10 | 12 | 16 | 21 | 27 | 34 | 42 |
| graphs | 1 | 1 | 2 | 3 | 1 | 2 | 3 | 2 | 1 | 1 | 1 | 1 |

So the least k is one more, which proves the theorem for n <= 15: for n = 10, ..., 15 these are the numbers f(n). (If all connected graphs with k edges are solvable, so are all with more edges, because an edge that is not in a spanning tree can be deleted.) For n = 12, ..., 15 the one graph is X_n.

**Computation 2.** R(14) and R(15) hold. For n = 14, miss(y) <= 7 means deg(y) >= 6, and f(14) = 35. The pairs (G, y) in which y has degree at least 6, is not excluded and is not a good start have at most 34 edges if G is not bipartite and at most 25 if it is. For n = 15, deg(y) >= 7 and f(15) = 43: at most 42 and 34 edges.

From now on n >= 16.

## 4. A legal pair of vertices

Let n >= 16, let G be connected with n vertices and exactly f(n) edges, and let y be a vertex with miss(y) <= 7. Put

- N = N(y), r = |N|, W = the vertices outside N and y, mu = |W| = miss(y) = n - 1 - r. So mu <= 7, r >= 15 - mu >= 8.
- D2 = the vertices of W with a neighbour in N, T = W without D2, D = |D2|, tau = |T|, so D + tau = mu. (If W is not empty, D >= 1, because G is connected.)

For x in N and p not in {x, y} let S(x,p) = miss(x) + miss(p) + [x ~ p], where ~ means "is joined to". As deg(x) + deg(p) - [x ~ p] edges are lost, and f(n) - f(n-2) = 2n - 15,

    e(G - {x, p}) = f(n) - 2(n - 1) + S(x,p) = f(n-2) + S(x,p) - 13.

The pair (x,p) is *legal* if

- (L1) p has a neighbour in N other than x, or p is in N and x has a neighbour in N other than p;
- (L2) G - {x, p} is connected;
- (L3) S(x,p) >= 13, that is, e(G - {x, p}) >= f(n-2).

By (L1) the Return rule can be used: with x, u and p in the first case, and with the roles of x and p exchanged in the second. So for a legal pair, y is a good start of G if it is one of G - {x, p}. In G - {x, p} the number miss(y) is not larger than in G.

**Lemma 2.** Let s >= 2 vertices of a graph carry integers d(x) >= 0, and let h be an integer with d(x) + d(x') <= 2h - [x ~ x'] for every two of them. Let q be the number of pairs of them that are not joined. Then sum d(x) - q <= s(h - 1) + 1.
*Proof.* Suppose first that all d(x) <= h. The k vertices with d = h are pairwise not joined, so sum d - q <= s(h - 1) + k - C(k,2) <= s(h - 1) + 1. If d(x) = h + i with i >= 1, let m be the number of the others that are not joined to x. They have d <= h - i, the remaining ones have d <= h - i - 1, and q >= m. So sum d - q <= h + i + (s - 1)(h - i - 1) = s(h - 1) + 1 - (s - 2)i. QED

**Lemma 3.** There is a legal pair.

*Proof.* Suppose there is none. So S(x,p) <= 12 for every pair that satisfies (L1) and (L2).

**(A) Counting.** Let α be the number of pairs of vertices of N that are not joined, β the number of pairs between N and D2 that are not joined, and g(mu) = (mu - 5)(mu - 6)/2. For mu = 0, ..., 7 these are 15, 10, 6, 3, 1, 0, 0, 1. As no vertex of T has a neighbour in N, e(G) = r + C(r,2) - α + rD - β + e(W), where e(W) is the number of edges inside W. With n - 6 = r + mu - 5 we have f(n) = C(r + mu - 5, 2) + 7 = C(r,2) + r(mu - 5) + g(mu) + 7. So

    α + β = r(6 - tau) - 7 - g(mu) + e(W).                                                (1)

For x in N let d(x) be the number of vertices of N and D2, other than x, that x is not joined to. Then miss(x) = tau + d(x).

**(B) Thin components.** Let J be a component of the graph on W. All neighbours of J outside J are in N, and there is at least one. Call J *thin* if it has at most 2 neighbours in N.

*Every vertex of D2 in a thin J is a cut vertex of G.* Suppose p in J and D2 is not. At least r - 2 >= 6 vertices of N are not neighbours of J, and G has at most 5 cut vertices. So there is an x in N that is no neighbour of J and no cut vertex. Then (x,p) satisfies (L1), because p has a neighbour in N, which is not x. It also satisfies (L2): y is joined to the rest of N. Every other component of W has a neighbour in N other than x, because x is not a cut vertex. Every component of J - p has a neighbour in N, because p is not a cut vertex, and this neighbour is not x. Now p has at most |J| - 1 + 2 neighbours, so miss(p) >= n - 2 - |J|, and x is not joined to any vertex of J, so miss(x) >= |J|. So S(x,p) >= n - 2 >= 14, and (x,p) is legal. Contradiction.

*Cut vertices in D2.* For a cut vertex c in D2 let K_c be the set of the vertices that c separates from y. It is not empty. It contains no vertex of N (they are joined to y) and no vertex of D2 (they have a neighbour in N, and c is not in N). So K_c is a part of T, and its only neighbour outside is c. Let c and c' be two such vertices, and let C be a component of G - c inside K_c. C and c together are connected, do not contain c', and c has a neighbour in N. So c' does not separate C from y. This shows that K_c and K_(c') are disjoint. They are also not joined to each other, because every neighbour of K_c other than c is in K_c.

So a thin component contains a vertex c of D2 and the non-empty set K_c. It has at least 2 vertices and at least one edge, and at least one vertex in T. As mu <= 7, there are at most 3 thin components. Let ν be their number. Then ν <= tau, ν <= e(W) and 2ν <= mu.

*The sets U and N\*.* Choose one neighbour in N of each thin component. Let U be the set of the chosen vertices, u = |U| <= ν, and let N* be N without U. So |N*| = r - u >= 5. For two vertices x, x' of N* the graph G - {x, x'} is connected: a thin component keeps its neighbour in U, and any other component of W has at least 3 neighbours in N. So every pair in N* satisfies (L2).

**(C) Every pair x, x' in N\* satisfies (L1).** Suppose some pair does not. Then x and x' have no neighbours in N, except perhaps each other. Call the vertices of N* that are in such a pair *poor*. Let Z be the set of the poor vertices, z = |Z| >= 2, and R the set of the other vertices of N*. If a poor vertex v has a neighbour in N, this neighbour is its only one there, and it is poor. Let ω(v) be the number of vertices of D2 that v is not joined to. Then for v in Z

    miss(v) = r - 2 + tau + ω(v) + [v has no neighbour in N].

*(C1) R is not empty.* Let v be in R and w in Z. They are not joined, because w is joined to no vertex of N that is not poor. The pair (v,w) satisfies (L1), because v is not poor, and (L2). So 12 >= S(v,w) >= tau + d(v) + r - 2 + tau + ω(w). Let ω be the largest ω(w) for w in Z, and t = 14 - r - 2 tau - ω. Then d(v) <= t for all v in R. As v is not joined to any vertex of Z, z <= t. So r <= 12. Now count the pairs in α + β. Those that contain a vertex of R are at most |R| t. If |R| >= 2, they are also at most |R|(5 - tau) + 1: the pairs in R satisfy (L1) and (L2), so d(v) + d(v') + 2 tau + [v ~ v'] <= 12, and Lemma 2 can be used with h = 6 - tau (the sum of the d(v) counts each pair inside R that is not joined twice, and the other pairs once). The other pairs are at most C(z,2) + zu + C(u,2) + zω + u(D - 1), because each vertex of U has a neighbour in D2. With (1) and e(W) >= u we get

    r(6 - tau) - 7 - g(mu) + u  <=  min( |R| t, |R|(5 - tau) + 1 ) + C(z,2) + zu + C(u,2) + zω + u(D - 1),        (C1)

where |R| = r - u - z, and where the second term of the minimum is only used for |R| >= 2. The numbers satisfy 0 <= mu <= 7, max(8, 15 - mu) <= r <= 12, 0 <= tau <= mu, D = mu - tau, D >= 1 if mu >= 1, 0 <= u <= min(3, tau, D, mu/2), 0 <= ω <= D, 2 <= z <= min(t, r - u - 1). These are 103 cases, and (C1) is false in each of them. check_lemmas.py goes through them; the left side is larger by at least 4.

*(C2) R is empty.* So N* = Z. Suppose first that some w in N* has a neighbour w' in N. Then w' is in N* too, and w and w' are the only neighbours in N of each other. Let v be a vertex of N* other than w and w'. The pair (w,v) satisfies (L1), because of w', and (L2), and w, v are not joined. So

    12 >= S(w,v) >= 2(r - 2 + tau) + ω(w) + ω(v) + [v has no neighbour in N].

As r >= 8, we get r = 8, tau = 0, ω(w) = ω(v) = 0, and v has a neighbour in N. The same holds for w' in place of w. As tau = 0, there is no thin component, so U is empty and N* = N. So every vertex of N has exactly one neighbour in N and is joined to all of D2, which gives α = 28 - 4 = 24 and β = 0. As mu = n - 9 >= 7, mu = 7, and (1) says α + β >= 48 - 7 - 1 = 40. Contradiction.

So the vertices of N* have no neighbours in N at all. All edges inside N are inside U, and α >= C(r,2) - C(u,2). If W is empty, then u = 0 and (1) gives C(r,2) = 6r - 22, which has no integer solution. So D >= 1. Let q be the number of pairs of vertices of W that are not joined, so e(W) = C(mu,2) - q. By (1),

    β + q <= r(6 - tau) - 7 - g(mu) + C(mu,2) - C(r,2) + C(u,2).                                 (2)

*(C2a) All vertices of D2 are cut vertices.* Then tau >= D. Choose a vertex k_c in K_c for each c in D2. The vertex k_c is not joined to the other D - 1 vertices of D2, and the k_c are not joined to each other. Each of the other tau - D vertices t of T is, if it is in some K_c, not joined to the other D - 1 vertices of D2 and the other D - 1 chosen vertices; if it is in no K_c, it is joined to no chosen vertex. So q >= D(D - 1) + C(D,2) + (tau - D) min(D, 2D - 2). Each thin component contains a vertex of D2 with at most 2 neighbours in N, so β >= u(r - 2). Put this into (2). If r grows by 1, the right side minus u(r - 2) changes by 6 - tau - r - u < 0. So for each mu, tau and u it is enough to take the smallest r, which is max(8, 15 - mu). (2) is false in all these cases (check_lemmas.py).

*(C2b) Some vertex of D2 is not a cut vertex.* Let P0 be the set of these vertices, and let c2 = D - |P0| be the number of cut vertices in D2. *For each p in P0 there is a w in N\* such that (w,p) satisfies (L1) and (L2).* Suppose not. For each w in N* define a non-empty set J_w in W. If w is the only neighbour of p in N, let J_w = {p}. If not, then (L1) holds, so G - {w, p} is not connected; let J_w be one of its components that does not contain y. In the second case J_w contains no vertex of N, it has a neighbour other than p, because p is not a cut vertex, and this must be w. So its neighbours outside are w and perhaps p. If it is not joined to p, then it is a component of W with only one neighbour w in N, so it is thin and w is in U, which is false. So J_w lies in the component J of W that contains p. The sets J_w are disjoint: {p} is chosen for at most one w, and if J_w and J_(w') do not contain p, then in G - {w', p} the set J_w together with w and y is connected, so it does not meet J_(w'). So J has at least |N*| >= 5 vertices and at least 5 neighbours in N, so it is not thin. With the thin components, mu >= (r - u) + 2ν >= r >= 8. Contradiction.

Take such a pair (w,p). As w has no neighbour in N, miss(w) = r - 1 + tau + ω(w). Let miss(p) = 1 + γ(p), where γ(p) counts the vertices of N and W that p is not joined to. As ω(w) + [w ~ p] >= 1, the bound S(w,p) <= 12 gives γ(p) <= 11 - r - tau. This holds for every p in P0. Each p in P0 is not joined to the c2 disjoint non-empty sets K_c, so c2 <= 11 - r - tau. Now count the pairs in β + q. Those that contain a vertex of P0 are at most |P0|(11 - r - tau). The others are at most c2(r - 1) between N and the cut vertices, C(c2,2) between cut vertices, c2 tau - c2 between cut vertices and T, and C(tau,2) in T. With (1) and α <= C(r,2),

    r(6 - tau) - 7 - g(mu) + C(mu,2) - C(r,2)  <=  (D - c2)(11 - r - tau) + c2(r - 1) + C(c2,2) + c2 tau - c2 + C(tau,2).        (C2b)

Here max(8, 15 - mu) <= r <= 11 - tau - c2, 0 <= c2 <= min(D - 1, tau). These are 24 cases, and (C2b) is false in each of them; the left side is larger by at least 4 (check_lemmas.py). This ends (C).

**(D)** So every pair x, x' in N* satisfies (L1) and (L2), and therefore S(x,x') <= 12, that is, d(x) + d(x') <= 2(6 - tau) - [x ~ x'].

**(E) End of the proof.** The number α + β is at most the sum of d(x) over N*, minus the number of pairs inside N* that are not joined (they are counted twice), plus C(u,2) for the pairs inside U, plus u(D - 1) for those between U and D2. By Lemma 2 with s = r - u and h = 6 - tau, and by (1),

    r(6 - tau) - 7 - g(mu) + e(W) <= (r - u)(5 - tau) + 1 + C(u,2) + u(D - 1),

and, as D + tau = mu,

    r <= 8 + g(mu) - e(W) + u(mu - 6) + C(u,2).                                           (3)

If u = 0, then (L1) and (L2) hold for all pairs in N. So we can take any j vertices of N and use Lemma 2 for the other r - j. The j vertices may miss all of D2. The same computation gives, for 0 <= j <= 3,

    r <= 8 + g(mu) - e(W) + j(mu - 5) + C(j,2).                                           (4)

Recall e(W) >= ν >= u and 2ν <= mu. We compare with r >= 15 - mu.

| mu | r is at least | (4) with u = 0 | (3) with u >= 1 and e(W) >= u |
| --- | --- | --- | --- |
| 0 | 15 | j = 3: r <= 11 | |
| 1 | 14 | j = 2: r <= 11 | |
| 2 | 13 | j = 1: r <= 11 | u = 1: r <= 9 |
| 3 | 12 | j = 1: r <= 9 | u = 1: r <= 7 |
| 4 | 11 | j = 0: r <= 9 | u = 1, 2: r <= 6, 4 |
| 5 | 10 | j = 0: r <= 8 | u = 1, 2: r <= 6, 5 |
| 6 | 9 | j = 0: r <= 8 | u = 1, 2, 3: r <= 7, 7, 8 |

So mu = 7, g(mu) = 1, and (3) says r <= 9 - e(W) + u + C(u,2).

*(E1) Some p in W has no neighbour in W.* Then {p} is a component of W. It is not thin, because thin components have at least 2 vertices. So p has at least 3 neighbours in N, and (x,p) satisfies (L1) and (L2) for every x in N*. Let miss(p) = 7 + b, where b is the number of vertices of N that p is not joined to. As b + [x ~ p] >= 1, S(x,p) <= 12 gives miss(x) <= 4, so d(x) <= 4 - tau for x in N*. By (1), r(6 - tau) - 8 + e(W) <= (r - u)(4 - tau) + C(u,2) + u(D - 1), so 2r <= 8 - e(W) + 2u + C(u,2) <= 8 + u + C(u,2) <= 14. But r >= 8. Contradiction.

*(E2) There is no such p.* Then every component of W has at least 2 vertices, so there are at most 3 components, and e(W) >= 7 - 3 = 4. With r >= 8, (3) gives 4 <= e(W) <= 1 + u + C(u,2). So u >= 2, and for u = 2 we have e(W) = 4 and r = 8.

If all components of W are thin, at most 6 vertices of N have a neighbour in W. So two vertices x, x' of N have none. They are in N*, miss(x) >= 7 and miss(x') >= 7, and S(x,x') >= 14, against (D). So not all components are thin. Then ν = 2 and there is a third component that is not thin. So u = 2, e(W) = 4, r = 8, n = 16. The components J1, J2 (thin) and J3 (not thin) have 7 vertices and 4 edges together, so they are trees.

The choice of U was free. If some vertex of N had neighbours in both J1 and J2, we could choose it for both, and u would be 1, which is impossible. So no vertex of N has neighbours in both. J1 and J2 have at least 2 and at most 3 vertices. All vertices of D2 in them are cut vertices, each with its own non-empty set K_c in the same component. So J1 and J2 contain exactly one vertex of D2 each, c1 and c2. Let M be the set of the vertices of N that are joined to c1 or c2, and m = |M|. Each of c1, c2 has 1 or 2 neighbours in N, and none in common. So 2 <= m <= 4, and there are exactly m edges between N and {c1, c2}. Let X be N without M. Then |X| = 8 - m >= 4, and X is a part of N*, because U is a part of M. No vertex of X has a neighbour in J1 or J2.

Let β3 be the number of pairs between N and the vertices of D2 in J3 that are not joined. Then β = β3 + 16 - m, and (1) with r = 8, g = 1, e(W) = 4 gives

    α + β3 = 28 - 8 tau + m.                                                              (5)

For x in X let s1(x) be the number of vertices of N other than x, and s2(x) the number of vertices of D2 in J3, that x is not joined to.

*Remark.* Let x be in X and p in J3 and D2, and suppose that p is not a cut vertex. Then (x,p) satisfies (L1) and (L2), unless x is the only neighbour of p in N or the only neighbour in N of some component of J3 - p. (J1 and J2 have neighbours in M. A component of J3 - p without neighbours in N would make p a cut vertex.) Call such a pair (x,p) *usable*. For a usable pair S(x,p) <= 12.

*Case |J3| = 2.* Then |J1| + |J2| = 5, and three of these vertices are in T. Every x in X has miss(x) >= 5. If J3 contains a vertex of T, then miss(x) >= 6 for all x in X. By (D) they all have miss(x) = 6 and are pairwise not joined, so miss(x) >= 6 + |X| - 1 > 6, contradiction. So J3 = {p, q} is in D2, tau = 3, and p, q are not cut vertices, because both have neighbours in N. Now miss(p) = 6 + b_p, where b_p is the number of vertices of N that p is not joined to. If (x,p) is usable, 12 >= miss(x) + 6 + b_p + [x ~ p] and b_p + [x ~ p] >= 1 give miss(x) = 5. So x is joined to everything outside J1 and J2, in particular to p, and then b_p = 0. The same holds for q.
Suppose (x,p) is not usable for some x in X. Then x is the only neighbour of p in N or the only neighbour of q in N. Let it be p; the other case is the same with p and q exchanged. Then b_p = 7. As |X| >= 4, there is an x' in X other than x that is not the only neighbour of q. So (x',p) is usable and b_p = 0. Contradiction. So all pairs are usable, β3 = 0, and each x in X is joined to all other vertices of N. So α <= C(m,2). But (5) gives α = 4 + m, which is 6, 7, 8 for m = 2, 3, 4, while C(m,2) = 1, 3, 6. Contradiction.

*Case |J1| = |J2| = 2, |J3| = 3.* J3 is a path. Let d3(p) be the degree of p in J3 and tau3 the number of vertices of T in J3, so tau = 2 + tau3 and α + β3 = 12 - 8 tau3 + m. Every x in X has miss(x) = 4 + tau3 + s1(x) + s2(x). For p in J3 and D2, miss(p) = 1 + 4 + (2 - d3(p)) + b_p with b_p as before.

- tau3 >= 2. Then miss(x) >= 6 for all x in X, which is impossible as in the case before.
- tau3 = 0. No vertex of J3 is a cut vertex, because all have neighbours in N. For a usable pair, S(x,p) <= 12 means

      s1(x) + s2(x) + b_p + [x ~ p] <= 1 + d3(p).                                         (6)

  Suppose (x,p) is not usable for some x in X and p in J3. Then some q in J3 has x as its only neighbour in N (p itself, or a vertex of a component of J3 - p). So b_q = 7. By (6) no pair (x',q) with x' in X is usable. For x' other than x this means that some component of J3 - q has x' as its only neighbour in N. There are at most two components, but at least 3 such x'. Contradiction. So all pairs are usable. Add (6) for the three vertices p of J3. As the sum of [x ~ p] is 3 - s2(x) and the sum of d3(p) is 4, we get β3 <= 4 - 3 s1(x) - 2 s2(x) for every x in X. So s1(x) <= 1. Let s be the largest s1(x). Then α <= C(m,2) + (8 - m)s and α + β3 <= C(m,2) + 4 + (5 - m)s <= C(m,2) + 9 - m. For m = 2, 3, 4 this is 8, 9, 11, but α + β3 = 12 + m. Contradiction.
- tau3 = 1. Let J3 = {p, q, t} with t in T. Now α + β3 = 4 + m, miss(x) = 5 + s1(x) + s2(x), and for a usable pair (x,p), and in the same way for (x,q),

      s1(x) + s2(x) + b_p + [x ~ p] <= d3(p).                                             (7)

  Here s2(x) + [x ~ p] >= 1.
  *Shape p - t - q.* Neither p nor q is a cut vertex, and d3 = 1 for both. A pair (x,p) or (x,q) with x in X is usable unless x is the only neighbour in N of p or of q. As |X| >= 4, some x in X is neither, so (7) gives b_p = 0 and b_q = 0. So p and q are joined to all of N, all pairs are usable, and (7) with x ~ p gives s1(x) = 0 for all x in X. So β3 = 0, and α <= C(m,2), which is 1, 3, 6 for m = 2, 3, 4. But α = 4 + m. Contradiction.
  *Shape p - q - t* (or the same with p and q exchanged). Then d3(p) = 1, and p is not a cut vertex, because q has a neighbour in N. A pair (x,p) with x in X is usable unless x is the only neighbour in N of p or of q. So there are at least two x in X with usable pairs. By (7) b_p = 0, so x ~ p and s1(x) = s2(x) = 0 for these x. So q has at least two neighbours in N, and all pairs (x,p) with x in X are usable. So all x in X are joined to p, to q and to the rest of N, and p is joined to all of N. So the pairs counted in α + β3 are pairs in the set M with q added. For m = 2, 3 there are at most C(m+1,2) = 3, 6 of them, but α + β3 = 6, 7. So m = 4. Then U has one neighbour of c1 and one of c2, and the other two vertices of M, v and v', are in N*. Let a(v) be the number of vertices of N, p, q that v is not joined to. The vertex v is joined to only one of c1, c2, and to no vertex of T, so miss(v) = 1 + 3 + a(v). For x in X, v ~ x and miss(x) = 5. So S(v,x) <= 12 gives a(v) <= 2, and in the same way a(v') <= 2. By S(v,v') <= 12, a(v) + a(v') <= 4 - [v ~ v']. So at most 3 pairs that are not joined contain v or v': if v and v' are not joined, this pair is counted in a(v) and in a(v'). There are only 3 pairs without v and v', namely those in U with q added. So α + β3 <= 6 < 8. Contradiction. QED

## 5. R(n) for n >= 16

**Lemma 4.** Let G be connected and not bipartite. Let y be a vertex, x0 in N(y), p0 another vertex, and let H = G - {x0, p0} be connected and bipartite with m vertices and at least f(m) edges. Let A and B be the classes of H, y in A, and suppose that y is excluded in H. Suppose that m >= 14 and deg_H(y) >= m - 8, or that m >= 17 and deg_H(y) >= m - 9. Then there are a in A other than y, and b in B and N(y), such that a has a neighbour in N(y) other than b, G - {a, b} is connected and not bipartite, and S(b,a) >= m - 1 >= 13.

*Proof.* The last claim is clear: a is not joined to the other |A| - 1 vertices of A, and b not to the other |B| - 1 vertices of B; and either a ~ b, or a and b miss each other as well. So S(b,a) >= m - 2 + 1.
As H is connected, it has only one 2-colouring. The vertex x0 is joined to y in A. So G can only fail to be bipartite for one of these reasons. (1) x0 has a neighbour b1 in B. (2) p0 has neighbours a1 in A and b1 in B. (3) p0 is joined to x0 and to some a1 in A. Let Q be a set of at most 2 vertices of H: in case (1) b1 and one neighbour of p0 in H (if p0 has one), in case (2) a1 and b1, in case (3) a1. If a and b are not in Q and H - {a, b} is connected, then G - {a, b} is connected, because x0 keeps y and p0 keeps a neighbour. It is not bipartite, because the reason is still there (y, x0, p0 and Q are still there, and H - {a, b} has the old colours).
So it is enough to show for the graph H, for y and for every set Q of at most 2 vertices: there are a in A other than y and b in N_H(y), both not in Q, such that H - {a, b} is connected and a has a neighbour in N_H(y) other than b. If this holds after we delete edges of H that are not at y, it holds for H. So as in section 1 we can assume e(H) = f(m). Now f(m) <= |A||B| <= m^2/4, so m <= 20, and |B| >= deg_H(y), and |A| - 1 - |B| is divisible by 3. The sizes (|A|,|B|) that are left are (6,8), (5,10), (8,7), (7,9), (6,11), (8,10) for deg_H(y) >= m - 8 and m >= 14, and (6,11), (9,8), (8,10), (9,11) for deg_H(y) >= m - 9 and m >= 17. **Computation 3** (finite.cpp, "lemma4") goes through all connected bipartite graphs with these class sizes and f(m) edges, all y and all Q. There is no exception. QED

**Lemma 5.** R(n) holds for every n >= 14.
*Proof.* R(14) and R(15) are Computation 2. Let n >= 16, suppose R(n-2), and let G and y be as in R(n) with e(G) = f(n). By Lemma 3 there is a legal pair (x0,p0). H = G - {x0, p0} is connected, has at least f(n-2) edges, and miss_H(y) <= 7. If y is not excluded in H, it is a good start of H by R(n-2), and a good start of G by the Return rule. Suppose y is excluded in H. Then H is bipartite. G is not, because otherwise y would be excluded in G too (section 1). Now deg_H(y) >= (n - 2) - 1 - 7, so Lemma 4 can be used with m = n - 2. The pair (b,a) satisfies (L1), (L2) and (L3), and G - {a, b} is not bipartite. So y is a good start of G - {a, b} by R(n-2), and of G by the Return rule. QED

## 6. Proof of the theorem

The lower bound is section 2, and n <= 15 is Computation 1. Let n >= 16, and let G be connected with n vertices. We can assume e(G) = f(n).

*G bipartite.* Then f(n) <= n^2/4, so n <= 20. **Computation 4** (finite.cpp, "solve"): all connected bipartite graphs with n = 16, ..., 20 vertices and f(n) edges are solvable. There are 38144 of them (a graph with two classes of the same size is counted once for each way to name the classes, unless these are isomorphic).

*G not bipartite.* Let y be a vertex of largest degree r0, and mu0 = miss(y) = n - 1 - r0. The sum of miss(v) over all v is n(n - 1) - 2f(n) = 12n - 56. So mu0 <= 12 - 56/n < 12. If mu0 <= 7, y is a good start by Lemma 5. So let mu0 be 8, 9, 10 or 11. From mu0 <= 12 - 56/n we get n >= 14, 19, 28, 56, so with the assumption n >= 16 of this section n >= 16, 19, 28, 56 and r0 >= 7, 9, 17, 44.

We show that there is a sequence G = G_0, G_1, ..., G_(mu0 - 7), where G_(i+1) = G_i - {x, p} for some x in N(y) and some p at distance 2 from y in G_i, such that (L1) and (L2) hold for (x,p) in G_i, and such that y is not excluded in any G_i. Then miss(y) goes down by 1 in each step.

*Number of edges.* When two vertices are deleted, miss(v) goes down by at most 2. So all vertices of G_i have miss >= mu0 - 2i, and the pair deleted from G_i has S >= 2 mu0 - 4i. These bounds are 16 for mu0 = 8; 18, 14 for mu0 = 9; 20, 16, 12 for mu0 = 10; 22, 18, 14, 10 for mu0 = 11. The sum of the first j of them is at least 13j. By the formula at the beginning of section 4, G_j has at least f(n - 2j) edges.

*The end.* The last graph has n - 2(mu0 - 7) >= 14 vertices, at least f of this number of edges, and miss(y) = 7. By Lemma 5 y is a good start of it. By the Return rule y is a good start of G. So it remains to find the pairs.

*Excess.* For a vertex v let ex(v) = r0 - deg_G(v) >= 0. The sum of all ex(v) is E = (12n - 56) - mu0 n, and as n = r0 + mu0 + 1,

    E = 4 r0 - 20,  3 r0 - 26,  2 r0 - 34,  r0 - 44    for mu0 = 8, 9, 10, 11.

Suppose that G_i is given, 0 <= i <= mu0 - 8, and that it has no pair (x,p) as above. Let mu = mu0 - i >= 8 and r = r0 - i, and define N, W, D2, T, D, tau in G_i as in section 4. D >= 1, because G_i is connected. The facts on the sets K_c in section 4 (B) hold here too.

*First case: all vertices of D2 are cut vertices of G_i.* The sets K_c are disjoint non-empty parts of T, so tau >= D, and D + tau = mu. A vertex t of T has at most mu - 1 neighbours in G_i, so at most mu - 1 + 2i = mu0 - 1 + i in G, and ex(t) >= r0 - mu0 + 1 - i.

- mu0 = 11: i <= 3, so r0 - 13 <= ex(t) <= E = r0 - 44. Contradiction.
- mu0 = 10: i <= 2 and tau >= 4, so 4(r0 - 11) <= 2 r0 - 34 and r0 <= 5. Contradiction.
- mu0 = 9, i = 0: tau >= 5, so 5(r0 - 8) <= 3 r0 - 26 and r0 <= 7. Contradiction.
- mu0 = 9, i = 1: mu = 8, tau >= 4, so 4(r0 - 9) <= 3 r0 - 26. So r0 = 9 and E = 1, or r0 = 10 and E = 4. If D >= 2, the sets K_c have at most 6 vertices together, so one of them has at most 3. Its vertices have at most 3 neighbours in G_1 and at most 5 in G, so ex >= r0 - 5 > E. Contradiction. If D = 1, then tau = 7. For r0 = 10 the vertices of T give 7 <= E = 4, contradiction. The case r0 = 9 is *case (b)* below.
- mu0 = 8, i = 0: a vertex of K_c has at most |K_c| neighbours. If there are t' vertices of T outside all K_c, each of them has at most t' - 1 + D neighbours. So E is at least the sum of |K_c|(r0 - |K_c|) over the c in D2, plus t'(r0 - t' - D + 1), where the |K_c| and t' add up to tau = 8 - D. For D = 2 this is at least 6 r0 - 26, for D = 3 at least 5 r0 - 11, for D = 4 it is 4 r0 - 4. With r0 >= 7 all are larger than E = 4 r0 - 20. For D = 1 and t' >= 1 it is at least 7 r0 - 37, which is larger than E for r0 >= 7. For D = 1 and t' = 0 we get 7(r0 - 7) <= 4 r0 - 20, so r0 <= 9. This is *case (a)*.

*Second case: some p in D2 is not a cut vertex of G_i.* Then for each x in N the pair (x,p) fails (L1) or (L2). As in (C2b), with all of N in place of N*, we get a non-empty set J_x in W for each x in N: {p} if x is the only neighbour of p in N, and if not, a component of G_i - {x, p} without y. These sets are disjoint, and the neighbours of J_x outside J_x are x and perhaps p. At most one of them is {p}, and the others do not contain p. So there are at least r - 1 disjoint non-empty sets in the mu - 1 vertices of W without p, and r0 <= mu0. So mu0 = 8 and r0 is 7 or 8, or mu0 = 9 and r0 = 9.

- mu0 = 8, r0 = 7: at least 6 sets in 7 vertices, so at least 5 of them have one vertex. Such a vertex has at most 2 neighbours, so ex >= 5, and E = 8 < 25. Contradiction.
- mu0 = 8, r0 = 8: 7 sets with one vertex each, ex >= 6, and E = 12 < 42. Contradiction.
- mu0 = 9, r0 = 9: E = 1. There are at least r0 - i - 1 = 8 - i sets in 8 - i vertices, so all have one vertex, with at most 2 neighbours in G_i and at most 2 + 2i <= 4 in G. So ex >= 5. Contradiction.

*Case (a): mu0 = 8, D = 1, all 7 vertices of T are in K_c, r0 = 7, 8 or 9.* So n = r0 + 9 is 16, 17 or 18, and G consists of two graphs that have only the vertex c in common: one on c and the 7 vertices of T, the other on y, N(y) and c, where y is joined to all of N(y) and not to c. No degree is larger than r0. **Computation 5** (finite.cpp, "onecut") lists all these graphs with f(n) edges. There are 546, 89 and 10 of them for r0 = 7, 8, 9, and all are solvable.

*Case (b): mu0 = 9, r0 = 9, n = 19, i = 1.* (A count of edges in the review in RESULT.md shows that no graph is left here. The argument below does not use this.) Here E = 1, so all vertices of G have degree 9, except one of degree 8. G_1 = G - {x, p}, D2 = {c}, and T has 7 vertices. Each vertex of T has at most 7 neighbours in G_1 (the others in T, and c), so at most 9 in G. So at least six vertices of T have degree 9 and are joined to x, p, c and all others of T. Let t0 be one of them, and let x' be in N(y), different from x. Delete (x',t0) in the first step in place of (x,p). In G the vertex t0 is at distance 2 from y, and (L1) holds because t0 ~ x. The rest is connected: at least five of the six vertices are left; they are joined to x, p, c and to all of T, and x and the rest of N(y) are joined to y. It is not bipartite, because these five vertices are joined to each other. In the new G_1 at least five vertices of T are joined to x, so now D >= 5 and tau <= 3. So the first case can't occur in the new G_1, and the second case is impossible for every G_1. So there is a pair for the next step.

*Starts that are excluded.* G is not bipartite, so y is not excluded in G_0. Suppose y is not excluded in G_i, but it is in G_(i+1) = H = G_i - {x0, p0}. Then H is bipartite, and G_i is not, because otherwise y would be excluded in G_i. Let m be the number of vertices of H. H has at least f(m) edges, so m <= 20. Let mu' = mu0 - 1 - i >= 7 be the number miss(y) in H, so deg_H(y) = m - 1 - mu'. If mu' = 7, then m = n - 2(mu0 - 7) >= 14. If mu' = 8, then mu0 >= 9, and m = n - 2(mu0 - 8) >= 17. If mu' >= 9, then mu0 >= 10 and m = n - 2(i + 1) >= 26, which is impossible. So Lemma 4 can be used, with G_i in place of G. It gives a pair (b,a) with b in N(y), and a is not joined to y, because both are in A, and has distance 2 from y. The pair satisfies (L1) and (L2), and G_i - {a, b} is not bipartite. Take it in place of (x0,p0). The bound for the number of edges holds for every choice of the pairs. QED

## 7. What rests on computations

| | Statement | Programs | In CI |
| --- | --- | --- | --- |
| Section 2 | the search with at most 18 records for each start | check_lemmas.py | yes |
| (C1), (C2a), (C2b) | inequalities between small integers | check_lemmas.py | yes |
| Computation 1, n <= 11 | connected graphs that are not solvable | verify.py; growth.cpp; growth_check.cpp | yes |
| Computation 1, n = 12, 13 | the same | growth.cpp; growth_check.cpp | yes, by verify_programs.py |
| Computation 1, n = 14, 15 | the same | growth.cpp; growth_check.cpp | no |
| Computation 2 | R(14) and R(15) | growth.cpp; growth_check.cpp | no |
| Computations 3, 4, 5 | 86,105 graphs H; 38,144 graphs; 645 graphs | finite.cpp; before that other programs with genbg and geng | yes, by verify_programs.py |

growth.cpp and growth_check.cpp have no code in common. The first takes canonical forms from nauty and searches forwards from the start. The second has its own canonical form and searches backwards from one peg. They give the same number of graphs for every number of edges (programs.json). RESULT.md has the sizes and times and says how these statements were checked before in another way.

**An older way to R(13), R(14) and R(15), not used here.** The first version of this proof got R(13), R(14) and R(15) from lists of all graphs with 11 and 12 vertices, from Lemma 3 for n = 14 and 15, and from several larger computations: an enumeration of the graphs with 13 vertices in which all neighbours of y have degree at most 4 (its "class L"), answers of the solver CP-SAT for n = 13 and 14, and two programs, ext.cpp and parity.cpp, for graphs with one or two more vertices than a listed one. A second program rebuilt the lists for 11 and 12 vertices. The class L enumeration, the CP-SAT answers, ext.cpp and parity.cpp were not rebuilt, and the CP-SAT answers have no certificate. Nothing in this file depends on them. Computation 2 gives R(14) and R(15) directly.
