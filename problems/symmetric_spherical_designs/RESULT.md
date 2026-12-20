# Result: Rigorous spherical t-designs on S^2 at Gräf's symmetric sizes for t >= 15

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Spherical t-designs on S^2 exist with N points for (t, N) = (15, 120), (20, 216), (22, 264),
(24, 312), (26, 360), (28, 420), (29, 432), (30, 480), (32, 540), (34, 612), (36, 684),
(38, 756), (40, 840), (42, 924), (44, 1008): the sizes of Gräf's numerical symmetric designs, each smaller than
the smallest size proved before (122, 222, 266, 314, 366, 422, 438, 482, 546, 614, 686, 762,
842, 926, 1014). Designs for t = 20, 28, 32, 36, 38, 42 are k orbits of the chiral tetrahedral group T
(N = 12k); t = 29 and 34 are k orbits of the chiral icosahedral group I plus the 12
icosahedron vertices (N = 60k + 12, k = 7 and 10); the others are orbits of the chiral
octahedral group O (N = 24k). Certificates: `certificates/<G><t>.json`.

Beyond the table (added 2026-12-20): T-symmetric t-designs exist with N = 1104, 1200, 1248,
1296, 1404, 1452, 1512 points for t = 46, 48, 49, 50, 52, 53, 54 (k = 92 to 126 T-orbits).
The smallest proved size found for these t is (t+1)^2 = 2209 to 3025, so these about halve
it. t = 49 and 53 are odd degrees. Jacobian condition numbers in the harmonic basis are 400 to
1700.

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
- t = 46 to 54: `uv run python problems/symmetric_spherical_designs/search_harmonic.py T t 8 S`
  with seed S = 1000 + t (first passing start: 3 for t = 46, 0 for 48 and 49, 1 for 50, 52
  and 54, 2 for 53; each start 10 s to 3 min, search-side Krawczyk 2 to 4 min).
  verify.py takes 34 s (t = 46) to 74 s (t = 54) each.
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

None yet. Status stays `partial` until the other account (or Ryan) reviews.

## Dead ends

- O-symmetric 216-point 20-design (k = 9, square system): 126 energy-minimizing starts, best
  A_t = 0.358, no design. Gräf's 216-point design is T-symmetric, found here.
- Levenberg-Marquardt from random starts (PR #58's method) fails from t = 16 (O, 144) and
  t = 18-20 (T): local minima. Energy-minimization starts fix this.
- t = 42 in the invariant-product basis (2026-12-18): two solutions found by energy
  minimization (residual about 1e-25) but with Jacobian condition number about 1e17; Newton in
  80 digits wandered. Fixed on 2026-12-20 by working in the orthonormal harmonic basis.
- Found and proved by both checkers locally but not added, to keep CI under its 60-minute
  limit (pytest took 37 minutes with t <= 44): t = 56, 57, 58 (1620, 1680, 1740 points). t = 60
  (1860) found numerically, not yet certified. O-symmetric starts at t = 46 to 51 failed (8
  tries); T works at every t tried.
- Group counts that would give smaller sizes (e.g. I with 180 points at t = 19, I with 300 at
  t = 24) were not tried; Gräf's table lists none of them, which suggests no real solutions.
