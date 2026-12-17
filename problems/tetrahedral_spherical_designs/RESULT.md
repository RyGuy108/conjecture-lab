# Result: Rigorous existence of the smallest known spherical t-designs on S^2 (even t)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Spherical t-designs on S^2 exist with **36 points for t = 8, 60 for t = 10, 84 for t = 12,
108 for t = 14, 144 for t = 16 and 180 for t = 18**, the sizes of the numerically best known
designs (Hardin-Sloane 1996, Gräf). The previous smallest proved sizes found were 42, 62, 86,
114, 146, 182 (dmytrozahor/spherical-designs-certified, Dec 2026). Also t = 17 with 156 points, which
was already proved. Each design is k orbits of the chiral tetrahedral group (N = 12k), and
each is the unique solution of the design equations in a box of half-width 2^-80 around
the certificate's rational points. Nothing here shows these sizes are the smallest possible.

| t | N | orbits | min distance (approx.) |
|---|---|---|---|
| 8 | 36 | 3 | 0.566 |
| 10 | 60 | 5 | 0.437 |
| 12 | 84 | 7 | 0.341 |
| 14 | 108 | 9 | 0.322 |
| 16 | 144 | 12 | 0.261 |
| 17 | 156 | 13 | 0.257 |
| 18 | 180 | 15 | 0.224 |

## How it was checked

- `uv run python problems/tetrahedral_spherical_designs/verify.py` (exit 0, about 2.5 min):
  for each certificate, the invariant basis check (exact Molien counts and rank modulo
  2^31 - 1), the Krawczyk test in Cartesian coordinates with exact rational residuals and
  integer interval Jacobians (Y is the exact rational inverse of the midpoint Jacobian,
  rounded to integers over 2^60; no floating point anywhere), and exact pairwise
  distinctness of all 12k points.
  Controls: 2 good, 8 bad (moved point, wrong degree, wrong size, float coordinate, missing
  orbit, repeated orbit, wrong denominator, not a design).
- `search.py` ran its own Krawczyk test (mpmath.iv, 400 bits, in (u, v)) before writing
  each certificate. Runs on 2026-12-17: `search.py 8 6 1`, `12 6 1`, `14 6 1` (first
  trial each); t = 10, 16, 17 from earlier runs of the same solver with random Gaussian
  starts, re-certified by `search.certify`. `search.py 10 20 1` and `16 20 1` with the
  current code also find designs (60 points at trial 4; a different 144-point design with
  min distance 0.246 at trial 0). t = 18: `search.py 18 300 11`, certified at trial 172
  (about 170 starts; most end at local minima, see Dead ends).

## Review

An independent checker session (same model, own code, 2026-12-17, at the commit before
the t = 18 certificate and the float-free rewrite of Y) re-derived the Molien series, fuzzed
the interval class, re-solved every design from scratch in the full monomial moment system
to residual 1e-108 within 1e-77 of each certificate, and rejected 12 adversarial
certificates: PASS.

## Dead ends

- t = 18 (N = 180): most random starts end at local minima of the residual (largest
  component about 4e-8, smallest singular value about 1.5e-6; Gauss-Newton in 60-digit
  arithmetic does not reduce it), so they are not near solutions. About 1 start in 170
  reached a true solution. t = 20 (N = 216): only local minima so far.
- Starts spread by repulsion alone reach a non-solution at t = 10 (residual 1e-7) on every
  trial; plain Gaussian starts in (u, v) do better, so search.py alternates the two.
- Odd t other than 17: the T-system is square only when the number of invariant products
  is even; t = 15 and 29 need the octahedral and icosahedral groups.
