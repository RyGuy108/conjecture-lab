# Result: Small B_h-Ramsey numbers BR_3(k) and BR_4(k)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BR_2(k) = SR(k) (control, arXiv:2309.08553) | 3 | 8 | 15 | 25 | | | | | | |
| BR_3(k) | 3 | 7 | 10 | 17 | 21 | 28* | >= 35 | >= 41 | >= 46 | >= 52 |
| BR_4(k) | 3 | 5 | 10 | 13 | 18 | 25* | >= 29 | >= 33 | >= 37 | >= 41 |

- Unstarred values are exact: an explicit partition of [1, v - 1] into k B_h sets, and an
  exhaustive search in verify.py that finds no partition of [1, v]. The same upper bounds are
  also UNSAT by CaDiCaL with LRAT proofs checked by drat-trim's `lrat-check` (`sat_runs.json`).
- Starred values are **computational evidence**: the lower bound is an explicit partition checked by
  verify.py; the upper bound rests on exhaustive searches (below) by two different programs for
  each of BR_3(6) and BR_4(6). Neither is re-run by verify.py (too slow for CI).
- ">= m + 1" entries are explicit partitions of [1, m] (BR_h(k) > m), found by `search_dfs.c`,
  simulated annealing, or kissat (see Lower bounds below).
- The h = 2 row reproduces the published Sidon-Ramsey values with the same code, as a control.
- As far as the searches in STATEMENT.md reach, no value of BR_h(k) for h >= 3 was published before.
  OEIS could not be searched from the machine used (proxy 403); that check is still owed.

## How it was checked

- `uv run python problems/bh_ramsey_small/verify.py` (about 65 s): checks every partition by
  listing all h-multiset sums of each class, and for the exact rows runs its own exhaustive
  search of [1, v] (classes unlabelled: each number goes into a non-empty class or the first
  empty one). It shares no code with search.py or search_dfs.c. BR_3(5) = 21 is the slowest (about 40 s).
- `uv run python problems/bh_ramsey_small/search.py table` (about 40 s) recomputes the exact rows
  with a different Python search (integer bitsets of sums) and writes the `exact` part of result.json.
- SAT, 2026-12-17: `python gen_cnf.py H N K > i.cnf; cadical -q --no-binary --lrat i.cnf i.lrat;
  lrat-check i.cnf i.lrat`. CaDiCaL 3.1.1 (commit 601d873), drat-trim commit 2e3b2dc. Every UNSAT at
  the exact values (h = 2, k = 4; h = 3, k = 4, 5; h = 4, k = 4, 5) printed `c VERIFIED`; SHA-256 of
  each CNF and proof in `sat_runs.json`. Longest: BR_3(5), 62 s solve, 264 MB proof, 4 s check.
  The encoding: x(i, c) for number i in class c; every number in some class; value precedence on
  classes (class c used only after class c - 1 has a smaller member; sound because classes are
  unlabelled); for each pair of distinct equal-sum m-multisets (2 <= m <= h) with disjoint
  supports, no class contains the whole support. A class is B_h iff it has no such pair: cancel
  common elements from any equal-sum pair of h-multisets. Supports containing a smaller support are dropped.
- Evidence rows, `search_dfs.c` (cc -O3), 4-core cloud VM, 2026-12-17:
  - `./search_dfs 3 28 6`: UNSAT, 2,644,302,359 nodes (under an hour); `./search_dfs 3 27 6`: SAT.
    Second, independent run with `search_ordered.c` (described below): `./search_ordered 3 27 6` finds a
    partition (456,955,982 nodes, 174 s) and `./search_ordered 3 28 6` prints
    `NO_SPLIT h=3 n=28 k=6 nodes=13122249961` (74 minutes). So BR_3(6) = 28 also rests on two search
    methods, but on no certificate.
  - `./search_dfs 4 25 6`: UNSAT, 44,270,837 nodes (35 s); `./search_dfs 4 24 6`: SAT.
    Second, independent run with search.py's Python search (numbers in order, integer bitsets):
    [1, 25] has no partition into 6 B_4 sets (133,243,638 nodes, 590 s) and [1, 24] has one (223 s).
    Third run with `search_ordered.c` (a C port of verify.py's method: numbers in order, explicit
    lists of multiset sums, no bitset lemma): no partition of [1, 25], 133,243,638 nodes, 56 s.
    So BR_4(6) = 25 rests on two different search methods (three runs), but on no certificate.
- Lower bounds: `./search_dfs H N K 300000000` (and a 300 s cap), raising N until no partition is found
  within the limit. The first N that hit the limit: (h, k) = (3, 7) 33, (3, 8) 39, (3, 9) 44, (3, 10) 50,
  (4, 7) 29, (4, 8) 33, (4, 9) 37, (4, 10) 41. These are search limits, not upper bounds.
- Better h = 3 lower bounds, 2026-12-17 (second session). Simulated annealing on the collision supports
  (minimise monochromatic supports, 50M moves per seed) found a partition of [1, 34] into 7 B_3 sets.
  kissat (commit 33c079a) on `gen_cnf.py` instances found partitions of [1, 40], [1, 45] and [1, 51]
  into 8, 9 and 10 B_3 sets. Each partition is checked by verify.py from scratch. Next instances
  timed out (kissat, 1500 s for k = 7, 8 and 1200/900 s for k = 9, 10): (3, 7) 35, (3, 8) 41,
  (3, 9) 46, (3, 10) 52. For h = 4, kissat did not beat the DFS bounds: [1, 29] into 7 and [1, 33]
  into 8 B_4 sets both timed out at 1500 / 1200 s. Search limits again, not upper bounds.

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed:
be911f53f9e10dfb00f64bb4ee036e39ecfe9098. Author: account A (Claude Opus; the exact model id is
not recorded in the repository). The problem is claimed by account A (COLLAB.md); this review did
not take the claim. No receipt: the status stays `partial`. Work done 2026-12-22 and 2026-12-23.

Who did what: a helper session of the same model did the runs, wrote the two programs in
`docs/review-d/` and drafted this text. The lead reviewer re-derived the soundness of the CNF
(classes numbered by least element satisfy every clause, so UNSAT means no partition), recomputed
SR(k) for k <= 3, BR_3(k) for k <= 4 and BR_4(k) for k <= 4 with a separate 30-line brute force
(3, 8, 15; 3, 7, 10, 17; 3, 5, 10, 13: all as claimed), ran four near misses of their own on
verify.py (a class that is not B_3, "BR_3(3) = 9" with an honest partition, a partition that
misses a number: all exit 1; a true record: exit 0), and decided the verdict.

**Verdict: HOLDS WITH CORRECTIONS.** Every number in the claim survived every check below. The
corrections are to the wording of the claim and to what the checks cover, not to any value.

What each part of the claim rests on after this review:

| Part of the claim | Rests on | Checked in CI | Checked by the reviewer |
| --- | --- | --- | --- |
| BR_3(k), BR_4(k) for k <= 5, and SR(k) for k <= 4 | partition of [1, v - 1]; exhaustive search of [1, v] | yes, verify.py | own Python search and own C search, same 14 values |
| the same upper bounds by SAT, 5 of the 14 cells | CNF from gen_cnf.py, UNSAT with a checked proof | no (nothing reads sat_runs.json) | CNFs rebuilt and proofs checked off-CI, below |
| BR_3(6) = 28, BR_4(6) = 25 | lower: partition; upper: exhaustive searches, no certificate | lower bound only | own C search, both cells; evidence, not proof |
| BR_h(k) >= ... for k = 7..10 | explicit partitions | yes, verify.py | all 8 partitions re-checked |

Since 2026-12-23 LRAT proofs for the five SAT cells are stored (proofs/manifest.json) and cake_lpr checks them in CI, two on
every pull request and three weekly. The table and the text below describe the state at the review.

Corrections made to the record (old and new wording are in the commit):

1. The claim said "the upper bounds are also UNSAT by CaDiCaL ... verified by drat-trim
   lrat-check", which reads as all ten; a later sentence limited it to five cells. The claim now
   names the five cells once and says the SAT route is checked off-CI only.
2. The claim credited SR(k) = 3, 8, 15, 25 to arXiv:2309.08553. That paper lists them as
   previously known (its Table 2, credited there to Liang, Li, Xiu, Xu 2013 and Xu, Liang, Luo
   2018, neither opened by me). The claim now says so.
3. "OEIS not checked" is out of date: OEIS was searched on 2026-12-22 (STATEMENT.md) and has
   neither row. The line in Outcome above ("that check is still owed") is the authors' text and
   is left as written.
4. The claim now says that the k = 6 values and the k >= 7 lower bounds are not pinned by
   verify.py (finding 1).

Findings (none changes a value; none is fixed in verify.py by this review):

1. **verify.py does not pin the k >= 6 numbers.** On the recorded file it compares only the 14
   exact values with its table. In a scratch copy of the problem folder I changed result.json to
   say BR_3(6) = 27 (the recorded partition without 27), deleted the BR_4(10) row and cut the
   BR_3(10) bound from 52 to 41: `python problems/bh_ramsey_small/verify.py` still exits 0. An
   "evidence" entry is checked as a lower bound only, so any smaller value with an honest partition
   passes (also "BR_3(6) = 8" and "BR_4(6) = 24" as files of their own). Nothing false can be
   certified this way, since each accepted row is a true lower bound, but the claim's k >= 6
   numbers are held by result.json alone. A table for the evidence and lower-bound rows next to
   CLAIMED_EXACT, compared on the recorded file, would close it. docs/review-d/bh_ramsey_small_check.py
   has such a table and rejects the changed copy.
2. **sat_runs.json is read by no check.** `grep -rn sat_runs` over the repository's Python, TOML,
   YAML and Makefile finds only the claim text and my checker. A scratch copy in which the run
   (h, n, k) = (3, 21, 5) was replaced by "(3, 20, 5) UNSATISFIABLE" with the honest SHA-256 of
   that CNF (which is satisfiable) passes verify.py unchanged. So the SAT refutations are a record
   that CI neither proves nor hash-checks. test_problem.py only counts the variables and clauses
   of one small instance of gen_cnf.py. My checker rejects the changed copy (part E).
3. **The recorded proof hashes cannot be reproduced.** The five staged proofs were made again with
   CaDiCaL 3.1.1 and the same options; all five have a different SHA-256 from `lrat_sha256` in
   sat_runs.json, while all five CNF hashes agree. The original proof files are not stored, so
   `lrat_sha256` and `drat_trim_lrat_check_verified` describe files nobody can check now. What
   can be checked is the CNF hash plus a fresh proof.
4. The false exact bounds I tried are rejected: "BR_3(5) = 20" in a copy of the recorded file,
   and "BR_4(5) = 17", "BR_3(4) = 16" as files, each with an honest partition (exit 1, "[1, v]
   does split").

What I re-derived:

- Definition. The statement is the definition of arXiv:2111.08076 with "k parts" read as "at
  most k non-empty parts" (quotes and the argument that this is the only sensible reading are in
  STATEMENT.md). verify.py's `is_bh` lists the sums of all h-multisets with repetition, which is
  the definition word for word.
- verify.py's search. `grow` keeps, for a class, the sums of its j-multisets for j <= h as lists.
  The class with y added is B_h iff the sums of the h-multisets that contain y are pairwise
  distinct and miss the old h-sums; that is exactly its test, given that the class was B_h
  before. Numbers are placed in order and only the first empty class is tried, which keeps every
  partition up to renaming classes. So "no partition found" is a proof for the 14 exact cells.
- The CNF (gen_cnf.py, read line by line). Variables x(i, c), "i is in class c", and m(i, c),
  "class c has an element <= i". Clauses: every number has a class; m(i, c) <-> x(1, c) or ...
  or x(i, c); x(i, c) -> m(i - 1, c - 1) for c >= 1 (and not x(1, c)); for every forbidden set F
  and class c, not all of F in c. There is no at-most-one clause and none is needed. Soundness
  for UNSAT: take any partition of [1, n] into at most k B_h sets and number its classes by
  increasing least element. Then every clause is true: a class c >= 1 that contains i has least
  element <= i, and class c - 1 has a smaller least element, hence an element < i; the number 1
  is in class 0; no class contains a non-B_h set, because subsets of B_h sets are B_h. So an
  unsatisfiable CNF means no such partition. There are no cubes and no other symmetry breaking.
- The forbidden sets. gen_cnf.py derives them from pairs of equal-sum m-multisets with disjoint
  supports (m <= h) and drops supersets. I did not follow that route. I computed the
  inclusion-minimal non-B_h subsets of [1, n] by brute force from the definition (they have at
  most 2h elements) and built the CNF from them with my own code: for all ten instances of
  sat_runs.json the clause set equals the one gen_cnf.py prints, and that text has the pinned
  SHA-256. I also checked by brute force, on 114 small cases (h = 2, 3, 4; k <= 4; n <= 10, or
  n <= 8 for k = 4), that each of the 5,559 partitions into B_h sets satisfies every clause of
  the repository's CNF, and that CaDiCaL's answer equals plain enumeration in every case.
- search.py's bitset lemma, search_dfs.c (forward checking, most-constrained number first, first
  empty class) and search_ordered.c were read and I found no error. I did not re-run them.

What I ran, with exit codes (machine shared; load average 190 to 370 on 2026-12-22):

- `uv run python problems/bh_ramsey_small/verify.py`: exit 0, 205 s. Good controls (3): exit 0.
  Bad controls (11): exit 1 each. `uv run pytest -q problems/bh_ramsey_small`: exit 0, 4 s.
  After the two bad controls of this review were added: both exit 1 under verify.py, and the
  same pytest command exits 0 (28 passed).
- Proofs, off-CI, for the five UNSAT runs. For each: the staged CNF's SHA-256 equals
  `cnf_sha256` in sat_runs.json and the SHA-256 of `gen_cnf.py H N K`; `cake_lpr CNF LRAT` on the
  staged LRAT proof (made by a helper with CaDiCaL 3.1.1) exits 0 and prints `s VERIFIED UNSAT`;
  then a second proof from `cadical --unsat --binary=false CNF DRAT` (CaDiCaL 3.1.1, exit 20)
  is accepted by `drat-trim CNF DRAT -t 200000` (`s VERIFIED`, exit 0). cake_lpr commit 2f20b14,
  drat-trim commit 2e3b2dc.

  | h, n, k | CNF SHA-256 (first 16) | CNF bytes | LRAT bytes | cake_lpr s | DRAT bytes | drat-trim s |
  | --- | --- | --- | --- | --- | --- | --- |
  | 2, 25, 4 | 9dd19bb02b73b2ea | 82,418 | 84,381,525 | 17 | 43,905,455 | 51 |
  | 3, 17, 4 | 2fd93090a83321df | 54,573 | 700,115 | 0 | 438,245 | 1 |
  | 3, 21, 5 | 30ceb26e3cae3cc9 | 156,896 | 249,644,731 | 33 | 134,354,136 | 135 |
  | 4, 13, 4 | fe0750038a4ab0fc | 16,784 | 414,423 | 0 | 213,205 | 0 |
  | 4, 18, 5 | 17c6168ba9421cf1 | 94,561 | 47,971,169 | 4 | 28,110,529 | 31 |

- Own checker, `uv run python docs/review-d/bh_ramsey_small_check.py`: exit 0, 614 s,
  `check: PASS`. It imports nothing from this folder (it runs gen_cnf.py as a program to compare
  its output). Parts: A, a counting B_h test against the literal definition on every subset of
  [1, 11]; B, all 24 partitions of the record, by the counting test and by forbidden sets; C, an
  exhaustive search for each of the 14 exact cells, different from verify.py's (classes as bit
  masks, a number may join a class iff no forbidden set is completed); D, the claim's numbers
  against the record; E, the CNFs as above, the runs against the claim, and the model of each
  satisfiable run decoded into a partition. Node counts of search C: BR_2(4) 3,665,874;
  BR_3(4) 16,845; BR_3(5) 6,329,607; BR_4(4) 8,691; BR_4(5) 762,698.
- Own C search, `docs/review-d/bh_ramsey_small_search.c` (128-bit masks of multiset sums; the
  lemma it uses is proved in its header): `table` gives the same 14 values with the same node
  counts as search C (2 s). k = 6, evidence only: `4 25 6` prints NO_PARTITION, 133,243,638 nodes,
  29 s; `4 24 6` finds a partition; `3 27 6` finds a partition after 456,955,982 nodes, 72 s;
  `3 28 6` prints NO_PARTITION, 13,122,249,961 nodes, 2,040 s. The node counts for (4, 25, 6),
  (3, 27, 6) and (3, 28, 6) are exactly the ones this file reports for search_ordered.c, as they
  should be: the order of placement is the same and the class test is exact in both. The
  partition it finds for (3, 27, 6) is the one in result.json.
- Near misses of my own. Rejected by verify.py and by my checker (exit 1): "BR_4(5) = 17" and
  "BR_3(4) = 16" with honest partitions; a class {1, 2, 5} that is B_3 but not B_4
  (1 + 1 + 1 + 5 = 2 + 2 + 2 + 2) in an h = 4 entry; JSON `true` standing for the number 1; a
  number outside 1..m. The third and fourth are now bad controls
  (`controls/verify/bad/class_b3_but_not_b4.json`, `json_true_for_one.json`). Accepted by
  verify.py (exit 0): the two evidence files of finding 1; my checker, run on a file, also
  checks evidence rows as lower bounds only, and pins their values only on the recorded file.
  Recorded-file tests, each in a scratch copy of the problem folder (the repository's files
  were not touched): (a) evidence BR_3(6) = 27, the BR_4(10) row deleted, BR_3(10) >= 41:
  verify.py exit 0 (156 s), my checker exit 1 (part D); (b) sat_runs.json with
  "(3, 20, 5) UNSATISFIABLE" and that CNF's honest hash: verify.py exit 0 (168 s), my checker
  exit 1 (part E); (c) exact BR_3(5) = 20 with an honest partition: verify.py exit 1 (52 s).

Prior art (2026-12-22 and 2026-12-23, details in STATEMENT.md): OEIS (both rows, the rows extended by the k = 6
values, the rows minus one), arXiv full text, OpenAlex, DataCite, zbMATH Open, GitHub, a web
search and two public result lists. No numerical value of BR_h(k) for h >= 3 anywhere. This is
"none found", not "first": MathSciNet and Google Scholar were not searched, and the journal
version and the extended abstract of arXiv:2111.08076 were not opened (the arXiv v2 text was).

What could become `proved`, and what is missing:

- The k <= 5 table (ten values, plus the four control values) is proved by a verify script that
  runs in CI, and this review re-derived it twice. It could be `proved` if it were a statement of
  its own: this problem has no frozen statement, and its claim also carries the k = 6 evidence
  and the lower bounds, so the status of the whole stays `partial`.
- Missing for BR_3(6) = 28 and BR_4(6) = 25: a checked certificate that [1, 28] has no partition
  into 6 B_3 sets and [1, 25] none into 6 B_4 sets. RESULT.md's dead ends say CaDiCaL did not
  finish (4, 25, 6) in 500 s, so this needs a cube split with a coverage proof, or a search that
  CI can afford (my C search needs 29 s for (4, 25, 6) and 34 minutes for (3, 28, 6) on a loaded machine).
- Missing for the SAT route to count in CI: a check that reads sat_runs.json, rebuilds each CNF,
  matches the hash and checks a stored proof; today that is all off-CI.
- Missing for the k >= 6 rows in general: the table in verify.py of finding 1.

Not checked: the proofs of the cited asymptotic theorems; the simulated annealing and kissat runs
that found the k >= 7 partitions (only the partitions matter, and those were checked); the
original proof files behind `lrat_sha256` (not stored); search_dfs.c, search_ordered.c and
search.py were read, not re-run; whether a better lower bound exists for k >= 7 (the claim does
not say there is none).

## Dead ends

- Naive SAT encoding (all collision clauses, symmetry breaking only on numbers 1..k): BR_3(5)
  had 13x more clauses (120,831 vs 9,140) and a 388 MB LRAT proof; at k = 5, n = 22 to 24 (all UNSAT) it timed out at 200 s.
- CaDiCaL on the subsumption-reduced encoding did not finish `h = 4, n = 25, k = 6` in 500 s, while
  `search_dfs.c` took 35 s. For k >= 6 the DFS is the faster route; SAT certificates there need cubing.
