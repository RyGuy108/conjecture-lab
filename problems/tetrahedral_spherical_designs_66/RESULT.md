# Result: Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for t = 66

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What is new:** the computer-assisted existence proofs, not the point counts. Gräf's numerical symmetric designs have exactly 2244 points at t = 66. The
smallest proved sizes found before are (t+1)^2 = 4489 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 2244 points for t = 66, each k
generic orbits of the chiral tetrahedral group T (k = 187). The smallest proved
size found before is (t+1)^2 = 4489.
Certificates: `certificates/T<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/tetrahedral_spherical_designs_66/verify.py` re-checks all certificates
  (200 s on the machine used here). Controls in `controls/verify/` are copies of
  `symmetric_spherical_designs`' (2 good, 13 bad).
- `uv run python problems/tetrahedral_spherical_designs_66/search.py t 8 S` with seed S = 1000 + t found
  and certified them (first passing start: 1 for t = 66). The search-side Krawczyk test
  (mpmath.iv, 400 bits, box 2^-90 in stereographic coordinates) passed before each
  certificate was written (19 min).
- `uv run pytest problems/tetrahedral_spherical_designs_66`.

## Review

None yet. Status stays `partial` until the other account (or Ryan) reviews.

## Dead ends

- none recorded for t = 66.
