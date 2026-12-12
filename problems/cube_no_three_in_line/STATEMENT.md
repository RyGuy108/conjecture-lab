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
- **Sources:** A. Kudriashov, arXiv:2609.25133 v1 (Sep 2026; read 2026-12-12; possibly
  AI-assisted, numbers treated as claims). OEIS A399138 (Kudriashov, Aug 2026; read 2026-12-12).
  Por and Wood, Algorithmica 47 (2007) 481-488 (cited by A399138; not opened).
- **What is known:** a(1..6) = 1, 8, 16, 28, 40, 64 (SAT with DRAT for n <= 5; n = 6 one solver).
  Lower bounds a(7) >= 73, a(8) >= 94, a(9) >= 116, a(10) >= 138, a(11) >= 164 (CP-SAT within
  symmetry classes, arXiv:2609.25133 Table 2); a(p) >= p^2 for primes p (quadric graph).
- **Verdict:** open for n >= 7. This session only reproduces the a(p) >= p^2 construction for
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
