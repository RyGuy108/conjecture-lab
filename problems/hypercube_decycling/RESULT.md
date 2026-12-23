# Result: Decycling number of the hypercube Q_n for n = 9..13

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproduction, no new bound. `result.json` holds explicit induced forests that give

| n | forest | ∇(Q_n) <= | known (source) |
| --- | --- | --- | --- |
| 5 | 18 | 14 | = 14 exact (Beineke-Vandell) |
| 6 | 36 | 28 | = 28 exact |
| 7 | 72 | 56 | = 56 exact |
| 8 | 144 | 112 | = 112 exact |
| 9 | 276 | 236 | 226..236 (Pike 2003) |
| 10 | 552 | 472 | 457..472 (Pike) |
| 11 | 1096 | 952 | 923..952 (Pike) |
| 12 | 2176 | 1920 | 1863..1904 (Pike); ours is 16 weaker |
| 13 | 4352 | 3840 | 3756..3840 (Pike) |

So Pike's upper bounds 2^{n-1} - A(n,4) are reproduced for n = 9, 10, 11, 13 with explicit
forests; for n = 12 the recorded forest uses a linear code (128 words) instead of a
nonlinear (12,144,4) code and is 16 vertices short. No forest larger than Pike's was found
for any n (277 in Q_9 was not reached).

One structural observation, not a new bound: the recorded 276-vertex forest in Q_9 and the
1096-vertex forest in Q_11 are not of Pike's form. Their complements D are not independent
(e(D) = 13 and 45 edges; another run found a 276-forest with e(D) = 7), with trees of up to
23 vertices. Pike's theorem says only that *some* minimum decycling set is independent when
his bound is tight, so this contradicts nothing.

## How it was checked

- `python3 problems/hypercube_decycling/verify.py` (0.06 s): for each entry, vertices
  distinct, sorted and in range, claim = 2^n - |F|, union-find finds no edge inside one
  component, and edges = vertices - components by a separate depth-first count.
- Controls: `controls/verify/good/` (a Q_3 path, the Q_8 and Q_9 forests) accepted;
  `controls/verify/bad/` rejected: the Q_9 forest plus one vertex that closes a cycle
  (277), a claim of 235 with 276 vertices, a repeated vertex, vertex 512 in Q_9, a 4-cycle
  in Q_3, a float, a truncated file, a missing key, an empty list.
- `python3 -m pytest -q problems/hypercube_decycling` (20 tests, about 9 s): recorded
  bounds, controls, verify.py agreeing with a leaf-peeling acyclicity test on 300 random
  subsets of Q_2..Q_5, lifts of every forest of the folded 4-cube being forests, and
  search.py reaching the exact values for n = 5..8 in 2 s each.

How the witnesses were made (gcc 13.3.0, Python 3.13; annealing is time-based, so reruns
give other forests of the same sizes, not the same files):

- n = 5..8: `search.c` on Q_n, 5 s, seed 1, p = 0.02 (each value reached in under 0.1 s).
- n = 9: Q_9, 60 s, seed 1, p = 0.02 (`search.py 9 60 1 OUT.json`).
- n = 10, 11: Q_n directly, 70 s and 80 s, seed 1, p = 0.02; 552 and 1096 were reached
  within 1 s and never improved.
- n = 12: start = all odd-weight vertices plus the greedy distance-4 lexicode in the even
  half (128 words, 2176 vertices), then 85 s of annealing, seed 2: no change.
- n = 13: a forest of 272 in the quotient Cay(F_2^9, S) with S = the 9 unit vectors and
  203, 346, 295, 412 (all of odd weight, so the quotient is bipartite), 60 s, seed 1,
  p = 0.03, lifted by `search.lift` to the 16 * 272 = 4352 vertices of Q_13 that map into
  it. verify.py checks the lifted forest in Q_13 directly and does not rely on the lift.

`search.py N SECS SEED OUT.json [--m M --gens ...] [--p P] [--start FILE]` reruns each
search (for n = 13: `--m 9 --gens 1,2,4,8,16,32,64,128,256,203,346,295,412 --p 0.03`).

## Review

Not reviewed.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/second_checks.py`. It removes vertices with at most one
neighbour until none is left, which happens exactly for a forest. It also refuses a damaged copy of
each. This is not a review of the statement or of the literature check.

## Dead ends

Total search compute about 40 minutes on one core (2026-12-21).

- **Q_9, target 277:** feasible-forest annealer (insert v, delete all but one F-neighbour
  per tree), seeds 1..3, p in {0.005, 0.02, 0.035, 0.08}, 60-90 s each (about 8 minutes):
  best 276 every time (p = 0.005 and 0.08 stalled at 272). Using
  |F| = (n 2^{n-1} - e(D) - c)/(n-1), every 276 found had e(D) + c = 96 (0 + 96, 7 + 89,
  13 + 83); 277 needs e(D) + c <= 88. The screening annealer (fixed size,
  cyclomatic-number penalty) earlier left one cycle at 277.
- **Quotients Cay(F_2^8, S), 256 vertices:** n = 9 with S = unit vectors plus one vector of
  weight 2..8: best 137 (lifts to 274 < 276). n = 13 with four extra odd-weight vectors
  (kernel distance 4), seeds 1..4 and p in {0.01, 0.02, 0.04, 0.08}, up to 30 s: always 136,
  which lifts to exactly Pike's 4352; 137 would have beaten it. Non-bipartite choices of S
  were much worse (100..132).
- **Quotients Cay(F_2^9, S), 512 vertices:** n = 11 (need 275): 264; n = 12 (need 275): 272;
  n = 13 (need 273): 272 with two different S, 60 s each. A quotient forest of Pike's
  type only uses linear codes, so it cannot reach Pike's bound when A(n,4) needs a
  nonlinear code (n = 9..12); beating Pike in a quotient needs a non-Pike structure there.
- **Q_12 directly:** 85 s from a random start reached only 2078; 85 s from the
  odd-vertices-plus-lexicode start (2176) did not move. A (12,144,4) code (needed for
  Pike's 2192) was not constructed.
- **Two-layer construction (by hand):** Q_9 = Q_8 x K_2 with odd + extended Hamming code in
  one layer and even + a translated code in the other gives 288 vertices, but the contracted
  tree graph is 2-regular with a double edge at every codeword pair, so 16 vertices must go:
  272.
