# Proof: graphs with symmetric hitting times need not be regular

The question is Problem 2.1 of A. Georgakopoulos, "On walk-regular graphs and graphs with symmetric hitting times", arXiv:1211.5689.

All graphs are finite, simple and connected. For a graph G let n be the number of vertices, m the number of edges and d(u) the degree of u. H(u,v) is the expected number of steps of the simple random walk from u to the first visit of v. G is called *reversible* if H(u,v) = H(v,u) for all u and v. L is the Laplacian matrix of G, L^+ its Moore-Penrose inverse, z(u) = (L^+)_uu, and
r(u,v) = z(u) + z(v) - 2(L^+)_uv, the effective resistance between u and v. The sum over v ~ u runs over the neighbours of u.

**Theorem 1.** Let G have at least two vertices. G is reversible if and only if for every vertex u the sum of r(u,v) over v ~ u is 2 - d(u)/m.

The direction from left to right is Theorem 2 of S. Tamura, "On the regularity of graphs with symmetric hitting times" (2026).

**Theorem 2.** Let X be a vertex-transitive, k-regular connected graph with N vertices, k >= 1, and let p, q >= 1. Let G(X;p,q) consist of q disjoint copies of X and, for every vertex x of X, of p further vertices, each joined to the q copies of x and to nothing else. Let T be the trace of (L_X + pI)^(-1). Then G(X;p,q) is reversible if and only if

  (*)  (q-1) T = N - 2/(k+2p).

**Theorem 3.** For a >= 4 let b = a(a-3)/2, let X be the complete multipartite graph with a parts of b vertices, p = b and q = (a-3)(a^2-2)/2. Then G(X;p,q) is reversible, and its vertices have the two degrees q and q + a - 3.

So a reversible graph need not be regular, and its degrees can differ by any given positive integer. A walk-regular graph is regular, so it need not be walk-regular either. The least example of Theorem 3 has 72 vertices of degrees 7 and 8.

## 1. Proof of Theorem 1

Let J be the matrix of ones. L is symmetric, its kernel consists of the constant vectors, and L L^+ = I - J/n. Regard d as a vector; the sum of its coordinates is 2m.

**(1)** H(u,v) = (L^+ d)(u) - (L^+ d)(v) + 2m (z(v) - (L^+)_uv).

Both sides are 0 for u = v. The numbers H(.,v) are determined by H(v,v) = 0 and d(u)H(u,v) = d(u) + sum of H(w,v) over w ~ u for u != v, that is, L applied to H(.,v) is d(u) at every u != v. There is only one solution: the difference of two solutions is 0 at v, and at every other vertex it is the mean of its values at the neighbours; where its absolute value is largest, all neighbours have the same value, and so on along a path to v, so it is 0. For the right side, L gives d - (2m/n)1 - 2m(e_v - (1/n)1) = d - 2m e_v, which is d(u) at u != v. This proves (1).

Put g = m z - L^+ d. By (1), H(u,v) - H(v,u) = 2(g(v) - g(u)). So G is reversible if and only if g is constant, that is, if and only if Lg = 0. The (u,u) entry of L L^+ = I - J/n is

  d(u)z(u) - sum over v ~ u of (L^+)_uv = 1 - 1/n.

Hence the sum of r(u,v) over v ~ u is

  d(u)z(u) + sum of z(v) - 2 sum of (L^+)_uv = 2 - 2/n - (d(u)z(u) - sum of z(v)) = 2 - 2/n - (Lz)(u),

and with L L^+ d = d - (2m/n)1

  (Lg)(u) = m(Lz)(u) - d(u) + 2m/n = m(2 - sum of r(u,v) over v ~ u) - d(u).

This is 0 exactly if the sum is 2 - d(u)/m. QED

**(2)** *(Foster)* The sum of r(u,v) over all edges uv is n - 1. For it is the trace of L L^+ = I - J/n. In the same way, if E' is a set of edges and L' the Laplacian of the graph with the same vertices and the edges E', the sum over E' is the trace of L' L^+.

## 2. Proof of Theorem 2

G = G(X;p,q) is connected. The further vertices have degree q and the copy vertices k + p. We have n = N(p+q) and m = pqN + qNk/2 = qN(k+2p)/2.

*The edges inside the copies.* Let E' be the set of these edges and L' as in (2). Let f_0, ..., f_(N-1) be an orthonormal basis of eigenvectors of L_X with the eigenvalues 0 = t_0 < t_1 <= ... <= t_(N-1), f_0 constant. The vertices of G are the pairs of a vertex x of X and one of p + q places, p for the further vertices and q for the copies. So the functions on the vertices of G are the
orthogonal sum of the spaces F_i of the functions f_i(x)c(place), and L and L' map each F_i to itself. On F_i, L' is multiplication by t_i on the copy places and 0 on the others, and L is t_i on the copy places plus the Laplacian of the complete bipartite graph of the p and the q places. So F_i splits into three parts, orthogonal to each other, and L and L' map each of them into itself. Then so does L^+, and on a part where L is invertible it is the inverse of L there. The parts are:

  - c is 0 on the further places and has sum 0: L = t_i + p and L' = t_i, dimension q - 1;
  - c is 0 on the copy places and has sum 0: L' = 0;
  - c is constant on the p places and constant on the q places: in the basis of the two normalised indicator functions L has the rows (q, -(pq)^(1/2)) and (-(pq)^(1/2), p + t_i), with determinant q t_i, and L' = diag(0, t_i).

For i >= 1 the third part contributes t_i * q/(q t_i) = 1 to the trace of L' L^+, and for i = 0 nothing, because there L' = 0. The first part contributes (q-1) t_i/(t_i + p), and the sum of t_i/(t_i + p) over all i is N - pT. So the sum of r over E' is (q-1)(N - pT) + N - 1.

*The other edges.* By (2) the sum of r over all edges is N(p+q) - 1. So over the pqN edges between further vertices and copies it is

  N(p+q) - 1 - (q-1)(N - pT) - (N - 1) = pN + (q-1)pT.

The automorphisms of X and the permutations of the p places and of the q places act on G, and they are transitive on the pN further vertices and on the qN copy vertices. An automorphism does not change r. So the sum of r over the edges at a further vertex is the same for all pN of them, and it is 1 + (q-1)T/N.

*The condition.* By Theorem 1, G is reversible if and only if the sum of r over the edges at u is 2 - d(u)/m for all u. For a further vertex this says 1 + (q-1)T/N = 2 - 2/(N(k+2p)), which is (*). If it holds for the further vertices, then it holds for the copy vertices too: there both sides are constant, and summed over all vertices of G both sides give 2n - 2, by (2) and
because the sum of the degrees is 2m. QED

## 3. Proof of Theorem 3

Here N = ab, k = (a-1)b, and X is connected and vertex-transitive. L_X has the eigenvalues 0 once, (a-1)b with multiplicity a(b-1) and ab with multiplicity a - 1. For the complement of X consists of a complete graphs with b vertices, and its Laplacian L_c has the eigenvalues 0, a times, and b, a(b-1) times; and L_X = ab I - J - L_c, so on the vectors with sum 0 each eigenvalue is ab minus one of L_c. With p = b

  T = 1/b + a(b-1)/(ab) + (a-1)/(b(a+1)) = 1 + (a-1)/(b(a+1)),  k + 2p = (a+1)b.

With b = a(a-3)/2, which is an integer and at least 2,

  T = (a^3 - 2a^2 - a - 2)/(a(a+1)(a-3)),  N - 2/(k+2p) = (a^3(a+1)(a-3)^2 - 8)/(2a(a+1)(a-3)),

and q - 1 = (a-1)(a^2 - 2a - 4)/2. So (*) is the identity

  (a-1)(a^2 - 2a - 4)(a^3 - 2a^2 - a - 2) = a^3(a+1)(a-3)^2 - 8

between polynomials: both sides are a^6 - 5a^5 + 3a^4 + 9a^3 - 8. The number q is an integer, because a - 3 is even for odd a and a^2 - 2 is even for even a. The further vertices have degree q, the copy vertices k + p = ab = a^2(a-3)/2 = q + (a-3). QED

## 4. Two related questions

- S. Tamura (p. 80) names graphs of diameter two and graphs with at most two different degrees as natural cases. The graph with 112 vertices in section 5 has both properties and is not regular. So these cases do not make the graph regular.
- J. L. Palacios and G. Markowsky (arXiv:2007.07348, p. 8) ask whether a reversible graph must be walk-regular and whether it must be regular. The graph with 20 vertices in section 5 is regular, reversible and not walk-regular.

## 5. The graphs in result.json

The file has each graph as a graph6 string. verify.py checks these strings in CI from the definition of the hitting times, without Theorems 1 to 3. search.py builds the graphs with 24, 72 and 112 vertices from the descriptions below, and a test in CI compares the strings; the graph with 20 vertices is given by its string only.

- 20 vertices, regular of degree 8, two vertices lie in different numbers of closed walks of the same length.
- 24 vertices (s,x), s = 0 or 1, x mod 12. For s = 0, x is joined to x+2, x-2, x+3 and x-3; for s = 1, x is joined to x+2, x-2, x+4, x-4 and x+6; (0,x) is joined to (1,x), (1,x+4) and (1,x+8). Degrees 7 and 8, diameter 3.
- 72 vertices: Theorem 3 with a = 4, so b = p = 2 and q = 7. Degrees 7 and 8.
- 112 vertices (s,b,e,t) with s, b, t = 0 or 1 and e mod 14. For different s: joined if e is the same. For s = 0: joined if exactly two of b, e, t are different. For s = 1: joined if exactly one of e and t is different, whatever b is. Degrees 31 and 32, diameter 2.
