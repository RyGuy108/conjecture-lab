# Rigorous icosahedral spherical t-designs on S^2 at about t^2/2 points for t = 47, 55, 61

- **Field:** geometry / numerical analysis
- **Source:** the gap between proved and numerical spherical designs on S^2 described in the
  survey An-Zhuang, arXiv:2601.11963 (sections 2.3 and 3). Continues
  `symmetric_spherical_designs` (t <= 54) and `tetrahedral_spherical_designs_high`
  (t = 56 to 60). t = 47 and 55 are odd degrees with no square T-system; a separate problem
  so that its certificates get their own run of the records check.
- **Added:** 2026-12-21

## Statement

A spherical t-design on S^2 is a finite set X of points on the unit sphere such that the
average over X of every polynomial of degree at most t equals its average over S^2.
Prove that spherical t-designs exist with these sizes N:

| t | 47 | 55 | 61 |
|---|---|---|---|
| N | 1152 | 1572 | 1932 |
| smallest proved before, (t+1)^2 | 2304 | 3136 | 3844 |

Each design is k generic orbits of the chiral icosahedral group I (order 60) plus the 12
icosahedron vertices, N = 60k + 12, where 2k is the number of I-invariant products of degree
1..t (the size at which the I-invariant system is square). The proofs use exact arithmetic in
Q(sqrt 5). Compared with the numerical tables (none of them proofs): Womersley's numerical antipodal designs have 1130, 1542 and 1894 points at t = 47, 55 and 61, fewer than ours.

## Literature check

- **Searches:** 2026-12-20 (recorded in `tetrahedral_spherical_designs_high/STATEMENT.md`;
  the same queries cover these degrees) and 2026-12-21: alphaXiv and web as there; nothing
  new found.
- **Sources (opened unless said otherwise):** as in `tetrahedral_spherical_designs_high`:
  the survey arXiv:2601.11963 v2 (read 2026-12-20) reports interval proofs only with
  N = (t+1)^2 at these degrees (Chen-Frommer-Lang up to t = 100, cited there, not opened;
  later work up to 160); dmytrozahor/spherical-designs-certified stops at t = 45;
  Xu-Xu arXiv:2609.15016 gives 54 t^2.
- **What is known:** for these t the smallest proved size found is (t+1)^2; designs near
  t^2/2 are known only numerically (Gräf-Potts, Womersley).
- **Recheck 2026-12-22 (Ryan's request: compare with Womersley's designs and the
  computer-assisted existence proofs, search zbMATH and MathSciNet):**
  - zbMATH Open, three searches in a signed-out browser: `"spherical *-design*" & (interval |
    verification | "existence proof*" | certified | rigorous | Krawczyk)` (22 documents),
    titles with "spherical *-design*" and a symmetry, group, existence or two-sphere word
    (20), and all titles with "spherical *-design*" from 2024 to 2027 (30). No proof of a
    design on S^2 below (t+1)^2 points at these degrees.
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
- **Verdict:** the point counts are not new (womersley's numerical antipodal designs have 1130, 1542 and 1894 points at t = 47, 55 and 61, fewer than ours). What is new, as far as
  these searches found, is the existence proof at these sizes: the smallest proved sizes
  found before are (t+1)^2 = 2304, 3136 and 3844. Nothing about minimality.

### Recheck by account D, 2026-12-23

Searches, sources opened and sources not read are listed once, for all eight spherical-design
problems, in `problems/symmetric_spherical_designs/STATEMENT.md` (Recheck by account D, 2026-12-23).
For this problem: Gräf's table has no odd degree above 41; Womersley lists 1153, 1569, 1923 (sf) and 1130, 1542, 1894 (antipodal) at t = 47, 55, 61, so the sizes 1152, 1572, 1932 are in no table read. No proof at these sizes was found; zbMATH Open, Google Scholar and full
MathSciNet were not searched.

## Target screen

- **Why this target:** odd degrees above 45 have no proved design below (t+1)^2, and the
  tetrahedral system is not square at t = 47 and 55.
- **Best known and the gap:** (t+1)^2 proved against about t^2/2 numerical.
- **What would count:** an existence proof at any of the sizes in the table.
- **First attack:** search_harmonic.py with the icosahedral group and its 12 fixed vertices.

## Plan

search.py (a wrapper around `symmetric_spherical_designs/search_harmonic.py`) finds k generic
I-orbits, search.py's Krawczyk test certifies them, and verify.py (a copy of the symmetric
problem's exact checker, which works in Q(sqrt 5) for I) re-checks them. No Lean statement.
