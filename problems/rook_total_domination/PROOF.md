# Proof: total k-domination of the rook's graph

The questions are Open Problems 1 and 2 of W. Carballosa and J. Wisby, "Total k-domination in Cartesian product of complete graphs", arXiv:2001.07850v4, p. 19.

K_n [] K_m has the cells of an n x m board as vertices; two cells are adjacent if they share a row or a column. A set S of cells is *total k-dominating* if every cell, in S or not, has at least k neighbours in S. The least size is
gamma_kt(K_n [] K_m). Write S as a 0/1 matrix x with row sums r_i and column sums c_j. The number of neighbours of the cell (i, j) in S is r_i + c_j - 2x_ij, so the condition is

    (1)   r_i + c_j - 2 x_ij >= k   for all i, j.

Throughout, k >= 1 and n, m >= 1 are integers, a runs through 0, 1, ..., k, and b = k - a. For given n, m, k let f_a be the least integer T with

    (2)   T >= an,
    (3)   T >= bm,
    (4)   T + a floor((T - an)/2) + b floor((T - bm)/2) >= an + bm.

The left side of (4) grows with T, so all integers T >= f_a satisfy the three conditions. Put f(n, m, k) = min over a of f_a.

**Theorem A.** gamma_kt(K_n [] K_m) >= f(n, m, k) for all n, m, k for which a total k-dominating set exists.

**Theorem B.** gamma_kt(K_n [] K_m) = f(n, m, k) for all k >= 2 and m >= n >= 6k + 12.

**Theorem C.** If n >= 2, m >= k and m >= (2k + 1)n/3, then gamma_kt(K_n [] K_m) = f(n, m, k) = kn.

**Corollary D.** Let k >= 2. Then gamma_kt(K_n [] K_n)/n tends to (k^2 + 4k + 1)/(2(k + 2)) for odd k, and to k(k + 4)/(2(k + 2)) for even k. The second limit is Theorem 2.15 of the source.

So for k >= 2 the formula f answers both questions for all boards with both sides at least 6k + 12; for n > m exchange the sides. It is a minimum over a, but there at most two values of a can give the minimum: by the proof of Theorem B they satisfy |a - A| < 2/3 with A = (k+2)m/(n+m) - 1, or a = k. For small boards f can be smaller than the true value (section 5).

## 1. The lower bound

*Proof of Theorem A.* Let S satisfy (1) and have T elements. Let a be the smaller of k and the least row sum, and b = k - a. We show (2), (3) and (4) for this a.

Every row sum is at least a, which is (2). If a = k, then b = 0, (3) is trivial, and (4) follows from (2). Let a < k. Then some row has the sum a, and (1) for its cells gives c_j >= k - a = b for every column, which is (3).

Let R1 be the number of rows with sum a + 1 and R2 the number with sum at least a + 2. Let C1 and C2 be the numbers of columns with sum b + 1 and at least b + 2. Call a row *low* if its sum is a or a + 1, and a column low if its sum is b or b + 1: these are n - R2 rows and m - C2 columns. By (1) a cell (i, j) of S has r_i + c_j >= a + b + 2. So a cell of S in a low row and a low column lies in one of the R1 rows and one of the C1 columns. Let y be the number of such cells. Then

    (5)   y <= R1 C1,   y <= (a + 1) R1,   y <= (b + 1) C1.

Count the cells of S that lie in a low row or in a low column:

    (6)   T >= [a(n - R2) + R1] + [b(m - C2) + C1] - y.

Put P = T - an and Q = T - bm. Counting S by rows and by columns, P >= R1 + 2R2 and Q >= C1 + 2C2, so R2 <= floor((P - R1)/2) and C2 <= floor((Q - C1)/2). So (4) follows from (6) if

    (7)   a [ floor(P/2) - floor((P - R1)/2) ] + R1 + b [ floor(Q/2) - floor((Q - C1)/2) ] + C1 - y >= 0.

If R1 = 0 or C1 = 0, then y = 0 and (7) holds. Otherwise floor(P/2) - floor((P - R1)/2) >= (R1 - 1)/2, and the same for Q, so the left side of (7) is at least

    (8)   g = a(R1 - 1)/2 + R1 + b(C1 - 1)/2 + C1 - y.

- If C1 <= a + 1 and R1 <= b + 1, use y <= R1 C1, a >= C1 - 1 and b >= R1 - 1: g >= (R1 - 1)(C1 - 1) + R1 + C1 - R1 C1 = 1.
- If C1 >= a + 1 and R1 >= b + 1, use y <= ((a + 1)R1 + (b + 1)C1)/2: g >= (R1 + C1 - a - b)/2 >= 1.
- If C1 <= a + 1 and R1 >= b + 1, use y <= (b + 1)C1. The bound grows with R1, and at R1 = b + 1 it is b(a + 1 - C1)/2 + 1 >= 1.
- If C1 >= a + 1 and R1 <= b + 1, exchange rows and columns. QED

## 2. A construction

**Lemma 1.** Let 1 <= a <= k - 1 and let T satisfy (2), (3) and (4). Put

    (9)   R = floor((T - an)/2),   C = floor((T - bm)/2),   y = T - a(n - R) - b(m - C).

If b <= R <= n, a <= C <= m and y <= RC, then there is a total k-dominating set with T cells.

*Proof.* By (4), y >= 0. Call R rows and C columns *high* and the others low. We look for a 0/1 matrix with T ones such that

- a low row and a low column never meet in a one;
- each low row has exactly a ones and each low column exactly b ones;
- each high row has at least a + 2 ones and each high column at least b + 2 ones.

There is such a matrix with fractional entries: put a/C in the cells of low rows and high columns, b/R in those of high rows and low columns, y/(RC) in those of high rows and high columns, and 0 elsewhere. All entries are between 0 and 1. The sum of a high row is (b(m - C) + y)/R = (T - an + aR)/R = a + (T - an)/R >= a + 2, and
the sum of a high column is in the same way b + (T - bm)/C >= b + 2. The conditions, together with the total T, are the constraints of a circulation in a network with integral lower and upper bounds:

- from a source to each row: from a to a for a low row, from a + 2 to m for a high one;
- from a row to a column, for each cell that is not in a low row and a low column: from 0 to 1;
- from each column to a sink: from b to b for a low column, from b + 2 to n for a high one;
- from the sink back to the source: from T to T.

The matrix above is a feasible circulation. By the integrality theorem for circulations, a network with integral bounds that has a feasible circulation has an integral one. So the wanted 0/1 matrix exists.

It satisfies (1): a cell in a low row and a low column has a + b = k. A one in a low row and a high column has at least a + (b + 2) - 2 = k, and a one in a high row and a low column has at least (a + 2) + b - 2 = k. Every other cell has at least k without the subtraction, or at least (a + 2) + (b + 2) - 2. QED

**Lemma 2.** f_k = kn. If m >= k and n >= 2, then k full columns are a total k-dominating set with kn cells.

*Proof.* For a = k and b = 0, T = kn satisfies (2) to (4). In the set, each row sum is k. A cell in a full column has k + n - 2 >= k neighbours, any other cell k. QED

## 3. Large boards

Without the rounding in (4), the least T would be

    (10)   T_a = [a(a + 2)n + b(b + 2)m] / (k + 2).

**Lemma 3.** f_a >= T_a. If T_a >= an and T_a >= bm, then f_a < T_a + 2.

*Proof.* By floor(z/2) <= z/2, (4) gives T(1 + k/2) >= an + bm + (a^2 n + b^2 m)/2, which is T >= T_a. By floor(z/2) >= (z - 1)/2, (4) holds if T(1 + k/2) >= an + bm + (a^2 n + b^2 m)/2 + k/2, that is if T >= T_a + k/(k + 2). The least integer T with this property is less than T_a + k/(k + 2) + 1 < T_a + 2, and it satisfies (2) and (3), because T >= T_a. So f_a is at most this T. QED

Let N = n + m and define the real numbers A and B by

    (11)   A + 1 = (k + 2)m/N,   B + 1 = (k + 2)n/N,   so A + B = k.

For a = A + e, and so b = B - e,

    (12)   T_a - an = b(1 - e)N/(k + 2),   T_a - bm = a(1 + e)N/(k + 2),   T_a = T* + e^2 N/(k + 2),

where T* does not depend on a. Indeed (k + 2)(T_a - an) = b((b + 2)m - an) by (10), and (b + 2)m - an = (B + 1)m - (A + 1)n + (1 - e)(m + n), where (B + 1)m = (A + 1)n. The second equation is the same with rows and columns exchanged. The third holds because T_a is quadratic in a with leading coefficient N/(k + 2), and
T_(a+1) - T_a = [(2a + 3)n - (2b + 1)m]/(k + 2) is 0 at a + 1/2 = A.

*Proof of Theorem C.* By (12), T_a is convex in a, and T_k - T_(k-1) = [(2k + 1)n - 3m]/(k + 2) <= 0. So T_a >= T_k = kn for all a <= k, and f >= kn by Lemma 3. By Lemma 2, f = f_k = kn, and the set of Lemma 2 has this size. With Theorem A this proves Theorem C. QED

*Proof of Theorem B.* Let m >= n >= 6(k + 2) and k >= 2. Then N/(k + 2) >= 12. As n <= m, A >= k/2.

Let a* be the element of {0, ..., k} closest to A and e* = a* - A. If A <= k, then |e*| <= 1/2, and Lemma 3 applies to a* by (12). If A > k, then a* = k, b = 0, and T_k = kn, so Lemma 3 applies too. In both cases f <= f_(a*) < T_(a*) + 2.

Let a be a number with f_a = f, and e = a - A. By Lemma 3 and (12),

    (13)   e^2 < (e*)^2 + 2(k + 2)/N <= (e*)^2 + 1/6.

If A > k, then a = k: for a <= k - 1 we would have e^2 >= (A - k + 1)^2 > (e*)^2 + 1. If A <= k, then e^2 < 1/4 + 1/6 < 4/9.

If a = k, then f = kn, and Lemma 2 gives a set of this size, as m >= k.

Let a <= k - 1. Then |e| < 2/3, b >= 1, and a > A - 2/3 >= k/2 - 2/3 > 0, so a >= 1. We check the conditions of Lemma 1 for T = f.

- *R >= 2b and C >= 2a.* By (12), T - an >= T_a - an = b(1 - e)N/(k + 2) >= 4b, and T - bm >= a(1 + e)N/(k + 2) >= 4a.
- *R <= n and C <= m.* We have T < T_(a*) + 2 <= T_a + 2, because a* minimises e^2. With N/(k + 2) = n/(B + 1) and b = (B + 1) - (1 + e), R <= (T - an)/2 < (n/2)(1 - e)(1 - (1 + e)/(B + 1)) + 1 < (n/2)(5/3) + 1 <= n, as n >= 6. In the same way
  C < (m/2)(1 + e)(1 - (1 - e)/(A + 1)) + 1 < 5m/6 + 1 <= m, by N/(k + 2) = m/(A + 1) and a = (A + 1) - (1 - e).
- *y <= RC.* By (9), y = T - an - bm + aR + bC <= T - an - bm + a(T - an)/2 + b(T - bm)/2 = ((k + 2)/2)(T - T_a) < k + 2. And RC >= 4ab >= 4(k - 1) >= k + 2, as k >= 2.

So Lemma 1 gives a total k-dominating set with f cells. With Theorem A this proves Theorem B. QED

*Proof of Corollary D.* For n = m, (10) is n (a^2 + b^2 + 2k)/(k + 2), least for a and b as equal as possible: a = b = k/2 for even k, and a = (k - 1)/2 for odd k. By the proof of Theorem B, T_(a*) <= f < T_(a*) + 2 for this a* and n >= 6k + 12, and f = gamma_kt. QED

## 4. Smaller boards

The conditions of Lemma 1 can be checked for a given board. For 2 <= k <= 20 verify.py does this for every board with 2k + 2 <= n <= 6k + 11 and n <= m < (2k + 1)n/3, for one a with f_a = f. Theorem B covers n >= 6k + 12 and Theorem C covers m >= (2k + 1)n/3. So for these k,

    gamma_kt(K_n [] K_m) = f(n, m, k)   for all m >= n >= 2k + 2.

This rests on Theorems A, B, C and Lemma 1 and on the finite check. For 9 x 9 and 12 x 12 with k = 3 it gives 20 and 27, where the source has 21 and 28 in (19). The 5 x 10 board is smaller than this section asks; there the value for k = 3 is 14, by Theorem A and an explicit set. result.json has sets of these sizes, checked cell by cell.

## 5. What is not shown

- A formula for all boards with n < 2k + 2. There f is a lower bound, and it is not always the value: on the 3 x 3 board with k = 3, f = 7, but no 7 cells will do.
- That n >= 2k + 2 is enough for every k. It is checked for k <= 20 only.

## 6. What the program checks

check_lemmas.py computes gamma_kt from the definition for small boards and compares it with f, tests (4), (5), (6) and (8) on random sets, builds the sets of Lemma 1 by a flow and checks (1) cell by cell, and tests (12), |a - A| < 2/3 and Lemma 3 with fractions.
