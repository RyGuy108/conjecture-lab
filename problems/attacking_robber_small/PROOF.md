# Proofs

Written by the author of this record. A second agent of the same model family read the proofs, and account D reviewed them for correctness on another model on 2026-12-25; no person has (RESULT.md, Review). What a program checks is marked **[program]**;
everything else is a hand proof. Section 3 is a complete hand proof that no connected graph with at
most 11 vertices needs four cops. Order 12 (Section 4) uses a short computation.

## 0. Rules and notation

Graphs are finite and simple. `N(v)` is the set of neighbours of v, `N[v] = N(v) + v`, and
`N[D]` is the union of the `N[d]`, d in D. A vertex is *dominated* by D if it lies in `N[D]`.
γ(G) is the domination number, Δ the maximum degree. A vertex is **low** if its degree in G is at
most 2 and **high** otherwise.

The game (rules of STATEMENT.md): k cops are placed, then the robber; the cops move first; in a turn
each cop, or the robber, stays or moves to a neighbour. If the robber moves onto a vertex with cops,
exactly one of them is removed. The cops win when, after a cops' turn, a cop is on the robber's vertex.
cc(G) is the least number of cops that can force a win; c(G) is the same number when nothing is removed
and a robber who moves onto a cop is caught.

Two remarks used throughout.

- (R1) If at the end of the robber's turn a remaining cop is on the robber's vertex or on a neighbour of
  it, the cops win in their next turn. In particular, if the robber attacks a cop on x and *another* cop
  is on x or next to x, he is caught.
- (R2) More cops do not hurt: a cop who is not needed stays where he is. An unneeded cop can only
  be attacked, which changes nothing for the others. So cc(G) ≤ k follows from a strategy for fewer than k cops.

We say a cop on y *guards* x if y is a neighbour of x (y ≠ x). By (R1) a robber who ends his turn on a
guarded vertex x is caught, also if he got there by attacking a cop on x.

## 1. The guard lemma

**Lemma 1.** If D is a set of at most k vertices and the robber is placed in N[D] when the cops stand on D,
he is caught in the first turn. *Proof.* A cop is on his vertex or next to it. ∎

**Lemma 2 (guard lemma).** Let G be connected, k ≥ 3, D a set of exactly k vertices, and
U = V(G) − N[D]. Suppose that each connected component K of G[U] is of one of these kinds:

- (a) every vertex of K is low;
- (b) K = {u} and there is d in D with N(u) ⊆ N[D − d].

Then cc(G) ≤ k.

*Proof.* Put one cop on each vertex of D. By Lemma 1 we may assume that the robber is placed in U, in
a component K of G[U]. Let B be the set of vertices outside K with a neighbour in K. B is not empty,
because G is connected and D is not empty and disjoint from K. A vertex b of B is not in U
(it would belong to K), so it is dominated; and b is not in D, because its neighbour in K is not
dominated. So b has a neighbour in D: *every vertex of B is guarded by a cop standing on D*. The robber can
leave K only through B, and only vertices of K and B are neighbours of his while he is in K.

*Kind (b).* The cops on D − d stay. They guard every vertex of N(u) = B, since B is disjoint from D. The
cop F from d walks along a shortest path to u until he stands on a vertex b of N(u). As long as F
is not in N(u), the robber cannot attack anyone; he stays on u, or steps into N(u) and is caught. When F
is on b, the robber attacks him (and is caught, b being guarded by another cop), or steps to another vertex
of N(u) (and is caught), or stays (and is caught by F).

*Kind (a).* All vertices of K have degree at most 2 in G, so G[K] is a path or a cycle. If it were a
cycle, no edge would leave K, but B is not empty. So G[K] is a path u_1, ..., u_m, and the number of
edges between K and B is at most the sum of 2 − deg_K(u_i), which is 2 (for m = 1 as well). Hence |B| ≤ 2,
and for m ≥ 2 edges to B leave only from u_1 and u_m, at most one from each.

*Case A: some d in D is a neighbour of every vertex of B.* The cop on d stays for the whole game and guards all of B. The
graph G − K is connected: every component of it contains a vertex of B, since G is connected, and
all vertices of B are neighbours of d. Let F1, F2 be the cops on two other vertices of D, and let x in B be a neighbour of
u_1 (reverse the path if necessary). F1 and F2 walk to x inside G − K, one after the other if
convenient. Meanwhile the robber can attack only on B, where he is caught by the cop on d. So, unless he has been caught, he is still in K when F1
and F2 are both on x and it is the cops' turn. Put u_0 = x and consider the position P_j, 0 ≤ j < m, cops
to move: F1 is on u_j, F2 is on u_(j−1) (on u_0 if j = 0), the cop on d is in place, and
the robber is on u_i with i > j. If i = j + 1, F1 catches him. Otherwise F1 moves to u_(j+1) and F2 to
u_j. If the robber now steps into B he is caught by the cop on d. If he moves to u_(j+1), attacking F1, he
is caught by F2, who is next to it. Otherwise he is on some u_i with i > j + 1, because K is a path, and the position is
P_(j+1). Since i ≤ m, he is caught after at most m such rounds.

*Case B: no d in D is a neighbour of every vertex of B.* Then B = {x, y} with x ≠ y, and there are d1 ≠ d2 in D
with d1 next to x and d2 next to y. Exactly two edges leave K, one to x and one to y; if m ≥ 2, one
of them starts at u_1 and the other at u_m. Let F be the cop on a third vertex of D. While
the cops on d1 and d2 stay, both vertices of B are guarded. F walks along a shortest path from
his vertex to K and stops on the last vertex before K, which is in B; by symmetry say it is x, and
number the path so that x is a neighbour of u_1. Until then the robber can attack only on B, where he is
caught. So the robber is in K, F is on x, and it is the cops' turn. Let C be the cop on d1. Put u_0 = x and consider the
position Q_j, 0 ≤ j < m, cops to move: F is on u_j, C is on a neighbour of u_j (on d1 if j = 0, on
u_(j−1) if j ≥ 1), the cop on d2 is in place, and the robber is on u_i with i > j. If i = j + 1, F catches
him. Otherwise F moves to u_(j+1) and C to u_j; then m ≥ i ≥ j + 2. The robber's vertex u_i has only
neighbours in K, and y if i = m. If he steps to y he is caught by the cop on d2. If
he moves to u_(j+1), attacking F, he is caught by C. Otherwise the position is Q_(j+1). Again he is
caught after at most m rounds. ∎

**Lemma 3.** Let G be connected, k ≥ 3, and suppose that some set of at most k vertices dominates all high
vertices. Then cc(G) ≤ k.

*Proof.* If G has at most k vertices, put a cop on each. Otherwise enlarge the set to exactly k
vertices. The undominated vertices are all low, so Lemma 2 applies with (a). ∎

## 2. A bound for all orders

**Theorem A.** For every connected graph G on n vertices, cc(G) ≤ max(3, ⌊3n/8⌋).

*Proof.* We use Reed's theorem (B. Reed, Paths, stars and the number three, Combin. Probab. Comput. 5
(1996) 277–295; statement read in arXiv:2305.19820, Theorem 1.1): a graph on N vertices with all degrees at least 3 has domination number at
most 3N/8 (the graph need not be connected, and H below may not be). Let H consist of four disjoint copies of G, with six more edges for each low vertex u of
G, joining the four copies of u to each other. In H every vertex has degree at least 3: the low ones
from the new edges alone. So H, with 4n vertices, has a dominating set X with |X| ≤ 3n/2, and some copy G' of G
contains at most 3n/8 vertices of X. A high vertex of G' has all its H-neighbours in G', so it is dominated by the
part of X in G'. Hence at most ⌊3n/8⌋ vertices of G dominate all its high vertices, and Lemma 3
applies with k = max(3, ⌊3n/8⌋). ∎

So for k ≥ 4 a connected graph with cc(G) ≥ k has at least 8k/3 vertices. If cc(G) − c(G) ≥ 3, then c(G) ≥ 3
and cc(G) ≥ 6, because cc ≤ 2c; so such a graph has at least 16 vertices.

## 3. Eleven vertices are not enough

Fix a vertex v of a connected graph G. Let A = N(v), R = V(G) − N[v], H = G[R], and for x in A ∪ R let
R(x) = N[x] ∩ R. For u in R put N_H(u) = N(u) ∩ R.

**Lemma 4 (local form).** Suppose that there are x, y in A ∪ R, possibly equal, such that each connected
component K of H − (R(x) ∪ R(y)) has only low vertices, or is a single vertex u with N_H(u) ⊆ R(x) or
N_H(u) ⊆ R(y). Then cc(G) ≤ 3.

*Proof.* We may assume that G has at least four vertices. If x = y, replace y by any vertex other than v and x. The set
R − (R(x) ∪ R(y)) can only shrink; each component of what is left lies inside an old component, so it is
all low or a single vertex u satisfying the old condition for R(x). Every vertex other than v
is in A ∪ R, so R(y) is defined. So let x ≠ y and D = {v, x, y}. Since v
dominates A, the vertices not dominated by D are exactly those of R − (R(x) ∪ R(y)). For a component of
the second kind with N_H(u) ⊆ R(x), every neighbour of u lies in A ⊆ N[v] or in N[x], so N(u) ⊆ N[{v, x}], and (b) of Lemma 2
holds with d = y; likewise with x and y exchanged. ∎

We say that x ∈ A ∪ R **settles** a set C ⊆ R that is a union of components of H if every vertex of C − R(x) has all its
H-neighbours in R(x). Then the vertices of C − R(x) are pairwise non-adjacent and are single vertices as in Lemma 4.
If R is a union of such sets C_1 and C_2, settled by x and y, then Lemma 4 applies: a vertex of C_1 left over
after removing R(x) ∪ R(y) is not in R(x), so its neighbours are all in R(x). The same holds if moreover some components of H consist of low vertices only:
Lemma 4 allows them with no condition. An isolated vertex of H is settled by every vertex.

**Lemma 5.** Suppose cc(G) ≥ 4. Then |R| ≥ 6. If |R| = 6, then H is 3K2. If |R| = 7, then H is one of
3K2 + K1, P3 + 2K2, K3 + 2K2, C5 + K2, C7. **[program:** the lists for 6 and 7 are also those found by the generator.**]**

*Proof.* If R is empty, one cop on v wins. Let d be the maximum degree of H, x a vertex of degree d in H, and
L = R − N[x], so |L| = |R| − 1 − d.

(P) *If H[L] has at most one component with more than one vertex, and this component, if there is one, has a vertex y
that is adjacent to all its other vertices, then cc(G) ≤ 3.* Take this y (or y = x if there is no such
component). A vertex u left over by R(x) and R(y) is isolated in H[L]. So its H-neighbours are in N[x], and Lemma 4 applies.

A graph on at most three vertices has the property in (P). So |L| ≥ 4, that is d ≤ |R| − 5.

- |R| ≤ 4: impossible.
- |R| = 5: d = 0, so H has no edges and (P) applies. Impossible.
- |R| = 6: d ≤ 1, so H consists of t ≤ 3 disjoint edges and isolated vertices. If t ≤ 2, one vertex from each edge settles
  everything. So t = 3.
- |R| = 7: d ≤ 2, so the components of H are paths and cycles. One vertex settles a component that is a path or
  cycle on at most 5 vertices, except C5: for K1, K2, P3, K3 a vertex adjacent to the others; for P4 the second vertex,
  which leaves the fourth, whose only neighbour is the third; for C4 any vertex, which leaves the
  opposite one, whose neighbours are both neighbours of the chosen one; for P5 the middle vertex, which leaves the two ends, whose
  neighbours are the second and the fourth. Let t be the number of components with an edge. As |R| = 7, t ≤ 3.
  - t = 0, or t = 1 or 2 with none of these components C5 and none with more than 5 vertices: two vertices settle everything.
  - t = 2: the sizes sum to at most 7, so the larger is at most 5; the only remaining case is C5 + K2.
  - t = 1: C5 (with isolated vertices) and P6, C6 are dominated by two vertices. In P7 with vertices 1, ..., 7 take
    2 and 5: only 7 is left, and its only neighbour 6 is a neighbour of 5. The remaining case is C7.
  - t = 3: the sizes are 2, 2, 2 or 3, 2, 2, which gives 3K2 + K1, P3 + 2K2 and K3 + 2K2. ∎

**Lemma 6.** Let {a, b} be the vertex set of a K2 component of H.

1. If a or b is high, at least two vertices of A have a neighbour in {a, b}.
2. A vertex x in A with a neighbour in {a, b} settles {a, b}.

*Proof.* 1. If a is high, it has at least three neighbours, all in A ∪ {b}. 2. If only one of a, b is in R(x), say
a, then the only H-neighbour of b is a. ∎

**Theorem B.** Every connected graph with at most 11 vertices has cc(G) ≤ 3.

*Proof.* Suppose that G is connected with n ≤ 11 vertices and cc(G) ≥ 4. By Lemma 3 there is a high vertex. Let v be
a vertex of maximum degree Δ ≥ 3 and use the notation above. Then |R| = n − 1 − Δ ≤ 7, and |R| ≥ 6 by
Lemma 5.

**|R| = 6.** Then Δ = n − 7 ≤ 4 and H = 3K2. No component of H has only low vertices: the other two are settled by
one vertex each, and Lemma 4 would apply. So by Lemma 6.1 each of the three components has neighbours in at least two vertices of A. As
|A| ≤ 4 < 6, some x in A has neighbours in two different components. By Lemma 6.2 x settles both; a vertex y of
the third component settles that one. Lemma 4 applies, a contradiction.

**|R| = 7.** Then Δ = 3 and n = 11. All degrees are at most 3. Each vertex of A is adjacent to v, so it has at most two neighbours in R, and
there are **at most 6 edges between A and R**. A high vertex r of R has at least 3 − deg_H(r) neighbours in A.

*H = T + 2K2 with T = K2 + K1, P3 or K3.* Some vertex y settles T. Neither of the two K2 components has only low
vertices, since otherwise y and a vertex of the other K2 satisfy Lemma 4. By Lemma 6.1 each of the two has neighbours in at
least two of the three vertices of A, so some x in A has neighbours in both and settles both. With y this contradicts Lemma 4.

*H = C5 + K2.* Let the 5-cycle be c1 c2 c3 c4 c5 and the K2 component {h, h'}.

(i) {h, h'} is not all low, because two vertices dominate C5. Let h be high, with neighbours a1, a2 in A.

(ii) No two consecutive vertices c, c' of the 5-cycle are both low. Otherwise let y be the vertex of the
5-cycle opposite the edge cc'; R(y) consists of the other three. With x = a1, the vertices left over are c, c' or one of them, both low, and possibly
h', whose only H-neighbour h is in R(a1). Lemma 4 applies.

(iii) If a1 or a2, say a1, is adjacent to a vertex c of the 5-cycle, both neighbours of c on the cycle are high. Otherwise let
c' be a low one, and let y be opposite the edge cc'. With x = a1 only c', which is low, and possibly h' are left over, and Lemma 4
applies.

By (ii) at most two vertices of the 5-cycle are low. Each high one has a neighbour in A, and h has at least two; there are at most 6 edges between A and R.

- No low vertex on the cycle: at least 5 + 2 = 7 edges. Contradiction.
- Two low vertices, by (ii) not consecutive, say c1 and c3. Each of the high vertices c2, c4, c5 has a low neighbour on the cycle
  (c1, c3, c1). By (iii) none of them is adjacent to a1 or a2. So all three are adjacent to the third vertex a3 of A, which has at most two
  neighbours in R. Contradiction.
- One low vertex, say c1. The high vertices c2, c3, c4, c5 and h need at least 4 + 2 = 6 edges, so equality holds everywhere: each of c2, ..., c5
  has exactly one neighbour in A, h has exactly a1 and a2, c1 and h' have none, and each of a1, a2, a3 has exactly two
  neighbours in R. By (iii) c2 and c5, neighbours of c1, are not adjacent to a1 or a2; so a3 is adjacent to c2 and c5 and to nothing else in R, and
  a1, a2 are adjacent to one of c3, c4 each. Now {h, a3, c3} dominates h, a1, a2 (by h), v, a3, c2, c5 (by a3) and c3, c4 (by c3). The vertex
  h' is a neighbour of h, so only c1 is left, and it is low. This contradicts Lemma 3.

*H = C7.* If all seven vertices of R were high, there would be at least 7 edges between A and R. So some vertex is low, say
c3 of the cycle c1 ... c7. R(c1) = {c7, c1, c2} and R(c5) = {c4, c5, c6} leave only c3. Lemma 4 applies, a contradiction. ∎

**[program]** The generator of Section 4, run for every n ≤ 11, also finds no graph to which Lemma 2 does not apply.

## 4. Order 12

**Theorem C.** Up to isomorphism there is exactly one connected graph G_12 on 12 vertices with cc(G) ≥ 4. It is the cubic graph `K?ABEagE`gH_`
of girth 5; it has c = 3 and cc = 4.

*Generation.* Let G be connected of order n such that Lemma 2 with k = 3 applies to no set D of three vertices. We show that a
graph isomorphic to G is produced by the following steps, which are those of `survivors` in verify.py and of search.cpp.

1. G has a high vertex, by the proof of Lemma 3. Let vertex 0 be a vertex of maximum degree `top` ≥ 3, A = {1, ..., top} its neighbours, the
   low ones first, and R the other r = n − 1 − top vertices, the low ones first. Every number of low vertices in A and in R is tried.
2. The graph H = G[R], with its vertices marked low or high, has maximum degree at most 2 at low and at most `top` at high vertices. `marked_graphs`
   lists at least one graph from each isomorphism class of such marked graphs: this holds for r = 0, and if it holds for r then it holds for r + 1, because
   deleting the last vertex leaves a marked graph of the same kind on the first r vertices, and all ways to join a new last vertex are tried. Two graphs are identified only if a relabelling that respects the marks makes
   them equal. So we may assume that H is a listed graph.
3. For a in A let the *mask* of a be N(a) ∩ R. It has at most `top` − 1 elements, and at most one if a is low. After permuting the low and the high
   vertices of A among themselves the masks are non-decreasing in each group. All such choices are tried, except those where
   Lemma 4 applies with two of the sets R(x) (x in R) and masks chosen so far, or where a vertex of R would get too many neighbours, or can no longer get the
   three that a high one needs. The condition of Lemma 4 depends only on H, the marks and R(x), R(y); edges inside A do not change it.
4. If some three vertices dominate all high vertices, they still do so after more edges are added inside A. Such a choice is
   dropped (proof of Lemma 3). The edges inside A are then added in every way, with the same test after each one.
5. A finished graph is kept if the degrees in A fit the marks, it is connected, and Lemma 2 with k = 3 does not apply to it.

In steps 3 and 4 only graphs are dropped to which Lemma 2 with k = 3 applies. So G is not dropped. ∎

*Result* **[program]**. For n = 12 six graphs are kept, two cubic ones and four with maximum degree 4. The game with three cops, solved exactly by backward induction, is
won by the cops on five of them and by the robber on G_12 only. Exact solution also gives cc(G_12) = 4 and c(G_12) = 3.
With Theorem B this proves that 12 is the least order of a connected graph with cc ≥ 4, and Theorem C.

*The lower bound cc(G_12) ≥ 4 without a computer.* Lemma 3.1 of arXiv:2612.35905 says: if G has no 4-cycle as a subgraph and no
vertex of minimum degree δ is in a triangle, then cc(G) ≥ min(γ(G), δ(G) + 1). G_12 is cubic of girth 5. A set of three vertices dominates at most 12
vertices, with equality only if the three closed neighbourhoods are disjoint and cover everything; so there would be three vertices at distance
at least 3 from each other. Join two vertices of G_12 when their distance is at least 3: the result is a 4-cycle 0 9 5 6 and an 8-cycle 1 8 3 11 2 7 4 10 (vertices numbered
as in the graph6 string), which has no triangle. So γ(G_12) ≥ 4.

*Remark (not used).* Lemma 2 also holds with a third kind of component: (c) there are d in D and a vertex x outside K, joined to d by a path in
G − K, such that every vertex of K is a neighbour of x and N(K) − K ⊆ N[D − d]. The proof is that of kind (b): the cop from d walks to x in G − K, and
whenever the robber leaves K, or attacks, he is caught by a cop on D − d; when the walking cop is on x he catches a robber on K. With this kind only two of
the six graphs are left, G_12 and one with maximum degree 4, `KoDPaOg_?H_Z` **[program, off-CI, script not kept]**.

**Corollary D.** 13 is the least order of a connected graph with cc(G) − c(G) ≥ 2.

*Proof.* Let cc(G) − c(G) ≥ 2. If cc(G) ≤ 3 then c(G) = 1, and cc(G) ≤ 2c(G) = 2 gives cc − c ≤ 1. So cc(G) ≥ 4 and G has at least 12
vertices, with equality only for G_12, where cc − c = 1. The graph `L?ABEagE`gH``c` on 13 vertices has
c = 2 and cc = 4 **[program]**. ∎

## 5. Order 13

**[program, not run in CI]** The same generation for n = 13, followed by the exact game, gives the list in `order13.json`: see RESULT.md for the counts and the two
programs that agree on them.

## 6. More cops

For k = 5: Theorem A gives order at least 14. The 4-regular graph of girth 5 on 19 vertices in `test_problem.py` (found by a search;
the (4,5)-cage) has domination number 5 **[program]**, so cc = 5 by Lemma 3.1 of arXiv:2612.35905 and cc ≤ γ. So the least order for cc ≥ 5 is
between 14 and 19. For cc − c ≥ 3 it is between 16 (Theorem A) and 45 (Construction 3.4 of arXiv:2612.35905).
