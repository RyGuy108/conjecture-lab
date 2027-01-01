# Proof: three totally positive sign equivalent factors suffice

A real matrix is totally positive (TP) if all its minors are >= 0, and strictly totally positive if all are > 0. It is TP sign equivalent if it is D_1 Q D_2 with Q TP and D_1, D_2 diagonal matrices with diagonal entries 1 and -1. Let S = diag(1, -1, 1, ...) and I the identity matrix.

**Theorem.** Every real n x n matrix A, singular or not, is A = (S P_1)(S P_2)(S P_3 E) with TP matrices P_1, P_2, P_3 and a diagonal matrix E with entries 1 and -1. So A is a product of three TP sign equivalent matrices. For every n >= 2 the direct sum of [[0, 1], [1, 0]] and the identity matrix of order n-2 is not a product of two. So the least number of factors that suffices for all n x n matrices is 3 for every n >= 2.

## 1. Notation and known facts

M[a|b] is the minor of M with the rows a and the columns b, K = {1, ..., k}, s(a) is the sum of the elements of a, and b <= a means that this holds element by element, for sets of the same size in increasing order. The minors of SMS are (-1)^(s(a)+s(b)) M[a|b].

- (i) A product of TP matrices is TP, by the formula of Cauchy and Binet.
- (ii) If M is TP and invertible, then S M^(-1) S is TP. For M^(-1)[a|b] = (-1)^(s(a)+s(b)) M[b'|a'] / det M by Jacobi's formula, where ' denotes the complement.
- (iii) There is a TP lower triangular matrix B with diagonal entries 1 and B[a|b] > 0 for all b <= a, for example the matrix B_n of the binomial coefficients C(i-1, j-1).
- (iv) Strictly TP matrices exist and form an open set. They are invertible.
- (v) The diagonal entries and the leading principal minors M[K|K] of an invertible TP matrix M are positive.

(iii) and (v) are known. Here are short proofs.

*Proof of (iii).* Let N be the matrix with ones just below the diagonal and 0 elsewhere. A minor (I + N)[c|b] is 1 if c_i is b_i or b_i + 1 for every i, and 0 otherwise: a product in the expansion that is not 0 belongs to a permutation π with c_i = b_π(i) or b_π(i) + 1 for all i, and if i < k and π(i) > π(k), then c_i >= b_π(i) >= b_π(k) + 1 >= c_k, which is impossible. By the rule C(i-1, j-1) = C(i-2, j-2) + C(i-2, j-1) we have B_n = (1 ⊕ B_(n-1))(I + N), where 1 ⊕ B_(n-1) is the direct sum with a first block of order 1. We use induction on n, starting with B_1 = (1). So B_(n-1) has the property in (iii), and all its minors are >= 0. A minor (1 ⊕ B_(n-1))[a|c] is 0 if only one of the sets a and c contains 1, and otherwise it is 1 or a minor of B_(n-1). So in the formula of Cauchy and Binet, B_n[a|b] = sum over c of (1 ⊕ B_(n-1))[a|c] (I + N)[c|b], no term is negative. Let b <= a. We give one positive term. If a_1 = 1, then b_1 = 1, and if b_1 > 1, then a_1 > 1; in both cases take c = b, and the first factor is a minor of B_(n-1) of the kind in (iii) or 1. If b_1 = 1 and a_1 > 1, let 1, ..., m be the longest beginning of b of this form, and let c come from b by putting 2, ..., m + 1 in its place. The elements of c are different, c_i is b_i or b_i + 1, and c <= a, since a_i >= i + 1 for all i. As c and a do not contain 1, the first factor is again a minor of B_(n-1) of the kind in (iii).

*Proof of (v).* Let M be TP with an entry m_ii = 0. We show that M is singular. For p, q < i the minor of the rows p, i and the columns q, i is -m_pi m_iq, and for p, q > i that of the rows i, p and the columns i, q is -m_iq m_pi. Both are >= 0. So row i is 0 to the left of m_ii or column i is 0 above it, and row i is 0 to the right of m_ii or column i is 0 below it. If row i or column i is 0, M is singular. Let row i be 0 on the left and column i be 0 below, but m_ir > 0 for some r > i. For p > i and q < i the minor of the rows i, p and the columns q, r is -m_ir m_pq, so m_pq = 0. So M is 0 at all places in the rows i, ..., n and the columns 1, ..., i. These are n - i + 1 rows with at most n - i entries each that are not 0, in the same columns, so M is singular. The last case, 0 on the right and above, is the transposed one. Now let M be invertible and TP. Then m_11 > 0. The Schur complement C of m_11, with the rows and columns 2, ..., n, has the minors C[a|b] = M[{1} ∪ a | {1} ∪ b]/m_11, so it is TP, and it is invertible. By induction on n its leading principal minors are positive, and those of M are m_11 and m_11 times these.

**Lemma 1.** Every lower triangular matrix L with diagonal entries 1 is L = L_1 L_2^(-1) with TP lower triangular L_1, L_2 with diagonal entries 1.

*Proof.* Let L_2 = G B G^(-1) with G = diag(t, t^2, ..., t^n) and t > 0. Then L_2[c|b] = t^(s(c)-s(b)) B[c|b], so L_2 is TP. Let L_1 = L L_2, so L_1[a|b] is the sum of L[a|c] t^(s(c)-s(b)) B[c|b] over all c. Here L[a|c] = 0 unless c <= a, and L[a|a] = 1. For c <= a with c != a we have s(c) < s(a). So L_1[a|b] = t^(s(a)-s(b)) (B[a|b] + O(1/t)). For b <= a this is positive for large t. Otherwise it is 0, because L_1 is lower triangular. There are finitely many minors, so one t is large enough for all. QED

**Lemma 2.** Let A have rank r >= 1. There are a strictly TP matrix X, a diagonal matrix E with entries 1 and -1, and an invertible TP matrix Y such that Z = S X A E Y^(-1) has positive minors Z[K|K] for k = 1, ..., r.

*Proof.* Let j_1 < ... < j_r be the indices of the columns of A that are not combinations of earlier columns, and J_k = {j_1, ..., j_k}. Let J = {i_1 < ... < i_k} be the indices of k independent columns. Then the first i_m columns have rank at least m, so j_m <= i_m for all m. So

(1) s(J) > s(J_k), unless J = J_k.

*X.* (XA)[K|J_k] is the sum of X[K|I] A[I|J_k] over all I. This is a polynomial in the entries of X, and it is not the zero polynomial, because the minors X[K|I] have no monomials in common and some A[I|J_k] is not 0. The product of these r polynomials is not the zero polynomial either, so it does not vanish on the whole of the set of the strictly TP matrices, which is open and not empty by (iv). So there is a strictly TP matrix X for which these r minors are not 0.

*E = diag(e_1, ..., e_n).* Choose e_j for j = j_1, j_2, ..., one after the other, so that (XA)[K|J_k] times the product of e_j (-1)^(j+1) over j in J_k is positive for k = 1, ..., r. Let the other e_j be 1.

*Y.* Let Y_0 be strictly TP, t > 0 and Y = S Y_0^(-1) S diag(t, ..., t^n). Y is TP by (i) and (ii), and Y^(-1) = S diag(t^(-1), ..., t^(-n)) Y_0 S. By the formula of Cauchy and Binet

  Z[K|K] = sum over |J| = k of (XA)[K|J] * (product of e_j (-1)^(j+1) over j in J) * t^(-s(J)) * Y_0[J|K];

the signs that the outer two matrices S give to the rows and columns K cancel. The terms for dependent columns J are 0. By (1), among the others the term for J_k has the largest power of t, and it alone. It is positive. So Z[K|K] > 0 for large t. QED

## 2. Three factors suffice

A = 0 is TP, so let A have rank r >= 1 and take Z from Lemma 2. Z has rank r and its leading minors of the orders 1, ..., r are positive. So elimination gives Z = L D U with L lower and U upper triangular, both with diagonal entries 1, and D = diag(d_1, ..., d_r, 0, ..., 0) with d_i > 0; after r steps the remaining block has rank 0. Lemma 1 for L and for the transpose of U gives L = L_1 L_2^(-1) and U = U_3^(-1) U_4 with four TP matrices. As E^2 = I,

  A = X^(-1) S Z Y E = (X^(-1) S L_1) (L_2^(-1) D U_3^(-1)) (U_4 Y E).

Put P_1 = (S X^(-1) S) L_1, P_2 = (S L_2^(-1) S) D (S U_3^(-1) S) and P_3 = U_4 Y. As S^2 = I and S D S = D, the three brackets are S P_1, S P_2 S and P_3 E. So A = (S P_1)(S P_2)(S P_3 E). All three are TP by (i) and (ii). QED

## 3. Two factors do not suffice

Let A be the direct sum in the theorem and suppose A = D_1 B D_2 C D_3 with B, C TP and diagonal matrices D_i with entries 1 and -1. All these matrices are invertible. Then B^(-1) D_1 A D_3 = D_2 C. Put B' = S B^(-1) S, which is TP by (ii). So

  B' (S D_1 A D_3) = (S D_2) C.

S D_1 A D_3 is A with its columns multiplied by signs f_1, ..., f_n, since A is a permutation matrix. Let S D_2 = diag(g_1, ..., g_n). For i in {1, 2} the equation reads

  g_i c_i1 = f_1 b'_i2,  g_i c_i2 = f_2 b'_i1.

By (v), c_11, c_22, b'_11 and b'_22 are positive, and all entries of C and B' are >= 0. The case g_1 c_11 = f_1 b'_12 gives g_1 = f_1. The case g_2 c_22 = f_2 b'_21 gives g_2 = f_2. The case g_1 c_12 = f_2 b'_11 gives g_1 = f_2. So the four signs are equal, and

  c_11 c_22 - c_12 c_21 = b'_12 b'_21 - b'_11 b'_22 < 0,

because b'_11 b'_22 - b'_12 b'_21 is the leading principal minor of order 2 of B' and positive by (v). But the left side is a minor of the TP matrix C. This is a contradiction. QED
