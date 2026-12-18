# Result: Rigorous spherical t-designs on S^2 at Gräf's symmetric sizes for t >= 15

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Spherical t-designs on S^2 exist with N points for (t, N) = (15, 120), (20, 216), (22, 264),
(24, 312), (26, 360), (28, 420), (29, 432), (30, 480), (32, 540), (34, 612), (36, 684),
(38, 756), (40, 840), (44, 1008): the sizes of Gräf's numerical symmetric designs, each smaller than
the smallest size proved before (122, 222, 266, 314, 366, 422, 438, 482, 546, 614, 686, 762,
842, 1014). Designs for t = 20, 28, 32, 36, 38 are k orbits of the chiral tetrahedral group T
(N = 12k); t = 29 and 34 are k orbits of the chiral icosahedral group I plus the 12
icosahedron vertices (N = 60k + 12, k = 7 and 10); the others are orbits of the chiral
octahedral group O (N = 24k). Certificates: `certificates/<G><t>.json`.

t = 29 is an odd degree: 432 points against 438 proved before. The 612-point 34-design is
not a 35-design (checked numerically).

Not done: t = 42 (924, T). The energy-minimization search found two numerical solutions
(residual about 1e-25, minimum distance about 0.09-0.10), but their Jacobians have
condition number about 1e17, so Newton in 80 digits does not settle and the Krawczyk test
cannot run. A damped high-precision refinement, or a better-scaled invariant basis, may fix
this. Nothing about minimality.

## How it was checked

- `uv run python problems/symmetric_spherical_designs/verify.py` re-checks all certificates
  (about 30 s; see the docstring for the method). Controls: `controls/verify/good` (2 files)
  and `controls/verify/bad` (13 files: moved point, repeated or missing orbit, wrong group,
  degree, size or denominator, float coordinate, random points, unknown group, and three
  icosahedral ones: vertices left out, a moved point, I data labelled O).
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
- Group counts that would give smaller sizes (e.g. I with 180 points at t = 19, I with 300 at
  t = 24) were not tried; Gräf's table lists none of them, which suggests no real solutions.
