# Result: Saturation number of the house graph (5-cycle plus a chord)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, unreviewed** (PROOF.md, Theorem A): sat(n, house) = ceil(3(n-1)/2) for every n >= 5 except sat(5, house) = 5 (the
  5-cycle) and sat(8, house) = 10 (K_4 with a leaf at each vertex). If it holds, it answers Problem 5.2 of Hua and Peng, arXiv:2606.22006.
- **Written proof, unreviewed** (PROOF.md, Theorem B): for odd n >= 7 the extremal graphs are three explicit families, T, K and B, and one more graph F for
  n = 7: 5 graphs for n = 7, and p + 2 for n >= 9, where p is the number of partitions of (n-3)/2 into at most three parts.
- **By program, in CI:** the values 5, 8, 9, 10, 12 for n = 5..9 and all extremal graphs for these n; the upper bound for n <= 40; the three families for odd n <= 21.
- **By program, off-CI:** the values and all extremal graphs for the larger n in the table.

| n | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sat(n, house) | 5 | 8 | 9 | 10 | 12 | 14 | 15 | 17 | 18 | 20 |
| extremal graphs | 1 | 3 | 5 | 1 | 5 | 7 | 6 | 7 | 7 | 10 |

The values for n = 5..9 are not ours: they are in a table of Jambulapati and Faudree (2014). The general statement was not found in the places listed in
STATEMENT.md. Those do not include OEIS, Zenodo, House of Graphs, Google Scholar, MathSciNet and zbMATH, nor a walk through the arXiv listing of the last twelve months, so
the novelty record (novelty.toml) is incomplete and every claim is at level `none`.

The extremal graphs for even n are listed for n = 6, 8, 10, 12, 14 only (`result.json`); nothing general is claimed about them.

## How it was checked

- `uv run python problems/house_saturation/verify.py` (4 s of CPU time): recomputes everything in `result.json` that is marked as CI above from the definition of the house. It
  builds all connected house-free graphs with at most sat(n, house) edges by adding vertices. search.py, which wrote the record, adds edges instead and uses a different test for the
  added edge. The entries under `large` are only tested as graphs (house-saturated, right number of edges, no repetition, families for odd n); that the lists are complete is off-CI.
- Controls: 3 good, 16 bad (wrong values, a missing, repeated or altered extremal graph, right graphs under a wrong n, empty and truncated lists, a float).
  `uv run pytest problems/house_saturation` (20 s) also compares both house tests with all placements of the house in random graphs, compares the two enumerations, and shows that the
  enumeration by itself rejects the value 11 for n = 8.
- Off-CI enumeration, with nauty 2.8.8 (Ubuntu package 2.8.8+ds-5, `nauty-geng`) and gcc 13.3.0 (`gcc -O3`), run on 2026-12-24:
  `nauty-geng -cq N 0:M | ./sat_cover` and the same with `./sat_paths`. M = ceil(3(N-1)/2).

  | N | edges | `sat_cover` (graphs read / kept) | `sat_paths` | CPU time per run |
  | --- | --- | --- | --- | --- |
  | 11 | 0:15 | 468239 / 6 | the same 6 | seconds |
  | 12 | 0:17 | 7543962 / 7 | the same 7 | 8 s |
  | 13 | 0:18 | 42198052 / 7 | the same 7 | 45 s, 35 s |
  | 14 | 0:20 | 872962789 / 10 | the same 10 (run as 0:19 and 20:20: 224238805 / 0 and 648723984 / 10) | not recorded, 12 min |
  | 15 | 0:21, minimum degree >= 2 (`-d2`) | 129575610 / 8 | the same 8 | 5 min, 4 min |

  The number of graphs read for N = 14 equals geng's own count (`-u`), 224238805 + 648723984.

  For N = 10 (0:16) `sat_cover` read 413286 graphs; 7 of those kept have 14 edges and none has fewer; `sat_paths` keeps the same 7 (0:14). For N = 15 the run was made after Theorem B was written: it predicts nine graphs, of which K(4)
  has leaves, and the eight found are the other eight (`offci/extremal_15_mindeg2.txt`, compared in the tests).

  The two filters share geng, so a fault in geng would hit both; for n <= 9 verify.py and search.py do not use geng and agree. `sat_paths.c` was written first, by another session;
  the author of `sat_cover.c` had seen it, and used another method (mark every pair left out by a house with one edge missing) for that reason.
- Proof: `python3 components.py` (5 s of CPU time) lists all components with net <= 1/2, and those with net <= 1 that have a vertex with k_o >= 2 and degree >= 3 (PROOF.md 5.3, 6.4(a)); the lists agree with
  the hand lists. `python3 check_lemmas.py FILE...` tests the statements listed in PROOF.md section 8 on all house-saturated graphs with n <= 9, n = 10 with at most 16 edges, n = 11 with at most 17 edges, and the extremal graphs for n = 12, 13, 14
  (511 graphs, each from every vertex of minimum degree); `python3 check_lemmas.py --random 20000` on 20000 random ones with 8 to 18 vertices. No failure. Case 3 has 328 and 3436 (graph, root) pairs in these runs.
  Lemma 4.5 is reached by none of these graphs; `python3 check_lemmas.py offci/lemma_4_5_graph.txt` tests it on one graph with 14 vertices (12 times, no failure; also in the tests).
  Such tests can refute a lemma; they do not check an argument.
- The text of PROOF.md was read line by line by one other agent of the same model family, no error found; not read by a person or another model. By the author's own judgement the steps to attack first are 6.3 and 6.4 (Theorem B only), 5.5 and 5.7 (Theorem A), and 4.5, 4.6.

## Review

No review by a person or another model yet. PROOF.md was read line by line by one other agent of the same model family, no error found; not read by a person or another model (2026-12-24). That reader also repeated the enumeration for
n = 5..13, and for n = 14, 15 with minimum degree at least 2, with a filter written separately (the same geng) and found the same graphs.

## Dead ends

- Counting degrees: nearly all vertices of the extremal graphs have degree 2 and one or a few have large degree, so no local degree condition gives 3/2 per vertex. Counting by layers from a vertex of
  minimum degree does.
- Denser gluing, as for C_5 (slope 10/7): an earlier screening found no rooted block with at most 11 vertices of slope below 3/2; Theorem A excludes it.
- In the earlier compressed proof, Case 3 went through the distances from every vertex to an edge between A and B. This works for E < 1 but gets long for the equality case. The mates lemma (PROOF.md 5.5)
  replaces it: a triangle at a common upper neighbour is impossible, which removes almost all component types at once.
- Even n: not attempted. Sum = 1/2 allows one more half unit everywhere, and the lists for n = 10, 12, 14 contain blocks on 5, 6 and 8 vertices.
