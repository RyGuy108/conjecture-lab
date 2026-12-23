# Rigorous spherical t-designs on S^2 at Gräf's symmetric sizes for t >= 15

- **Field:** geometry / numerical analysis
- **Source:** M. Gräf's table of numerically computed spherical designs on S^2 (TU Chemnitz,
  "Spherical designs on S^2", sizes with symmetry-group labels for t up to 124); R. Womersley,
  "Efficient spherical designs with good geometric properties", arXiv:1709.01624; the
  existence question below the proved sizes is listed as open in the survey arXiv:2601.11963.
  Follow-up of `tetrahedral_spherical_designs` (PR #58, t <= 18).
- **Added:** 2026-12-18

## Statement

A spherical t-design on S^2 is a finite set X of points on the unit sphere such that the
average over X of every polynomial of degree at most t equals its average over S^2.
Prove that spherical t-designs exist with the sizes N of Gräf's symmetric numerical designs
where these are smaller than the smallest size proved so far:

| t | 15 | 20 | 22 | 24 | 26 | 28 | 29 | 30 | 32 | 34 | 36 | 38 | 40 | 42 | 44 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N (Gräf) | 120 | 216 | 264 | 312 | 360 | 420 | 432 | 480 | 540 | 612 | 684 | 756 | 840 | 924 | 1008 |
| group | O | T | O | O | O | T | I | O | T | I | T | T | O | T | O |
| smallest proved before | 122 | 222 | 266 | 314 | 366 | 422 | 438 | 482 | 546 | 614 | 686 | 762 | 842 | 926 | 1014 |

Designs beyond the table (t >= 46, where the smallest proved size found is (t+1)^2) are
separate problems: `tetrahedral_spherical_designs_46_50`, `tetrahedral_spherical_designs_52_54`,
`tetrahedral_spherical_designs_high` and `icosahedral_spherical_designs_odd`.

Each design proved here is a union of k generic orbits of the chiral tetrahedral group T
(order 12) or the chiral octahedral group O (order 24), N = |G| k, or, for t = 29 and 34,
k generic orbits of the chiral icosahedral group I (order 60) plus the 12 icosahedron
vertices, N = 60k + 12. The icosahedral cases use exact arithmetic in Q(sqrt 5).

## Literature check

- **Searches:** 2026-12-18. alphaXiv semantic search: "computer-assisted rigorous proofs of
  existence of spherical t-designs on S^2 with few points, using symmetry groups
  (tetrahedral, octahedral, icosahedral) and interval arithmetic" (found Xu-Xu 54t^2, nested
  designs, tight-design papers; no proof at these sizes). Web search: "verified spherical
  t-designs S^2 interval arithmetic symmetric octahedral tetrahedral Gräf sizes proof 2025
  2026" (survey, Xu-Xu, Chen-Frommer-Lang; arXiv:2607.15386 is about design curves, not point
  sets). The searches recorded in `tetrahedral_spherical_designs/STATEMENT.md` (2026-12-17)
  also cover these sizes.
  2026-12-20 refresh: alphaXiv "Rigorous computer-assisted existence proofs of spherical
  t-designs on S^2 with about t^2/2 points (symmetric designs, Krawczyk, interval Newton)";
  web "rigorous proof spherical t-designs S^2 interval arithmetic N = t^2/2 points certified
  2025 2026" and "dmytrozahor spherical-designs-certified". Nothing new at these sizes; the
  survey arXiv:2601.11963 (v2, 2 Oct 2026, section 2.3, read 2026-12-20) lists interval
  proofs only with N = (t+1)^2 (t <= 100, Chen-Frommer-Lang; up to 160 in later work), and
  dmytrozahor's certified designs stop at t = 45 (1038 points); so for t >= 46 the smallest
  proved size found is (t+1)^2. Womersley computed numerical designs near t^2/2 up to t = 180
  and Gräf up to t = 1000 (survey, section 3); none proved.
- **Sources (opened unless said otherwise):**
  - Gräf, table of spherical designs on S^2 (TU Chemnitz), read 2026-12-18: the sizes and
    group labels in the table above (numerical designs). The point files could not be
    downloaded from this machine, so none were used; all designs here were found anew.
  - Womersley, arXiv:1709.01624, read 2026-12-18: numerical designs with
    N = ceil((t+1)^2/2) + 1 (even t) and symmetric designs for odd t (t = 15 with 120 points);
    no proofs.
  - dmytrozahor/spherical-designs-certified (GitHub), README read 2026-12-18 (stored copy
    dated 2026-12-11; one commit): certified designs for 2 <= t <= 45 with
    N = ceil((t+1)^2/2) + 1 for even t != 4 and antipodal N = 2 ceil((t^2+t+4)/4) for odd t
    (except t = 5, 7, 11). These give the last row of the table (t = 15: 122, t = 29: 438).
    No tetrahedral, octahedral or icosahedral symmetry.
  - jblack874/32---Spherical-designs (GitHub, 2026-11-23), README read 2026-12-17: certified
    antipodal (15, 124), (19, 198), (21, 234).
  - Chen, Frommer, Lang, Numer. Math. 117 (2011), as cited by the survey arXiv:2601.11963
    (survey read 2026-12-17): proofs with N = (t+1)^2.
  - Xu, Xu, arXiv:2609.15016 (Sep 2026), abstract read 2026-12-18: 54 t^2 points for all t.
  - Lab PR #58 (`tetrahedral_spherical_designs`): T-symmetric designs at 36..180 for
    t = 8..18; its t = 20 search (1,203 random starts) found no design.
- **What is known:** at the sizes in the table only numerical designs were known (Gräf;
  Hardin-Sloane up to t = 21; Womersley); the smallest proved sizes are in the last row.
- **Recheck 2026-12-22 (Ryan's request: compare with Womersley's designs and the
  computer-assisted existence proofs, search zbMATH and MathSciNet):**
  - zbMATH Open, three searches in a signed-out browser: `"spherical *-design*" & (interval |
    verification | "existence proof*" | certified | rigorous | Krawczyk)` (22 documents),
    titles with "spherical *-design*" and a symmetry, group, existence or two-sphere word
    (20), and all titles with "spherical *-design*" from 2024 to 2027 (30). No proof of a
    design on S^2 below (t+1)^2 points at these degrees (t <= 44, where the
    smallest proved sizes are the last row of the table).
  - MathSciNet: only the free MR Lookup (title words; at most the three newest matches per
    query): "computational existence proofs spherical", "verification spherical designs",
    "existence spherical t-designs", "interval spherical designs", author Gräf with "sphere".
    Found Chen-Frommer-Lang (MR2754852), X. Chen 2009 (MR2589478), Gräf's numerical papers,
    nothing newer on proofs. Full MathSciNet needs a subscription and was not searched.
  - Chen, Frommer, Lang, "Computational existence proofs for spherical t-designs", Numer.
    Math. 117 (2011) 289-305 (MR2754852; as described in the survey and in Xu-Xu, not opened): interval proofs with
    N = (t+1)^2 for t <= 100; later work (cited in the survey) up to t = 160.
  - Xu, Xu, arXiv:2612.32057 (19 Dec 2026), read: existence for every N >= c t^2 with
    c > 4/(pi sqrt 3) ~ 0.7351, only for t >= T_0(c), T_0 not given; does not cover these
    t and N.
  - Womersley, arXiv:1709.01624 (2018), read 2026-12-18: numerical designs with
    N = ceil((t+1)^2/2) + 1 for all t <= 180 and antipodal designs with
    N = 2 ceil((t^2 + t + 4)/4) for odd t up to 325; computational, not proofs.
  - Gräf, table of numerical spherical designs on S^2 (TU Chemnitz), read 2026-12-18: even
    t only above 42, labelled with their symmetry group; not proofs.
- **Verdict:** the point counts are not new: they are Gräf's numerical sizes. What is new, as
  far as these searches found, is the existence proof at these sizes, 2 to 6 points below the
  smallest proved before (last row of the table, which are also Womersley's numerical sizes).
  Nothing about minimality.

### Recheck by account D, 2026-12-23

Searches of 2026-12-22 (helper session; web search, alphaXiv, OpenAlex, GitHub repository search),
21 queries, among them: "Manuel Gräf quadrature rules spherical t-designs on S^2 tables symmetry";
"Chen Frommer Lang computational existence proofs (t+1)^2 t up to 100"; "computational existence
proof spherical t-designs interval 160"; "verified spherical t-design tetrahedral symmetry interval
Newton existence proof"; "rigorous existence spherical design icosahedral symmetry Krawczyk
computer-assisted proof"; "certified spherical designs S^2 t^2/2 points computer-assisted proof
2026"; "spherical t-design existence proof 2244 points 66-design"; "spherical 44-design 1008 points
octahedral"; "36-design 684 points OR 42-design 924 OR 28-design 420 existence proof"; GitHub:
spherical design, spherical t-design, spherical-designs interval, krawczyk, certificates. Found
nothing that proves a design at any size claimed in the eight spherical-design problems, except the
posted (17, 156) certificate named below. zbMATH Open and Google Scholar refused automated access
and were not searched; full MathSciNet was not searched.

Sources opened (helper 2026-12-22; the lines marked D were re-read by the reviewer on 2026-12-23
from the saved copies or from arXiv):

- R. S. Womersley, Efficient Spherical Designs with Good Geometric Properties, arXiv:1709.01624, and
  his tables at https://web.maths.unsw.edu.au/~rsw/Sphere/EffSphDes/ (sf: t <= 180; ss, antipodal:
  odd t <= 325). D: file names sf015.00128, ss015.00120, sf029.00451, ss029.00438, sf0tt.0NNNN for
  the 13 even t of this problem (222, ..., 1014), and for t = 47, 49, 53, 55, 57, 61: sf 1153, 1251,
  1459, 1569, 1683, 1923 and ss 1130, 1228, 1434, 1542, 1656, 1894. Numerical only.
- M. Gräf, table of quadrature rules on S^2,
  https://www-user.tu-chemnitz.de/~potts/workgroup/graef/quadrature/index.php.en . D: the data-file
  names N<degree>_M<points>_<group>.dat list every even-degree pair of the eight problems and the
  odd pairs (15, 120), (17, 156), (29, 432) with the same N; odd degrees stop at 41. Numerical only.
- R. H. Hardin, N. J. A. Sloane, McLaren's Improved Snub Cube and Other New Spherical Designs in
  Three Dimensions, Discrete Comput. Geom. 15 (1996) 429-441, read as arXiv:math/0207211: Table I
  marks (N, t) = (36, 8), (60, 10), (84, 12) "V3" (numerical); Table II (N = 12m, group [3,3]+) was
  "constructed numerically for t <= 21".
- X. Chen, A. Frommer, B. Lang, Computational existence proofs for spherical t-designs, Numer. Math.
  117 (2011) 289-305, author copy: (t+1)^2 points, "tested successfully for t = 1, 2, ..., 100".
- C. An, S. Chen, Numerical Integration over the Unit Sphere by using spherical t-design,
  arXiv:1611.02785. D: "we can use WSTD for t up to 160 with N = (t + 1)^2, from a very recently
  work [17]"; [17] is "to appear". This is the only source found for "up to t = 160".
- dmytrozahor/spherical-designs-certified (GitHub, one commit, 2026-12-08, "not peer reviewed"):
  posted Krawczyk certificates for 2 <= t <= 45, sizes as quoted in the claims, including (17, 156).
  Its certificates were not run here.
- jblack874/32---Spherical-designs (GitHub, 2026-11-23): (15, 124), (19, 198), (21, 234); none of
  the claimed pairs.
- Xu-Xu, arXiv:2612.32057 and arXiv:2609.15016; Xiao-Zhuang, arXiv:2612.15877; the survey
  arXiv:2601.11963 (its journal reference was not verified): no claimed pair.
- F. Dai, Y. Xu, Spherical harmonics, arXiv:1304.2585 (textbook facts used by the second checker).

Not read: Sobolev 1962, Krawczyk 1969, Moore 1977, Stanley 1979 (the proofs needed are written out
in RESULT.md instead); the journal versions of Hardin-Sloane and Gräf-Potts; X. Chen, JJIAM 26
(2009); S. Chen's 2017 thesis.

Verdict unchanged: the point counts are known numerically (Gräf), no proof at these sizes was
found, and "new, as far as found" is limited by the sources not searched above.

## Target screen

- **Why this target:** closing the gap between proved and numerically best sizes is a named
  open item (survey arXiv:2601.11963); t = 15 is an odd degree where the symmetric 120-point
  design beats the antipodal record 122.
- **Best known and the gap:** last row of the table against Gräf's sizes: gaps of 2 to 6
  points.
- **What would count:** an existence proof at any of these sizes.
- **First attack:** as in PR #58: impose G-symmetry, use Sobolev's theorem to reduce to a
  square system in the invariant polynomials, prove a numerical solution with a Krawczyk
  test. The new ingredient is the starting point: minimize the design energy
  A_t = sum_{x,y} sum_{l<=t} (2l+1) P_l(x.y) over the orbit representatives first. This finds
  solutions for t up to 44 in seconds to minutes, where Levenberg-Marquardt from random starts
  stalled at t = 20.

## Plan

`search.py G t` minimizes A_t from random starts (own L-BFGS), runs Levenberg-Marquardt on
the invariant system, refines in 80-digit arithmetic, rounds the stereographic coordinates
to dyadics with denominator 2^300 (rational points exactly on S^2), runs a Krawczyk test with
mpmath.iv in (u, v), and writes `certificates/<G><t>.json`. `verify.py` re-checks each
certificate by a separate route: the group built by closure from two rotations, generators
checked invariant, Molien's formula and a rank check for the invariant basis, Cartesian
coordinates with sphere equations (3k unknowns), exact sphere means, integer fixed-point
interval arithmetic for F and the Jacobian, an integer approximate inverse, and an interval
distinctness check. verify.py also accepts the T certificates of PR #58. Lean is not used.
