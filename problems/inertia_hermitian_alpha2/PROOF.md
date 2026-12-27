# Hermitian weight matrices of graphs with independence number 2: orders up to 14, and the complement of the Clebsch graph

Written on 2026-12-26 by account D for this folder. Reviewed for correctness on 2026-12-27 by account A, on another model (RESULT.md, Review). Sections 5.1 and 5.2 follow Lemmas 2.1 and 2.2 of Z. Chen and X.-D. Zhang, arXiv:2611.27000v1, and are
proved here in full so that nothing rests on a preprint.

## 1. Definitions and statements

Graphs are finite and simple. alpha(G) is the independence number. A *weight matrix* of a graph G on n vertices is a complex Hermitian n x n matrix W with W_ii = 0 for all i and W_ij = 0 for every
non-edge ij; an edge may have weight 0. For a Hermitian matrix M, nn(M) is the number of eigenvalues >= 0 with multiplicity, and n_+(M), n_-(M) are the numbers of positive and negative ones. nn(G) is the
least nn(W) over the weight matrices W of G. Z* is the conjugate transpose, M > 0 means Hermitian positive definite, M >= 0 positive semidefinite, and A ∘ B is the entrywise product.
I is the identity matrix, J the all-ones matrix and **1** the all-ones vector.

**Inertia bound (known; Cvetković).** alpha(G) <= nn(W) for every weight matrix W of G. *Proof.* Let S be independent and N the span of the eigenvectors of W with negative eigenvalues, so dim N = n − nn(W)
and v*Wv < 0 for every nonzero v in N. For v supported on S, v*Wv = 0, because W_ij = 0 for i, j in S. So the coordinate space of S meets N only in 0, and |S| + n − nn(W) <= n. ∎

A graph *attains the bound* if nn(G) = alpha(G). An edge e of G is *needed* if alpha(G − e) > alpha(G). A graph T is *maximal triangle-free* if it has no triangle and every two non-adjacent vertices
have a common neighbour. (For at least 3 vertices this says that T is triangle-free and no edge can be added. K_2 and K_1 are included.)

- **Lemma 1 (the certificate).** Let W be Hermitian n x n and Z a complex n x k matrix. If Z Z* − W > 0, then nn(W) <= k.
- **Lemma 2 (edge-minimal graphs).** (a) If H is a spanning subgraph of G, then nn(G) <= nn(H). (b) Every graph G with alpha(G) = 2 has a spanning subgraph H with alpha(H) = 2 in which every edge is needed.
  (c) A graph H on at least 2 vertices has alpha(H) = 2 and every edge needed if and only if its complement is maximal triangle-free.
- **Lemma 3 (generating the lists).** Let T be maximal triangle-free on n + 1 >= 3 vertices, v a vertex of least degree and S its neighbourhood. Then there is a maximal triangle-free graph T' on the other n
  vertices such that T is T' without its edges inside S, with v joined to every vertex of S.
- **Theorem 1 (by computation).** Every graph G with alpha(G) = 2 on at most 14 vertices attains the bound: nn(G) = 2.
- **Theorem 2.** Let Γ be a d-regular graph on n vertices with adjacency eigenvalues d = λ_1 >= λ_2 >= ... >= λ_n and λ_2 > 0, and let G be a graph on the same vertices none of whose edges is an edge of Γ.
  Then nn(G) > (d − λ_n)/(λ_2 − λ_n).
  (Theorem 4.1 of Chen and Zhang has ">=", for 0 < d < n − 1, and does not need λ_2 > 0. The strict inequality comes from a term that their proof of Lemma 2.2 drops.)
- **Corollary 1.** Let G_16 be the complement of the Clebsch graph. Then alpha(G_16) = 2 and nn(G_16) >= 3: no Hermitian weight matrix attains the inertia bound for G_16.
- **Corollary 2.** The least order of a graph with independence number 2 that does not attain the bound is 15 or 16.
- **Proposition 3 (what a matrix for 15 vertices would look like).** Let v be a vertex of the Clebsch graph, G_15 = G_16 − v, P the 10 vertices adjacent to v in G_16, and Q the other 5 vertices of G_15.
  Let W be a nonsingular weight matrix of G_15 with nn(W) = 2. Then the principal submatrix of W^{-1} on P is negative semidefinite. If moreover the principal submatrix W[Q] is nonsingular, then W[Q] has exactly 2
  positive eigenvalues. If G_15 attains the bound, it has a weight matrix W with nn(W) = 2 for which W and W[Q] are both nonsingular.

Whether G_15 attains the bound is **not decided** here (section 6).

## 2. Lemmas 1 and 2

**Lemma 1.** Put Y = Z Z* − W and K = {v : Z*v = 0}, a subspace of dimension at least n − k. For a nonzero v in K, v*Wv = |Z*v|^2 − v*Yv = −v*Yv < 0. Let E be the span of the eigenvectors of W with eigenvalues >= 0;
v*Wv >= 0 on E, so E meets K only in 0, and nn(W) = dim E <= n − dim K <= k. ∎

**Lemma 2.** (a) A weight matrix of H is a weight matrix of G: it is zero at the non-edges of H, which include the non-edges of G. (b) Delete edges of G, one at a time, as long as the independence number stays 2.
When this stops, every edge is needed. (c) Let T be the complement of H. alpha(H) <= 2 says that T has no triangle. alpha(H) >= 2 says that T has an edge. Given alpha(H) = 2, an edge xy of H is needed exactly if
H − xy has an independent set of 3 vertices; it must contain x and y, so this says that some z is adjacent in H to neither x nor y, that is, x and y have a common neighbour in T. So "alpha(H) = 2 and every edge
needed" says: T has an edge, no triangle, and every two non-adjacent vertices of T have a common neighbour. A graph on at least 2 vertices with the last property has an edge. ∎

By Lemma 2 and the inertia bound, Theorem 1 follows once every complement H of a maximal triangle-free graph on 2 to 14 vertices has a weight matrix W with nn(W) <= 2, and by Lemma 1 it is enough to give Z with
2 columns and W with Z Z* − W > 0.

## 3. Lemma 3

T − v has no triangle. Add edges to T − v, one at a time, as long as no triangle arises, and call the result T'. T' is triangle-free on n >= 2 vertices and no edge can be added to it; then every two non-adjacent
vertices of T' have a common neighbour (otherwise the edge between them could be added), so T' is maximal triangle-free. Let xy be an added edge. x and y are not adjacent in T, so they have a common neighbour in T.
If some common neighbour z were different from v, then z is adjacent to x and y in T − v and in every graph between T − v and T', and xy could not have been added. So v is a common neighbour: x and y are in S.
Hence T − v is T' without some edges inside S. T has no edge inside S, because v with such an edge is a triangle; so T − v is T' without all its edges inside S. ∎

Consequence: all maximal triangle-free graphs on n + 1 vertices are found from all on n vertices by trying every T' and every set S, deleting the edges inside S, adding a vertex joined to S, and keeping the
maximal triangle-free results. Since v has least degree in T, S may be restricted to sets with |S| <= the degree in the new graph of every other vertex. `verify.py` uses the restriction; `search.py` does not.
Both programs also skip a set S when some other vertex has no neighbour in S: in T such a vertex would have no common neighbour with v.

## 4. Theorem 1

`result.json` lists, for n = 2, ..., 14, the complements H of the maximal triangle-free graphs on n vertices (1, 1, 2, 3, 4, 6, 10, 16, 31, 61, 147, 392, 1274 graphs), each with a matrix Z with 2 columns and a
weight matrix W of H, both over the Gaussian integers, with Z Z* − W > 0. `verify.py` generates the lists again with its own code (Lemma 3), compares them with the record up to isomorphism, and tests positive
definiteness exactly: Y = A + iB (A, B real) is positive definite exactly if the real symmetric matrix with blocks (A, −B; B, A) is, and that is tested by the signs of its leading principal minors (Sylvester's
criterion), computed with integers. By Lemma 1, nn(W) <= 2, and nn(W) >= 2 by the inertia bound. With Lemma 2 this is Theorem 1. ∎

The numbers of graphs agree with the published numbers of maximal triangle-free graphs (House of Graphs; STATEMENT.md). The matrices were found in floating point and rounded; only the exact test counts.

## 5. Theorem 2 and the Clebsch graph

For a Hermitian matrix M with spectral decomposition M = Σ μ_i p_i p_i*, the *spectral parts* are M_+ = Σ_{μ_i > 0} μ_i p_i p_i* and M_- = Σ_{μ_i < 0} |μ_i| p_i p_i*. So M = M_+ − M_-, both parts are >= 0,
M_+ M_- = 0, and rank M_+ = n_+(M).

### 5.1 Lemma 4 (normalisation)

*Let A be Hermitian n x n with zero diagonal. Then there are ε > 0 and a diagonal matrix D with positive diagonal entries d_1, ..., d_n such that B = D(A + εI)D satisfies*

    (B_+)_ii = 1/2 for every i,     rank B_+ = nn(A),     B_ii = ε d_i^2 > 0 for every i.

*Proof.* Choose ε > 0 smaller than |μ| for every negative eigenvalue μ of A, and put C = A + εI. An eigenvalue μ of A gives the eigenvalue μ + ε of C, which is positive if μ >= 0 and negative if μ < 0. So
n_+(C) = nn(A). Also C_ii = ε.

Let 𝒟 be the set of diagonal matrices S with positive entries s_1, ..., s_n and s_1 s_2 ⋯ s_n = 1, and Φ(S) = tr((SCS)_+), the sum of the positive eigenvalues of SCS. Φ is continuous, because the eigenvalues
of a Hermitian matrix depend continuously on it.

(i) *Φ has a minimum on 𝒟.* tr(M_+) >= tr(M) for every Hermitian M, so Φ(S) >= tr(SCS) = ε Σ s_i^2. On the set {S in 𝒟 : Φ(S) <= Φ(I)} every s_i is at most (Φ(I)/ε)^{1/2}, and then, the product being 1, every
s_i is bounded below by a positive constant. This set is closed and bounded inside the positive orthant, hence compact, and Φ has a minimum on it, which is its minimum on 𝒟.

(ii) *For U, V >= 0: tr((U − V)_+) <= tr U.* Let Π be the orthogonal projection on the span of the eigenvectors of U − V with positive eigenvalues. Then tr((U − V)_+) = tr(Π(U − V)) = tr(ΠU) − tr(ΠV), and
tr(ΠV) = tr(ΠVΠ) >= 0, tr(ΠU) = tr(U^{1/2} Π U^{1/2}) <= tr U.

(iii) Let S_0 be a minimiser, H = S_0 C S_0 and h_i = (H_+)_ii. Since H_+ = H + H_- and H_- >= 0, h_i >= H_ii = ε s_i^2 > 0. Let g be the geometric mean of h_1, ..., h_n and E the diagonal matrix with entries
(g/h_i)^{1/2}; its determinant is 1, so E S_0 is in 𝒟. By (ii) with U = E H_+ E and V = E H_- E,

    Φ(E S_0) = tr((E H_+ E − E H_- E)_+) <= tr(E H_+ E) = Σ (g/h_i) h_i = n g <= Σ h_i = Φ(S_0),

the last step being the inequality of the arithmetic and geometric means. S_0 is a minimiser, so equality holds throughout, and equality of the means gives h_1 = ... = h_n = g.

(iv) Put D = S_0/(2g)^{1/2} and B = DCD = H/(2g). Then B_+ = H_+/(2g) has diagonal entries 1/2, B_ii = ε d_i^2, and rank B_+ = n_+(B) = n_+(C) = nn(A), because B and C are congruent (Sylvester's law of inertia). ∎

### 5.2 Lemma 5 (the inequality)

*Let B be Hermitian n x n with (B_+)_ii = 1/2 for every i, and put δ_i = B_ii. Let F be a Hermitian matrix with F ∘ B = 0, and a, b, c, r real numbers with c > 0 and*

    aI + cJ <= F <= bI + rJ          (in the order of Hermitian matrices).

*Let ρ be the largest eigenvalue of B_+ and u a unit eigenvector for it. Then*

    c ρ <= (b − a)/2 − b Σ_i δ_i |u_i|^2,          and          rank(B_+) ρ >= n/2.          (1)

*Proof.* By Schur's product theorem (the entrywise product of two positive semidefinite Hermitian matrices is positive semidefinite; I. Schur, J. Reine Angew. Math. 140 (1911), 1–28, as cited by Chen and Zhang),

    (F − aI − cJ) ∘ B_+ >= 0     and     (bI + rJ − F) ∘ B_- >= 0.

Now I ∘ B_+ = (1/2) I, J ∘ M = M, and I ∘ B_- is the diagonal matrix with entries (B_+)_ii − B_ii = 1/2 − δ_i. With Δ the diagonal matrix of the δ_i the two matrices are

    F ∘ B_+ − (a/2) I − c B_+     and     (b/2) I − b Δ + r B_- − F ∘ B_-.

Their sum is >= 0, and F ∘ B_+ − F ∘ B_- = F ∘ B = 0. So

    (b − a)/2 · I − b Δ − c B_+ + r B_- >= 0.          (2)

tr B_+ = n/2 > 0, so ρ > 0, and B_- u = B_- B_+ u/ρ = 0. Evaluating (2) at u gives the first part of (1). The second part: n/2 = tr B_+ <= rank(B_+) ρ. ∎

### 5.3 Proof of Theorem 2

Let W be a weight matrix of G and F the adjacency matrix of Γ. Apply Lemma 4 to A = W: B = D(W + εI)D. F has zero diagonal, and F_ij ≠ 0 only for edges ij of Γ, which are non-edges of G, where
B_ij = d_i W_ij d_j = 0. So F ∘ B = 0.

F **1** = d **1**, and on the orthogonal complement of **1** the eigenvalues of F are λ_2, ..., λ_n. Hence

    λ_n I + ((d − λ_n)/n) J <= F <= λ_2 I + ((d − λ_2)/n) J :

on **1** all three matrices give d **1**, and on the orthogonal complement of **1**, which all three map into itself, they are λ_n I, F and λ_2 I. So Lemma 5 applies with a = λ_n, b = λ_2,
c = (d − λ_n)/n and r = (d − λ_2)/n. Here c > 0: tr F = 0 and λ_1 >= λ_2 > 0 give λ_n < 0 <= d. By Lemma 4, δ_i = ε d_i^2 > 0 for every i, and b = λ_2 > 0, so b Σ δ_i |u_i|^2 > 0 and (1) gives

    c ρ < (λ_2 − λ_n)/2,     so     nn(W) = rank B_+ >= n/(2ρ) > n c/(λ_2 − λ_n) = (d − λ_n)/(λ_2 − λ_n).

W was any weight matrix of G. ∎

### 5.4 Corollaries 1 and 2

The Clebsch graph Γ_16 (STATEMENT.md) is 5-regular on 16 vertices and triangle-free, and its adjacency matrix A satisfies A^2 + 2A − 3I = 2J (`verify.py` checks the three facts on the recorded graph, and that the
recorded graph is the one of STATEMENT.md). On the orthogonal complement of **1**, J acts as 0, so (A + 3I)(A − I) = 0 there and the eigenvalues other than λ_1 = 5 are 1 or −3; the trace 0 = 5 + m − 3(15 − m)
gives m = 10 eigenvalues 1. So λ_2 = 1 > 0, λ_16 = −3 and (d − λ_n)/(λ_2 − λ_n) = 8/4 = 2. By Theorem 2 with G = G_16, nn(G_16) > 2. Γ_16 has an edge and no triangle, so alpha(G_16) = 2. This is Corollary 1.

Corollary 2: by Theorem 1 no graph with independence number 2 on at most 14 vertices fails to attain the bound, and G_16 has 16 vertices. ∎

(For G_16 the proof reads: (2) is 2I − Δ − B_+/2 + B_-/4 >= 0, so ρ < 4, while tr B_+ = 8, so B_+ has rank at least 3.)

## 6. Fifteen vertices

G_15 = G_16 − v is the complement of the Clebsch graph minus a vertex; alpha(G_15) = 2. It is the one graph on 15 vertices for which the numerical search of this folder finds no weight matrix with 2 eigenvalues
>= 0 (RESULT.md). **No proof is given that nn(G_15) >= 3**, and no matrix that shows nn(G_15) = 2.

Theorem 2 does not apply: the Clebsch graph minus a vertex is not regular, and for G_15 as an induced subgraph of G_16 inequality (2) only gives 15/2 = tr B_+ <= 2ρ < 8. RESULT.md records the variants of
Lemma 5 that were tried.

**Proof of Proposition 3.** For a column vector w indexed by the vertices of G_15 and supported on P, let W' be the matrix of order 16 with blocks (W, w; w*, 0). It is a weight matrix of G_16: the new vertex v is
adjacent in G_16 exactly to P. W is nonsingular, so by the additivity of inertia for Schur complements (E. V. Haynsworth, Linear Algebra Appl. 1 (1968), 73–81: for a Hermitian matrix with a nonsingular principal
block M, the numbers n_+, n_-, n_0 are those of M plus those of the Schur complement of M), n_-(W') = n_-(W) + n_-(−w*W^{-1}w). nn(W) = 2 and W nonsingular give n_-(W) = 13. If w*W^{-1}w > 0, then n_-(W') = 14
and nn(W') = 2, against Corollary 1. So w*W^{-1}w <= 0 for every w supported on P: the principal submatrix (W^{-1})[P] is negative semidefinite.

Let W[Q] be nonsingular, and R = W[P] − W[P,Q] W[Q]^{-1} W[Q,P] its Schur complement in W. Then det W = det W[Q] det R, so R is nonsingular, and (W^{-1})[P] = R^{-1}. A nonsingular negative semidefinite
matrix is negative definite, so R^{-1} and R are negative definite: n_-(R) = 10. By Haynsworth's theorem, n_-(W) = n_-(W[Q]) + n_-(R), so n_-(W[Q]) = 3, and W[Q], nonsingular of order 5, has 2 positive eigenvalues.

Last sentence. Let W_0 be a weight matrix of G_15 with nn(W_0) = 2, so n_-(W_0) = 13. Weight matrices near W_0 have at least 13 negative eigenvalues, hence nn = 2 by the inertia bound. The determinant is a
polynomial in the real and imaginary parts of the weights, and so is det W[Q]. Their product is not the zero polynomial: at the adjacency matrix of G_15 the first is ≠ 0 (`check_lemmas.py` computes it), and
the second is the determinant of the adjacency matrix of K_5, which is 4, because Q is a clique of G_15 (its vertices are the neighbours of v in the triangle-free Clebsch graph). A nonzero polynomial does
not vanish on an open set, so for some weight matrix W near W_0 both W and W[Q] are nonsingular. ∎

So a proof that nn(G_15) >= 3 could aim at this: in a weight matrix W of G_15 with 13 negative eigenvalues, chosen with W and W[Q] nonsingular, the five vertices of Q (a clique of G_15) carry a block with two
positive eigenvalues, although for
every vertex x the block on the non-neighbours of x has exactly one eigenvalue >= 0 (the principal submatrix on x and its non-neighbours is 0 ⊕ that block, and by Cauchy's interlacing theorem a
principal submatrix of W has at most nn(W) = 2 eigenvalues >= 0; the block is not empty and has trace 0, so it has at least one). This was not carried further.

## 7. What is checked by program and what is not

- Lemma 1: `verify.py` uses it; `check_lemmas.py` computes nn(W) for recorded matrices by a second method (the characteristic polynomial and Descartes' rule of signs, exact because all roots are real) and
  compares with 2; it also tests the lemma on random integer matrices.
- Lemma 2: `check_lemmas.py` takes every graph on at most 7 vertices with independence number 2, deletes edges that are not needed, and finds the result among the complements of the maximal triangle-free graphs;
  part (c) is tested on all graphs with at most 6 vertices.
- Lemma 3 and the lists: both programs generate the lists, by different code; for at most 7 vertices `check_lemmas.py` also finds the maximal triangle-free graphs by going through all graphs.
- Theorem 1: `verify.py`, in CI, exact.
- Lemma 4: `check_lemmas.py` repeats step (iii) numerically (floats): starting from S = I it applies E again and again, checks that Φ never increases, and that the limit has (B_+)_ii = 1/2 and rank B_+ = nn(A).
  The existence of a minimiser is a compactness argument and is not something a program can check.
- Lemma 5: on the matrices B produced for Lemma 4 from random weight matrices of the complements of C_5, the Petersen graph, K_{3,3} (λ_2 = 0, where (1) need not be strict) and the Clebsch graph, both sides of (1) and
  the least eigenvalue of the matrix in (2) are computed (floats). The spectral facts about the Clebsch graph are exact (`verify.py`).
- Theorem 2 and Corollary 1: a written proof. As a test, not a proof: the search finds no weight matrix of G_16 with 2 eigenvalues >= 0 (best least eigenvalue of Y below 0 in every run).
- Proposition 3: the inertia formula is tested on random Hermitian integer matrices (exact); the determinant of the adjacency matrix of G_15 is computed exactly. The proposition itself cannot be tested, since no
  matrix as in its hypothesis is known.
- Not checked by any program: the compactness step of Lemma 4, and Theorem 2 itself.
