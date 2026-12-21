# Result: m-bipartite Ramsey numbers BR_m(K_{s,s}, K_{t,t})

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

BR_m(K_{s,s}, K_{t,t}) is the least n with every red/blue colouring of K_{m,n} containing a
red K_{s,s} or a blue K_{t,t} (STATEMENT.md; every value below is at least m, so the
Bi-Chartrand-Zhang convention n >= m gives the same numbers). Each value has a recorded good
colouring of K_{m', value-1} with m' >= m (`result.json`) and an UNSAT record for
K_{m'', value} with m'' <= m (`unsat.json`); monotonicity in both sides (STATEMENT.md) turns
the pair into the exact value. Every UNSAT half has a text LRAT proof accepted by drat-trim's
`lrat-check` (an established checker; `drat_trim_lrat_check.log`) on the CNF that
verify_unsat.py rebuilds, so every upper bound below is proved by an independently checked
certificate (AGENTS.md), given the encoding argument in verify_unsat.py's docstring. The
results are not yet reviewed.

| pair | m | value | status |
| --- | --- | --- | --- |
| K_{3,3}, K_{3,3} | 9, 10, 11, 12 | **23** | new as far as the sources read show (published: 17 <= BR_10 <= 23, conjecture BR_9 = BR_10) |
| K_{3,3}, K_{3,3} | 13, 14, 15, 16 | **17** | new as far as the sources read show |
| K_{2,2}, K_{5,5} | 9 | **25** | new as far as the sources read show |
| K_{2,2}, K_{5,5} | 10 | 21 <= BR_10 <= 22 | new bounds (K_{10,21} undecided in 300 s) |
| K_{3,3}, K_{4,4} | 6 | **86** | new as far as found; elementary (see below) |
| K_{3,3}, K_{4,4} | 7 | **74** | new as far as found |
| K_{3,3}, K_{4,4} | 8 | 51 <= BR_8 <= 60 | new bounds |
| K_{2,2}, K_{3,3} | 4; 5, 6; 7, 8 | 15; 12; 9 | reproduction (Bi-Chartrand-Zhang 2018) |
| K_{3,3}, K_{3,3} | 5, 6; 7, 8 | 41; 29 | reproduction (Bi-Chartrand-Zhang 2019) |
| K_{2,2}, K_{4,4} | 5; 6, 7; 8; 9..13 | 26; 22; 16; 14 | reproduction (Rowshan, DMGT 2024) |
| K_{2,2}, K_{5,5} | 6; 7, 8 | 40; 30 | reproduction (Rowshan, arXiv:2202.09645) |
| K_{2,2}, K_{6,6} | 7; 8 | 57; 45 | reproduction (Rowshan, arXiv:2202.13167) |

So Olejniczak's conjecture BR_9(K_{3,3}) = BR_10(K_{3,3}) holds (both 23), and the
K_{3,3} row drops from 23 at m = 12 straight to the balanced value 17 at m = 13. By the
side symmetry, the same records give K_{22,12} good and K_{17,13} forced, so with the
convention used here (least n, no n >= m condition) BR_m(K_{3,3}, K_{3,3}) = 13 for
17 <= m <= 22; under the Bi-Chartrand-Zhang convention those values are m itself. This is a
corollary, not tabulated in result.json.

"New" is relative to the sources in STATEMENT.md; one source that may contain values of this
kind, Yang-Wu-Deng 2020 ("55 new exact values" of s-bipartite Ramsey numbers by ILP, in
Chinese), could not be opened, so it is unchecked.

BR_6(K_{3,3}, K_{4,4}) = 86 also has a short proof: in K_{6,n} a column with r red edges
contains C(r,3) >= 1 red triples if r >= 3, and C(6-r,4) >= 1 blue 4-sets if r <= 2; with no
red K_{3,3} each of the 20 row-triples is all red on at most 2 columns, and with no blue
K_{4,4} each of the 15 row 4-sets is all blue on at most 3 columns, so n <= 2*20 + 3*15 = 85.
(This is the same count that gives Bi-Chartrand-Zhang's BR_{2r-1}(K_{r,r}) formula.)

## How it was checked

- `python3 problems/m_bipartite_ramsey/verify.py` (about 1 s; no import of search.py)
  reads `result.json` with floats rejected, checks every witness matrix by testing every
  k-subset of rows (k = s for red, t for blue) and counting the columns that are all that
  colour on it with integer bitmasks (k or more would be a copy), and checks each of the 34
  values against a witness with n = value - 1 and m' >= m and an `unsat.json` entry with
  n = value and m'' <= m, and value >= m.
- `python3 problems/m_bipartite_ramsey/verify_unsat.py` rebuilds every CNF with its own code
  from the specification in its docstring (direct clauses per copy or a counting encoding
  with Sinz's sequential counter, then double-lex symmetry breaking) and checks variable
  count, clause count and SHA-256. With `BRM_LRAT_DIR` naming the folder that holds the
  proofs it also checks each proof's size and SHA-256 (done for all 20 on 2026-12-21).
  Its docstring argues why UNSAT means "forced"; `test_problem.py` checks that argument
  mechanically on small cases (every good colouring of K_{3,4}, K_{4,3}, K_{3,5}, K_{4,4} for
  several (s, t) and all four encodings, put in doubly lexical order and extended to the
  auxiliary variables as the docstring says, satisfies every clause).
- Solver: CaDiCaL 1.7.3 (`/usr/bin/cadical -q --lrat=true --binary=false F.cnf F.lrat`), one
  core, `nice -n 10`. Commands: `python3 problems/m_bipartite_ramsey/search.py unsat M N S T
  OUTDIR [SECONDS] --enc XY` (writes the CNF and text LRAT and prints the record) and
  `search.py sat M N S T [SECONDS] --enc XY` (prints a witness). Raw records:
  `runs/solver_runs.jsonl`, `runs/lrat_checks.log`.
- UNSAT runs (solve time with proof logging; proof size): K_{13,17} for K_{3,3} (direct)
  476.9 s, 1,014,372,479 bytes (SHA-256 fe894604...); K_{9,23} for K_{3,3} 28.6 s, 111,711,235
  bytes; K_{10,22} for (K_{2,2}, K_{5,5}) 112.4 s, 312,509,468 bytes; K_{8,60} for
  (K_{3,3}, K_{4,4}) 30.4 s, 197,439,356 bytes; the other 16 under 2 s and under 10 MB each.
  The proofs are kept outside the repo (`/home/claude/work/r9_scratch_brm/lrat*/`, not
  committed); any of them is regenerated by the `unsat` command above. Whether a rerun gives
  byte-identical proofs was not tested.
- LRAT checks: all 20 proofs accepted by drat-trim's `lrat-check` (github.com/marijnheule/drat-trim,
  commit 2e3b2dc, built by its Makefile; an established checker) on 2026-12-21: `c VERIFIED`
  for each, 0.02 s to 23.4 s (K_{13,17}, 1.01 GB proof). Before each run the CNF was rebuilt by
  verify_unsat.py's own `dimacs` and its size and SHA-256, and the proof's size and SHA-256,
  were checked against `unsat.json`. Command per proof (one core): `nice -n 10 timeout 7200
  lrat-check BR.cnf BR.lrat`; hashes, results and times in `drat_trim_lrat_check.log`. The
  same 20 proofs are also accepted by `lrat_check.c` (this folder, copied from
  problems/ordered_ramsey_five_vertex at commit bef9925; `gcc -O2`), 0.0 s to 19.5 s, and three
  (K_{7,29}, K_{9,23} for K_{3,3}; K_{6,86} for (K_{3,3}, K_{4,4})) by
  problems/ordered_ramsey_five_vertex/check_lrat.py; those two are this repo's own code. cake_lpr
  was not run.
- Witnesses: all found by CaDiCaL in under 1 minute (K_{16,16} for K_{3,3}: 41.5 s;
  K_{13,16}: 74.7 s; the rest under 12 s).
- Controls: `controls/verify/good` (the K_{2,2}/K_{3,3} rows; the BR_7 = BR_8 = 29 row) and
  `controls/verify/bad` (one entry flipped to make a red K_{2,2}; a 3 x 3 blue block; value one
  too high; value one too low with a matching witness, so the upper check fails; a missing
  upper id; a truncated row; a witness with fewer rows than m; a float). `controls/verify_unsat`
  good: two small records; bad: CNF hash off by one digit, n changed, claim for the wrong pair,
  wrong encoding letter, no LRAT check named, empty list.
- `python3 -m pytest problems/m_bipartite_ramsey` runs all of the above.

## Review

Not reviewed.

## Dead ends

- K_{3,3}, m = 13..16: the counting encoding ('cc') was slower than the direct one on K_{13,17}
  (not finished in 500 s, versus 409 s direct); the direct one was used.
- (K_{2,2}, K_{5,5}), m = 10: K_{10,21} gave no answer in 300 s (counting encoding for K_{5,5});
  m = 11..16 not tried. Only 17 <= BR_m <= 22 is known for those m from these records and the
  balanced value BR(K_{2,2}, K_{5,5}) = 17 (Collins et al., via Rowshan; not re-checked here).
- (K_{2,2}, K_{6,6}), m >= 9: not run (stopped for the compute budget); the DeepMind
  formalization's BR_9 <= 43 stands.
- (K_{3,3}, K_{4,4}), m = 8: K_{8,55} gave no answer in 60 s; K_{8,50} is good, K_{8,60} forced.
- Ranges searched (each SAT/UNSAT answer is in `runs/`): K_{3,3}: m = 9..12 at n = 22 (SAT),
  m = 13 at n = 22..17 (UNSAT) and 16 (SAT), K_{16,16} (SAT). (K_{2,2}, K_{5,5}): m = 9 at
  n = 29..25 (UNSAT), 24 (SAT); m = 10 at n = 24..22 (UNSAT), 21 (unknown), 20 (SAT).
  (K_{3,3}, K_{4,4}): m = 6 at 85/86, m = 7 bisected over 45..85, m = 8 at 50, 55, 60.
