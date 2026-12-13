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

## Review

None yet.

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
