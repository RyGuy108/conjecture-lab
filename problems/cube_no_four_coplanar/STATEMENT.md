# Cube no-four-coplanar: large point sets in the n×n×n grid

- **Field:** math
- **Source:** OEIS A280537; A. Kudriashov, arXiv:2609.25133 (2026), Part II
- **Added:** 2026-12-12

## Statement

For n >= 1 let G_n = {0,...,n-1}^3 (integer points). b(n) is the largest size of a set S of G_n
such that no four distinct points of S lie on one affine plane of R^3 (equivalently, for all
distinct p,q,r,s in S, det[q-p, r-p, s-p] != 0). For |S| >= 4 this also forbids three collinear
points. Trivially b(n) <= 3n (each plane x = c holds at most 3 points). The task here is lower
bounds: an explicit set S of G_n of size k shows b(n) >= k. No Lean challenge.

## Literature check

- **Searches (2026-12-12):** arXiv abs+HTML 2609.25133 (opened); OEIS A280537 page and its
  attachment a280537_4.txt (opened via WebFetch; oeis.org blocked for curl); web search
  "no four coplanar points n x n x n grid maximum OEIS" (found A280537, Por-Wood papers,
  arXiv 2506.18113, 2607.05255); web search "no four in plane / no four coplanar grid lower bound 2026"
  (found 2509.06935, 2601.14465, 2607.05255: asymptotic or planar, no values for n = 18..29);
  azspcs.com/Contest/Tetrahedra (opened: 2016 contest, n = first 25 primes only);
  GitHub `gh search repos "no four coplanar"` -> iwasborninbali/oeis-A______-no-four-coplanar-max-configurations
  (repo contents not reachable from this session; per brief it counts n <= 5 only).
  Math.SE 553431: site blocked for this session, not read.
- **Sources:** A. Kudriashov, "Certified computations on no-three-in-line problems ...",
  arXiv:2609.25133 v1, Sep 2026 (read 2026-12-12; possibly AI-assisted, numbers treated as claims).
  OEIS A280537 (H. Pfoertner 2017; comments by Kudriashov Aug 2026), read 2026-12-12.
  A280537 attachment a280537_4.txt (configurations n = 8..18 by Franckenstein, Kudriashov,
  Pfoertner), read 2026-12-12. AZsPCs "Tetrahedra" contest page (Al Zimmermann, 2016).
- **What is known:** b(2..8) = 5, 8, 10, 13, 16, 18, 20 (OEIS; 7, 8 by numerical evidence).
  Best lower bounds for 9..29 (max of arXiv:2609.25133 Table 1, OEIS 2017 comment, 2016
  contest values cited there, and monotonicity b(n+1) >= b(n)):
  9:23 10:26 11:28 12:31 13:32 14:35 15:36 16:38 17:42 18:43 19:46 20:46 21:47 22:49
  23:54 24:54 25:54 26:54 27:56 28:56 29:66. Contest sets (prime n) are published in the contest's final report (azspcs.com/Contest/Tetrahedra/FinalReport; this was missed until 2026-12-18), and the n = 29 set restricted to its best 28-box gives b(28) >= 57. Upper bound only 3n.
  Composite n >= 20 were never contested; 24, 25, 26, 28 rest only on monotonicity.
- **Verdict:** open. (Written before the 2026-12-19 recheck below, which gives b(28) >= 59.)
  Lower bounds for composite mid-range n look weakest (b(28) >= 56 while
  b(29) >= 66). Any explicit larger set is a new lower bound; this problem adds witnesses.

### Literature recheck 2026-12-19

S. Park, "A 59-point configuration for the no-four-in-plane problem in the 28 x 28 x 28 grid
(OEIS A280537)", Zenodo record 23868353 (v1 with 58 points; v2 with 59 points, published 1 Nov
2026), gives b(28) >= 59 with a configuration invariant under (x, y, z) -> (y, z, x). It
predates our 59-point set (13 Dec 2026), so b(28) >= 59 is not new here. Missed earlier because
the record is on Zenodo only and the OEIS entry does not link it.

## Target screen

- **Why this target:** finite cases of an OEIS 'hard' sequence where the published bounds for
  composite n in 20..28 are inherited from smaller n, so a direct search should beat them.
- **Best known and the gap:** see table above; e.g. b(28) >= 59 (2026-12-19 recheck) vs 3n = 84; b(24..26) >= 54.
- **What would count:** an explicit set beating the table for some n (claim `b(n) >= k`,
  checked by verify.py); otherwise reproductions recorded as such.
- **First attack:** min-conflicts/tabu local search in C over all n^3 cells with incremental
  counts of coplanar triples per cell (lattice points of each plane enumerated by modular stepping).

## Plan

search.py drives a C helper (coplanar_ls.c) that keeps |S| = K fixed and minimizes the number of
coplanar quadruples by moving points; at zero it saves S and tries K+1. verify.py re-reads
result.json and checks all 4-subsets with integer 3x3 determinants (independent code).
