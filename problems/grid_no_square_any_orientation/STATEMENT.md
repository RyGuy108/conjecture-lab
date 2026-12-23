# OEIS A240443: largest square-free subsets of the n x n grid

- **Field:** combinatorics
- **Source:** OEIS A240443 (H. Ludwig, May 2014), https://oeis.org/A240443
- **Added:** 2026-12-21

## Statement

For n >= 1 let G_n = {0, ..., n-1}^2. Four distinct points of G_n form a square (in any
orientation) when they are the vertices p, p + v, p + v + w, p + w of a square with
v = (a, b) a nonzero integer vector and w = (-b, a) (its 90-degree rotation); axis-parallel
squares (b = 0) and tilted squares (a, b both nonzero) both count. a(n) = A240443(n) is the
largest size of a subset S of G_n such that no four points of S form a square. This record is
about explicit lower bounds a(n) >= k, each given by a witness set S of size k checked by
verify.py. No Lean.

## Literature check

- **Searches (2026-12-21):** OEIS A240443 (opened via WebFetch, both the page and /internal;
  revision #76, Dec 02 2026); OEIS A288425, the complementary minimum hitting set (opened);
  web search "OEIS A240443 square-free subset n x n grid any orientation" (returned A240443,
  A240444, A288425, A227133, A152125, the math-fun thread); web search "\"A240443\" lower bound
  n x n grid no square zenodo OR arxiv 2026" (returned arXiv:2601.14465, 2605.21015, 2610.20034,
  2305.00825, none with values for n >= 11); web search "largest square-free point set grid
  \"no four points\" square any orientation 17x17 OR 20x20 lower bound" (returned 2601.14465,
  Sillke's avoid-problems list, unrelated rectangle-free and 17x17 colouring pages);
  `gh search repos "A240443"` (one repo: williampotato/square-free-binary-grids, whose
  description is exact enumeration for n = 8, 9; the page itself could not be read, fetch
  service rate limit, two tries); `gh search code "A240443"` (LODA program, a Lean
  sequencelib entry with maxIndex 10, OEIS mirrors; no bounds beyond the OEIS ones);
  `gh search repos "square-free grid no four points square"` (nothing). DataCite API
  (Zenodo, figshare) could not be reached from this session (proxy refused
  api.datacite.org; a WebFetch of the API also failed), so Zenodo is not checked.
- **Sources:** OEIS A240443 (read 2026-12-21). OEIS A288425, E. Wynn, Jun 2017 (read
  2026-12-21). P. Karpov, "Maximal density subsquare-free arrangements", InvMem N20,
  2016-02-22, last edit 2016-06-04, http://inversed.ru/InvMem.htm#InvMem_20 (stored copy read
  2026-12-21; tabu search and simulated annealing; table for N = 10..16). math-fun thread
  "Square-free subsets of the integer grid" (K. Lynch, A. Wechsler, Aug 2017; read 2026-12-21;
  no values beyond n = 10). M. Jánosik, A. Nádor, Z. L. Nagy, L. B. Simon, "Avoiding
  configurations of small size in the square grid", arXiv:2601.14465 (Jan 2026; HTML v2
  read 2026-12-21; asymptotic bounds only). E. Wynn, arXiv:1810.12975 (abstract read
  2026-12-21; SAT encodings, no values for this problem on the abstract page).
- **What is known:** a(1..10) = 1, 3, 6, 10, 15, 21, 27, 34, 42, 50 (a(10) by D. Stadlthanner
  with integer programming, Apr 2020). Lower bounds: a(11) >= 58, a(12) >= 67 (R. Israel,
  Apr 2016); a(13) >= 76, a(14) >= 86, a(15) >= 95, a(16) >= 106 (P. Karpov, Jun 2016; the
  same numbers on his InvMem page). Nothing stated for n >= 17 in any source found.
  Asymptotically a(n) = Omega(n^{3/2} / e^{O(sqrt(log n))}) and a(n) = O(n^2 / (log log n)^c)
  (arXiv:2601.14465, Thms 3.22, 3.23, the upper bound credited to Prendiville and
  Shkredov-Solymosi).
- **Verdict:** open for n >= 11. This problem reproduces the six published lower bounds for
  n = 11..16 (no improvement found) and gives explicit lower bounds
  for n = 17..24, for which no earlier source was found (searches of 2026-12-21; the
  williampotato/square-free-binary-grids page not read, Zenodo not searched) (easy farming with the same search; these are not hard records).

## Target screen

- **Why this target:** OEIS 'hard, more' sequence with only 2016 lower bounds for n = 11..16
  and nothing for n >= 17; an easy, obscure finite-case target.
- **Best known and the gap:** a(11..16) >= 58, 67, 76, 86, 95, 106 with no matching upper
  bounds; a(n) for n >= 17 has no recorded bound beyond trivial monotonicity.
- **What would count:** an explicit set beating a 2016 bound (claim a(n) >= k + 1); explicit
  bounds for n = 17..24, said to be farming; reproductions recorded as reproductions.
- **First attack:** swap tabu search at fixed size with incremental square counts (sqw.c),
  plus exact SAT over sets invariant under a symmetry of the square, to shrink the search.

## Plan

sqw.c keeps |S| = K and swaps one point out of a random violated square for the cheapest point
outside S, with short tabu tenures; each time no square is left it records S and raises K.
search.py compiles and runs it, writes data/tabu_n<n>_k<k>.txt, builds result.json, and
holds the symmetric-SAT screen. verify.py re-reads the grids and checks squares by a
different method (every ordered pair of points of S as a side, plus every pair as a
diagonal), with a self-test that the side method counts n^2(n^2-1)/12 squares in the full grid.
