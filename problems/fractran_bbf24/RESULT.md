# Result: Fractran busy beaver BBf(24): deciding holdouts

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No size-24 holdout was decided. Status stays `open`; `result.json` has `"decided": []`.

What was found (evidence, not a decision):

- Of the 2117 programs in `sz24_2117.txt` (copied here as `holdouts_sz24_2117.txt`,
  same sha256 as below), 2002 are flagged Hydra-like by the unofficial file
  `sz24_2002_hydra_unofficial.txt`; the other 115 fall in 62 of the 1096 classes of
  `sz24_1096_eqv_2117_unofficial.txt`. I did not sample the 2002 Hydra-like ones.
- Cycle-accelerated simulation (3 s each, big ints): 110 of the 115 grow exponentially
  (registers of 4,000 to 13,000 bits) with no halt. The other 5 grow only polynomially:
  `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]`, `[2/15, 11/42, 99/2, 49/3, 5/11, 2/7]`,
  `[7/15, 11/42, 99/7, 4/3, 5/11, 7/2]`, `[77/15, 1/42, 9/7, 4/3, 5/11, 15/2]`,
  `[77/15, 1/42, 9/7, 4/3, 5/11, 77/2]` (identical rule-use counts; they look like one
  machine relabelled, not proved).
- For P = `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]` (the README's "investigate more" holdout)
  I derived by hand a macro map on S(n,e) = 2·5^n·11^e, the state right after rule 10/11
  fires: S(n,e) -> S(n+1, f(n,e)) (`search.slow_macro`, restated as `verify.next_ne`). P halts
  in the iteration from S(n,e) iff n ≡ 1 (mod 3) and 3e = n + 2 (checked over n < 400,
  e < 900). The run reaches S(1,3) at step 4. verify.py re-checks the map against direct
  integer simulation for the first 300 iterations (141,978 steps); search.py checked 4,367
  iterations (3·10^7 steps) the same way.
- Iterating the macro map (`macro257.c`, int64, no overflow: max e < 2·10^11) from (1,3)
  for 10^11 iterations: no halt. If the map is right for all n, P does not halt before
  n = 10^11 + 1, i.e. not within roughly 7·10^21 steps. This rests on the hand derivation,
  which is checked only for the first 4,367 iterations, so it is not a claim.
- Heuristic: in x = e/n the map is close to x -> 2 - 6x (x < 1/3) or x -> x - 1/3, so the
  halting target (e within O(1) of n/3) has chance about 1/n per step: "probviously" halting
  eventually, with no visible invariant. Near misses |e - (n+2)/3| <= 12 occur (about 5 per
  offset per 2·10^9 iterations), with no visible modular obstruction.
- BBf(23): all 13 programs in `sz23_13.txt` grow exponentially (3,800 to 11,800 bits within
  3 s each); none looked tractable in this session.

## How it was checked

- `python3 problems/fractran_bbf24/verify.py` (0.3 s): holdout list hash; no decided entries;
  macro-map agreement for 300 iterations by plain integer Fractran. Controls: 2 good, 8 bad (all pass/fail as expected; also run by
  test_problem.py). `verify.py` is not yet listed in status.toml: listing it changes the
  generated README table row, which this agent may not edit.
- `python3 problems/fractran_bbf24/search.py record` rewrites `result.json` (0.3 s).
- `python3 problems/fractran_bbf24/search.py sample 30000000` runs `sim.c` on every holdout.
- `gcc -O2 -o m macro257.c && ./m 100000000000`: 8 min, prints `RUN n=100000000001`.
- Sanity check of the C simulator: BBf(21) champion `[7/15, 4/3, 27/14, 5/2, 9/5]` halts
  after 31,957,632 steps, matching the wiki.
- Python 3.13, gcc (system), 2026-12-12. Downloads (kept outside the repo), sha256:
  `sz24_2117.txt` 9c001decbdc94ebfa6f260a37569874989e9bcb5948875ae0ee2eea8996175f8;
  `sz24_1096_eqv_2117_unofficial.txt` b8772ca77420532b108eb21d3afade57035b827ce201c8169d0348173e57221a;
  `sz24_2002_hydra_unofficial.txt` 9addb26d111521f98779 (prefix);
  `sz23_13.txt` 25c189b1fb211d1d5ef5bed325b351813e1281b24d46b2361f773329c0ba91f2.

## Review

None (status `open`).

## Dead ends

- Plain C simulation, 3·10^7 steps, one program per class of the 115: nothing halted.
- Cycle acceleration (periods up to 24), 3 s per program, all 115 non-Hydra and the 13
  BBf(23) holdouts: nothing halted, no translated cycler found.
- Macro map of P to 10^11 iterations: no halt. Pushing further only adds log-scale evidence.
- No non-halting certificate shape was found or tried in code; the 110 exponential growers
  have Collatz-like phase maps (e.g. `[1/15, 2401/3, 27/77, 10/49, 33/2]`: phases
  (a, 1, c, 0/1, 1) with a - c doing a drifting random walk), like the Hydra family.
