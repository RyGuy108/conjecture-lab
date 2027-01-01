# Proofs: two-colour Rado numbers of x1 + a x2 − x3 = c and x1 + ... + x(m−2) + a x(m−1) − xm = c for c ≤ 0

Definitions as in STATEMENT.md. Colours are R (red) and B (blue). Throughout, d = −c ≥ 0. Every step below was
worked out in this repository on 2027-01-01 unless a source is named; a second reader on the same model checked
sections 1 to 6 line by line the same day, and a further reader on the same model checked Lemma 6.1, Remark 6.4 and
the existence question again and found Lemmas 6.5 and 6.6. The reviews by a different model are in RESULT.md. Steps 0 to 6 of
section 3 reuse one chain from source (A); it is proved again here with its ranges.

A remark used everywhere: in a colouring with no monochromatic solution, if two entries of a solution have one
colour, the remaining entry has the other. When the remaining entry is the same integer as one of the two, the
situation cannot occur in such a colouring at all, so the conclusion still holds (vacuously). Entries may repeat.

## 1. The lower bound (source (A) Theorem 2, source (B) Theorem 5, Arora–Dwivedi–Tripathi EJC Theorem 13(ii))

**Lemma 1.1.** Let a_1, ..., a_k ≥ 1 (k ≥ 1) with sum S, let d ≥ 0 and suppose that T = S − 1 + d ≥ 1, and let N = (S + 2)T. Colour
[1, T] and [(S + 1)T + 1, N] with 0 and [T + 1, (S + 1)T] with 1. No solution of a_1 x_1 + ... + a_k x_k + d = z in
[1, N] is monochromatic. So the Rado number of that equation is at least (S + 2)(S − 1 + d) + 1.

*Proof.* Note S + d = T + 1 and d ≤ T. Colour 1: all x_i ≥ T + 1 give z ≥ S(T + 1) + d = (S + 1)T + 1, outside the
colour-1 block. Colour 0 with all x_i ≤ T: T + 1 = S + d ≤ z ≤ ST + d ≤ (S + 1)T, inside the colour-1 block. Colour 0
with some x_j ≥ (S + 1)T + 1: Σ a_i x_i ≥ a_j x_j + (S − a_j) ≥ x_j + S − 1, so z ≥ (S + 1)T + 1 + S − 1 + d =
N + 1 > N. ∎

For x + a y + d = z (S = a + 1, T = a + d) this is (a + 3)(a − c) + 1, the colouring of source (A), Theorem 2; for
(1^(m−2), a) (S = a + m − 2, T = a + m − 3 − c) it is (a + m)(a + m − c − 3) + 1, the colouring of source (B),
Theorem 5 (stated there for 4 ≤ m ≤ a; the proof above needs no such condition).

## 2. The shift

**Lemma 2.1** (the shift of source (A), p. 2). Give X ∈ [0, N − 1] the colour of X + 1. Then a_1 x_1 + ... + a_k x_k +
d = z has a monochromatic solution in [1, N] iff a_1 X_1 + ... + a_k X_k + T = Z, T = S − 1 + d, has one in [0, N − 1].

*Proof.* Σ a_i (X_i + 1) + d = Z + 1 ⇔ Σ a_i X_i + (S − 1 + d) = Z. ∎

In sections 3 and 4 a colouring chi of [0, L] with no monochromatic solution of the shifted equation is fixed, and by
symmetry chi(0) = R. A *triple* (X, Y, Z) is a solution of

  (E3') X + b Y + T = Z, with X, Y, Z ∈ [0, L].

Note Z > X and Z > Y, since T ≥ 1.

## 3. Theorem 1 (source (A), Conjecture 1)

**Theorem 1.** Let a ≥ 1 and c ≤ 0 with ν2(a) ≤ ν2(c). Then Rad_2(1, a, −1; c) = (a + 3)(a − c) + 1.

With b = a, T = a + d = a − c and L = (b + 3)T, Lemmas 1.1 and 2.1 reduce Theorem 1 to: *every 2-colouring of [0, L]
has a monochromatic triple of (E3') when b' := b/gcd(b, T) is odd.* Indeed ν2(b) ≤ ν2(d) ⇔ ν2(b) ≤ ν2(T) (T = b + d;
for d = 0, T = b) ⇔ b' odd. Note T ≥ b ≥ 1. Suppose chi has no monochromatic triple.

**Step 0.** (0, 0, T) is a triple with 0 red twice: T is blue.

**Step 1** (the chain in the proof of source (A), Theorem 3, with p in place of their n). *If 1 is red, then for every
red p with p + b ≤ T, p + b is red.* (1, 0, 1 + T) and (p, 0, p + T): 1 + T and p + T are blue. With
Z := p + b + (b + 2)T, (p + T, 1 + T, Z) is a triple ((p + T) + b(1 + T) + T = Z), so Z is red. (Z − T, 0, Z) is a
triple, so Z − T = p + b + (b + 1)T is blue. (p + b, T, Z − T) is a triple ((p + b) + bT + T = Z − T) with T and Z − T
blue, so p + b is red. The largest entry is Z ≤ T + (b + 2)T = L.

**Step 2.** Let n be the least blue element ≥ 1 (n ≤ T by Step 0). If n ≥ 2, then 1 is red, [0, n − 1] is red, and
 (i) n ≤ b − 1: otherwise [0, b − 1] is red and Step 1, applied to p, p + b, ... (each step from an element ≤ T − b),
  makes every element of [0, T] red, against Step 0;
 (ii) t := T mod b satisfies t ≥ n: otherwise t is red and Step 1 walks t, t + b, ..., T, so T is red;
 hence, writing T = qb + t with q ≥ 1 (T ≥ b), T ≥ b + t ≥ b + n ≥ 2n + 1.
If n = 1: T ≥ b ≥ 1. (For b = 1, n ≥ 2 would give n ≥ b, so n = 1.)

**Step 3 (monotone classes).** Put H := L − T − b(n − 1) = (b + 2)T − bn + b. The element n − 1 is red (it is 0 or in
[1, n − 1]).
 (a) If w is red and b ≤ w ≤ H, then w − b is red: z = w + b(n − 1) + T ≤ L; (w, n − 1, z) makes z blue, and
  (w − b, n, z) is a triple ((w − b) + bn + T = z) with n and z blue.
 (b) If w is blue and w + b ≤ H, then w + b is blue: z = w + bn + T ≤ L; (w, n, z) makes z red, and (w + b, n − 1, z)
  is a triple with n − 1 and z red.
So for each residue class C mod b, the elements of C in [0, H] are red up to some point and blue after it.

**Step 4 (dichotomy).** Put H3 := H − bn − T = (b + 1)T − 2bn + b. Every class C is of one of the types
 (R) every element of C in [0, H3] is red; (B) every element of C in [0, H] is blue
(exactly one if H3 ≥ b − 1, since then C meets [0, H3]; Step 5 shows that this holds). *Proof.* Suppose (R) fails, and let x' be the least blue
element of C; it lies in [0, H3]. If x' < b, x' is the least element of C and (B) follows from Step 3(b). Otherwise
x := x' − b ≥ 0 is red (minimality of x'). (x, 0, x + T) makes x + T blue; (x', n, x' + bn + T) makes x' + bn + T red.
Both lie in the class C + T, and x + T < x' + bn + T ≤ H3 + bn + T = H: a blue element below a red one of one class in
[0, H], against Step 3.

**Step 5 (alternation).** *Condition (G):* b − 1 + T ≤ H3, i.e. bT ≥ 2bn − 1. It holds: for n ≥ 2, T ≥ 2n + 1 gives
bT ≥ 2bn + b; for n = 1 and b ≥ 2, T ≥ b ≥ 2 gives bT ≥ 2b; for b = 1, T ≥ 1. Let r_C ∈ [0, b − 1] be the least
element of C.
 If C is (R): r_C is red (r_C ≤ H3); (r_C, 0, r_C + T) makes r_C + T blue, and r_C + T ≤ H3, so C + T is not (R):
  it is (B).
 If C is (B): r_C is blue; (r_C, n, r_C + bn + T) makes r_C + bn + T red, and r_C + bn + T ≤ H3 + bn ≤ H, so C + T is
  not (B): it is (R).

**Step 6 (odd cycle).** Let C_k be the class of kT mod b, so C_(k+1) = C_k + T. C_0 contains 0, which is red and in
[0, H], so C_0 is (R), and by Step 5 C_k is (R) exactly for even k. Since b'T = b · (T/gcd(b, T)) ≡ 0 (mod b),
C_(b') = C_0; with b' odd, C_0 is (B): a contradiction. ∎

Only Step 6 uses that b' is odd. When b' is even the types do alternate, and a colouring of the kind used in
source (A)'s Theorem 1 has no monochromatic solution at all: chi(x) = ⌊(x − 1)/2^β⌋ mod 2 on [1, ∞), 2^β ‖ c, where c ≠ 0 because b' is even (in the shifted form,
Z ≡ X + 2^β (mod 2^(β + 1)) for every triple, because 2^(β + 1) | b and T ≡ 2^β). So Theorem 1 with source (A)'s
Theorem 1 gives Rad_2(1, a, −1; c) for every a ≥ 1, c ≤ 0.

## 4. Theorem 2: x + y + B w + d = z

**Theorem 2.** Let B ≥ 1 and d ≥ 0, not both odd. The Rado number of x + y + B w + d = z is (B + 4)(B + 1 + d) + 1.
(If B and d are both odd it does not exist: under the parity colouring, odd x, y, w give
z ≡ 1 + 1 + 1 + 1 ≡ 0 and even x, y, w give z ≡ 1 (mod 2), so no solution has one parity.)

The lower bound is Lemma 1.1 with S = B + 2. For the upper bound shift (Lemma 2.1): a solution becomes
(E4') X + Y + B W + T = Z with T = B + 1 + d, on [0, L], L = (B + 4)T. Put b := B + 1, so T = b + d ≥ b and
L = (b + 3)T. Setting Y = W turns (E4') into (E3'): a monochromatic triple (X, W, Z) of (E3') is a monochromatic
solution (X, W, W, Z) of (E4'). Let g = gcd(b, T), b' = b/g, t' = T/g. Suppose chi colours [0, L] with no
monochromatic solution of (E4'), chi(0) = R; then it has no monochromatic triple of (E3') either.

*Case b' odd.* Section 3 gives a contradiction.

*Case b' even.* Then t' is odd. If g were odd, T = g t' would be odd and b = g b' even, so B = b − 1 and d = T − b
would both be odd: excluded. So g is even, and 4 | b (b = g b' with both factors even), so b ≥ 4. Steps 0 to 5 of
section 3 use only triples of (E3'), T ≥ b and chi(0) = R, never the parity of b'; so they hold, with n, H, H3 as
there, condition (G), the types (R) and (B) of Step 4 and the alternation of Step 5.

**Step 7a (periodic form).** For v ∈ [0, H3], chi(v) = f(v mod b), where f(r) is R when the class of r is (R) and B
when it is (B) (the class meets [0, H3] by (G); type (B) is blue on [0, H] ⊇ [0, H3]). By Step 5, f(r + T) ≠ f(r)
for every r ∈ Z_b, hence also f(r − T) ≠ f(r). Write g = uT + vb with integers u, v (Bezout); dividing by g,
1 = u t' + v b', and b' is even, so u t' and u are odd. So f(r + g) = f(r + uT) is f(r) flipped |u| times, i.e.
f(r + g) ≠ f(r), and f(r + 2g) = f(r). As 2g | b (b' even), chi(v) = h(v mod 2g) on [0, H3] for a map
h: Z_(2g) → {R, B} with h(r + g) ≠ h(r) and h(0) = chi(0) = R.

**Step 7b (a shifted Schur triple).** Let Q = {r ∈ Z_(2g) : h(r) = R}. Then 0 ∈ Q, g ∉ Q, and Q and Q + g partition
Z_(2g), so |Q| = g. If x + y ∈ Q for all x, y ∈ Q, then Q (finite, non-empty, closed under +) is a subgroup of order
g, i.e. the even residues, which contain g since g is even: a contradiction. So there are x, y ∈ [0, 2g − 1] with
h(x) = h(y) = R and h(x + y) = B, hence h(x + y + g) = R. Let Z := x + y + T. Since T = g t' with t' odd,
T ≡ g (mod 2g), so Z ≡ x + y + g (mod 2g). *Range:* Z ≤ 4g − 2 + T, and 4g − 2 + T ≤ H3 ⇔ 4g − 2 ≤ b(T − 2n + 1).
As b' ≥ 2, 2g ≤ b. If n ≥ 2, T ≥ 2n + 1 gives b(T − 2n + 1) ≥ 2b ≥ 4g. If n = 1, b(T − 1) ≥ b(b − 1) ≥ 3b ≥ 6g
(b ≥ 4). Also x, y ≤ 2g − 1 ≤ H3. So x, y and Z lie in [0, H3] and are red, and (x, y, 0, Z) is a red solution of
(E4') (W = 0, chi(0) = R): a contradiction. ∎

The extra variable is used only in Step 7b (x + y + T = z with W = 0). For (E3') alone the periodic colourings of
section 3 survive this point: there Q is not closed under +, but (E3') has no solution that sees it.

## 5. Corollaries for c ≤ 0

**Corollary 5.1** (source (B), Conjecture 1, for every m ≥ 4, a ≥ 1). For m ≥ 4, a ≥ 1 and c ≤ 0, R(a, c; m) exists
iff c(a + m) is even, and then R(a, c; m) = (a + m)(a + m − c − 3) + 1.

*Proof.* Put x_1 = x, x_2 = y, x_3 = ... = x_(m−1) = w, x_m = z: a monochromatic solution of x + y + Bw + d = z with
B = (m − 4) + a ≥ 1, d = −c, is one of the m-variable equation (m ≥ 4 makes x_1 and x_2 two different variables of
coefficient 1). B and d are both odd iff a + m and c are both odd. If c(a + m) is even, Theorem 2 gives
R(a, c; m) ≤ (B + 4)(B + 1 + d) + 1 = (a + m)(a + m − 3 − c) + 1, and Lemma 1.1 (S = a + m − 2) gives equality. If
c(a + m) is odd, the parity colouring avoids every solution (odd entries: Σ ≡ S ≡ 1, minus an odd x_m gives an even
number ≠ c; even entries give an even number): source (B), Theorem 1. ∎

For 4 ≤ m ≤ a this is source (B)'s Conjecture 1 in every case. The cases a ≡ m (mod 2), and a + m odd with
ν2(a + m − 3) ≤ ν2(c), also follow from Theorem 1 alone (set x_2 = ... = x_(m−1)); the cases a + m odd, c even and
ν2(c) < ν2(a + m − 3) (e.g. (a, m, c) = (7, 4, −2), (6, 5, −2), (3, 4, −2)) need Step 7. Source (B), p. 3, says that
limited data "indicate that our results do not extend to the cases m > a"; the formula of the conjecture does hold
for a < m (Corollary 5.1; in CI for example (a, m, c) = (4, 7, −2)), so that remark probably concerns the upper-bound
proofs of their Theorems 2, 3 and 6, which use m ≤ a, or their results for c > 0.

**Corollary 5.2** (sets with a coefficient 1). Let a_1, ..., a_k ≥ 1 with sum S, d ≥ 0.
 (i) If some a_i = 1 (k ≥ 2) and ν2(S − 1) ≤ ν2(d), the Rado number of Σ a_i x_i + d = x_0 is (S + 2)(S − 1 + d) + 1.
 (ii) If at least two a_i equal 1, k ≥ 3, and S or d is even, it is (S + 2)(S − 1 + d) + 1.
*Proof.* Lower bound: Lemma 1.1. Upper bound: (i) give the coefficient-1 variable the value x and all others the
value y: x + (S − 1)y + d = z, Theorem 1 with b = S − 1; (ii) two coefficient-1 variables x and y, all others w:
x + y + (S − 2)w + d = z, Theorem 2 with B = S − 2 ≥ 1 (B and d both odd iff S and d both odd). ∎

This fills, for c ≤ 0 and these sets, the row "c < S − 1, no restriction" of Arora, Dwivedi and Tripathi's Table 1,
where only the lower bound (their EJC Theorem 13(ii); arXiv v1 Theorem 11(ii)) is given. A computation for (1, 2, 2) with d = 2,
where (i) does not apply, gave the value 43 of the formula too (not in this folder's CI), so (i) is not sharp in its
2-adic condition; sets such as {1, 2, 2} with d ≡ 2 (mod 4) are covered by neither part.

## 6. Positive c: the existence question of source (B), p. 8

**Lemma 6.1** (scaling; the statement is the case of two colours and positive coefficients of Arora–Dwivedi–Tripathi, arXiv v1, Theorem 10,
whose printed proof argues differently; the proof here is a direct substitution). Let a_1, ..., a_k ≥ 1 with sum S, σ = S − 1, c_0 an integer,
λ ≥ 1. If every 2-colouring of [1, M] has a monochromatic solution of Σ a_i x_i − x_0 = c_0 + σ, then every 2-colouring
of [1, λ(M − 1) + 1] has one of Σ a_i x_i − x_0 = λ c_0 + σ.
*Proof.* Map u ∈ [1, M] to φ(u) = λ(u − 1) + 1 ∈ [1, λ(M − 1) + 1] and colour u with the colour of φ(u). Then
Σ a_i φ(u_i) − φ(u_0) = λ(Σ a_i u_i − u_0) − λσ + σ, which is λ c_0 + σ when Σ a_i u_i − u_0 = c_0 + σ. A monochromatic
solution u gives the monochromatic solution φ(u). ∎

**Lemma 6.2** (base c = S + 1). Let B ≥ 1. Every 2-colouring of [1, B + 3] has a monochromatic solution of
x + y + B w − z = B + 3.
*Proof.* Let chi(1) = R. (2, 2, 1, 1) is a solution (2 + 2 + B − 1), so 2 is blue; (1, 3, 1, 1): 3 is blue;
(2, 2, 2, B + 1): B + 1 is red; (3, 3, 2, B + 3): B + 3 is red; (1, B + 3, 1, B + 1) is then red. Every entry is in
[1, B + 3]. (When B + 1 ∈ {2, 3}, the tuple (2, 2, 2, B + 1) is itself blue, since 2 and 3 are blue: a monochromatic
solution at that step.) ∎

**Corollary 6.3.** Let m ≥ 4, a ≥ 1, a + m odd, and c > a + m − 3 even. Then R(a, c; m) exists, and
R(a, c; m) ≤ (c − a − m + 3)(a + m − 2)/2 + 1. Together with the parity colouring (c(a + m) odd) and Corollary 6.7
(a + m even), R(a, c; m) exists for c > a + m − 3 iff c(a + m) is even, for every m ≥ 4 and a ≥ 1.
*Proof.* Set x_3 = ... = x_(m−1) = w as in Corollary 5.1: B = a + m − 4, S = B + 2 = a + m − 2. Lemma 6.2 is the case
c_0 = 2, M = S + 1 of Lemma 6.1; c − (a + m − 3) = c − σ is even and positive, so c = 2λ + σ with λ ≥ 1, and
R(a, c; m) ≤ λS + 1. ∎

At c = a + m − 3 = σ, x_i = 1 for all i is a solution, so R(a, c; m) = 1 (source (B), Theorem 7, treats
c = k(a + m − 3) for 4 ≤ m ≤ a and 1 < k ≤ a + m − 2, so not this value).

**Remark 6.4** (base c = S − 3; found by the second reader on the same model on 2027-01-01, checked here line by
line and by program, and checked again line by line by a further reader on the same model the same day). Let
B ≥ 1. Every 2-colouring of [1, 2B + 9] has a monochromatic solution of x + y + B w − z = B − 1, i.e.
z = x + y + B(w − 1) + 1.
*Proof.* Let chi(1) = R. (1, 1, 1, 3) makes 3 blue. If 2 is red: (1, 2, 1, 4) makes 4 blue; (3, 3, 3, 2B + 7) makes
2B + 7 red; (4, 4, 3, 2B + 9) makes 2B + 9 red; then (2B + 7, 1, 1, 2B + 9) is red. If 2 is blue: (2, 2, 2, B + 5)
makes B + 5 red; (3, 3, 2, B + 7) makes B + 7 red; then (1, B + 5, 1, B + 7) is red. Every entry is ≤ 2B + 9, and the
forced colours never clash (B + 5 ≥ 6, 2B + 7 ≥ 9). ∎
With Lemma 6.1 (c_0 = −2, M = 2S + 5): R(a, σ − 2λ; m) ≤ λ(2S + 4) + 1 for every λ ≥ 1, which covers every even
c ≤ a + m − 5 when a + m is odd. Lemma 6.2 and Remark 6.4 hold for every B ≥ 1, of either parity; so with
Lemma 6.1 (c_0 = ±2) they give a Rado number for every c ≠ σ with c ≡ σ (mod 2), whatever the parity of a + m.
When a + m is even, σ is odd, so this is every odd c; the even c need the two bases below. The second and further readers'
exhaustive searches gave R(a, S − 3; m) = 2S + 5 exactly for 35 pairs (m, a) with 4 ≤ m ≤ 8, S ≤ 11 (not in this
folder's CI); verify.py has it for the five pairs with a < m in its box ((a, m) = (3, 4), (2, 5), (4, 5), (1, 6),
(3, 6)).

**Lemma 6.5** (base c = B + 2 = σ + 1, B even; found by the further reader on the same model on 2027-01-01, checked here
line by line and by program). Let B ≥ 2 be even. Every 2-colouring of [1, 2B + 1] has a monochromatic solution of
x + y + B w − z = B + 2, i.e. z = x + y + B(w − 1) − 2.
*Proof.* Let chi(1) = R. (2, 1, 1, 1) is a solution (2 + 1 + 0 − 2 = 1), so 2 is blue; (2, 2, 2, B + 2) makes B + 2
red; (B + 2, 1, 1, B + 1) makes B + 1 blue. Now for k = 1, 2, ..., B/2: if 2k − 1 is red, then (2k, 1, 1, 2k − 1)
makes 2k blue, (2, 2k, 2, 2k + B) makes 2k + B red, (2k + B + 1, 1, 1, 2k + B) makes 2k + B + 1 blue, and
(2, 2k + 1, 2, 2k + B + 1) makes 2k + 1 red. Each tuple is a solution: 2k + 1 + 0 − 2 = 2k − 1,
2 + 2k + B − 2 = 2k + B, (2k + B + 1) + 1 + 0 − 2 = 2k + B, 2 + (2k + 1) + B − 2 = 2k + B + 1. Starting from 1 red,
the step k = B/2 makes B + 1 red, against the start: a contradiction (if a forced colour clashes earlier, that
tuple is already monochromatic). The largest entry is 2k + B + 1 ≤ 2B + 1. ∎

**Lemma 6.6** (base c = B = σ − 1, B even; same finder and checks). Let B ≥ 2 be even. Every 2-colouring of
[1, 2B + 5] has a monochromatic solution of x + y + B w − z = B, i.e. z = x + y + B(w − 1).
*Proof.* Let chi(1) = R. (1, 1, 1, 2) makes 2 blue; (2, 2, 2, B + 4) makes B + 4 red; (B + 3, 1, 1, B + 4) makes
B + 3 blue. For k = 1, 2, ..., B/2 + 1: if 2k − 1 is red, then (2k − 1, 1, 1, 2k) makes 2k blue,
(2, 2k, 2, 2k + B + 2) makes 2k + B + 2 red, (2k + B + 2, 1, 1, 2k + B + 3) makes 2k + B + 3 blue, and
(2, 2k + 1, 2, 2k + B + 3) makes 2k + 1 red (each a solution, as z = x + y + B(w − 1) shows at once). Starting from
1 red, the step k = B/2 + 1 makes B + 3 red, against the start: a contradiction. The largest entry is
2k + B + 3 ≤ 2B + 5. ∎

Both chains step through the odd numbers 1, 3, 5, ... and end on B + 1 or B + 3, so they need B even; for odd B they
never reach a contradiction (check_lemmas.py replays both for every B ≤ 400: each even B ends in the contradiction at
the last step, each odd B breaks off). There is a reason: for odd B, a + m is odd and the bases c = a + m − 2 and c = a + m − 4 are odd,
so the parity colouring has no monochromatic solution.

**Corollary 6.7** (a + m even, every c). Let m ≥ 4 and a ≥ 1 with a + m even, B = a + m − 4 (even, ≥ 2) and
σ = a + m − 3. Then R(a, c; m) exists for every integer c: R(a, σ; m) = 1, and for λ ≥ 1
R(a, σ + λ; m) ≤ 2Bλ + 1 and R(a, σ − λ; m) ≤ (2B + 4)λ + 1.
*Proof.* Set x_3 = ... = x_(m−1) = w as in Corollary 5.1, so a monochromatic solution of the four-variable equation
is one of the original. Lemma 6.5 is the case c_0 = 1, M = 2B + 1 of Lemma 6.1 (applied to the original equation,
sum of coefficients S = a + m − 2, σ = S − 1), and Lemma 6.6 the case c_0 = −1, M = 2B + 5. ∎

For 4 ≤ m ≤ a, existence for a + m even is source (B), Theorem 2 (p. 4, with the upper bounds (2a + m − 3)
(a + m − c − 3) + 1 for c < a + m − 3 and (2a + m − 5)(c − a − m + 3) + 1 for c > a + m − 3), recorded in its
Theorem 4(ii) (p. 8: "These results are due to Theorem 1, Theorem 2 and Theorem 3"). Both are stated only for
4 ≤ m ≤ a (p. 3: "We assume 4 ≤ m ≤ a throughout this paper"), and the proof of Theorem 2 uses m ≤ a (p. 5:
"Since m ≤ a and a, m are both even ..."), so they are not used here for a < m; Corollary 6.7 needs no such
condition. (The further reader noticed that an earlier version of this folder cited Theorem 4(ii) for every m.)

**Theorem 6.8** (the existence question of source (B), p. 8). For every m ≥ 4, a ≥ 1 and every integer c,
R(a, c; m) exists iff c(a + m) is even.
*Proof.* If c(a + m) is odd, the parity colouring avoids every solution (Corollary 5.1; source (B), Theorem 1). If
a + m is even: Corollary 6.7. If a + m is odd and c is even: c = σ gives R = 1, c > σ is Corollary 6.3, and c < σ
means c ≤ σ − 2 = a + m − 5, which is Remark 6.4 with Lemma 6.1. ∎

So the "desirable result" of source (B), p. 8, holds, for every m ≥ 4 and a ≥ 1, with no citation: the only result
of source (B) used in this section is its parity colouring (Theorem 1), and section 5 uses the colouring of its Theorem 5; both are proved again here. For c ≤ 0 this gives a second
existence proof beside Corollary 5.1. All four bases use only x_1 and x_2 with coefficient 1 and one more variable,
so the same argument gives, for any positive coefficients a_1, ..., a_k (k ≥ 3, at least two equal to 1) with sum S,
that the Rado number of Σ a_i x_i − x_0 = c exists iff S and c are not both odd (a remark of the further reader; not
used for any claim and not checked by program beyond the m-variable equation).

## 7. Remarks on the sources (side findings, found in this repository on 2027-01-01)

1. Source (A), Theorem 1, gives for odd a the upper bound (2a + 1)(a − c) + 1. At a = 1 it is 3(1 − c) + 1, below the
 Theorem 2 lower bound 4(1 − c) + 1 (at c = 0 it would give the Schur number S(2) ≤ 4, but S(2) = 5): the colouring of
 Lemma 1.1 restricted to [1, 3(1 − c) + 1] avoids x + y − z = c. As read, the printed induction over k ∈ [1, a]
 never reaches the step k = 2 that it needs when a = 1. Nothing above uses that bound.
2. Arora, Dwivedi and Tripathi, arXiv v1, p. 6: "Rad_2(a_1, ..., a_(m−1), −1; c) exists if and only if either c is even
 or S is even". This fails for sets that are not 2-distributable: for x + 4y − z = −2 (x + 4y + 2 = z, S = 5, c even)
 the colouring ⌊(n − 1)/2⌋ mod 2 of [1, ∞) has no monochromatic solution (in shifted form Z ≡ X + 2 (mod 4)); this is
 the case a = 4, c = −2 of source (A)'s own Theorem 1. The wording of the EJC version was not compared.
3. Arora, Dwivedi and Tripathi, EJC Theorem 13(iii) (exact values for 2-distributable sets when cS is even and
 c < S − 1): its printed proof starts from the base case c = S − 2, "both c and S are even", so the cases with S odd
 are not covered by the printed argument (a remark, not checked further here). Corollary 5.2 gives those cases with
 c ≤ 0 for the sets it covers.
4. #A108, Theorem 3(ii) (p. 3), quotes source (B)'s exact result as "[5, Theorem 5]" with the condition
 c < −(a' + 3)(a − 2); in source (B) it is Theorem 6 (p. 9), with c < −(a − 2)(a + m − 3) and 4 ≤ m ≤ a.

## 8. What is checked by program

check_lemmas.py (from the definitions, no solver): Lemma 2.1 on every colouring of [1, n] for small n; Lemma 1.1 for
22 coefficient vectors and d ≤ 5; Steps 0, 1, 3, 4 and 5 on 562 colourings of [0, L] with no monochromatic triple
(L < (b + 3)T with the range conditions, and L = (b + 3)T for b' even, where Step 2, (G), 7a and 7b are checked too),
b ≤ 12; Step 6 by complete search (b ≤ 6, T ≤ b + 6); the group lemma of Step 7b for g ≤ 10 and the antiperiod
statement of Step 7a for b ≤ 12 exhaustively; the range inequalities of Steps 5 and 7b for b < 300; Lemmas 6.1 and 6.2
and Remark 6.4 on small cases; Lemmas 6.5 and 6.6 by replaying both chains for every even B ≤ 400 (and seeing them
break off for every odd B ≤ 400), by complete search for B ≤ 8 and, scaled, for B ≤ 4, λ ≤ 2; the remarks 7.1 and
7.2. Nineteen wrong variants (a shifted constant, moved blocks, ranges one step too long, the shift 2T, the
antiperiod g/2, g odd, b' even in Step 6, bounds one less, the even-B chains for odd B or with the constant one
larger) are each noticed. verify.py checks both formulas exactly on the boxes of STATEMENT.md, and for c > 0 and
a < m (4 ≤ m ≤ 6, 1 ≤ c ≤ 6) the exact value in each of the 51 cases with c(a + m) even, each within the bounds of
Corollaries 6.3 and 6.7 and Remark 6.4, and the parity colouring of [1, 400] in the cases with c(a + m) odd. The statements for all parameters are
checked by no program; Step 1's chain is also the one in source (A)'s proof of Theorem 3.
