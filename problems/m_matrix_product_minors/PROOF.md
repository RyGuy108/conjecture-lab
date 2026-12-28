# Proof: positive principal minors of order 2 in a product of two M-matrices

An M-matrix here is a real matrix A with entries <= 0 off the diagonal that is invertible with A^(-1) >= 0 entrywise. Its principal minors are positive, and so are its diagonal entries; its principal submatrices are M-matrices, and an entrywise larger matrix with entries <= 0 off the diagonal is an M-matrix. A and B are M-matrices of order n and C = AB. G is the graph on 1, ..., n in which i and j are
joined when c_ii c_jj - c_ij c_ji > 0. S and T denote complementary non-empty sets of indices, and A[S, T] is the submatrix with the rows S and the columns T; A[S] = A[S, S].

**Theorem 1.** Let n >= 3. G is connected and not a tree, and all vertices of degree 1 have the same neighbour. So at least n of the principal minors of order 2 of AB are positive.

**Theorem 2.** For every n >= 4 there are A and B for which exactly n of the principal minors of order 2 are positive and the other n(n-3)/2 are negative.

So the least number is n for all n >= 3 (for n = 3 all three minors are positive by Theorem 1).

## 1. Preparation

**(1)** c_ii >= a_ii b_ii > 0, because a_ij b_ji >= 0 for j != i.

**(2)** If c_ij <= 0 and c_ji <= 0, then i and j are joined. For C[{i, j}] = A[{i, j}] B[{i, j}] + N with N >= 0. So P = A[{i, j}] B[{i, j}] has entries <= 0 off the diagonal too, and its inverse is a product of two matrices >= 0. So P is an M-matrix, and C[{i, j}] is entrywise larger with entries <= 0 off the diagonal, so it is an M-matrix and has a positive determinant.

**(3)** If i and j are not joined, then c_ij > 0, c_ji > 0 and c_ij c_ji >= c_ii c_jj. The last inequality is the definition. So c_ij c_ji > 0 by (1), the signs agree, and they are not negative by (2).

**Lemma 1.** C[S, T] is zero or has a negative entry.

*Proof.* Write A[S, T] = -A' and B[S, T] = -B' with A', B' >= 0. Then C[S, T] = -(A[S] B' + A' B[T]). If C[S, T] >= 0, multiply by A[S]^(-1) >= 0 from the left and by B[T]^(-1) >= 0 from the right: B' B[T]^(-1) + A[S]^(-1) A' <= 0. Both terms are >= 0, so both are 0, and A' = B' = 0. QED

**Lemma 2.** There is a vector z > 0 with z^T C z <= c_11 z_1^2 + ... + c_nn z_n^2.

*Proof.* Let z = B^(-1) e, where e has all entries 1. Then z > 0, since B^(-1) >= 0 has no zero row. (Bz)_l = 1 is positive and at most b_ll z_l, and (z^T A)_l <= a_ll z_l. So z^T C z = sum of (z^T A)_l (Bz)_l <= sum of a_ll z_l (Bz)_l <= sum of a_ll b_ll z_l^2 <= sum of c_ll z_l^2 by (1). QED

## 2. Theorem 1

**G is connected.** If no edge joins S and T, all entries of C[S, T] are positive by (3). This contradicts Lemma 1.

**Vertices of degree 1.** Suppose i and j have degree 1 with the neighbours h and k, and h != k. As G is connected and n >= 3, i and j are not joined, so i, j, h, k are distinct. Let R = B^(-1) >= 0. Then CR = A, so for l != i the sum of c_im r_ml over m is a_il <= 0. By (1) and (3), c_im > 0 for all m != h. So for l different from i and h,

  c_il r_ll <= -c_ih r_hl.

Here r_ll > 0, as a quotient of principal minors of B. So the left side is positive, and c_ih < 0. For l = k this reads c_ik r_kk <= |c_ih| r_hk. In the same way, from the row j, c_jh r_hh <= |c_jk| r_kh and c_jk < 0. The principal minors of order 2 of R are positive too, being quotients of principal minors of B. So 0 < r_hk r_kh < r_hh r_kk, and multiplication gives

  c_ik c_jh < |c_ih| |c_jk|.

C^T = B^T A^T is also a product of two M-matrices and has the same graph. So c_ki c_hj < |c_hi| |c_kj| and c_hi, c_kj < 0. Therefore

  c_ik c_ki c_jh c_hj < (c_ih c_hi)(c_jk c_kj) < c_ii c_hh c_jj c_kk;

the last step holds because ih and jk are edges and both products are positive. But i and k are not joined, nor are j and h, so by (3) the left side is at least c_ii c_kk c_jj c_hh. This is a contradiction.

**G is not a star.** Suppose that h is joined to all other vertices and that no two of these are joined. Let L be the set of the others, so |L| >= 2. Put a = -A[L, {h}] >= 0, b^T = -B[{h}, L] >= 0 and M = A[L] B[L]. Then C[L] = M + a b^T. Let i be in L. By Lemma 1 for M and the sets {i} and L \ {i} there is j with m_ij <= 0. As c_ij > 0, a_i b_j > 0, so a_i > 0. With the two sets exchanged, b_i > 0.

Multiply the rows and columns of C[L] by positive numbers r_i and t_i with r_i t_i = 1/c_ii and r_i a_i = t_i b_i. The signs of the minors do not change, and M remains a product of two M-matrices. So we may assume c_ii = 1 and a_i = b_i = s_i > 0 for i in L. Then m_ii = 1 - s_i^2, and m_ii > 0 by (1) for M, so s_i < 1. For i != j in L we have c_ij c_ji >= 1 by (3), so c_ij + c_ji >= 2. Take z from Lemma 2 for M. Then

  (sum z_i)^2 <= z^T C[L] z = z^T M z + (sum s_i z_i)^2 <= sum (1 - s_i^2) z_i^2 + (sum s_i z_i)^2.

So the sum of z_i z_j (1 - s_i s_j) over all pairs i != j in L is <= 0. But all its terms are positive. This is a contradiction.

**Count.** Suppose that G is a tree. A longest path in it ends in two vertices of degree 1. They have the same neighbour, so the path has length 2 and G is a star, which was excluded. So G is connected and not a tree, and has at least n edges. QED

## 3. Theorem 2

Number the rows by 0, 1, 2 and 3 + k for k = 0, ..., s-1, where s = n - 3 >= 1. Let t = n^2, K = 2n^3 and let E_ij be the matrix with a single entry 1 at (i, j). Put

  A = I - K(E_10 + E_20 + ... + E_(n-1,0)) - t E_12 - sum over k of (E_(3+k,1) + k E_(3+k,2)),
  B = diag(1, 1, 1, 1/4, ..., 1/4) - K(E_01 + E_02 + ... + E_(0,n-1)) - t E_12 - sum over k of (s-k) E_(2,3+k).

Their entries off the diagonal are <= 0. B is upper triangular, and A becomes lower triangular when the rows and columns are put in the order 0, 2, 1, 3, 4, .... So both are M-matrices: the inverse of D - N with D a positive diagonal matrix, N >= 0 and D^(-1)N nilpotent is a finite sum of matrices >= 0.

For C = AB we have c_00 = 1, c_0j = b_0j = -K and c_i0 = a_i0 = -K for i, j >= 1. On L = {1, ..., n-1}, C[L] = K^2 J + M, where J has all entries 1 and M = A[L] B[L]:

  m_11 = 1, m_12 = -2t, m_21 = 0, m_22 = 1, m_(1,3+k) = t(s-k), m_(3+k,1) = -1, m_(2,3+k) = -(s-k), m_(3+k,2) = t - k,
  m_(3+k,3+l) = k(s-l), plus 1/4 if k = l.

For i, j in L the minor is K^2 d_ij + (m_ii m_jj - m_ij m_ji) with d_ij = m_ii + m_jj - m_ij - m_ji.

- The pair 1, 3+k: d = 9/4 + k(s-k) - t(s-k) = 9/4 - (t-k)(s-k) <= 9/4 - (t-k) < -1/2.
- The pair 2, 3+k: d = 5/4 + k(s-k) + (s-k) - (t-k) = 5/4 + k(s-k) + s - t <= 5/4 + s^2/4 + s - n^2 < -1/2.
- The pair 3+k, 3+l with k != l: d = 1/2 + k(s-k) + l(s-l) - k(s-l) - l(s-k) = 1/2 - (k-l)^2 <= -1/2.

All |m_ij| are at most n^3, and the diagonal ones are less than n^2. So |m_ii m_jj - m_ij m_ji| < 2n^6, while K^2 d_ij <= -2n^6. So all these minors are negative. There remain the n-1 pairs 0, j and the pair 1, 2. By Theorem 1 at least n minors are positive, so these n are. (Directly: the minor of 0, j is c_jj - K^2 = m_jj > 0, and d_12 = 2 + 2t.) QED

## 4. Corollaries

- For every division of the indices into two parts, some positive principal minor of order 2 has one index in each part. This is a partial answer to the question where the positive minors are.
- For n = 4 the matrix AB has at least 16 nested sequences of positive principal minors of the orders 1, 2, 3 and 4. The principal minors of the orders 1 and 3 are positive, the latter because AB has a positive determinant and (AB)^(-1) = B^(-1) A^(-1) has a positive diagonal. So each positive minor of order 2 belongs to 2 * 2 sequences. The example of order 4 in result.json has exactly 16. The source proves "at least eight".
