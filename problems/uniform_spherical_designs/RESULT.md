# Result: Spherical t-designs on S^2 with at most (t+1)^2/2 points for every t from 1 to 100

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

For every t = 1..100 there is a spherical t-design on S^2 with N(t) <= (t+1)^2/2 points. The table gives t: N(t)
and the symmetry group (T, O or I) of the design; equality holds at
t = 1, 11, 23, 35, 59, 83 and 95.

| | | | | | | | | | |
|---|---|---|---|---|---|---|---|---|---|
| 1: 2 (antipodal pair) | 2: 4 (tetrahedron) | 3: 6 (octahedron) | 4: 12 (icosahedron) | 5: 12 (icosahedron) | 6: 24 (O) | 7: 24 (O) | 8: 36 (T) | 9: 48 (O) | 10: 60 (T) |
| 11: 72 (I) | 12: 84 (T) | 13: 96 (T) | 14: 108 (T) | 15: 120 (O) | 16: 144 (T) | 17: 156 (T) | 18: 180 (T) | 19: 198 (O) | 20: 216 (T) |
| 21: 240 (O) | 22: 264 (O) | 23: 288 (O) | 24: 312 (O) | 25: 336 (O) | 26: 360 (O) | 27: 384 (O) | 28: 420 (T) | 29: 432 (I) | 30: 480 (O) |
| 31: 504 (O) | 32: 540 (T) | 33: 576 (O) | 34: 612 (I) | 35: 648 (O) | 36: 684 (T) | 37: 720 (O) | 38: 756 (T) | 39: 792 (I) | 40: 840 (O) |
| 41: 876 (T) | 42: 924 (T) | 43: 960 (I) | 44: 1008 (O) | 45: 1056 (O) | 46: 1104 (O) | 47: 1140 (I) | 48: 1200 (O) | 49: 1248 (O) | 50: 1296 (O) |
| 51: 1344 (O) | 52: 1404 (T) | 53: 1440 (I) | 54: 1512 (I) | 55: 1560 (I) | 56: 1620 (I) | 57: 1680 (I) | 58: 1740 (I) | 59: 1800 (I) | 60: 1860 (I) |
| 61: 1920 (I) | 62: 1980 (I) | 63: 2040 (I) | 64: 2100 (I) | 65: 2160 (I) | 66: 2244 (T) | 67: 2304 (O) | 68: 2376 (O) | 69: 2448 (O) | 70: 2520 (I) |
| 71: 2580 (I) | 72: 2664 (O) | 73: 2736 (O) | 74: 2808 (O) | 75: 2880 (I) | 76: 2964 (T) | 77: 3036 (T) | 78: 3120 (I) | 79: 3180 (I) | 80: 3276 (T) |
| 81: 3360 (I) | 82: 3444 (T) | 83: 3528 (O) | 84: 3600 (I) | 85: 3696 (O) | 86: 3780 (I) | 87: 3864 (O) | 88: 3960 (I) | 89: 4020 (I) | 90: 4140 (I) |
| 91: 4224 (O) | 92: 4320 (I) | 93: 4416 (O) | 94: 4500 (I) | 95: 4608 (O) | 96: 4704 (O) | 97: 4800 (I) | 98: 4896 (O) | 99: 4980 (I) | 100: 5100 (I) |

At t = 6 the design is the 7-design with 24 points, at t = 4 the icosahedron.

Compared with other work (sizes only):

- Zahor's posted certificates, t <= 45: smaller here at every even t (by 2 or 6 points for t >= 8) and at t = 3, 5, 7, 15 and 29, equal at
  t = 9 and 17, larger at the other odd t from 11 on. So this is **not** the smallest proved size for each t.
- Womersley's numerical designs: smaller here at every even t from 8 to 100; larger at most odd t, where his antipodal
  designs have 2 to 46 points fewer (they are about t/2 below the bound).
- Gräf's numerical table (the entries read): the same size at nearly every even t listed; at t = 64, 84 and 94 ours has 12
  points fewer (2100, 3600, 4500 against 2112, 3612, 4512). Whether other tables have these sizes was not checked.
- The older folders of this repository with t >= 46: same sizes or larger ones (47, 53, 55, 61 and 64 are smaller here).

Not claimed: that any size is least; anything for t > 100 (see `uniform_spherical_designs_high`); uniqueness.

Remark (a count, not an existence statement). With E_G(t) the number of independent nonconstant G-invariant harmonics of
degree <= t, k generic orbits have 2k free coordinates against E_G(t) equations, which suggests
N_G(t) = |G| ceil(E_G(t)/2) points. |G| E_G(t) - (t+1)^2 depends only on t mod 60, and 120 more in t changes E_G(t) by an even
number for all three groups, so N_G(t) - (t+1)^2/2 has period 120 in t; by computer (t <= 299) the least of N_T, N_O, N_I is at most
(t+1)^2/2. So the same method might reach (t+1)^2/2 at every t, one certificate at a time; but at t = 11, 19, 24, 29,
34, 39 and 54 the design found here has 12 or 18 points more than this count.

## The proof

For a certificate (group G, degree t, k rational points p_i on S^2, special orbits):

1. *Group.* verify.py builds G by closure from two generators over Q(sqrt 5) and tests |G|, g g^T = 1, det g = 1 and closure.
   For a G-invariant set X the average over X of p equals that of its G-average, and so does the sphere mean. So X is
   a t-design as soon as the design equations hold for G-invariant polynomials of degree <= t.
2. *Invariants.* r2 = x^2+y^2+z^2, g1, g2, h are invariant under the generators (exact polynomial identities). An
   orthogonal map s outside G fixes g1, g2 and changes the sign of h. The Jacobian of (r2, g1, g2) is nonzero at one point, so
   these are algebraically independent; applying s to a linear relation separates the products without h from those with h. So
   the products r2^a g1^b g2^c h^e (e = 0, 1) are linearly independent. In every degree d <= t their number is
   compared with Molien's dimension, computed from the matrices; it is equal, so they are a basis. On S^2 r2 = 1.
   Replacing g1^b g2^c by T_b(g1) T_c(g2) (Chebyshev) is triangular with nonzero diagonal and only uses products of
   lower degree, so together with 1 the functions q = T_b(g1) T_c(g2) h^e of weighted degree <= t span the same space.
3. *Sphere means.* 0 if e = 1, by s. For homogeneous p of degree d the Laplacian on S^2 is
   Lap p - d(d+1) p, with mean 0, so mean(p) = mean(Lap p) / (d(d+1)). Lap(g1^b g2^c) is a combination of lower products by
   exact identities for Lap g_i and grad g_i . grad g_j. Four means are compared with the monomial formula.
4. *Existence.* Chart x(a,b) = ((1-s)p + 2a e1 + 2b e2)/(1+s), s = a^2+b^2, with an exact orthonormal frame, always on
   S^2. On |a|, |b| <= rho = 2^-100: |x - p| <= 2 sqrt(s) < 3 rho, and dx/da - 2 e1 has length at most 4 rho + O(rho^2) < 5 rho,
   likewise for b. J is an interval matrix that contains the Jacobian of the system F at every point of the box (values
   and gradients evaluated on the enlarged ball around p). If |Y F(0)|_a + rho sum_b |1 - Y J|_ab < rho for
   every row a, then u -> u - Y F(u) maps the box into itself (mean value theorem row by row), so it has a fixed point (Brouwer);
   ||1 - Y J|| < 1 makes Y invertible, so F = 0 there. Y may be any matrix. Unknowns in excess of the equations are held at 0.
5. *N points.* Each true point is within 3 rho of its centre, and all centres (orbits and special points) are pairwise more
   than 8 rho apart (tested), so the N = |G| k + (special) points are distinct.
6. t = 1..5: the antipodal pair, tetrahedron, octahedron, icosahedron, by exact moments.

Rounding: numbers are balls (m, r) over 2^256 in Python integers; each product adds 2 units for its two floors; J is
rounded to 128 bits with its radius raised by 2 units; the rest of the test is exact integer arithmetic.

## How it was checked

- `uv run python problems/uniform_spherical_designs/verify.py`: all rows, exit 0, about 200 s on one core.
  Controls: 4 good (single certificates), 86 bad (moved by 2^-60 and 2^-77, dropped, repeated and re-represented orbits, points on
  axes, degree + 1 and + 2, wrong group, size and denominator, k = 0, empty and malformed files, records with a missing row, a
  wrong size, a design of too low degree, an extra row that reuses a design, a broken bound).
- Second checker, `second_check.py` (Arb balls, python-flint; other groups construction, zonal functions sum_g P_l(<g a, x>) instead of
  the generators, completeness from SO(3) characters and nonzero Gram determinants, another chart, box 2^-80,
  separation of all points in 64-bit integers): every certificate proved, 2026-12-24, 0.1 to 142 s each (up to 330 s for those of the second folder)
  (`second_check.log`). It was written in the same session as verify.py, by the same model.
- A floating-point check of all degree 1..t averages over the N centre points agreed (evidence only).
- `uv run pytest problems/uniform_spherical_designs`.

## Review

None by another account or model. The author session's own second reading of verify.py on 2026-12-24 (steps 2 to 5 above, the
rounding of each ball operation, packing widths, scaling of the final inequality) found no gap. What it rests on: CPython integers,
the textbook facts named in "The proof", and the reading of the code.

## Could this be a paper?

Yes, with `uniform_spherical_designs_high`: "spherical t-designs with at most (t+1)^2/2 points exist for every t <= 100", certificates
and two checkers, set against the (t+1)^2 of 2011 over the same range. A numerical-analysis or
experimental-mathematics journal fits. Still missing: the unread archives of Wuttke; a check by a person or another model; a
literature search redone within a week of submission; a write-up. The method (Krawczyk on symmetric designs) is standard and
the sizes were known numerically, so the paper would rest on completeness of the range, not on an idea.

## Sources not read

Wuttke's two archives (above), Google Scholar (human check on 2026-12-24), full MathSciNet, OEIS, S. Chen's thesis (2017), issues and forks of the two
GitHub repositories, the journal version of Gräf-Potts.

## Dead ends

- In the plain Chebyshev recurrence the interval radii grow exponentially with the degree; tetrahedral designs of degree 101
  and 104 failed until the mean value form (`cheb_balls`) and rho = 2^-100 were used.
- Tetrahedral designs of degree >= 101 cost 140 to 290 s each to verify, octahedral ones 21 to 47 s and icosahedral ones 2 to 8 s (t <= 125).
