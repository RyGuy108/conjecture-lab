# Proof: three totally positive sign equivalent factors suffice

A real matrix is totally positive (TP) if all its minors are >= 0, and strictly totally positive if all are > 0. It is TP sign equivalent if it is D_1 Q D_2 with Q TP and D_1, D_2 diagonal matrices with diagonal entries 1 and -1. Let S = diag(1, -1, 1, ...) and I the identity matrix.

**Theorem.** Every real n x n matrix A, singular or not, is A = (S P_1)(S P_2)(S P_3 E) with TP matrices P_1, P_2, P_3 and a diagonal matrix E with entries 1 and -1. So A is a product of three TP sign equivalent matrices. For every n >= 2 the direct sum of [[0, 1], [1, 0]] and the identity matrix of order n-2 is not a product of two. So the least number of factors that suffices for all n x n matrices is 3 for every n >= 2.

## 1. Notation and known facts

M[a|b] is the minor of M with the rows a and the columns b, K = {1, ..., k}, s(a) is the sum of the elements of a, and b <= a means that this holds element by element, for sets of the same size in increasing order. The minors of SMS are (-1)^(s(a)+s(b)) M[a|b].

- (i) A product of TP matrices is TP, by the formula of Cauchy and Binet.
- (ii) If M is TP and invertible, then S M^(-1) S is TP. For M^(-1)[a|b] = (-1)^(s(a)+s(b)) M[b'|a'] / det M by Jacobi's formula, where ' denotes the complement.
- (iii) There is a lower triangular matrix B with diagonal entries 1 and B[a|b] > 0 for all b <= a, for example the matrix of the binomial coefficients (Cryer 1973).
- (iv) Strictly TP matrices exist and form an open set. They are invertible.
- (v) The principal minors of an invertible TP matrix are positive.

**Lemma 1.** Every lower triangular matrix L with diagonal entries 1 is L = L_1 L_2^(-1) with TP lower triangular L_1, L_2 with diagonal entries 1.

*Proof.* Let L_2 = G B G^(-1) with G = diag(t, t^2, ..., t^n) and t > 0. Then L_2[c|b] = t^(s(c)-s(b)) B[c|b], so L_2 is TP. Let L_1 = L L_2, so L_1[a|b] is the sum of L[a|c] t^(s(c)-s(b)) B[c|b] over all c. Here L[a|c] = 0 unless c <= a, and L[a|a] = 1. For c <= a with c != a we have s(c) < s(a). So L_1[a|b] = t^(s(a)-s(b)) (B[a|b] + O(1/t)). For b <= a this is positive for large t. Otherwise it is 0, because L_1 is lower triangular. There are finitely many minors, so one t is large enough for all. QED

**Lemma 2.** Let A have rank r >= 1. There are a strictly TP matrix X, a diagonal matrix E with entries 1 and -1, and an invertible TP matrix Y such that Z = S X A E Y^(-1) has positive minors Z[K|K] for k = 1, ..., r.

*Proof.* Let j_1 < ... < j_r be the indices of the columns of A that are not combinations of earlier columns, and J_k = {j_1, ..., j_k}. Let J = {i_1 < ... < i_k} be the indices of k independent columns. Then the first i_m columns have rank at least m, so j_m <= i_m for all m. So

(1) s(J) > s(J_k), unless J = J_k.

*X.* (XA)[K|J_k] is the sum of X[K|I] A[I|J_k] over all I. This is a polynomial in the entries of X, and it is not the zero polynomial, because the minors X[K|I] have no monomials in common and some A[I|J_k] is not 0. So the open set of the strictly TP matrices contains an X for which these r minors are not 0.

*E = diag(e_1, ..., e_n).* Choose e_j for j = j_1, j_2, ..., one after the other, so that (XA)[K|J_k] times the product of e_j (-1)^(j+1) over j in J_k is positive for k = 1, ..., r. Let the other e_j be 1.

*Y.* Let Y_0 be strictly TP, t > 0 and Y = S Y_0^(-1) S diag(t, ..., t^n). Y is TP by (ii), and Y^(-1) = S diag(t^(-1), ..., t^(-n)) Y_0 S. By the formula of Cauchy and Binet

  Z[K|K] = sum over |J| = k of (XA)[K|J] * (product of e_j (-1)^(j+1) over j in J) * t^(-s(J)) * Y_0[J|K];

the signs that the outer two matrices S give to the rows and columns K cancel. The terms for dependent columns J are 0. By (1), among the others the term for J_k has the largest power of t, and it alone. It is positive. So Z[K|K] > 0 for large t. QED

## 2. Three factors suffice

A = 0 is TP, so let A have rank r >= 1 and take Z from Lemma 2. Z has rank r and its leading minors of the orders 1, ..., r are positive. So elimination gives Z = L D U with L lower and U upper triangular, both with diagonal entries 1, and D = diag(d_1, ..., d_r, 0, ..., 0) with d_i > 0; after r steps the remaining block has rank 0. Lemma 1 for L and for the transpose of U gives L = L_1 L_2^(-1) and U = U_3^(-1) U_4 with four TP matrices. As E^2 = I,

  A = X^(-1) S Z Y E = (X^(-1) S L_1) (L_2^(-1) D U_3^(-1)) (U_4 Y E) = (S P_1)(S P_2)(S P_3 E)

with P_1 = (S X^(-1) S) L_1, P_2 = (S L_2^(-1) S) D (S U_3^(-1) S) and P_3 = U_4 Y, because S D S = D. All three are TP by (i) and (ii). QED

## 3. Two factors do not suffice

Let A be the direct sum in the theorem and suppose A = D_1 B D_2 C D_3 with B, C TP and diagonal matrices D_i with entries 1 and -1. All these matrices are invertible. Then B^(-1) D_1 A D_3 = D_2 C. Put B' = S B^(-1) S, which is TP by (ii). So

  B' (S D_1 A D_3) = (S D_2) C.

S D_1 A D_3 is A with its columns multiplied by signs f_1, ..., f_n, since A is a permutation matrix. Let S D_2 = diag(g_1, ..., g_n). For i in {1, 2} the equation reads

  g_i c_i1 = f_1 b'_i2,  g_i c_i2 = f_2 b'_i1.

By (v), c_11, c_22, b'_11 and b'_22 are positive, and all entries of C and B' are >= 0. The case g_1 c_11 = f_1 b'_12 gives g_1 = f_1. The case g_2 c_22 = f_2 b'_21 gives g_2 = f_2. The case g_1 c_12 = f_2 b'_11 gives g_1 = f_2. So the four signs are equal, and

  c_11 c_22 - c_12 c_21 = b'_12 b'_21 - b'_11 b'_22 < 0,

because b'_11 b'_22 - b'_12 b'_21 is a principal minor of B' and positive by (v). But the left side is a minor of the TP matrix C. This is a contradiction. QED
