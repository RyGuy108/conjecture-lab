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
Q(sqrt 5). These N were not compared with Gräf's numerical table for these t.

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
- **Verdict:** open at these sizes as far as these searches found (zbMATH and MathSciNet not
  searched). This problem adds proofs at about half of (t+1)^2 points. Nothing about
  minimality.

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
