# Spherical t-designs on S^2 with at most (t+1)^2/2 points for every t from 1 to 100

- **Field:** geometry / numerical analysis
- **Source:** the gap between proved and numerical sizes, survey arXiv:2601.11963; follow-up of
  `symmetric_spherical_designs` and `tetrahedral_spherical_designs_*`
- **Added:** 2026-12-24

## Statement

A spherical t-design on S^2 is a finite set X of distinct points of the unit sphere such that, for every polynomial
p of degree at most t in three variables, the average of p over X (equal weights) equals the average of p over
S^2. Prove: for every t = 1, 2, ..., 100 there is a spherical t-design on S^2 with N <= (t+1)^2/2 points. The sizes
proved are in result.json. No Lean challenge.

## Literature check

- **Searches (2026-12-23 and 2026-12-24; full log with queries and hit counts in novelty.toml):** alphaXiv, the
  arXiv search pages ("spherical design", newest 20 of 136 hits; "spherical t-design", newest 25 of 77, which
  reaches back past twelve months), Zenodo's search page (four queries), DataCite, OpenAlex (all 59 works citing
  Chen-Frommer-Lang, by title), GitHub repository and code search, the pages of Womersley and Gräf, the
  record lists Leaps in Bounds and zerothesis.com. Not readable: zbMATH Open's search page (human check), the
  Jülich GitLab server that holds s2quadrature and s2q-explore (human check). Not searched: full MathSciNet,
  Google Scholar.
- **Sources (opened unless said otherwise):**
  - X. Chen, A. Frommer, B. Lang, Computational existence proofs for spherical t-designs, Numer. Math. 117 (2011)
    289-305: interval proofs with exactly (t+1)^2 points for t = 1..100.
  - C. An, X. Chen, I. Sloan, R. Womersley, SIAM J. Numer. Anal. 48 (2010) 2135-2157: (t+1)^2 points, t <= 60.
    C. An, S. Chen, arXiv:1611.02785: (t+1)^2 points to t = 160, citing a paper "to appear" (not found).
  - J. Guo, C. Li, L. Wang, Spherical t-designs on S^2 with exactly (t+1)^2 points, arXiv:2612.37120 (22 Dec 2026):
    exactly (t+1)^2 distinct points for every t >= 1. The abstract says that a language model gave the proof. We
    checked nothing in it.
  - Xu, Xu, arXiv:2612.32057 (19 Dec 2026), Theorem 1.1: a t-design with N points for every N >= c t^2,
    c > 4/(pi sqrt 3) = 0.735..., once t >= T_0(c); T_0 is not given. Remark 1.1 says without proof that the method
    could reach 0.6164. Both constants are above 1/2. arXiv:2609.15016: 54 t^2 points for every t (abstract).
  - dmytrozahor/spherical-designs-certified (GitHub, one commit, 8 Dec 2026, "not peer reviewed"): posted
    Krawczyk certificates for 2 <= t <= 45 with ceil((t+1)^2/2) + 1 points (even t != 4) and
    2 ceil((t^2+t+4)/4) points (odd t except 5, 7, 11). Certificates listed, not re-run here.
  - R. Womersley, arXiv:1709.01624, and his tables: numerical designs with ceil((t+1)^2/2) + 1 points for
    t <= 180 and antipodal ones with 2 ceil((t^2+t+4)/4) points for odd t <= 325. Not proofs, and he says so.
  - M. Gräf, thesis, TU Chemnitz 2013, Table 6.2, and his table of quadrature rules on S^2: numerical symmetric
    designs, called "putatively optimal"; not proofs. R. Hardin, N. Sloane, Discrete Comput. Geom. 15 (1996)
    429-441: numerical tetrahedral designs to t = 21 and the conjecture N = t^2/2 (1 + o(1)).
  - C. An, X. Zhuang, survey, arXiv:2601.11963v2, section 2.3: lists only (t+1)^2-point interval proofs.
  - J. Wuttke, s2quadrature 2.1.0 and s2q-explore 1.0.0 (Zenodo 25495992, 25519638; Dec 2026): record pages read;
    **the archives were not opened**. The title of the second says "prove". The data set is described as
    "Gauss-type", which suggests unequal weights. This is the first thing to open.
  - Besevic, Zenodo 24692552 (30 Nov 2026; description read): product Gauss rules with about (D+1)(D+2)/2 nodes and
    unequal weights. These are weighted designs and not what is claimed here.
- **What is known:** for t <= 45, posted certificates with about (t+1)^2/2 + 1 points (even t) or fewer than
  (t+1)^2/2 (odd t >= 9). For t >= 46 the smallest sizes with a proof that we found are (t+1)^2, apart from this
  repository's own earlier certificates. Numerical designs near t^2/2 have been public since 2013-2018.
- **Verdict:** the sizes are essentially the known numerical ones; what is added is the proof, for every t of
  the range. For t <= 45 the statement was in substance already covered by Zahor's certificates. For 46 <= t <= 100 no earlier
  proof was found in the places above; no novelty review has been done.

## Target screen

- **Why this target:** a uniform statement over the whole range of Chen-Frommer-Lang (t <= 100) at half their
  number of points is easier to state, cite and check than a list of isolated degrees.
- **Best known and the gap:** (t+1)^2 proved, t^2/2 conjectured and seen numerically.
- **What would count:** a proof for each t with N <= (t+1)^2/2; partial: a shorter range.
- **First attack:** orbits of the icosahedral group I: about (t+1)^2/60 equations, so t = 100 needs only 170.

## Plan

search.py finds a numerical design symmetric under T, O or I and rounds it to a dyadic centre; verify.py proves
by a Krawczyk test in exact integer arithmetic that a true design lies next to it; second_check.py proves
the same with Arb balls and other equations.
