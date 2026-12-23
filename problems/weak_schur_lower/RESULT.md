# Result: Weak Schur numbers WS(7), WS(8), WS(9)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Correction (2026-12-18)

**Not a record.** The three bounds below were already on Leaps in Bounds (leapsinbounds.org,
weak Schur page, certificates dated 2026-11-08, before this problem was added on 2026-12-16), and
have since been beaten there: WS(7) >= 2182 (Eser, 2026-12-12), WS(8) >= 7114 (Amaru, Zenodo
10.5281/zenodo.24538011, 2026-11-25; also WS(10) >= 75682), WS(9) >= 23382 (Shelk-dev,
2026-11-28). The literature check below missed Leaps in Bounds; METHOD.md now lists it. Those
certificates were not re-checked here. The colourings and verify.py stay as a reproduction.

## Outcome

**WS(7) >= 2154, WS(8) >= 7002, WS(9) >= 22620**, each by an explicit colouring in result.json.
The printed bounds were 2146, 6976 (Rowley, arXiv:2011.11292) and 22536 (Ageron et al.,
arXiv:2112.03175). These are corollaries: the published constructions 4S+2, 13S+8 and 42S+24
applied to a strongly sum-free 6-colouring of [1, 538] (S(6) >= 538, McKenna 2026). We found no
source stating them. We found no way to raise WS(10) or WS(11) from the new base. Larger k (WS(12) and up) would need
Ageron et al.'s wider templates, which we have not built.

## How it was checked

- `python3 problems/weak_schur_lower/verify.py` (exit 0, under 1 s): for every colour class C of each
  colouring, every x in C has no y in C with y != x and x + y in C, using exact integer bitsets;
  the base word is checked strongly sum-free. The bitset check equals a plain double loop on 300
  random small words (test_problem.py).
- Controls: 2 good (WS(2) >= 8; the three constructions on S(1) and S(2), including the exact
  WS(4) = 66), 8 bad (one colour changed in the WS(7) and WS(9) colourings, a 67-colouring with 4
  colours, a base word that is weak but not strong, length mismatch, symbol out of range, float k,
  empty list).
- `python3 problems/weak_schur_lower/search.py --out result.json` rebuilds result.json exactly from
  s6_538.txt. An earlier scratch run built the same three colourings and checked them with a
  separate bitset script.

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/second_checks.py`. It shifts each colour class against
itself. It also refuses a damaged copy of each. This is not a review of the statement or of the
literature check.

## Dead ends

- Extending the WS(7) colouring to [1, 2155]: tabu search over all of [1, 2155] (recolour one
  number, minimise monochromatic x + y = z with x != y), started from the 2154 colouring plus a
  random colour for 2155: 4 runs of 480 s (seeds 11 to 14, about 57M moves each) all stalled at one
  bad triple. The same code finds WS(4) = 66 from scratch but not WS(5) = 196, so it is too weak to
  rule anything out. Next: a SAT or exact search on the top few hundred numbers with the rest fixed.
