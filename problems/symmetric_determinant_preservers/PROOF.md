# Proof: maps on symmetric matrices that keep det(A + tB)

F is a field, S_n(F) the space of the symmetric n x n matrices over F, and phi: S_n(F) -> S_n(F) any map, not assumed to be linear, with

**(1)** det(A + tB) = det(phi(A) + t phi(B)) for all A, B in S_n(F) and t in F.

M^T is the transpose. Cao and Tang proved for char F != 2, |F| >= n and |F| > 3 that these are exactly the maps

**(2)** phi(A) = a P A P^T with a in F, P invertible and a^n det(P)^2 = 1.

**Theorem 1** (Y. Yang 2005, J. Shenyang Univ. Technol. 27, 593-595, by its abstract; the proof below was found without that paper). The same is true for |F| = 3 and n = 2 or 3.

**Theorem 2.** Let char F = 2, n >= 2 and |F| >= n. The maps with (1) are the maps (2) and, if n is odd and F is perfect, also the maps

**(3)** phi(A) = P(kA + (1 + k) s s^T)P^T, where s = (a_11^(1/2), ..., a_nn^(1/2))^T, k in F, k != 0, 1, P is invertible and k^((n-1)/2) det P = 1.

The maps (3) are not additive. So the theorem of Cao and Tang holds in characteristic 2, for |F| >= n, exactly if n is even or F is not perfect. The smallest example has |F| = 4 and n = 3.

(If n is odd, n >= 3 and |F| >= n, then |F| >= 4, so k exists.)

## 1. A remark on polynomials

**(4)** If |F| >= n, then (1) is an identity of polynomials in t. For t = 0 gives det A = det phi(A) for all A. So both sides, as polynomials of degree at most n in t, have the same coefficient at t^n. Their difference has degree at most n - 1 and is 0 at |F| >= n points.

## 2. Theorem 1

Let |F| = 3 and n = 2 or 3. In S_n(F) let E_ij be the matrix units and H_ij = E_ij + E_ji.

*phi is linear and bijective.* By (4) the coefficient of t in (1) gives tr(adj(A)B) = tr(adj(phi(A)) phi(B)). The invertible symmetric matrices span S_n(F) (Cao and Tang, Lemma 2.6). Take a basis C_1, ..., C_N of such matrices and A_j = C_j^(-1), so adj(A_j) = C_j/det(C_j). In coordinates the N numbers tr(C_j B)/det(C_j) are a fixed square matrix times the coordinates of phi(B). As char F != 2, B -> (tr(C_j B)) is linear and bijective. So the square matrix is invertible, and phi is linear and bijective.

*phi maps matrices of rank 1 to matrices of rank 1.* If B has rank 1, then det(A + tB) has degree at most 1 in t for all A. As phi is onto, B' = phi(B) has the same property. If B' has rank r >= 2, write B' = M diag(b_1, ..., b_r, 0, ..., 0) M^T and A = M diag(0, ..., 0, 1, ..., 1) M^T with n - r ones; the degree is r, a contradiction. And B' != 0, as phi is linear and bijective.

So phi(E_ii) = e_i u_i u_i^T with e_i = 1 or -1. The determinant of the sum of the phi(E_ii) is 1, so the u_i are independent. Let U have the columns u_i and replace phi by U^(-1) phi(.) U^(-T). As det(U)^2 = 1, (1) still holds. If the new map is (2), so is the old one, with UP in place of P. Now phi(E_ii) = e_i E_ii and e_1 ... e_n = 1.

*n = 2.* Multiply phi by e_1, which keeps (1) since det(-A) = det A. Then e_1 = e_2 = 1. (If the new map is (2), so is the old one, with e_1 a in place of a.) Let S = phi(H_12). For all a, b, c

  ab - c^2 = det(a E_11 + b E_22 + cS) = (a + c s_11)(b + c s_22) - c^2 s_12^2.

The degrees in each variable are at most 2, so the coefficients agree: s_11 = s_22 = 0 and s_12 = 1 or -1. So phi is (2) with a = 1 and P = diag(1, s_12).

*n = 3.* Let {i, j, k} = {1, 2, 3} and S = phi(H_ij). For all a, b, c, e

  e(ab - c^2) = det(a e_i E_ii + b e_j E_jj + e e_k E_kk + cS).

The coefficient of c^3 is det S = det H_ij = 0. So all degrees are at most 2 and the coefficients agree: abc gives s_kk = 0, aec gives s_jj = 0, bec gives s_ii = 0, ec^2 gives e_k s_ij^2 = 1, so e_k = 1 and s_ij = 1 or -1, and ac^2 and bc^2 give s_jk = 0 and s_ik = 0. Here k is arbitrary, so all e_k = 1 and phi(H_ij) = h_ij H_ij with h_ij = 1 or -1. The determinant of H_12 + H_13 + H_23 is 2, so h_12 h_13 h_23 = 1, and phi is A -> PAP^T with P = diag(1, h_12, h_13).

In the other direction every map (2) has (1). QED

## 3. Characteristic 2: notation and three facts

From now on char F = 2. Signs do not matter. d(A) is the vector of the diagonal entries of A. A symmetric matrix with diagonal 0 is called alternate; Alt_n(F) is the space of these. Q(A) is the alternate matrix with the entries a_kk a_ll + a_kl^2 for k != l. (d(A), Q(A)) determines A, because a_kl^2 = Q_kl + d_k d_l. For vectors, u ^ v is the alternate matrix with the entries u_k v_l + u_l v_k. Pf is the Pfaffian. For odd n, pf_i(Q) is the Pfaffian of Q without row and column i, and f(Q, d) = d_1 pf_1(Q) + ... + d_n pf_n(Q), which is the Pfaffian of [[Q, d], [d^T, 0]].

**(5)** det A = Pf(Q(A)) for even n, and det A = f(Q(A), d(A)) for odd n.

*Proof.* We may work over the algebraic closure. Let s have the entries a_ii^(1/2) and X = A + s s^T. X is alternate and X_kl^2 = Q(A)_kl. det A = det X + s^T adj(X) s. For even n, adj(X) is alternate: it is symmetric, and its diagonal entries are determinants of alternate matrices of odd order, which are 0. So det A = det X = Pf(X)^2, and squaring each term of Pf(X) gives Pf(Q(A)). For odd n, det X = 0 and adj(X) = p p^T with p_i = pf_i(X): the diagonal entries of adj(X) are the p_i^2, and adj(X) is symmetric and has rank at most 1 (X adj(X) = 0, so if X has rank n - 1, the columns of adj(X) lie in the kernel of X, which has dimension 1, and if X has smaller rank, adj(X) = 0). So its entry at (i, j) has the square p_i^2 p_j^2, and it is p_i p_j, because in characteristic 2 an element is determined by its square. So det A is the square of the sum of the s_i p_i, which is the sum of the d_i pf_i(Q(A)). QED

**(6)** Q(A + tB) = Q(A) + t d(A) ^ d(B) + t^2 Q(B). And f(Q + d ^ v, d) = f(Q, d) for all v, by adding a multiple of the last row and column. As d(A) ^ d(B) = (d(A) + t d(B)) ^ d(B), we get

- for even n: det(A + tB) = Pf(Q(A) + t d(A) ^ d(B) + t^2 Q(B));
- for odd n: det(A + tB) = f(Q(A) + t^2 Q(B), d(A) + t d(B)).

**(7)** For fixed B the coefficient of t^2 in det(B + tA) is a linear function h_B of Q(A). For odd n this is seen from (6), since d(A) occurs with t to the first power and f is linear in d: the terms with t^2 come from f(Q(B) + t^2 Q(A), d(B)). For even n, Pf(Q + t u ^ v) has degree at most 1 in t, since u ^ v has rank at most 2. So the coefficient is the derivative of Pf at Q(B) in the direction Q(A).

## 4. The maps (3) have property (1)

Let n be odd and F perfect. Congruence by P multiplies all determinants by det(P)^2. Let g(A) = kA + (1 + k) s s^T. Then d(g(A)) = d(A), because k a_ii + (1 + k) a_ii = a_ii, and with X = A + s s^T, g(A) = kX + s s^T, so Q(g(A)) = k^2 Q(A). By (6), and because the pf_i have degree (n-1)/2, det(g(A) + t g(B)) = k^(n-1) det(A + tB). Together the factor is (k^((n-1)/2) det P)^2 = 1. The map is not additive: for A = E_11 and B = E_22 the difference g(A + B) - g(A) - g(B) is (1 + k)(E_12 + E_21).

## 5. There are no others

Let phi have property (1); by (4) it is an identity of polynomials in t.

**Step 1.** The coefficient of t in det(A + tB) is the sum of adj(A)_ii b_ii, because the terms off the diagonal occur twice. For A = I - E_ii we have adj(A) = E_ii. So d(B) = G d(phi(B)) with a fixed square matrix G. As d(B) takes all values in F^n, G is invertible. Put L = G^(-1), so d(phi(B)) = L d(B).

**Step 2.** For k != l let C be the sum of the E_ii with i != k, l. Then det(C + tA) = t^2 Q(A)_kl + O(t^3). Comparing with det(phi(C) + t phi(A)) and using (7), Q(A)_kl = h_(phi(C))(Q(phi(A))). So Q(A) is a fixed square matrix G' applied to Q(phi(A)). The matrices Q(A) span Alt_n(F), as A = E_kl + E_lk shows. So G' is invertible, and Q(phi(A)) = L T(Q(A)) L^T with a linear bijective map T of Alt_n(F).

**Step 3.** *T is a scalar r, and r = 1 for even n.* Put c = det L. We have f(L Q L^T, L d) = c f(Q, d), Pf(L Q L^T) = c Pf(Q) and (Lu) ^ (Lv) = L (u ^ v) L^T. So (1) and (6) give for all A, B, as identities in t,

- for odd n: f(Q(A) + t^2 Q(B), d(A) + t d(B)) = c f(TQ(A) + t^2 TQ(B), d(A) + t d(B));
- for even n: Pf(Q(A) + t d(A) ^ d(B) + t^2 Q(B)) = c Pf(TQ(A) + t d(A) ^ d(B) + t^2 TQ(B)).

Let K = F if F is finite and K the algebraic closure of F if F is infinite. For infinite F these are identities of polynomials in the entries of A and B, so they hold over K too. K is perfect, so (d(A), Q(A)) takes all values in K^n x Alt_n(K).

*Even n.* For invertible Q we have Pf(Q + t u ^ v) = Pf(Q)(1 + t v^T Q^(-1) u). The constant term and the coefficient of t give Pf(Q) = c Pf(TQ) and v^T Q^(-1) u = v^T (TQ)^(-1) u for all u, v. So TQ = Q. The invertible Q span Alt_n(K): for n = 2 this is clear. For n >= 4 we have |K| >= 4. For a basis e_1, ..., e_n and an invertible alternate J on the last n - 2 coordinates, e_1 ^ e_2 + J and t e_1 ^ e_2 + J with t != 0, 1 are invertible and differ by a multiple of e_1 ^ e_2. So T = 1.

*Odd n >= 3.* The coefficient of t, with d(B) arbitrary and d(A) = 0, gives pf_i(Q) = c pf_i(TQ) for all i and all Q in Alt_n(K). If Q has rank n - 1, the vector (pf_i(Q)) spans ker Q. So TQ has rank n - 1 and the same kernel. For v != 0 let K_v be the set of the Q with Qv = 0. It is isomorphic to the space of alternate forms on K^n/Kv, so it is spanned by its elements of rank n - 1, as in the even case (for n >= 5 with n - 1 >= 4 in place of n). So T(K_v) is contained in K_v. If Q has rank 2, the R with ker Q contained in ker R are the multiples of Q. This set is the intersection of the K_v with v in ker Q, v != 0. So TQ = r(Q) Q. As e_k ^ e_l + e_k ^ e_m = e_k ^ (e_l + e_m) has rank 2, r is the same for all e_k ^ e_l. So T = r. Here r is not 0, because T is bijective, and r is in F, because T maps Alt_n(F) into itself. And c r^((n-1)/2) = 1.

**Step 4.** Now d(phi(A)) = L d(A) and Q(phi(A)) = r L Q(A) L^T. Let L have the entries l_ij, and M_(ij,kl) = l_ik l_jl + l_il l_jk. For i != j the entries of phi(A) satisfy

**(8)** phi(A)_ij^2 = sum over k of l_ik l_jk a_kk^2 + r * (sum over k < l of M_(ij,kl) a_kl^2) + (1 + r) * (sum over k < l of M_(ij,kl) a_kk a_ll).

*r != 1.* Then n is odd. For A = E_kk, (8) shows that l_ik l_jk is a square in F. For A = E_kk + u E_ll it says that l_ik l_jk + l_il l_jl u^2 + (1 + r) M_(ij,kl) u is a square, for every u in F. The first two terms are squares, and in characteristic 2 sums of squares are squares. So (1 + r) M_(ij,kl) u is a square for every u in F. Some M_(ij,kl) is not 0, because L is invertible and n >= 2. For this one (1 + r) M_(ij,kl) is not 0. Taking u = 1 and dividing, every u is a square. So F is perfect. Let P have the entries l_ij^(1/2) and k = r^(1/2). The map (3) with these k and P has the same d and Q as phi: d(P g(A) P^T) has the entries (sum of p_ij^2 a_jj) = L d(A), because the terms off the diagonal occur twice, and Q(P X P^T) = L Q(X) L^T for the matrix L of the squares of the entries of P. So it is phi. And c r^((n-1)/2) = 1 says (k^((n-1)/2) det P)^2 = 1, as det L = det(P)^2. In characteristic 2 this gives k^((n-1)/2) det P = 1, because x^2 - 1 = (x - 1)^2. And k is not 0 or 1, because r is not.

*r = 1.* For A = E_kk, (8) shows that l_ik l_jk is a square for i != j. So the column k of L is a scalar b_k times a vector of squares p_ik^2: divide by an entry that is not 0. The matrix P = (p_ik) is invertible, since det L = b_1 ... b_n det(P)^2. For A = E_kl + E_lk, (8) shows that M_(ij,kl) = b_k b_l (p_ik p_jl + p_il p_jk)^2 is a square. For k != l some minor p_ik p_jl + p_il p_jk is not 0. So b_k b_l is a square, and b_k = a g_k^2 for one a in F. Put g_k into column k of P. Then L = (a p_ij^2), and A -> a P A P^T has the same d and Q as phi, so it is phi. Comparing determinants, a^n det(P)^2 = 1. QED

(In the last step: d(a P A P^T) has the entries a * (sum of p_ij^2 a_jj), and Q(a P A P^T) = a^2 (p_ij^2) Q(A) (p_ij^2)^T = L Q(A) L^T.)

## 6. Remark

For |F| < n in characteristic 2 there is no proof here, for even or odd n, only a count: for |F| = 2 and n = 3 there are 40320 maps with (1), but only 168 maps (2).
