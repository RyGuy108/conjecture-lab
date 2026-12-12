# Result: Cube no-four-coplanar: large point sets in the n×n×n grid

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**b(28) >= 58**: an explicit 58-point set in {0..27}^3 with no four coplanar (result.json, n = 28).
The best value found in the literature check is b(28) >= 56 (arXiv:2609.25133 Table 1, via
b(27) >= 56; no own configuration for n = 28). It also exceeds 57, the bound that would follow
by deleting the planes x, y, z = 28 from the unpublished 66-point set for n = 29 of the 2016
AZsPCs contest (as cited in arXiv:2609.25133). So this is a new lower bound, pending review.
Also recorded: a 54-point set for n = 26 (a reproduction: equals the best known 54, which comes
by monotonicity from the unpublished contest set for n = 23; beats the paper's own 53).

## How it was checked

- `python3 problems/cube_no_four_coplanar/verify.py` (exit 0, < 1 s): integer coordinates in
  range, distinct, size = claim_size, and all C(58,4) = 424,270 determinants det[q-p, r-p, s-p]
  nonzero (plain Python ints). Controls: 2 good (search outputs for n = 5, 6), 6 bad (one
  coplanar quadruple, out of range, duplicate, float, wrong size, collinear second witness).
- Found by `coplanar_ls.c` (gcc -O2, tabu / min-conflicts with fixed K, incremental counts of
  coplanar triples per cell): `./coplanar_ls 28 50 7 900 out.txt` reached K = 58 after
  256,465 steps (399 s CPU, one core, shared machine). Seed-dependent; not bit-reproducible
  across machines with different clock speeds because of the time limit. Wrapper:
  `python3 problems/cube_no_four_coplanar/search.py 28 50 7 900 --record`.
- n = 26: `./coplanar_ls 26 45 21 600 out.txt` reached 54 in 6 s, nothing better in 600 s.

## Review

None yet.

## Dead ends

- Sanity reproductions: the same search reaches the known optima b(4) = 10, b(5) = 13, b(6) = 16,
  b(8) = 20 in <= 30 s, but only 22 at n = 9 (best 23) and 30 at n = 13 (best 32) in 60 s.
- n = 28 from the 58-set, K = 59, 300 s: no valid set. First run's K = 59 phase (~500 s): none.
- n = 27, 300 s: 55 (best known 56). n = 25, 300 s: 52 at 15 s (best 54 implied, 53 explicit).
- Variants tried at n = 13, 60 s each, all 30 or less: age-based tie-breaking (AGE=1), ARW-style
  iterated local search on valid sets (ILS=1), and C3-symmetric orbit search (GENS=c3, 29).
- Not tried: n = 20, 21, 22, 24; longer runs; other symmetry groups; seeding from paper witnesses.
