# Result: Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 62 <= t <= 64

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What is new:** the computer-assisted existence proofs, not the point counts. Gräf's numerical symmetric designs have exactly 1980 and 2112 points at t = 62 and 64. The
smallest proved sizes found before are (t+1)^2 = 3969 and 4225 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 1980 and 2112 points for t = 62 and 64, each k
generic orbits of the chiral tetrahedral group T (k = 165 and 176). The smallest proved
size found before is (t+1)^2 = 3969 and 4225.
Certificates: `certificates/T<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/tetrahedral_spherical_designs_62_64/verify.py` re-checks all certificates
  (137 s and 193 s on the machine used here). Controls in `controls/verify/` are copies of
  `symmetric_spherical_designs`' (2 good, 13 bad).
- `uv run python problems/tetrahedral_spherical_designs_62_64/search.py t 8 S` with seed S = 1000 + t found
  and certified them (first passing start: 2 for t = 62; 0 for t = 64). The search-side Krawczyk test
  (mpmath.iv, 400 bits, box 2^-90 in stereographic coordinates) passed before each
  certificate was written (16 min and 19 min).
- `uv run pytest problems/tetrahedral_spherical_designs_62_64`.

## Review

None yet. Status stays `partial` until the other account (or Ryan) reviews.

## Dead ends

- t = 61 with T (1920 points): 6 starts reached no design (`icosahedral_spherical_designs_odd`
  has t = 61 with I, 1932 points).
