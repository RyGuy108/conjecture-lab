# Result: Rigorous spherical t-designs on S^2 at Gräf's symmetric sizes for t >= 15

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What this adds:** the computer-assisted existence proofs, not the point counts, which are
Gräf's numerical sizes. The smallest sizes proved before are 2 to 6 points more (literature
recheck 2026-12-22, STATEMENT.md).

Spherical t-designs on S^2 exist with N points for (t, N) = (15, 120), (20, 216), (22, 264),
(24, 312), (26, 360), (28, 420), (29, 432), (30, 480), (32, 540), (34, 612), (36, 684),
(38, 756), (40, 840), (42, 924), (44, 1008): the sizes of Gräf's numerical symmetric designs, each smaller than
the smallest size proved before (122, 222, 266, 314, 366, 422, 438, 482, 546, 614, 686, 762,
842, 926, 1014). Designs for t = 20, 28, 32, 36, 38, 42 are k orbits of the chiral tetrahedral group T
(N = 12k); t = 29 and 34 are k orbits of the chiral icosahedral group I plus the 12
icosahedron vertices (N = 60k + 12, k = 7 and 10); the others are orbits of the chiral
octahedral group O (N = 24k). Certificates: `certificates/<G><t>.json`.

Beyond the table: T-symmetric designs for t = 46, 48, 49, 50, 52, 53, 54 (1104 to 1512
points) were proved here on 2026-12-20 (PR #89) and moved on 2026-12-21, unchanged, to
`tetrahedral_spherical_designs_46_50` and `tetrahedral_spherical_designs_52_54`: this
problem's single verify run over 29 certificates took about 600 s on CI and timed out twice.
Higher degrees are in `tetrahedral_spherical_designs_high` and
`icosahedral_spherical_designs_odd`.

t = 29 is an odd degree: 432 points against 438 proved before. The 612-point 34-design is
not a 35-design (checked numerically).

t = 42 (924 points, 77 T-orbits) was added on 2026-12-20. The two numerical solutions found
on 2026-12-18 could not be proved: their Jacobians in search.py's invariant-product basis had
condition number about 1e17. That was the basis, not the solution: powers of the invariant
generators are nearly linearly dependent on S^2 at degree 42. In the orthonormal basis of
spherical harmonics (`search_harmonic.py`) the solutions have condition number 384 to 960, so
double-precision Levenberg-Marquardt locates them to rounding, and search.py's 80-digit Newton
step and Krawczyk test then pass. Nothing about minimality.

## How it was checked

- `uv run python problems/symmetric_spherical_designs/verify.py` re-checks all certificates
  (about 30 s; see the docstring for the method). Controls: `controls/verify/good` (2 files)
  and `controls/verify/bad` (13 files: moved point, repeated or missing orbit, wrong group,
  degree, size or denominator, float coordinate, random points, unknown group, and three
  icosahedral ones: vertices left out, a moved point, I data labelled O).
- `uv run python problems/symmetric_spherical_designs/search_harmonic.py T 42 4 3` reproduces
  `certificates/T42.json` (start 0, about 70 s; see `sessions/2026-12-20-t42-harmonic-basis.md`).
- search.py ran its own Krawczyk test (mpmath.iv, 400 bits, box 2^-90 in stereographic
  coordinates) before writing each certificate.
- verify.py also accepts the six T certificates of PR #58 (checked by hand in this session),
  so the two problems' checkers agree.
- A float check (all monomial moments up to degree t, 1e-16 level; for I, sums of P_l(x.y)
  over all pairs) agreed for every certificate.
- For I, verify.py works in Q(sqrt 5): exact means and invariants, the group built by closure
  from two generators with entries in Q(sqrt 5), the invariant basis checked against the
  Molien series by ranks mod a prime where 5 is a square, and sqrt 5 enclosed in an interval.
- `uv run pytest problems/symmetric_spherical_designs` (33 tests).

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: `be911f53f9e10dfb00f64bb4ee036e39ecfe9098`
(the problem folder is unchanged up to main at c75a3d3). Author: account A (Claude Opus). A helper session of the
same model re-ran the scripts, collected the sources and wrote a second checker; the proof steps,
the reading of the code, the comparison with the sources named below and the verdict are the
reviewer's own.

**Verdict: HOLDS WITH CORRECTIONS.** Status stays `partial` (no frozen statement).

All 15 existence statements hold: (t, N, group) = (15, 120, O), (20, 216, T), (22, 264, O),
(24, 312, O), (26, 360, O), (28, 420, T), (29, 432, I + 12), (30, 480, O), (32, 540, T),
(34, 612, I + 12), (36, 684, T), (38, 756, T), (40, 840, O), (42, 924, T), (44, 1008, O). The
certificates match the claim pair by pair. The corrections are to the prior-art sentences of the
claim.

**The shared method, checked once (it serves all eight spherical-design problems).**

1. *What is proved.* For each certificate (group G, degree t, k rational points p_i): there are
   points x_1..x_k on S^2, each within 2^-80 of p_i in every coordinate, such that the union of the
   orbits G x_i (plus, for I, the 12 icosahedron vertices) has exactly N distinct points and is a
   spherical t-design. Nothing about minimality, and nothing about designs without the symmetry.
2. *Sobolev reduction.* If X is a G-invariant multiset on S^2 and G is a finite group of orthogonal
   matrices, X is a t-design as soon as the averaging identity holds for the G-invariant polynomials
   of degree <= t: replace p by its average over G; the sum over X and the sphere mean do not change.
   The proof needs G orthogonal. No script tests that (gap G1 below).
3. *The invariant basis is complete.* For each degree d <= t the script counts the products
   F2^a g1^b g2^c h^e (e = 0 or 1) of degree d, requires the count to equal the Molien dimension
   (computed exactly from the group matrices) and requires rank = count modulo a prime. A rank
   modulo a prime is a lower bound for the true rank, so the products are a basis of the invariants
   of degree d. On the sphere F2 = 1, so the 2k products with a = 0 and degree 1..t, together with
   the constant, span the invariant polynomials of degree <= t. The groups are rotation groups
   without inversion, so odd-degree invariants exist (xyz for T, degree 9 for O, degree 15 for I);
   they are in the list, with sphere mean 0. Designs are not assumed antipodal.
4. *The sphere mean* of x^a y^b z^c is (a-1)!!(b-1)!!(c-1)!!/(a+b+c+1)!! for even a, b, c and 0
   otherwise (checked by the Gaussian integral; 1/3, 1/5, 1/15 for x^2, x^4, x^2 y^2).
5. *Existence (Krawczyk test).* The system has 3k unknowns and 3k equations (2k invariant equations,
   k sphere equations |x_i|^2 = 1). With B the cube of half-width rho = 2^-80 around the centre c,
   Y any matrix and J an interval matrix containing F'(x) for all x in B: if for every row a,
   |(Y F(c))_a| + rho * sum_b max |(I - Y J)_ab| < rho, then F has exactly one zero in B. Proof: the
   mean value theorem row by row gives x - Y F(x) - c = -Y F(c) + (I - Y M)(x - c) with M in J, so
   the map x -> x - Y F(x) sends B into its interior; Brouwer gives a fixed point; Y is invertible
   because the norm of I - Y M is below 1; two zeros would give M'(x - y) = 0 with M' invertible. The
   scripts test exactly this inequality in exact rational arithmetic (read line by line:
   `check_certificate` in both scripts). Y is rounded, which the theorem allows.
6. *Outward rounding.* Intervals are pairs of integers over 2^640 (2^600 in the older script); lower
   ends use floor (`//`, `>>`), upper ends the negated floor; sqrt 5 is enclosed by `isqrt` and
   `isqrt + 1`. No float, no `/`, no numpy or mpmath in any of the eight verify scripts. Certificate
   numbers must have `type(v) is int`.
7. *On the sphere, distinct, N points.* The zero satisfies the sphere equations exactly. A true point
   is within sqrt(3) rho of its centre point, so centre points further apart than 2 sqrt(3) rho
   give distinct true points; the scripts demand squared distance above 48 rho^2 for all pairs
   (points of one orbit, of different orbits, and the 12 vertices). N = |G| k (+ 12) is required.

**Gaps found, none of which breaks a result.**

- G1: no verify script tests that the group matrices are orthogonal. Obvious for T and O (signed
  permutation matrices), not obvious for I (a generator over Q(sqrt 5)). Closed by the reviewer's
  `docs/review-d/spherical_designs_groups_check.py`: all 12 + 24 + 60 matrices built by the script
  satisfy g g^T = 1 and det g = 1, and each set is closed under products. A fix inside the scripts
  would be one exact test in `build_group`.
- G2: `tetrahedral_spherical_designs/verify.py` (older, separate code) never tests that xyz,
  x^4 + y^4 + z^4 and (x^2-y^2)(y^2-z^2)(z^2-x^2) are T-invariant. They are (cyclic shifts and sign
  changes in pairs, by inspection).
- G3: the seven newer verify scripts are one script (identical apart from the docstring), and the
  controls of the six copies are byte-identical to this problem's. One defect would hit 32 of the
  39 certificates. The second checker below does not share code or equations with it.
- G4: under load `verify.py` runs longer than the 600 s limit of `conjecture-lab check` in some
  folders (helper's runs: 669 s, 846 s, 3109 s).

**Second proof by separate code.** `docs/review-d/spherical_designs_check.py` (needs python-flint:
`uv run --with python-flint python docs/review-d/spherical_designs_check.py`) proves existence for
each certificate by another route: Legendre zonal sums at its own test points instead of monomials
in the generators, completeness from SO(3) characters and certified nonzero Gram determinants
instead of Molien and ranks, 2k stereographic unknowns instead of 3k Cartesian ones, Arb balls
instead of integer intervals, its own groups. It rests on three textbook facts about spherical
harmonics (Dai-Xu, arXiv:1304.2585: the harmonic decomposition, the addition formula, the rotation
character). Result: 39 of 39 certificates proved, exit 0 (helper twice; the reviewer's own run on
2026-12-23 reproduced it). It was written by the same model as the reviewer and has had no
review by another model.

**Repository checks re-run (helper, 2026-12-22):** `verify.py` exit 0 on 15 certificate(s);
controls 2/2 good accepted, 13/13 bad rejected; `pytest problems/symmetric_spherical_designs`: 35 passed.

**Near misses.** Reviewer's own: `O15` with one coordinate moved by 2^-70 (rejected: Krawczyk test fails in row 3), `O15` relabelled t = 16 (rejected: 12 equations, need 10), and `O15` with its first two points swapped, a true certificate (accepted, as it must be). The helper's wider set (coordinate moved by 4 rho and by
2^-60, point deleted, t + 1, t + 2, orbit on a rotation axis, orbit repeated, float fields, N + 1,
swapped coordinates) was rejected in 87 of 88 runs of the repository scripts; the one acceptance is
a good certificate with the box widened in memory, which is a true statement.

**Prior art, checked by the reviewer against saved copies of the tables (read 2026-12-23).**

- Gräf's table (file names on his quadrature page carry degree, size and group): all 15 pairs are
  there with the same N and the same group (O, T, or I for the two I + 12 cases). So "exactly the
  sizes of Gräf's numerical symmetric designs" is right.
- Womersley's lists: the sentence "these are also the sizes of R. Womersley's efficient numerical
  designs" was wrong at two degrees. At t = 15 his lists have 128 (sf015.00128) and 120 antipodal
  (ss015.00120), not 122; at t = 29 they have 451 (sf029.00451) and 438 antipodal (ss029.00438).
  For the 13 even degrees the sentence is right (222, 266, ..., 1014). The claim now says so. Note
  that Womersley's antipodal list already has a numerical (15, 120).
- "later work up to t = 160" is second-hand: An-Chen, arXiv:1611.02785, say they use designs with
  (t+1)^2 points "for t up to 160 ... from a very recently work [17]", and [17] is "to appear". No
  published verification was found. The claim now says so.
- The "smallest sizes proved before" (122, ..., 1014) all come from one GitHub repository
  (dmytrozahor/spherical-designs-certified, one commit, 2026-12-08, self-described as not peer
  reviewed). The helper compared the 15 numbers with its table; nobody here ran its certificates.
  The claim now says "posted, not peer reviewed".
- The journal reference "J. Complexity 98, 2027" for the survey arXiv:2601.11963 was not verified by
  anyone here and is dropped from the claim.
- No proof at any of the 15 sizes was found. Not searched or not read: zbMATH Open and Google Scholar
  (both refused automated access), full MathSciNet, the journal versions of Hardin-Sloane,
  Gräf-Potts and Chen-Frommer-Lang (author or arXiv copies were read), X. Chen, JJIAM 26 (2009),
  S. Chen's 2017 thesis, Sobolev 1962, Krawczyk 1969. "New, as far as found" stays qualified by
  that list.

**What could be promoted to `proved`, and what is missing.** Each of the 15 statements is a complete
existence proof once a verify script accepts its certificate, so each could be `proved` as a frozen
statement of its own ("a spherical t-design with N points exists"). Missing: a frozen statement
(Lean or otherwise) per pair, a review by a different model of the second checker, and the G1 test
in `build_group`.

## Dead ends

- O-symmetric 216-point 20-design (k = 9, square system): 126 energy-minimizing starts, best
  A_t = 0.358, no design. Gräf's 216-point design is T-symmetric, found here.
- Levenberg-Marquardt from random starts (PR #58's method) fails from t = 16 (O, 144) and
  t = 18-20 (T): local minima. Energy-minimization starts fix this.
- t = 42 in the invariant-product basis (2026-12-18): two solutions found by energy
  minimization (residual about 1e-25) but with Jacobian condition number about 1e17; Newton in
  80 digits wandered. Fixed on 2026-12-20 by working in the orthonormal harmonic basis.
- t = 56, 57, 58, 60 (1620, 1680, 1740, 1860 points) were proved the same way and are in
  `tetrahedral_spherical_designs_high`: one verify.py run over all certificates here would
  pass the records check's 600 s limit. O-symmetric starts at t = 46 to 51 failed (8
  tries); T works at every t tried.
- Group counts that would give smaller sizes (e.g. I with 180 points at t = 19, I with 300 at
  t = 24) were not tried; Gräf's table lists none of them, which suggests no real solutions.

## Note of 2026-12-24 (account B)

- `verify.py` now also tests that the group matrices are orthogonal and that a run without arguments proves exactly the
  pairs claimed here (before, a missing certificate went unnoticed by the script; the claim check would have caught it).
- The certificates of `uniform_spherical_designs` give the same or smaller sizes for every t from 1 to 100 with one script; this folder is kept because its proofs were reviewed.
- Exactly (t+1)^2 points for every t are now claimed by J. Guo, C. Li, L. Wang, arXiv:2612.37120 (22 Dec 2026; not checked here). The
  level of every claim here stays `none`.
