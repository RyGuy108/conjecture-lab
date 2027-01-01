# Proof: R^e_0(a,b) = a(a+b)(a+b-1) + b for every 2 <= a <= b with a + b even

Written proof, not formalised; its reviews are in RESULT.md. The lemmas and the case tree are tested on
small cases by check_lemmas.py (section 8); the value itself is checked for a + b <= 26 by verify.py.

**Who found what.** The lower-bound colouring (section 2) and cases A, B and C (sections 4
and 5) were found in this repository on 31 Dec 2026, and case D (section 6, the region 3 <= c <= a) on 1 Jan 2027. Fact D0 is
Claim 2.1 of Guo and Sun, and the chain of case II.1 is the case delta = 1, a | b(b-1) of their Section 2 (S. Guo,
Z.-W. Sun, "Determination of the two-color Rado number for a_1x_1 + ... + a_mx_m = x_0", J. Combin. Theory Ser. A
115 (2008) 345-353, arXiv:math/0601409); both are proved again below, with the ranges rechecked for the smaller N
here. Several steps of case II.2 and II.3 are steps of their Section 4 (listed in section 7). The case a = 1 is Hopkins's Theorem 4. A second reader on the same model checked the whole argument
(1 Jan 2027, no gap); that is not a review in the sense of METHOD.md section 7. The three slips the second reader found in the
working notes are corrected here (section 4: ">=" in place of ">"; section 3: the case split needs no
"a' <= b'"; section 1: Hopkins's value for a = b = 1).

## 1. Definitions and statement

(B. Hopkins, "Introducing shift-constrained Rado numbers", INTEGERS 21A (2021) A16, pp. 2-4.) A colouring of
[1, n] is a map chi: [1, n] -> {0, 1}. It lies in the *even shift* if every maximal run of 0s that is followed by a 1
inside [1, n] has even length. A *triple* (x, y, z) is a solution of a x + b y = z with x, y, z in [1, n]; entries may
repeat. For 1 <= a <= b, R^e_0(a, b) is the least n such that every even-shift colouring of [1, n] with chi(1) = 0
has a monochromatic triple. Restricting a colouring to [1, n'] (n' < n) keeps it in the even shift and keeps it free of
monochromatic triples, so R^e_0(a, b) = N exactly when some valid colouring of [1, N-1] exists and none of [1, N].

Throughout, 2 <= a <= b, a + b is even, s := a + b, N := a s (s-1) + b, g := gcd(a, b), a = g a', b = g b'.
Colour 0 is called Z, colour 1 is called O. **Basic rule:** if two entries of a triple have one colour, the third has
the other; for a triple (x, x, z) this says chi(z) != chi(x).

**Theorem.** R^e_0(a, b) = N. More strongly: no colouring of [1, N] (even shift or not) whose first 1 is at an odd
position c with 3 <= c <= s-1 is free of monochromatic triples.

(For a = 1 the formula gives b^2 + 2b, the value of Hopkins's Theorem 4 for odd b >= 3. At a = b = 1 Hopkins's
Theorem 4 lists R^e_0(1, 1) = 1; from the definitions it is 2: [1, 1] has no triple at all, and at n = 2 the
triple (1, 1, 2) forces chi(2) = 1, which leaves a run of one 0 before the first 1. The formula gives 3 there, one
reason why the theorem is stated for a >= 2 only.)

## 2. Lower bound

Colour [1, s-2] with 0, [s-1, s(s-1)-1] with 1 and [s(s-1), N-1] with 0. Then chi(1) = 0, the first run of 0s has
even length s-2 and the only other run of 0s is terminal, so the colouring lies in the even shift.

- If x, y <= s-2 (colour 0), then s <= a x + b y <= s(s-2) <= s(s-1) - 1, so z has colour 1.
- If x, y are both coloured 1, then x, y >= s-1 and z >= s(s-1), so z has colour 0 or lies outside [1, N-1].
- If x, y are both coloured 0 and one of them is >= s(s-1), then a x + b y >= min(a s(s-1) + b, a + b s(s-1)) = N,
  as (b - a)(s(s-1) - 1) >= 0; so there is no such triple.

So no triple is monochromatic, and R^e_0(a, b) >= N. (The last step needs b >= a; for a > b the colouring fails,
check_lemmas.py, section 1.)

## 3. Upper bound: set-up and the F-step

Let chi be a colouring of [1, N] with chi(1) = 0 and no monochromatic triple. The triple (1, 1, s) gives s in O, so
O is not empty; let c be its least element. If chi is in the even shift, [1, c-1] is a run of 0s followed by a 1, so
c - 1 is even: c is odd and c >= 3, and as s is even and s in O, c <= s-1. **From here on only [1, c-1] in Z, c in O
and 3 <= c <= s-1 are used**; this is why the stronger form of the theorem holds. Three cases cover every c:
**A:** c > b'; **B/C:** a < c <= b'; **D:** c <= a.

**F-step.** If p in O, p <= s-1 and a p, a p + 1 are both in O, then s p is in Z by (p, p, s p), a s p + b is in O by
(s p, 1, a s p + b), and a s p + b = a (a p) + b (a p + 1) is in Z: a contradiction. All entries are at most
a s p + b <= a s (s-1) + b = N.

## 4. Case A: c > b'

- **L1.** If a' <= c-1, u in O and a u + b c <= N, then u + b' in O. [z = a u + b c is in Z by (u, c, z);
  c - a' in [1, c-1] is in Z, and a (u + b') + b (c - a') = z, as a b' = a' b; so u + b' is in O.]
- **L2.** If b' <= c-1, v in O and a c + b v <= N, then v + a' in O. [z = a c + b v is in Z; c - b' is in Z and
  a (c - b') + b (v + a') = z.]

Here c > b' >= a' (the latter as a <= b), so both apply. Since c >= b' + 1 and a - 1 >= a' - 1,
(a-1) c >= (a'-1)(b'+1) >= (a'-1)(b'-1), the conductor of the numerical semigroup <a', b'>.
So (a-1) c and (a-1) c + 1 lie in <a', b'>, and walking from c by steps a' (L2) and b' (L1) reaches a c and
a c + 1, both in O. Every element walked is at most a c + 1, and a (a c + 1) + b c <= a s c + b,
a c + b (a c + 1) <= a s c + b, so L1 and L2 apply at every step. The F-step with p = c (c <= s-1) gives the
contradiction.

## 5. Cases B and C: a < c <= b'

Here a < c, so a is in Z.

- **GS.** If w in O and a s + b w <= N, then w + a in O. [(s, w, a s + b w) gives a s + b w in Z, and
  a·a + b (w + a) = a s + b w with a in Z.] The range holds for w <= a(s-1) + 1, as s <= a(s-1).
- **T.** If x, y in [1, c-1], then a x + b y is in O.

All elements used below are at most a(s-1) + 1, so GS, L1 and L2' below apply to them. For GS this is shown above. For L1,
with u <= a(s-1) + 1 and c <= b': a u + b c <= a^2 (s-1) + a + b b' <= N, because N = a^2 (s-1) + a b (s-1) + b, a <= b and
b' <= b <= a(s-1). For L2' (case C, where u <= b' + c - 1 <= 2b' - 1 <= b - 1) with v <= a(s-1) + 1:
a u + b v <= a(b-1) + a b (s-1) + b <= N, because b - 1 <= a(s-1).

**Case B (g = 1).** a <= c-1, so L1 (with b' = b) gives: u in O => u + b in O. From s in O by steps a (GS) and b (L1),
O contains every integer a X + b Y with X, Y >= 1 up to a(s-1) + 1, hence every integer in (a b, a(s-1) + 1], since for
gcd(a, b) = 1 every n > a b is a X + b Y with X, Y >= 1. If c is
not congruent to b mod a, the a-1 consecutive integers [b+1, b+a-1] (which miss only the class of b) contain
p = c + k a with k >= 1; p is in O by GS, p <= s-1, and a p, a p + 1 > a b are in O: F-step. If c = b mod a, then
b = c + k a (k >= 0) is in O by GS, a b = b + (a-1) b is in O by L1, and a b + 1 > a b is in O: F-step with p = b.

**Case C (g >= 2).** [b'+1, b'+c-1] holds c - 1 >= a consecutive integers, so it contains u = c + k a with k >= 1;
u is in O by GS, and x := u - b' in [1, c-1] is in Z.
- **L2'.** v in O => v + a' in O [z = a u + b v is in Z by (u, v, z), and a (u - b') + b (v + a') = z]; L1 (a' < c)
  gives steps b'.

So O contains c + <a', b'>. Put p = c + b' (in O by L1); p <= 2 b' <= b <= s-1, and
a p - c = (a-1) c + a b' >= (a'-1)(b'-1), so a p and a p + 1 are in O: F-step.

## 6. Case D: 3 <= c <= a (this needs a >= 3, and b >= a)

**Fact D0 (Guo and Sun, Claim 2.1).** chi(a) = chi(b). [(a, a, a s) and (b, b, b s) give chi(a s) != chi(a) and
chi(b s) != chi(b). If chi(a) != chi(b), then chi(a s) = chi(b) and chi(b s) = chi(a); with E = a b + a b s, the
triple (b, a s, E) gives chi(E) != chi(b) and the triple (b s, a, E) gives chi(E) != chi(a): impossible with two
colours. E <= N, as a b <= a s (a-1) + b.]

### Case I: a, b in Z (only a in Z is used)

GS holds as in section 5 (a in Z).
- **(Ia)** Suppose some t in O with t <= (a-1) s has t + b in Z. For y in Z with a(t+b) + b y <= N, z = a(t+b) + b y
  is in O by (t+b, y, z), and a t + b (y + a) = z with t in O, so y + a is in Z. Walk y = a, 2a, ..., (s-1)a: a s is
  in Z. The largest z used is a((a-1)s + b) + b (s-1) a = a s (s-1) <= N. But (a, a, a s) with a in Z puts a s in O.
- **(Ib)** Otherwise every t in O with t <= (a-1) s has t + b in O. Then s, s + b, ..., s + (c-1) b are in O (each
  step starts at an element <= s + (c-2) b <= s + (a-2) s = (a-1) s). Then c-1 GS steps give
  s + (c-1) b + (c-1) a = s c in O; the largest GS range is a s + b (s c - a) <= a s + a b s - a b < N, as
  N - (a s + a b s - a b) = a s (a-2) + a b + b > 0 (using c <= a). But (c, c, s c) puts s c in Z.

### Case II: a, b in O

- **(A1)** k a in O for 1 <= k <= c-1. [Induction: if k a in O and k + 1 <= c-1, put w = (k+1) a + b, in O by
  (k+1, 1, w) (both in Z), and z = s (k+1) a = a w + b (k a), in Z by (w, k a, z); then ((k+1) a, (k+1) a, z) forces
  (k+1) a in O. z <= s (c-1) a <= N.]
- **(A2)** a + 1 in Z. [If a + 1 in O: for u in O with a u + b (a+1) <= N, z = a u + b (a+1) is in Z by
  (u, a+1, z), and a (u + b) + b·1 = z, so u + b is in O. Walk b, 2b, ..., b s (the last step from u = b(s-1):
  a b (s-1) + b (a+1) = a b s + b <= N, as b <= s-1): b s in O, but (b, b, b s) puts b s in Z.]
- **(A3)** s(a+1) in O by (a+1, a+1, s(a+1)). Also a s is in Z by (a, a, a s), b (a+c) by (b, c, b(a+c)) and
  a (b+c) by (c, a, a(b+c)).

Two transition rules (Guo and Sun, Lemma 2.1, in the form needed here), each proved from two triples with one z.
They need w - b >= 1 and w - a >= 1, which holds at every use: the values reached are at least a^2 + a, a c and a s + a.
- **(ZB-down)** If u in O, u + a in Z, w in O and a w + b u <= N, then w - b in O. [z = a w + b u is in Z by
  (w, u, z); a (w - b) + b (u + a) = z; if w - b were in Z, (w - b, u + a, z) would put z in O.]
- **(ZA-down)** If u in O, u + b in Z, w in O and a u + b w <= N, then w - a in O. [z = a u + b w is in Z, and
  a (u + b) + b (w - a) = z.]

**Case II.1: a | b(b-1)** (Guo and Sun, Section 2, case delta = 1). E_1 = a b + b s is in Z by (b, s, E_1). For
i = 2, ..., a put X_i = (i-1) b (b-1)/a + i b and E_i = i b (s-1) + a b + b. Then a X_i + b = E_{i-1}, so X_i is in O
by (X_i, 1, E_{i-1}) (E_{i-1} and 1 are in Z); and a X_i + b s = E_i, so E_i is in Z by (X_i, s, E_i).
E_a = a b s + b <= N (b <= s-1) is in Z, so (b s, 1, E_a) puts b s in O; but (b, b, b s) puts b s in Z.

**Case II.2: a c in Z** (and a does not divide b(b-1)). u2 := (c-1) a is in O (A1) and u2 + a = a c is in Z. ZB-down
from w = s(a+1) (in O by A3), a + 1 times: s(a+1) - (a+1) b = a^2 + a is in O. Range: a s(a+1) + b a (c-1) <= N,
because N - a s (a+1) = a s (b-2) + b and a b (a-1) <= a s (b-2) iff b^2 - b - 2a >= 0, true as b >= a >= 3. Next,
b is in O and b (a+c) is in Z, so for the least k >= 1 with (k+1) b in Z, u1 := k b is in O, u1 + b is in Z and
k <= a + c - 1. ZA-down from a^2 + a down to a c (a + 1 - c >= 1 steps): a c is in O, against a c in Z. Range:
a u1 + b (a^2 + a) <= a b (2a - 1) + a b (a+1) = 3 a^2 b <= a s (s-1) <= N, as
(a+b)(a+b-1) - 3 a b = (a-b)^2 + a b - a - b >= 0.

**Case II.3: a c in O** (and a does not divide b(b-1)). Let T2 = floor((N - a s c)/b).
- **(D1)** Suppose some t in Z with t <= T2 has t + a in O. For u in O with a u + b (t + a) <= N,
  z = a u + b (t + a) is in Z by (u, t+a, z), and a (u + b) + b t = z, so u + b is in O. Walk a c, a c + b, ...,
  a c + c b = s c (the last step from u = s c - b: a (s c - b) + b (t + a) = a s c + b t <= N by the choice of T2):
  s c in O, but (c, c, s c) puts s c in Z.
- **(not D1)** So every t in Z with t <= T2 has t + a in Z.
  - **II.3c.** If some y, j in [1, c-1] have b y = j (mod a): z = a + b y is in O by (1, y, z), z = j (mod a), and
    the chain j, j + a, ..., z stays in Z by (not D1), as j is in Z and every element before z is at most
    b y <= b (c-1) <= a (b-1) <= T2 (T2 >= floor((a s (b-1) + b)/b) >= a (b-1), using c <= a). A contradiction.
  - **II.3b.** Otherwise c <= a-1 by the Coverage Lemma, so T2 >= a s + 1 (N - a s c >= N - a s (a-1) =
    a b s + b); a s is in Z (A3), so a s + a is in Z by (not D1). Since a is in O and a (b+c) is in Z, the least m
    with m a in Z has m <= b + c; u2 := (m-1) a is in O, u2 + a is in Z, u2 <= a (b+c-1). ZB-down with w = s(a+1)
    (in O by A3): w - b = a s + a is in O, a contradiction, provided a s(a+1) + b u2 <= N, i.e.
    b u2 <= a s (b-2) + b, which holds by the Coverage Lemma.

**Coverage Lemma.** If a does not divide b(b-1), 3 <= c <= a, and no y, j in [1, c-1] have b y = j (mod a), then
c <= a - 1 and a b (b + c - 1) <= a s (b - 2) + b.

*Proof.* r := b mod a is not 0 or 1 (as a does not divide b(b-1)), so r is in [2, a-1]; y = 1 gives r >= c, so
c <= a - 1. The inequality is equivalent to b (a - c - 1) >= 2a - b/a. If c <= a - 3 it holds, as 2b >= 2a. If
c = a - 1: then r = a - 1, and y = 2 <= c - 1 gives 2b = a - 2 (mod a), which lies in [1, c-1]: excluded. If
c = a - 2 (so a >= 5) and the inequality fails, then b < 2a^2/(a+1) < 2a, so b = a + r with r in {a-2, a-1} (r >= c);
r = a - 1 gives b = 2a - 1 >= 2a^2/(a+1), impossible; r = a - 2 gives 2b = a - 4 (mod a), in [1, a-3] = [1, c-1],
with y = 2 <= c - 1: excluded. QED.

So case II.3 always ends in a contradiction, and case D is proved.

## 7. Conclusion

Every colouring of [1, N] with chi(1) = 0 whose first 1 is at an odd position, in particular every even-shift one,
has a monochromatic triple; with section 2, R^e_0(a, b) = a (a+b)(a+b-1) + b for all 2 <= a <= b with a + b even.

What is used where: the even shift only through "the first 1 is at an odd c" (which rules out c = s; at c = s the
classical colouring of [1, a s^2 + b - 1] exists, and a s^2 + b - 1 >= N); the parity of a + b only through s being
even; Guo and Sun's Claim 2.1 and Section 2 chain, proved again above with ranges rechecked for N = a s(s-1) + b
; the classical two-colour Rado number R(a, b) = a(a+b)^2 + b is not used. The result of their Section 4 is not used either,
since it needs n >= a s^2 + b, but these steps of cases II.2 and II.3 are steps of that section, proved again here for the
smaller N: that a s and b s are in Z ((4.1)), s(a+1) in O ((4.2)), and a + 1 in Z just before it (here with another proof, (A2)); the
elements u1 and u2, a multiple of b and a multiple of a in O whose successors are in Z; the descent from a^2 + a through
multiples of a in II.2 (Claim 4.1); and the step at the end of II.3b from s(a+1) to a s + a by Lemma 2.1 (the end of their
Section 4). The rest is from the working notes of this round.

## 8. What check_lemmas.py checks (small cases, from the definitions)

| Section of this file | Check | Range |
| --- | --- | --- |
| 2 | the colouring, literally: chi(1), the runs, every triple | 2 <= a <= b, a + b even, a + b <= 24 |
| 3-6 | the whole case tree, as explicit lists of triples per branch, each triple replayed (equation, all entries in [1, N], the two known entries of one colour, the third set to the other), every branch ending in a clash; the closure rules of (Ib) and (not D1) used only inside their stated domains | every odd c in [3, s-1], 2 <= a <= b <= 20 with a + b even (116193 branches); with `--wide`, b <= 30 (982281 branches) |
| 4 | the semigroup walk to a c and a c + 1 exists with all steps in range | inside the tree |
| 6, D0, II.1 | the identities a X_i + b = E_{i-1}, a X_i + b s = E_i and E <= N | inside the tree |
| 6, Coverage Lemma | its hypotheses and conclusion, by residues | 3 <= c <= a <= 60, a <= b <= 240 |
| Theorem, stronger form | complete search of all colourings of [1, N] with first 1 at each odd c | a + b <= 14 |

Not checked by program: that the branches of each case cover every colouring (this is the logic of the case split,
written out above); the statements for all a, b.
