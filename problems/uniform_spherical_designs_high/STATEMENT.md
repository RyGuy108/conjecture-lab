# Spherical t-designs on S^2 with at most (t+1)^2/2 + 36 points for every t from 101 to 125

- **Field:** geometry / numerical analysis
- **Source:** continuation of `uniform_spherical_designs` beyond t = 100
- **Added:** 2026-12-24

## Statement

Definitions as in `problems/uniform_spherical_designs/STATEMENT.md` (distinct points, equal weights). Prove: for every
t = 101, ..., 125 there is a spherical t-design on S^2 with at most (t+1)^2/2 + 36 points; and, with other certificates, with at most
(t+1)^2/2 points. No Lean challenge.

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
- **Verdict:** as in `uniform_spherical_designs`: the sizes are close to numerical ones known before; no earlier proof with about
  t^2/2 points was found for these t. No novelty review has been done.

## Target screen

- **Why this target:** the range beyond t = 100, where the 2011 proofs stop.
- **Best known and the gap:** (t+1)^2 points proved (t <= 160 as reported, every t by a preprint of 22 Dec 2026), t^2/2 numerically.
- **What would count:** a proof for each t of a range with a bound near (t+1)^2/2.
- **First attack:** the icosahedral group alone: |I| ceil(E_I(t)/2) is at most (t+1)^2/2 + 35.5 for every t.

## Plan

As in `uniform_spherical_designs`. The icosahedral certificates are cheap enough for CI; of the nine others that the
bound (t+1)^2/2 needs, the five octahedral ones are checked in CI by test_problem.py and the four tetrahedral ones off CI.
