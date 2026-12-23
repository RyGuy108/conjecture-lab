# Result: Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 46 <= t <= 50

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What is new:** the computer-assisted existence proofs, not the point counts. Gräf's numerical symmetric designs have exactly 1104, 1200 and 1296 points at t = 46, 48 and 50; Womersley's numerical antipodal designs have 1228 points at t = 49, fewer than ours. The
smallest proved sizes found before are (t+1)^2 = 2209, 2401, 2500 and 2601 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 1104, 1200, 1248 and 1296 points for t = 46, 48, 49 and 50, each
k generic orbits of the chiral tetrahedral group T (k = 92, 100, 104 and 108). The smallest
proved sizes found before are (t+1)^2 = 2209, 2401, 2500 and 2601. t = 49 is an odd degree.
Certificates: `certificates/T<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/tetrahedral_spherical_designs_46_50/verify.py` re-checks all certificates (34 s, 35 s, 42 s and 52 s on
  the machine used here). Controls in `controls/verify/` are copies of the symmetric
  problem's (2 good, 13 bad).
- `uv run python problems/tetrahedral_spherical_designs_46_50/search.py t 8 S` with seed S = 1000 + t (first passing
  start: 3 for t = 46; 0 for t = 48; 0 for t = 49; 1 for t = 50). The search-side Krawczyk test (mpmath.iv,
  400 bits, box 2^-90 in stereographic coordinates) passed before each certificate was
  written.
- `uv run pytest problems/tetrahedral_spherical_designs_46_50`.
- History: proved and merged in `symmetric_spherical_designs` (PR #89, 2026-12-20). That
  problem's single verify run over 29 certificates then took about 600 s on CI and timed out
  twice (main at 9bb3f73, PR #107), so these certificates moved here unchanged.

## Review

None yet. Status stays `partial` until the other account (or Ryan) reviews.

## Dead ends

- O-symmetric starts at t = 46 to 51 failed (8 tries; `symmetric_spherical_designs`).
