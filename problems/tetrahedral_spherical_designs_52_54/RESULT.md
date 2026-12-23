# Result: Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 52 <= t <= 54

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What is new:** the computer-assisted existence proofs, not the point counts. Gräf's numerical symmetric designs have exactly 1404 and 1512 points at t = 52 and 54; Womersley's numerical antipodal designs have 1434 points at t = 53, fewer than ours. The
smallest proved sizes found before are (t+1)^2 = 2809, 2916 and 3025 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 1404, 1452 and 1512 points for t = 52, 53 and 54, each
k generic orbits of the chiral tetrahedral group T (k = 117, 121 and 126). The smallest
proved sizes found before are (t+1)^2 = 2809, 2916 and 3025. t = 53 is an odd degree.
Certificates: `certificates/T<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/tetrahedral_spherical_designs_52_54/verify.py` re-checks all certificates (59 s, 65 s and 74 s on
  the machine used here). Controls in `controls/verify/` are copies of the symmetric
  problem's (2 good, 13 bad).
- `uv run python problems/tetrahedral_spherical_designs_52_54/search.py t 8 S` with seed S = 1000 + t (first passing
  start: 1 for t = 52; 2 for t = 53; 1 for t = 54). The search-side Krawczyk test (mpmath.iv,
  400 bits, box 2^-90 in stereographic coordinates) passed before each certificate was
  written.
- `uv run pytest problems/tetrahedral_spherical_designs_52_54`.
- History: proved and merged in `symmetric_spherical_designs` (PR #89, 2026-12-20). That
  problem's single verify run over 29 certificates then took about 600 s on CI and timed out
  twice (main at 9bb3f73, PR #107), so these certificates moved here unchanged.

## Review

None yet. Status stays `partial` until the other account (or Ryan) reviews.

## Dead ends

- O-symmetric starts at t = 46 to 51 failed (8 tries; `symmetric_spherical_designs`).
