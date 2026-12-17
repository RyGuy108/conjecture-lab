# Result: Halving lines: point sets with many halving lines (lower bounds on h(n))

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**h(34) >= 81 and h(36) >= 87**: explicit sets of 34 and 36 integer points in general position
with 81 and 87 halving lines (result.json). The best values found in the literature check are
h(34) >= 79 and h(36) >= 84 (point-set column of Bereg–Haghpanah's table, CALDAM 2020), and
80 and 84 halving lines in the public 2026 crossing-number sets (see STATEMENT.md), the
drawings that Patel (Zenodo, Dec 2026) proves crossing-optimal; a second independent check
(2026-12-17) also found 80 and 84 as the best earlier sets and recounted 81 and 87 for the
sets here. New lower bounds, pending review. For comparison, Bereg–Haghpanah's pseudoline bounds are
81 <= h~(34) <= 86 and 88 <= h~(36) <= 94, so h(34) <= 86 and h(36) <= 94.

## How it was checked

- `uv run python problems/halving_lines_lower/verify.py` (exit 0, < 1 s): integer coordinates,
  distinct points, no collinear triple (all C(n,3) integer cross products), and for every pair
  a direct count of the points strictly to the left; plain Python ints. Controls: 1 good
  (n = 12, 18 halving lines, the known h(12)), 7 bad (over- and under-claimed count,
  collinear triple, duplicate point, float coordinate, wrong n, missing point).
- An earlier brute-force counter written separately (O(n^3), also checks general position)
  gave the same counts, 81 and 87.
- Search: `hopt.c` (gcc -O2 -lm), simulated annealing over integer coordinates, exact
  __int128 orientation tests (see STATEMENT.md, Plan). One core, shared 4-core machine:
  - n = 34: seeded from the public leaps-in-bounds certificate
    rectilinear-crossing-34-upper-16619 (80 halving lines), 120 s run: 81 within 2 s.
  - n = 36: seeded from rectilinear-crossing-36-upper-21174 (84 halving lines), 150 s run,
    seed 12: 85, 86, 87 within 4 s. A further 400 s from the 87-set (seed 31) found nothing better.
  Runs are time-limited and seed-dependent, so not bit-reproducible; the recorded sets are
  the certificate. `search.py --record FILE...` writes result.json from the output files.

## Review

None yet.

## Dead ends

- Same search, 120-300 s per n from the best public crossing sets, no improvement over the
  best known value at n = 37 (148), 38 (98), 40 (105), 42 (114), 44 (120), 46 (124), 48 (131),
  50 (141), 52 (147), 58 (168); n = 35 reproduced 137 (best known 137).
- Growing the 36-point set to 38 points (two random points added, 300 s): only 92 (best 98).
  Adding two points to the 34-point set and annealing at n = 36 (200 s): only 81.
- Not tried: odd n above 37, n > 60, longer runs, other move types (swaps of two points,
  moves along k-edges).
