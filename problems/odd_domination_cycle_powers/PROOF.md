# Proof: odd dominating sets of complements of cycle powers

Sources:

- [CKG] Y. Caro, W. F. Klostermeyer, J. L. Goldwasser, "Odd and residue domination numbers of a graph", Discuss. Math. Graph Theory 21 (2001) 119-136.
- [CK] Y. Caro, W. F. Klostermeyer, "The odd domination number of a graph", J. Combin. Math. Combin. Comput. 44 (2003) 65-83.
- [CKY] Y. Caro, W. F. Klostermeyer, R. Yuster, "Connected odd dominating sets in graphs", Discuss. Math. Graph Theory 25 (2005) 225-239.

Graphs are finite and simple. N[v] is v with its neighbours. A set D of vertices is *odd dominating* if |N[v] ∩ D| is odd for every vertex v. Every graph has such a set (Sutner), and g(G) is the least size of one. co-G is the complement of G. G(n, k) is the complement of the k-th power of the n-cycle: the vertices are the residues mod n, and u, v are joined if u - v is one of k + 1, ..., n - k - 1 mod n. If n <= 2k + 1 there are no edges and g = n. Let n >= 2k + 2 from now on.

v2(m) is the exponent of 2 in m. Let K be the even one of k and k + 1 and L the odd one, and let e = gcd(n, K), d = gcd(n, L). Then d is odd, and gcd(d, e) = 1. A set of residues is *m-periodic*, for m | n, if it does not change when m is added. P + Q is the symmetric difference.

**Theorem A.**

(i) If v2(n) <= v2(K), the odd dominating sets of G(n, k) are exactly the sets P + Q of odd size with P d-periodic and Q e-periodic. We have g = n/max(d, e) if n is odd and g = n/e if n is even.

(ii) If v2(n) > v2(K), they are exactly the sets D_0 + P + Q with P d-periodic, Q e-periodic and D_0 = {v : v mod 2e < e}. Every one of them has exactly n/2 elements, so g = n/2.

**Corollary** ([CKG], Conjecture 1). If n is odd, then g >= max(floor(n/(k + 1)), n/gcd(n, k(k + 1))).

*Proof.* For n >= 2k + 2, g = n/max(d, e), where max(d, e) <= k + 1 and max(d, e) divides de = gcd(n, k(k + 1)). For n <= 2k + 1, g = n. QED

**Theorem B.** For every odd h >= 5 there is a graph G of order h with g(G) + g(co-G) = 2h, and for every even n >= 6 one of order n with g(G) + g(co-G) = 2n - 3.

These sums are the largest possible: 2n is trivial, and 2n - 3 for even n >= 6 is Theorem 11 of [CK]. (It is printed there for all even n. For n = 2 and n = 4 it fails: K_2 and its complement have the sum 1 + 2 = 3, two disjoint edges and the 4-cycle have 2 + 4 = 6.) So the two parts of [CKG], Problem 7, which is Problem 4 of [CK], are answered.

**Theorem C.** Let n >= 2k + 3. Then G(n, k) has an odd dominating set that induces a connected graph, except exactly when 8 divides n, n >= 16, k is n/2 - 2 or n/2 - 3, and (n, k) is not (24, 9).

This answers the three problems of section 4 of [CKY]. The second one asks whether k = 3 and k = 4 always work: k = 3 could be an exception only for n = 10 or 12, and k = 4 only for n = 12 or 14, and none of these is a multiple of 8. The third asks whether n = 4 mod 8 always works.

**Theorem D.** Let q be a sequence of zeros and ones, infinite in both directions, with q(j) + q(j + k) + q(j + k + 1) + q(j + 2k + 1) even for all j. Then its period divides 2k(k + 1), and the sequence that starts with 1 and 2k zeros has least period 2k(k + 1).

The odd dominating sets of G(n, k), read round the cycle, are such sequences ([CK], p. 71, formula (b)), so this answers Problem 2 of [CK].

## 1. Polynomials

Let R = F_2[x]/(x^n + 1). A set S of residues is the polynomial with a term x^s for each s in S. J is the whole set, (x^n + 1)/(x + 1). For S in R we have S J = |S| J. Put

    A = (1 + x^k)(1 + x^(k+1))/(1 + x).

The neighbourhood of 0 in the cycle power is x + ... + x^k + x^(-1) + ... + x^(-k) = (x + ... + x^k)(1 + x^(-k-1)) = x^(-k) A, and these 2k residues are different. N[v] in G(n, k) is everything but the neighbourhood of v in the cycle power. So |N[v] ∩ D| is |D| minus the number of elements of D that are neighbours of v in the cycle power, and, as that neighbourhood is symmetric,

    (1)   D is odd dominating in G(n, k) if and only if D A = (|D| + 1) J in R.

(The factor x^(-k) is a unit that fixes J.)

## 2. The kernel of A

Write n = 2^s m with m odd, and t = v2(K) >= 1. Then x^n + 1 = (x^m + 1)^(2^s), and x^m + 1 has m different roots in an algebraic closure of F_2. For such a root z let o_z(f) be the multiplicity of z as a root of f. Then f = 0 in R if and only if o_z(f) >= 2^s for all z.

The root z has multiplicity 2^t in 1 + x^K if z^K = 1, that is, if z^e = 1, and otherwise 0. It has multiplicity 1 in 1 + x^L if z^L = 1, that is, if z^d = 1, and otherwise 0. As gcd(K, L) = 1, only z = 1 is a root of both. So

- o_1(A) = 2^t + 1 - 1 = 2^t, and for z != 1: o_z(A) = 2^t if z^e = 1, o_z(A) = 1 if z^d = 1, and 0 otherwise;
- o_1(J) = 2^s - 1, and o_z(J) = 2^s for z != 1.

Let B = (1 + x^d)(1 + x^e)/(1 + x). Since v2(e) = min(s, t), the same count gives min(o_z(A), 2^s) = min(o_z(B), 2^s) for all z, and o_z(B) <= 2^s, so B divides x^n + 1. Hence S A = 0 if and only if S B = 0, for S in R, and the solutions form a space of dimension deg B = d + e - 1. The d-periodic sets are the S with S(1 + x^d) = 0; they are solutions and form a space of dimension d. The e-periodic sets are solutions as well, a space of dimension e. A set with both periods has period gcd(d, e) = 1, so it is empty or everything. So the sets P + Q form a space of dimension d + e - 1:

    (2)   S A = 0 if and only if S = P + Q with P d-periodic and Q e-periodic.

## 3. Proof of Theorem A

**(i) s <= t.** If |D| is even, (1) says D A = J. But o_1(D A) >= 2^t >= 2^s > o_1(J). So |D| is odd and D A = 0, and (2) gives the sets.

Sizes: by the Chinese remainder theorem a residue mod de is a pair (i, j) of residues mod d and mod e. If P uses a of the d classes and Q uses b of the e classes, then |P + Q| = w n/(de) with w = a(e - b) + b(d - a), 0 <= a <= d, 0 <= b <= e. Here n/(de) is odd, because v2(e) = s and d is odd. So |P + Q| is odd if and only if w is odd, that is, if ae + bd is odd.

- *n even.* Then e is even, and w is odd exactly if b is odd. For fixed b with 1 <= b <= e - 1, w is linear in a, so w >= min(bd, (e - b)d) >= d. For a = 0, b = 1 we have w = d. So g = n/e.
- *n odd.* Then d and e are odd, and w is odd exactly if a + b is odd. If 1 <= b <= e - 1, then w >= d as before. If b = 0, then a is odd and w = ae >= e. If b = e, then a is even, d - a is odd and w = e(d - a) >= e. So w >= min(d, e), with equality for (a, b) = (1, 0) or (0, 1), and g = n/max(d, e).

**(ii) s > t.** If |D| is odd, then D A = 0, but o_1(D A) = 0 + 2^t < 2^s. So |D| is even and D A = J.

We have v2(e) = t < s, so 2e divides n and D_0 is well defined. An element f of R is J if and only if o_z(f) >= 2^s for all z != 1 and o_1(f) = 2^s - 1. Now o_1(A) = o_1(B) = 2^t, and for z != 1 we have o_z(D) + o_z(A) >= 2^s if and only if o_z(D) + o_z(B) >= 2^s. So D A = J if and only if D B = J. As D_0(1 + x^e) = J, we get D_0 B = J(1 + x^d)/(1 + x) = d J = J. So D_0 A = J. By (2) all solutions of D A = J are the sets D_0 + P + Q. For every solution o_1(D) = 2^s - 1 - 2^t >= 1, so |D| is even, and D is odd dominating by (1).

Size: 1 + x^(de) is a multiple of 1 + x^d and of 1 + x^e, whose greatest common divisor is 1 + x, so it is C B with a polynomial C. The multiplicity of 1 is 2^t in both 1 + x^(de) and B, so C(1) = 1. So D(1 + x^(de)) = J C = J: of v and v + de exactly one is in D, for each v. So D and D shifted by de are complements of each other, and |D| = n/2. QED

*Remark.* The proof of Theorem 12 in [CKG], where n is a power of 2, says that G(n, k) has no odd dominating set of odd size. That is right there, since (ii) applies. The reason given for it uses only that n is even, and for other even n the statement can fail: {0, 4, 8} is an odd dominating set for n = 12, k = 3.

## 4. Proof of Theorem C

**n odd.** All degrees of G(n, k) are even, so the set of all vertices is odd dominating. As n - k - 1 >= k + 2, there are edges with the differences k + 1 and k + 2, and the graph is connected.

**n even.** Then n >= 2k + 4, and k + 1, k + 2, k + 3 are differences of edges.

(a) *v2(n) <= v2(K).* Let D be the set of all v that are not divisible by e. It is e-periodic, and |D| = (n/e)(e - 1) is odd, so D is odd dominating. We show that it induces a connected graph.

Let e > 2. For two neighbours v, v + 1 in D the vertices v + k + 2 and v - k - 1 are adjacent to both. If neither were in D, e would divide 2k + 3, but e is even. If v is divisible by e, then v - 1 and v + 1 are in D, and v + k + 2 and v - k - 2 are adjacent to both. If they were not in D, e would divide k + 2; as e divides k or k + 1, e would be 1 or 2. So all of D is connected, going round the cycle.

Let e = 2. D is the set of the odd residues. For v odd and j even, v + j is in D, and it is adjacent to v and v + 2 if k + 3 <= j <= n - k - 1. If n >= 2k + 6 this range has an even number in it. If n = 2k + 4 it is {k + 3}, which is fine for odd k. For n = 2k + 4 and k even, e = gcd(2k + 4, k) = gcd(4, k) = 2 gives k = 2 mod 4, so 8 divides n and v2(n) >= 3 > 1 = v2(K), which is not case (a).

(b) *v2(n) > v2(K).* Then v2(e) = v2(K), 2e divides n, and K/e is odd. Let N = n/(2e) and K = e + 2em. The number n - 2K is a multiple of 2e, and it is positive, since n >= 2k + 4 >= 2K + 2. Write n - 2K = 2ec with c >= 1. Then N = 2m + 1 + c. The differences K + 1, ..., n - K - 1 all belong to edges.

(b1) D_0 consists of the blocks T_i = 2ei + {0, ..., e - 1} for i mod N. Adding K + r with 1 <= r <= 2ec - 1 to 2ei + a gives 2e(i + m) + a + e + r, and a + e + r runs from a + e + 1 <= 2e to a + e + 2ec - 1 >= 2ec + e - 1. So every vertex of T_i is joined to every vertex of T_(i+m+1), ..., T_(i+m+c). If c >= 2, then T_i and T_(i+1) are both completely joined to T_(i+m+2), so D_0 induces a connected graph. If c = 1 and N = 2, the two blocks are completely joined. So D_0 will do unless c = 1 and N >= 4, that is, n = 2K + 2e and N = 2m + 2 >= 4.

(b2) *n = 2K + 2e, N >= 4, e >= 4.* Let C = {0, e + 1, 2, 3, ..., e - 1}; it has one element of each pair {a, a + e} with 0 <= a < e. Let D be the set of all v with v mod 2e in C. D and D_0 differ in an e-periodic set, so D is odd dominating. Write (h, i) for h + 2ei with h in C, i mod N. For h, h' in C the difference h' - h is not e or -e, and there is one r with 1 <= r <= 2e - 1 and h + K + r = h' mod 2e, namely r = h' - h - e + 2eu with u = 0 if h' - h > e, u = 1 if |h' - h| < e, and u = 2 if h' - h < -e. So (h, i) is joined to (h', i + m + u). With h' = h this says that (h, i) is joined to (h, i + m + 1). As 2(m + 1) = N, two steps lead from (h, i) to (h', i + u - 1). Go from 0 to e + 1, where u = 0, then to 2 and back to 0, where u = 1 both times. So (0, i) is connected with (0, i - 1), for every i, and every (h, j) is connected with some (0, i). So D induces a connected graph.

(b3) *n = 2K + 2e, N >= 4, e = 2.* Then K = n/2 - 2, n = 4N with N even, so 8 divides n and n >= 16; and k is K or K - 1, that is, n/2 - 2 or n/2 - 3. Conversely, for these n and k we have v2(K) = 1 and are in this case.

Let k = K. The edges have the differences n/2 - 1, n/2, n/2 + 1. Here d = gcd(2k + 4, k + 1) = 1, so every odd dominating set is D_0 + Q with Q 2-periodic, which is a rotation of the pattern 1100 1100 .... It contains v + n/2 together with v, because 4 divides n/2, and these two are joined. So D is connected if and only if D modulo n/2 is connected when elements at distance 1 are joined. The components are the runs 11, and there are n/8 >= 2 of them modulo n/2.

Let k = K - 1. The differences are n/2 - 2, ..., n/2 + 2, and d = gcd(2k + 6, k) is 1 or 3. If d = 1, the set is again a rotation of 1100 1100 ..., and now elements at distance 1 or 2 are joined modulo n/2. The gaps 00 separate the runs, so there are n/8 >= 2 components. If d = 3, then 24 divides n, and the odd dominating sets D_0 + P + Q are 12-periodic, where 12 divides n/2. Again D is connected if and only if D modulo n/2 is connected when elements at distance at most 2 are joined. If there are gaps of at least two zeros, the number of components is the number of such gaps modulo n/2. The four choices of Q give rotations of D_0, and a rotation turns P into another 3-periodic set, so let the set be D_0 + P. The eight patterns are

    P empty: 110011001100, and P everything: 001100110011, with three gaps in 12 places;
    P = multiples of 3: 010111101000, and its complement 101000010111;
    P shifted by 1: 100001011110, and its complement 011110100001;
    P shifted by 2: 111010000101, and its complement 000101111010.

Read round the circle, the last six have exactly one gap of at least two zeros in 12 places. So the number of components is at least n/24, and it is n/24 for the last six. It is 1 only for n = 24, where k = 9; the other cases have no connected odd dominating set. QED

## 5. Proof of Theorem B

A(G) is the adjacency matrix over F_2, 1 the all-one vector, J the all-one matrix, I the identity. A set D is odd dominating in G if and only if (A(G) + I) D = 1, and in co-G if and only if (A(G) + J) D = 1, since A(co-G) + I = A(G) + J.

**Lemma 1.** Let H have odd order h, all degrees even, A(H) + I nonsingular, and the kernel of A(H) equal to {0, 1}. Then g(H) = g(co-H) = h.

*Proof.* All degrees are even in both graphs, so the set of all vertices is odd dominating in both. In H it is the only one. In co-H let (A + J) z = 0 with A = A(H). Then A z = |z| 1. The sum of the entries of A z is 1^T A z = 0, as A 1 = 0, so |z| h is even, |z| is even and A z = 0. So z is 0 or 1, and it is not 1, since h is odd. So the odd dominating set is unique here too. QED

**Lemma 2.** Let H be as in Lemma 1 with h >= 5, let u be a vertex, and let y be the solution of A(H) y = 1 + e_u with y_u = 0, where e_u is the unit vector. Let G be H with a new vertex w that is joined to u and to all neighbours of u. Then g(G) = h and g(co-G) = |y| + 2.

*Proof.* The range of A(H) consists of the vectors with an even number of ones, because A(H) is symmetric with kernel {0, 1}. So y exists, since h - 1 is even, and it is unique with y_u = 0.

In G the closed neighbourhoods of u and w are equal. The rows of (A(G) + I) D = 1 say that D|_H + D_w e_u solves the equation for H. So it is 1, and D is everything without u or without w. So g(G) = h.

Now let A(G) z = 0, and put z' = z|_H, y' = z' + z_w e_u. The rows of the vertices v != u of H give (A(H) y')_v = 0. The row of u gives (A(H) y')_u + z_w = 0, and the row of w gives (A(H) y')_u + z_u = 0. So A(H) y' is 0 or e_u, and as it has an even number of ones it is 0, so z_u = z_w = 0. Then y' is 0 or 1 with y'_u = 0, so y' = 0 and z = 0. So A(G) is nonsingular. Its inverse is alternating as well, so 1^T A(G)^(-1) 1 = 0. If (A(G) + J) z = 0, then z = |z| A(G)^(-1) 1, hence |z| = 0 mod 2 and z = 0. So co-G has just one odd dominating set D. If |D| were odd, then A(G) D = 1 + 1 = 0 and D would be empty. So |D| is even and A(G) D = 1. With y' = D|_H + D_w e_u the rows give (A(H) y')_v = 1 for v != u and D_u = D_w = 1 + (A(H) y')_u. So A(H) y' = 1 + D_u e_u. It has an even number of ones and h is odd, so D_u = D_w = 1. Then y'_u = 0 and y' = y. Outside u and w the sets D and y agree, so |D| = |y| + 2. QED

**Construction.** Let xy be an edge and c another vertex of a graph H, and let r be even. comb(H, xy, c, r) arises from H by replacing the edge xy by a path x, s_1, ..., s_r, y, adding a vertex l_i joined to s_i for each i, and joining all s_i and l_i to c. For r = 0 it is H.

**Lemma 3.** If all degrees of H are even, so are those of comb(H, xy, c, r). A(comb) + I is nonsingular if and only if A(H) + I is. For r >= 2 the kernel of A(comb), restricted to the vertices of H, is that of A(H*), where H* arises from H by deleting xy and changing whether c is joined to x, and to y; and the restriction is one-to-one.

*Proof.* The degrees are 4 for s_i and 2 for l_i, c gets 2r more, and x and y keep theirs. Write s_i, l_i, h for the values of a vector z at s_i, l_i, c, and s_0 = z_x, s_(r+1) = z_y.

Let (A + I) z = 0. The row of l_i gives l_i = s_i + h. The row of s_i gives s_(i-1) + s_i + s_(i+1) + l_i + h = 0, so s_(i-1) = s_(i+1). As r is even, s_1 = s_(r+1) = z_y and s_r = s_0 = z_x. So x sees the value z_y and y sees z_x, as in H, and c receives the sum of all s_i + l_i = h, which is rh = 0. So the other rows are those of H, and z on H determines z.

Let A z = 0. The row of l_i gives s_i = h. The row of s_i gives l_i = s_(i-1) + s_(i+1) + h, so l_1 = z_x, l_r = z_y and l_i = h for 1 < i < r. Now x sees h instead of z_y, y sees h instead of z_x, and c receives rh + z_x + z_y + (r - 2)h = z_x + z_y. These are the rows of H*. QED

**The graphs.** Let F_r = comb(C_5, 23, 0, r) and G_r = comb(C_7, 56, 3, r) for even r >= 0, where C_m has the vertices 0, ..., m - 1 in this order. The orders 5 + 2r and 7 + 2r are all the odd numbers from 5 on.

- A(C_m) + I is nonsingular if 3 does not divide m, since z_(i-1) + z_i + z_(i+1) = 0 for all i makes z 3-periodic, so constant, with 3 z_0 = 0. The kernel of A(C_m) for odd m is {0, 1}, since z_(i-1) = z_(i+1).
- For C_5 the graph H* has the edges 01, 12, 34, 40, 02, 03. The rows of 1, 2, 3, 4 give z_0 = z_2, z_1 = z_0, z_4 = z_0, z_3 = z_0.
- For C_7 it has the edges 01, 12, 23, 34, 45, 60, 35, 36. The rows of 4, 5 give z_3 = z_5 = z_4; the row of 3 gives z_2 = z_6; the rows of 0, 1, 2, 6 give z_1 = z_6, z_0 = z_2, z_1 = z_3, z_0 = z_3. So all are equal.

So Lemma 1 applies to all F_r and G_r, which proves the first part of Theorem B.

For the second part take u = 0. In F_r let y be everything but {0, 1, 4}, in G_r everything but {0, 3, 4}. As A(H) 1 = 0, the equation A(H) y = 1 + e_0 says that the left-out set T meets the neighbourhood of 0 in an even number of vertices and every other neighbourhood in an odd number. In F_r: 0 has 1 and 4 in T; 1 has 0; 4 has 0; 2 has 1; 3 has 4; s_i and l_i have 0. In G_r: 0 has none; 1 has 0; 2 has 3; 3 has 4; 4 has 3; 5 has 4; 6 has 0; s_i and l_i have 3. So |y| = h - 3, and Lemma 2 gives a graph of order n = h + 1 with sum h + (h - 3) + 2 = 2n - 3. QED

## 6. Proof of Theorem D

The characteristic polynomial of the recurrence is f = 1 + x^k + x^(k+1) + x^(2k+1) = (1 + x^k)(1 + x^(k+1)) = (1 + x^K)(1 + x^L). Let K = 2^t K' with K' odd. The roots of f are the K'-th roots of unity, with multiplicity 2^t, and the L-th ones, with multiplicity 1, and only 1 is both, with multiplicity 2^t + 1. In 1 + x^(2KL) all of them have the multiplicity 2^(t+1) >= 2^t + 1. So f divides 1 + x^(2KL), and every solution has a period that divides 2KL = 2k(k + 1).

Let q be the solution that starts with q(0) = 1 and 2k zeros. *Its least period is the least N >= 1 such that f divides 1 + x^N.* To see this, let V be the space of all solutions, of dimension 2k + 1, and let E be the shift, (Eq)(j) = q(j + 1), so that f(E) = 0 on V. If f divides 1 + x^N, then E^N = 1 on V, and N is a period of q. Conversely let E^N q = q. As the constant term of f is 1, solutions can be continued to the left, and E is invertible on V. For i = 0, 1, ..., 2k the solution E^(-i) q has the value 1 at the place i and 0 at the places i + 1, ..., 2k. So these 2k + 1 solutions are linearly independent, and so are q, Eq, ..., E^(2k) q. Let r be the remainder of 1 + x^N on division by f. Then r(E) q = (1 + E^N) q = 0, and r has degree at most 2k, so r = 0.

Let N = 2^a N' with N' odd. The root 1 needs 2^a >= 2^t + 1, so a >= t + 1. The roots of unity of the orders K' and L need K' | N' and L | N', where gcd(K', L) = 1. So N >= 2^(t+1) K' L = 2k(k + 1). QED

*Remark: an odd dominating set with this period.* Let n = 2k(k + 1) = 2KL, which is at least 2k + 2, and let D be the set of the residues j mod n with q(j) = 1, for the q above. Then D is an odd dominating set of G(n, k). For f = (1 + x) A is its own reciprocal, so the recurrence says that D A (1 + x) = 0 in R, and D A is 0 or J. Here d = L and e = K. If D A = 0, then by (2) D is P + Q with an L-periodic P and a K-periodic Q, and q has the period KL, against the least period 2KL. So D A = J. As v2(n) = v2(K) + 1, part (ii) of the proof of Theorem A says that D is odd dominating. So 2k(k + 1) is the largest period of an odd dominating set of a complement of the k-th power of a cycle.

## 7. What is checked by program

check_lemmas.py recomputes from the definitions: formula (1) of the neighbourhood, (2) and Theorem A for all n <= 32; Theorem C with the sets named in its proof for n <= 80, and by all sets where they are few; what Lemmas 1 to 3 say about the graphs F_r and G_r, the vector y and the sums, for all orders up to 44 (not the lemmas for other graphs, except Lemma 3 on three cycles); the bound 2n - 3 of [CK] on 4,000 random graphs; and Theorem D for k <= 15. The multiplicities in section 2 are only checked through (2).
