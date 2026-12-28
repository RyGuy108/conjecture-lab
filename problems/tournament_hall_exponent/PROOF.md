# Proof: the largest Hall exponent of the line digraph of a strong tournament

The question is number 1 on p. 480 of R. A. Brualdi, K. P. Kiernan, "Hall exponents of matrices, tournaments and their line digraphs", Czechoslovak Math. J. 61 (2011) 461-481.

A tournament T of order n is an orientation of the complete graph on n vertices; x -> y means that the arc goes from x to y. It is strong if there is a path from every vertex to every other one. The vertices of the line digraph LD(T) are the arcs of T, with an arc from a to b if b starts where a ends. The Hall exponent h of a digraph with adjacency matrix A is the least k >= 1
for which A^k has a non-zero permanent, and h* is the least k such that A^i has a non-zero permanent for all i >= k. T*_n is the tournament on v_1, ..., v_n with v_i -> v_(i+1), and v_b -> v_a for all b >= a + 2. C(x,2) stands for x(x-1)/2.

For j >= 3 and n >= j + 4 put

  psi_1(j) = C(j-1,2) + 5 - n,  psi_2(j) = C(j+1,2) + 7 - 2n,  phi_m(j) = m^2 - m(n-j) + C(j,2) + 2,

and let mu(j) be the least of psi_1(j), psi_2(j) and the numbers phi_m(j) with 3 <= m <= n-1-j.

**Theorem 1.** For n >= 3 and every strong tournament T of order n, h(LD(T)) <= h(LD(T*_n)).

**Theorem 2.** For n >= 8, h(LD(T*_n)) = 1 + j_0, where j_0 is the least j >= 3 with mu(j) >= 0. For n >= 13 this is 1 plus the least j with floor((n-j)^2/4) <= C(j,2) + 2. For n = 3, ..., 7 the values are 1, 3, 4, 4, 5.

**Theorem 3.** For n >= 11 and every strong tournament T of order n, h*(LD(T)) <= h(LD(T*_n)).

Theorem 1 answers the question with yes. For n = 3, ..., 7 Theorems 1 and 2 are checked by verify.py for all tournaments. From here on n >= 8.

## 1. Translation

Let T be strong of order n and V its vertex set. For X in V let O(X) be the sum of the out-degrees of the vertices in X and In(X) the sum of their in-degrees. Then O(X) + In(X) = (n-1)|X|, and O(V) = In(V) = C(n,2). O(X) is C(|X|,2) plus the number of arcs that leave X. As T is strong,

**(1)** O(X) >= C(|X|,2) + 1 if X is neither empty nor V.

For W in V let R_i = R_i(W) be the set of the ends of the walks with i steps that start in W; R_0 = W. For a set W that is not empty and for j >= 0 put f(W) = O(R_j(W)) - In(W); when needed we write f_(T,j)(W).

**(2)** *The matrix A^(j+1) of LD(T) has a non-zero permanent if and only if f_(T,j)(W) >= 0 for all W.* The entry of A^(j+1) in the row a and the column b is not 0 exactly if there is a walk with j steps in T from the end of a to the start of b. By Hall's theorem the permanent is not 0 if and only if any set of rows, with W the set of the ends of its arcs, has at most as many elements as there are arcs that start in
R_j(W), and this number is O(R_j(W)). For given W the largest set of rows consists of the In(W) arcs that end in W; the set of their ends is W, because in a strong tournament with n >= 3 every vertex has an arc coming in.

If R_j(W) = V, then f(W) = C(n,2) - In(W) >= 0.

## 2. The sets R_i

Fix W, not empty, with m elements, and j with 3 <= j <= n - 4. Put S_i = R_0 u ... u R_i, New_i = S_i \ S_(i-1) for i >= 1, and r = |R_j|.

**(a)** R_i is contained in R_(i+p) for 3 <= p <= n, because every vertex of a strong tournament lies on cycles of all the lengths 3, ..., n (J. W. Moon, "On subtournaments of a tournament", Canad. Math. Bull. 9 (1966) 297-301, Theorem 1).

**(b)** R_i \ R_(i+1) has at most one element. An element has no in-neighbour in R_i, so it beats all other elements of R_i. If it exists we call it p_i.

**(c)** If S_i is not V, then some arc leads from S_i to V \ S_i. Every such arc starts in S_i \ S_(i-1) and ends in S_(i+1). So New_(i+1) is not empty.

**(d)** S_j \ R_j is contained in {p_(j-1), p_(j-2)}: an x in R_a with a <= j-3 is in R_j by (a); an x in R_(j-2) is p_(j-2) or in R_(j-1); an x in R_(j-1) is p_(j-1) or in R_j.

**(e)** If p_i exists and i >= 1, then p_(i-1) exists, p_(i-1) -> p_i, and p_(i-1) is the only in-neighbour of p_i in R_(i-1). For p_i has an in-neighbour in R_(i-1). Every element of R_(i-1) other than p_(i-1) is in R_i, where p_i has no in-neighbour. So p_0, ..., p_i all exist.

**(f)** p_i is not in R_a for a <= i-2, since otherwise p_i is in R_(i+1) by (a). So for i >= 1 the least index a with p_i in R_a, written tau(p_i), is i-1 or i. The p_i are different: p_a = p_b with a < b gives a = b-1 by this, but p_(b-1) -> p_b.

**Lemma A.** Suppose that S_(j-1) is not V. Then

  (i) if m >= 3, then r >= m + j;
  (ii) if m = 2, then r >= j + 2, or r = j + 1 and at least 3 arcs leave R_j;
  (iii) if m = 1, then r >= j, or r = j - 1 and at least 3 arcs leave R_j.

*Proof.* By (c) New_1, ..., New_j are not empty. Let Y = S_j \ R_j. Then r = m + |New_1| + ... + |New_j| - |Y|. If Y is empty, then r >= m + j. Let Y be not empty, and let t be the largest index with p_t in Y, so t = j-1 or j-2 by (d), t >= 1, and p_0, ..., p_t exist.

*Case 1: m >= 2 and p_1 is not in W.* The set P = {p_1, ..., p_t} is disjoint from W by (f). W' = W \ {p_0} is not empty, and neither is its complement, so there is an arc b -> y_1 with b in W' and y_1 not in W'. As p_0 has no in-neighbour in W, y_1 is not p_0, so y_1 is in New_1. We have b in R_1, since b is not p_0. And y_1 is not in P: p_1 has no in-neighbour in R_1; and if y_1 = p_a with a >= 2, then a = 2
by (f), and b = p_1 by (e), but p_1 is not in W.

  - Y = {p_(j-1)}. The j-1 elements of P, y_1 and an element of New_j are different, because the elements of P lie in S_(j-1). So the sets New_i have together at least j+1 elements, and r >= m + j.
  - Y = {p_(j-2)}. The j-2 elements of P, y_1, an element of New_(j-1) and one of New_j are different. Again r >= m + j.
  - Y = {p_(j-1), p_(j-2)}. We need j+2 elements. The elements of P, y_1 and one element of New_j are j+1. If tau(p_a) = a-1 for some a with 2 <= a <= j-1, then the path p_a -> ... -> p_(j-1) gives tau(p_(j-1)) <= j-2. Then New_(j-1) has no element of P, and one of its elements is the last one needed. Otherwise tau(p_a) = a for a = 1, ..., j-1. Let B = R_1 \ {p_1}. It contains
    W', so it is not empty, and there is an arc b -> y with b in B and y not in B. y is not p_1, because p_1 has no in-neighbour in R_1. So y is in R_2 and not in R_1. If y is in W, then y = p_0, so p_0 is in R_2 and p_(j-2) in R_j, a contradiction. So y is in New_2. If y = p_a, then a = tau(p_a) = 2 and b = p_1 by (e), a contradiction. So y is the last element needed.

*Case 2: m >= 2 and p_1 is in W.* Then p_a is in R_(a-1) for a = 1, ..., t, and so tau(p_a) = a-1 by (f). If p_(j-2) were in Y, it would be in R_(j-3), and by (a) in R_j. So Y = {p_(j-1)}. The j-2 elements p_2, ..., p_(j-1) lie in New_1, ..., New_(j-2). With one element z of New_(j-1) and one element z' of New_j the sets New_i have at least j elements, and r >= m + j - 1.

If m >= 3, then Q = W \ {p_0, p_1} is not empty, and there is an arc q -> y with q in Q and y not in Q. y is not p_0, and not p_1 by (e). So y is in New_1. If y = p_a, then a = 2 by (f), and q, which is in R_1, is p_1 by (e), a contradiction. So the sets New_i have at least j+1 elements, and r >= m + j.

If m = 2, then W = {p_0, p_1}. Suppose r = j + 1. Then the New_i have no other elements than those named, S_j has j+2 < n elements, and R_j = S_j \ {p_(j-1)}. These arcs leave R_j: p_(j-2) -> p_(j-1); z' -> p_(j-1), because p_(j-1) is in R_(j-2) and z' is not in R_(j-1); and by (c) an arc from z' to V \ S_j.

*Case 3: m = 1.* S_j has at least j+1 elements and Y at most 2, so r >= j-1. Suppose r = j-1. Then |S_j| = j+1 < n, |Y| = 2, W = {w_0} and New_i = {w_i} for i = 1, ..., j. No vertex of S_(i-2) beats w_i. So w_(i-1) -> w_i, and w_b -> w_a for b >= a+2. By (f) p_i is w_(i-1) or w_i, and as the p_i are different, p_i = w_i for i = 0, ..., j-1. So R_j consists of w_0, ..., w_(j-3) and w_j. These arcs leave it:
w_(j-3) -> w_(j-2), w_j -> w_(j-2), and by (c) an arc from w_j to V \ S_j. QED

## 3. The lower bound for f

**Lemma B.** If R_j and S_(j-1) are not V, then f(W) >= phi_m(j) and 3 <= m <= n-1-j if m >= 3, f(W) >= psi_2(j) if m = 2, and f(W) >= psi_1(j) if m = 1.

*Proof.* If m >= 3, then m + j <= r <= n-1, and with (1) for R_j and for W

  f(W) >= C(m+j,2) + 1 - (m(n-1) - C(m,2) - 1) = phi_m(j).

If m = 2, then In(W) <= 2(n-1) - 2 by (1), and O(R_j) >= C(j+1,2) + 3 in both cases of (ii), since C(j+2,2) + 1 >= C(j+1,2) + 3. If m = 1, then In(W) <= n-2, and O(R_j) >= C(j-1,2) + 3 in both cases of (iii), since C(j,2) + 1 >= C(j-1,2) + 3 for j >= 3. QED

**Lemma C.** If R_j is not V but S_(j-1) = V, then f(W) is at least the smaller one of psi_1(j) and psi_2(j).

*Proof.* By (d) W' = V \ R_j has 1 or 2 elements. Let T' be T with all arcs turned, and R'_i the sets of section 1 for T' and W'. No walk with j steps leads from W to W', so R'_j does not meet W, and

  f_(T,j)(W) = O(R_j) - In(W) = In(V \ W) - O(W') >= In(R'_j) - O(W') = f_(T',j)(W'),

because in-degrees of T are out-degrees of T'. T' is strong and R'_j is not V. If S'_(j-1) is not V, then Lemma B for T' and W' gives the claim. Otherwise R'_j has at least n-2 >= j+2 elements by (d), so by (1) its sum of out-degrees in T' is at least C(j+2,2) + 1, which is at least C(j+1,2) + 3 and C(j-1,2) + 3. As in Lemma B, f_(T',j)(W') is at least psi_2(j) or psi_1(j). QED

So for 3 <= j <= n-4 and every strong T

**(3)** f_(T,j)(W) >= min(0, mu(j)) for all W.

## 4. The tournament T*_n

Let 3 <= j <= n-4. In T*_n we have, by induction on j,

  - for W = {v_1}: R_j consists of v_1, ..., v_(j-2) and v_(j+1). Three arcs leave it: v_(j-2) -> v_(j-1), v_(j+1) -> v_(j-1), v_(j+1) -> v_(j+2). In(W) = n-2. So f(W) = psi_1(j).
  - for W = {v_1, v_2}: R_j consists of v_1, ..., v_(j-1), v_(j+1), v_(j+2). Three arcs leave it: v_(j-1) -> v_j, v_(j+2) -> v_j, v_(j+2) -> v_(j+3). In(W) = 2n-4. So f(W) = psi_2(j).
  - for W = {v_1, ..., v_m} with 3 <= m <= n-1-j: R_j = {v_1, ..., v_(m+j)}. One arc leaves R_j and one leaves W. So f(W) = phi_m(j).

For the first two start with R_3 = {v_1, v_4} and R_3 = {v_1, v_2, v_4, v_5}.

So for T = T*_n the condition of (2) holds for j if and only if mu(j) >= 0, and if mu(j) >= 0, then by (3) it holds for j and every strong T.

*Proof of Theorems 1 and 2.* The numbers psi_1(j), psi_2(j) and phi_m(j) grow with j, and the range of m shrinks. So mu does not fall. For j = n-4 only m = 3 occurs, and psi_1 = C(n-5,2) + 5 - n, psi_2 = C(n-3,2) + 7 - 2n and phi_3 = C(n-4,2) - 1 are not negative for n >= 8. So j_0 exists and is at most n-4. For j = 0, 1, 2 and W = {v_1, v_2, v_3} in T*_n we have R_j = {v_1, ..., v_(3+j)} and
f(W) = C(3+j,2) + 5 - 3(n-1) <= 18 - 3n < 0. Hence h(LD(T*_n)) = 1 + j_0, and h(LD(T)) <= 1 + j_0 for every strong T.

It remains to prove the formula for n >= 13. The least value of phi_m(j) over all whole numbers m is C(j,2) + 2 - floor((n-j)^2/4), taken at m = floor((n-j)/2), and for 3 <= j <= n-6 this m lies between 3 and n-1-j. Let j_1 be the least j >= 0 with

**(4)** floor((n-j)^2/4) <= C(j,2) + 2.

The left side falls and the right side does not fall as j grows. For j = 5 and n >= 13 (4) is false, so j_1 >= 6. By section 5 j_0 <= n-6, and mu(j_0) >= 0 gives (4) for j_0, so j_1 <= j_0 <= n-6. We show mu(j_1) >= 0, which gives j_0 = j_1. Write j = j_1. A square x leaves the remainder 0 or 1 on division by 4, so x <= 4 floor(x/4) + 1. So (4) gives (n-j)^2 <= 4C(j,2) + 9 = 2j^2 - 2j + 9 <= (3j/2)^2 for j >= 6, so n <= 5j/2. Then psi_1(j) >= C(j-1,2) + 5 - 5j/2 >= 0 for j >= 6, and
psi_2(j) >= C(j+1,2) + 7 - 5j >= 0 for j >= 7. For j = 6 (4) gives (n-6)^2 <= 69, so n <= 14 and psi_2(6) = 28 - 2n >= 0. QED

## 5. Proof of Theorem 3

By (a), f_(T,j+p)(W) >= f_(T,j)(W) for 3 <= p <= n. So if the condition of (2) holds for j_0, j_0 + 1 and j_0 + 2, then it holds for all j >= j_0. By (3) and since mu does not fall, it holds for j_0 <= j <= n-4. So it is enough that j_0 <= n-6, that is, mu(n-6) >= 0, for n >= 11. For j = n-6 the numbers are

  psi_1 = C(n-7,2) + 5 - n,  psi_2 = C(n-5,2) + 7 - 2n,  phi_3 = C(n-6,2) - 7,  phi_4 = C(n-6,2) - 6,  phi_5 = C(n-6,2) - 3.

For n = 11 they are 0, 0, 3, 4, 7, and they grow with n. QED

## 6. Remarks

- T*_n is not the only strong tournament with the largest Hall exponent.
- The source also asks (question 3) whether h* = h for the line digraphs of all tournaments. This is not proved here. By (a), if the condition of (2) holds for j, it can fail for a larger number only at j+1 or j+2.
- `check_lemmas.py` tests (a) to (f), Lemma A, (3) and the sets of section 4 on examples from the definitions, and the formulas of sections 4 and 5 for n up to 400. `verify.py` computes the Hall exponents of all tournaments with 3 to 7 vertices and of T*_n for n up to 20 from the definition.
