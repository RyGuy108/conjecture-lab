# Result: Ordered Ramsey numbers of two 5-vertex ordered graphs (Table 7 of arXiv:2511.04364)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **R_ord(G5) = 19** (row 5 of Table 7, published 19 <= R_ord(G5) <= 30). The lower bound
  19 is reproduced by a recorded 2-colouring of ordered K_18 (`result.json`). The upper
  bound 19 is new: the CNF "ordered K_19 has a 2-colouring with no monochromatic increasing
  copy of G5" is unsatisfiable, with an LRAT proof checked by three checkers (`unsat.json`).
- **R_ord(G6) >= 26** (row 6, published 24 <= R_ord(G6) <= 33). New lower bound: a recorded
  2-colouring of ordered K_25 with no monochromatic increasing copy of G6 (`result.json`).
  The upper bound 33 is not improved.

G5 is C5 placed on 1 < ... < 5 by the permutation [1,3,5,4,2], edges {12, 13, 24, 35, 45};
G6 is the house (C5 plus the chord 25) under [1,2,5,4,3], edges {12, 13, 23, 25, 34, 45}
(STATEMENT.md has the derivation from the authors' code).

## How it was checked

- `uv run python problems/ordered_ramsey_five_vertex/verify.py` (under 1 s) does not use
  search.py. It rebuilds both patterns from the base graphs and permutations, reads each
  colouring of ordered K_n with exact integers (floats rejected), and checks all C(n,5)
  increasing 5-subsets in both colours. Entries: G5 at n = 18, G6 at n = 25.
- `uv run python problems/ordered_ramsey_five_vertex/verify_unsat.py` rebuilds the DIMACS
  CNF with its own code (one variable per pair, the pair (1,2) fixed red by colour
  symmetry, two clauses per increasing 5-subset) and checks its variable count, clause
  count and SHA-256 against `unsat.json`. With `ORD5_LRAT_DIR` set to a folder holding
  `G5_N19.lrat` it also checks the proof's size and SHA-256.
- Proof (not committed; 406,761,257 bytes): `uv run python
  problems/ordered_ramsey_five_vertex/prove_unsat.py 5 19 OUTDIR` (python-sat with CaDiCaL
  1.9.5, text LRAT; UNSAT in 120 s on one core) writes `G5_N19.cnf` (171 variables, 23,257
  clauses, SHA-256 5bb59b27...) and `G5_N19.lrat` (SHA-256 42f1ae70...). Two independent runs
  gave byte-identical files.
- LRAT checks of that proof: drat-trim's `lrat-check` (github.com/marijnheule/drat-trim,
  commit 2e3b2dc, an established checker; `c VERIFIED`, 5.7 s); `lrat_check.c` in this
  folder (`s VERIFIED`, 4.4 s); `check_lrat.py` in this folder (`VERIFIED`, 79 s).
- Controls: `controls/verify/good` (the record; the published rows 1 and 7 at n = 13 and
  12) and `controls/verify/bad` (claim too strong, n = 19 with the n = 18 colouring, the G6
  colouring labelled G5, one edge of the G6 colouring flipped, duplicate edge, reversed
  pair, edge out of range, float n, truncated file, empty list).
  `controls/verify_unsat/good` (the record; rows 1 and 7 at n = 14 and 13, whose proofs were
  also checked by all three checkers) and `controls/verify_unsat/bad` (claim n off, n off
  with the same hash, row off with the same hash, hash off by one digit, clause count off,
  no checker named, float byte count, row 1 claimed at n = 13).
- `uv run pytest problems/ordered_ramsey_five_vertex`: patterns match the source's
  construction; search.py reproduces the exact values 14 (row 1) and 13 (row 7); the two
  CNF builders agree byte for byte on four cases; both verify scripts accept the record.

## Review

Not reviewed.

## Dead ends

- WalkSAT-style local search on row 6 stalls at 17 monochromatic copies for n = 24; plain
  CaDiCaL with phases from a smaller colouring found n = 24 and n = 25 colourings quickly.
- Row 6 at n = 26: two CaDiCaL runs seeded with the n = 25 colouring (new vertex at either
  end) gave no answer after about 15 CPU-minutes each when this record was written.
- Row 6 at n = 26, second round (2026-12-21, session 2026-12-21-g6-n26-lns.md; about 40
  CPU-minutes on one core, no answer found, so R_ord(G6) >= 26 stands). Tools:
  `cdcl_ordered.c` (a small CDCL solver written for this; no proof output, so its UNSAT
  answers are evidence only) and `lns_g6.py`. What was tried:
  - Exact one-vertex extension of the recorded K_25 colouring: for each of the 26 insertion
    positions, with every old pair fixed, no choice of the 25 new pairs avoids a
    monochromatic G6 (`python3 lns_g6.py extend W.txt`, exhaustive backtracking, about 1 min).
  - Neighbourhood search around it: new vertex plus the pairs at T old vertices free, the rest
    fixed, solved by `cdcl_ordered`. T = 4: 8,227 random choices, all UNSAT; T = 6: 705, all
    UNSAT; T = 8: 648, all UNSAT; T = 10: 175, all UNSAT; T = 12: 11 tries, 8 UNSAT, 3 hit the
    conflict limit. So any K_26 colouring differs from every one-vertex insertion into this
    K_25 colouring at the pairs of more than 10 old vertices, for the T-sets tried (random and
    consecutive windows; not exhaustive).
  - Random walk through other K_25 colourings (free 9 random vertices, re-solve with random
    phases; 1,537 steps, each changing 3 to 49 pairs), testing after each step all 26
    insertion positions with 3 more old vertices free (39,962 tests): no K_26 colouring.
  - Full n = 26 instance (325 variables, 131,560 clauses) in `cdcl_ordered`, phases from the
    K_25 colouring with a twin of vertex 12 inserted: no answer in about 8 CPU-minutes.
  - Tabu search on edge flips (`tabu_ordered.c`, incremental counts of monochromatic copies)
    from random starts stalls well below the SAT results: `tabu_ordered 22
    "1-2,1-3,2-3,2-5,3-4,4-5" 5 1 3000000` ends with 3 copies left at n = 22 (11 s), and
    2 million flips at n = 23 end with 8.
  - Colourings depending only on j - i: the largest avoiding G6 is on K_14 (exhaustive,
    `python3 lns_g6.py toeplitz`), so this structure cannot help.
  - Commands (from a scratch folder; build with `gcc -O2 -o /tmp/cdcl_ordered cdcl_ordered.c`):
    `lns_g6.py lns W.txt T SECONDS SEED CONFLICTS` (runs above: T = 4, 120 s, 200000; T = 6,
    15 s; T = 8 and 12, 40 s, 300000; T = 10, 200 s, 400000) and `lns_g6.py walk W.txt 600 1`,
    with W.txt the recorded K_25 colouring in the row layout of the paper's G6_K25.txt.
- Row 6 at n = 26, third round (2026-12-21, session 2026-12-21-g6-n26-cadical.md; CaDiCaL
  1.7.3 at /usr/bin/cadical, two processes at a time under `nice -n 10`, about 83 CPU-minutes
  in all). No answer, so R_ord(G6) >= 26 stands and nothing is claimed about n = 26. CNF:
  `search.build(26, 6)` written by `search.write_dimacs` (325 variables, 131,561 clauses,
  SHA-256 b8bb947d...bf02d). Runs:
  - `cadical --unsat --lrat=true --binary=false G6_N26.cnf G6_N26.lrat` (timeout 1560 s): no
    answer after 1,534 s and 22,462,951 conflicts. The partial LRAT file (4.6 GB) was deleted.
    The LRAT route itself was checked on the controls: CaDiCaL 1.7.3 proofs for rows 1 and 7
    at n = 14 and 13 are accepted by `lrat_check.c` (1,537 and 199 additions).
  - `cadical --sat --seed=1 G6_N26.cnf` (timeout 1560 s): no answer after 1,537 s and
    17,640,857 conflicts.
  - Cube probes with `cube_g6.py` (`--unsat` mode): splitting on the colours of the pairs
    {1,3}, ..., {1,10} (K = 8), cubes 0 and 170 at 60 s each; and on the whole row of vertex 1
    (K = 24), 4 random cubes (`sample=4:1`) at 30 s each. None of the 6 cubes was decided, so
    fixing all 25 pairs at vertex 1 does not make the instance easy and this split is not a
    workable cube-and-conquer plan within this budget (2^8 cubes at more than 60 s each).
  - Phase seeding with `seed_flip.py`: the recorded K_25 colouring with a twin of vertex 13
    (and, separately, of vertex 19) inserted after it, made the initial phase by flipping
    literal polarities (152 and 154 variables flipped; the seed breaks only the copies that
    contain both twins, 114 clauses for T = 13). `cadical --sat` on each, timeout 720 s: no
    answer after 707 s (8.2 and 8.3 million conflicts).
  - Calibration: unseeded CaDiCaL does not find a K_25 colouring either (n = 25, which is SAT
    by `result.json`): `cadical --sat --seed=1` and `cadical --seed=0` on `search.build(25, 6)`
    gave no answer in 110 s each. So unseeded runs that time out say nothing about UNSAT at
    n = 26.
  - Commands, from a scratch folder holding G6_N26.cnf: `python3 cube_g6.py G6_N26.cnf 8 60
    pilot_k8.jsonl 0 0`, the same with `170 170`, `python3 cube_g6.py G6_N26.cnf 24 30
    pilot_k24.jsonl 0 0 sample=4:1`; `python3 seed_flip.py result.json 13 G6_N26.cnf
    G6_N26_flip13.cnf flip13.json`, then `cadical --sat G6_N26_flip13.cnf` (same with 19).
- Other tables of the source (2026-12-21). Table 7 rows other than 5 and 6 are exact. Table 6
  (ordered graphs on 4 vertices) lists K_4^- intervals [14, 17], [15, 16], [13, 14], but
  Overman, Alm, Coffey and Langhoff (arXiv:1805.09518, Table 1) already give the exact values
  of every ordering of K_4 - e, which equal those lower ends (STATEMENT.md), so there is
  nothing to raise. As a check of `cdcl_ordered`, it found colourings of K_11, K_13, K_14 and
  K_12 for the orderings missing 12, 13, 14 and 23 (their values 12, 14, 15, 13) and answered
  UNSAT at K_12 and K_14 for the first two (no certificate). Tables 3 and 5 (canonical Ramsey
  numbers with any number of colours) were not tried.

