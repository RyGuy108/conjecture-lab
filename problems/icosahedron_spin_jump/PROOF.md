# Proof: the magnetization jump of the classical Heisenberg icosahedron

Written 2026-12-24. Read once by a second agent of the same model (2026-12-24, no error found), and by account D on another model on 2026-12-25
(no error found; RESULT.md, Review, says what that review covers); not yet read by a person. What a script checks and what only this text shows is said at each step. Part 1 proves that the magnetization jumps at one field h*. Part 2 finds all ground
states above h*, and with them the exact upper end of the jump as a function of h*. Part 3, the ground states below h* and the proof that there is no other
jump, is in PROOF_LOWFIELD.md; it uses parts 1 and 2, and they do not use it.

## Not checked by program

`check_lemmas.py` computes both sides of the numbered statements and displayed formulas of the two parts below on explicit states, from the
definitions, in floating point (the numbers of Lemma 2 and (3) to (6) in fractions), and changes each formula in turn to see that the
test notices it. It is a test on finitely many states and fields, not a proof. These steps it does not test:

- The exact form of the two identities and of the positivity in Lemma 1 and Proposition 6. They are tested at random states and through eigenvalues
  in floating point; `verify.py`, `check2.cpp`, `verify_branch.py` and `check_branch.cpp` do them exactly. The paragraphs on how these four
  programs work (class sums, the integer matrix L with remainder R, the counts 485, 113680, 1467 and 373578, the seven primes) describe those programs.
- Part 1, Lemma 3 and (a) for every real h, Lemma 4 for every pair of fields, and (b) for every field: tested at 40, 18 and 18 fields.
- Part 1, proof of (b): the set T and its supremum, and that h* is unique. The test finds h* numerically as the field where the lowest
  energies of the two kinds of states agree.
- Part 1, proof of (c): the limits of ground states along sequences of fields (compactness). The two limit states are found by minimization.
- Part 1, the remark after Proposition 5 with d_A and d_B: at fields between h* and h0 + d_B it speaks of ground states that the theorem excludes, so there is
  no case to test; the inequalities it comes from are tested for all states of the pool.
- Lemma 7, that f(s) = 0 makes every P_B(gs) vanish: the forms are evaluated at the states with f = 0, where they vanish, but the implication is an argument.
- Lemma 8 (c), that equality forces alpha conj(beta) = 0, and Proposition 9 for all real z_a: tested on the minima found from 300 random
  starts and on all z_a in multiples of 1/4.
- Section "Not shown" and the quoted statements of the literature.

# Part 1: the jump

## Setting

Let E be the edge set of the icosahedron graph (12 vertices, 30 edges). A state is s = (s_1, ..., s_12) with each
s_i a unit vector in R^3, so the states form a compact set S. Write s_i = (x_i, y_i, z_i). For real h put

    M(s) = z_1 + ... + z_12,    H_h(s) = sum over edges ij of s_i.s_j - h M(s),    E(h) = min over S of H_h.

A ground state at h is a state s with H_h(s) = E(h); one exists for every h. M is the component along the field, with
its sign. The constants, all exact:

    h0 = 2938069/1000000,   a = 47228/10000,   b = 50992/10000,
    c = 59/5000,   m = 4911/1000,   g = -10033831/500000,   F = -20068083/1000000.

**Theorem.**
(a) For no real h does a ground state at h have a <= M <= b, that is 4.7228 <= M <= 5.0992.
(b) There is exactly one real h* such that every ground state at every h < h* has M < a and every ground state at
every h > h* has M > b. It satisfies 2.93806 < h* < 2.93808.
(c) At h* there are ground states with M < a and ground states with M > b. The infimum of M over the ground states at all
fields above h* exceeds the supremum over those at all fields below h* by more than b - a = 0.3764, and the same holds
for the drop of the slope of E at h*.

## Lemma 1 (two lower bounds)

*For every state s:*

    (1)  H_h0(s) >= g - c (M(s) - m)^2,
    (2)  H_h0(s) >= F.

Proof. On each site use z_i, u_i = x_i + i y_i and its conjugate. The record holds, for (1) and for (2), four real
symmetric matrices Q^0, ..., Q^3 of sizes 555, 468, 270 and 92 with rational entries. The rows of Q^k are labelled by
monomials p in these variables, all of the same charge k (the number of u factors minus the number of conjugate
factors). The script checks two facts.

- *Identity.* As polynomials in the 36 real variables, modulo the 12 relations x_i^2 + y_i^2 + z_i^2 = 1,

      H_h0 + c (M - m)^2 - g = sum over k, sum over p, q of  Q^k[p,q] conj(p) q,

  and the same for (2) with c = 0 and F in place of g.
- *Positivity.* Every Q^k is positive definite.

At a state s the relations hold, so the identity gives the value of the left side. For fixed k let P be the complex
vector of the values p(s), P = A + iB with A, B real. As Q = Q^k is real and symmetric, the inner sum is
P^* Q P = A^T Q A + B^T Q B >= 0. Hence the left side is at least 0 at every state. QED

How the two facts are checked. `verify.py` writes each polynomial in the basis of products over sites of z^l u^q and
z^l conj(u)^q, which is a basis of the polynomials on one sphere. Both sides are invariant under the 120 automorphisms
of the graph (the script fills each matrix by orbits, so Q is constant on them) and under complex conjugation. An
invariant polynomial has constant coefficients on each class of monomials under this group of 240 operations, so two
of them agree exactly when the sum of the coefficients over each class agrees; the script compares these 485 sums. For
positivity it finds an integer lower triangular L and computes the symmetric matrix R with f D Q = L L^T + R exactly,
where D is the common denominator and f a power of 4. It checks that R is strictly diagonally dominant with
positive diagonal, so R is positive definite by Gershgorin's theorem, and L L^T is positive semidefinite.
`check2.cpp` checks both facts without this symmetry argument: it expands all products in x, y, z, replaces z^2 by
1 - x^2 - y^2 and compares all 113680 coefficients; for positivity it computes X Q X^T exactly for an invertible integer
matrix X and checks that this is strictly diagonally dominant with positive diagonal.

## Lemma 2 (two test states)

*There are states A and B with*

    M(A) = 4.71461491...,  H_h0(A) = -20.06808027947...,   M(B) = 5.10783815...,  H_h0(B) = -20.06808028047....

Proof. The record gives their coordinates as fractions. `verify.py` checks that each of the 24 vectors has length exactly
1 and computes M and H_h0 in Fractions. The graph is the icosahedron graph because the script finds an isomorphism with
the 12 vertices of the regular icosahedron, in integer arithmetic in Z[phi]. QED

Together with Lemma 1 this gives F <= E(h0) <= H_h0(B). The script checks in Fractions the inequalities

    (3)  M(A) < a < b < M(B),
    (4)  g - c max((a-m)^2, (b-m)^2) > max(H_h0(A), H_h0(B)),
    (5)  (H_h0(A) - F) / (b - M(A)) < h0 - 293806/100000,
    (6)  (H_h0(B) - F) / (M(B) - a) < 293808/100000 - h0.

In decimals, (4) reads -20.068079947032 > -20.0680802794..., with margin 3.3 * 10^-7. The left sides of (5) and (6) are
7.0739 * 10^-6 and 7.0630 * 10^-6; the right sides are 9 * 10^-6 and 11 * 10^-6.

## Lemma 3 (one certificate excludes a window at all fields)

*Let w be a number with H_h0(s) >= w for every state s with a <= M(s) <= b, and suppose that w > H_h0(A), w > H_h0(B) and
M(A) < a <= b < M(B). Then for no real h is there a ground state at h with a <= M <= b.*

Proof. Let a <= M(s) <= b. For all states s, t and all h,

    H_h(s) - H_h(t) = [H_h0(s) - H_h0(t)] + (h - h0) (M(t) - M(s)).

If h >= h0 take t = B: the bracket is positive and the last term is at least 0. If h <= h0 take t = A: the bracket is
positive, and h - h0 <= 0 and M(A) - M(s) < 0, so the last term is at least 0. In both cases H_h(s) > H_h(t), so s is not
a ground state at h. QED

**Proof of (a).** By (1), and because c >= 0 and (M - m)^2 is convex in M, every state with a <= M <= b has
H_h0 >= w := g - c max((a-m)^2, (b-m)^2). By (3) and (4), Lemma 3 applies. QED

## Lemma 4 (monotonicity; well known)

*If h1 < h2 and s1, s2 are ground states at h1 and h2, then M(s1) <= M(s2).*

Proof. Add H_h1(s1) <= H_h1(s2) and H_h2(s2) <= H_h2(s1). The exchange terms cancel and
(h2 - h1)(M(s2) - M(s1)) >= 0 is left. QED

## Proposition 5 (where the change happens)

*Every ground state at h <= 2.93806 has M < a. Every ground state at h >= 2.93808 has M > b.*

Proof. Let h > h0 and let s be a ground state at h with M(s) < a. By (2),
H_h(s) = H_h0(s) - (h - h0) M(s) > F - (h - h0) a. Also H_h(s) <= H_h(B) = H_h0(B) - (h - h0) M(B). So
(h - h0)(M(B) - a) < H_h0(B) - F, and by (6) h < 2.93808. Hence at h >= 2.93808 every ground state has M >= a, and
then M > b by (a).

Let h < h0 and let s be a ground state at h with M(s) > b. In the same way
F + (h0 - h) b < H_h(s) <= H_h0(A) + (h0 - h) M(A), so (h0 - h)(b - M(A)) < H_h0(A) - F, and by (5) h > 2.93806. Hence at
h <= 2.93806 every ground state has M <= b, and then M < a by (a). QED

The proof shows more: with d_A and d_B the left sides of (5) and (6), a ground state with M < a needs h < h0 + d_B or
h <= h0, and one with M > b needs h > h0 - d_A or h >= h0.

**Proof of (b).** Let T be the set of all h at which some ground state has M < a, and h* = sup T. By the last remark every
h <= h0 - d_A is in T and T lies below h0 + d_B, so 2.93806 < h0 - d_A <= h* <= h0 + d_B < 2.93808.

Let h < h*. There is h' in T with h < h' <= h*, and a ground state s' at h' with M(s') < a. By Lemma 4 every ground state
at h has M <= M(s') < a. Let h > h*. Then h is not in T, so every ground state at h has M >= a, hence M > b by (a).

If two fields h' < h'' both had the property in (b), a ground state at a field strictly between them would have M > b
and M < a, which is impossible. QED

**Proof of (c).** Take fields h_n < h* tending to h* and ground states s_n at h_n. As S is compact, a subsequence converges
to a state s_-. For every state t, H_{h_n}(s_n) <= H_{h_n}(t); in the limit H_{h*}(s_-) <= H_{h*}(t), so s_- is a ground state
at h*. Its M is at most a, so it is below a by (a). In the same way fields above h* give a ground state s_+ at h* with
M(s_+) > b.

By Lemma 4 every ground state at a field below h* has M <= M(s_-), and every one at a field above h* has M >= M(s_+). So
the infimum above minus the supremum below is at least M(s_+) - M(s_-) > b - a.

E is a minimum of functions that are affine in h, so it is concave and has one-sided derivatives. From
E(h) <= H_h(s) = E(h*) - (h - h*) M(s) for s = s_+ and h > h*, and for s = s_- and h < h*, the right derivative at h* is at most
-M(s_+) and the left derivative is at least -M(s_-). They differ by more than b - a. QED

## Units of Phys. Rev. Lett. 94, 207203

Schroeder, Schmidt, Schnack and Luban (arXiv:cond-mat/0501558v1, equation (1)) write the energy as
sum over ordered pairs (mu, nu) of J_{mu nu} s(mu).s(nu) - B sum s^z(mu) with J = 1 for neighbours. Every edge is counted
twice, so their energy at field B is 2 H_{B/2}. Hence B = 2h, their critical field is B_c = 2h*, their energies are twice
ours, and M is the same. Theorem (b) reads

    5.87612 < B_c < 5.87616.

With their saturation field B_sat = 2(5 + sqrt 5), that is h_sat = 5 + sqrt 5 = 7.2360679..., this is
0.40602 < B_c/B_sat < 0.40604. Their numerical values are B_c = 5.87614 = 0.40603 B_sat, M_1 = 4.71461 below and
M_2 = 5.10784 above the jump, a jump of 0.39323. All of them agree with the theorem.

That 5 + sqrt 5 is the saturation field is Theorem 10 (b) below.

# Part 2: the ground states above h*

## Setting and result

Write r = sqrt 5 > 0 and H_0 for H_h at h = 0, the exchange energy. For real M and h put

    e(M) = -5 r + (M - 2) + (4 + r)(M - 2)^2 / 20,
    mu(h) = 2 + 10 (h - 1)/(4 + r),
    E_u(h) = -5 r - 2 h - 5 (h - 1)^2/(4 + r),
    h_sat = 5 + r.

For a state s let f(s) = H_0(s) - e(M(s)).

*Decagon states.* Let p, p' be two antipodal vertices (at distance 3 in the graph). By Lemma 8 below the other ten vertices
have a cyclic order v_0, ..., v_9 in which two of them are neighbours exactly if they are one or two steps apart. Let
-1 < t < 1. A decagon state with parameter t has s_p = s_p' = (0, 0, 1) and, at v_k, the spin with z component t and
azimuth phi_0 + 108 k degrees for all k, or phi_0 - 108 k degrees for all k, for some phi_0. It has M = 2 + 10 t. This
is the high-field family of Schroeder, Schmidt, Schnack and Luban; arXiv:1410.3444, section II, gives its polar angle arccos((h-1)/(4 + sqrt 5)).
The *all-up state* has all spins equal to (0, 0, 1), so M = 12.

**Theorem 10.** Let h* be the field of the theorem of part 1.
(a) For h* < h < h_sat the ground states at h are exactly the decagon states with t = (h - 1)/(4 + r). They have M = mu(h),
and E(h) = E_u(h).
(b) For h >= h_sat the all-up state is the only ground state, and E(h) = 30 - 12 h.
(c) At h* the ground states with M > b are exactly the decagon states with M = mu(h*). All other ground states at h* have
M < a. Also E(h*) = E_u(h*).

**Corollary 11.** (a) On (h*, infinity) the magnetization of the ground states is one continuous function of h, equal to
min(mu(h), 12), and E is differentiable there. So there is no jump above h*, neither below nor at nor above the saturation field.
(b) The infimum of M over the ground states at all fields above h* is mu(h*), and
5.10782 < mu(h*) < 5.10786.
(c) The jump at h*, that is this infimum minus the supremum of M over the ground states at all fields below h*, is more than
0.3850.

## Proposition 6 (a lower bound for the exchange energy)

*Every state with M >= 5 has f >= 0, that is H_0 >= e(M).*

Proof. *The certificate.* On each site use z_i, u_i = x_i + i y_i and its conjugate. A monomial is a product over sites
of z_i^k u_i^q or z_i^k conj(u_i)^q; its charge is the number of u factors minus the number of conjugate factors.
The record branch.json.gz holds a list of blocks. A block B consists of linear combinations w_1, ..., w_n of monomials of
one charge with coefficients in Z[r], and a symmetric n x n matrix Z with entries in Q(r). Each block carries the factor 1 or the factor M - 5.
Put

    P_B(s) = sum over i, j of Z[i,j] conj(w_i(s)) w_j(s),
    p(s) = sum of P_B(s) over the blocks with factor 1  +  (M(s) - 5) * sum of P_B(s) over the blocks with factor M - 5.

For an automorphism g of the graph let gs be the state with (gs)_i = s_g(i). The scripts check two facts.

- *Positivity.* Every matrix Z is positive definite. Here r stands for the positive root: a number a + b r is counted as
  positive when it is a positive real number for r = 2.236..., which is decided by comparing a^2 with 5 b^2.
- *Identity.* (1/120) * (sum over the 120 automorphisms g of p(gs)) = f(s) for every state s.

*From the two facts to the inequality.* The coefficients of w_i are real numbers, but w_i(s) may be complex. For the
complex vector w(s) = A + i B with A, B real, P_B(s) = A^T Z A + B^T Z B >= 0, because Z is real, symmetric and positive definite. The polynomial p is not
invariant under the automorphisms, and p = f does not hold. But let s be any state with M(s) >= 5. For each g the state gs has
the same twelve spins in another order, so M(gs) = M(s) >= 5. Hence p(gs) >= 0 for each of the 120 states gs, by the first fact
applied at gs. Their average is f(s) by the second fact, so f(s) >= 0. No property of s other than M(s) >= 5 was used. QED

The factor M - 5 is the only place where M >= 5 enters. For smaller M the inequality fails somewhere: a floating-point
minimization finds f = -0.006 at M = 4.9 (search only, not part of the proof), so the restriction cannot simply be dropped.

*How the identity is checked.* On one sphere the functions z^k u^q and z^k conj(u)^q form a basis of the polynomials modulo
x^2 + y^2 + z^2 = 1, and the products over sites form a basis for twelve spheres. The group of 240 operations generated by the automorphisms and complex
conjugation permutes this basis. The average of p and the polynomial f are both invariant: conjugation maps p to itself because
the matrices are symmetric. An invariant polynomial has equal coefficients on each class of basis elements, so two invariant
polynomials are equal if the sums of their coefficients over each class are equal; and the average of p has the same class
sums as p. `verify_branch.py` compares these sums for all 1467 classes that occur, in integers. It checks positivity by
Sylvester's criterion: all leading principal minors, computed without division errors in Z[r], are positive.
`check_branch.cpp` uses no classes. It expands p in x, y, z with z^2 = 1 - x^2 - y^2, adds up the 120 images, and
compares each of the 373578 coefficients with 120 f. It computes modulo seven primes near 2^61; the coefficients a, b of a + b r are integers after
multiplication by the denominator, a bound computed from the record shows that they are smaller than 2^323, and the
product of the primes exceeds 2^426, so equality modulo the primes is equality. For positivity it finds an integer invertible
X with X Z X^T strictly diagonally dominant with positive diagonal, rounding errors included.

## Lemma 7 (relations at equality)

*Let s be a state with f(s) = 0 and M(s) > 5. Then z_v = z_v' for antipodal vertices v, v'. Call an antipodal pair an axis, let
z_a be the common value on the axis a, y_a = 1 - z_a, and Y the sum of the six y_a. Then*

    (R1)  (z_a - z_b)(z_c - z_d) = 0             for any four different axes a, b, c, d,
    (R2)  5 (y_a^2 - y_b^2) = (y_a - y_b) Y      for any two axes a, b,
    (R3)  5 (sum over the axes of y_a^2) = Y^2.

Proof. The numbers p(gs) are nonnegative and their average is f(s) = 0, so p(gs) = 0 for each automorphism g. All terms of
p(gs) are nonnegative and M(gs) - 5 = M(s) - 5 > 0, so P_B(gs) = 0 for each block B with factor M - 5. As its matrix is positive definite,
each form w_i of B vanishes at gs. So all images under automorphisms of all forms in the blocks with factor M - 5 vanish
at s. The record writes five polynomials as explicit linear combinations, over Q(r), of such images of forms of charge 0. In them all terms
with x or y cancel. The scripts multiply the combinations out. The first polynomial is z_v - z_v' for one antipodal pair, and its images give all
pairs. Once z_v = z_v' is known, the other four can be read as polynomials in the six z_a, and their images under the automorphisms give
all 45 relations (R1), all 15 relations (R2), and (R3). (`check_branch.cpp` allows linear combinations of the images.) QED

## Lemma 8 (the ten vertices around an axis)

*Let p, p' be antipodal and R the set of the other ten vertices.*
(a) *p and p' are not neighbours, and each has exactly 5 neighbours in R. The graph on R has 20 edges.*
(b) *R has a cyclic order v_0, ..., v_9 in which two vertices are neighbours exactly if they are one or two steps apart. It is unique
up to rotation and reversal. The orders for all six axes are images of one another under the automorphisms.*
(c) *For any real azimuths phi_v, v in R, the sum of cos(phi_v - phi_w) over the 20 edges vw in R is at least -5 r. Equality holds
exactly if phi_{v_k} = phi_0 + 108 k degrees for all k, or phi_{v_k} = phi_0 - 108 k degrees for all k, for some phi_0.*

Proof. (a) and (b) are finite checks: `verify_branch.py` lists all orders, finds 120 in all, and finds that they form one orbit. For one axis,
rotation and reversal give 20 orders. The six axes are images of one another, since the automorphisms act transitively on the 120
orders, so each axis has 120/6 = 20 orders, which are therefore the rotations and reversals of one. There are 30 - 10 = 20 edges in R.

(c) Let B be the adjacency matrix of the graph on R in this order. It is the circulant matrix with ones at steps 1, 2, 8, 9, so the
vectors (w^{jk})_k with w = exp(2 pi i/10), j = 0, ..., 9, are eigenvectors with the eigenvalues 2 cos(36 j) + 2 cos(72 j) (degrees). For
j = 0, ..., 5 these are 4, r, -1, -r, -1, 0, and j and 10 - j give the same value. So the smallest eigenvalue is -r, and its
eigenspace is spanned by the vectors for j = 3 and j = 7. Let c_k = cos phi_{v_k}, d_k = sin phi_{v_k}. The sum over the edges is

    (c^T B c + d^T B d)/2 >= -r (|c|^2 + |d|^2)/2 = -r * 10/2 = -5 r.

Equality holds exactly if c and d lie in the eigenspace, that is, if psi_k = c_k + i d_k has the form
psi_k = alpha w^{3k} + beta w^{-3k} with complex alpha, beta. Now |psi_k| = 1 for all k means

    |alpha|^2 + |beta|^2 + 2 Re(alpha conj(beta) w^{6k}) = 1   for k = 0, ..., 9.

The numbers w^{6k} run through the fifth roots of unity, twice, and add up to 0. So |alpha|^2 + |beta|^2 = 1, and
Re(alpha conj(beta) zeta) = 0 for each fifth root of unity zeta. Two of these are not real multiples of each other, so alpha conj(beta) = 0. Hence one of alpha, beta is
0 and the other has modulus 1, and w^3 is the rotation by 108 degrees. Conversely both choices give equality. QED

## Proposition 9 (equality)

*Let s be a state with M(s) > 5. Then f(s) = 0 exactly if s is a decagon state or the all-up state.*

Proof. *(Energy.)* Let s be a state with s_p = s_p' = (0, 0, 1) and z component t on the ten vertices of R. Then M = 2 + 10 t. The ten
edges from p, p' to R contribute 10 t, and an edge vw in R contributes t^2 + (1 - t^2) cos(phi_v - phi_w). With C the sum of the
20 cosines,

    H_0(s) = 10 t + 20 t^2 + (1 - t^2) C,     e(2 + 10 t) = -5 r + 10 t + 5 (4 + r) t^2 = 10 t + 20 t^2 - 5 r (1 - t^2),
    (*)  f(s) = (1 - t^2)(C + 5 r).

For a decagon state C = -5 r by Lemma 8, and for the all-up state t = 1, so f = 0 in both cases.

*(Converse.)* Let f(s) = 0 and M(s) > 5, and use Lemma 7. First, at least five of the six numbers z_a are equal. If all are equal
this is clear. Otherwise z_a is not z_b for some axes a, b. By (R1) any two of the other four values are equal; call their common value
t. One of z_a, z_b is not t, say z_a (else exchange the names). For two different axes c, d among the other four, (R1) for the
pairs a, c and b, d gives (z_a - t)(z_b - t) = 0, so z_b = t. So five values are t.

Let a be the remaining axis, y = y_a, and let y' = 1 - t be the value on the other five, so Y = y + 5 y'. For an axis b other than a, (R2) reads
5 (y - y')(y + y') = (y - y')(y + 5 y'), that is 4 y (y - y') = 0. If y = y' then all six are equal and (R3) reads
30 y^2 = 36 y^2, so y = 0 and all z_v = 1: the all-up state. If y = 0, both spins of the axis a are (0, 0, 1), and the other ten have
z component t. Then (*) applies and gives t^2 = 1 or C = -5 r. As M = 2 + 10 t > 5, t^2 = 1 means t = 1, the all-up state. If t^2 < 1 and C = -5 r, then s is a decagon
state by the equality case of Lemma 8. QED

## Proof of Theorem 10

For all real h and M, with e, mu, E_u as above (both sides are polynomials in h and M; the script compares them exactly),

    (7)  e(M) - h M = E_u(h) + (4 + r)(M - mu(h))^2 / 20.

So for each state s and each h, H_h(s) = f(s) + E_u(h) + (4 + r)(M(s) - mu(h))^2 / 20, and Proposition 6 gives

    (8)  H_h(s) >= E_u(h) whenever M(s) >= 5, with equality exactly if f(s) = 0 and M(s) = mu(h).

mu is strictly increasing, mu(h_sat) = 2 + 10 = 12, and mu(2.93806) > 5.10782 (exact check in Q(r)). By part 1, 2.93806 < h* < 2.93808 < h_sat.

(a) Let h* < h < h_sat. Then 5.10782 < mu(h) < 12, so t = (mu(h) - 2)/10 = (h - 1)/(4 + r) lies between 0.31 and 1. A decagon state with this t
exists, has M = mu(h) > 5 and f = 0, hence energy E_u(h) by (7). So E(h) <= E_u(h). Now let s be any ground state at h. By part 1 (b),
M(s) > b > 5. So (8) applies: E(h) = H_h(s) >= E_u(h). Hence E(h) = E_u(h) and there is equality in (8): f(s) = 0 and M(s) = mu(h). By Proposition 9 s is a decagon
state or the all-up state, and the latter has M = 12, not mu(h). A decagon state with M = mu(h) has t = (mu(h) - 2)/10. Conversely all these states have energy E_u(h) = E(h).

(b) Let h >= h_sat, so h > h* and mu(h) >= 12. Let s be a ground state at h. By part 1 (b), M(s) > 5, and M(s) <= 12 since each z_i <= 1.
By Proposition 6 and (7), H_h(s) >= e(M(s)) - h M(s), and the right side is strictly decreasing in M for M <= mu(h), so it is
at least e(12) - 12 h = 30 - 12 h. This is the energy of the all-up state. So E(h) = 30 - 12 h, and equality forces M(s) = 12, that is all
z_i = 1.

(c) By part 1 (c) there is a ground state s_+ at h* with M(s_+) > b > 5. By (8), E(h*) = H_{h*}(s_+) >= E_u(h*). As in (a), the decagon states with M = mu(h*) exist
and have energy E_u(h*). So E(h*) = E_u(h*), and as in (a) the ground states at h* with M > b are exactly these. By part 1 (a) every
other ground state at h* has M < a. QED

## Proof of Corollary 11

(a) The values of M are those of Theorem 10, and mu(h_sat) = 12. On (h*, h_sat] E is E_u, whose derivative is
-2 - 10 (h - 1)/(4 + r) = -mu(h), and on [h_sat, infinity) it is 30 - 12 h with derivative -12 = -mu(h_sat).
(b) By (a) the infimum is the limit of mu(h) as h decreases to h*, which is mu(h*). As mu is increasing,
mu(2.93806) < mu(h*) < mu(2.93808), and the script checks 5.10782 < mu(2.93806) and mu(2.93808) < 5.10786.
(c) By the proof of part 1 (c) there is a ground state s_- at h* with M(s_-) < a, and every ground state at a field below h* has M at most M(s_-). So
the supremum is below a = 4.7228, and mu(2.93806) - 4.7228 > 0.3850. QED

*Remarks.* 1. By Propositions 6 and 9, for each M with 5 <= M <= 12 the minimum of H_0 over the states with this magnetization is e(M); a decagon state attains it for M < 12.
2. The number h* is not found exactly here. PROOF_LOWFIELD.md encloses it as the zero of F_3 - E_u, where F_3 is the energy of the ground states below h*, because E(h*) = E_u(h*).
3. The reflection z -> -z maps ground states at h to ground states at -h and changes the sign of M. So Theorem 10 also describes all ground states at h < -h*.
4. In the units of the 2005 paper mu(h) = 2 + 10 (B/2 - 1)/(4 + r). Its numerical value M_2 = 5.10784 agrees with (b).

## Not shown

- In parts 1 and 2: that h* is the only field h > 0 at which the magnetization jumps, and what the ground states at fields below h* are (the "4-theta" family of the
  paper). Both are shown in PROOF_LOWFIELD.md, with a computation that CI does not repeat in full.
- The exact value of h*. The ends of the jump are exact only as functions of h*.
- Anything about positive temperature, hysteresis, or quantum spins.
