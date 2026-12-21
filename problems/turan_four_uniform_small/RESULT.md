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

**2026-12-21:** first explicit bounds T(17,6,4) <= 298, T(18,6,4) <= 388, T(19,6,4) <= 493,
T(20,6,4) <= 634 (beyond Sidorenko's k = 6 table, which stops at n = 16); a proof that the
k = 7 bounds for n = 17..20 are the best possible given T(16,7,4) <= 107; and group-invariant
searches that matched but did not beat the table at (16,7), (15,6), (16,6) and (17,5). No
entry of Sidorenko's tables was improved this session. Details in the section below.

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

## T(n,6,4) for n = 17 to 20, and why the k = 7 values for n = 17..20 are tight (2026-12-21)

`result.json` now also holds explicit families giving

| n | T(n,6,4) upper bound here | lower bound (KNS from Sidorenko's 190 at n = 16) | 6-subsets checked |
|---|---|---|---|
| 17 | 298 | 249 | 12,376 |
| 18 | 388 | 321 | 18,564 |
| 19 | 493 | 407 | 27,132 |
| 20 | 634 | 509 | 38,760 |

Sidorenko's T(n,6,4) table (arXiv:2009.12955, Section 5) stops at n = 16 (190..220); no
published value for n >= 17 was found (STATEMENT.md, searches of 2026-12-21), so these are first
explicit upper bounds, not improvements. They are probably far from optimal: the densities
T/C(n,4) are 0.1252, 0.1268, 0.1272, 0.1309, against 0.1209 for Sidorenko's 220 at n = 16, and the
n = 19 and 20 families come from one extension step each with no polishing.

How they were found (search aids, not checks):
- `orbit_cover.py group` turns "families invariant under a permutation group" into a weighted set
  cover over orbits of 4-subsets, solved by the local search `wsc.c`. Under Z_2^3 acting by
  translation on 8 of the 17 points (the other 9 fixed) it gives 298 at n = 17 in under a second:
  `python3 orbit_cover.py group 17 6 g17.txt x0:1 x0:2 x0:4`, then
  `./wsc g17.txt 400 40 2 298` (gcc -O2 wsc.c), then
  `python3 orbit_cover.py decode g17.txt "<last COVER line>" n17.txt`.
- `orbit_cover.py extend` builds the one-vertex extension (as extend.py, but solved by wsc.c, no
  HiGHS): from the n-vertex family, `python3 orbit_cover.py extend nN.txt N 6 eN.txt`,
  `./wsc eN.txt 300 60 1 STOP` with STOP = 90, 105, 141 for N = 17, 18, 19, decode, and append
  the new blocks. This gave 298 + 90 = 388, 388 + 105 = 493, 493 + 141 = 634. The whole chain was
  rerun from scratch with these commands on 2026-12-21 and reproduced the recorded families
  exactly (test_problem.py also re-derives the n = 17 family). rwls.c (60 to 90 s from each family)
  found nothing smaller at n = 17 or 18.

The same tool reproduces Sidorenko's T(16,6,4) <= 220 (Section 5.3: two copies of Z_2^2 + Z_2):
under the two-block group Z_2^3 x Z_2^3 the search reaches exactly 220 at once
(`controls/verify/good/reproduced_sidorenko_t16_6_220.json`, a reproduction, not a new bound).

**The k = 7 bounds for n = 17..20 cannot be improved without improving n = 16.** Deleting a
vertex of largest degree from a family of b blocks on n vertices leaves at most
floor((n-4) b / n) blocks on n-1 vertices that still meet every 7-subset, so
T(n-1,7,4) <= floor((n-4) T(n,7,4) / n). For the recorded 140, 180, 228, 285 one less block
would give 106, 139, 179, 227 at n-1, so a bound of 139 at n = 17, 179 at 18, 227 at 19 or 284 at
20 would in turn give T(16,7,4) <= 106. The recorded values are exactly the KNS lower bounds
ceil(n b_{n-1} / (n-4)) computed from 107 (test_k7_bounds_for_n17_to_20_are_forced_by_n16).
The same inequality explains Sidorenko's T(15,6,4) <= 161 = floor(11 * 220 / 15) and
T(14,6,4) <= 115 = floor(10 * 161 / 14).

Controls added: `good/recorded_k6_n17_to_n20.json`, `good/reproduced_sidorenko_t16_6_220.json`;
`bad/k6_n17_one_block_removed.json`, `bad/k6_n18_family_read_as_n19.json`,
`bad/k6_n20_claim_below_block_count.json`.

The ancillary files of the paper draft (conjecture-lab-papers/new-bounds/anc/turan_n_7_4,
T16..T20) were compared on 2026-12-21 with `result.json`: the five k = 7 families are identical.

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

- 2026-12-21, group-invariant families with orbit_cover.py + wsc.c (10 to 30 s of CPU each,
  one seed unless noted; a failure says nothing about non-invariant families):
  - T(16,7,4), target 106: Z_2^3 x Z_2^3 (two blocks of 8), Z_2^3 x Z_2^2, Z_2^2 x Z_2^2, the
    diagonal Z_2^3 and Z_2^2 on one block all gave exactly 108; Z_2^3 on one block only, 115.
  - T(16,6,4), target 219 (table 220): Z_2^3 x Z_2^3, Z_2^3 x Z_2^2, Z_2^2 x Z_2^2 and the
    diagonal Z_2^3 all gave exactly 220; Z_2^4 regular 228, Z_8 (two 8-cycles) 224, Z_4^2 236,
    Z_16 236, Z_15 + fixed point 240, Z_5 (three 5-cycles + fixed point) 240. rwls.c from the
    220 family was not run; from greedy starts rwls.c reached only 119 at (14,6) (table 115) and
    166 at (15,6).
  - T(15,6,4), target 160 (table 161): Z_2^3 or Z_2^2 on 8 points (rest fixed) gave 161, and
    rwls.c from that 161 family (60 s) stalled at 8 uncovered 6-subsets with 160 blocks; Z_15
    found no family of 160 or fewer, Z_3 (five 3-cycles) 165, Z_2 (seven transpositions) 167,
    Z_5 (three 5-cycles) 175, Z_7 (two 7-cycles) 175, Z_14 + fixed point 175, Z_2^3 x Z_7 204.
  - T(17,5,4), target 643 (table 627..644): Z_2^3 on 8 points (9 fixed) gave 644, Z_2^2 on 4
    points 648, Z_2^3 x Z_3 706, Z_2^3 x Z_3^2 724, Z_2^3 x Z_9 778, Z_2^3 x Z_2^3 + fixed 756.
  - T(18,5,4), target 827 (table 807..828): Z_2^3 on 8 points gave 852; Z_2^3 x Z_2^3 + 2 fixed
    found no cover in 15 s.
  - T(21,7,4): extending the recorded 285-block n = 20 family needs a link of 68 3-subsets to
    reach the KNS value 353; wsc.c found links of 100 at best (20 s), i.e. 385, so no n = 21
    bound is recorded.
- T(16,7,4) at 106 was not searched further this session (earlier sessions spent about two hours
  on it, Dead ends above).
- 2026-12-20, integer programs (HiGHS, 40 s per group) over families invariant under 68
  permutation groups: for T(17,7,4), Z_17 (one 17-cycle) gives 170 blocks, far above the
  recorded 140. For the neighbouring cell T(16,6,4) (screened, not part of this claim),
  groups of orders 3 to 12,288 (cyclic, Z_2^k, products and wreath-type subgroups of S_16)
  give 220 blocks at best, solved to optimality for 49 of them; none gives 219.
