# Result: Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 56 <= t <= 60

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What is new:** the computer-assisted existence proofs, not the point counts. Gräf's numerical symmetric designs have exactly 1620, 1740 and 1860 points at t = 56, 58 and 60; Womersley's numerical antipodal designs have 1656 points at t = 57, fewer than ours. The
smallest proved sizes found before are (t+1)^2 = 3249, 3364, 3481 and 3721 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 1620, 1680, 1740 and 1860 points for t = 56, 57, 58
and 60, each k generic orbits of the chiral tetrahedral group T (k = 135, 140, 145, 155).
The smallest proved sizes found before are (t+1)^2 = 3249, 3364, 3481, 3721. t = 57 is an
odd degree. Certificates: `certificates/T<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/tetrahedral_spherical_designs_high/verify.py` re-checks all four
  certificates (61, 65, 70 and 89 s on the author's machine; about 5 min in all). Controls
  in `controls/verify/` are copies of the symmetric problem's (2 good, 13 bad).
- `uv run python problems/tetrahedral_spherical_designs_high/search.py t 8 S` with seed
  S = 1000 + t found and certified them, first passing start 0 for t = 56 and 57, 1 for 58,
  4 for 60 (each start 1.5 to 3 min; search-side Krawczyk test 8 to 13 min). The search-side
  test (mpmath.iv, 400 bits, box 2^-90 in stereographic coordinates) passed before each
  certificate was written. Jacobian condition numbers in the harmonic basis: 2707, 1381, 632,
  964.
- `uv run pytest problems/tetrahedral_spherical_designs_high`.
- These four were first added to `symmetric_spherical_designs` (PR #92); its records check
  then ran its one verify.py over 29 certificates and hit the lab's 600 s limit per verify
  run, so they moved here.

## Review

None yet. Status stays `partial` until the other account (or Ryan) reviews.

## Dead ends

- O-symmetric starts at t = 46 to 51 failed in `symmetric_spherical_designs` (8 tries); not
  retried here.
