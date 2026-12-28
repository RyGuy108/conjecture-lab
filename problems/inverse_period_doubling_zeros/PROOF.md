# Proof: the zeros of the inverse period-doubling sequence are not k-regular

The source is N. Rampersad, M. Stipulanti, "The Formal Inverse of the Period-Doubling Sequence", J. Integer Sequences 21 (2018), arXiv:1807.11899v1, Problem 29.

Let D = sum d_n X^n over the field with two elements, where d_n is the exponent of 2 in n + 1, mod 2 (the period-doubling sequence). Let U = sum u_n X^n be its inverse under composition: D(U(X)) = X, u_0 = 0. Let b_0 < b_1 < b_2 < ... be all n >= 0 with u_n = 0. So b = 0, 2, 3, 4, 6, 8, 9, 10, 11, ... (A317544).

**Theorem.** The sequence b is not k-regular for any k >= 2.

This answers Problem 29 of the source with no. The proof is by hand and complete; the programs only test it. Sections 1 and 2 are known from the source and are proved here again for completeness.

## 1. A recurrence

**Lemma 1.** u_1 = 1, u_{2n} = 0 for n >= 0, u_{4n+1} = u_{2n-1} for n >= 1, u_{4n+3} = u_n for n >= 0.

*Proof.* X D is the sum of all X^m with an odd exponent of 2 in m, and (X D)(X^2) = (X D)^2 is the sum over all m >= 1 with an even exponent of 2 that is not 0. So XD + (XD)^2 = X^2/(1 + X^2), that is (1 + X^2)(D + X D^2) = X. Put U for X; then D becomes X, and (1 + U^2)(X + U X^2) = U, or

    (1)   X^2 U^3 + X U^2 + (1 + X^2) U + X = 0.

(1) has only one solution with u_0 = 0, because it gives each coefficient from the earlier ones. Now let U be the series given by the recurrence, and U = X V(X^2) = X V^2 with V = sum u_{2n+1} X^n. The recurrence says V = 1 + X^2 V(X^2) + X U(X^2) = 1 + X^2 V^2 + X U^2 = 1 + X^2 V^2 + X^3 V^4. With
E := 1 + V + XV + XV^2 + X^2 V^3 this is (1 + XV) E = 0, so E = 0. The left side of (1) is X E^2 = 0. So this U satisfies (1). QED

## 2. The ones

Let A = {n : u_n = 1}, with elements a_0 < a_1 < ... = 1, 5, 7, ... All are odd. We write numbers in base 2.

**Lemma 2.** The words of the elements of A are the words 1^(2i+1), and the words x 0 1^(2i+1), where i >= 0 and x starts with 1 and is a product of the words 1 and 00.

*Proof.* By Lemma 1 a word w11 stands for an element of A exactly if w does, and even numbers (also 0) are not in A. This removes pairs of ones from the end until the word is empty, ends in 0, is the word 1, or ends in 01. Only the last case is open. So let the word be n01 with n >= 1, and n = w 1 0^e with e >= 0. Then
u_{4n+1} = u_{2(n-1)+1}, and the word of 2(n-1)+1 is w 0 1^(e+1), without its leading 0 if w is empty. If e is odd, removing pairs of ones leaves w0 or the empty word, and the number is not in A. If e is even, it leaves w01, or 1 if w is empty. So we can take off 1 0^e with even e from the end of n, and the number is in A exactly if this uses up all
of n. QED

So in the word of an element of A all blocks of zeros but the last one have even length, and the last one, if there is a block, has odd length. In particular

    (2)   the word of an element of A does not start with 1010, and it does not start with 1 0^e 1010 for any e >= 1,

because then a block with one zero would come before another block of zeros.

**Lemma 3.** Let F_0 = 0, F_1 = 1, F_2 = 1, ... be the Fibonacci numbers. A has F_m + (-1)^m elements in [2^m, 2^(m+1)), and K_m elements below 2^m, where K_m = F_{m+1} - 1 for even m and K_m = F_{m+1} for odd m.

*Proof.* There are F_L words x of length L >= 1 as in Lemma 2: the products of 1 and 00 of length L - 1 are counted by the Fibonacci recurrence with first values 1, 1. The words with m + 1 digits have L + 1 + (2i+1) = m + 1, so their number is F_{m-1} + F_{m-3} + ... down to F_1 or F_2, plus 1 for the word of ones if m is even. This is
F_m + 1 for even m and F_m - 1 for odd m. Now sum F_0 + ... + F_{m-1} = F_{m+1} - 1. QED

Let phi be the golden ratio and c = log_2 phi = 0.694... . By Lemma 3, A has O(N^c) elements below N, and K_m = phi^(m+1)/sqrt(5) + O(1).

**c is irrational**, since phi^q for q >= 1 is (L + F sqrt(5))/2 with F = F_q > 0, which is not a power of 2.

## 3. The gaps of b

Suppose that b is k-regular. Then so is g_n = b_{n+1} - b_n, because k-regular sequences are closed under shifts and differences, and since A has no two consecutive numbers, g_n is 1 or 2. A k-regular sequence with finitely many values is k-automatic (for both facts see J.-P. Allouche, J. Shallit, Theoret. Comput. Sci. 98 (1992) 163-197). So the set S = {n : g_n = 2} is k-automatic. We have

    (3)   S = {a_j - j - 1 : j >= 0},

because g_n = 2 means that b_n + 1 = a_j for some j, and then n is the number of members of b below a_j - 1, which is a_j - 1 - j. Conversely, for every j the even numbers a_j - 1 and a_j + 1 are in b, one after the other. No value is taken twice, as a_{j+1} >= a_j + 2. If a_j - j - 1 = n, then j = O(a_j^c), so a_j = n + O(n^c).

## 4. k is not a power of 2

The set of base-k words, first digit first and without leading zeros, of the elements of S is an infinite regular language: S is k-automatic, and for this it does not matter whether the automaton reads the first or the last digit first, because the reversal of a regular language is regular (J.-P. Allouche, J. Shallit, Automatic Sequences, Cambridge University Press, 2003). By the pumping lemma it contains x y^i w for all i >= 0, with some words x, y, w and y not empty. Let y have length s. These words stand for numbers n_i = alpha k^(si) + beta with fixed rational numbers alpha and beta. Here alpha > 0, because the words have no leading zeros and get longer, so n_i tends to infinity. By section 3 there is an element of A
that is n_i (1 + o(1)), so its logarithm to base 2 is log_2 alpha + i s log_2 k + o(1). As k is not a power of 2, log_2 k is irrational, and these numbers are dense mod 1. So for infinitely many i the fractional part lies between two fixed numbers inside (log_2(10/8), log_2(11/8)), and for large i of this kind the element of A starts with 1010 in base 2. This contradicts (2).

## 5. k is a power of 2

Then S is 2-automatic, since for k = 2^s being k-automatic and being 2-automatic is the same (same book, Theorem 6.6.4). The direction used here: let f be the indicator of S. It has finitely many subsequences f(k^q n + i), 0 <= i < k^q. A subsequence f(2^(sq+r) n + j) with 0 <= r < s and 0 <= j < 2^(sq+r) is one of them taken at 2^r n + j', where j = k^q j' + i and 0 <= j' < 2^r.
So there are finitely many of these too. Take a finite automaton that reads base-2 words, first digit first, and accepts the elements of S. The state after the word 1 0^r is periodic in r from some r_0 on, with a period P. For m > r_0 let T_m be the set of all t with 0 <= t < 2^(m - r_0) and 2^m + t in S. The word of 2^m + t is 1 0^(m-l) followed by the word of t, of length l <= m - r_0 (l = 0 for
t = 0). So for a given t, whether 2^m + t is in S depends only on m mod P, as long as t < 2^(m - r_0). Hence

    (4)   if m < m' and m = m' mod P, then T_m consists of the elements of T_m' below 2^(m - r_0).

T_m is not empty for large m: let e be r_0 + 1 or r_0 + 2, whichever is even. The word 1 0^e 1 ... 1 0 1 with m + 1 digits is in A by Lemma 2. It is 2^m + z with z between 2^(m-e-1) and 2^(m-e), and the element of S that belongs to it by (3) is 2^m + z - O(2^(cm)), which is 2^m + t with 0 <= t < 2^(m - r_0) for large m.

By (4), the least element of T_m is, for all large m in a residue class mod P, a constant q: once T_m is not empty, the later sets in the class have the same least element. Fix the residue class. Let a_j = 2^m + z be the element of A with a_j - j - 1 = 2^m + q. Then j = K_m + i, where i is the number of elements of A in [2^m, 2^m + z), so

    (5)   z = q + 1 + K_m + i.

By section 3, z = q + 1 + j = O(2^(cm)), so z < 2^(m-1) for large m. Let 2^m + z' be one of these i elements; z' > 0, because 2^m is even and so not in A. As z' < z < 2^(m-1), its word is 1 0^e followed by the word of z', with e >= 1. By Lemma 2, z' is in A: either another block of zeros follows, and the word of z' has the second form of the lemma too, or z' has only ones, and their number is odd. So
i = O(z^c) = o(z), and by (5) z = K_m (1 + o(1)) = (phi^(m+1)/sqrt(5)) (1 + o(1)).

So log_2 z = (m + 1)c - log_2 sqrt(5) + o(1). Along the residue class m = m_0 + hP this is dense mod 1, because Pc is irrational. As in section 4, for infinitely many m in the class z starts with 1010 in base 2. Since z = o(2^m), the word of a_j = 2^m + z is 1 0^e z with e >= 1 and with z starting with 1010. This contradicts (2). QED
