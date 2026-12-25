# Proofs: graphs whose inertia bound no real weight matrix attains

Reviewed by account D on another model (`claude-fable-5-2`, 2026-12-25; RESULT.md, Review), no error found in the mathematics; not
read by a person. (Before that a second agent of the same model family as the author read this file on
2026-12-24, derived the lemmas again and tested them with its own programs.) Section 8 says which steps a program checks and which rest on this text alone.
The method of sections 1 to 3 is not ours: it is that of J. Sinkovic, "A graph for which the
inertia bound is not tight" (arXiv:1609.02826v1: Lemmas 3, 11 and 14, Observation 15, the last
credited there to Lemma 7.2 of R. J. Elzinga's 2007 thesis), applied to smaller graphs.

## 1. Definitions and standard facts

Graphs are finite and simple, of order n >= 1. alpha(G) is the independence number.

A *real weight matrix* of G is a real symmetric matrix W, rows and columns indexed by V(G), with
zero diagonal and W_ij = 0 whenever ij is not an edge. An edge may have weight 0. A *Hermitian
weight matrix* is a complex Hermitian matrix with the same zeros. Write n+(W), n0(W), n-(W) for
the numbers of positive, zero and negative eigenvalues, and nn(W) = n+(W) + n0(W).

**Fact A (inertia bound, Cvetkovic).** alpha(G) <= nn(W) for each weight matrix W of G, real or
Hermitian. Proof: if S is independent then W[S] = 0, so W is the zero form on the |S|-dimensional
space of vectors supported on S. That space meets the span of the eigenvectors with negative
eigenvalue, on which W is negative definite, only in 0. So |S| + n-(W) <= n.

Applied to -W this gives alpha(G) <= n0(W) + n-(W) as well, so
alpha(G) <= n0(W) + min(n+(W), n-(W)), which is the usual form of the bound.

**Definition.** The bound is *attained* by G over the reals (over the complex numbers) if some real
(Hermitian) weight matrix W has alpha(G) = n0(W) + min(n+(W), n-(W)).

**Fact B.** G attains the bound if and only if some W has nn(W) = alpha(G). If the minimum is
n+(W), then nn(W) = alpha(G); if it is n-(W), then nn(-W) = alpha(G), and -W is a weight matrix.
Conversely, if nn(W) = alpha(G), then n0(W) + min(n+(W), n-(W)) <= alpha(G), and Fact A gives the
other inequality.

**Fact C (interlacing).** For a set S of vertices, nn(W[S]) <= nn(W). Proof: W[S] is nonnegative
definite on a space of dimension nn(W[S]) of vectors supported on S; as in Fact A it meets the
negative space of W only in 0.

## 2. Reduction to connected alpha-critical graphs

An edge e of G is *critical* if alpha(G - e) > alpha(G). G is *alpha-critical* if all its edges are.
The one-vertex graph is alpha-critical. All of this section holds over the reals and over the
complex numbers.

**Lemma 2.1.** If G' is a spanning subgraph of G, alpha(G') = alpha(G), and G' attains the bound,
then so does G. Proof: a weight matrix of G' is one of G, with weight 0 on the other edges.

**Lemma 2.2.** If each component of G attains the bound, so does G. Proof: by Fact B each component
G_i has W_i with nn(W_i) = alpha(G_i). The direct sum of the W_i is a weight matrix of G, and both
nn and alpha add up over components.

**Lemma 2.3.** Each graph G has a spanning alpha-critical subgraph G' with alpha(G') = alpha(G), and
the components of G' are alpha-critical. Proof: delete edges that are not critical, one at a time,
until none is left; alpha does not change. If e lies in the component K of G', then
alpha(G' - e) - alpha(G') = alpha(K - e) - alpha(K), so e is critical in K.

**Lemma 2.4.** If nn(W) = alpha(G) and e is a critical edge of G, then the weight of e in W is not 0.
Proof: otherwise W is a weight matrix of G - e, and Fact A gives alpha(G - e) <= nn(W) = alpha(G).

## 3. The sign of an odd cycle

**Lemma 3.1.** Let W be a real weight matrix of G with nn(W) = alpha(G). Let Z be an induced cycle
of G of odd length 2k + 1, k >= 1, and let (l_1, s_1), ..., (l_t, s_t), t >= 0, be edges l_i s_i of G
such that

- the 2k + 1 + 2t vertices of Z, l_1, s_1, ..., l_t, s_t are distinct;
- for each i, the only neighbour of l_i in the set S_i = {l_i, s_i, ..., l_t, s_t} + V(Z) is s_i
  (put S_(t+1) = V(Z); for t = 0 this condition is empty);
- k + t = alpha(G);
- the edges of Z and the edges l_i s_i have nonzero weight in W.

Then the product of the weights on the edges of Z has the sign (-1)^(k+1).

Proof. Let S = S_1; for t = 0 this is S_(t+1) = V(Z).

*Determinant.* Row l_1 of W[S] has one nonzero entry, w_1 = W(l_1, s_1), in column s_1, and column
l_1 has only the entry w_1, in row s_1. Expanding along this row and then this column gives
det W[S] = -w_1^2 det W[S_2], where S_2 is S without l_1 and s_1. After t such steps

    det W[S] = (-1)^t w_1^2 ... w_t^2 det W[V(Z)].

Z is induced, so W[V(Z)] is the weighted adjacency matrix of a cycle of odd length m = 2k + 1. A
permutation with a nonzero term in its determinant sends every vertex to a neighbour on Z. Its
cycles are transpositions along edges or all of Z; as m is odd, transpositions alone cannot cover Z,
so it is one of the two rotations of Z. For m = 3 these are the two 3-cycles, and for each m they
are different and even. So det W[V(Z)] = 2P, with P the product of the weights of the edges of Z.
Hence det W[S] is not 0, and its sign is (-1)^t sign(P).

*Inertia.* Z has an independent set of size k. Adding l_t, then l_(t-1), and so on down to l_1 keeps
it independent, since the only neighbour of l_i among the vertices of S_i is s_i, which is never
chosen. So alpha(G[S]) >= k + t = alpha(G). By Fact A for G[S] and Fact C,
k + t <= nn(W[S]) <= nn(W) = k + t. As det W[S] is not 0, W[S] has exactly k + t positive
eigenvalues and (2k + 1 + 2t) - (k + t) = k + t + 1 negative ones. So det W[S] has the sign
(-1)^(k+t+1). Comparing the two signs gives sign(P) = (-1)^(k+1).

So in such a position a triangle (k = 1) has positive product and a 5-cycle (k = 2) has negative
product. A set of these cycles that uses every edge an even number of times and has an odd number
of 5-cycles is a contradiction. Sections 4 and 5 each give one.

## 4. The complement of the Groetzsch graph

Let H be the Groetzsch graph: vertices u_i, v_i (i modulo 5) and z, with edges u_i u_(i+1),
v_i u_(i-1), v_i u_(i+1) and v_i z. It has 11 vertices, 20 edges and no triangle. Let G be its
complement: 35 edges. In `result.json`, u_i is the vertex i, v_i is 5 + i and z is 10.

**Theorem 4.1.** Let H* be a triangle-free graph in which every two distinct non-adjacent vertices
have a common neighbour, and which contains the Groetzsch graph as an induced subgraph. Then no real
weight matrix of the complement G* of H* attains the inertia bound.

Proof. H* has no triangle and has an edge, so alpha(G*) = 2. Every edge xy of G* is critical: x and y
are not adjacent in H*, so they have a common neighbour c there, and {x, y, c} spans only the edge xy
in G*. (cx and cy are edges of H*, so not of G*.) Suppose W is real with nn(W) = 2. By Lemma 2.4
all its edge weights are nonzero. Take an induced Groetzsch graph in H*, labelled as above.

(a) In G* the vertices u_0, ..., u_4 span the complement of a 5-cycle, which is the 5-cycle
u_0 u_2 u_4 u_1 u_3. Lemma 3.1 with k = 2 and t = 0 says that the product

    P = w(u_0 u_2) w(u_2 u_4) w(u_4 u_1) w(u_1 u_3) w(u_3 u_0)

is negative.

(b) For each i let Z_i be the triangle z u_(i-1) u_(i+1) of G*; in H* no two of these three are
adjacent, since u_(i-1) and u_(i+1) are at distance 2 on the 5-cycle. Take t = 1, l = v_i, s = u_i.
In H* the vertex v_i is adjacent to z, u_(i-1) and u_(i+1) and not to u_i; so in G* its only
neighbour among z, u_(i-1), u_(i+1), u_i is u_i. The five vertices are distinct and
k + t = 1 + 1 = 2. By Lemma 3.1, w(z u_(i-1)) w(u_(i-1) u_(i+1)) w(u_(i+1) z) > 0.

Multiply (b) over the five values of i. Each w(z u_j) occurs twice, for i = j - 1 and i = j + 1, and
the edges u_(i-1) u_(i+1) are the five edges in P, once each. So P times a nonzero square is positive,
which contradicts (a).

**Corollary 4.2.** No real weight matrix of the complement of the Groetzsch graph attains the bound.
Proof: every two non-adjacent vertices of H have a common neighbour: u_i, u_(i+2) have u_(i+1);
u_i, v_i have u_(i+1); u_i, v_(i+2) have u_(i+1); u_i, v_(i-2) have u_(i-1); v_i, v_j have z;
u_i, z have v_(i+1). These are all the non-adjacent pairs, since v_(i+1) and v_(i-1) are adjacent to
u_i.

**Corollary 4.3.** For every n >= 11 there is a connected graph of order n whose inertia bound is
attained by no real weight matrix. Proof: replace the vertex z of the Groetzsch graph by n - 10
pairwise non-adjacent vertices, each with the neighbours v_0, ..., v_4. The new graph H* has order n,
is triangle-free, contains the Groetzsch graph as an induced subgraph, and non-adjacent vertices
still have a common neighbour (two copies of z have v_0). Theorem 4.1 applies. The complement is
connected: otherwise H* has all edges between two non-empty parts, so, being triangle-free, it has no
edge inside either part and is bipartite, but it contains a 5-cycle.

## 5. The graphs with 23 and 24 edges

Let B be the graph with graph6 code JA]E`IqrAm? on the vertices 0, ..., 10, with the 23 edges

    05 06 08 09  13 14 16 19 1-10  24 27 28  34 36 38 3-10  49  57 59 5-10  68 6-10  7-10

and let C be B with the edge 37 added. With these labels its code is JA]E`iqrAm?; it is isomorphic to
the graph JsOgyOdCzb_.
alpha(B) = alpha(C) = 3. All edges of B are critical in B. In C all edges are critical except 34, 37
and 38. (Checked by program.)

**Theorem 5.1.** No real weight matrix of B, and none of C, attains the inertia bound.

Proof. The argument is the same for both graphs. Suppose W is real with nn(W) = 3. The edges
05, 06, 08, 09, 13, 1-10, 24, 27, 28, 49, 57 and 59 are critical in both graphs, so their weights are
nonzero by Lemma 2.4. No other weight is used. Lemma 3.1 applies to four cycles, all with k + t = 3:

| Z | pairs (l, s) | S | sign of the product along Z |
| --- | --- | --- | --- |
| 5-cycle 0 5 7 2 8 | (1, 3) | 0 1 2 3 5 7 8 | negative |
| 5-cycle 0 8 2 4 9 | (10, 1) | 0 1 2 4 8 9 10 | negative |
| 5-cycle 2 4 9 5 7 | (6, 0) | 0 2 4 5 6 7 9 | negative |
| triangle 0 5 9 | (2, 4), (3, 1) | 0 1 2 3 4 5 9 | positive |

The conditions of the lemma, read off the edge list:

- 0 5 7 2 8: edges 05, 57, 27, 28, 08; the other pairs 02, 07, 25, 58, 78 are not edges. The
  neighbours of 1 are 3, 4, 6, 9, 10, of which only 3 lies in S.
- 0 8 2 4 9: edges 08, 28, 24, 49, 09; the other pairs 02, 04, 29, 48, 89 are not edges. The
  neighbours of 10 are 1, 3, 5, 6, 7, of which only 1 lies in S.
- 2 4 9 5 7: edges 24, 49, 59, 57, 27; the other pairs 25, 29, 45, 47, 79 are not edges. The
  neighbours of 6 are 0, 1, 3, 8, 10, of which only 0 lies in S.
- 0 5 9: edges 05, 59, 09. The neighbours of 2 are 4, 7, 8, of which only 4 lies in S. Among
  0, 1, 3, 5, 9 the only neighbour of 3 is 1. (That s = 1 is adjacent to 9 does not matter.)

The extra edge 37 of C has both ends in S only in the first row, where it joins s = 3 to 7 on Z, as
38 joins it to 8 in both graphs; the lemma puts no condition on such edges.

Multiply the four products. Each of the nine edges
05, 08, 09, 24, 27, 28, 49, 57, 59 occurs in exactly two of the four cycles, so the result is a nonzero
square, hence positive. But the signs multiply to (-1)(-1)(-1)(+1) = -1. Contradiction.

## 6. The least order, and order 11

**Theorem 6.1.** Every graph of order at most 10 attains the inertia bound with a real weight matrix.
So 11 is the least order of a graph for which no real weight matrix attains it.

Proof. `result.json` holds a list of connected alpha-critical graphs with an integer weight matrix W,
nn(W) = alpha, for each one of order at most 10. verify.py checks each matrix, and generates all
connected alpha-critical graphs of order at most 10 itself to see that none is missing (section 7).
Given a graph G of order at most 10, take G' as in Lemma 2.3. Its components are connected
alpha-critical graphs of order at most 10, so they attain the bound; by Lemmas 2.2 and 2.1 so do G'
and G. The second sentence follows with Corollary 4.2.

The first sentence is not new: Elzinga and Gregory (2010) state it for n <= 10 from their own
computer search, without certificates.

**Theorem 6.2 (rests on a computation outside CI).** Exactly three graphs of order 11 do not attain
the inertia bound with a real weight matrix: the complement of the Groetzsch graph, B and C.

Proof. By sections 4 and 5 these three do not. Let G be a graph of order 11 that does not, and let G'
be a spanning alpha-critical subgraph with alpha(G') = alpha(G) as in Lemma 2.3. By Lemma 2.1, G' does
not attain the bound. If G' were disconnected, its components would have order at most 10, and Theorem
6.1 and Lemma 2.2 would give a contradiction. So G' is connected. There are 573 connected
alpha-critical graphs of order 11 (the computation outside CI; RESULT.md); 571 of them have a weight
matrix in `result.json`, and the other two are the Groetzsch complement and B. So G' is one of these
two. If G is not G', let e be an edge of G that is not in G'. Then alpha(G) <= alpha(G' + e) <=
alpha(G'), so all three are equal, and by Lemma 2.1 the graph G' + e does not attain the bound. The
record has a weight matrix for every graph F + e with F the Groetzsch complement or B, e a non-edge of
F and alpha(F + e) = alpha(F), except when F + e is isomorphic to C. So G' is B and G' + e is C up to
isomorphism. If G has a further edge f, then in the same way C + f does not attain the bound, but the
record has a weight matrix for every C + f with alpha(C + f) = 3. So G is C.

**Theorem 6.3 (order 11 rests on the same computation outside CI).** Every graph of order at most 11
attains the inertia bound with a Hermitian weight matrix.

Proof. A real weight matrix is Hermitian, so by Theorem 6.2 only three graphs are left. For each the
record has a matrix over the Gaussian integers with nn(W) = alpha.

So the least of nn(W) over real weight matrices and the least over Hermitian ones differ for these
three graphs. The proofs above do not carry over: for Hermitian W the two rotations of a cycle
contribute P and its conjugate, so det W[V(Z)] = 2 Re(P), and the real parts of the products are not
multiplicative.

## 7. How verify.py generates the alpha-critical graphs of order n

Fix a >= 1. For m >= 0 let class(a, m) hold the graphs P such that

- alpha(P) = a if m = 0, and a + 1 - m <= alpha(P) <= a if m >= 1;
- each edge xy of P lies in a vertex set of size at least a + 1 - m that spans no edge except xy.

**Lemma 7.1.** (i) class(a, 0) is the set of alpha-critical graphs with alpha = a. (ii) If P is in
class(a, m), m >= 1, and v is a vertex of P, then P - v is in class(a, m + 1). (iii) The same holds for
m = 0 if v is not isolated.

Proof. (i) A set of size a + 1 that spans only xy is an independent set of P - xy, and conversely an
independent set of size a + 1 of P - xy spans xy if alpha(P) = a. (ii) Deleting v lowers alpha by at
most 1. A set for the edge xy of P - v, with v left out, loses at most one vertex, keeps x and y, and
still spans only xy. (iii) The sets are as in (ii). For alpha: class(a, 1) asks for alpha(P - v) = a.
Let vx be an edge. It is critical, so some set I of size a + 1 spans only vx, and I - v is an
independent set of size a in P - v.

Let G be a connected alpha-critical graph of order n >= 2 with alpha(G) = a. Delete a vertex of largest
degree, again and again, until one vertex is left. The first deleted vertex is not isolated, so by the
lemma the graph of order k met on the way is in class(a, n - k). So G is found by starting with the graph
of order 1 and, for k = 2, ..., n, adding to each graph found so far a vertex with every possible
neighbourhood that makes it a vertex of largest degree and puts the result into class(a, n - k). One
graph of each isomorphism class is kept.

critical_extend.c uses the case m = 0 alone: it reads all graphs P of order n - 1 from nauty's geng and
finds the neighbourhoods N of a new vertex v directly. With M the family of independent sets of size
a = alpha(P) in P, the graph P + v is alpha-critical with alpha = a if and only if N meets every member
of M, each x in N is the only element of N in some member of M, and each edge xy of P is critical in P or
lies in a set of size a that spans only xy and is disjoint from N. (The first condition says that
alpha(P + v) = a; the second that the edges at v are critical, by sets that contain v; the third that
the edge xy is critical, by a set without v or with v.) As in (iii), alpha(P) = a is necessary when v
is not isolated. critical_cover.c uses no extension at all: it reads all connected graphs of order n.

## 8. What is checked by program and what is not

- Checked by verify.py from the definitions, in integers, in CI: the weight matrices; the list of
  connected alpha-critical graphs of order at most 10; that alpha, critical edges and each
  determinant det W[S] of sections 4 and 5 are as used there (each determinant is expanded over all
  permutations and is one monomial) and that the resulting signs conflict; that the graphs one edge
  above the exceptions have weight matrices; the Hermitian matrices.
- Checked by programs outside CI only: that there are no other connected alpha-critical graphs of order 11.
- Tested on small cases from the definitions by check_lemmas.py (added by the reviewer on 2026-12-25, run by
  test_problem.py; 77 statements): Facts A to C on random integer and Gaussian-integer matrices; Lemmas 2.1 to 2.4 on all
  graphs of small order; the determinant formula, the bound alpha(G[S]) >= k + t and the sign of Lemma 3.1; every step of
  Theorem 4.1 and Corollary 4.3 for n = 11 to 14; every row of the table of Theorem 5.1; Lemma 7.1 and the three
  conditions of section 7 on all graphs of order at most 6. A test on cases can refute a statement; it proves none.
- Not reached by any program: the proofs themselves; Theorem 4.1 for a general H* and Corollary 4.3 for n >= 15; that no
  real matrix at all attains the bound for the three graphs (the steps of the proofs are tested, and random matrices as a
  sample); section 7 for orders above 6.
