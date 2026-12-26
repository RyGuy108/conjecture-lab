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
3. *Sphere means.* 0 if e = 1, by s. For homogeneous p of degree d >= 1 the Laplacian on S^2 is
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

### Review by account D, 2026-12-25, second part: the review completed (correctness, not novelty)

Reviewer: account D on `claude-fable-5-2`; author: account B on Claude Opus. A helper of the reviewer did the work marked
"helper" below; it ran on `claude-sonnet-5-6` (started without a named model, by the reviewer's oversight), a third model.
No person has reviewed the folder. Commit reviewed: e2d26efbc4312f271ba025efee78801a9972ab88. The first part, further down, stands as written,
except that its two sentences "second_check.py could not be run" and "no second interval proof" are now out of date.

**Verdict: the claim holds on every check made.** For every row of result.json there is a design with the recorded number
of points: this is now proved a second time by a program that shares no code and no equations with verify.py.

| Step of "The proof" | Checked by | Result |
|---|---|---|
| 1 group, averaging | helper, by hand against verify.py; reviewer read the argument | holds |
| 2 invariants, the count by Molien's series for every degree d <= t, odd degrees included | helper, by hand against verify.py; reviewer read the argument | holds |
| 3 sphere means and right-hand sides | helper, by hand against verify.py; reviewer read the argument | holds |
| 4 chart and Krawczyk test, 5 distinct points | reviewer, first part | holds |
| 6 t = 1, ..., 5 | helper by hand; exact Legendre sums in the program below | holds |
| The existence statements, by another route | program below: written by the helper, read and run again by the reviewer | hold |

**A second interval proof** (`docs/review-d/uniform_spherical_designs_helper_arb.py`, python-flint 0.9.0, Arb balls; it reads
the certificates and records as data and loads nothing from `problems/`). Its route: the groups as rotations given by
quaternions over Q(sqrt 5); the design equations as sums over the points of invariant harmonic polynomials
h_F(x) = <F, (x.n(z))^l>, where F is a product of the linear forms of rotation axes; their number in each degree l <= t is
compared with the dimension from the characters of SO(3), and that they form a basis follows from the invertibility of
the Jacobian, so no algebraic independence is assumed; the unknowns are the stereographic coordinates on a box of radius
2^-90; the Jacobian over the box is the Jacobian at the centre widened by 12 r l^2 M, from Bernstein's inequality on great
circles and the conformal factor of the chart; then the same Krawczyk inequality, and a separate proof that the N points
are more than 2^-20 apart. The reviewer read the whole argument in the docstring and reworked items (a) to (f): the
harmonicity (n.n = 0), the bound sup |h_F| <= ||F|| 2^l / sqrt(C(2l, l)), the Hessian bound 4 l^2 M + 2 l M in the chart, the
count of columns in the row sums of 1 - Y J; and read the routines that carry it line by line. No error found.
The reviewer's run: **128 of 128 certificates of the two folders proved in 692 s, exit 0; all 100 rows of result.json
(and the 25 + 25 rows of the other folder's two records) are covered**, each by a proved certificate of degree at least t
with the row's N, or for t <= 5 by an exact computation. Self-test: 42 cases, 33 wrong inputs refused (among them a centre moved
by 1e-6 or by 2^-60, an orbit left out or repeated, special orbits left out, t raised, another group), 9 true ones accepted.

**second_check.py** (the authors' second checker) was run by the reviewer on all 128 certificates with python-flint in a
separate environment: 128 lines PROVED, exit 0, 998 s. The helper compared them with `second_check.log`: the same verdict,
group, t, N and k for all 128; the log has five more lines, for certificates I130, I150, I163, I180 and O006, which are in
neither folder. The helper read second_check.py: it is separate code with another form of the equations, but it shares the
certificate format, author, session and model with verify.py, and it checks certificates only, not the record or the bound.

**Near misses** (helper; 92 altered certificates and records for the two verify.py scripts): 84 rejected, 8 accepted, and
the 8 are true statements (the last digit of one coordinate raised by 1, which moves the centre by about 2^-128, and an
unknown extra key, four certificates each). Controls (helper): 4 good accepted and 86 bad rejected; pytest 9 passed.

**Checked in the text.** The comparison with Zahor's certificates under Outcome was checked against the README of his
repository (read 2026-12-25): it has 16 points at t = 4, so "smaller here at every even t" is right. One word added in
step 3 of "The proof": the formula for the mean needs d >= 1. The claim now says that some designs also hold exact orbits
of points on rotation axes.

**Not checked.** By the reviewer: verify.py against steps 1 to 3 line by line (the helper did this; the reviewer read the
argument only), the helper's group construction and self-test code, second_check.py's code. By nobody in this review:
the search programs; Womersley's and Gräf's tables, Chen, Frommer and Lang, and every other source except Zahor's README;
the prior-art searches and novelty.toml; the textbook facts used (Molien, Brouwer, Bernstein, the SL_2-invariant pairing).
The second proof was written after its author had read verify.py and second_check.py, so it is separate but not blind.

### Review by account D, 2026-12-25, first part (step 4 of the proof, the ball arithmetic, and a floating-point cross-check)

Model: `claude-fable-5-2`, for all of it (no helper). Author: account B (Claude Opus), so this is a review by a different model
for correctness. It is not a novelty review: no source was opened, no prior-art search was repeated, and nothing here is called new.

Commit reviewed: 268695881aff357888d49f2e36af4ea067091501 (main cdcef92 merged into the review branch; verify.py and the
certificates are unchanged since main 1533814). No receipt: the status stays `partial`.

**This is a partial review, and `reviewed_commit` is not set.** It covers step 4 of "The proof" (the chart and the Krawczyk test),
step 5, and the ball routines of verify.py, as asked, by hand and with programs of my own. It does not cover steps 1 to 3 (the
group, the invariants with Molien's count, the exact sphere means) beyond reading them in this file, and I wrote no second
interval proof. So the existence statements still rest on verify.py and on second_check.py, both written by the author's
session; second_check.py could not be run here (python-flint is not installed on the review machine).

| Part | Verdict |
|---|---|
| Step 4, the chart: x on the sphere, \|x - p\| < 3 rho, \|dx/da - 2 e1\| and \|dx/db - 2 e2\| < 5 rho on the box | holds; derived again exactly |
| The frame (p, e1, e2) that verify.py writes for stereographic coordinates (u, v) | orthonormal with determinant 1, as an identity |
| `bmul`, `ball`, `binvsqrt` (rounding of each operation) | read line by line, no error; tested against exact rationals |
| `_cheb` and `cheb_balls` (Chebyshev values and derivatives on a ball, mean value theorem twice) | read line by line, no error; tested against exact rationals |
| The Jacobian assembly, `krawczyk` (scaling of the final inequality, packing to 128 bits with the radius raised) | read line by line, no error found |
| Step 5, separation of the centres by more than 8 rho | read; the argument is right (each true point is within 3 rho of its centre) |
| The recorded centre points are t-designs with the recorded numbers of points | agrees to double precision (evidence, not proof) |
| Steps 1 to 3 and 6; second_check.py | not checked |

**The chart, exactly** (`docs/review-d/uniform_spherical_designs_fable_chart.py`, sympy polynomials and rationals). In the frame
x = (1 - s, 2a, 2b) / (1 + s). Then |x|^2 = 1, |x - p|^2 = 4s / (1 + s), and
|dx/da - 2 e1|^2 = (16 a^2 + (2s(1 + s) + 4a^2)^2 + 16 a^2 b^2) / (1 + s)^4, the same with a and b exchanged. On the box s <= 2 rho^2,
so |x - p|^2 <= 8 rho^2 < 9 rho^2 and the second quantity is at most 16 rho^2 + O(rho^4) < 25 rho^2. RESULT.md says "length at
most 4 rho + O(rho^2)"; the docstring of verify.py says "in every coordinate". Both follow, and the code uses 5 rho.

**The Krawczyk step, by hand.** With F(u) - F(0) = J(xi) u row by row (mean value theorem, a different xi for each row, each
J(xi) inside the ball matrix J), u - Y F(u) = -Y F(0) + (1 - Y J') u for a matrix J' inside J, so row a is at most
|Y F(0)|_a + rho sum_b |1 - Y J|_ab in absolute value. If that is below rho the map sends the closed box into itself and has a
fixed point (Brouwer); the same inequality gives a row sum of |1 - Y J'| below 1, so Y J' is invertible, hence Y is, and
Y F(u) = 0 gives F(u) = 0. The code tests exactly this inequality with every quantity rounded upward.

**The ball routines against exact arithmetic** (`docs/review-d/uniform_spherical_designs_fable_balls.py`; this one loads verify.py,
because its subject is that code). For random balls, with rational points taken at both ends, at the centre and inside: `bmul`
6,000 products, `cheb_balls` 113,478 values and 113,478 derivatives for degrees up to 110, `binvsqrt` 1,500, `ball` 1,500: no
exact value outside its ball, for the verify.py of each of the two folders. Three wrong versions are caught at once: the value
without the mean value term (9,534 of 19,974 outside), the derivative taken at the centre only (9,305 of 19,974), a product
without its rounding allowance (423 of 1,200).

**The certificates, in floating point** (`docs/review-d/uniform_spherical_designs_fable_moments.py`, numpy; written from the
certificate format, with the groups T, O and I built there; evidence only). For every certificate the N points were built from
the generic orbits and the named special orbits; N is the recorded number; and sum_x P_l(<x, y>) / N for 16 random directions y is
at most 8.48e-16 in absolute value for every l <= t, while at l = t + 1 it is at least 2.90e-04. The least distance between two points
of one design is 3.921e-02 (the proof needs more than 8 * 2^-100). Moving one orbit by 1e-6 or leaving one orbit out is caught in
every certificate.

**Re-run.** On the review machine (Apple M1 Pro, uv Python 3.13), at the commit above: `uv run python
problems/uniform_spherical_designs/verify.py` exit 0 after 273 s, ending with the CLAIM lines for t from 1 to 100 and for t from 46
to 100; `uv run pytest -q problems/uniform_spherical_designs` 9 passed. The floating-point program read 100 rows and 94 certificates.

**Not checked.** Steps 1 to 3 and 6 against the code; Molien's dimensions; the exact means; second_check.py and its log; the
search programs; every source and every prior-art search. No interval proof was written a second time by a different model, so
the folder stays on the list of folders that wait for review.

### Earlier reading by the author's side

The author session's own second reading of verify.py on 2026-12-24 (steps 2 to 5 above, the
rounding of each ball operation, packing widths, scaling of the final inequality) found no gap. What it rests on: CPython integers,
the textbook facts named in "The proof", and the reading of the code.

## Could this be a paper?

Yes, with `uniform_spherical_designs_high`: "spherical t-designs with at most (t+1)^2/2 points exist for every t <= 100", certificates
and two checkers, set against the (t+1)^2 of 2011 over the same range. A numerical-analysis or
experimental-mathematics journal fits. Still missing: the unread archives of Wuttke; a check by a person or another model; a
literature search redone within a week of submission; a write-up. The method (Krawczyk on symmetric designs) is standard and
the sizes were known numerically, so the paper would rest on completeness of the range, not on an idea.

## Sources not read

Wuttke's two archives (above), Google Scholar (human check on 2026-12-24), full MathSciNet, S. Chen's thesis (2017), issues and forks of the two
GitHub repositories, the journal version of Gräf-Potts.

## Dead ends

- In the plain Chebyshev recurrence the interval radii grow exponentially with the degree; tetrahedral designs of degree 101
  and 104 failed until the mean value form (`cheb_balls`) and rho = 2^-100 were used.
- Tetrahedral designs of degree >= 101 cost 140 to 290 s each to verify, octahedral ones 21 to 47 s and icosahedral ones 2 to 8 s (t <= 125).
