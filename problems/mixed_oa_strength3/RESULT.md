# Result: Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Nothing new yet; the status stays `open`. The best known value OA(80; 5·2^10; 3) of Pang,
Wang, Lin and Liu (Ann. Statist. 49(5), 2021, 2870–2884) is reproduced independently: the
array is in `result.json` and is built from five signed 16-run regular blocks listed in
`blocks.json`. It is recorded with `"reproduction": true`, so `verify.py` accepts it only as a
reproduction and would reject it as a record.

## How it was checked

- `uv run python problems/mixed_oa_strength3/verify.py problems/mixed_oa_strength3/result.json`
  takes nothing from `search.py`: it reads the 80 × 11 array, checks shape and symbol ranges,
  and counts every 3-subset of columns with `collections.Counter` (165 triples), requiring each
  level combination to appear exactly N / (product of levels) times. Exit 0:
  `ok: OA(80; 5*2^10; 3) (reproduction)`.
- `controls/verify/good/` holds this array and a 24-run OA(24; 3·2^4; 3); `controls/verify/bad/`
  holds eleven near misses (one flipped bit, rows swapped between blocks, a missing row, a
  missing reproduction flag, an inflated best-known value, a float entry, a duplicated column,
  a five-level column read as four-level, and others). Every good file exits 0 and every bad
  one exits 1.
- `uv run pytest -q problems/mixed_oa_strength3` (64 tests) also checks that `verify.py`
  agrees with the J-characteristic criterion on 60 random inputs and that `result.json` is
  exactly what `search.py record` rebuilds from `blocks.json`.
- Search: `uv run python problems/mixed_oa_strength3/search.py sat 5 4 10` (python-sat
  1.9.dev27, CaDiCaL 1.9.5) found the blocks in about 34 s on one core, with block 0 fixed to
  all-plus signs and its first four columns fixed to the unit vectors of F_2^4.

## Review

None yet; no status change is proposed.

## Dead ends

- Plain SAT on the full 80 × 11 array (no block structure) did not finish OA(80; 5·2^9; 3) in
  600 s, and simulated annealing on the raw array stalled at 6 two-level columns.
- The searches for OA(80; 5·2^11; 3) and OA(96; 3·2^17; 3) with regular blocks are running and
  have found nothing yet; the ranges covered will be recorded here when they finish.
