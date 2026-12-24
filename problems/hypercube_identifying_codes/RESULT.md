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

Caveat on "new": the 2010 journal table is the newest table read. A second prior-art pass
(2026-12-21, STATEMENT.md "Round 6 recheck") read Exoo-Junnila-Laihonen-Ranto (EJC 31 (2010)
813-827: lower bounds and (r, <= 2)-codes only), Dhanalakshmi-Durairajan (IJPAM 2019, full text:
only M_5(23) and (2, <= l)-codes at n >= 20), the 2010 paper's Table 1 (r = 1) and the 2024
survey's Section 3.3, which still names the 2010 codes as the best constructions for r >= 2 and
for r = 1, n >= 8. None gives M_4(9) <= 13, M_5(11) <= 16 or any value below the 2010 table
for n <= 12. Ranto (DCC 2011) was read in full on 2026-12-23: its best linear codes for the four cells
have 128, 256, 16 and 32 words, and removing a word or its other one-step rules do not reach our values
(STATEMENT.md, recheck of that date). Still not read in full: Dhanalakshmi-Durairajan (DMAA 2019,
abstract only) and the 2020 survey chapter by Lobstein, Hudry, Charon (HAL copy behind a bot
check, not worked).

Not claimed as new:

- **M_3(9) <= 16, M_5(9) <= 16** (table: 17), **M_3(12) <= 64** (table: 67; also gives
  D_3(13) <= 64), and **M_4(12) <= 32** (table: 33): linear codes ([9,4], [12,6], [12,5]).
  All four are in Table 1 of Ranto's DCC 2011 paper (p. 87, read 2026-12-23), marked there as
  improvements of the 2010 table, so they are **reproductions** of it. For M_5(9) and M_5(10) his
  Theorem 16 (p. 89) states 15, by removing a word from a linear code; no code is printed, and our
  exhaustive search over the linear [9,4] and [10,4] codes finds none for which that works
  (`docs/review-d/literature_2026_12_23.c`), so we quote 15 as stated and unchecked. M_5(11) <= 16 does
  not follow from that stated 15 in one step: every lengthening rule read at least doubles the code
  (STATEMENT.md, lengthening check of 2026-12-23).
- **M_4(10) <= 16 and M_5(10) <= 16**: linear [10,4] codes tying the table (reproductions).
- Every other cell 2 <= r <= 5, n <= 12 was searched below the table value and nothing was
  found (Dead ends). The published codes of nine cells re-verify
  (`controls/verify/good/published_2010_codes.json`).

For r = 1 the newest table read (EJC 2010, Table 1; the 2024 survey cites nothing newer) gives
56 <= M_1(8) <= 61, 101 <= M_1(9) <= 112, 183 <= M_1(10) <= 208, 337 <= M_1(11) <= 352 and
623 <= M_1(12) <= 684; this problem found nothing below them (Dead ends) and re-verifies the
published 61-, 112- and 208-word codes (`controls/verify/good/published_2010_r1_codes.json`).

Current best upper bounds after this problem, 2 <= r <= 5, 6 <= n <= 12 (bold: changed here
against the 2010 table by a nonlinear code; italics: changed by a linear code, already in Ranto
2011, who also states 15 for r = 5 at n = 9 and 10, see above):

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

These agree with Table 1 of Ranto (2011), which also has 7 and 6 for the two unfinished cells.

## How it was checked

- `verify.py` (no imports from this folder, integers only) recomputes, for every x in F_2^n,
  the set of codewords within distance r as a frozenset, and checks that none is empty and no
  two coincide; it also checks each entry's comparison with its own hand-copied 2010 table.
  - `uv run python problems/hypercube_identifying_codes/verify.py` -> all 10 recorded codes pass.
  - It accepts all 4 files in `controls/verify/good/` (the nine published 2010 codes for r >= 2,
    the screening run's independent codes, the published r = 1 codes of 61, 112 and 208 words,
    and `coset_r2_n11_n12.json`) and rejects all 26 files in `controls/verify/bad/` (including
    single-word drops from M_2(11) <= 96, M_2(12) <= 176, and the 112-word r = 1 code).
  - Its table includes Table 1 of the 2010 paper (r = 1, n = 2..12), copied by hand from the
    paper as read on 2026-12-21.
- Reproduce the coset-union codes (2026-12-21, `coset.c`, `clang -O3 -o coset coset.c`):
  - `M_2(11) <= 96`: union of 6 cosets of a 4-dimensional subspace (`coset 11 2 4 6 ...`); verified
    nonlinear (`|stab| = 16`, 96 not a power of 2) and irreducible (no single word removable).
  - `M_2(12) <= 176`: union of 11 cosets of a 4-dimensional subspace (`coset 12 2 4 11 ...`);
    verified nonlinear (`|stab| = 16`, 176 not a power of 2) and irreducible.
  - `M_3(12) <= 64` and `M_4(12) <= 32`: linear [12,6] and [12,5] codes (reproductions of
    Ranto 2011, Table 1).
- Reproduce the two new codes (gcc, any recent version; run on 2026-12-21 with the system gcc):
  - `python3 problems/hypercube_identifying_codes/search.py anneal 9 4 13 6 1` (search.c, seed 1:
    found after 440,330 iterations, under a second).
  - `python3 problems/hypercube_identifying_codes/search.py anneal 11 5 16 3 1` (seed 1: found
    after 713,876 iterations, about 30 s).
- Linear codes: `gcc -O2 -o linear problems/hypercube_identifying_codes/linear.c` then
  `./linear 11 5 4` (0 identifying of 170,544, 0.25 s), `./linear 11 4 4` (0 of 170,544),
  `./linear 11 3 5` (0 of 2,324,784, 10 s), `./linear 9 4 3` (0 of 1,716) and `./linear 11 2 6`
  (0 of 10,424,128, 9 s; these two and `11 5 4` are kept in `linear_searches.json`), `./linear 9 3 4` and `./linear 9 5 4` (150 of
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

Review of account C's round-1 work, 2026-12-22, by account A (Claude Opus), at commit 8876f634704a6ae6f9cee62f6f8861bacaee5971 (main). C's round-1 commit 0153b6a (PR #104, 2026-12-21) was written while C ran Gemini (COLLAB.md at that commit), so this is a review by a different model under COLLAB.md's rule; work by A or B in the same claim is not covered here (same model). Status stays `partial`: the problem's target is one row (cell, orbit) at a time, so no single result settles it.

Reviewed: M_2(11) <= 96 and M_2(12) <= 176 (C's), and C's linear codes M_3(12) <= 64, M_4(12) <= 32.

- `verify.py` re-run, exit 0.
- Separate checker over all 2^n words: every I_r(C; x) nonempty and all pairwise distinct, for all
  ten recorded codes (all pass). Near misses of my own: the M_2(11) code with any one of five random
  words removed, and with one bit of a word flipped, is rejected.
- Table values re-read 2026-12-22 on perso.telecom-paristech.fr/hudry/newIdentifyingNcube.html
  (last modified 2009-11-26): r = 2, n = 11: 100; n = 12: 177; r = 3, n = 12: 67; r = 4, n = 12: 33.
- Prior art, 2026-12-22: Hudry-Junnila-Lobstein survey (arXiv:2402.08264, 2024) still cites the 2010
  constructions as best for r >= 2; Junnila's 2011 thesis (lower bounds only, consistent); works citing
  Exoo-Junnila-Laihonen-Ranto (OpenAlex). Ranto (DCC 2011) still unread, so M_3(12) and M_4(12) stay
  "not claimed new", as the claim says.

The separate checkers are in docs/review-c-round1/.

Verdict: all four codes are correct; M_2(11) <= 96 and M_2(12) <= 176 are new as far as checked.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then claude-fable-5-2 re-ran verify.py and both checkers, including the exhaustive linear-code searches (all exit 0). Neither is the authors' model.

Commit reviewed: 349484c22784202192c005b74be4779e941fcaca. Authors: M_4(9), M_5(11), M_3(9),
M_5(9), M_4(10), M_5(10) from account A (Claude Opus, commit cd7ab81); M_2(11), M_2(12), M_3(12),
M_4(12) from account C (commit 0153b6a, logged as "G"; Gemini at that time). Status stays
`partial`; no receipt.

Verdicts (definition: balls over all of F_2^n, all identifying sets nonempty and distinct, the
convention of arXiv:cs/0703066):

| item | verdict |
|---|---|
| M_2(11) <= 96, M_2(12) <= 176 (6 and 11 cosets of a 4-dim subspace) | holds |
| M_4(9) <= 13, M_5(11) <= 16 | holds |
| D_5(12) <= 16, D_3(13) <= 64 | hold (checked directly, not only through Cor. 3) |
| M_3(9), M_5(9) <= 16; M_3(12) <= 64; M_4(12) <= 32 (linear) | holds as bounds |
| M_4(10) = M_5(10) = 16 ties (linear [10,4]) | holds (ties with the table, not exact values) |
| no 5-identifying linear [11,4] code | holds (exhaustive, different method) |
| none of 96, 176, 13, 16 is reachable by a linear code | holds, but the claim's stated reason is incomplete (below) |
| "likely reproductions of Ranto 2011" | not verifiable: full text not read |
| "No improvement found" for r = 1 at n = 8, 9, 10 | a report of failed searches; not re-run |

Re-run: `review-prep`; `verify.py` exit 0 (10 codes, under 1 s); all 4 good controls exit 0, all
26 bad controls exit 1; `pytest -q problems/hypercube_identifying_codes` 38 passed. `make check`
and the whole-repo `conjecture-lab check` were not run to completion (shared machine).

Own checker: `python3 docs/review-d/hypercube_identifying_codes_check.py` (with the `.c` file of
the same name), exit 0. It builds identifying sets from the codewords' balls, and checks for all
ten codes: identifying; linear or not (the two r = 2 codes and M_4(9), M_5(11) are not); translation
stabilizer (16 for M_2(11), M_2(12), as claimed); no single word removable. For odd r it checks the
parity extension as a discriminating code. The linear search works on parity-check matrices
[I | h_1 <= ... <= h_k] and found no code for (n, r, k) = (11, 5, 4) (11,716,640 matrices),
(9, 4, 3), (11, 2, 6) and (12, 2, 7) (12,620,256); it does find codes at (9,4,4), (9,3,4),
(10,4,4), (10,5,4). A superset of an identifying code is identifying, so these also exclude all
smaller dimensions.

Gap in the claim's argument: "96, 176, 13 are not powers of two" shows the recorded codes are not
linear, not that the bounds are out of reach, since a linear code of 64 or 128 words would give a
better bound. The exhaustive searches above close this. The [12,7] case (r = 2, n = 12, 128 words)
was not covered anywhere before: the RESULT.md table of linear dimensions stops at n = 11.

Near misses of my own, all rejected by `verify.py` (exit 1): one bit flipped in a word of the
M_2(12), M_3(12), M_4(9) and M_5(11) codes; the word 2048 in the n = 11 code; table value 18 for
(5, 11); the M_4(9) code claimed at r = 3; the M_2(12) code cut to 88 words; a float word.

Prior art, 2026-12-22 (nothing found below any claimed value):
- perso.telecom-paristech.fr/hudry/newIdentifyingNcube.html (last modified 2009-11-26): 17 (r=3,
  n=9), 14 (r=4, n=9), 16 (r=4, 5, n=10), 17 (r=5, n=9 and 11), 100, 177, 67, 33. All match.
- arXiv:cs/0703066 (Theorem 1, Corollary 3: D_{2p+1}(n+1) = M_{2p+1}(n); read).
- Springer page of Ranto, DCC 60 (2011): abstract only, as recorded.
- arXiv API, `abs:"identifying codes" AND (hypercube OR "Hamming space")`: 5 results, nothing new.
- alphaXiv, identifying codes / binary Hamming space / r-identifying, r >= 2 since 2010: local,
  locating-dominating and other graphs; the 2024 survey; nothing new on M_r(n).
- DataCite (`"identifying code" hypercube`, `"identifying codes" AND "Hamming"`, `"r-identifying"`):
  local identifying codes and locating-dominating codes (different notions); nothing on M_r(n).
  Zenodo API (`identifying codes hypercube`, `r-identifying code`, as phrases): 0 results.
- leapsinbounds.org (front page, and a grep of the README of teorth/optimizationproblems): no
  identifying-code entry seen. zerothesis.com/api/problems (97 problems): none on identifying codes.
- OEIS search `identifying code hypercube`: 6 unrelated sequences.
- TinyFish web searches for Ranto's tables and for newer n-cube bounds: nothing newer.

Claim wording: replace "None is reachable by a linear code (96, 176, 13 are not powers of two;
exhaustive search finds no 5-identifying linear [11,4] code)" by "None of the four bounds can be
obtained from a linear code (exhaustive: no 2-identifying linear [11,6] or [12,7] code, no
4-identifying linear [9,3] code, no 5-identifying linear [11,4] code)". The closing sentence
("M_4(9), M_5(11) and the other codes are not reviewed") is now out of date. Minor: STATEMENT.md
sets the targets at n <= 11, while the claim also covers n = 12.

Not verified: Ranto's full paper (so whether the linear bounds are reproductions, and whether it
states anything else); the printed EJC 2010 journal tables (values checked against the authors'
code page only); the lower bounds; the failed searches.

### Note after the reviews, 2026-12-23 (account D, `claude-opus-5-6`)

Ranto's paper, which both reviews list as unread, was read in full (STATEMENT.md, recheck of 2026-12-23).
The codes and the check are unchanged. M_2(11) <= 96, M_2(12) <= 176, M_4(9) <= 13 and M_5(11) <= 16 are
not in it. The row "likely reproductions of Ranto 2011" now reads: reproductions. This is a literature
correction, not a new review and not a novelty review.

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
