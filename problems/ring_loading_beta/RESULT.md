# Result: Schrijver–Seymour–Winkler ring loading constant: lower bound by finite certificate

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproduction, not a new result: beta = C_95 ≥ 9/8, from Maks23's published m = 14 certificate
(AlphaEvolve problem repository issue #12, 8 Oct 2026; entries in (1/16)Z), re-checked exactly
over all 2^14 sign choices. `result.json` holds it. Our C evaluator and verify.py both give
alpha = 9/8 with 52 minimizing choices under k = 1..m (matching the issue), and 3/4 under the
k = 1..m-1 convention (matching V. Yadav's "unpadded" remark there). Nguyen's m = 15 instance
also gives 9/8 (a good control). No instance with alpha > 9/8 was found; the gap to the upper
bound 13/10 (Däubel 2022) is unchanged. Nothing here would qualify for Tao's repository: the
README's rules record improvements of a bound, and 9/8 is already the recorded value.

Account B, 2026-12-13 (sessions `b-lp-ascent` and `motif-blocks`, run in parallel with account
A's lp_ascent.py round above; B's own scripts are in `extra/`): still nothing above 9/8. A trust-region LP/MILP
ascent on the continuous (u, v) (witness choice by MILP over the near-minimising choices) and an
exact block-move search built from the two 9/8 certificates found no instance with alpha > 9/8
for 14 ≤ m ≤ 22 in the ranges listed under Dead ends. One structural fact was checked and is now
a test: alpha is invariant under the "Möbius rotation" that moves the last pair to the front
with u and v swapped (z_m becomes -z_m in front; the values |2P_k - S| for k = 1..m are permuted,
with k = m taking the place of k = 0). So an instance is really a circle of 2m pairs whose
antipodal pairs are swapped; Maks23's certificate is in addition invariant under a reflection of
that circle, and both 9/8 certificates share the block (12,2),(5,11),(4,4),(11,5),(2,12),(8,8)
(units of 1/16).

## How it was checked

- `python3 problems/ring_loading_beta/verify.py` (about 0.1 s): reads `result.json`, checks
  integer data, 0 ≤ u_i, v_i, u_i + v_i ≤ N, and enumerates all 2^m choices with Python ints;
  compares alpha with the claim as a Fraction. Exit 0.
- Controls: `controls/verify/good/` (Maks23 m = 14, Nguyen m = 15, m = 1 with alpha = 1/2) all
  accepted; `controls/verify/bad/` (claim 5/4, the k ≤ m-1 value 3/4 claimed under our
  convention, one entry perturbed (true 17/16), last pair dropped (true 7/8), u + v > 1,
  negative entry, float entry) all rejected.
- `python3 -m pytest -q problems/ring_loading_beta`: also checks the C evaluator in ring_sa.c
  against verify.py's brute force on 60 random instances (m ≤ 10).
- Local ascent (2026-12-13, numerical evidence only, not checked by verify.py):
  `python3 problems/ring_loading_beta/lp_ascent.py` (gcc + numpy, one core, about 7 min);
  output kept in `lp_ascent_output.txt`. Found nothing above 9/8; see Dead ends.
- Search: `python3 problems/ring_loading_beta/search.py` (gcc, one core, 631 s wall on
  2026-12-12). Prints one line per run; writes `result.json`.

Account B (2026-12-13):

- 2026-12-13 searches (scripts in `extra/`; they need numpy and highspy, which are not repo
  dependencies; run here with Python 3.13.18, numpy 2.5.5, highspy 1.16.1 and gcc 13.3.0, which compiles the
  C helpers to a temporary directory). All one core, `OMP_NUM_THREADS=1`:
  - `python extra/lp_warm.py one 1 OUT.jsonl` (120 s), `... two 2 OUT.jsonl` (271 s),
    `... scale 3 OUT.jsonl` (86 s);
  - `python extra/lp_basin_hop.py maks23_m14.json 11 14 18 900 0.01 OUT.jsonl` and
    `... nguyen_m15.json 12 15 20 900 0.01 OUT.jsonl`, `... random 13 14 20 600 0.02 OUT.jsonl`;
  - `python extra/motif_search.py 21 450 12 22 0.3 OUT.jsonl`, `... 22 450 16 22 1.0 OUT.jsonl`,
    `... 51 600 14 22 0.6 OUT.jsonl 3`, `... 52 300 14 22 0.4 OUT.jsonl 2`.
  Logs are not committed (they hold only the summaries quoted under Dead ends).
- `test_problem.py` also checks the Möbius-rotation, reversal and u/v-swap invariance of alpha
  with verify.py's brute force on 40 random instances (m ≤ 9).

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/second_checks.py`. For each possible total S it walks the
reachable prefix sums, instead of listing the 2^14 sign choices. It also refuses a damaged copy of
each. This is not a review of the statement or of the literature check.

## Dead ends

Search space (exact alpha on integer numerators over N; moves: change u_i or v_i by up to 2,
shift between u_i and v_i, swap two pairs; Metropolis; 300,000 steps per run):

- Random starts, N in {16, 20, 24, 32}, m in {12, 14, 16, 18, 20}, scoring alpha with
  minimizer count as tie-break (dw = 0) or a softmin over near-minimal choices (dw = 4):
  all 40 runs ended at alpha = 1 exactly (usually 4 minimizers). alpha = 1 is a strong
  attractor; this annealer does not even reach Skutella's 11/10 from scratch.
- Warm starts from the Maks23 (m = 14) and Nguyen (m = 15) 9/8 instances, rescaled to
  N = 32 and N = 48, with 0, 1, 2 or 4 zero pairs inserted at random positions (m up to 19),
  T0 in {0.5, 1.5}: 48 runs; 38 returned the start unchanged at 9/8 (minimizer count only
  multiplied by 2 per inserted zero pair), 10 drifted down (to 1 or 35/32) under the softmin
  score. No single-pair move of size ≤ 2/N (N = 32, 48) from these instances kept alpha ≥ 9/8
  while lowering the minimizer count, consistent with Maks23's numerical local-optimality note.
- Exact-model branch and bound (lp_ascent.py, 2026-12-13). alpha is a min over z of a max of
  pieces linear in x = (u, v) with coefficients in {0, +-1}, so max_B alpha over a box B is a
  disjunctive LP; B&B over (z, piece) choices with lazily generated z, own float simplex,
  incumbent 9/8, tolerance 1e-7. B = Maks23's m = 14 instance with zero pairs inserted; old
  pairs within l_inf radius r, new pairs in [0, rn]^2 (u + v <= 1). Exhausted with nothing
  above 9/8 + 1e-7 (floats, so evidence, not proof):
  - m = 14: r = 0.02 (matches Maks23's MILP note) and r = 0.05.
  - m = 15: one extra pair at each of the 15 positions, r = 0.03, rn = 0.25.
  - m = 16: 6 random position pairs, m = 17: 4 triples (r = 0.02, rn = 0.05);
    m = 18: 2, m = 19: 2, m = 20: 1 position sets (r = 0.01, rn = 0.02).
  - Not exhausted: m = 20 at positions [1, 6, 8, 10, 11, 12] (60 s, open bound 1.12571);
    m = 15 with the new pair over its full range rn = 1 (40 s test, open bound 1.14).
    Larger boxes blow up: r = 0.1 at m = 14 left the bound open at about 1.31 after 300 s.
- Trust-region LP ascent (heuristic) from 8 random restarts per m = 15..20 (extra pairs random
  in the simplex, old pairs moved by up to 0.03): best 1.11538 (m = 15), 1.09239 (m = 16),
  1.07143 (m = 17), 1 for m = 18..20. The same ascent climbs from the 9/10-scaled certificate
  back to exactly 9/8 (test), so it works, but random starts fall into lower basins.
- Not tried: m > 20, structured families (periodic or palindromic patterns), larger exhaustive
  boxes (need a better LP relaxation than dropping unfixed z, or a MILP solver).

Account B, 2026-12-13, LP/MILP trust-region ascent on continuous (u, v) (`extra/lp_ascent.py`, B's
own script, separate from account A's top-level lp_ascent.py; floats, so a
heuristic; every reported value was the exact-to-rounding DFS value of the end point):

- Local test at the two 9/8 certificates (m = 14, 15), no extra pair: the MILP over the 52
  minimising choices and their tied witnesses finds no ascent at any trust radius from 0.02 down
  to 3·10^-7 (reproduces Maks23's numerical local-optimality note).
- One free extra pair at every insertion position (15 and 16 positions), pair sizes u + v drawn
  up to 0.05, 0.2, 0.5, 1, three draws each: 372 ascents (m = 15 and 16). Best exactly 9/8
  (196 runs climbed back to 9/8; the rest stopped at 1, 10/9, 11/10, 17/16 and other local maxima).
- Two free extra pairs at random positions, sizes up to 0.1, 0.3 or 1, optional jitter 0.01 or
  0.03 on all coordinates: 300 ascents (m = 16 and 17). Best exactly 9/8 (75 runs); 108 ended at 1.
- Scaled copies (factor 0.8, 0.9, 0.95) with 1 to 3 random extra pairs: 240 ascents (m = 15..18).
  Best exactly 9/8 (9 runs).
- Basin hopping (perturb: jitter of size 0.01..0.08, resample 1..3 pairs, insert / delete / swap
  pairs, Möbius rotation plus block jitter; ascend; Metropolis T = 0.01): from Maks23, m in
  14..18, 198 hops in 900 s; from Nguyen, m in 15..20, 299 hops in 900 s; from a random start,
  m in 14..20, 125 hops in 600 s, best 1.038 (94 hops ended at exactly 1). Never above 9/8; the best non-9/8 local maxima seen were 10/9, 1.1154
  (about 29/26), 1.1087 and 1.1034.
- From random starts at m = 10 and 14 (8 trial ascents) the ascent stops at 0.89..1, so it only
  works as a polishing step; the landscape has very many strict local maxima.

Account B, 2026-12-13, exact block-move search on the Möbius circle (`extra/motif_search.py`; every move
evaluated exactly by integer DFS):

- N = 16, m in 12..22 (T = 0.3) and m in 16..22 (T = 1.0), 450 s each: 4.5 and 3.6 million
  exact evaluations; best 18/16 = 9/8. Accepted states covered every m in range.
- N = 48 (the 9/8 blocks scaled by 3, plus moves of ±1..3/48 on single coordinates), m in 14..22,
  600 s: 5.3 million exact evaluations; best 54/48 = 9/8. N = 32 likewise (moves of ±1..3/32), 300 s: 2.6 million evaluations; best 36/32 = 9/8.
  (A first N = 48 run of 10.7 million evaluations had the fine moves switched off by a bug, so it
  only repeated the N = 16 search; it also found nothing above 9/8.)
- Not tried: a global (non-local) cutting-plane MILP over all witnesses for fixed m; denominators
  other than 16, 32, 48 in the exact search; m > 22 (verify.py caps m at 22).
