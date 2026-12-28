# Proof: two extremal problems on singular values of tournament matrices

The source is D. A. Gregory, S. J. Kirkland, "Singular values of tournament matrices", Electron. J. Linear Algebra 5 (1999) 39-52.

A tournament matrix M of order n is a matrix with entries 0 and 1 and M + M^T = J - I, where J is the matrix of ones. We write i -> j if M_ij = 1. The matrix is irreducible if the tournament is strongly connected. The singular values are s_1(M) >= ... >= s_n(M) >= 0. U_n is the matrix of the transitive tournament, i -> j for all i < j. S_n comes from U_n by
turning one arc: n -> 1 in place of 1 -> n. A copy of a matrix is one with rows and columns renumbered by the same permutation.

**Theorem 1.** Let n >= 3 and let M be an irreducible tournament matrix of order n. Then s_1(M) <= s_1(S_n), with equality only if M is a copy of S_n.

This is the conjecture on pp. 51-52 of the source.

**Theorem 2.** For n >= 4, s_1(S_n) = 1/(2 sin(t/2)), where t is the only root in (0, pi/(2n-5)) of tan(pi/4 - (2n-5)t/4) = sin t/(cos t + 2 sin(t/2)).

**Theorem 3.** Let n >= 2, let M be a tournament matrix of order n and let y > 0. Then det(yI + M M^T) >= det(yI + U_n U_n^T), with equality only if M is a copy of U_n.

**Corollary.** Let N_p(M) be the sum of the p-th powers of the singular values. For 0 < p < 2 we have N_p(M) >= N_p(U_n), and for 2 < p <= 4 we have N_p(M) <= N_p(U_n). For p < 4, p != 2, equality holds only for copies of U_n (for p = 2 it always holds).

For p = 1 this answers the question in Remark 2.3(4), p. 43, of the source: the trace norm is least for the transitive tournament. By the proof of Theorem 2.2 of the source the singular values of U_n are 0 and 1/(2 sin((2k-1)pi/(4n-2))), k = 1, ..., n-1, so the trace norm of M is at least the sum of these numbers. For p = 2 the sum is n(n-1)/2 for every M.

## Part A. Proof of Theorem 1

For n = 3 all irreducible tournaments are copies of S_3, the 3-cycle. Let n >= 4.

### 1. Set-up

Let s be the largest value of s_1 over all irreducible tournament matrices of order n, and let M be one that attains it. By the theorem of Perron and Frobenius for M^T M there are unit vectors x, y >= 0 with Mx = sy and M^T y = sx. Put v_i = (y_i, x_i), a point of the closed first quadrant, and [i,j] = y_i x_j - x_i y_j. The vector of ones shows s_1(N) >= (n-1)/2
for every tournament matrix N, so s > 1.

**(1.1)** *For every tournament matrix N of order m, s_1(N) <= s_1(U_m).* Take unit vectors x, y >= 0 with Nx = s_1(N)y, number the vertices so that the angle of (y_i, x_i) does not fall (zero vectors anywhere), and compare y^T N x with y^T U_m x for this numbering. For i < j the pair contributes y_i x_j to the second, and either y_i x_j or y_j x_i to the first. As
y_i x_j - x_i y_j >= 0, we get s_1(N) = y^T N x <= y^T U_m x <= s_1(U_m). (This is a part of Theorem 2.2 of the source.)

**(1.2)** *s_1(U_(n-1)) < s_1(S_n).* In S_n row n and column 1 have a single 1, which is their common entry. The rest is the block B with rows 1, ..., n-1 and columns 2, ..., n. The matrix B^T B is irreducible: the columns 2, ..., n-1 all have a 1 in row 1, and the columns 3 and n both have a 1 in row 2 (here n >= 4 is used). The matrix of the tournament on
2, ..., n is a copy of U_(n-1), its ones lie in B, and B has further ones in row 1. So the Perron value of B^T B is larger than s_1(U_(n-1))^2.

**(1.3)** *No v_i is zero.* If v_i = 0, let N be M without row i and column i. Then s = y^T M x <= s_1(N) <= s_1(U_(n-1)) < s_1(S_n) <= s, a contradiction.

**(1.4)** *Let N be an irreducible tournament matrix of order n with y^T N x >= s. Then Nx = sy and N^T y = sx, and s_1(N) = s.* For s <= y^T N x <= |Nx| <= s_1(N) <= s, so equality holds in the inequality of Cauchy and Schwarz; the same for N^T y.

**(1.5)** *If N is as in (1.4) and [i,j] = 0, then turning the arc between i and j does not give an irreducible tournament.* Let N' be the new matrix. Then y^T N' x = y^T N x - [i,j] or + [i,j], so y^T N' x >= s. If N' were irreducible, then (N' - N)x = 0 and (N' - N)^T y = 0 by (1.4). The first says x_i = x_j = 0 and the second y_i = y_j = 0, against (1.3).

### 2. Reduction to chains

Number the vertices so that the angle of v_i does not fall. Then [i,j] >= 0 for i < j. A *back arc* is a pair i < j with j -> i. For a set F of pairs i < j let M_F be the tournament with exactly these back arcs, and let cost(F) be the sum of [i,j] over F. With T, the sum of y_i x_j over all i < j, we have y^T M_F x = T - cost(F).

Let F be the set of back arcs of M. Since M is irreducible, for each k < n some back arc leads from {k+1, ..., n} to {1, ..., k}. So the intervals from i to j, (i,j) in F, cover each of the gaps between k and k+1.

A *chain* is a set G of pairs (i_0,i_1), (i_1,i_2), ..., (i_(m-1),i_m) with 1 = i_0 < i_1 < ... < i_m = n. The tournament M_G is irreducible: there is the path n -> i_(m-1) -> ... -> i_1 -> 1; every h strictly between i_r and i_(r+1) has i_r -> h -> i_(r+1); and one can return from 1 to n, by 1 -> n if m >= 2, and by 1 -> 2 -> n if m = 1.

**(2.1)** *There is a chain G with cost(G) <= cost(F).* Take a subset (a_1,b_1), ..., (a_m,b_m) of F that still covers all gaps and is minimal with this property, with a_1 < a_2 < ... . Then b_1 < b_2 < ..., a_1 = 1, b_m = n, a_(r+1) <= b_r, and b_r < a_(r+2), since otherwise the pair with number r+1 could be left out. Suppose two consecutive pairs overlap, say
a_2 < b_1; the argument is the same for the others. We replace (a_1,b_1), (a_2,b_2) either by (a_1,a_2), (a_2,b_2) or by (a_1,b_1), (b_1,b_2), and claim that one of the two does not raise the cost. Let e and f be the vectors v with numbers a_1 and b_2, and write D for the determinant [a_1,b_2] >= 0. If D = 0, then all four vectors have the same direction and all costs
are 0. If D > 0, then the vectors with numbers a_2 and b_1 are pe + qf and p'e + q'f with p, q, p', q' >= 0. The first replacement changes the cost by [a_1,a_2] - [a_1,b_1] = (q - q')D and the second by [b_1,b_2] - [a_2,b_2] = (p' - p)D. If both were positive, then q > q' and p' > p, so qp' > q'p; but [a_2,b_1] = (pq' - qp')D >= 0, a contradiction.
After the replacement all the properties listed above still hold, except that the subset need not lie in F, and there is one overlap less. After finitely many steps there is no overlap, so a_(r+1) = b_r for all r, and we have a chain.

So y^T M_G x >= y^T M x = s, and by (1.4) M_G has s_1(M_G) = s with the same vectors x and y. From here on G is this chain.

### 3. Turning a 3-cycle

Let p < k < q be three consecutive members of the chain. In M_G we have k -> p, q -> k and p -> q, a 3-cycle. Turning all its three arcs gives M_G', where G' is the chain without k. It is irreducible too.

Let p' be the member before p and q' the one after q, if they exist. Let A be the set of the numbers strictly between p and k together with p' if it exists, and B the set of the numbers strictly between k and q together with q' if it exists.

**(3.1)** *The sum E of [i,j] over i in A and j in B is 0.*

*Proof.* For N = M_G or M_G' let P_u be the sum of the x_j with u -> j, and Q_u the sum of the y_i with i -> u, where u is one of p, k, q and i, j run over the other n-3 vertices. These sums are the same for M_G and M_G'. For real vectors X, Y let

  Phi_N(X,Y) = 2 Y^T N X - s(|X|^2 + |Y|^2).

We keep X_i = x_i and Y_i = y_i for the n-3 vertices i other than p, k, q, and let X and Y vary at p, k, q. If g and h are the vectors of these three values of Y and X, then

  Phi_N = c + 2 g.P + 2 h.Q + 2 g^T C h - s(|g|^2 + |h|^2),

where c is the same for M_G and M_G', and C is the 3 x 3 matrix of the 3-cycle in N. As C is a permutation matrix, the symmetric matrix H with blocks 0, C, C^T, 0 has H^2 = I. Since s > 1, sI - H is positive definite with inverse (sI + H)/(s^2 - 1), and the maximum over g and h is

  c + (s(|P|^2 + |Q|^2) + 2 P^T C Q)/(s^2 - 1).

For N = M_G this maximum is 0, because Phi_N <= 0 everywhere (s_1(M_G) = s) and Phi_N(x,y) = 0. So for N = M_G' it is 2E'/(s^2 - 1) with

  E' = (P_p Q_k + P_k Q_q + P_q Q_p) - (P_k Q_p + P_q Q_k + P_p Q_q) = (P_k - P_q)(Q_k - Q_p) - (P_p - P_k)(Q_q - Q_k).

Outside p, k, q, the vertex p beats everything above it, and p'. The vertex k beats what is above it, and q beats what is above it apart from q'. This gives P_k - P_q = the sum of x_j over B and P_p - P_k = the sum of x_i over A. In the same way p is beaten by what is below it apart from p', k by what is below it, and q by what is below it and by q'. This gives
Q_k - Q_p = the sum of y_i over A and Q_q - Q_k = the sum of y_j over B. So E' = E. As all i in A are smaller than all j in B, E >= 0. If E > 0, then Phi_N(X,Y) > 0 for N = M_G' and some X, Y, so s_1(M_G') > s although M_G' is irreducible. This is a contradiction. QED

**(3.2)** *A or B is empty.* Otherwise take i in A and j in B. By (3.1) [i,j] = 0. As i < k < j and k is in the chain, (i,j) is not in G, so i -> j. Turn this arc. The tournament stays irreducible: the path from n to 1 is not touched, and neither are the arcs i_r -> h -> i_(r+1), which do not jump over the member k. The arc 1 -> n is touched only if i = 1 and
j = n. Then p' = 1 and q' = n, and 1 -> k -> n takes its place, as k is a neighbour of neither in the chain. This contradicts (1.5) for N = M_G.

### 4. The end of the proof

A is empty only if p = 1 and k = 2, and B is empty only if q = n and k = n-1. So by (3.2) every member of the chain other than 1 and n is i_1 = 2 or i_(m-1) = n-1. The chain is therefore one of

  1, n;  1, 2, n;  1, n-1, n;  1, 2, n-1, n.

In each case M_G is a copy of S_n: list the vertices in their order, but with 1 and 2 exchanged if 2 is in the chain, and with n-1 and n exchanged if n-1 is in the chain. In the new order the only back arc is the one from the last to the first vertex. So s = s_1(S_n), which proves the inequality.

*Equality.* M_G is a copy of S_n with the singular vectors x and y. For S_n in its own numbering, the pair of unit vectors x, y >= 0 for the value s is unique: s > 1, S_n consists of the block B of (1.2) and one block of order 1 with the entry 1, and B^T B is irreducible. It has x_1 = 0 and y_n = 0, and the other coordinates are positive. For
2 <= j <= n-1, s x_j = y_1 + ... + y_(j-1) grows strictly with j, and s y_j = x_(j+1) + ... + x_n falls strictly. So the angles of the v_j are strictly increasing in this numbering, and it is the numbering of section 2. Hence M_G = S_n, G = {(1,n)}, and [i,j] > 0 for all i < j.

Now look at M itself. s y_n = 0 is the sum of the x_i with n -> i in M, and x_i > 0 for i >= 2. As M is irreducible, n beats some vertex, so it beats exactly the vertex 1. So (1,n) is in F. From cost(F) = T - s = cost(G) and [i,j] > 0 for all i < j we get F = {(1,n)}, that is, M = S_n. QED

## Part B. Proof of Theorem 2

Turning all arcs of S_n and reading the numbers backwards gives S_n again. So the unique pair of section 4 has y_j = x_(n+1-j), and with s = s_1(S_n) the equations Mx = sy, M^T y = sx become x_1 = 0 and

  s x_2 = y_1 = x_n;  s(x_(j+1) - x_j) = y_j for 2 <= j <= n-2;  s(x_n - x_(n-1)) = y_(n-1) - y_1 = x_2 - x_n.

Conversely, a positive solution x_2, ..., x_n belongs to the largest singular value of B. For s = 1/(2 sin(t/2)) with 0 < t < pi/(2n-5) put f = ((n + 1/2)t - pi/2)/2 and

  x_j = sin((j - 1/2)t - f),  y_j = cos(jt - f)  for 2 <= j <= n-1.

Then y_j = x_(n+1-j), and the equations in the middle hold because sin(u + t/2) - sin(u - t/2) = 2 sin(t/2) cos u. Define x_n = y_1 = s x_2. What is left is the last equation, (s^2 + s - 1)x_2 = s x_(n-1) = s y_2. With w = 3t/2 - f = pi/4 - (2n-5)t/4 it says

  (s + 1 - 1/s) sin w = cos(w + t/2) = cos w cos(t/2) - sin w/(2s),

that is, tan w = cos(t/2)/(s + 1 - 1/(2s)) = sin t/(cos t + 2 sin(t/2)). On (0, pi/(2n-5)) the left side falls strictly from 1 to 0. The right side is 0 at t = 0 and grows: with z = sin(t/2) it is 2z(1 - z^2)^(1/2)/(1 + 2z - 2z^2), whose derivative has the sign of 1 - 2z^3, and z <= 1/2. So there is exactly one root. For it the angles
(j - 1/2)t - f, 2 <= j <= n-1, lie between w > 0 and pi/4 + (2n-7)t/4 < pi/2, so all x_j are positive. QED

## Part C. Proof of Theorem 3 and the Corollary

### 5. An identity

Let K = M - M^T, a skew-symmetric matrix with entries 1 and -1 off the diagonal, e the vector of ones and u = Ke. Then M = (J - I + K)/2, KJ = u e^T and JK = -e u^T, so

  4 M M^T = (J - I + K)(J - I - K) = I - K^2 + (n-2) e e^T + u e^T + e u^T.

Let y > 0 and write y = (a^2 - 1)/4 with a > 1. Let R be the inverse of a^2 I - K^2, a symmetric positive definite matrix that commutes with K, and r = e^T R e. Put

  f(a) = det(aI + K),  g(a) = f(a) e^T (aI + K)^(-1) e.

**(5.1)** *det(4yI + 4 M M^T) = f^2 - (2/a) f g + g^2.*

*Proof.* We have det(a^2 I - K^2) = det(aI + K) det(aI - K) = f^2. RK is skew-symmetric, so e^T R u = 0, and u^T R u = -e^T K^2 R e = n - a^2 r. The matrix 4yI + 4 M M^T is a^2 I - K^2 + W c W^T, where W has the columns e and u and c has the rows (n-2, 1) and (1, 0). So its determinant is f^2 det(I + c W^T R W), and the last matrix has the rows
(1 + (n-2)r, n - a^2 r) and (r, 1), with determinant 1 - 2r + a^2 r^2. Finally (aI + K)^(-1) = (aI - K)R and e^T K R e = 0, so g = a r f. QED

### 6. Pfaffians

Let K^ be the skew-symmetric matrix of order n + 1 that comes from K by a new last row -e^T and a new last column e, with 0 in the corner. We call the new index 0. By the Schur complement, g(a) is the determinant of K^ + diag(a, ..., a, 0). Expanding both determinants by the diagonal entries, and using that a skew-symmetric matrix of odd order has determinant 0
and one of even order the square of its Pfaffian, we get

  f(a) = sum over the S with |S| even of Pf(K[S])^2 a^(n-|S|),
  g(a) = sum over the S with |S| odd of Pf(K^[S and 0])^2 a^(n-|S|),

where S runs over the subsets of {1, ..., n}. Such a Pfaffian of order 2j is a sum of 1*3*...*(2j-1) terms 1 or -1. The number of terms is odd, so the Pfaffian is odd and its square is at least 1. For M = U_n all entries of K and K^ above the diagonal are 1, and all these Pfaffians are 1. So with P = (a+1)^n and Q = (a-1)^n

  f_U = (P + Q)/2,  g_U = (P - Q)/2,  and f >= f_U, g >= g_U for every M.

### 7. The end of the proof

Let h(f,g) = f^2 - (2/a) f g + g^2. This is a convex function, as a > 1. So h(f,g) - h(f_U,g_U) is at least the value at (f - f_U, g - g_U) of the derivative of h at (f_U,g_U). The partial derivatives there are positive:

  a h_f = 2(a f_U - g_U) = (a-1)P + (a+1)Q > 0,
  a h_g = 2(a g_U - f_U) = (a-1)P - (a+1)Q = (a^2 - 1)((a+1)^(n-1) - (a-1)^(n-1)) > 0.

By (5.1) this gives the inequality of Theorem 3. If equality holds for some y > 0, then f = f_U and g = g_U at this a, so all the Pfaffians are 1 or -1. For a 3-cycle i -> j -> k -> i the Pfaffian of K^ on the rows i, j, k, 0, in this order, is K_ij - K_ik + K_jk = 3; in any other order it is 3 or -3. So there is no 3-cycle, and M is a copy of U_n. QED

*Proof of the Corollary.* The sum of the squares of the singular values is the number of ones, n(n-1)/2, for M and U_n. Dividing Theorem 3 by y^n and with v = 1/y, the sum of log(1 + v s_i^2) is for each v > 0 at least as large for M as for U_n, and larger if M is not a copy of U_n. For z >= 0,

  z^(p/2) = c_p times the integral over v > 0 of log(1 + vz) v^(-1-p/2)          if 0 < p < 2,
  z^(p/2) = c'_p times the integral over v > 0 of (vz - log(1 + vz)) v^(-1-p/2)   if 2 < p < 4,

with positive constants. Take z = s_i^2 and sum over i. In the second case the sums of the terms vz are the same for M and U_n. For p = 4 let p tend to 4. QED

## 8. Remarks

- The inequality f >= f_U alone says something about K: the sum of the moduli of its eigenvalues, the skew energy, is least for the transitive tournament. This is a theorem of Deng, Li, Shader and So (2018); we have seen its abstract only. Fang and Huang (arXiv:2608.06238, Theorem 1.4) prove that the trace of K^(4k) is largest for the transitive
  tournament. Neither says anything directly about the singular values of M, for which g and (5.1) are needed.
- The squares of the singular values of M are in general not majorised by those of U_n. The first failures have n = 5.
- The coefficients of det(yI + M M^T) as a polynomial in y are at least those for U_n for all tournaments with n <= 7 (verify.py). This would be stronger than Theorem 3, and it is not proved here for all n.
- For finite p > 4 the sum N_p was largest for U_n among all tournaments with 3 to 6 vertices, for p = 5, 6, 8 and 12. This is not proved here. For p = infinity it is (1.1).

## 9. What the programs check

`check_lemmas.py` tests on examples: (2.1) with exact arithmetic; the chains and the turned arcs in (3.2) and the list in section 4 for all chains with up to 8 vertices; the formula in the proof of (3.1) against a direct solution with fractions; Theorem 2 and the order of the angles in section 4 with floating-point numbers; (1.2), (5.1), the expansions in section 6 and the
derivatives in section 7. `verify.py` checks both theorems for all tournaments with 3 to 7 vertices, from the definition.
