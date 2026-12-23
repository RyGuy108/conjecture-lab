# Result: Rigorous icosahedral spherical t-designs on S^2 at about t^2/2 points for t = 47, 55, 61

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What is new:** the computer-assisted existence proofs, not the point counts. Womersley's numerical antipodal designs have 1130, 1542 and 1894 points at t = 47, 55 and 61, fewer than ours. The
smallest proved sizes found before are (t+1)^2 = 2304, 3136 and 3844 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 1152, 1572 and 1932 points for t = 47, 55 and 61, each
k generic orbits of the chiral icosahedral group I plus the 12 icosahedron vertices
(k = 19, 26, 32). The smallest proved sizes found before are (t+1)^2 = 2304, 3136, 3844. All
three are odd degrees. Certificates: `certificates/I<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/icosahedral_spherical_designs_odd/verify.py` re-checks all three
  certificates (61, 94 and 134 s on the machine used here). Controls in `controls/verify/`
  are copies of the symmetric problem's (2 good, 13 bad, four of them icosahedral).
- `uv run python problems/icosahedral_spherical_designs_odd/search.py t 12 t` (seed t) found
  and certified them, first passing start 1 for t = 47 and 55, 0 for 61 (each start 1 to
  3 min; search-side Krawczyk test 1.5 to 2.5 min). t = 47 was re-run with the committed
  script to confirm. Jacobian condition number in the harmonic basis at t = 47: 86.
- `uv run pytest problems/icosahedral_spherical_designs_odd`.

## Review

None yet. Status stays `partial` until the other account (or Ryan) reviews.

## Dead ends

- t = 61 with T (1920 points, 160 orbits): 6 starts reached no design; the I design at 1932
  points is recorded instead.
- t = 45, 51, 59: the I-system is not square with the 12 vertices only (odd count); other
  fixed orbits (20 or 30 points) were not tried. O at t = 51 and 55 failed earlier
  (`symmetric_spherical_designs`, Dead ends).
