# Proof: the inverse of the generalized Thue-Morse sequence for primes above 3

The source is L. Merta, "Formal inverses of the generalized Thue-Morse sequences and variations of the Rudin-Shapiro sequence", DMTCS 22:1 (2020) #15, arXiv:1810.03533v3, Conjectures 2.15, 2.16 and 2.17.

Let p be a prime. t(m) is the sum of the base-p digits of m, taken mod p. F = sum_{m>=0} t(m) X^m in F_p[[X]], and C = sum_{m>=0} c_m X^m is the series with F(C(X)) = X and c_0 = 0. Words are read from the least significant digit on. The states of the automaton of (c_m) are the sequences (c_{p^k m + j})_m with
k >= 0 and 0 <= j < p^k; the letter r leads from (u_m) to (u_{pm+r}).

**Theorem.** Let p >= 5 be a prime.

  (a) (Conjecture 2.15) c_{pm+i} = 0 for all m >= 0 and (p+1)/2 <= i <= p-2.
  (b) (Conjecture 2.16) The non-zero terms of (c_m) have density 0. For every k there are p^k zeros in a row. No run of non-zero terms is longer than (p+3)/2; so no run of terms with the same non-zero value is.
  (c) (Conjecture 2.17) The word (1, p-1) leads from every state to the zero state, which is terminal. The states are: the start; the p different states (c_{p^k m}), 1 <= k <= p, which form a cycle for the letter 0; the p different states (c_{p^k m + p^k - 1}), 1 <= k <= p, which form a cycle for the letter
      p-1; a set Q' in which every state can be reached from every other one; and the zero state. These five parts have no state in common.

For p = 3 (with other bounds in (b)) and p = 5 the source derives this from the automata, which it found by computer, and it quotes p = 2 from Gawron and Ulas. The proof below is by hand, apart from one small step for p = 5 and p = 11: explicit words that verify.py applies.

Throughout n = (p-1)/2, and fractions are elements of F_p; so n = -1/2 there. Binomial coefficients with a negative lower entry, or a lower entry above the upper one, are 0.

## 1. An equation, and part (a)

From t(pm+i) = t(m) + i we get F = (1-X)^(p-1) F^p + X/(1-X)^2, where we used 1 + X + ... + X^(p-1) = (1-X)^(p-1), sum_{i<p} i X^i = X(1-X)^(p-2) and 1 - X^p = (1-X)^p. Put C for X and multiply by (1-C)^2: X(1-C)^2 = (1-C)^(p+1) X^p + C. With

    (1)   S = X(1 - C) = sum s_m X^m,   s_1 = 1,   c_m = -s_{m+1} for m >= 1,

this is, after multiplying by X,

    (2)   S^(p+1) - S^2 - S + X = 0      (equation (4) of the source).

Let T = S^p, which is a series in X^p, and R = 2S + 1 - T. By (2), S^2 + (1-T)S = X, so R^2 = (1-T)^2 + 4X. As R^p is the series R(X^p),

    (3)   R = (R^2)^(n+1) / R^p = ((1-T)^2 + 4X)^(n+1) / R(X^p).

Here T and R(X^p) are series in X^p. So all exponents of X in R are 0, 1, ..., n+1 mod p, and the same holds for S = (R - 1 + T)/2. So s_m = 0 if m = n+2, ..., p-1 mod p. By (1), c_{pm+i} = 0 for n+1 <= i <= p-2. This is (a). A run of non-zero terms therefore lies in a block of residues p-1, 0, 1, ..., n, which has
n + 2 = (p+3)/2 members. This is the last statement of (b).

## 2. States as polynomials

Write z for S. Then X = z + z^2 - z^(p+1), and power series in X are the same as power series in z. We have dX/dz = 1 + 2z - z^p = R. For a polynomial g in z let

    (4)   [g] = g/R, as a series in X, or the sequence of its coefficients.   So [g] dX = g dz, and [g] determines g.

Let L_r be the operator that sends sum a_m X^m to sum a_{pm+r} X^m, for 0 <= r < p. The Cartier operator sends the differential sum b_m z^m dz to sum b_{pm+p-1} z^m dz, and it is the same map for every choice of the variable z. So L_r(f) dX is the image of X^(p-1-r) f dX. This gives L_r[g] = [g'], where

    (5)   the coefficient of z^j in g' is the coefficient of z^(pj+p-1) in X^(p-1-r) g.

We write g' = L_r(g) for a polynomial g, which stands for [g'] = L_r([g]). For the series S, R and T, L_r is the operator on series itself; so L_r(S) is not L_r(z), although z is another name for S. Put e = p-1-r and y = 1 - z. As X^e = z^e (1 - z^p + z)^e = sum_a C(e, a) z^(a+e) (1 - z^p)^(e-a), only the terms with a + e + i = p-1 mod p, that is a = r - i mod p, count for g = z^i. For 0 <= i <= p-1 this leaves

    (6)   L_r(z^i) = C(p-1-r, r-i) y^(p-1-2r+i)       if i <= r and 2r - i <= p-1,
          L_r(z^i) = C(p-1-r, p+r-i) z y^(i-1-2r)      if i >= 2r+1,
          L_r(z^i) = 0                                 otherwise.

Let W be the space of polynomials of degree at most p-1. By (6), L_r maps W into W, and L_r(g) has degree at most p-1-r if r >= 1. (In the first line the degree is at most p-1-2r+r, in the second at most p-1-2r.) Some special cases:

  - (7)  L_{p-1}(g) is the coefficient of z^(p-1) in g, a constant. So L_{p-1}(L_r(g)) = 0 for all g in W and r >= 1.
  - (8)  L_0(1) = y^(p-1) = 1 + z + ... + z^(p-1), and L_0(z k(z)) = z k(z-1) for every polynomial k of degree at most p-2. (For k = z^(i-1), (6) gives C(p-1, p-i) z (1-z)^(i-1) = (-1)^(p-i) (-1)^(i-1) z (z-1)^(i-1).)
  - (9)  L_{n+u}(z^i) = C(n-u, i-2u) y^(i-2u) for 0 <= u <= n and 0 <= i <= p-1.

S itself is [z(1 + 2z - z^p)], which is not in W. But L_0(S) and all L_i(S) are in W:

  - (10)  L_0(S) = [z(z-1)]. By (3), the part of R with exponents divisible by p is (1-T)^(p+1)/R(X^p). So L_0(R) = (1-z)^(p+1)/R, and L_0(S) = (L_0(R) - 1 + z)/2 = [((1-z)^(p+1) - (1-z)R)/2] = [(1-z)(1 - z^p - R)/2] = [-z(1-z)].
  - (11)  i L_i(S) = [L_{i-1}(1)] for 1 <= i <= p-1, because dS/dX = 1/R = [1].

By (8) and (10), L_0^k(S) = [z(z-k)] for k >= 1.

**Part (b).** Let m >= p, with last digit r_0, next digit r_1 and so on. s_m is the constant term of ... L_{r_1} L_{r_0}(S), and L_{r_0}(S) is in W. By (7), s_m = 0 as soon as some digit r_j >= 1 with j >= 1 is followed by r_{j+1} = p-1. The numbers below p^k without such a pair of digits at places j >= 1 are
O((p^2 - 1)^(k/2)) in number, because each of the disjoint pairs of places (1,2), (3,4), ... below k can take at most p^2 - 1 values. So the non-zero s_m, and with them the non-zero c_m = -s_{m+1}, have density 0. The p^k numbers m, k >= 1, whose digits above the k last ones are p-1 and then 1 on its right give p^k zeros in a row. With section 1 this proves (b).

## 3. The states

We follow the letters from the start (c_m). By (1), c_{p^k m + j} = -s_{p^k m + j + 1}, except that c_0 = 0 while s_1 = 1.

  - *Low cycle.* U_k = (c_{p^k m})_m for k >= 1. This is 1 - L_0^(k-1) L_1(S) = 1 - [h_k] with h_k = L_0^k(1), by (11) for i = 1; the 1 corrects the term m = 0. As 1 = [R], we have U_k = [R - h_k], and R - h_k has degree p. By (8), h_k = 1 + z q_k(z) with q_{k+1}(z) = q_k(z-1) + (1 + z + ... + z^(p-2)) and q_0 = 0. So
    q_p(z) = sum over j in F_p of sum_{e<=p-2} (z-j)^e = 0, since the sum of the e-th powers of all elements of F_p is 0 for 0 <= e <= p-2. So h_p = 1 = h_0, while h_1 is not 1. As p is prime, h_1, ..., h_p are different, and U_k depends exactly on k mod p.
  - *High cycle.* V_k = (c_{p^k m + p^k - 1})_m for k >= 1. This is -(s_{p^k(m+1)})_m = -[z(z-k)]/X, which depends exactly on k mod p.
  - *Letters.* From the start: 0 leads to U_1, p-1 to V_1, and i with 1 <= i <= p-2 to -L_{i+1}(S). From U_k: 0 leads to U_{k+1}, and i >= 1 to -[L_i(h_k)], because the constant series 1 has no other terms. From V_k: p-1 leads to V_{k+1}, and i <= p-2 to -[L_{i+1}(z(z-k))].
  - *Different parts.* The start is 1 - S/X = [R - zR/X] = [R - R/(1+z-z^p)], and V_k = [-(z-k)/(1+z-z^p)]. Neither is a polynomial in the sense of (4), because 1+z-z^p, of degree p, divides neither R, from which it differs by z, nor z - k. If the start were V_k, then R(1+z-z^p) - R + z - k = 0, but the left side has degree 2p. So the start, the U_k, the
    V_k and the states in W are all different.

All states other than the start, U_k and V_k are in W. The zero state is terminal. Let Q' be the set of the other states in W. The word (1, p-1) leads from every state to zero. For states in W this is (7). The letter 1 leads from the start to -L_2(S) = -[L_1(1)]/2, from U_k to
-[L_1(h_k)] and from V_k to -[L_2(z(z-k))]; these have degree at most p-2, so the letter p-1 then gives zero. So the zero state is a state, and the word resets the automaton.

It remains to show that Q' is strongly connected.

## 4. Q' is strongly connected

**(i) From every non-zero g in W one reaches a non-zero constant.** Let g have degree D. If D = 2u, then L_{n+u}(g) is the coefficient of z^(2u) in g, by (9). If D = 2u+1, then u <= n-1 and L_{n+u}(g) has degree exactly 1, by (9). So let g = a + bz with b not 0. If a is not 0, then L_0(g) = a y^(p-1) + bz by (8), its coefficient of z^(p-1)
is a, and L_{p-1} gives a. If a = 0, then L_n(g) = bny = bn - bnz by (9), and we are in the case before.

**(ii) From every non-zero constant one reaches every other one.** For 1 <= u <= n, (6) gives L_{n-u}(1) = C(n+u, n-u) y^(2u), and by (9) L_{n+u} sends this to the constant C(n+u, 2u) =: e_u. As n = -1/2, e_u = prod_{j=1..u} (n+j)(n+1-j)/(2u)! = (-1)^u prod (j - 1/2)^2/(2u)!, so
e_u/e_{u-1} = -(2u-1)/(8u) with e_0 = 1. Let G be the group generated by e_1, ..., e_n in the multiplicative group of F_p. As e_1 = -1/8, G contains (2u-1)/u for 1 <= u <= n. For u = n this is (-2)/(-1/2) = 4, so with -1/8 it contains -2. For p = 5 and p = 7, -2 is a primitive root, and G is everything. Let p >= 11, so n >= 5. From u = 2 and u = 5:
3/2 and 9/5 are in G. So -3 = (3/2)(-2), then 9, and 5 = 9/(9/5) are in G. From u = 3, 5/3 and so 3 is in G. So -1 = (-3)/3 and 2 = (-2)/(-1) are in G. By induction all x with 1 <= x <= p-2 are in G: an even x is 2 times a smaller number, and an odd x = 2u-1 > 1 is u (2u-1)/u with u < x, u <= n. So G is everything. As the group is finite, products of the e_u give
all of G.

**(iii) From the constants one reaches, up to a non-zero factor, z(z-k) for every k.** For p = 5 and p = 11 this is shown by the words in result.json, which verify.py applies. Let p = 7 or p >= 13. On the space V of polynomials of degree at most 2 use A = L_n and N = -8 L_{n+1} L_{n-1} (first L_{n-1}). By (6) and (9),

    L_n(z^i) = C(n, i) y^i,   L_{n-1}(z^i) = C(n+1, i+2) y^(i+2),   L_{n+1}(y^j) = sum_{l>=2} (-1)^l C(j, l) C(n-1, l-2) y^(l-2)     (i <= 2, j <= 4; here n >= 3),

so with n = -1/2, in powers of y:

    A(1) = 1,   A(y) = 1 + y/2,           A(y^2) = 1 + y + (3/8) y^2,
    N(1) = 1,   N(y) = 5/2 + (3/4) y,     N(y^2) = 47/8 + (27/8) y + (75/128) y^2.

A has the eigenvectors 1, y - 2, y^2 - 8y + 56/5 with the eigenvalues 1, 1/2, 3/8, which are different mod p. In this basis N is upper triangular with the entries 2 and 33/16 next to the diagonal, and both are not 0 mod p, as p is not 3 or 11. All diagonal entries of A and N are non-zero mod p, so A and N are invertible on V, and the group H that they
generate consists of words in them, as it is finite; so, up to non-zero factors, of words in the letters. K = A N A^-1 N^-1 is in H. It is upper triangular with ones on the diagonal, and its entries next to the diagonal are (a_0/a_1 - 1) times and (a_1/a_2 - 1) times non-zero numbers, namely N_{01}/N_{11} and N_{12}/N_{22}, where a_0/a_1 = 2 and a_1/a_2 = 4/3 are ratios of eigenvalues. So both entries, say k_1 and k_2, are non-zero. For A K A^-1 they are
2k_1 and (4/3)k_2. The vectors (k_1, k_2) and (2k_1, (4/3)k_2) are independent. So K and A K A^-1 generate the group of all upper triangular matrices with ones on the diagonal, since this group, of order p^3, is generated by any two elements that generate it modulo its commutator group. It moves the third eigenvector v = y^2 - 8y + 56/5 to its sum with any element of the span of 1 and y - 2. These sums are exactly the polynomials y^2 + by + c, and y^2 = v + 8(y - 2) + 24/5 is one of them. So the group, which is transitive on them, moves y^2 to each of them, that is, to every polynomial of degree 2 up
to a factor. And L_{n-1}(1) = C(n+1, 2) y^2 with C(n+1, 2) = -1/8.

**Conclusion.** Let g be in Q'. By section 3, g is reached from some state -L_i(S) (2 <= i <= p-1), -L_i(h_k) or -L_{i}(z(z-k)) with i >= 1. By (11), h_k = L_0^k(1), (iii) and the linearity of the L_r, each of these, and so g, is reached from a non-zero constant. By (ii) it is reached from every non-zero constant. By (i), every other element of Q' leads to a non-zero
constant, and so to g. (Q' is not empty, as -L_2(S) = -[L_1(1)]/2 is not 0 by (6). So by (i) and (ii) all non-zero constants are in Q'.) This proves (c). QED

## 5. Numbers of states

verify.py finds 28, 2236 and 571306 states for p = 3, 5 and 7, with 20, 2224 and 571290 of them in Q'. The first two are the numbers in the source. The number of all states is |Q'| + 2p + 2. A formula for |Q'| is not known to us.
