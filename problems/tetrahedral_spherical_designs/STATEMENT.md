# Rigorous existence of the smallest known spherical t-designs on S^2 (even t)

- **Field:** math
- **Source:** R. H. Hardin and N. J. A. Sloane, "McLaren's Improved Snub Cube and Other New
  Spherical Designs in Three Dimensions", Discrete Comput. Geom. 15 (1996) 429-441
  (http://neilsloane.com/doc/snub.pdf); M. Gräf's table of numerically computed designs
  (TU Chemnitz, "Spherical designs on S^2"); the existence question for those sizes is
  listed as open in the Jan 2026 survey arXiv:2601.11963.
- **Added:** 2026-12-17

## Statement

A spherical t-design on S^2 is a finite set X of points on the unit sphere such that the
average over X of every polynomial of degree at most t equals its average over S^2.
For t = 8, 10, 12, 14, 16, 18, prove that a spherical t-design with
N = 36, 60, 84, 108, 144, 180 points exists (the smallest sizes known numerically: Hardin-Sloane
1996 for t <= 12, their library and Gräf's table for t <= 18). Also t = 17, N = 156 (the size in Gräf's table;
already proved by others, see below).

Each design proved here is a union of k orbits of size 12 of the chiral tetrahedral rotation
group T (cyclic permutations of (x, y, z) combined with an even number of sign changes),
N = 12k.

## Literature check

- **Searches:** 2026-12-17. Web search (standard and extended): "rigorous computer-assisted
  proof spherical t-design tetrahedral symmetry interval arithmetic Hardin Sloane sizes";
  "\"spherical 8-design\" 36 points existence proof"; "verified spherical designs S^2
  Krawczyk symmetric 2025 OR 2026 arXiv small number of points"; "\"spherical design\"
  existence proof interval Newton \"60 points\" OR \"84 points\" OR \"108 points\" OR
  \"144 points\""; "github certified spherical designs tetrahedral group T-invariant exact
  existence S2 Sobolev theorem computer proof". GitHub repository search: "spherical design
  certified", "spherical designs interval", "spherical t-design proof", "spherical-design",
  "sphere design krawczyk". None found a proof at these sizes for even t.
- **Sources (opened unless said otherwise):**
  - Hardin, Sloane, DCG 15 (1996), snub.pdf, read 2026-12-17: their sizes for t = 8, 10, 11,
    12 are 36, 60, 70, 84, marked as found numerically only (their status "V3"); their
    library goes on to the 240-point 21-design.
  - Gräf, table of spherical designs on S^2 (TU Chemnitz), read 2026-12-17: numerical
    designs with group labels, t = 8 36 T, 10 60 T, 12 84 T, 14 108 T, 16 144 T, 17 156 T,
    18 180 T.
  - Chen, Frommer, Lang, "Computational existence proofs for spherical t-designs",
    Numer. Math. 117 (2011) (ResearchGate copy listed; content as cited by the survey):
    interval-arithmetic proofs with N = (t+1)^2.
  - Survey arXiv:2601.11963 (v2, Jan 2026), read 2026-12-17: proved existence with
    N = (t+1)^2 for t <= 100 (Chen-Frommer-Lang and successors); smaller sizes numerical only.
  - dmytrozahor/spherical-designs-certified (GitHub, last push 2026-12-08), README read
    2026-12-17: certified designs for 2 <= t <= 45 with N = ceil((t+1)^2/2) + 1 for even
    t != 4, i.e. 42, 62, 86, 114, 146, 182 for t = 8..18, and antipodal designs for odd t
    (156 points at t = 17). Matches Hardin-Sloane only at t = 6, 11, 13. No tetrahedral
    symmetry used.
  - jblack874/32---Spherical-designs (GitHub, 2026-11-23), README read 2026-12-17: certified
    antipodal (15, 124), (19, 198), (21, 234); no even t.
  - Xu, Xu, arXiv:2609.15016 (2026), abstract read: existence with 54 t^2 points for all t
    (asymptotic method, far above these sizes).
  - elder-plinius/V3R1T4S (GitHub, seen earlier in this session): lists a computer-assisted
    existence proof at record size for some t >= 14 as an open item.
- **What is known:** below the sizes above, nothing is proved; at these sizes, designs are
  known only numerically (Hardin-Sloane, Gräf, Womersley). The smallest proved sizes for
  t = 8, 10, 12, 14, 16, 18 were 42, 62, 86, 114, 146, 182 (dmytrozahor, Dec 2026). For t = 17,
  156 is already proved (dmytrozahor, antipodal).
- **Verdict:** open for t = 8, 10, 12, 14, 16, 18 at N = 36, 60, 84, 108, 144, 180, as far as these
  searches found. This problem adds proofs at those sizes (no earlier source found, searches of 2026-12-17), and
  an independent proof at t = 17, N = 156 (not new). Nothing here shows these sizes are
  minimal.

### Recheck by account D, 2026-12-23

Searches, sources opened and sources not read are listed once, for all eight spherical-design
problems, in `problems/symmetric_spherical_designs/STATEMENT.md` (Recheck by account D, 2026-12-23).
For this problem: Gräf's table and Hardin-Sloane's tables have all seven sizes as numerical designs; a certificate for (17, 156) was posted on GitHub on 2026-12-08 (not peer reviewed). No proof at these sizes was found; zbMATH Open, Google Scholar and full
MathSciNet were not searched.

## Target screen

- **Why this target:** the numerically best sizes have been unproved since 1996; closing
  the gap between proved and numerical sizes is a named open item (survey, V3R1T4S).
- **Best known and the gap:** proved 42, 62, 86, 114, 146, 182; numerical 36, 60, 84, 108, 144,
  180.
- **What would count:** an existence proof at any of these sizes; also any certified design
  smaller than the previous proved size.
- **First attack:** impose T symmetry. By Sobolev's theorem the design equations reduce to
  the T-invariant polynomials, and for these t the count of invariant products equals twice
  the number of orbits, so the system in the stereographic coordinates (u_i, v_i) is square.
  A nondegenerate numerical solution can then be proved with an interval Newton (Krawczyk)
  test.

## Plan

`search.py t` finds a solution (Levenberg-Marquardt from random starts), refines it in
80-digit arithmetic, rounds the stereographic coordinates to dyadics with denominator 2^300
(rational points exactly on S^2), runs a Krawczyk test with mpmath.iv in (u, v), and writes
`certificates/T<t>.json`. `verify.py` re-checks each certificate by a separate route:
Cartesian coordinates with the sphere equations added (3k unknowns), exact rational residual,
integer fixed-point interval Jacobian, a check by exact trace counts that the invariant
products span all T-invariant polynomials of each degree, and an exact distinctness check of
the 12k points. Lean is not used. Next targets: t >= 20 (random starts mostly end at local
minima of the residual) and the octahedral and icosahedral cases t = 15 (120 points,
group O) and t = 29 (432 points, group I).
