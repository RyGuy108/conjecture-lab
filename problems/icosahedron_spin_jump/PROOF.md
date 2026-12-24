# Proof: the magnetization jump of the classical Heisenberg icosahedron

Written 2026-12-24. Read once by a second agent of the same model (2026-12-24, no error found); not yet read by a person or another model. What a script checks and what only this
text shows is said at each step.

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

*The saturation field.* Let e be the unit vector along the field, s_i = e + w_i, so |w_i|^2 = -2 w_i.e. Summing over edges and
using that every vertex has 5 neighbours,

    H_h(s) = 30 - 12 h + (1/2) sum over the 3 components of w^T (K + (h - 5) I) w,

with K the adjacency matrix, whose eigenvalues are 5, sqrt 5, -1, -sqrt 5 with multiplicities 1, 3, 5, 3. So for
h > 5 + sqrt 5 the state with all spins along e is the only ground state, and at h = 5 + sqrt 5 it is still one. For
1 <= h < 5 + sqrt 5 it is not: the state with two antipodal spins along e and the other ten at the angle t to e with
cos t = (h-1)/(4 + sqrt 5), its azimuths spaced as in the paper, has energy lower by 5 (h - 5 - sqrt 5)^2/(4 + sqrt 5).
This paragraph is used only to state the ratio. The energy of that state was compared numerically with the formula, not
proved here; the value of B_sat is the paper's.

## Not shown

- That h* is the only field at which the magnetization jumps. Jumps below a or above b are not excluded.
- That the ground states are the "4-theta" and "decagon" families of the paper.
- The exact value of h*, or the exact end points of the jump.
- Anything about positive temperature, hysteresis, or quantum spins.
