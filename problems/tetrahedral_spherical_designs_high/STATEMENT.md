# Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 56 <= t <= 60

- **Field:** geometry / numerical analysis
- **Source:** the gap between proved and numerical spherical designs on S^2 described in the
  survey An-Zhuang, arXiv:2601.11963 (sections 2.3 and 3). Continues
  `symmetric_spherical_designs` (t <= 44), `tetrahedral_spherical_designs_46_50` and
  `tetrahedral_spherical_designs_52_54`; these degrees are a separate problem only so that
  their certificates get their own run of the records check.
- **Added:** 2026-12-20

## Statement

A spherical t-design on S^2 is a finite set X of points on the unit sphere such that the
average over X of every polynomial of degree at most t equals its average over S^2.
Prove that spherical t-designs exist with these sizes N:

| t | 56 | 57 | 58 | 60 |
|---|---|---|---|---|
| N | 1620 | 1680 | 1740 | 1860 |
| smallest proved before, (t+1)^2 | 3249 | 3364 | 3481 | 3721 |

Each design is a union of k generic orbits of the chiral tetrahedral group T (order 12),
N = 12k, where 2k is the number of T-invariant products of degree 1..t (the size at which the
T-invariant design system is square). t = 55 and 59 have no square T-system. These N were
not compared with Gräf's numerical table for these t.

## Literature check

- **Searches:** 2026-12-20. alphaXiv: "Rigorous computer-assisted existence proofs of
  spherical t-designs on S^2 with about t^2/2 points (symmetric designs, Krawczyk, interval
  Newton)" (found the survey arXiv:2601.11963, Xu-Xu 54t^2, nested designs; no proof near
  t^2/2 for t >= 46). Web: "rigorous proof spherical t-designs S^2 interval arithmetic
  N = t^2/2 points certified 2025 2026" (survey, Chen-Frommer-Lang, Xu-Xu,
  dmytrozahor/spherical-designs-certified, jblack874/32---Spherical-designs) and
  "dmytrozahor spherical-designs-certified".
- **Sources (opened unless said otherwise):**
  - An, Zhuang, "A Survey on Spherical Designs: Existence, Numerical Constructions and
    Applications", arXiv:2601.11963 v2 (2 Oct 2026), read 2026-12-20: interval proofs with
    N = (t+1)^2 for t <= 100 (Chen-Frommer-Lang, Numer. Math. 117 (2011), cited there, not
    opened) and up to t = 160 in later work; numerical designs near t^2/2 up to t = 1000
    (Gräf-Potts) and t = 180 (Womersley), not proved.
  - dmytrozahor/spherical-designs-certified (GitHub), README (stored copy dated 2026-12-11):
    certified designs only for t <= 45.
  - jblack874/32---Spherical-designs (GitHub), README (stored copy dated 2026-11-27): t = 15,
    19, 21 only.
  - Xu, Xu, arXiv:2609.15016 (Sep 2026), abstract: 54 t^2 points for all t.
- **What is known:** for these t the smallest proved size found is (t+1)^2; designs near
  t^2/2 are known only numerically.
- **Verdict:** open at these sizes as far as these searches found (journals not indexed by
  alphaXiv or the web search, zbMATH and MathSciNet were not searched). This problem adds
  proofs at about half of (t+1)^2 points. Nothing about minimality.

## Target screen

- **Why this target:** the same gap as `symmetric_spherical_designs`, at degrees where the
  proved sizes are about twice the numerical ones.
- **Best known and the gap:** (t+1)^2 proved against about t^2/2 numerical.
- **What would count:** an existence proof at any of the sizes in the table.
- **First attack:** search_harmonic.py (PR #87), which certified t = 42 to 54.

## Plan

Find k generic T-orbits with search.py (a wrapper around
`symmetric_spherical_designs/search_harmonic.py`), certify with search.py's Krawczyk test, and
re-check with verify.py (a copy of the symmetric problem's exact checker: group by closure,
Molien and rank check of the invariant basis, Krawczyk test in integer interval arithmetic
with no floating point). No Lean statement.
