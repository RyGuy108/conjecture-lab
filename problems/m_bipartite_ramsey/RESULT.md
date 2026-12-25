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
certificate (AGENTS.md), given the encoding argument in verify_unsat.py's docstring; the one
exception is BR_8(K_{3,3}, K_{4,4}), which uses no SAT solver (its own section below). The
results, except BR_8(K_{3,3}, K_{4,4}) = 52, were reviewed on 2026-12-22 (see Review).

| pair | m | value | status |
| --- | --- | --- | --- |
| K_{3,3}, K_{3,3} | 9, 10, 11, 12 | **23** | known: Harary-Harborth-Mengersen 1981, Theorem 6 (see Review) |
| K_{3,3}, K_{3,3} | 13, 14, 15, 16 | **17** | known: Harary-Harborth-Mengersen 1981, Theorem 6 (see Review) |
| K_{2,2}, K_{5,5} | 9 | **25** | no earlier source found |
| K_{2,2}, K_{5,5} | 10 | **21** | 2026-12-24 (below); no earlier source found, several unread; reviewed by account D on another model, 2026-12-25 (see Review), not by a person |
| K_{2,2}, K_{5,5} | 11, 12 | **20** | 2026-12-24 (below); no earlier source found, several unread; reviewed by account D on another model, 2026-12-25 (see Review), not by a person |
| K_{2,2}, K_{5,5} | 13, 14, 15 | **17** | 2026-12-24 (below); no earlier source found, several unread; reviewed by account D on another model, 2026-12-25 (see Review), not by a person |
| K_{2,2}, K_{5,5} | 16 | **17** | known in effect: Tan's z(16,17;2) = 70 and Collins et al.'s z(16,17;5) <= 201 add to 271 < 272 |
| K_{3,3}, K_{4,4} | 6 | **86** | elementary (see below); not found printed |
| K_{3,3}, K_{4,4} | 7 | **74** | no earlier source found |
| K_{3,3}, K_{4,4} | 8 | **52** | exhaustive search without a SAT solver, 2026-12-24 (below); no earlier source found, several sources unread; reviewed by account D on another model, 2026-12-25 (see Review), not by a person |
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

"No earlier source found" is relative to the searches in STATEMENT.md and the Review; one source that may contain values of this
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
  The proofs are kept outside the repo (`~/work/r9_scratch_brm/lrat*/`, not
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

### BR_m(K_{2,2}, K_{5,5}) for m = 10..16, 2026-12-24 (account B)

Good colourings of K_{10,20}, K_{12,19} and K_{16,16} exist, and K_{10,21}, K_{11,20} and K_{13,17} are forced
(`row55.json`). By deleting rows, BR_10 = 21, BR_11 = BR_12 = 20 and BR_13 = ... = BR_16 = 17. With the values
40, 30, 30, 25 for m = 6..9 above, this completes the row for 6 <= m <= 16; in the notation of
Harary-Harborth-Mengersen, beta(K_{2,2}, K_{5,5}) = {(6,40), (7,30), (9,25), (10,21), (11,20), (13,17)}. For
m = 17 the least n is 13 (turn K_{13,17}); it is 17 if n >= m is required, the published b(2,5) = 17.

- **What made it work.** The earlier CNF orders rows and columns lexicographically. Asking in addition that the
  first row has the most red edges cut K_{10,21} from 513 s to 27 s and K_{11,20} from 363 s to 55 s (CaDiCaL
  1.7.3, one core), and settled K_{13,17} in 298 s, which had no answer after 845 s without it.
  `verify_row55.py` has the exact CNF and a written proof that no good colouring is lost.
- **Check in CI.** `verify_row55.py` checks the three colourings from the definition and rebuilds the three CNFs
  (SHA-256). It does not check unsatisfiability; the stored LRAT proofs do.
- **LRAT proofs** (`python3 search_row55.py prove M N 5 DIR`): 186,716,812 bytes for K_{10,21}, 272,261,120
  for K_{11,20}, 899,578,949 for K_{13,17}. Each accepted on 2026-12-24 by cake_lpr (the commit pinned in
  `proofs/manifest.json`; 7, 9 and 30 s), by drat-trim's `lrat-check` (commit 2e3b2dc), and by two LRAT checkers
  of this repository, `lrat_check.c` and `docs/review-d/m_bipartite_ramsey_lrat.c`. cake_lpr rejected the
  K_{10,21} proof cut short and the K_{10,21} proof given with the K_{11,20} formula.
- **Other routes, no stored proofs** (account B, so not a review): a separately written program that splits on the
  five rows with fewest red edges refuted every case with two solvers and reproduced all published
  (K_{2,2}, K_{3,3}) and (K_{2,2}, K_{4,4}) values; its author also rebuilt the three CNFs from the docstring alone
  with equal hashes, and tested 4,350 random good colourings against the CNF without a violation. K_{13,17} was
  also refuted by splitting into the possible largest rows (3,685 cases), and K_{10,21} by listing the graphs
  formed by the columns with two red edges.
- **Prior art:** STATEMENT.md, searches of 2026-12-24. Published Zarankiewicz tables force K_{m,n} only from
  n = 24, 23, 22, 20, 19, 18, 17 on for m = 10..16. K_{16,16} is the colouring behind b(2,5) = 17
  (Collins et al., arXiv:1604.01257, Theorem 6).

### BR_8(K_{3,3}, K_{4,4}) = 52, 2026-12-24 (account B)

K_{8,51} has a good colouring (`k8_exact.json`, the colouring from the review of 2026-12-22) and K_{8,52}
has none. `python3 problems/m_bipartite_ramsey/verify_k8_exact.py` checks both in plain Python, with exact
integers and no solver: about 1 minute on 4 cores, 4 CPU-minutes. Its docstring has the whole proof:

1. A column is the set R of its red rows. An exchange argument makes all |R| equal to 3 or 4.
2. The 3-sets then form a multigraph on 8 points with A >= 32 edges in which every 4 points span at most 3.
3. Such systems are built up one point at a time: 3, 20, 195, 25402 classes on 4, 5, 6, 7 points.
4. Adding the 8th point gives 179553 systems that pass two counting tests; none leaves room for the
   52 - A columns with 4 red rows.

**A mistake found and fixed on the way.** The first version counted some wasted room twice in `cover` and so
could reject systems that do extend. A test that follows known colourings of K_{8,51} through the search
caught it (`test_k8_exact.py`, `test_no_step_loses_a_known_colouring_of_k8_51`). The fixed script gives the
same answer.

**Other programs** (`second_search/`, written by separate agents of account B that did not see each other's
work; same model, so not a review):
- `ext.cpp` adds rows to whole colourings instead: 64, 2014, 96712 classes on 5, 6, 7 rows, and none extends to
  52 columns (98 billion nodes, 43 minutes on one core). `cpcheck.py` solved the last stage again for all
  96712 with OR-tools CP-SAT, each to proven optimality: the maximum is 51.
- `naive.cpp` repeats the last step of verify_k8_exact.py with no pruning beyond the defining inequalities:
  7,954,865,764 completions of the 25402 classes, 42,310,861 with a possible A, none extends (512 s).
- `labelled.cpp` confirms the class numbers 3, 20, 195, 25402 by orbit counting.
- An earlier C++ version of the same decomposition (not kept) had the same mistake as the first Python version.

Least certain step: the exchange argument (step 1), a written proof; it was tested on 550 random colourings.
There is no machine-checked certificate. `bounds.json` and `verify_bounds.py` (52..57, next section) stay as
they were: their upper bound needs only a two-line count.

Prior art (searches of 2026-12-24, full list in STATEMENT.md): no source read states a value or bound for
BR_8(K_{3,3}, K_{4,4}). Published or public Zarankiewicz bounds give at most <= 56: A. Canli's
z(8,n;4,4) <= 4n + 36 (GitHub, not peer reviewed) with the count of red triples.

### Bounds for BR_8(K_{3,3}, K_{4,4}), recorded 2026-12-23 by account D

52 <= BR_8(K_{3,3}, K_{4,4}) <= 57. Both ends come from the review of 2026-12-22 below and are now
in `bounds.json`, checked by `python3 problems/m_bipartite_ramsey/verify_bounds.py` (under 1 s,
exact arithmetic, runs in CI with the other verify scripts).

- Lower bound: an explicit good colouring of K_{8,51}, found by an integer program in the review
  (floating point, so only a way of finding it) and checked here over all 56 triples and 70
  4-sets of rows. Changing any one of its 408 edges creates a monochromatic copy.
- Upper bound: counting. In a good colouring of K_{8,n} each triple of rows is all red in at
  most 2 columns and each 4-set of rows all blue in at most 3. Give weight 4/19 to each (column,
  red triple) pair and 3/19 to each (column, blue 4-set) pair. A column with r red rows weighs
  (4 C(r,3) + 3 C(8-r,4))/19, which is at least 1 for every r (equal to 1 at r = 3 and r = 4),
  and the total is at most (4 * 2 * 56 + 3 * 3 * 70)/19 = 1078/19 < 57. So n <= 56.
- Controls: 2 good (the record; BR_3(K_{2,2}, K_{2,2}) = 7 by the same two arguments), 12 bad
  (lower bound 53 with the same colouring, upper bound 56 or 58, weights too small, negative
  weight, one edge flipped, a column dropped, m = 9 claimed, roles of red and blue swapped,
  empty list, float, truncated file).
- The earlier bounds 51 and 60 (SAT, uncertified) are superseded. The exact value is in the section above
  (2026-12-24).
- Written by account D, who also wrote the review below, so this part has had no independent
  check: it needs a review by a different model.

## Review

### Review by account D, 2026-12-24 and 2026-12-25 (BR_8(K_{3,3}, K_{4,4}) = 52 and the K_{2,2} versus K_{5,5} row)

Model: `claude-fable-5-2`, for all of it (no helper). Author of both parts: account B (Claude Opus), so this is a review by a
different model for correctness. It is not a novelty review: no prior-art search was repeated and nothing here is called new.

Commit reviewed: 15338140f6c4ad66b87aa6d20d6d37139d30932d (main; the folder is unchanged since). No receipt: the status stays `partial`.
`reviewed_commit` is not set: the rows reviewed on 2026-12-22 (below) were checked at an earlier commit and were not compared again.

| Claim | Verdict |
|---|---|
| BR_8(K_{3,3}, K_{4,4}) >= 52 (the colouring of K_{8,51}) | holds |
| the exchange argument (step 1 of the proof in verify_k8_exact.py) | holds |
| steps 2 to 5 of that proof, and the code that carries them out | read line by line, no error found |
| BR_8(K_{3,3}, K_{4,4}) <= 52 | holds, by the author's exhaustive search (verify_k8_exact.py), read line by line and run again, with step 1 checked by hand and by program; my own CNF for K_{8,52} gave no answer, so I add no second computation of this bound |
| the symmetry argument in verify_row55.py ("unsatisfiable means forced") | holds |
| the three recorded CNFs are what the description A to D says | holds: a separate builder gives the same SHA-256 |
| BR_m(K_{2,2}, K_{5,5}) >= 21, 20, 17 for m = 10, 12, 16 (three colourings) | holds |
| K_{10,21}, K_{11,20}, K_{13,17} forced, so BR_m = 21 (m = 10), 20 (m = 11, 12), 17 (m = 13..16) | holds: CaDiCaL 3.1.1 refutes my own builds of the three CNFs and my own LRAT checker accepts the three proofs |

**The exchange argument, by hand.** With F = sum (2|R| - 7)^2:

- (E) For R inside R' with |R'| >= |R| + 2 and i in R' but not in R, the new sets are R + i and R' - i. A 3-set T without i lies in
  R + i exactly when it lies in R, and in R' - i exactly when it lies in R'. A 3-set T with i lies in neither R nor R' - i, and if it
  lies in R + i it lay in R'. A 4-set P with i contains R + i exactly when it contains R, and R' - i exactly when it contains R'. A
  4-set P without i contains neither R' nor R + i, and if it contains R' - i it contained R. So no count rises. The sizes a < b with
  b >= a + 2 become a + 1 and b - 1, and F falls because x -> (2x - 7)^2 is strictly convex.
- (S) |R| <= 2 and every set that contains R has at most |R| + 1 elements. If |R| <= 1, no set contains a 3-set T above R at all. If
  |R| = 2, only copies of T contain T; were each of the six T above R there twice, a 4-set P above R would contain R and two such T
  twice each, five sets. So some T above R lies in at most one set, and R can become T: T then lies in at most 2 sets, and every 4-set
  that contains T contained R. F falls (from 9, 25 or 49 for this set to 1).
- (L) |R| >= 5 and every set inside R has at least |R| - 1 >= 4 elements. For a 4-set P inside R the sets inside P are copies of P; a
  3-set of P lies in them and in R, so there is at most one copy. R can become P: every 3-set of P lay in R already, P then contains
  at most 2 sets, and no other 4-set contains P. F falls.
- As long as a size is not 3 or 4, take such a set R: either (E) applies to a pair that contains R, or (S) or (L) applies to R. F is
  a non-negative integer, so the process stops, with all sizes 3 or 4 and the same number of sets.

**The exchange argument, by program** (`docs/review-d/m_bipartite_ramsey_fable_k8.py moves 20261225 1600`): 1,600 random good
multisets of subsets of every size 0..8 (up to 47 sets); the three moves applied exactly as stated, 11,523 moves in all (E 10,514,
S 557, L 452): each kept the colouring good, kept the number of sets and lowered F, and a move always applied.

**Steps 2 to 5 and the code.** Read line by line: `thresholds` (A >= 32, then 20, 12, 6, 3 edges on 7, 6, 5, 4 points), `add_point`
(the new point has the least degree; every inequality x_abc + l(ab) + l(ac) + l(bc) <= 3 is tested when its last pair is set),
`canon` (returns a renamed copy, so only isomorphic systems are merged), `last_point` (the bounds low and high, the parity test
with at most 3w odd pairs, the room test with its a completed inequalities per pair, the order of the pairs) and `cover` (each
option is tried and then barred, a 3-set that can no longer be covered is counted as waste once). I found no step that can lose a
colouring.

**The upper bound again, another way** (`docs/review-d/m_bipartite_ramsey_fable_k8.py cnf`): the CNF for K_{8,51} with multiplicities only for the
56 three-sets and the 70 four-sets, which step 1 allows, is satisfiable (CaDiCaL 3.1.1), as it must be. The same CNF for K_{8,52}
(23,608 variables, 47,749 clauses) gave **no answer**: with proof output I stopped the solver after about 28 minutes, when the proof
file had reached 10.7 GB, and without proof output I stopped it after 2 h 20 min. So this formula is no evidence either way. The
upper bound 52 rests on the author's enumeration and on the proof in its docstring, checked as described above, and not on a second
computation of mine.

**The colouring** (`... lower`): from the definition, 3 rows have at most 2 common red columns and 4 rows at most 3 common blue
columns; as red-row sets it is 34 sets of size 3 and 17 of size 4.

**The symmetry argument, by hand.** Among the matrices got by permuting rows and columns in which row 0 has the most ones, take the
greatest in row-major order. If column b is less than column b + 1, swapping them changes the first row where they differ from
(0, 1) to (1, 0), leaves earlier rows alone and keeps every row sum: a greater allowed matrix. The same for rows a and a + 1 with
a >= 1. For a = 0: the columns do not increase, so row 0 is d ones and then zeros; a greater row 1 would have the same d ones and one
more. Clauses A to D then hold with the values the argument gives to the auxiliary variables: each counter clause is an implication
that is true for "at least j + 1 among the first i + 1", C holds because a row with j + 1 ones forces d >= j + 1, and D holds
because the rows and the columns do not increase. Only this direction is needed.

**The symmetry argument, by program** (`docs/review-d/m_bipartite_ramsey_fable_row55.py`, written from the description in the
docstring, not from the code):

- `hashes`: the CNFs built from the description alone have 28,101 / 47,052 / 106,688 variables, 63,605 / 100,827 / 213,658 clauses and
  the three recorded SHA-256 values.
- `greatest`: for every 0/1 matrix of shapes 2x2, 2x3, 3x2, 2x5, 5x2, 3x3, 3x4, 4x3 and 4x4 (76,432 matrices), the greatest matrix,
  found by trying every pair of permutations, has rows and columns that do not increase and a first row of ones and then zeros.
- `sound`: for K_{3,3}, K_{3,4}, K_{4,3} (t = 3) and K_{4,4} (t = 3 and 4), for every good colouring, and for random good colourings of
  K_{4,5}, K_{5,4}, K_{5,5}, K_{5,6}, the greatest matrix with the auxiliary values of the argument satisfies every clause (1,289
  different greatest matrices, 0 failures). For the first three shapes every matrix that satisfies the clauses is a good colouring.
- `witnesses`: the three colourings are good, from the definition (red part two ways).

**The three refutations again.** Off CI, 2026-12-25, Apple M1 Pro, CaDiCaL 3.1.1 with text LRAT proofs, each checked by my own
checker (a plain C program written for these reviews, not a verified checker like cake_lpr, which is not installed here). My builds
have the three recorded SHA-256 values. U10_21: unsatisfiable after 42 s, proof of 204,644,718 bytes accepted (63,605 clauses, 734,495
additions, 177,048 deletion lines). U11_20: after 72 s, 277,671,868 bytes, accepted (100,827; 972,733; 216,524). U13_17: after 379 s,
878,430,647 bytes, accepted (213,658; 3,257,147; 679,140).

**Re-run.** `verify_k8_exact.py`: exit 0, 280 s CPU, classes [3, 20, 195, 25402], 179,553 complete triple systems, three CLAIM lines;
controls 1 good accepted, 16 bad rejected. `verify_row55.py`: exit 0, six CLAIM lines; controls 2 good accepted, 19 bad rejected.
`uv run pytest -q problems/m_bipartite_ramsey`: 98 passed.

**Notes.**

- verify_row55.py prints `CLAIM: BR_m <= n` without checking that the CNF is unsatisfiable, as its docstring says. The bound rests on
  the stored proofs (proofs/manifest.json, tier `scheduled`, checked by cake_lpr in the weekly job and when changed). That is the
  design of the repository; a reader of the CLAIM lines alone would not see it.
- The Outcome table, claims.toml and the `claim` in status.toml said "not reviewed" or "no review yet" for these rows. They now
  name this review, and say that it is a review of correctness by another model and not by a person.

**Not checked.** The programs in `second_search/` (not run, not read); the stored LRAT proofs of the three CNFs (release assets, not
on the review machine) and cake_lpr; every source and every prior-art search; the other rows of the table (reviewed on 2026-12-22).

### Review by account D (claude-fable-5-2), 2026-12-22

Done by a claude-fable-5-2 subagent of account D (the text below); the main session then re-ran
verify and the checker in docs/review-d (all exit 0) and applied the corrections to the record.

Commit reviewed: 402a873. Authors: account A (Claude Opus), commits 1f1c696, f8f22ea, ebc43b4.
`conjecture-lab review-prep m_bipartite_ramsey` refused to run ("the working tree has
uncommitted changes": other reviewers share this tree), so its checklist was followed by hand
from METHOD.md section 7. No receipt is written; the status stays `partial`.

**Main finding (confirmed, sources opened by me): the K_{3,3} vs K_{3,3} values for
m = 9..16 are not new. They were published in 1978-1981.**

- F. Harary, H. Harborth, I. Mengersen, "Generalized Ramsey theory for graphs XII: bipartite
  Ramsey sets", Glasgow Math. J. 22 (1981) 31-41, doi:10.1017/S0017089500004444. Page 31
  defines beta(B1, B2) as the set of pairs (m, n), m <= n, with K_{m,n} -> (B1, B2) and neither
  K_{m-1,n} nor K_{m,n-1} having this property. Page 40, Theorem 6:
  "beta(K_{3,3}, K_{3,3}) = {(5,41), (7,29), (9,23), (13,17)}". Read off: K_{9,23} and K_{13,17}
  are forced and K_{12,22}, K_{16,16} are not, i.e. BR_m = 41 (m = 5, 6), 29 (7, 8),
  23 (9..12), 17 (13..16), exactly this problem's row. Page 39 says the set comes from
  R. W. Irving, "A bipartite Ramsey problem and the Zarankiewicz numbers", Glasgow Math. J. 19
  (1978) 13-26, doi:10.1017/S0017089500003323 (K_{12,22} good from the 3-(22,12,11,6,2)
  design, (9,23) -> (3,3) stated, (13,17) left as a conjecture) and H. Harborth,
  H.-M. Nitzschke, "Solution of Irving's Ramsey problem", Glasgow Math. J. 21 (1980) 187-197,
  doi:10.1017/S0017089500004353 (Theorem 2: every 13 x 17 0-1 matrix has a constant 3 x 3
  submatrix). I read the three PDFs (HHM pages 31, 39-41 as page images; the other two as
  text extracts, theorem statements only, proofs not checked).
- H. Yang, P. Wu, F. Deng, J. Guangzhou Univ. (Nat. Sci.) 19(5) (2020) 1-4, the paper the
  claim says "could not be opened": opened (xb.gzhu.edu.cn, article id 1599). Its Table 2
  gives BR_s(K_{3,3}, K_{3,3}) = 41, 41, 29, 29, 23, 23 for s = 5..10. Its other tables are
  (K_{2,b}, K_{3,3}) b = 4..7, (K_{3,4}, K_{3,3}), (K_{3,5}, K_{3,3}), (K_{2,b}, K_{3,4})
  b = 3..5: no (K_{2,2}, K_{5,5}) and no (K_{3,3}, K_{4,4}).
- So "published only 17 <= BR_10 <= 23", "so BR_9 = BR_10 as conjectured there" and "New as
  far as the sources read show" are wrong for the K_{3,3} rows: the conjecture was settled
  before it was made (Irving 1978 for 9 and 10; in the s-bipartite notation Yang-Wu-Deng
  2020). Olejniczak's thesis does say (text after Theorem 3.1.3, not 3.1.2) "these numbers
  are not known for 9 <= s < BR(K_{3,3}). It was conjectured in [6], however, that
  BR_9(K_{3,3}) = BR_10(K_{3,3}) and shown that 17 <= BR_10(K_{3,3}) <= 23", with [6] the
  Bi-Chartrand-Zhang JCMCC paper: the conjecture and the bound are theirs, not Olejniczak's,
  and the statement was out of date.

**Verdict per item**

| item | verdict | reason |
| --- | --- | --- |
| BR_m(K_{3,3}, K_{3,3}) = 23 (m = 9..12), 17 (m = 13..16) | value holds; **not new** | lower: colourings re-checked; upper: proofs regenerated and checked (below). Known: Harary-Harborth-Mengersen 1981 Thm 6; m = 9, 10 also Yang-Wu-Deng 2020. Counting alone gives <= 23 for m = 11, 12 |
| BR_9(K_{2,2}, K_{5,5}) = 25 | holds; no earlier source found | K_{9,24} good; K_{9,25} forced re-proved |
| 21 <= BR_10(K_{2,2}, K_{5,5}) <= 22 | holds; no earlier source found | K_{10,20} good; K_{10,22} forced re-proved |
| BR_6(K_{3,3}, K_{4,4}) = 86 | holds; elementary | counting bound (part F) is exactly 86; also one line from Culik's formula z_a(m,n) = (a-1)n + (a-1)C(m,a): z_3(6,86) + z_4(6,86) = 212 + 303 = 515 < 516. Not found printed for this pair |
| BR_7(K_{3,3}, K_{4,4}) = 74 | holds; no earlier source found | K_{7,73} good; K_{7,74} forced re-proved (counting gives only 78) |
| 51 <= BR_8(K_{3,3}, K_{4,4}) <= 60 | holds but weak | a two-line count gives <= 57 with no computer, and this review has a good K_{8,51}: **52 <= BR_8 <= 57** |
| reproductions (23 values, m <= 8 and K_{2,2}/K_{4,4} m = 9..13) | holds | same checks; values agree with the Rowshan arXiv papers and Yang Table 2 as read |

**Commands re-run** (repo root, Python 3.14.7, macOS arm64)

- `uv run python problems/m_bipartite_ramsey/verify.py`: exit 0, "20 witnesses, 34 values
  checked", 0.05 s. `verify_unsat.py`: exit 0, all 20 CNFs rebuilt and matching, 2.4 s.
- Controls: `controls/verify/good` 2/2 accepted, `bad` 8/8 rejected (exit 1);
  `controls/verify_unsat/good` 2/2 accepted, `bad` 6/6 rejected.

**Own checker** `docs/review-d/m_bipartite_ramsey_check.py` (exit 0, 22 s; integers and
Fractions only, imports nothing from problems/)

- A. All 20 witnesses are good colourings, tested the other way round from verify.py
  (k-subsets of columns, common rows), plus entry-by-entry tests of every k x k submatrix
  for the smaller ones.
- B. From the witnesses and unsat.json entries alone (monotonicity and row/column symmetry),
  the derived bounds equal all 36 items of the claim (34 exact values, two ranges) and all 34
  result.json values; every lower bound is >= m, so the "least n >= m" convention of
  Bi-Chartrand-Zhang gives the same numbers. The direction of each bound is right: a good
  K_{m',v-1} with m' >= m gives BR_m >= v, a forced K_{m'',v} with m'' <= m gives BR_m <= v.
  The two ranges are not tested by verify.py (they are not in `values`); B tests them.
- C. Own CNF generator, written from the docstring of verify_unsat.py: all 20 CNFs have the
  recorded variable count, clause count and SHA-256.
- D. (`small`, needs cadical) An exact exhaustive search with no SAT solver gives the largest
  good K_{m,n} for (K_{2,2}, K_{2,2}) m = 3, 4, 5 (n = 6, 6, 4) and (K_{2,2}, K_{3,3}) m = 4, 5
  (n = 14, 11); the CNF is satisfiable at n and unsatisfiable at n + 1 in all four encodings;
  and for 88 parameter sets with m*n <= 16, all four encodings (352 CNFs) agree with brute
  force over all 2^(mn) colourings. So the symmetry breaking loses no solution on these.
- Double-lex soundness, by hand: the member of an orbit under row and column permutations
  whose row-major reading is lexicographically least has non-decreasing rows (else swap two
  adjacent rows) and non-decreasing columns (if column b > column b+1, swapping them changes
  the first differing row from ..1,0.. to ..0,1.. and leaves earlier rows alone). The lex
  clauses say exactly "u <= v" with e(i) = "equal on positions 0..i"; the counter clauses
  are Sinz's and are satisfiable whenever at most k-1 of the y are true. The argument in
  verify_unsat.py's docstring is correct.
- F. Elementary counting bound with exact rational weights for every item: it equals the
  claimed upper bound for 15 items (among them K_{3,3} m = 5..8, 11, 12 and BR_6(K_{3,3},
  K_{4,4}) = 86), is weaker for 20, and **beats the claim for BR_8(K_{3,3}, K_{4,4}): <= 57**
  (weights 4/19 per red triple, 3/19 per blue 4-set: every column pattern weighs >= 1, total
  capacity (4*112 + 3*210)/19 = 56.7, so n <= 56).
- E. (`ilp`, scipy/HiGHS, floating point: evidence only) A different formulation, an integer
  program over column patterns with no symmetry breaking, gives the claimed optimum for all
  23 exact items with m <= 9; for the m = 8 range it found a good K_{8,51} for (K_{3,3},
  K_{4,4}) in 120 s. That colouring is stored in the checker, passes part A and verify.py's
  `check_witness`, so BR_8(K_{3,3}, K_{4,4}) >= 52 is proved. For m = 10 it stopped at the
  900 s limit with nothing new (K_{2,2}/K_{5,5}: n = 20 found, bound 22; K_{3,3}: n = 22
  found, bound 23).

**Upper bounds re-proved.** The original LRAT files no longer exist, so their sizes and
SHA-256 in unsat.json and the drat-trim and lrat_check.c results in the logs cannot be
re-checked by anyone. Instead, for each of the 20 entries of unsat.json I wrote the CNF with
my generator (SHA-256 equal to unsat.json), ran `cadical -q --lrat --no-binary` (CaDiCaL
3.1.1, one core) and checked the fresh text LRAT proof with my own checker
`docs/review-d/m_bipartite_ramsey_lrat.c` (clang -O2; RUP steps only, strict: a hint must be
a live clause that is falsified or unit). All 20: CaDiCaL exit 20, checker "VERIFIED UNSAT".
That is every upper bound of the claim: K_{4,15}, K_{5,12}, K_{7,9} (K_{2,2}, K_{3,3});
K_{5,26}, K_{6,22}, K_{8,16}, K_{9,14} (K_{2,2}, K_{4,4}); K_{6,40}, K_{7,30}, K_{9,25},
K_{10,22} (K_{2,2}, K_{5,5}); K_{7,57}, K_{8,45} (K_{2,2}, K_{6,6}); K_{5,41}, K_{7,29},
K_{9,23}, K_{13,17} (K_{3,3}, K_{3,3}); K_{6,86}, K_{7,74}, K_{8,60} (K_{3,3}, K_{4,4}).
Largest: K_{13,17} solve 509 s, proof 1,062,878,136 bytes, check 56 s; K_{10,22} 252 s,
379,316,138 bytes, 30 s; K_{8,60} 22 s; K_{9,23} 24 s; the rest under 3 s. The proofs were
deleted after checking and are not in the repo. My checker rejected four corrupted proofs
(a hint dropped, a literal flipped, the last line removed, a lemma removed) and a proof run
against the wrong CNF. drat-trim was not built or run. My checker is new code with no
outside review; it is a second implementation, not a verified one such as cake_lpr.

**Near misses** (kept outside the repo). verify.py rejected all eight: value 22 with the
n = 22 witness; BR_8 = 23 from K_{9,23} forced (monotonicity the wrong way); BR_13 = 23 from
K_{12,22} good (same, lower side); a scattered blue K_{3,3} (rows 2, 7, 11, columns 3, 10, 21)
written into W12_22_33; a scattered red K_{2,2} in W9_24_25; the (3,4) records claimed for
(4,3); witness `n` one more than the row length; `m` given as `true`. verify_unsat.py
rejected six: entry transposed, pair swapped, clause count + 1, n = 8 with the K_{7,9} hash,
encoding `cd`, proof size 0.

**Defects and overclaims**

1. (confirmed) The K_{3,3} rows are a reproduction, see above. STATEMENT.md lines 86-90 and
   96-99 ("open in every source read") and RESULT.md lines 20-21, 33-34 need the 1978-1981
   sources; the literature search missed the older name "bipartite Ramsey sets".
2. (confirmed) verify_unsat.py accepts a false record: an entry "K_{7,8} forced for
   (K_{2,2}, K_{3,3})" with the true size and hash of that CNF (which CaDiCaL finds
   satisfiable) and any 64 hex digits as proof hash exits 0. The script checks that the CNF
   is the specified one and nothing about unsatisfiability; with the proof files gone,
   nothing in the repo ties a proof to an entry. The claim's "sizes and SHA-256 in
   unsat.json" now describe files that do not exist.
3. (confirmed) "51 <= BR_8(K_{3,3}, K_{4,4}) <= 60 ... new bounds": the upper bound is beaten
   by the counting argument (57) and the lower by the K_{8,51} above (52).
4. (confirmed) RESULT.md line 90-91: "all found by CaDiCaL in under 1 minute" is followed by
   "K_{13,16}: 74.7 s". Line 114: "each SAT/UNSAT answer is in `runs/`" is not so: runs/ holds
   the 20 UNSAT records and the two descent logs; the SAT runs for the (K_{3,3}, K_{4,4})
   witnesses, K_{10,20}, K_{16,16} and the reproduction witnesses are not there.
5. (confirmed) The claim attributes "17 <= BR_10 <= 23" and the conjecture to "Olejniczak
   2019"; the thesis attributes both to Bi-Chartrand-Zhang (JCMCC 108), and the passage
   follows Theorem 3.1.3.
6. (minor, confirmed) COLLAB.md hand-off of 2026-12-21 says the upper bounds were
   "LRAT-checked only by the repo's checker, so evidence" while the later entry and the
   claim say drat-trim; the earlier line was not updated.

**Proposed claim.** "BR_9(K_{2,2}, K_{5,5}) = 25, 21 <= BR_10(K_{2,2}, K_{5,5}) <= 22 and
BR_7(K_{3,3}, K_{4,4}) = 74: no earlier source found (searches of 2026-12-22 in RESULT.md).
BR_6(K_{3,3}, K_{4,4}) = 86 (elementary: counting, or Culik's Zarankiewicz formula) and
52 <= BR_8(K_{3,3}, K_{4,4}) <= 57 (K_{8,51} colouring in docs/review-d; upper bound by
counting). Reproductions: BR_m(K_{3,3}, K_{3,3}) = 41, 41, 29, 29 for m = 5..8, 23 for
m = 9..12 and 17 for m = 13..16 (Harary-Harborth-Mengersen 1981, Theorem 6, from Irving 1978
and Harborth-Nitzschke 1980; m <= 10 also Yang-Wu-Deng 2020; the 2019 statements that m >= 9
is open were out of date); K_{2,2} vs K_{3,3} (m = 4..8), K_{2,2} vs K_{4,4} (m = 5..13),
K_{2,2} vs K_{5,5} (m = 6..8), K_{2,2} vs K_{6,6} (m = 7, 8). Lower bounds: explicit
colourings checked by verify.py. Upper bounds: CaDiCaL UNSAT on double-lex symmetry-broken
CNFs rebuilt and hashed by verify_unsat.py; the original LRAT proofs are lost; all 20 were
regenerated (CaDiCaL 3.1.1) and accepted by account D's LRAT checker on 2026-12-22 (proofs
not kept). Reviewed by account D, 2026-12-22."

**Prior-art searches, 2026-12-22** (done by a helper agent on the same model; I re-opened
the sources quoted above)

- cambridge.org: the three Glasgow Math. J. papers (found from "bipartite Ramsey sets" and
  Irving's title). xb.gzhu.edu.cn issue 2020/19/5: Yang-Wu-Deng full PDF. zbMATH API
  "s-bipartite Ramsey": Yang (Zbl 7403909). combinatorialpress.com: Wan-Li-Deng abstract
  ((K_{2,3}, K_{3,3}) only), Bi-Chartrand-Zhang JCMCC 108 abstract only.
- arXiv 2201.12844, 2202.04921 (and the DMGT version, which adds "m if m >= 14"),
  2202.09645v2 (K_{5,5}: m <= 8 only), 2202.13167 (K_{6,6}: m <= 8 only): main theorems
  agree with the reproduction rows.
- arXiv listing "bipartite Ramsey number", alphaXiv, OpenAlex full text "s-bipartite
  Ramsey" / "m-bipartite Ramsey" and citations of doi:10.7151/dmgt.2034, 10.7151/dmgt.2477,
  10.47443/cm.2022.011, Crossref, DataCite `"bipartite Ramsey"`, Zenodo `"bipartite Ramsey"`
  and `"BR_m" AND bipartite`, leapsinbounds.org constants list, zerothesis.com: nothing with
  (K_{2,2}, K_{5,5}) for m >= 9 or (K_{3,3}, K_{4,4}).
- Zarankiewicz route (J. Tan, arXiv:2203.02283; Collins et al., arXiv:1604.01257): a good
  K_{m,n} needs mn <= z_s(m,n) + z_t(m,n). Gives K_{6,86} forced (above) and, with Collins'
  z_3(13,17) <= 110, K_{13,17} forced (221 > 220); no table of z_5 or z_4 was found that
  settles the (K_{2,2}, K_{5,5}) or (K_{3,3}, K_{4,4}) m = 7 items.
- Not reached: Semantic Scholar (bot block), Baidu Xueshu (403), web.archive.org. Not tried:
  CNKI, Wanfang, cqvip, OEIS, MathSciNet. Not opened: Beineke-Schwenk 1976,
  Bi-Chartrand-Zhang JCMCC 108 full text, Goddard-Henning-Oellermann 2000, Guy 1969.

**Not verified**

- The original LRAT proofs and their drat-trim / lrat_check.c runs (files gone); CaDiCaL
  1.7.3 timings; the repo's lrat_check.c was not audited or run.
- The proofs inside Irving 1978, Harborth-Nitzschke 1980 and HHM 1981 (only the statements
  were read). The Zarankiewicz table values quoted above were not re-derived.
- That no source has the (K_{2,2}, K_{5,5}) m = 9, 10 or (K_{3,3}, K_{4,4}) m = 7 values: the
  K_{3,3} miss shows this literature has older names; "no earlier source found" is all that
  can be said. In particular the HHM-style sets beta(K_{2,2}, K_{5,5}) and
  beta(K_{3,3}, K_{4,4}) were searched for only by title and keyword.
- The DeepMind formalization's BR_9(K_{2,2}, K_{6,6}) <= 43 cited in STATEMENT.md.
- The exact value of BR_8(K_{3,3}, K_{4,4}) (HiGHS's bound n <= 55 is floating point) and of
  BR_10(K_{2,2}, K_{5,5}).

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
