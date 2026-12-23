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
- **Searches (2026-12-13, account A recheck):** OEIS A399138 page (WebFetch; last modified 2026-12-12):
  comments give a(7) >= 73 and a(8) >= 94, plus "a(7) >= 74" (Zihan Zhuang, Dec 02 2026).
  arXiv 2609.25133 PDF re-read: Table 2 lower bounds a(7..11) >= 73, 94, 116, 138, 164 (n = 8..11
  witnesses as ancillary files), nothing stated for n = 12, 14, 15. SeqFan thread "No three in line,
  3D" (Jun 2026): Pegg a(7) >= 72, a(8) >= 91 (superseded). Web search "no-three-in-line 3D cube
  lower bound n=8 ..." found nothing newer (arXiv 2607.05255 is 2D only). Second check before the
  status change, "no three collinear points 13x13x13 OR 12x12x12 grid lower bound ...": Por-Wood
  PDF (Monash, opened) is asymptotic only (n^2/4, (1-eps)n^2); arXiv 2606.26399 (opened) is 2D only.
- **Searches (2026-12-13, account B refresh):** web search "A399138 no three in line n x n x n grid"
  (returned arXiv:2609.25133, MathWorld, the seqfan thread "No three in line, 3D"); web search
  "Kudriashov arXiv 2609.25133 no-three-in-line cube"; web search "Zihan Zhuang 74-point
  no-three-in-line 7x7x7 grid" and "\"no-three-in-line\" 7x7x7 74 points github Zhuang" (no
  direct hit for the 74-point repository); web search "Naoto Nishida 2612.00585 ..." (no hit).
  Opened: arXiv:2609.25133 (PDF), OEIS A399138, MathWorld "No-Three-in-a-Line Problem", seqfan
  thread. Not readable: arXiv abs page of 2612.00585 (fetch service rate limit, two tries);
  the GitHub witness repositories (GitHub access not enabled for that session).
- **Searches (2026-12-23, account D):** N. Nishida, arXiv:2612.00585v1 (opened, all pages but 5; Section 5 gives only
  a(7) >= 74); OEIS A399138 (opened: nothing for n = 12, 13); web search "no three in line n x n x n grid cube
  lower bound 12x12x12 13x13x13 points no three collinear record" (no bound for n = 12, 13). Opened from it:
  README of github.com/iwasborninbali/oeis-A399138 (n <= 11 only); A. Ghosal, R. Goenka, P. Keevash, "On subsets
  of lattice cubes avoiding affine and spherical degeneracies" (arXiv:2509.06935v1, asymptotic bounds only). E. Pegg,
  "The Min and Max of the No-3-in-line problem", Wolfram Community, June 2026 (linked from A399138; the thread's text
  is about the plane, its notebook was not opened).
- **Sources:** A. Kudriashov, "Certified computations on no-three-in-line problems: exact
  values and witnesses in the cube, and the Guy-Kelly count in the plane", arXiv:2609.25133
  v1 (Sep 2026; read 2026-12-12 and 2026-12-13; possibly AI-assisted, numbers treated as
  claims). OEIS A399138 (Kudriashov, Aug 2026; last modified 2026-12-12; read 2026-12-12 and
  2026-12-13). E. W. Weisstein, MathWorld "No-Three-in-a-Line Problem" (stored copy of
  2026-12-12; read 2026-12-13). seqfan thread "No three in line, 3D" (Jun 2026: E. Pegg,
  R. Pratt, L. Brown; read 2026-12-13). Por and Wood, Algorithmica 47 (2007) 481-488 (cited by
  A399138; the Monash PDF opened 2026-12-13, asymptotic bounds only). arXiv:2606.26399 (opened
  2026-12-13; 2D only); arXiv:2607.05255 (search result; 2D only). N. Nishida, arXiv:2612.00585 [cs.DM] (cited by
  A399138 and MathWorld; opened 2026-12-22 and 2026-12-23).
- **What is known:** a(1..6) = 1, 8, 16, 28, 40, 64 (SAT with DRAT for n <= 5; n = 6 one
  solver; arXiv:2609.25133). Lower bounds: a(7) >= 74 (OEIS comment by Zihan Zhuang, Dec 02
  2026, with a GitHub witness; MathWorld attributes a 74-point set to Nishida 2026,
  Proposition 5), improving a(7) >= 73 (arXiv:2609.25133, randomized search with cyclic axis
  symmetry) and a(7) >= 72 (Pegg, seqfan, Jun 2026); a(8) >= 94 (arXiv:2609.25133, improving
  Pegg's 91/93); a(9) >= 116, a(10) >= 138, a(11) >= 164 (arXiv:2609.25133 Table 2, CP-SAT
  over H-orbits for the 33 subgroup classes of the cube group, 25-40 min per class). Upper
  bounds a(7) <= 90 / <= 97 are named in OEIS link titles (not opened). a(p) >= p^2 for primes
  p (quadric graph; Por-Wood). For n = 12 no bound is stated anywhere found (only a(12) >= a(11)
  >= 164 by monotonicity); for n = 13 the stated bound is a(13) >= 169 = 13^2 (2609.25133,
  Prop. 3.1). Nothing newer than these for n = 8..11 was found; Nishida's paper has
  no bound for another n.
- **Verdict:** open for n >= 7. Account A's local search (noline_ls.c, session
  2026-12-13-local-search-7-10) gives explicit sets with a(12) >= 179 and a(13) >= 205, above
  every bound found for those n, and reproduces a(8) >= 94. Account B's one-flip tabu search
  over cube-symmetry orbits (c3l_ls.c, session 2026-12-13-tabu-records) independently reproduces
  the exact values a(5) = 40, a(6) = 64 and the published bounds for n = 8..11; it found nothing
  above a published bound. The first session reproduced a(p) >= p^2 for p = 5, 7, 11.

## Target screen

- **Why this target:** OEIS 'hard' sequence; n = 7..11 have only CP-SAT symmetric-class bounds.
- **Best known and the gap:** a(7) >= 74 vs 2n^2 = 98; a(8) >= 94 vs 128; a(11) >= 164 vs 242.
- **What would count:** an explicit set beating a listed bound (claim `a(n) >= k`, checked by
  verify.py); otherwise reproductions recorded as such.
- **First attack:** reuse the incremental-count local search idea (count collinear pairs per
  cell) with a symmetry group imposed; run in sessions 2026-12-13 (account A: noline_ls.c;
  account B: c3l_ls.c).

## Plan

search.py builds the quadric sets {(x, y, x^2 - e y^2 mod p)} (e a non-square mod p), runs the
C local searches noline_ls.c (`--ls`, account A) and c3l_ls.c (`--tabu`, account B), and records
the quadric sets plus every set in data/ls_*.txt and data/tabu_*.txt into result.json;
verify.py re-checks every triple's cross product with plain ints.

### Literature check 2026-12-21 (n = 14..18)

OEIS A399138 (modified 2026-12-20): bounds for n <= 11 only. Nishida, arXiv:2612.00585v1: a(7) >= 74
only. Kudriashov, Zenodo 23938075 v1.7: n <= 11. DataCite: Usta, Zenodo 25362645 (18 Dec 2026),
a(9) >= 117 and upper bounds for n = 9..11; Zenodo 25446418 (20 Dec 2026), a(7) <= 82. GitHub
(iwasborninbali/a399138-witnesses, umitkaanusta/no-three-in-cube and others): n <= 11. MathWorld
(16 Dec 2026): n = 7, 8. No stated bound for n = 14..18 beyond p^2 at n = 17 and monotonicity.
