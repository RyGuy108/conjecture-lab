# Result: Small r-identifying codes in the binary hypercube Q_n

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Four cells of the newest table read (Charon, Cohen, Hudry, Lobstein, Eur. J. Combin. 31 (2010)
491-501, Tables 2-5, and its companion code page `newIdentifyingNcube.html`) are improved by
explicit **nonlinear** codes in `result.json` (none can be among Ranto's linear codes, DCC 60,
2011):

- **M_2(11) <= 96** (table: 100; 4 below the 2010 table). Found by coset-union simulated
  annealing (`coset.c`, `k = 4, t = 6`: union of 6 cosets of a 4-dimensional linear subspace of
  F_2^11). Nonlinear (96 is not a power of two) and irreducible (no single word removable).
- **M_2(12) <= 176** (table: 177; 1 below the 2010 table). Found by coset-union simulated
  annealing (`coset.c`, `k = 4, t = 11`: union of 11 cosets of a 4-dimensional linear subspace
  of F_2^12). Nonlinear (176 is not a power of two) and irreducible (no single word removable).
- **M_4(9) <= 13** (table: 14; lower bound 10). A linear code has 2^k words, so no linear code
  gives 13; this cannot be one of Ranto's linear codes (DCC 60, 2011).
- **M_5(11) <= 16** (table: 17; lower bound 12). The only power of two below 17 that the lower
  bound allows is 16, and an exhaustive search finds **no** 5-identifying linear [11,4] code
  (0 of the 170,544 generator matrices [I_4 | c_1 <= ... <= c_7], which cover every
  4-dimensional code up to coordinate permutation and GL(4,2)), so this bound is not reachable
  by any linear code. By D_{2p+1}(n+1) = M_{2p+1}(n) (arXiv:cs/0703066, Cor. 3), also
  D_5(12) <= 16 for 5-discriminating codes.

Caveat on "new": the 2010 journal table is the newest table read. Not read in full: Ranto
(DCC 2011, abstract only), Dhanalakshmi-Durairajan (DMAA 2019, abstract only), Exoo-Junnila-
Laihonen-Ranto (EJC 31 (2010) 813-827, lower bounds per its abstract) and the 2020 survey
chapter by Lobstein, Hudry, Charon (HAL copy behind a bot check). See STATEMENT.md.

Not claimed as new:

- **M_3(9) <= 16, M_5(9) <= 16** (table: 17), **M_3(12) <= 64** (table: 67; also gives
  D_3(13) <= 64), and **M_4(12) <= 32** (table: 33): linear codes ([9,4], [12,6], [12,5]).
  Ranto's DCC 2011 paper says its computer-found linear codes improve some non-linear upper
  bounds; only its abstract was read, so all four are recorded as **likely reproductions** of it.
- **M_4(10) <= 16 and M_5(10) <= 16**: linear [10,4] codes tying the table (reproductions).
- Every other cell 2 <= r <= 5, n <= 12 was searched below the table value and nothing was
  found (Dead ends). The published codes of nine cells re-verify
  (`controls/verify/good/published_2010_codes.json`).

Current best upper bounds after this problem, 2 <= r <= 5, 6 <= n <= 12 (bold: changed here
against the 2010 table by a nonlinear code; italics: changed by a linear code, probably already
in Ranto 2011):

| n | r = 2 | r = 3 | r = 4 | r = 5 |
|---|---|---|---|---|
| 7 | 14 | 8 | 14 | 32 |
| 8 | 21 | 13 | 13 | 21 |
| 9 | 32 | *16* | **13** | *16* |
| 10 | 57 | 25 | 16 | 16 |
| 11 | **96** | 36 | 20 | **16** |
| 12 | **176** | *64* | *32* | 22 |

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
  - `uv run python problems/hypercube_identifying_codes/verify.py` -> all 10 recorded codes pass.
  - It accepts all 3 files in `controls/verify/good/` (the nine published 2010 codes, the
    screening run's independent codes, and `coset_r2_n11_n12.json`) and rejects all 23 files in
    `controls/verify/bad/` (including single-word drops from M_2(11) <= 96 and M_2(12) <= 176,
    wrong table value, and r=1 mislabeling).
- Reproduce the coset-union codes (2026-12-21, `coset.c`, `clang -O3 -o coset coset.c`):
  - `M_2(11) <= 96`: union of 6 cosets of a 4-dimensional subspace (`coset 11 2 4 6 ...`); verified
    nonlinear (`|stab| = 16`, 96 not a power of 2) and irreducible (no single word removable).
  - `M_2(12) <= 176`: union of 11 cosets of a 4-dimensional subspace (`coset 12 2 4 11 ...`);
    verified nonlinear (`|stab| = 16`, 176 not a power of 2) and irreducible.
  - `M_3(12) <= 64` and `M_4(12) <= 32`: linear [12,6] and [12,5] codes (likely reproductions
    of Ranto 2011).
- Reproduce the two new codes (gcc, any recent version; run on 2026-12-21 with the system gcc):
  - `python3 problems/hypercube_identifying_codes/search.py anneal 9 4 13 6 1` (search.c, seed 1:
    found after 440,330 iterations, under a second).
  - `python3 problems/hypercube_identifying_codes/search.py anneal 11 5 16 3 1` (seed 1: found
    after 713,876 iterations, about 30 s).
- Linear codes: `gcc -O2 -o linear problems/hypercube_identifying_codes/linear.c` then
  `./linear 11 5 4` (0 identifying of 170,544, 0.25 s), `./linear 11 4 4` (0 of 170,544),
  `./linear 11 3 5` (0 of 2,324,784, 10 s), `./linear 9 3 4` and `./linear 9 5 4` (150 of
  15,504), `./linear 10 4 4` and `./linear 10 5 4` (175 of 54,264).
- `test_problem.py` checks verify.py against a separate pairwise definition on random small
  codes, all controls, the recorded file, the linear counts for n = 9 and n = 11, and that the
  annealer reproduces M_3(6) = 7 and M_3(7) = 8.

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
except at M_3(9), M_5(9), M_3(12), and M_4(12).

Round 2026-12-21 (`tabu.c`, `hybrid.c`, `pt.c`, `coset.c`, single-core runs):
- Parallel tempering (`pt.c`) and hybrid SA+conflict-polish (`hybrid.c`) again reached cost 1 on
  M_4(7)=13, M_2(8)=20, M_5(8)=20, M_2(9)=31, cost 2 on M_4(11)=19, cost 4 on M_3(10)=24, cost 5
  on M_3(12)=66, cost 6 on M_2(10)=56 and M_4(12)=32, without hitting cost 0.
- Coset-union search (`coset.c`) cracked M_2(11) <= 96 (`k=4, t=6`) and M_2(12) <= 176
  (`k=4, t=11`), but did not reach cost 0 in short 10-40 s runs on M_2(10)=56 (`k=3, t=7`, best
  cost 8), M_2(11) <= 94 (`k=1, t=47`, best 38; `k=2, t=23`, best 44; `k=3, t=11`, best 96),
  M_2(12) <= 168 (`k=3, t=21`, best 16) or 172 (`k=2, t=43`, best 24), M_3(12) <= 62 (`k=1, t=31`,
  best 43), M_4(12) <= 30 (`k=1, t=15`, best 38), M_5(12) <= 20 (`k=2, t=5`, best 72), or
  M_3(11) <= 34 (`k=1, t=17`, best 92). Note: `coset.c` had an integer/cost bookkeeping overflow
  when `t = 87` (`K = 174, k = 1`), so that run is discarded.
