# Proofs

Written by the author of this record. A second agent of the same model family re-derived the lemmas, and account D reviewed the text on another model on 2026-12-25 with no error found in the mathematics; this is a review of correctness, not of novelty, and no person has read it (RESULT.md, Review). The finite conditions (A), (B)
and (C) below are checked by `verify.py`; everything else here is a written argument. Section 9 says which
is which.

## 1. Definitions and statements

Graphs are finite, simple and undirected. N(v) and N[v] = N(v) + v are the open and closed neighbourhood;
N[S] is the union of the N[v], v in S. For a graph G:

- iota(G), the **isolation number**: the least |S| such that every edge of G has an end in N[S].
  (Equivalently: G - N[S] has no edge. Also called the vertex-edge domination number.)
- gamma(G), the **domination number**: the least |S| with N[S] = V(G).
- rho(G), the **packing number**: the largest |Q| such that the sets N[v], v in Q, are pairwise disjoint.
  Equivalently |N[v] ∩ Q| <= 1 for every vertex v: if w lies in N[q] and N[q'], then q and q' lie in N[w].

A graph is **chordal** if every cycle of length at least 4 has a chord, and **K4-free** if it has no four
pairwise adjacent vertices. A **2-tree** is K2, or a 2-tree plus a new vertex joined to both ends of an
edge. A **maximal outerplanar graph (MOP)** is a polygon with n >= 3 vertices together with a set of
non-crossing diagonals that cuts it into triangles; its polygon edges are its **outer** edges. The **sun** is
the MOP on 6 vertices formed by a triangle and one further vertex joined to both ends of each of its edges.

**Theorem A.** iota(G) <= rho(G) for every K4-free chordal graph G. In particular this holds for every
2-tree and every MOP. For every k >= 1 there is a MOP with iota = rho = k.

**Theorem B.** gamma(G) <= 2 rho(G) - 1 for every MOP G other than the sun, and the sun has gamma = 2 and
rho = 1. For every k >= 1 there is a MOP with rho = k and gamma = 2k - 1.

**Theorem C.** iota(G) <= 2 rho(G) - 1 for every connected outerplanar graph G other than C5 (one vertex is
allowed), and iota(C5) = 2, rho(C5) = 1. For every k >= 1 there is a connected outerplanar graph with
rho = k and iota = 2k - 1.

Every 2-tree is chordal and K4-free: a new vertex has two neighbours, and they are adjacent, so it is in no
K4 and in no cycle of length at least 4 without a chord. Every MOP is a 2-tree: a triangulated polygon with
at least 4 vertices has a triangle with two outer edges (at least two of them, since the triangles form a
tree under sharing a diagonal), whose tip can be removed.

"K4-free" in Theorem A cannot be replaced by "K5-free": `result.json` holds a 3-tree on 11 vertices with
iota = 2 and rho = 1, and 3-trees are chordal and K5-free.

## 2. Tables of a rooted graph

A **rooted graph** (H; a, b) is a graph H with two different vertices a, b, its roots, given in order. H need
not contain the edge ab.

**States for S.** For S ⊆ V(H) a root r may be given a state:

- I: r is in S;
- D: r is not in S and has a neighbour in S, in H;
- P: r is not in S; it is treated as covered (somebody else promises to cover it);
- U: r is not in S; it is treated as uncovered.

For x, y in {I, D, P, U} say that S **fits** (x, y) if a may be given state x and b state y, and every edge
of H has a covered end. Here a vertex other than a, b is covered if it is in N_H[S], and a root is covered if
its state is not U. (States P and U may be given to any root outside S, whether or not it has a
neighbour in S.) Let f_H(x, y) be the least size of a set that fits (x, y), and infinity if none does.

For x, y in {I, D, P} let g_H(x, y) be the least size of a set S for which a, b may be given the
states x, y and every vertex other than a, b is in N_H[S]; infinity if there is none.

**States for Q.** For Q ⊆ V(H) with |N_H[v] ∩ Q| <= 1 for all v in V(H), a root r may be given state

- M: r is in Q;
- A: r is not in Q;
- Z: no vertex of N_H[r] is in Q.

(A root in state Z may also be given state A.) For x, y in {M, A, Z} let r_H(x, y) be the largest size of such a Q
for which a, b may be given the states x, y, and minus infinity if there is none.

**Lemma 0 (reading off the numbers).** iota(H) is the minimum of f_H(x, y) over x, y in {I, D, U}; gamma(H) is
the minimum of g_H(x, y) over x, y in {I, D}; rho(H) is the maximum of r_H over all pairs of states.

*Proof.* Let S be an isolating set of least size. Give each root state I if it is in S, D if it is in
N(S) \ S and U otherwise; then "covered" means "in N_H[S]", so S fits. Conversely let S fit (x, y) without
state P. A covered root has state I or D, so it is in N_H[S]; hence every edge has an end in N_H[S].
The same argument without U works for gamma: a set that fits (x, y) in {I, D}^2 dominates both roots. For rho: every Q
allowed gives each root state M or A. QED

**Two tables by hand.** Let E be K2 with roots its two vertices, and O the graph with two isolated vertices a, b.
For O: a set S ⊆ {a, b} fits exactly when no state is D, so f_O(x, y) and g_O(x, y) are the number of I's, and infinity
if a D occurs; r_O(x, y) is the number of M's. For E the same holds with these changes: D is allowed for a root when the
other has state I; f_E(U, U) is infinite, since the edge has no covered end; r_E(x, y) is minus infinity
for (M, M), (M, Z) and (Z, M).

## 3. Gluing

Infinity plus anything is infinity, and the same for minus infinity. [s] is 1 if s holds, else 0. A state **splits** as follows:

- for S: I into (I, I); D into (D, P) or (P, D); P into (P, P); U into (U, U);
- for Q: M into (M, M); A into (A, Z) or (Z, A); Z into (Z, Z).

**Lemma 1 (union).** Let H be the union of H1 and H2, where V(H1) ∩ V(H2) = {a, b} and H1, H2 have no edge in
common. With roots a, b everywhere,

    f_H(x, y) = min f_H1(x1, y1) + f_H2(x2, y2) - [x = I] - [y = I],
    r_H(x, y) = max r_H1(x1, y1) + r_H2(x2, y2) - [x = M] - [y = M],

over all splits (x1, x2) of x and (y1, y2) of y. The formula for f also holds for g (without U).

*Proof.* Every vertex v other than a, b lies in one Hi only, and its neighbours in H are its neighbours in Hi. A
neighbour of a root in H is a neighbour in exactly one of H1, H2, since H is simple and they share no edge.

(f, <=) Let Si fit (xi, yi) in Hi. By the rule for I, S1 and S2 contain the same roots, so S = S1 ∪ S2 has size
|S1| + |S2| - [x = I] - [y = I], and S ∩ V(Hi) = Si. The state x may be given to a: for I, P and U this only
says whether a is in S, and for D one of the states x1, x2 is D, so a has a neighbour in S. The same for b. An edge of Hi has an
end that is covered in Hi. If this end is no root, it is in N_Hi[Si] ⊆ N_H[S]. If it is a root, its state in Hi is not U, so its state in H is
not U either, as U splits only into (U, U) and no other state splits into a U. So S fits (x, y).

(f, >=) Let S fit (x, y) in H and Si = S ∩ V(Hi). Take the split (x, x) if x is I, P or U. If x = D, then a
has a neighbour in S in H1 or in H2; take (D, P) or (P, D) accordingly. The same for y. Then Si fits (xi, yi) in Hi: the
states may be given, and an edge e of Hi has an end covered in H, which is covered in Hi, because a non-root v
of Hi has N_Hi[v] = N_H[v], and a root has state U in Hi only if it has state U in H. The sizes add up as before.

(g) The same argument, with "every edge has a covered end" replaced by "every non-root is in N_H[S]".

(r) Q ↔ (Q1, Q2) = (Q ∩ V(H1), Q ∩ V(H2)) is a bijection between the sets Q ⊆ V(H) and the pairs that
agree on {a, b}. For a non-root v of Hi, |N_H[v] ∩ Q| = |N_Hi[v] ∩ Qi|. For a root r let ci be the number of
neighbours of r in Qi, counted in Hi; then r has c1 + c2 neighbours in Q. If r is in Q, the condition at r is c1 + c2 = 0, that is,
both conditions in H1 and H2; this is state M split into (M, M). If r is not in Q, the condition is c1 + c2 <= 1, that
is, one of c1, c2 is 0 and the other at most 1; this is A split into (A, Z) or (Z, A). State Z means c1 = c2 = 0 and r not in Q, which is
(Z, Z). Both inequalities follow. QED

**Lemma 2 (series).** Let H be the union of H1 with roots a, c and H2 with roots c, b, where
V(H1) ∩ V(H2) = {c}. With roots a, b for H,

    f_H(x, y) = min { f_H1(x, I) + f_H2(I, y) - 1,  f_H1(x, D) + f_H2(P, y),  f_H1(x, P) + f_H2(D, y),  f_H1(x, U) + f_H2(U, y) },
    r_H(x, y) = max { r_H1(x, M) + r_H2(M, y) - 1,  r_H1(x, A) + r_H2(Z, y),  r_H1(x, Z) + r_H2(A, y) },

and g satisfies the formula for f without the last term.

*Proof.* As for Lemma 1, but now c is not a root of H. (f, <=) In the first three cases c is in N_H[S] for
S = S1 ∪ S2, so an edge covered at c in H1 or H2 is covered in H. In the fourth, no edge is covered at c in H1 or
H2, so every edge of Hi has a covered end other than c. (f, >=) If S fits (x, y) and c is in S, use the first term; if c has a neighbour in
S in H1 or H2, the second or third; otherwise c is not covered in H, and S1, S2 fit with state U at c. For g, c must be in N_H[S],
so the fourth case does not occur. (r) The condition at c is as for a root in Lemma 1: M for c in Q, and
otherwise A split into (A, Z) or (Z, A). QED

**Lemma 3 (hanging a part on one root).** Let H be the union of H1 with roots a, b and H2 with roots a, z, where
V(H1) ∩ V(H2) = {a}. With roots a, b for H,

    f_H(x, y) = min f_H1(x1, y) + f_H2(x2, w) - [x = I]   over splits (x1, x2) of x and w in {I, D, U},
    r_H(x, y) = max r_H1(x1, y) + r_H2(x2, w) - [x = M]   over splits (x1, x2) of x and w in {M, A, Z}.

*Proof.* The vertex z is no root of H, so by the argument of Lemma 0 its state in H2 must be one of I, D, U, and each
set that fits in H2 with a promise-free z does so with one of them. The rest is the proof of Lemma 1 for the single
root a. (For the table of a graph, w = Z could be left out, since a root in state Z may also be given A. A profile need not have r(x, A) >= r(x, Z), so for profiles all three w are needed.) QED

Write p + E for the union of p with E in the sense of Lemma 1, applied to tables. It adds the edge ab. Exchanging the roots
transposes the tables; call this the mirror image. Lemma 3 with the mirror image hangs a part on b.

**Profiles.** A profile p = (F, R) has a cost table F with entries that are integers or infinity, and a packing
table R with entries that are integers or minus infinity, not all infinite in either. Let s be 1 or 2. A rooted graph H, or a pair
of tables, is **s-covered** by p if there is an integer t with

    f_H(x, y) <= F(x, y) + s t   and   r_H(x, y) >= R(x, y) + t   for all states x, y

(with g_H instead of f_H in section 5).

**Lemma 4.** Let * be the union, the series or the hanging operation. If H1 is s-covered by p1 and H2 by p2, and the
tables p1 * p2 computed by Lemmas 1-3 are s-covered by p, then H1 * H2 is s-covered by p.

*Proof.* Let t1, t2, t be the integers in question. The formulas are minima (maxima) of sums of one entry of each table
and a constant. So they are monotone, and adding s t1 and s t2 to the entries of F1 and F2 adds s (t1 + t2) to the result; the same for
R with t1 + t2. Hence f_H <= F + s (t1 + t2 + t) and r_H >= R + t1 + t2 + t. QED

The same holds for several operations in a row: take for p the table p1 * p2 itself (t = 0) and apply the lemma again. Section 6 uses this for a series followed by the union with E.

**Lemma 5.** Let H be s-covered by p. Let either G = H and p+ = p, or let H not contain the edge ab, G = H plus the edge ab, and p+ = p + E. Write j(p) for the minimum of
the cost table of p+ over the pairs of states without P (Lemma 0) and k(p) for the maximum of its packing table. If j(p) <= s k(p) - d, then iota(G) <= s rho(G) - d
(or gamma(G) <= s rho(G) - d, with g in place of f).

*Proof.* By Lemma 0 and Lemma 4 (E is covered by its own tables, with t = 0), for some integer t: iota(G) <= j(p) + s t <= s (k(p) + t) - d <= s rho(G) - d. QED

## 4. Theorem A

**Lemma 6 (structure).** Let G be a connected K4-free chordal graph, ab an edge of G, |V(G)| >= 3. Write G - ab for G without
the edge ab. Then G - ab arises in one of these ways, where G1, G2 are connected K4-free chordal graphs with fewer vertices than G:

1. union: (G1 - ab) and (G2 - ab), where ab is an edge of G1 and G2;
2. series: G1 with roots a, c and G2 with roots c, b, where ac is an edge of G1 and cb an edge of G2;
3. hanging: (G1 - ab) with roots a, b, where ab is an edge of G1, and G2 with roots a, z, where az is an edge of
   G2; or the same with b in place of a.

*Proof.* G1 and G2 will be induced subgraphs of G, so they are chordal and K4-free. Let C1, ..., Cr be the vertex sets of the
components of G - {a, b}; r >= 1. Each has a neighbour in {a, b}, since G is connected.

*Some C among them has only a as neighbour in {a, b}.* Let G2 = G[C ∪ {a}] and G1 = G[V(G) \ C]. No edge joins C to
V(G) \ (C ∪ {a}). G2 is connected; z is any neighbour of a in C. G1 is connected, since every other component
is joined to a or b, and ab is an edge. b is missing from G2 and C from G1. This is case 3. If C has only b as neighbour, exchange a and b.

*Every Ci has both a and b as neighbours, and r >= 2.* Let G1 = G[C1 ∪ {a, b}] and G2 = G[V(G) \ C1]. This is case 1.

*r = 1, and C = C1 has both a and b as neighbours.*

(i) If P is a shortest path among the paths from a to b with at least one inner vertex and all inner vertices in some set
X ⊆ C, then P has exactly one inner vertex. Indeed, P with the edge ab is a cycle; a chord of it would be an edge
between two vertices of P that are not consecutive on P and are not a and b, and would give a shorter such path that still has an inner
vertex. So the cycle has no chord and has length 3. Hence, taking X = C, a and b have a common neighbour c in C.

(ii) c is the only common neighbour of a and b in C. Suppose c' is another. c and c' are not adjacent, as a, b, c, c' would be a
K4. Let c = x0, x1, ..., xk = c' be a shortest path in G[C]; k >= 2, and only consecutive xi are adjacent. Let j >= 1 be least with
xj adjacent to a. If j >= 2, then a, x0, ..., xj is a cycle of length j + 2 >= 4 without a chord. So j = 1, and x1
is adjacent to a. In the same way x1 is adjacent to b. Then a, b, x0, x1 is a K4, a contradiction.

(iii) In G' = (G - ab) - c the vertices a and b are in different components. Otherwise there is a path from a to b in
G - ab whose inner vertices (at least one) lie in X = C \ {c}, and by (i) a and b have a common neighbour in X, against (ii).

Let B be the component of G' that contains b, V2 = B ∪ {c}, and V1 = V(G) \ B. Then a is in V1, V1 ∩ V2 = {c}, and
the only edge of G between V1 \ {c} and V2 \ {c} is ab. Put Gi = G[Vi]. ac is an edge of G1 and cb of G2. Every component
of G' other than those of a and b is a set of vertices whose only neighbour outside is c, and a and b are adjacent to
c, so G1 and G2 are connected. b is missing from G1 and a from G2. This is case 2. QED

**Conditions (A).** For the list `certificate_a` of 9 profiles, with s = 1, cost tables of kind f and p+ = p + E:

- (A0) j(p) <= k(p) for every p in the list;
- (A1) the tables of O (two isolated roots) are 1-covered by a profile of the list;
- (A2) for all p, q in the list, each of the following is 1-covered by a profile of the list: the series of p + E and q + E; the
  union of p and q; p with q + E hung on a; p with q + E hung on b.

**Proof of Theorem A.** iota and rho add up over components, and a single vertex has iota = 0 and rho = 1. So let G be
connected with at least 2 vertices. We show by induction on |V(G)|: for every edge ab of G, with the roots in either order, (G - ab; a, b) is
1-covered by a profile of the list. If |V(G)| = 2, this is (A1). Otherwise take the parts of Lemma 6. By induction each (Gi minus the
edge between its roots) is covered by a profile, so Gi is covered by the profile + E (Lemma 4 for the union with E, or directly), and
by Lemma 4 and (A2) G - ab is covered. Now (A0) and Lemma 5 with d = 0 give iota(G) <= rho(G). QED

## 5. Theorem B

Let M be K2 or a MOP and ab an edge of M; if M is a MOP, let ab be an outer edge. If M is a MOP, ab lies in exactly one triangle abc of M, and the
diagonals (or outer edges) ac and cb cut M into M1 on the polygon vertices from a to c and M2 on those from c to b. Each of M1, M2 is K2 or a
MOP with ac, respectively cb, as an outer edge, they share only c, and M - ab is their series. So every such (M - ab; a, b) is
built from O by the operation S(X, Y) = series of X + E and Y + E. For given parts the result is determined up to an isomorphism that
fixes the roots.

Five rooted graphs get names: e = O, from K2; T = S(e, e), from the triangle; W = S(T, T); X1 = S(e, W); X2 = S(W, e). W comes from the
MOP on 5 vertices that has a triangle abc and one more vertex on each of ac and cb. The MOP of X1 and of X2 is the sun: a
triangle in the middle (that of W) with one further vertex on each side.

**Conditions (B).** For the list `certificate_b`, with s = 2, cost tables of kind g and p+ = p + E:

- (B0) j(p) <= 2 k(p) - 1 for every p in the list;
- (B1) for all X, Y among the five named graphs except the pairs (e, e), (T, T), (e, W), (W, e), the tables of S(X, Y) are 2-covered by a profile of the list;
- (B2) for X a named graph and p in the list, S(X, p) and S(p, X) are 2-covered by a profile of the list;
- (B3) for p, q in the list, S(p, q) is 2-covered by a profile of the list.

**Proof of the inequality.** By induction on |V(M)|, (M - ab; a, b) is one of the five named graphs or is 2-covered by a
profile of the list: M is K2, or M - ab = S(X, Y) for two smaller parts, and Lemma 4 with (B1)-(B3) applies unless (X, Y) is one of the four
pairs excepted in (B1), whose results are the named graphs T, W, X1, X2. If M - ab is covered, Lemma 5 with d = 1 gives
gamma(M) <= 2 rho(M) - 1. The graphs of T and W have gamma = rho = 1 (one vertex is adjacent to all others). The remaining case is the sun, where
gamma = 2 (no vertex is adjacent to all others; two vertices of the middle triangle dominate) and rho = 1 (any two vertices are at distance at most 2). QED

## 6. Theorem C

Let G be a connected outerplanar graph with n >= 2 vertices. If n >= 3, adding edges as long as the graph stays outerplanar gives a MOP on the same
vertices (an outerplanar graph on n >= 3 vertices to which no edge can be added is a polygon with all its bounded faces triangles; a proof is at the end of this section), so G is a spanning subgraph of a MOP M; if n = 2, let M = G = K2. Let ab be an outer edge of M (ab itself, if n = 2). Now ab need not be an edge of G, and the
tables are those of the parts as they are, with the edge ab if it is present.

A **part** is a rooted graph (H; a, b) that is a spanning subgraph of K2 or of a MOP M with outer edge ab (or K2 itself), such that every component of H
contains a or b. It is **linked** if a and b are in the same component. G is a linked part.

Let H be a part with at least 3 vertices, M its MOP, c, M1, M2 as in section 5, and Hi the subgraph of H with the vertices of Mi and the edges of H that
are edges of Mi. Then H is the series of H1 and H2, or that series plus the edge ab. A component of H1 that contains neither a nor c would be a component of
H without a and b; so H1, and in the same way H2, is a part. If neither H1 nor H2 were linked, the component of c would miss a and b; so at least one is
linked. The series is linked if and only if both are, and with the edge ab the result is always linked.

Four parts get names: K2 (with its edge), P3 and P4 (paths, the roots are the ends), and C5 (the roots are adjacent). Call the series of X and Y the **open** and the same
plus the edge ab the **closed** result. The open result of (K2, K2) is P3; those of (K2, P3) and (P3, K2) are P4; the closed results of (P3, P3), (K2, P4) and
(P4, K2) are C5.

A profile now also says whether it is for linked or for not linked parts, and "covered" includes that this agrees.

**Conditions (C).** For the list `certificate_c`, with s = 2, cost tables of kind f and p+ = p:

- (C0) j(p) <= 2 k(p) - 1 for every profile p for linked parts;
- (C1) the tables of O (not linked) are 2-covered by a profile of the list;
- (C2) for all X, Y that are named parts or profiles of the list, not both not linked, the open and the closed result are 2-covered by a profile of the
  list, except the six results named above.

**Proof of the inequality.** By induction on the number of vertices every part is one of the four named ones or is 2-covered by a profile of the list. For 2 vertices the
parts are K2 and O. For more, use the decomposition above, Lemmas 1, 2 and 4, and (C2). If G is covered, Lemma 5 with d = 1 gives
iota(G) <= 2 rho(G) - 1. K2 and P3 have iota = rho = 1, and P4 has iota = 1 and rho = 2 (its two ends), so the inequality holds for all three. For a single vertex iota = 0 and rho = 1. In C5 the set N[v] misses
an edge for every v, so iota = 2 (two adjacent vertices suffice), and rho = 1. QED

For an outerplanar graph with several components, add up: iota(G) <= 2 rho(G) - m, where m is the number of components that are not C5.

*Proof of the fact used at the start of this section* (added by the reviewer on 2026-12-25; the text called it standard and gave no source). Take a drawing with all vertices on the outer face, of an
outerplanar graph with n >= 3 vertices to which no edge can be added. If the graph were not connected, or had a cut vertex v, then two vertices of different components, or two neighbours of v in
different blocks that follow each other around v, could be joined through the outer face, and all vertices would still be on the outer face. So the graph is 2-connected, and the boundary of its outer
face is a cycle through all vertices: the polygon. Every other edge is a chord of the polygon, and no two chords cross. A bounded face with more than three sides has two vertices that do not follow
each other on it. They are not adjacent, because the chord between them would run through the face; and joining them inside the face keeps all vertices on the outer face. So every bounded face is a
triangle. QED

## 7. The families

**Family A (MOPs with iota = rho = k, on 4k vertices).** Take a MOP on x1, y1, x2, y2, ..., xk, yk with this polygon order (for k = 1, the
edge x1 y1). For each i add a vertex ui joined to xi and yi, and then a vertex wi joined to xi and ui. Each new vertex goes on an outer edge, so the
result is a MOP. N[ui] ∪ N[wi] = {ui, wi, xi, yi}, so an isolating set needs a vertex in this set for the edge ui wi; these k sets are
disjoint, so iota >= k. Any two vertices of {ui, wi, xi, yi} are at distance at most 2, so a packing has at most one of them, and
rho <= k. With iota <= rho both are k.

**Family B (MOPs with rho = k and gamma = 2k - 1, on 7k - 3 vertices).** Start with the vertices b, c0, y, z and the edges c0 b, c0 y, y b, y z, z b.
For i = 1, ..., k - 1 add seven vertices ci, pi, qi, ri, si, ui, vi. Leaving out the index i and writing c' for c(i-1), the new edges are those of the triangle p r s, u joined to p and s, v
joined to s and r, q joined to p and r, then c' joined to q and p, and c joined to p, c' and b. This is a MOP: it can be built by adding, one at a time, vertices on
outer edges, in the order c (on c' b), p (on c c'), q (on p c'), r (on p q), s (on p r), u (on p s), v (on s r); the outer edge c b is then used by
the next step.

*gamma >= 2k - 1.* N[u] = {u, p, s}, N[v] = {v, s, r}, N[q] = {q, p, r, c'}. No vertex lies in all three, since s is the only common vertex of the
first two. So a dominating set has at least two vertices in {u, v, q, p, r, s, c'}. These sets are disjoint for different i, and all are disjoint from
N[z] = {z, y, b}, which also needs a vertex. Total at least 2(k - 1) + 1.

*rho <= k.* The vertices b, y, z, c0, c1, ..., c(k-1) all lie in N[b], so a packing has at most one of them. Any two of p, q, r, s, u, v (with the same i) are at
distance at most 2, since they span a sun; so a packing has at most one of them for each i. Total at most 1 + (k - 1).

The graph is not the sun (7k - 3 is not 6), so 2k - 1 <= gamma <= 2 rho - 1 <= 2k - 1, and rho = k.

**Family C (connected outerplanar graphs with rho = k and iota = 2k - 1, on 6k - 3 vertices).** Take a triangle h, y, z and k - 1 disjoint 5-cycles. For the
i-th cycle pick a vertex qi on it and add a vertex ci joined to h and qi. Every block is an edge, a triangle or a 5-cycle, so the graph is outerplanar.

*iota >= 2k - 1.* Only vertices of the i-th cycle and ci are in the closed neighbourhood of an end of an edge of that cycle. One vertex of this set is not enough to
cover all five edges: ci covers only qi, and a vertex of the cycle leaves the opposite edge uncovered. (h is not adjacent to the
cycle.) So an isolating set has at least 2 vertices in it. The edge yz needs a vertex of {h, y, z}. The sets are disjoint.

*rho <= k.* N[h] contains h, y, z and all ci, and any two vertices of a 5-cycle are at distance at most 2.

The graph is not C5 (6k - 3 is not 5), so Theorem C gives iota = 2k - 1 and rho = k.

## 8. The case tables for Theorem A

Printed by `search.py --tables` from `result.json`, so that condition (A) can be checked by hand. Entries that are not listed are infinite: they claim nothing.
"DP -1" in the cost column means F(D, P) = -1. In the tables below, row p and column q hold the number of a profile that 1-covers the combination; "Series" is the series of p + E and q + E, "Hang"
is p with q + E hung on it. O is covered by profile 5.

| No. | f (cost) | r (packing) |
| --- | --- | --- |
| 1 | II 0 | AA 0, AZ -1, ZA -1, ZZ -2 |
| 2 | II 2, ID 1, IP 1, IU 1, DI 1, DD 0, DP 0, DU 0, PI 1, PD 0, PP 0, PU 0, UI 1, UD 0, UP 0 | AZ 0, ZA 0, ZZ 0 |
| 3 | II 1, ID 0, IP 0, IU 0, PI 0, PD -1, PP -1, PU -1, UI 0, UD -1, UP -1 | MZ 0, ZA -1, ZZ -1 |
| 4 | II 1, IP 0, IU 0, DI 0, DP -1, DU -1, PI 0, PP -1, PU -1, UI 0, UP -1 | AZ -1, ZM 0, ZZ -1 |
| 5 | II 0, IP -1, IU -1, PI -1, PP -2, PU -2, UI -1, UP -2 | MA -1, MZ -1, AM -1, AZ -2, ZM -1, ZA -2, ZZ -2 |
| 6 | II 0, IP -1, IU -1 | AZ -1, ZZ -2 |
| 7 | II 0, PI -1, UI -1 | ZA -1, ZZ -2 |
| 8 | II 1, ID 1, IP 0, IU 2, DI 1, PI 0, UI 2 | AZ 0, ZA 0, ZZ -1 |
| 9 | II 1, IP 0, IU 0, PI 0, PP -1, UI 0 | AA 0, ZZ -1 |

Series (row p, column q)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1** | 1 | 6 | 6 | 6 | 6 | 6 | 1 | 1 | 6 |
| **2** | 7 | 2 | 2 | 4 | 4 | 2 | 7 | 7 | 7 |
| **3** | 7 | 3 | 3 | 5 | 5 | 2 | 7 | 7 | 7 |
| **4** | 7 | 2 | 9 | 4 | 9 | 2 | 7 | 7 | 7 |
| **5** | 7 | 3 | 9 | 5 | 9 | 2 | 7 | 7 | 7 |
| **6** | 1 | 6 | 6 | 6 | 6 | 6 | 1 | 1 | 1 |
| **7** | 7 | 2 | 2 | 2 | 2 | 2 | 7 | 7 | 2 |
| **8** | 1 | 6 | 6 | 6 | 6 | 6 | 1 | 1 | 1 |
| **9** | 7 | 6 | 6 | 6 | 6 | 2 | 1 | 1 | 8 |

Union (row p, column q)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1** | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| **2** | 1 | 2 | 2 | 2 | 2 | 6 | 7 | 8 | 9 |
| **3** | 1 | 2 | 3 | 2 | 3 | 6 | 7 | 8 | 9 |
| **4** | 1 | 2 | 2 | 4 | 4 | 6 | 7 | 8 | 9 |
| **5** | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| **6** | 1 | 6 | 6 | 6 | 6 | 6 | 1 | 1 | 6 |
| **7** | 1 | 7 | 7 | 7 | 7 | 1 | 7 | 1 | 7 |
| **8** | 1 | 8 | 8 | 8 | 8 | 1 | 1 | 1 | 8 |
| **9** | 1 | 9 | 9 | 9 | 9 | 6 | 7 | 8 | 9 |

Hang at a (row p, column q)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1** | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| **2** | 6 | 2 | 2 | 6 | 6 | 6 | 2 | 6 | 6 |
| **3** | 6 | 2 | 3 | 6 | 6 | 6 | 2 | 6 | 6 |
| **4** | 6 | 4 | 4 | 6 | 6 | 6 | 4 | 6 | 6 |
| **5** | 6 | 4 | 5 | 6 | 6 | 6 | 4 | 6 | 6 |
| **6** | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 |
| **7** | 1 | 7 | 7 | 1 | 1 | 1 | 7 | 1 | 1 |
| **8** | 1 | 8 | 8 | 1 | 1 | 1 | 8 | 1 | 1 |
| **9** | 6 | 9 | 9 | 6 | 6 | 6 | 9 | 6 | 6 |

Hang at b (row p, column q)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1** | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| **2** | 7 | 2 | 2 | 7 | 7 | 7 | 2 | 7 | 7 |
| **3** | 7 | 3 | 3 | 7 | 7 | 7 | 3 | 7 | 7 |
| **4** | 7 | 2 | 4 | 7 | 7 | 7 | 2 | 7 | 7 |
| **5** | 7 | 3 | 5 | 7 | 7 | 7 | 3 | 7 | 7 |
| **6** | 1 | 6 | 6 | 1 | 1 | 1 | 6 | 1 | 1 |
| **7** | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| **8** | 1 | 8 | 8 | 1 | 1 | 1 | 8 | 1 | 1 |
| **9** | 7 | 9 | 9 | 7 | 7 | 7 | 9 | 7 | 7 |

## 9. What is checked by program and what is not

- `verify.py` (in CI) checks (A0)-(A2), (B0)-(B3) and (C0)-(C2) in full, with the formulas of Lemmas 1-3. It also compares these formulas with tables found directly from the definitions
  of section 2, for all gluings that lead to at most 5 vertices and for some larger ones, and finds iota, rho and gamma by exhaustive search for the members k = 1, ..., 4 of the three families, for
  the sun, C5 and the two single graphs in `result.json`.
- `second_checker.py`, a program of another author, in test_problem.py: (A0)-(A2), (B0)-(B3) and (C0)-(C2) again, and every entry of the tables in section 8.
- `check_lemmas.py` (in test_problem.py; written by the reviewer) computes both sides of the lemmas and displayed formulas on small cases from the definitions: Lemma 0, the tables of O and E,
  Lemmas 1-3 with the mirror image, Lemmas 4 and 5 on random profiles, Lemma 6 on every edge of every connected K4-free chordal graph with at most 6 vertices, the decompositions of sections 5 and 6,
  the three theorems on all graphs of their classes with at most 6, 10 and 7 vertices, the families for k <= 3, and every entry of section 8. It changes 20 statements in turn and must notice each change.
- Not checked by program: Lemmas 0-6 as general statements, the decompositions in sections 5 and 6, and the lower and upper bounds in section 7 for k >= 5.
- Evidence, not proof: `census.py` (off CI) finds no violation among all small graphs of each class (RESULT.md).
