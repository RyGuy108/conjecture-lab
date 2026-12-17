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

None yet.

## Dead ends

- Naive SAT encoding (all collision clauses, symmetry breaking only on numbers 1..k): BR_3(5)
  had 13x more clauses (120,831 vs 9,140) and a 388 MB LRAT proof; at k = 5, n = 22 to 24 (all UNSAT) it timed out at 200 s.
- CaDiCaL on the subsumption-reduced encoding did not finish `h = 4, n = 25, k = 6` in 500 s, while
  `search_dfs.c` took 35 s. For k >= 6 the DFS is the faster route; SAT certificates there need cubing.
