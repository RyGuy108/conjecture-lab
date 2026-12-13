# Cube no-three-in-line: large point sets in the n×n×n grid

- **Field:** math
- **Source:** OEIS A399138; A. Kudriashov, arXiv:2609.25133 (2026), Part I; Por and Wood, Algorithmica 47 (2007)
- **Added:** 2026-12-12

## Statement

For n >= 1 let G_n = {0,...,n-1}^3. a(n) is the largest size of a set S of G_n with no three
distinct points of S on one line of R^3 (for all distinct p,q,r in S, (q-p) x (r-p) != 0).
Trivially a(n) <= 2n^2. This record is about explicit lower bounds (witness sets). No Lean.

## Literature check

- **Searches (2026-12-12):** arXiv abs+HTML 2609.25133 (opened); OEIS A399138 (opened via
  WebFetch); web search "no four coplanar points n x n x n grid maximum OEIS" (also returned
  Por-Wood "No-3-in-line in 3D", Algorithmica 2007); GitHub search "no-three-in-line cube"
  (no hits reachable). Math.SE 553431 blocked for this session.
- **Searches (2026-12-13, recheck):** OEIS A399138 page (WebFetch; last modified 2026-12-12):
  comments give a(7) >= 73 and a(8) >= 94, plus "a(7) >= 74" (Zihan Zhuang, Dec 02 2026).
  arXiv 2609.25133 PDF re-read: Table 2 lower bounds a(7..11) >= 73, 94, 116, 138, 164 (n = 8..11
  witnesses as ancillary files), nothing stated for n = 12, 14, 15. SeqFan thread "No three in line,
  3D" (Jun 2026): Pegg a(7) >= 72, a(8) >= 91 (superseded). Web search "no-three-in-line 3D cube
  lower bound n=8 ..." found nothing newer (arXiv 2607.05255 is 2D only). Second check before the
  status change, "no three collinear points 13x13x13 OR 12x12x12 grid lower bound ...": Por-Wood
  PDF (Monash, opened) is asymptotic only (n^2/4, (1-eps)n^2); arXiv 2606.26399 (opened) is 2D only.
- **Sources:** A. Kudriashov, arXiv:2609.25133 v1 (Sep 2026; read 2026-12-12; possibly
  AI-assisted, numbers treated as claims). OEIS A399138 (Kudriashov, Aug 2026; read 2026-12-12).
  Por and Wood, Algorithmica 47 (2007) 481-488 (cited by A399138; not opened).
- **What is known:** a(1..6) = 1, 8, 16, 28, 40, 64 (SAT with DRAT for n <= 5; n = 6 one solver).
  Lower bounds a(7) >= 74 (OEIS comment, Zhuang 2026-12-02), a(8) >= 94, a(9) >= 116, a(10) >= 138, a(11) >= 164 (CP-SAT within
  symmetry classes, arXiv:2609.25133 Table 2); a(p) >= p^2 for primes p (quadric graph).
- **Verdict:** open for n >= 7. For n = 12 no bound is stated anywhere found (only a(12) >= a(11)
  >= 164 by monotonicity); for n = 13 the stated bound is a(13) >= 169 = 13^2 (2609.25133, Prop. 3.1).
  The first session only reproduced the a(p) >= p^2 construction for
  p = 5, 7, 11 as checked witnesses; no record attempt was run here (time went to the coplanar problem).

## Target screen

- **Why this target:** OEIS 'hard' sequence; n = 7..11 have only CP-SAT symmetric-class bounds.
- **Best known and the gap:** a(7) >= 73 vs 2n^2 = 98; a(11) >= 164 vs 242.
- **What would count:** an explicit set beating a listed bound (claim `a(n) >= k`, checked by
  verify.py); otherwise reproductions recorded as such.
- **First attack:** reuse the incremental-count local search idea (count collinear pairs per
  cell) with a symmetry group imposed; not yet run.

## Plan

search.py builds the quadric sets {(x, y, x^2 - e y^2 mod p)} (e a non-square mod p) and records
them; verify.py re-checks every triple's cross product with plain ints.
