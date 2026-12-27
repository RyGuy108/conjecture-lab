# Result: Saturation number of the house graph (5-cycle plus a chord)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed by another model** (PROOF.md, Theorem A): sat(n, house) = ceil(3(n-1)/2) for every n >= 5 except sat(5, house) = 5 (the
  5-cycle) and sat(8, house) = 10 (K_4 with a leaf at each vertex). If it holds, it answers Problem 5.2 of Hua and Peng, arXiv:2606.22006.
- **Written proof, reviewed by another model** (PROOF.md, Theorem B): for odd n >= 7 the extremal graphs are three explicit families, T, K and B, and one more graph F for
  n = 7: 5 graphs for n = 7, and p + 2 for n >= 9, where p is the number of partitions of (n-3)/2 into at most three parts.
- **By program, in CI:** the values 5, 8, 9, 10, 12 for n = 5..9 and all extremal graphs for these n; the upper bound for n <= 40; the three families for odd n <= 21.
- **By program, off-CI:** the values and all extremal graphs for the larger n in the table.

| n | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sat(n, house) | 5 | 8 | 9 | 10 | 12 | 14 | 15 | 17 | 18 | 20 |
| extremal graphs | 1 | 3 | 5 | 1 | 5 | 7 | 6 | 7 | 7 | 10 |

The values for n = 5..9 are not ours: they are in a table of Jambulapati and Faudree (2014). The general statement was not found in the places listed in
STATEMENT.md. Google Scholar, MathSciNet, zbMATH, Zenodo and House of Graphs were searched in part by Ryan's browser agent on 2026-12-25, with nothing found; OEIS, several trackers and more of arXiv were searched on 2026-12-26, also with nothing found. A full walk through the arXiv listing of the last twelve months is missing, so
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
- The text of PROOF.md was read line by line by one other agent of the same model family and then by account D on another model (Review below), no error found. By the author's own judgement the steps to attack first are 6.3 and 6.4 (Theorem B only), 5.5 and 5.7 (Theorem A), and 4.5, 4.6.

## Review

### Review by account D, 2026-12-25 (written proof, Theorems A and B)

Model: `claude-fable-5-2`, for all of it. The first pass (the reading, the three programs and their runs) was made by a helper session
of account D on that model; account D then read the helper's report against PROOF.md, wrote a third count of its own and ran the
helper's programs again (last paragraph). "I" below is the helper. Author: account B (Claude Opus), so this is a review
by a different model for correctness. It is not a novelty review: a Claude model cannot sign one (METHOD.md section 10), no prior-art
search was repeated, and nothing here says the result is new.

Commit reviewed: 15bf8724f1c931799ae61f44df900f5521f5b9c1 (the problem folder is that of main 1533814 except for `read` and `gap` fields
in novelty.toml). No receipt: the status stays `partial`.

| Claim | Verdict |
|---|---|
| `small_values`: sat(n, house) = 5, 8, 9, 10, 12 for n = 5..9 | holds |
| `upper_bound`: the constructions for 5 <= n <= 40 | holds (tested to n = 61) |
| `families`: types T, K, B for odd n from 7 to 21 | holds (tested to n = 61) |
| `larger_values`: 14, 15, 17, 18, 20 for n = 10..14 | holds, reproduced without geng |
| `theorem_a`: e(G) >= 3(n-1)/2 with the two exceptions, for every n >= 5 | no error found in the proof; confirmed for n <= 15 by complete enumeration |
| `theorem_b`: the extremal graphs for odd n >= 7 | no error found in the proof; confirmed for n = 7, 9, 11, 13, 15 by complete enumeration |

**Reading.** PROOF.md was read line by line twice, and sections 3, 4 and 6 a third time, with every inference checked by hand: each use of
(P) and (Q), each list of neighbourhoods, each 4-cycle for the house lemma, each count. I found no error and no gap. Wording only:
in 5.7 (X = 1, first case) and 6.2 (two paths) "(Q) would need b, v0 adjacent" should read "(Q) fails: without the common neighbour each
of v1, v2 has one neighbour left, the same one"; in 4.6 "(u is adjacent to no child)" should read "(u and b ...)"; the hypothesis
d(c) >= 3 of 6.4(a) is not used; `theorem_b` in claims.toml rests on sections 2 to 7, not 3 to 7.

**Recomputed from the definitions, and only read** (METHOD.md section 7). Recomputed on every house-saturated graph with 5 <= n <= 14
(173,123 graphs; 1,747, 124,218 and 55,401 pairs (G, u) in Cases 1, 2, 3), 0 failures: 2.1, 2.2, the formula of 2.4, 3.1 to 3.6 with the
formula of 3.5, 4.1 to 4.6 with both formulas of 4.4, 5.1 to 5.6 with formulas (2) and (3), the conclusions of 3.7, 3.8, 4.7, 4.8, 5.7
and of section 6, and section 7 for n <= 61. 2.1 was also compared with the definition on every non-edge of every labelled house-free
graph on 5 and 6 vertices. Only read: 2.3, 2.5, the case analyses inside 3.7, 3.8, 4.8, 5.7 and 6.1 to 6.4 (21 of the configurations
they exclude were built and behave as stated), and the completeness of the lists in 5.3(b), (c) for the shapes K4, K5, K6, which occur
in no graph with n <= 14. The hypothesis of 4.5 occurs in exactly one house-saturated graph with n <= 14, the graph of
`offci/lemma_4_5_graph.txt`.

**Own programs** (`docs/review-d/house_saturation_fable_gen.c`, `_brute.c`, `_check.py`; the generator, the labelled count and the lemma
tests were written before reading the author's scripts; no shared code, no geng). The generator builds connected house-free graphs by adding a vertex of least degree among the non-cut
vertices, with its own canonical form. It finds 4, 6, 16, 36, 98, 292, 1047, 4470, 23030, 144124 house-saturated graphs for n = 5..14,
least numbers of edges 5, 8, 9, 10, 12, 14, 15, 17, 18, 20, and 1, 3, 5, 1, 5, 7, 6, 7, 7, 10 extremal graphs, the same classes as in
result.json. Only C_5 and K_4 with four leaves have fewer than 3(n-1)/2 edges. For n = 15 there is no house-saturated graph with at most 20 edges and there are exactly 9 with 21 edges, the
9 graphs of Theorem B (2,119,579,678 extensions of the 121,947,680 connected house-free graphs with 14 vertices and at most 20 edges). A second program
counts labelled house-saturated graphs for n <= 9 without any isomorphism test or connectivity assumption; its counts equal the sums of
n!/|Aut| over the classes of the generator. Every listed graph was tested again from the definition with a table of the 60 houses on
five labelled vertices.

**Repository checks.** verify.py exit 0 (4.6 s); 3 good controls accepted, 16 bad rejected; pytest 25 passed; components.py and
check_lemmas.py give the figures in this file. 14 near-miss records of my own were rejected by verify.py. A record that drops one
extremal graph from an even n of `large` is accepted, as the script documents: completeness there is off-CI.

**Checked again by account D.** The two wording points were compared with PROOF.md and are right: with N(v1) = N(v2) = {b, v0}
a path v1 p q v2 that avoids the common neighbour t has p = q, so (Q) fails whether or not b and v0 are adjacent. A third
count (`docs/review-d/house_saturation_fable_count.py`: a table of all 60 C(n,5) labelled houses, every labelled house-free graph
walked) gives for n = 5, 6, 7 the least numbers 5, 8, 9 and the same counts as the helper's `brute`: {5: 12, 6: 15, 7: 30},
{8: 540, 9: 85}, {9: 2835, 10: 5880, 11: 651, 12: 105}. For n = 7 the five graphs of Theorem B have 48, 8, 6, 12 and 6
automorphisms, and 105 + 630 + 840 + 420 + 840 = 2835, so there is no sixth graph with 9 edges. `brute 8` run again: 1,680 = 8!/24
graphs with 10 edges (K_4 with four leaves) and none with fewer. The helper's `spot`, `labelled 5`, `constructions 21`, `values` and
`lemmas` (n <= 11) modes were run again and print what is reported above; `has_house` in `_brute.c` was read (a triangle a b x and
a 4-cycle a b c d on five different vertices). The enumerations for n = 13, 14, 15 were not run a second time.

**Records brought up to date on 2026-12-25** (the freeze on claim texts ended that day). The words "unreviewed" and "not read by
... another model" were replaced in the `claim` of status.toml, in the Outcome and "How it was checked" above, in the status line of
PROOF.md and in `theorem_a` and `theorem_b` of claims.toml; `theorem_b` now names sections 2 to 7, on which its proof rests (it uses 2.1,
2.2 and 2.4). Nothing else in PROOF.md was changed: the three wording points above are left to the author, and none is an error (in
5.7 and 6.2 the printed reason is also a true one, since a path v1 p q v2 needs p and q to be b and v0 in some order, and these are
not adjacent). `reviewed_commit` in status.toml is edd335754c2d28ab43660798a51cbb8765411c69, the commit that holds this status line; its PROOF.md differs from the one
read (commit 15bf872) by that one line. The lists behind "511 graphs" for check_lemmas.py and the
second reader's SAT search named in PROOF.md section 8 are still not in the repository.

**Not checked.** Novelty and the cited sources (no network). The proof for n >= 16 beyond reading; there is no formal proof. `make check`
for the whole repository.

### Review of the paper by account D, 2026-12-26 (`papers/house_saturation` against PROOF.md; correctness, not novelty)

Model: `claude-fable-5-2`, no helper. Author: account A on Claude Opus. Commit read: 2a1af023b66efc0a13a2975072c62184b58725e4 (main); the files of the
paper are the ones of e27bed4 (pull request 209). PROOF.md is unchanged since the review above, so `reviewed_commit` stays. Nothing in the paper or
the proof was edited.

**Verdict: holds. No error and no gap found.**

**What the paper rearranges, checked first.**

| Passage | By hand | By the reviewer's program, on all 173,123 house-saturated graphs with 5 to 14 vertices |
|---|---|---|
| Lemma 4.2 (neighbours of a leaf), Lemma 4.4, Proposition 4.5, Lemma 4.6 (PROOF.md 3.2 to 3.8) | hold | every statement from every vertex u that the proof allows, 0 wrong |
| Lemma 5.2 (\|M\| is not 1 in Case 2), Lemma 5.5 (M is empty when σ(G) ≤ 0), and their use in Section 5.2 (parts of 4.8) | hold | the same |
| Proof of Lemma 6.3 (the list of components, 5.3) | holds | the list and the claim on L_1 and L_2, by enumeration |
| Lemma 6.6(e) (from 5.7 and 6.3) | holds, by hand for each of N_3 to N_6 | reached by no graph with at most 13 vertices and by two graphs with 14 vertices, where it holds |

**The rest against PROOF.md.** Sections 2 to 7 were read line by line. No case, hypothesis or reason was lost, and every lemma is used under its
hypotheses. Theorems 1.1 and 1.2 say what Theorems A and B of PROOF.md prove.

**Section 8 against RESULT.md and the review above.** Table 1 and the other numbers agree. The sentence that exactly one house-saturated graph with at
most 14 vertices has two links with different neighbourhoods was confirmed (it has 14 vertices).

**Wording, for the author (nothing was changed).**

1. Section 8.2 names fewer rearranged passages than there are: also Lemma 6.6(e) with (7.2), Lemma 2.4 in Case 1, Lemma 4.4 and Section 3. Its
   sentence "The second model has not read these changes" is out of date after this review.
2. Section 8.3 does not name Zhang, Bian, Gould and Ji (SSRN 6642106), which STATEMENT.md lists as unread.
3. Section 8.1, "The numbered statements of the original version of the proof were tested on all these graphs": the review of 25 December read
   2.3, 2.5 and the case analyses and did not recompute them. With the program below the statements of Sections 2 to 7 of the paper are tested.
4. `\repocommit` in main.tex names a commit that does not contain numbers.py.
5. The docstring of numbers.py says n ≤ 9 where the code stops at 8.
6. The verdict in STATEMENT.md ("not yet reviewed") and line 20 of this file ("OEIS, the trackers and a walk through the arXiv listing of the last
   twelve months are missing") no longer match Section 8.3 of the paper.

**Commands.**

```sh
python3 papers/house_saturation/numbers.py                           # exit 0, n = 5 to 8, 0 failures
uv run python docs/review-d/house_paper_fable_check.py               # exit 0
uv run python docs/review-d/house_paper_fable_check.py --self-test   # five wrong variants, each noticed
```

Off CI, with the lists of all house-saturated graphs from `docs/review-d/house_saturation_fable_gen.c` (5 to 14 vertices; 23 minutes for 14):
numbers.py gives 0 failures and reaches Lemma 6.6(e) twice; the reviewer's program tests 106 statements, 0 wrong, in under three minutes. It is own
code with integers only and takes nothing from `problems/` or from numbers.py.

**Not checked.** Novelty and the literature; no cited source was opened. The LaTeX was not compiled (labels, references and citations were checked
by a script). Nothing was computed for 15 vertices in this review.

### Earlier reading by the author's side

PROOF.md was read line by line by one other agent of the same model family, no error found; not read by another model (2026-12-24). That reader also repeated the enumeration for
n = 5..13, and for n = 14, 15 with minimum degree at least 2, with a filter written separately (the same geng) and found the same graphs.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, edd335754c2d28ab43660798a51cbb8765411c69, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff edd335754c2d 80a991488363 -- problems/house_saturation/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- Counting degrees: nearly all vertices of the extremal graphs have degree 2 and one or a few have large degree, so no local degree condition gives 3/2 per vertex. Counting by layers from a vertex of
  minimum degree does.
- Denser gluing, as for C_5 (slope 10/7): an earlier screening found no rooted block with at most 11 vertices of slope below 3/2; Theorem A excludes it.
- In the earlier compressed proof, Case 3 went through the distances from every vertex to an edge between A and B. This works for E < 1 but gets long for the equality case. The mates lemma (PROOF.md 5.5)
  replaces it: a triangle at a common upper neighbour is impossible, which removes almost all component types at once.
- Even n: not attempted. Sum = 1/2 allows one more half unit everywhere, and the lists for n = 10, 12, 14 contain blocks on 5, 6 and 8 vertices.
