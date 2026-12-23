# Result: Ordered Ramsey numbers of two 5-vertex ordered graphs (Table 7 of arXiv:2511.04364)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **R_ord(G5) = 19** (row 5 of Table 7, published 19 <= R_ord(G5) <= 30). The lower bound
  19 is reproduced by a recorded 2-colouring of ordered K_18 (`result.json`). The upper
  bound 19 (no earlier source found, searches of 2026-12-17 to 2026-12-22; I. Damnjanovic's
  2026 thesis and the SIAM Review 2026 paper of Lidicky and Pfender not opened, MathSciNet and
  zbMATH not searched): the CNF "ordered K_19 has a 2-colouring with no monochromatic increasing
  copy of G5" is unsatisfiable, with an LRAT proof checked by three checkers (`unsat.json`).
- **R_ord(G6) >= 26** (row 6, published 24 <= R_ord(G6) <= 33). Lower bound (no earlier source found
  in the same searches, same sources unread): a recorded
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

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then
claude-fable-5-2 re-ran verify.py and verify_unsat.py, ran drat-trim's lrat-check on a regenerated proof of the n = 19 CNF whose SHA-256 equals the record (`c VERIFIED`), and confirmed that verify_unsat.py prints OK for a record claiming R_ord(G5) <= 18.

Commit reviewed: 72e5187. Author: account B (Claude Opus). Different model from the author.
`review-prep` was run in a clean clone of that commit (the shared tree was not clean). No receipt:
the status stays `partial`.

**Verdicts**

| Item | Verdict |
|---|---|
| G5, G6 edge sets; published 19..30 and 24..33 | holds |
| R_ord(G5) >= 19 (reproduction) | holds |
| R_ord(G5) <= 19, so R_ord(G5) = 19 | holds (proof regenerated and checked; no formally verified checker) |
| R_ord(G6) >= 26 | holds |
| R_ord(G6) <= 33 | cited from the source, not checked |
| "new" for both bounds | holds as far as the searches below go |
| "colour swap is the only symmetry of the CNF" (n = 26) | overstated, see Defects |
| n = 26 search narrative | partial, see below |

**Definitions.** Read arXiv:2511.04364 (PDF text) and the authors'
`OrderedRamsey-Table-7/Lower/ordered_ramsey.jl`. Row 5 is `cycle_graph(5)` under [1,3,5,4,2], row 6 is
the same plus edge 25 under [1,2,5,4,3]; this gives the edge sets in STATEMENT.md. Table 7 prints
19, -, 50, 30 (row 5) and 24, -, -, 33 (row 6). The ILP forbids every increasing 5-subset from being
monochromatic (diagonal, non-induced), which matches Definition 1.5 and STATEMENT.md. The graphs are
defined only by the code; the paper's text does not list their edges.

**Commands re-run**
- `verify.py`, `verify_unsat.py`: exit 0 (under 1 s). All 2 + 2 good controls exit 0; all 10 + 8 bad
  controls exit 1. `uv run pytest problems/ordered_ramsey_five_vertex`: 20 passed.
- `prove_unsat.py 5 19`: UNSAT, 386 s wall (116 s user) on a heavily loaded 8-core Mac, python-sat
  1.9.dev25 / CaDiCaL 1.9.5. CNF SHA-256 5bb59b27..., proof 406,761,257 bytes, SHA-256 42f1ae70...:
  identical to `unsat.json`, on a different machine from the recorded one.
- That proof: drat-trim `lrat-check` (commit 2e3b2dc) `c VERIFIED` (21 s); the review's own checker
  VERIFIED (8 s); `lrat_check.c` VERIFIED (8 s); `check_lrat.py` VERIFIED (83 s). 2,413,843 additions,
  425,990 deletion lines, 2,352,066 clauses deleted, peak 120,029 live. A copy cut off halfway is
  `NOT VERIFIED` / rejected.
- Second solver: CaDiCaL 3.1.1 (Homebrew, `--unsat`) on the review's own CNF: UNSAT, 733 s wall
  (406 s user), 506 MB proof, accepted by `lrat-check` and by the review checker.

**Own checkers** (`docs/review-d/`)
- `ordered_ramsey_five_vertex_check.py colourings`: graphs typed from the definition; both colourings
  pass two tests (backtracking search for an increasing embedding in each colour, and a count over all
  8,568 and 53,130 5-subsets).
- `... cnf 5 19`: own generator. Clause multiset equal to the repo's, and the file has the same SHA-256.
- `ordered_ramsey_five_vertex_lrat.c`: RUP-only LRAT checker, strict on hints. One proof line removed
  is rejected.
- `... extra` (CaDiCaL 3.1.1, UNSAT answers without certificates): none of the 26 one-vertex
  insertions into the K_25 colouring extends; reversal-invariant G6-free colourings exist at n = 20
  and not at 21, 22; shift-invariant for periods 2, 3, 4, 5, 6, 8, 10: SAT at 15, 16, 18, 18, 19, 19,
  21 and UNSAT at the next n; the pairs {1,25}, {1,26} are in no clause at n = 26.

**Soundness of the unit clause.** Both colours forbid the same ordered graph (diagonal number), so
swapping red and blue maps good colourings to good colourings, and exactly one of a colouring and its
swap has {1,2} red. Sound.

**Near-misses** (kept outside the repo). `verify.py` rejected: pair 12 flipped; n = 17 with the K_18
edges; claim off by one; a boolean vertex; the G6 colouring with a 26th vertex (all blue) claiming
>= 27; 20 red edges dropped.

**Defects**
1. `verify_unsat.py` does not check unsatisfiability. A record claiming the false statement
   R_ord(G5) <= 18 (false by the recorded K_18 colouring), with the correct n = 18 CNF hash and made-up
   `lrat_sha256`, `lrat_bytes`, `lrat_checks`, exits 0. A wrong `lrat_sha256` for n = 19 also exits 0,
   as does `ORD5_LRAT_DIR` pointing at an empty folder. Its docstring says it checks the CNF, so this
   is a limit of the design, but CI never checks the upper bound, and before any `proved` status the
   verify step should run an LRAT checker (or fail when the proof is absent).
2. `claim`: "colour swap is the only symmetry of the CNF" is not true as written. At n = 26 the pairs
   {1,25} and {1,26} occur in no clause, so either can be flipped alone (RESULT.md says this; `claim`
   drops it). Proposed wording: "... that reversal is not a symmetry and that, apart from the pairs
   {1,25} and {1,26}, which occur in no clause, colour swap is the only symmetry of the CNF, ...".
   "Not reviewed." at the end of `claim` also needs updating.

**Prior art** (2026-12-22). No other value or bound for row 5 or 6 found.
- TinyFish search: `ordered Ramsey number 5-vertex ordered graphs exact value SAT 2026 "2511.04364"`;
  `ordered Ramsey number house graph OR pentagon ordering lower bound 26 upper bound 19 SAT 2026`
  (after 2025-11-01); `site:oeis.org ordered Ramsey number 5-vertex ordered graph`: nothing on G5, G6.
- OpenAlex works citing W4416025953: four (arXiv:2604.16188, arXiv:2608.22350, the SIAM Review paper
  10.1137/25m1827554, I. Damnjanovic's 2026 thesis). Read arXiv:2604.16188 and arXiv:2607.06817
  (reflective numbers, which equal ordered ones for G5): their classes are paths, cycles, stars,
  complete graphs and nested matchings, not G5 or G6. The thesis text was still not obtained; the SIAM
  paper was not opened.
- DataCite `query="ordered Ramsey"` (55 records, titles) and Zenodo API (6 records): no other source
  for G5 or G6. One record, 10.5281/zenodo.25500145 (2026-12-21), is this project's own preprint.
- Authors' repository: last commits 2025-10-27. GitHub repository search (`2511.04364`, `"ordered
  ramsey" pentagon`, `"ordered ramsey" house`): none. Code search `2511.04364`: authors, this repo,
  unrelated bibliographies and notes.
- leapsinbounds.org constants page and zerothesis.com `/api/problems`: no ordered Ramsey entry.
- arXiv API: refused (429). arXiv:2511.04364v2: not found (only v1).

**Paper (`sec_ordered.tex`, `intro.tex`) against the repo.** Theorem, edge sets, table rows, clause
counts, both printed colour arrays (compared by script), colour counts, twins, 28 of 153 flips, proof
statistics and hashes all agree with the repo or were recomputed here. The control counts (12 good,
53 bad) are right at the cited commit 051deaf. Mismatches:
- The 2026-12-19 rerun (143 s proof, 9.9 s / 93 s / 5.3 s checks, truncated proof rejected) is not
  recorded anywhere in the repo; RESULT.md has 120 s, 5.7 s, 4.4 s, 79 s. The facts themselves were
  reproduced here, the timings were not.
- "`verify_unsat.py` rejects the control records ... whose n, row, clause count, byte count or formula
  hash is wrong": there is no wrong-byte-count control (only a float one), and the script accepts a
  wrong byte count or proof hash (Defect 1). It also accepts a wrong n if the hash is recomputed.
- "Ancillary files" (standalone checkers, third CNF rebuild, `negative_tests.py`, AST scan, table
  comparison) are not in the repo, so those sentences are not established by it.
- Literature section of the introduction: it says each problem was searched in the dynamic survey,
  arXiv, Zenodo, OEIS, Leaps in Bounds, GitHub and citations, last on 19 December. For this problem
  STATEMENT.md says OEIS was not searched and Leaps in Bounds was not reachable, records no survey
  search of its own, and was last refreshed on 21 December.
- Open problem 1 and "the colour swap is the only obvious symmetry" are behind the repo at 72e5187,
  which has the cube-and-conquer attempt and the symmetry argument (both after the cited commit).
- "None of the four results has yet been through the repository's own review step" is out of date
  once this review is merged (no receipt exists, since the status is `partial`).

**Not verified**
- No formally verified checker (cake_lpr) was run.
- R_ord(G6) <= 33 (flag algebra bound of the source).
- The CDCL neighbourhood and random-walk searches, the CaDiCaL n = 26 timeouts, the CPU-minute
  figures, and tabu/WalkSAT stall numbers.
- The 21% of one cube: `conquer_g6.py summary` on the stored log gives 865/4096 refuted, but the
  per-cube proofs were deleted and were not regenerated, so this is unchecked evidence. The 4,000
  CPU-hour figure is an extrapolation from that one cube.
- `symmetry_g6.py`'s colour-refinement argument was re-run, not re-implemented.
- Shift period 12, and the rows 1 and 7 upper-bound proofs, were not re-run.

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
- Row 6 at n = 26, fourth round (2026-12-21, session 2026-12-21-g6-n26-lookahead-cubes.md;
  about 90 CPU-minutes, at most two processes under `nice -n 10`, CaDiCaL 1.7.3). No answer,
  so R_ord(G6) >= 26 stands and nothing is claimed about n = 26. Every UNSAT below is
  computational evidence only: the LRAT proofs were checked by this folder's `lrat_check.c`,
  not by an established checker, and they cover parts of the search space, not all of it.
  - Symmetry (`python3 symmetry_g6.py 26`, 2 s). Reversal i -> n + 1 - i maps G6 to
    {12, 14, 23, 34, 35, 45}, which is not G6, and it maps none of the 65,780 clause
    variable-sets of the CNF onto one of them, so reversal (with or without colour swap) is
    not a symmetry of the problem: it turns G6-free colourings into colourings free of the
    reversed graph. Colour refinement on the hypergraph of clause variable-sets (one 6-set of
    pairs per increasing 5-subset) is discrete on the 323 pairs that occur in some clause and
    that hypergraph is connected; the pairs {1,25} and {1,26} occur in no clause (a copy uses
    {t_1, t_b} only with t_b = t_2 or t_3 <= 24), so they are free. Hence, apart from those two
    free variables, the CNF's literal-automorphism group is {identity, colour swap} (argument
    in the script's docstring), and the unit clause on one pair already breaks it completely.
    No sound symmetry reduction beyond the one in use exists for this encoding. The one
    freedom is which pair gets the unit: any pair is sound, since exactly one of a colouring
    and its colour swap has that pair red. `conquer_g6.py cnf 26 13 14 OUT` moves the unit to
    {13,14} (SHA-256 56bf36e8...84b58; otherwise the same clauses as search.build(26, 6)).
  - Structured classes (`struct_g6.py`, CaDiCaL, 30 to 60 s limits; all answers came well
    inside the limit except one). Colourings invariant under reversal must avoid both G6 and
    its reversal; the largest such K_n has n = 20 (n = 21, 22, 23, 24 UNSAT in 3 to 12 s each;
    a reversal-invariant colouring of K_{n+2} restricts to one of K_n by deleting both ends, so
    n >= 21 is out). Reversal with colour swap is impossible (the pair {i, n + 1 - i} is its
    own image). Colourings invariant under the shift (i, j) -> (i + P, j + P): largest K_n is
    15, 16, 18, 18, 19, 19, 21 for P = 2, 3, 4, 5, 6, 8, 10 (next n UNSAT); P = 12: SAT at
    21, n = 22 undecided in 30 s. Both: P = 2, 4, 6 give 14, 14, 16. None reaches 26, so these
    classes cannot give R_ord(G6) >= 27. (UNSAT answers here are about the classes only and
    have no certificates.)
  - Lookahead cuber `cube_la.c` (unit propagation, failed literals to a fixpoint, march-style
    product score of weighted shortened clauses, branching on the best pair; complete binary
    tree checked by `conquer_g6.py tree`). On the n = 26 CNF it branches first on pairs next
    to the unit pair: with the unit at {1,2} on {1,3}, {2,3}, {3,4}, ...; with the unit at
    {13,14} on {12,13}, {11,12}, {11,13}, {10,11}, ... (middle pairs). Depth-10 trees: 1,024
    cubes each, no failed literal (`./cube_la CNF 10 0`, 12 s; cube files SHA-256 de1c57a9...
    for the unit at {1,2}, f45bc498... for {13,14}). Four random depth-10 cubes of each, 60 s
    each with --unsat: none decided.
  - Tree size. Random root-to-leaf paths of the pure lookahead tree (`./cube_la CNF 120 0
    SEED`, 30 seeds 101..130 per CNF) end refuted by failed literals at depth 17 to 34 (unit
    at {1,2}; median 25) and 20 to 35 (unit at {13,14}; median 24). Knuth's estimator gives
    about 2^30 and 2^32 leaves, so the lookahead alone is hopeless (about 14 ms per node).
    Prefix cubes of three paths at depths 12, 15, 18, 21 with a 20 s limit: unit at {1,2}:
    decided at depth 18 (0.8 s) on one path, at 21 on another, not by 21 on the third; unit at
    {13,14}: decided at depth 15 (17 s and 0.8 s) on two paths, at 21 (5.8 s) on the third.
  - Adaptive cube-and-conquer under one depth-10 cube (`conquer_g6.py adapt`: CaDiCaL
    --unsat with an 8 s limit; an undecided cube is split 4 levels deeper by `cube_la`, the
    split's tree checked; an UNSAT cube is re-run with --lrat=true --binary=false and its
    proof checked by `lrat_check.c`, then deleted). Logs, with times in tenths of a second,
    are in `runs/`; `python3 conquer_g6.py summary runs/<file>` rebuilds the tree.
    - Unit at {13,14}, cube 129 of the depth-10 file ({12,13} red, {11,12} red, {11,13}
      blue, {10,11} red, {10,12} red, {9,11} red, {9,10} red, {9,12} red, {13,15} red,
      {14,15} blue): 3,010 job-seconds (1,538 s of it in CaDiCaL's first runs), 890 solver
      runs, 831 UNSAT cubes (depth 18 to 30), every proof accepted by `lrat_check.c`, no SAT
      cube. Refuted: 865/4096 (21.1%) of the cube, including (through their subtrees) 3 of the
      4 depth-14 subcubes that were reached; 51 cubes were left open
      (`runs/g6_n26_mid_unit_cube129.jsonl`).
    - Unit at {1,2}, cube 129 of its depth-10 file ({1,3} red, {2,3} red, {3,4} blue, {3,5}
      red, {3,6} red, {5,6} red, {6,7} red, {2,5} red, {1,5} red, {5,8} blue): 1,215
      job-seconds, 525 runs, 486 UNSAT cubes (depth 22 to 42), all proofs accepted; refuted
      0.43% of the cube (`runs/g6_n26_unit12_cube129.jsonl`). So the middle unit refuted about
      20 times more of a cube per second.
    - Extrapolation (one cube, so only an order of magnitude): at the middle unit's rate one
      depth-10 cube takes about 14,000 job-seconds (4 CPU-hours) and the whole instance about
      1,024 times that, some 4,000 CPU-hours. That is far beyond a session's budget; a full
      n = 26 refutation needs a cluster-scale run, and its LRAT proofs would still need an
      established checker to count as proof.
  - Commands (from ~/work/r8_scratch_g6; build `gcc -O2 -o cube_la cube_la.c` and
    `gcc -O2 -o lrat_check lrat_check.c`): `python3 conquer_g6.py cnf 26 13 14
    G6_N26_u1314.cnf`; `./cube_la G6_N26_u1314.cnf 10 0 > B10.cubes`; `python3 conquer_g6.py
    adapt G6_N26_u1314.cnf B10.cubes 129 8 4 3000 B10_129_adapt.jsonl ./cube_la
    --lrat=./lrat_check --proofdir=proofs` (and the same with G6_N26.cnf, A10.cubes, limit
    1200); `python3 struct_g6.py rev 21 60 rev21` (likewise for the other classes).
- Other tables of the source (2026-12-21). Table 7 rows other than 5 and 6 are exact. Table 6
  (ordered graphs on 4 vertices) lists K_4^- intervals [14, 17], [15, 16], [13, 14], but
  Overman, Alm, Coffey and Langhoff (arXiv:1805.09518, Table 1) already give the exact values
  of every ordering of K_4 - e, which equal those lower ends (STATEMENT.md), so there is
  nothing to raise. As a check of `cdcl_ordered`, it found colourings of K_11, K_13, K_14 and
  K_12 for the orderings missing 12, 13, 14 and 23 (their values 12, 14, 15, 13) and answered
  UNSAT at K_12 and K_14 for the first two (no certificate). Tables 3 and 5 (canonical Ramsey
  numbers with any number of colours) were not tried.

