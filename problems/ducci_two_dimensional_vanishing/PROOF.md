# Proof: the sizes on which all D2-sequences vanish

The question is on p. 11 of F. Breuer, "Ducci sequences in higher dimensions", INTEGERS 7 (2007) #A24. Notation is that of STATEMENT.md: a is an n1 x n2 integer array with indices i mod n1, j mod n2, and

    D2(a)_{i,j} = |a_{i,j} + a_{i+1,j+1} - a_{i+1,j} - a_{i,j+1}|.

**Theorem 1.** All D2-sequences on n1 x n2 arrays vanish if and only if min(n1, n2) <= 2. For every n >= 3 there is an unbounded D2-sequence on 4 x n arrays, so the suggestion of the source that all D2-sequences vanish when n1 or n2 equals 4 is false.

**Theorem 2.** If n1 or n2 is a power of 2, every D2-sequence on n1 x n2 arrays vanishes or is unbounded.

**Theorem 3.** If 4 divides n1 and n2 >= 3, there is an unbounded D2-sequence on n1 x n2 arrays; the same holds with n1 and n2 exchanged.

## 0. Simple facts

(F1) After one step all entries are non-negative. A bounded D2-sequence therefore takes finitely many values and is eventually periodic.

(F2) D2 commutes with every cyclic shift of rows and of columns: if (S a)_{i,j} = a_{i-r,j-s}, then D2(S a) = S D2(a). It commutes with transposition: D2(a^T)_{j,i} = |a_{i,j} + a_{i+1,j+1} - a_{i,j+1} - a_{i+1,j}| = D2(a)_{i,j}. And D2(c a) = c D2(a) for every integer c >= 0, since |c x| = c |x|.

(F3) D2(a) mod 2 depends only on a mod 2, because |x| = x mod 2. Identify an array mod 2 with sum a_{i,j} X^i Y^j in R = F2[X, Y]/(X^{n1} - 1, Y^{n2} - 1). The coefficient of X^i Y^j in (1 + X^{-1})(1 + Y^{-1}) a is a_{i,j} + a_{i+1,j} + a_{i,j+1} + a_{i+1,j+1}. So D2 mod 2 is multiplication by L = (1 + X^{-1})(1 + Y^{-1}), and D2^m(a) mod 2 = L^m (a mod 2).

**Lemma A (lifting).** For k, l >= 1 let E(a) be the (k n1) x (l n2) array E(a)_{i,j} = a_{i mod n1, j mod n2}. Then D2(E(a)) = E(D2(a)). So if the D2-sequence of a is unbounded, so is that of E(a).

*Proof.* (i + 1) mod n1 is ((i mod n1) + 1) mod n1, and the same for columns, so the four entries in the formula for D2(E(a))_{i,j} are those for D2(a) at (i mod n1, j mod n2). By induction D2^m(E(a)) = E(D2^m(a)), and E keeps the set of entries. QED

## 1. Sides of length at most 2

**Lemma 1.** If min(n1, n2) <= 2, then D2^2(a) = 0 for every a.

*Proof.* By transposition (F2) let n2 <= 2. If n2 = 1, then j + 1 = j and D2(a)_{i,0} = |a_{i,0} + a_{i+1,0} - a_{i+1,0} - a_{i,0}| = 0. If n2 = 2, then

    D2(a)_{i,1} = |a_{i,1} + a_{i+1,0} - a_{i+1,1} - a_{i,0}| = |a_{i,0} + a_{i+1,1} - a_{i+1,0} - a_{i,1}| = D2(a)_{i,0},

so b = D2(a) has two equal columns, and D2(b)_{i,0} = |b_{i,0} + b_{i+1,1} - b_{i+1,0} - b_{i,1}| = 0, and D2(b)_{i,1} = D2(b)_{i,0}. QED

## 2. Reduction mod 2

The arguments of this section are in the source: Lemmas 2 and 3 are the two halves of its Theorem 10 (1) for arrays over F2, and the step to integers and the descent in the proof of Theorem 2 are the proof of its Theorem 15. That theorem is stated for bounded operators, and D2 is not one; here a bounded sequence takes the place of a bounded operator.

**Lemma 2.** If neither n1 nor n2 is a power of 2, the D2-sequence of the array with a single 1 (at (0, 0)) and zeros elsewhere never vanishes.

*Proof.* Let d1 > 1 be an odd divisor of n1 and d2 > 1 an odd divisor of n2. Since x^d - 1 has no repeated roots over F2 for odd d, the algebraic closure of F2 holds a root of unity zeta of order d1 and a root of unity eta of order d2. As zeta^{n1} = eta^{n2} = 1, X -> zeta, Y -> eta defines a ring homomorphism phi: R -> (algebraic closure of F2). By (F3) the reduction mod 2 of D2^m(a) is L^m, and phi(L^m) = ((1 + zeta^{-1})(1 + eta^{-1}))^m, which is not 0, because zeta != 1, eta != 1 and a field has no zero divisors. So L^m != 0: D2^m(a) has an odd entry for every m. QED

**Lemma 3.** If n1 is a power of 2, every entry of D2^{n1}(a) is even, for every a.

*Proof.* In characteristic 2, (1 + X^{-1})^{n1} = 1 + X^{-n1} = 1 + 1 = 0 in R, since n1 is a power of 2. So L^{n1} = 0, and (F3) gives the claim. QED

*Proof of Theorem 2.* By transposition let n1 be a power of 2. Suppose the D2-sequence of a is bounded and does not vanish. By (F1) it ends in a cycle z_0, ..., z_{p-1}, D2(z_t) = z_{t+1 mod p}, of arrays with non-negative entries; the cycle does not contain 0, since 0 is fixed. Let M >= 1 be the largest entry in the cycle. Each z_t equals D2^{n1}(z_s) for s = t - n1 mod p, so by Lemma 3 all entries of every z_t are even. By (F2), D2(z_t / 2) = D2(z_t) / 2, so z_0 / 2, ..., z_{p-1} / 2 is again a cycle of non-zero arrays with non-negative integer entries, now with largest entry M / 2. Repeating this gives cycles with largest entries M / 2^r for every r, which are positive integers: a contradiction. So a bounded sequence vanishes. QED

## 3. The 4 x n family

Write the cylinder Z_4 x Z for arrays with rows i mod 4 and columns j in Z, not wrapped, with finitely many non-zero entries. D2 is defined there by the same formula. Let P be the cylinder array with

- row 0: 1 at columns 0 and 2;
- row 1: 1 at columns -1 and 1;
- row 2: 1, 2, 1 at columns 0, 1, 2;
- row 3: 1, 2, 1 at columns -1, 0, 1;

and 0 elsewhere. Let (S B)_{i,j} = B_{i-2,j+2}: S moves an array down two rows and left two columns.

**Lemma 4.** On the cylinder,

    D2^4(P) = 4 S(P),

and the non-zero entries of P, D2(P), D2^2(P), D2^3(P) lie in the columns -1..2, -2..2, -2..1, -3..1 (widths 4, 5, 4, 5).

*Proof.* A finite exact computation, done by verify.py (from the recorded pattern); check_lemmas.py computes the four widths again from its own copy of P. On the cylinder D2(B) is zero outside the columns l - 1, ..., h when B is zero outside l..h, so the computation is finite. QED

For a cylinder array B (with any number r >= 1 of rows) and n >= 1 let pi_n(B) be the r x n array in which pi_n(B)_{i,c} is the sum of B_{i,j} over all j with j = c mod n. If B is zero outside the columns l, ..., l + w - 1 and n >= w, then these columns have different residues mod n, so at most one term of each sum is not 0: pi_n(B)_{i,c} = B_{i,j} if some j in l..l+w-1 has j = c mod n, and 0 otherwise. This holds for every such window, and pi_n(B) does not depend on the window.

**Lemma 5 (projection).** Let B be a cylinder array that is zero outside the columns l, ..., l + w - 1, and let n >= w + 1. Then D2(pi_n(B)) = pi_n(D2(B)).

*Proof.* D2(B) is zero outside the columns l - 1, ..., l + w - 1. These are w + 1 <= n columns with distinct residues mod n, so the entries of pi_n(D2(B)) are single entries of D2(B), too. Fix a column c of the torus.

If c = j mod n for some j in l - 1..l + w - 1, the entries of pi_n(B) in the columns c and c + 1 are those of B in the columns j and j + 1. For a column of B in l..l + w - 1 this is the definition. The other two cases are j = l - 1 and j + 1 = l + w, where B is 0; there pi_n(B) is 0 too, because another column with the same residue differs by at least n >= w + 1 and so lies outside l..l + w - 1. Hence D2(pi_n(B))_{i,c} = D2(B)_{i,j} = pi_n(D2(B))_{i,c}.

Otherwise neither c nor c + 1 is the residue of a column in l..l + w - 1 (if c + 1 = j' mod n with j' in that window, then c = j' - 1 mod n with j' - 1 in l - 1..l + w - 2). So the four entries of pi_n(B) used at column c are 0, and D2(pi_n(B))_{i,c} = 0 = pi_n(D2(B))_{i,c}. QED

**Lemma 6.** For n >= 4 let P_n = pi_n(P), a 4 x n array with non-negative entries, not all 0. Then D2^4(P_n) = 4 S(P_n), with S acting on the torus by the same formula. Hence D2^{4k}(P_n) = 4^k S^k(P_n), and the D2-sequence of P_n is unbounded.

*Proof.* For n >= 6 apply Lemma 5 four times, to P, D2(P), D2^2(P), D2^3(P), each time with the window of Lemma 4, whose width is at most 5: D2^4(P_n) = pi_n(D2^4(P)) = pi_n(4 S(P)) = 4 S(pi_n(P)). (The windows need not be those that Lemma 5 gives one after the other, since pi_n does not depend on them. By its definition as a sum pi_n commutes with S and with multiplication by 4.) For n = 4 and n = 5 the identity is a direct computation on the torus; verify.py checks it directly for every n from 4 to 120, without Lemma 5. The rest follows from (F2): D2 commutes with S and with multiplication by 4, so D2^{4k}(P_n) = 4^k S^k(P_n), whose largest entry is 4^k times that of P_n. QED

**Lemma 7.** The 4 x 3 array A with rows (1, 2, 3), (1, 6, 5), (3, 2, 1), (5, 6, 1) satisfies D2^3(A) = 2 A. Hence D2^{3k}(A) = 2^k A, and its D2-sequence is unbounded.

*Proof.* A direct computation (verify.py and check_lemmas.py). The rest is (F2). QED

## 4. The theorems

*Proof of Theorem 3.* Lemma 6 for n2 >= 4 and Lemma 7 for n2 = 3 give an unbounded D2-sequence on 4 x n2 arrays. Lemma A with k = n1 / 4 and l = 1 lifts it to n1 x n2. Exchange the roles by transposition (F2). QED

*Proof of Theorem 1.* If min(n1, n2) <= 2, every sequence vanishes by Lemma 1. Let min(n1, n2) >= 3. If neither n1 nor n2 is a power of 2, Lemma 2 gives a sequence that does not vanish. Otherwise one of them, say n1 after transposition, is a power of 2 and at least 3, so 4 divides n1, and Theorem 3 gives an unbounded sequence, which does not vanish. The 4 x n statement is Lemma 6 and Lemma 7. QED

## 5. What is checked by program

- Lemma 4, Lemma 6 for n = 4..120 and Lemma 7: exactly, in verify.py (CI). In check_lemmas.py again: the four widths of Lemma 4, Lemma 6 for n = 4..40, and Lemma 7.
- Lemma 1: on recorded arrays (verify.py) and on 2000 random arrays (check_lemmas.py), including the equal columns of D2(a).
- Lemma 5: on 3000 random cylinder arrays with r <= 5 rows and widths w <= 6, for n from w + 1 to w + 3 (check_lemmas.py; the variant n = w is caught).
- Lemma A: on 500 random arrays and extensions.
- (F3): D2 mod 2 against the product with (1 + X^{-1})(1 + Y^{-1}) on 500 random arrays.
- Lemma 2: for all 3 <= n1, n2 <= 12 with neither a power of 2, the single-1 start followed mod 2 until its state repeats, never all even.
- Lemma 3 and D2(2a) = 2 D2(a): on 600 random arrays with n1 in {1, 2, 4, 8}.
- Theorem 2: on random starts for 4 x 3, 4 x 5, 2 x 7, 8 x 3, 4 x 6, 3 x 4, every cycle reached is 0 (and on 3 x 5 non-zero cycles occur, as they may).
- Not checked by program: Lemma 2 and Lemma 3 beyond the sizes above, and the descent in the proof of Theorem 2; these are general algebraic arguments.
