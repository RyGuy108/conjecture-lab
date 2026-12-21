# Result: Small r-identifying codes in the binary hypercube Q_n

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Two cells of the newest table read (Charon, Cohen, Hudry, Lobstein, Eur. J. Combin. 31 (2010)
491-501, Tables 4 and 5) are improved by one, by explicit codes in `result.json`:

- **M_4(9) <= 13** (table: 14; lower bound 10). A linear code has 2^k words, so no linear code
  gives 13; this cannot be one of Ranto's linear codes (DCC 60, 2011).
- **M_5(11) <= 16** (table: 17; lower bound 12). The only power of two below 17 that the lower
  bound allows is 16, and an exhaustive search finds **no** 5-identifying linear [11,4] code
  (0 of the 170,544 generator matrices [I_4 | c_1 <= ... <= c_7], which cover every
  4-dimensional code up to coordinate permutation and GL(4,2)), so this bound is not reachable
  by any linear code. By D_{2p+1}(n+1) = M_{2p+1}(n) (arXiv:cs/0703066, Cor. 3), also
  D_5(12) <= 16 for 5-discriminating codes.

Caveat on "new": the 2010 journal table is the newest table read. A second prior-art pass
(2026-12-21, STATEMENT.md "Round 6 recheck") read Exoo-Junnila-Laihonen-Ranto (EJC 31 (2010)
813-827: lower bounds and (r, <= 2)-codes only), Dhanalakshmi-Durairajan (IJPAM 2019, full text:
only M_5(23) and (2, <= l)-codes at n >= 20), the 2010 paper's Table 1 (r = 1) and the 2024
survey's Section 3.3, which still names the 2010 codes as the best constructions for r >= 2 and
for r = 1, n >= 8. None gives M_4(9) <= 13, M_5(11) <= 16 or any value below the 2010 table
for n <= 12. Still not read in full: Ranto (DCC 2011, paywalled, abstract only; its codes are
linear, and neither new bound can come from a linear code), Dhanalakshmi-Durairajan (DMAA 2019,
abstract only) and the 2020 survey chapter by Lobstein, Hudry, Charon (HAL copy behind a bot
check, not worked).

Not claimed as new:

- **M_3(9) <= 16 and M_5(9) <= 16** (table: 17): linear [9,4] codes (150 generator matrices
  out of 15,504 give 3-identifying codes, and the same 150 give 5-identifying ones). Ranto's
  DCC 2011 paper says its computer-found linear codes improve some non-linear upper bounds;
  only its abstract was read, so these two are recorded as **likely reproductions** of it.
- **M_4(10) <= 16 and M_5(10) <= 16**: linear [10,4] codes tying the table (reproductions).
- Every other cell 2 <= r <= 5, n <= 11 was searched at one below the table value and nothing
  was found (Dead ends). The published codes of nine cells re-verify
  (`controls/verify/good/published_2010_codes.json`).

For r = 1 the newest table read (EJC 2010, Table 1; the 2024 survey cites nothing newer) gives
56 <= M_1(8) <= 61, 101 <= M_1(9) <= 112, 183 <= M_1(10) <= 208, 337 <= M_1(11) <= 352 and
623 <= M_1(12) <= 684; this problem found nothing below them (Dead ends) and re-verifies the
published 61-, 112- and 208-word codes (`controls/verify/good/published_2010_r1_codes.json`).

Current best upper bounds after this problem, 2 <= r <= 5, 6 <= n <= 11 (bold: changed here
against the 2010 table; italics: changed, but probably already in Ranto 2011):

| n | r = 2 | r = 3 | r = 4 | r = 5 |
|---|---|---|---|---|
| 7 | 14 | 8 | 14 | 32 |
| 8 | 21 | 13 | 13 | 21 |
| 9 | 32 | *16* | **13** | *16* |
| 10 | 57 | 25 | 16 | 16 |
| 11 | 100 | 36 | 20 | **16** |

Smallest linear r-identifying codes (exhaustive, `linear.c`), as dimension k (2^k words):

| n | r = 2 | r = 3 | r = 4 | r = 5 |
|---|---|---|---|---|
| 6 | 3 | 3 | 5 | 6 |
| 7 | 4 | 3 | 4 | 6 |
| 8 | 5 | 4 | 4 | 5 |
| 9 | 5 | 4 | 4 | 4 |
| 10 | 6 | 5 | 4 | 4 |
| 11 | > 6 | > 5 (k = 6 not finished in 200 s) | 5 | 5 |

## How it was checked

- `verify.py` (no imports from this folder, integers only) recomputes, for every x in F_2^n,
  the set of codewords within distance r as a frozenset, and checks that none is empty and no
  two coincide; it also checks each entry's comparison with its own hand-copied 2010 table.
  - `python3 problems/hypercube_identifying_codes/verify.py` -> all 6 recorded codes pass.
  - It accepts all three files in `controls/verify/good/` (the nine published 2010 codes for
    r >= 2, the screening run's independent codes for the same cells, and the published r = 1
    codes of 61, 112 and 208 words) and rejects all 22 files in `controls/verify/bad/` (a word
    removed from the new codes or from the 112-word r = 1 code, codes read with another r or n,
    wrong table value or relation, duplicate, unsorted or out-of-range words, float, bool,
    missing or extra keys, empty and truncated files).
  - Its table now includes Table 1 of the 2010 paper (r = 1, n = 2..12), copied by hand from the
    paper as read on 2026-12-21.
- Reproduce the two new codes (gcc, any recent version; run on 2026-12-21 with the system gcc):
  - `python3 problems/hypercube_identifying_codes/search.py anneal 9 4 13 6 1` (search.c, seed 1:
    found after 440,330 iterations, under a second).
  - `python3 problems/hypercube_identifying_codes/search.py anneal 11 5 16 3 1` (seed 1: found
    after 713,876 iterations, about 30 s).
- Linear codes: `gcc -O2 -o linear problems/hypercube_identifying_codes/linear.c` then
  `./linear 11 5 4` (0 identifying of 170,544, 0.25 s), `./linear 11 4 4` (0 of 170,544),
  `./linear 11 3 5` (0 of 2,324,784, 10 s), `./linear 9 3 4` and `./linear 9 5 4` (150 of
  15,504), `./linear 10 4 4` and `./linear 10 5 4` (175 of 54,264).
- `search2.c` (round 6) searches over unions of orbits of a chosen subgroup of Aut(Q_n), by
  annealing or by tabu search, with the same cost; `search.py orbit N R K GROUP MODE BUDGET
  SEED` drives it and re-checks any code it returns.
- `test_problem.py` checks verify.py against a separate pairwise definition on random small
  codes, all controls, the recorded file, the linear counts for n = 9 and n = 11, that the
  annealer reproduces M_3(6) = 7 and M_3(7) = 8, that `search2.c` returns a 16-word
  3-identifying code of length 9 invariant under the translations by 15 and 100 (as it must:
  every word of the code is checked to map into the code), that its tabu mode reproduces
  M_3(7) = 8, and that it reports failure for 6 words at M_1(4) = 7.

## Review

Not reviewed.

## Dead ends

Simulated annealing (`search.c`; time budgets of the runs on 2026-12-21, one process at a time
under `nice -n 10`) found nothing at these sizes, one below the 2010 table (or below the new
bound):

| cell | size tried | runs (A = 30 s, B = 120 s, wall-clock schedule; C = 3 seeded runs of 1.5e6 iterations, cut at 25 s) | best cost reached |
|---|---|---|---|
| M_2(8) | 20 | A, 2 B, C | 1 |
| M_2(9) | 31 | A, 2 B, C | 1 |
| M_2(10) | 56 | A | 9 |
| M_2(11) | 99 | A | 11 |
| M_3(8) | 12 | A, C | 5 |
| M_3(9) | 15 | A | 20 |
| M_3(10) | 24 | A, C | 8 |
| M_3(11) | 35 | A, C | 8 |
| M_4(7) | 13 (= lower bound) | A, 2 B, C | 1 |
| M_4(8) | 12 | A, C | 5 |
| M_4(9) | 12 | A | 26 |
| M_4(10) | 15 | A, C (all three cut at 25 s) | 18 |
| M_4(11) | 19 | A, 2 B, C (all three cut at 25 s) | 2 |
| M_5(7) | 31 (= lower bound) | A | 6 |
| M_5(8) | 20 | A, 2 B, C | 1 |
| M_5(9) | 15 | A, C | 19 |
| M_5(10) | 15 | A, C (all three cut at 25 s) | 13 |
| M_5(11) | 15 | A | 42 |

Total search compute on 2026-12-21 was about 50 minutes on one core.

(The screening run before this problem also failed at M_2(8) = 20, M_3(8) = 12, M_2(9) = 31,
M_3(10) = 26 and M_2(10) = 58; its M_3(10) code has 27 words, above the 2010 value 25.)
The annealer is weak for r = 2 and for n = 11 (the screening run failed even at 58 > 57 for
M_2(10)), so these failures are not evidence about the true values. Linear codes cannot help below the table
except at M_3(9) and M_5(9) (table above).

### Round 6 (second session, 2026-12-21): orbit search and tabu

`search2.c`, one process at a time under `nice -n 10` (the machine was shared, so times are
long), all one below the newest table value read. Budgets are iterations ("2M" = 2 million,
deterministic for the seed); the first batch used wall-clock budgets of 45 s. "best" is the
lowest cost reached (0 would be a code).

| cell | size tried | group | runs | best cost |
|---|---|---|---|---|
| M_2(8) | 20 | none | 40 seeds (10-49) x 4M, plus 2 x 2M | 1 in every run |
| M_2(8) | 20 | s:0,1 / s:0,1+s:2,3 / t:15 | 2 x 2M / 2 x 2M / 1 x 2M | 12 / 28 / 6 |
| M_5(8) | 20 | none | 2 x 1M, 1 x 45 s | 1 |
| M_5(8) | 20 | t:255, t:3, t:15, c, c:4 (45 s each); s:0,1, s:0,1+s:2,3 (2 x 1M each) | 9 runs | 6 or more |
| M_4(7) | 13 | none | 22 seeds x 2M | 1 in every run |
| M_4(7) | 13 | s:0,1 / c:3 / s:0,1+s:2,3 | 2 x 1M / 1M / 1M | 4 / 60 / 7 |
| M_4(11) | 19 | none | 1 x 1M, 2 x 6M (seeds 2, 3, about 4 min each) | 5, 2, 2 |
| M_4(11) | 19 | s:0,1 / c:3 | 1M each | 212 / 2155 (stuck at the start) |
| M_1(8) | 60 | none (30 s and 20M), s:0,1 (20M); t:255, t:3, c (20 s each) | 6 runs | 2 (t:255) |
| M_1(9) | 111 | none, s:0,1 | 20M each | 6 |
| M_1(10) | 207 | none, s:0,1 | 20M each | 10 |

In every cost-1 state of M_2(8) = 20 that was dumped (seeds 10, 11, 12), the cost is one pair
of words with equal identifying sets, not an uncovered word, so these states are not
2-separating codes either (which would have given M_5(8) <= 20 through the complement). For
r = 1 the annealer is weak: at the table value M_1(8) = 61 it reached only cost 2 in 30 s, so
the r = 1 failures say little about the true values.

What did not work and why:

- **Codes invariant under a subgroup with fixed points** (coordinate swaps s:i,j, cyclic shifts
  of a block c:k) froze at a high cost: the moves swap whole orbits, so most moves change the
  cost by tens at r >= 3, and the annealing at temperature 1.5 accepts none of them. Codes
  invariant under translations (t:A) are possible only for K divisible by the group order and
  did not get below cost 6. A first version that only swapped orbits of the room's size drifted
  to codes made of fixed points; the move now removes extra orbits until the new one fits.
- **Tabu search** (sampled neighbourhood, 16-200 candidate moves per step, random tenures 5-15
  and 2-7, perturbation after 300-3000 stalled steps) was worse than annealing on the control
  cell M_4(9) = 13 (best cost 2 in 15-20 s, where annealing finds the code in under a second),
  so it was not used on the targets.
- The consistent cost-1 floor at M_2(8) = 20 and M_4(7) = 13 (40 and 22 seeds) suggests these
  table values may be optimal, but annealing is no proof. Note M_4(7) is 13 or 14 (lower bound
  13; M_4(7) <= M_2(7) = 14 <= M_4(7) + 1 by EJC 2010 eq. (1)), and an exhaustive search would
  settle it: a 13-word 4-identifying code of length 7 is the same as a 13-word code C whose
  sets C ∩ B_2(y) are pairwise distinct with exactly one of them empty, and which lies in no
  2-ball (the complement of B_4(x) is B_2(x + 1111111), and M_2(7) = 14 rules out a 13-word
  code with no empty set).
