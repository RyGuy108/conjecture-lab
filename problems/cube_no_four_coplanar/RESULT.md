# Result: Cube no-four-coplanar: large point sets in the n×n×n grid

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
say what was known before.

**b(28) >= 59**: an explicit 59-point set in {0..27}^3 with no four coplanar (result.json, n = 28).
The best earlier value we had found was b(28) >= 57: the 66-point set for n = 29 from the AZsPCs
"Tetrahedra" contest (Foden) is published in the contest's final report
(azspcs.com/Contest/Tetrahedra/FinalReport, read 2026-12-18), and its best 28 x 28 x 28 sub-box
keeps 57 points. (First stated here as 56 from arXiv:2609.25133 Table 1, because the contest
sets were taken to be unpublished; corrected 2026-12-18.) Not new: S. Park published a 59-point
set first (Zenodo record 23868353, v2, 1 Nov 2026); ours was found separately.
(History: 58 by tabu search on 2026-12-12; 59 by the exact exchange search of 2026-12-13.)
Also recorded: a 54-point set for n = 26 (a reproduction: equals the best known 54, which comes
by monotonicity from the unpublished contest set for n = 23; beats the paper's own 53).

## How it was checked

- `python3 problems/cube_no_four_coplanar/verify.py` (exit 0, < 1 s): integer coordinates in
  range, distinct, size = claim_size, and all C(59,4) = 455,126 determinants det[q-p, r-p, s-p]
  nonzero (plain Python ints). Controls: 2 good (search outputs for n = 5, 6), 6 bad (one
  coplanar quadruple, out of range, duplicate, float, wrong size, collinear second witness).
- The earlier 58-set was found by `coplanar_ls.c` (gcc -O2, tabu / min-conflicts with fixed K, incremental counts of
  coplanar triples per cell): `./coplanar_ls 28 50 7 900 out.txt` reached K = 58 after
  256,465 steps (399 s CPU, one core, shared machine). Seed-dependent; not bit-reproducible
  across machines with different clock speeds because of the time limit. Wrapper:
  `python3 problems/cube_no_four_coplanar/search.py 28 50 7 900 --record`.
- n = 26: `./coplanar_ls 26 45 21 600 out.txt` reached 54 in 6 s, nothing better in 600 s.
- 59-set (session 2026-12-13 exhaustive-nbhd): deterministic, no randomness. `nbhd.c` (gcc -O2)
  enumerates exactly, for a valid k-set S, every exchange "drop a set D of d points, add d+1 (or
  d) empty cells"; `plateau.py` walks breadth-first over equal-size swaps (deduplicated up to
  the 48 cube symmetries) and runs the exchange check on each set. From the 58-set of commit
  6a3a574 (s58.txt = "28 58" then its points:
  `git show 6a3a574:problems/cube_no_four_coplanar/result.json`, witness n = 28):
  `python3 problems/cube_no_four_coplanar/plateau.py s58.txt 5 6 200 1100` hits at the 3rd set
  (a 58-set one swap of <= 6 points away) after 26 s and writes plateau_hit.txt, the 59-set
  (it shares 48 points with the 58-set). Recorded with search.record; verify.py: exit 0.
- nbhd.c is checked against plain-Python brute force (all D, all A, every determinant) on
  random sets in {0..4}^3 and {0..5}^3 for d <= 2 and d <= 3: identical counts (test_problem.py).

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/second_checks.py`. It lists the plane through every three
points and checks that none comes up twice. It also refuses a damaged copy of each. This is not a
review of the statement or of the literature check.

## Dead ends

- Sanity reproductions: the same search reaches the known optima b(4) = 10, b(5) = 13, b(6) = 16,
  b(8) = 20 in <= 30 s, but only 22 at n = 9 (best 23) and 30 at n = 13 (best 32) in 60 s.
- n = 28 from the 58-set, K = 59, 300 s: no valid set. First run's K = 59 phase (~500 s): none.
- n = 27, 300 s: 55 (best known 56). n = 25, 300 s: 52 at 15 s (best 54 implied, 53 explicit).
- Variants tried at n = 13, 60 s each, all 30 or less: age-based tie-breaking (AGE=1), ARW-style
  iterated local search on valid sets (ILS=1), and C3-symmetric orbit search (GENS=c3, 29).
- Not tried (as of 2026-12-12): n = 20, 21, 22, 24; longer runs; other symmetry groups; seeding from paper witnesses.
- Session 2026-12-13 (push-59), same `coplanar_ls.c` (only change: it now logs `min_tot`, the fewest
  coplanar 4-subsets reached at the current K), gcc -O2, one core on a shared machine, no new bound:
  - n = 28, K = 59 seeded from the recorded 58-set: `./coplanar_ls 28 59 101 1200 out.txt s58.txt`
    (s58.txt = "28 58" then the 58 points), 744,448 steps in 1200 s: no valid 59-set; fewest
    coplanar 4-subsets reached = 1.
  - n = 28 unseeded: `./coplanar_ls 28 56 202 1080 out.txt`: valid 57 at 15 s, then K = 58 for
    the rest (695,296 steps total): no valid 58-set, min 1. So 58 is not routinely reproduced.
  - n = 25: `./coplanar_ls 25 50 303 360 out.txt`: valid 52 at 1.2 s, K = 53 min 1 (best known 54).
  - n = 24: `./coplanar_ls 24 50 404 360 out.txt`: valid 51 at 278 s, K = 52 min 1 (best known 54).
  - Reading: at every target the search stalls with exactly one coplanar quadruple left, a plateau
    tabu does not cross; more seeds of the same search look unpromising.
- Not tried: n = 20, 21, 22; symmetric search at n = 28; a different algorithm (e.g. clause
  weighting on quadruples, or exact search for the last point by completing a 58-set).
- Session 2026-12-13 (exhaustive-nbhd), exact, `nbhd.c`, one core:
  - The 58-set of commit 6a3a574 is a strict local maximum: no empty cell is free; for every
    d <= 7, no D of d points and A of d+1 cells give a valid 59-set (D with |F(D)| >= d+1 freed
    cells: d <= 3: 0, d = 4: 6, d = 5: 649, d = 6: 52,903, d = 7: 3,482,287; none completes).
    `./nbhd s58.txt 7` (161 s). Equal-size swaps of it: none with d <= 3, one with d = 4,
    none with d = 5, so 59 needed a detour through other 58-sets (the plateau walk above).
  - From the 59-set: `plateau.py s59.txt 5 6 300 1000` exhausted 103 59-sets (1 at depth 0, 10 at
    depth 1, 92 at depth 2 of the <= 6-swap graph; 191 distinct seen, 88 left in the queue)
    for every (drop d <= 5, add d+1) exchange: no 60-set (1004 s).
- Not tried: the rest of that queue and deeper plateau walks; d = 6, 7 exchanges from other
  59-sets; symmetry-restricted search at n = 28; the same exchange walk at n = 24, 25, 27.
