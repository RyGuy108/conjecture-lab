# Result: Small Turán numbers of complete 4-graphs: T(16,7,4) (Sidorenko 2021 table)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**T(16,7,4) <= 107**, one below the 108 in Sidorenko's table (arXiv:2009.12955, Section 6;
lower bound 99). `result.json` holds 107 4-subsets of {1, ..., 16} such that every 7-subset
contains one of them. Equivalently, C(16,12,9) <= 107 for covering designs.

The table's upper bounds for n = 8..15 (2, 5, 10, 17, 26, 39, 56, 80) are reproduced by the
same search (`controls/verify/good/published_n8_to_15.json`); none of them was improved.

## How it was checked

- `uv run python problems/turan_four_uniform_small/verify.py` (about 1 s) does not use
  search.py or search.c. It checks that the blocks are 107 distinct strictly increasing
  4-subsets of 1..16, that the claim matches their number, and then goes through all
  C(16,7) = 11,440 7-subsets with itertools.combinations, looking up each of the 35 4-subsets.
- `uv run python problems/turan_four_uniform_small/search.py 16 7 4 107 1 OUT.json` rebuilds
  `result.json` exactly (gcc -O2, search.c with seed 1; 158,500 local-search steps, a few
  seconds). Seeds 2 to 6 also reach 107 within a minute each.
- Controls: `controls/verify/good` (the record; the table values for n = 8..15) and
  `controls/verify/bad` (one block removed and the claim lowered, claim 106 with 107 blocks,
  duplicate block, unsorted block, vertex 0, vertex 17, a 3-element block, the same family
  read as n = 17 or as k = 6, a 25-block family for T(12,7,4) = 26, empty list, float n,
  extra key, repeated entry).
- `uv run pytest problems/turan_four_uniform_small`: verify accepts the record; search.py
  reproduces T(n,7,4) for n = 9..12 and the recorded family; verify.py's subset walk agrees
  with a bitmask check on 40 random families.

## Review

Not reviewed.

## Dead ends

- 106 blocks by the same local search: three seeds for 20 minutes each, best 16 uncovered
  7-subsets. 105 blocks: best 29 uncovered.
- Integer programs (HiGHS 1.16) over families invariant under a permutation group of [16]:
  under the translations of Z_2^4 the optimum is exactly 108 blocks (solved to optimality in
  130 s), which matches the published bound; under Z_5 (three 5-cycles and a fixed point) the
  best found in 60 s had 110 blocks, with an LP bound of 60. So the 107-block family is not
  invariant under Z_2^4.
- Large-neighbourhood search from two 107-block families (remove 14 to 40 blocks at random
  or near a random 3-set, re-cover the uncovered 7-subsets with the fewest blocks by HiGHS):
  about 8,000 rounds in 25 minutes, never fewer than the blocks removed, so no 106.
