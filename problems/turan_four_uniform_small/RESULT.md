# Result: Small Turán numbers of complete 4-graphs: T(16,7,4) (Sidorenko 2021 table)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

**T(16,7,4) <= 107**, one below the 108 in Sidorenko's table (arXiv:2009.12955, Section 6;
lower bound 99). `result.json` holds 107 4-subsets of {1, ..., 16} such that every 7-subset
contains one of them. Equivalently, C(16,12,9) <= 107 for covering designs.

The table's upper bounds for n = 8..15 (2, 5, 10, 17, 26, 39, 56, 80) are reproduced by the
same search (`controls/verify/good/published_n8_to_15.json`); none of them was improved.

## n = 17 to 20 (2026-12-18)

`result.json` also holds explicit families giving

| n | upper bound here | lower bound (KNS from 99) | 7-subsets checked |
|---|---|---|---|
| 17 | T(17,7,4) <= 140 | 130 | 19,448 |
| 18 | T(18,7,4) <= 180 | 168 | 31,824 |
| 19 | T(19,7,4) <= 228 | 213 | 50,388 |
| 20 | T(20,7,4) <= 285 | 267 | 77,520 |

No published value or table for T(n,7,4) with n >= 17 was found (STATEMENT.md, searches of
2026-12-18), so these are, as far as we checked, the first explicit upper bounds; they are not
improvements on anything. The lower bounds are not new: they are the Katona-Nemetz-Simonovits
inequality T(n,k,r) >= ceil(n T(n-1,k,r) / (n-r)) applied from Sidorenko's T(16,7,4) >= 99.
All four families have T/C(n,4) of about 0.0588, the same density as the 107-block family, far
below the asymptotic constructions (Sidorenko's t(7,4) <= 443/5120 = 0.0865 is a limit, not a
finite-n bound).

How they were found (search aids, not checks):
- `extend.py` adds a vertex to an n-vertex family: the new blocks are T + {n+1} for a set of
  3-subsets T meeting every 6-subset of [n] that contains no old block, chosen by a
  time-limited HiGHS integer program. From the 107-block family this gave 107 + 35 = 142 at
  n = 17; then 181, 228 and 285 from the previous rounds' families.
- `rwls.c` (incremental weighted local search, seeded with extend.py's output) cut 142 to 140
  in 2 s and 181 to 180. It found nothing below 228 at n = 19 or 285 at n = 20 in 600 s, and
  from a greedy start it stalled at 148 for n = 17.
- Commands: `uv run --with highspy python problems/turan_four_uniform_small/extend.py IN.txt 120 OUT.txt`,
  then `./rwls N 7 4 1000 600 1 PREFIX 10 OUT.txt` (gcc -O2). The integer programs stop on a
  time limit, so reruns can give different families; `verify.py` (unchanged) re-checks the
  recorded ones in about a second.

Reruns: extending two other 107-block families with 600 s programs and polishing again gave 140
at n = 17 again; a 900 s program for n = 19 gave 228 again; a re-cover-one-vertex pass on the
140-block family (drop the blocks through a vertex, re-solve its link) found no saving in 20
minutes. The n = 21 extension program did not finish within 15 minutes and was stopped.

Controls added: `controls/verify/good/recorded_n16_to_n20.json`; `bad/n17_one_block_removed.json`,
`bad/n18_family_read_as_n19.json`, `bad/n19_vertex_20.json`, `bad/n20_claim_below_block_count.json`.

## How it was checked (n = 16)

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

- 2026-12-18, 106 blocks again: rwls.c (a different weighting from search.c) reached 107 in
  3 to 8 s on three seeds, then ran 25 minutes each at 106 on two seeds and 20 minutes each
  from two recorded 107-block families: never below 10 uncovered 7-subsets. An integer
  program over families invariant under Z_3 (five 3-cycles and a fixed point; 610 orbit
  variables) ran 30 minutes with HiGHS: best 108, LP bound 62. Vertex deletion from the
  n = 17 families gives only 107 (largest degree at most 35 in the 140- to 142-block families).
- 2026-12-20, integer programs (HiGHS, 40 s per group) over families invariant under 68
  permutation groups: for T(17,7,4), Z_17 (one 17-cycle) gives 170 blocks, far above the
  recorded 140. For the neighbouring cell T(16,6,4) (screened, not part of this claim),
  groups of orders 3 to 12,288 (cyclic, Z_2^k, products and wreath-type subgroups of S_16)
  give 220 blocks at best, solved to optimality for 49 of them; none gives 219.
