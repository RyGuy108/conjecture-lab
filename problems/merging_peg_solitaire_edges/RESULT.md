# Result: Merging peg solitaire: how many edges make every connected graph solvable

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof that rests on computations, reviewed for correctness by account D on another model; Review below** (PROOF.md): for every n >= 10 the least k such that every connected graph with n vertices and k edges is solvable in merging peg solitaire is C(n-6,2) + 7. For n = 4, ..., 9 it is 4, 5, 6, 7, 9, 11. This answers the question of Engbers and Weber (2018), p. 66.
- **Lower bound for every n >= 7:** the graph X_n (a clique on n - 6 vertices, a path v0 w1 w2 w3 w4 with v0 in the clique, two leaves at w4) has C(n-6,2) + 6 edges and is not solvable.
- **By program, in CI:** the least k for n = 4, ..., 13; X_n for n = 7, ..., 13 by a search of all positions; the finite lists that the proof uses for 16 <= n <= 20.
- **By two programs, not in CI:** the least k for n = 14 and 15, and the statements R(14) and R(15) from which the induction starts.
- **Also by program:** X_n is the only connected graph with C(n-6,2) + 6 edges that is not solvable for n = 12, ..., 15. There are 3 such graphs for n = 10 and 2 for n = 11. For n >= 16 nothing is claimed about this.

Every claim is at novelty level `none`: a survey that treats variants of the game was not read, Google Scholar and MathSciNet were searched for citing works only, and zbMATH not at all (STATEMENT.md).

## What the theorem rests on

The step from n - 2 to n for n >= 16 is a written argument (PROOF.md, sections 4 to 6). These computations are part of the proof (section 7 there has the table):

| Computation | Programs | Size and time (one core) | In CI |
| --- | --- | --- | --- |
| Connected graphs that are not solvable, n <= 11 | verify.py; growth.cpp; growth_check.cpp | at most 117 graphs with the same number of edges; 3 s in Python | yes |
| The same, n = 12 and 13 | growth.cpp; growth_check.cpp | at most 471 and 2,166; 1 s and 4 s | yes |
| The same, n = 14 and 15 | growth.cpp; growth_check.cpp | at most 14,286 and 302,878; 1 minute and 37 minutes | no |
| R(14): every start of degree >= 6 that is not excluded is good in every connected graph with 14 vertices and at least 35 edges | growth.cpp; growth_check.cpp | at most 9,385 pairs; 36 s | no |
| R(15): the same for degree >= 7, 15 vertices, at least 43 edges | growth.cpp; growth_check.cpp | at most 139,682 pairs; 17 minutes | no |
| Lemma 4: 86,105 bipartite graphs with 14 to 20 vertices | finite.cpp | 15 s | yes |
| 38,144 bipartite graphs with 16 to 20 vertices | finite.cpp | 12 s | yes |
| 645 graphs with one cut vertex, 16 to 18 vertices | finite.cpp | 2 s | yes |
| Inequalities between small integers; the search for X_n, all n | check_lemmas.py | under 1 s | yes |

- growth.cpp and growth_check.cpp share no code. They find the same number of graphs or pairs for every number of edges (`programs.json`). They follow the same plan (PROOF.md, Lemma 1), and both were written for this folder.
- The lists of finite.cpp were first made by other programs from the output of geng and genbg (nauty). The numbers of graphs are the same for each run, and no run had an exception.
- The proof does not use a solver.

### Runs outside CI

```sh
cd problems/merging_peg_solitaire_edges
g++ -O2 -std=c++20 -o /tmp/growth_check growth_check.cpp
/tmp/growth_check 14 6 0; /tmp/growth_check 14 6 1                             # R(14): the last line with a number must be below "edges 35"
/tmp/growth_check 15 7 0; /tmp/growth_check 15 7 1                             # R(15): below "edges 43"
/tmp/growth_check 14 0 2; /tmp/growth_check 15 0 2                             # "edges 34: 1" and "edges 42: 1" are the last lines
```

`uv run python problems/merging_peg_solitaire_edges/verify_programs.py --long` does all of this and compares each number with `programs.json`. The first lines of growth.cpp say how to build it with nauty (2.8.8 was used) and what it prints.

## An older way to the start of the induction

The first version of the proof got R(13), R(14) and R(15), the statements for 13, 14 and 15 vertices, in another way. PROOF.md no longer uses it. It gave the same statements, so it is a second check of R(14) and R(15) by a different method. How far it was itself checked:

- **Rebuilt by a second, separate program, with the same outcome:** all connected graphs with 12 vertices and 20 edges (88,525,650 graphs: five in which some start of degree >= 4 that is not excluded is bad), 21 edges (195,410,521: one, X_12) and 22 edges (401,665,379: none); with 12 vertices and 16 or 17 edges (1,694,642 and 5,184,582, starts of degree >= 7: one graph and none); with 11 vertices and 14, 17 and 18 edges (109,844, 1,870,168 and 3,978,187, starts of degree >= 6, 5 and 4: none). The lists of growth.cpp for 12 vertices, which were made without going through all graphs, have the same five graphs and the same X_12.
- **Rerun:** the program for the inequalities (C1), (C2a) and (C2b), which are now in check_lemmas.py.
- **Not rebuilt:** the enumeration of the graphs with 13 vertices in which all neighbours of y have degree at most 4 ("class L", 25.6 million graphs); the answers of the solver CP-SAT for n = 13 and 14; ext.cpp (graphs with one or two vertices more than a listed one, 28.9 and 10.4 million); parity.cpp (graphs that become bipartite, 82.3 million).
- **No certificate:** the CP-SAT answers "infeasible" come without a proof that another program could check.

**A search for bad graphs.** A hill climbing program looked for connected graphs with a bad start of degree >= 5, 6, 7 on 13, 14, 15 vertices and as many edges as possible. It found at most 27, 34 and 42 edges, one below the theorem each time. The next best graphs that it found have 3 to 6 edges less. This is evidence only.

## How it was checked

Python 3.13 and g++ 13.3 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| X_n for n = 7, ..., 13 and all graphs that are not solvable for n = 4, ..., 11, from the rules | `uv run python problems/merging_peg_solitaire_edges/verify.py` | 3 s |
| Compiled programs: n = 12, 13 and the finite lists for n >= 16 | `uv run python problems/merging_peg_solitaire_edges/verify_programs.py` | 15 s |
| The steps of the proof on small and random cases, and its lists of inequalities | `uv run python problems/merging_peg_solitaire_edges/check_lemmas.py` | 3 s |
| Twelve wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good and 30 bad for verify.py, 2 good and 18 bad for verify_programs.py | `uv run conjecture-lab check` | |

check_lemmas.py tests the Return rule, the count modulo 3 and the bound for cut vertices on small graphs, Lemma 1 for 4 and 5 vertices against all graphs, Lemma 2 for all graphs with at most 4 vertices, formula (1), the edge count, step (B), the sets J_w of step (C2b), the count of step (E) and Lemma 3 itself on 2,000 random graphs with 16 to 20 vertices, Lemma 4 on random graphs, and the arithmetic of section 6 for n < 200. Not checked by program: the cases of step (E2) one by one, because no graph satisfies their assumptions; the script only tests that graphs of these shapes have legal pairs.

The proof, in the version with n >= 16 and Computations 1 and 2, was written by account A and then re-derived line by line on the same model. A separate count of the cases of (C1), (C2a) and (C2b) gave the same 103 and 24 cases and the same margins.

## Review

**PROOF.md changed after the review below (2027-01-01, account A), and the change is reviewed in the next paragraphs:** (C2) says that v differs from w and w', the count modulo 3 is named as the first step of the proof of Theorem 2.10 of the source, section 6 separates n >= 14 from the assumption n >= 16, and case (b) says that no graph is left there. STATEMENT.md no longer says that X_8 and X_9 have one edge less than the answer. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D on `claude-fable-5-2`, without a helper; the author is account A on another model. Read: the branch `fm/a-proof-wording-6` at dad66794; the commit that last changed PROOF.md is 28f8d0d0fcb32d7bcd6ea9de3a9d402dbd8093d9. Only the change since the signed review was reviewed (`git diff origin/fm/d-review-proofs-14...HEAD`), with as much of the proof as the changed sentences use; it is a review of correctness and calls nothing new. **The changed text holds. No error and no gap; no theorem changed.** *Derived again by hand:* (C2) from "Suppose first" to its contradiction, with v other than w and w' (a poor vertex w with a neighbour w' in N has no other neighbour in N, and w' is its partner in a pair of N* that fails (L1), so w' is in N*; |N*| >= 5 leaves at least three v; the pair (w, v) has (L1) through w', while (w, w') itself fails (L1), so the old "another vertex" was too wide; 12 >= 2(r - 2 + tau) + ... gives r = 8, tau = 0 and omega = 0; then alpha = 24 against 40); the count modulo 3 for any two classes; section 6: the sum of miss(v) is n(n-1) - 2f(n) = 12n - 56, the inequality gives n >= 14, 19, 28, 56, and with n >= 16 we get r0 >= 7, 9, 17, 44; that case (b) holds no graph, by a count of the reviewer's own (the degrees of the 8 vertices of N(y) - x leave 64 - m or 63 - m edge ends inside, where m <= 6 is the number of edges to x, p and c, so at least 29 edges among 8 vertices); X_n has C(n-6,2) + 6 edges, one less than the answer for n = 7 and for n >= 10 and two less for n = 8 and 9 (7 against 9, and 9 against 11). *Computed again* (`merging_peg_solitaire_edges_change_fable_own.py`: whole numbers, nothing from `problems/`, 1,375,224 checks, exit code 0, 13 s): 9,639 graphs built for the case (C2), with 37,040 vertices w and 197,674 pairs (w, v), in which every statement of the changed sentence is tested from the definitions of section 4 ((L1), (L2), not joined, miss, S(w, v)), while v = w' fails all 37,040 times; the numbers of (C2); section 6 for n < 3000; case (b) in all 56 ways to place the vertex of degree 8, the edges of the seventh vertex of T and the edges inside {x, p, c}: none is possible, each needs at least one edge too many; X_n is not solvable for n = 7, ..., 12 in the real game, and X_10 with any one more edge is solvable; the largest number of edges of a connected graph that is not solvable, found again for n = 7, 8, 9, 10 by adding single edges to trees (Lemma 1 (a)), is 6, 8, 10, 12 with 3, 1, 2, 3 graphs, as in Computation 1, and X_n is one of these graphs for n = 7 and 10 only; 881 excluded starts on 400 connected bipartite graphs, 365 of them not complete bipartite, and none is a good start. *Compared with the source* (Engbers and Weber, Involve 11 (2018) 53-66, the PDF from msp.org, pp. 56-57): Theorem 2.10 is on K_(m,n) with m, n >= 2, and its proof begins with the quantity (p - q) mod 3 for the two partition classes, as PROOF.md and STATEMENT.md now say.

**One remark, not an error.** Case (b) now points to "the review in RESULT.md" for the count that leaves no graph there. The count is four lines and could stand in PROOF.md itself; the proof does not need it, as the new sentence says. **Not checked:** the parts of PROOF.md that did not change (not derived again); the computations of section 7 and the programs of the folder (unchanged, not run); the other sources of STATEMENT.md. The program uses networkx for the list of trees and to tell isomorphic graphs apart; the game and everything else is its own code.

*How this review was run.* The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when the review was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself, worked alone and wrote the two paragraphs above; its programs are in `docs/review-d/` (`merging_peg_solitaire_edges_*_fable_own.py`). The coordinating session ran the program again (exit code 0) and set `reviewed_commit` to 28f8d0d0fcb32d7bcd6ea9de3a9d402dbd8093d9.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on `claude-fable-5-2` (PEG), who read the whole proof independently, opened the source, wrote his own solver, generator and lists, and ran the author's long check. The reviewer derived every written step again himself, wrote his own program, and checked the helper's findings that are repeated below. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 7189ece73de2d8b59ca8e76aa35b60e5eeaf23af, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds, given its computations.** No error and no gap was found in PROOF.md. One sentence of STATEMENT.md is false for n = 8 and 9 (point 1). The theorem rests on the computations of section 7; they were repeated by the helper with code of his own, and the two that are outside CI were also run with the author's programs (point 6).

**The cases n = 14 and 15, and R(14), R(15), which run outside CI: both ways were done.** The helper ran the author's `verify_programs.py --long` (2027-01-01, 11:11:51 to 11:56:07, 44 minutes, exit code 0; its last lines are "R(14) holds", "every connected graph with 14 vertices and 35 edges is solvable", "R(15) holds", "every connected graph with 15 vertices and 43 edges is solvable"; the reviewer read the output file). And the helper wrote a third implementation of the lists of Lemma 1 (own canonical form, own forward solver, no code from `problems/`): every level for n = 12, 13, 14, 15 and for R(14) and R(15) has the number of graphs that programs.json records. The reviewer did not run either again.

Compared with the source (J. Engbers, R. Weber, Involve 11 (2018) 53-66; the copy downloaded by the helper, read by the reviewer in the extracted text for Theorem 2.10; the helper compared the move, "solvable" and the question on p. 66 and found them as in STATEMENT.md).

| Place in PROOF.md | By hand (reviewer) | By program (`merging_peg_solitaire_edges_fable_own.py`) | Helper PEG |
| --- | --- | --- | --- |
| Section 1: subgraphs, count modulo 3, Return rule | derived again | part 2: 400 random connected graphs with 6 to 9 vertices, real game (154 excluded starts, none good; 30,794 uses of the Return rule) | all connected graphs, n <= 10 (Return rule n <= 7) |
| Cut vertices, "at most 5 for n >= 14" | derived again | part 4, n < 400 | all connected graphs, n <= 10 |
| R(n): exactly f(n) edges is enough | derived again | | derived again |
| Section 2, X_n | derived again: the four kinds of move, that K never becomes full again, and the case n = 7 with K = {v0} | part 3: X_n is not solvable for n = 7 to 13 (real game); X_n with any one more edge is solvable for n = 10, 11, 12 (117 graphs) | the search of the records, and X_n for n = 7 to 18 |
| Lemma 1 (a), (b), (c) | derived again: every graph G_e is a connected spanning subgraph of G; in (b) the added edge closes an odd cycle and is not at y; in (c) the classes stay | | derived again; for n <= 10 Computation 1 was also done through ALL connected graphs, without Lemma 1, with the same table |
| Computation 1 | | part 1: all graphs on 4, 5, 6 named vertices: 3, 4, 5 edges and 1, 1, 2 graphs | n = 4 to 10 through all graphs; n = 11 to 15 with his own lists |
| Computation 2 | | | own lists, and the author's long run |
| Section 4: the edge formula, (L1) to (L3), Lemma 2 | derived again | part 4: Lemma 2 in 25,256 cases | computed |
| Lemma 3 (A), (1), g | derived again | part 4 | computed |
| (B): thin components, K_c, U, N* | derived again | | on all connected graphs with n <= 9 |
| (C1) | derived again; the pair (v, w) has (L1) because v is not poor | part 4: 103 cases, least margin 4 | the same numbers |
| (C2), first part | derived again (see point 3) | | derived again |
| (C2a) | derived again | part 4: every r <= 60, 1,644 cases | the same |
| (C2b), the sets J_w | derived again: J_w holds no vertex of N; its neighbours outside are w and perhaps p; if it were not joined to p it would be a thin component whose only neighbour w is in U; the sets are disjoint; every w of N* is a neighbour of J; so mu >= (r - u) + 2 nu >= r | part 4: 24 cases, least margin 4 | as a statement on all connected graphs with n <= 9 |
| (D), (E), (3), (4), the table | derived again, every entry of the table | part 4 | computed |
| (E1) | derived again | | derived again |
| (E2): u = 2, e(W) = 4, r = 8, n = 16, three trees | derived again | | derived again |
| (E2), \|J3\| = 2 | derived again, both orders of p and q | | exhaustive: every graph of this shape has a legal pair |
| (E2), \|J3\| = 3, tau3 >= 2, tau3 = 0, tau3 = 1 with both shapes of J3 | derived again; for p - q - t and m = 4 the count of at most 3 + 3 pairs against 8 | | tau3 = 1 and 2 exhaustive (1,043,731,262 graphs with the case before); tau3 = 0 by hand and a random search only |
| Lemma 4: the three reasons, Q, the reduction to H, the class sizes | derived again; the ten pairs of sizes were found again from the three conditions | part 4: the two lists of sizes | Computation 3 with own code: 86,105 graphs, no exception |
| Lemma 5 | derived again | | derived again |
| Section 6: the sum of miss, E, the number of edges, the end | derived again | part 4 | computed for n < 2000 |
| Section 6, first case | derived again: the least values 6 r0 - 26, 5 r0 - 11, 4 r0 - 4, 7 r0 - 37 | part 4: the same least values for 7 <= r0 < 40 | the same |
| Section 6, second case | derived again | | on all connected graphs with n <= 9 |
| Case (a), Computation 5 | read | | own code: 546, 89, 10 graphs, all solvable |
| Case (b) | derived again; and the case holds no graph (point 2) | part 4 | the same finding |
| Starts that are excluded | derived again: m >= 14 with deg = m - 8, m >= 17 with deg = m - 9, and no third case | | derived again |
| Lemma 3 and the theorem as a whole | | parts 5 and 6 (random, evidence only): a legal pair for each of 42,317 vertices y with miss(y) <= 7 in random graphs with 16 to 19 vertices and f(n) edges; 240 random graphs with 10 to 13 vertices and f(n) edges are solvable | random searches, which the helper calls weak evidence |

`verify.py` and `verify_programs.py` were read. Of the reviewer's 11 changed records for `verify.py`, ten were refused with exit code 1 (k one more; a graph left out; an edge moved in a graph that is not solvable; a leaf of X_7 moved; X_8 with one more edge; a float; a vertex out of range; a loop; the file cut; an edge twice). The eleventh, the list without its last n, is accepted, and rightly: the line CLAIM for the least k is then not printed, so a shorter record does not pass for the full one. All 8 of the reviewer's changed records for `verify_programs.py` were refused (a count changed in two ways; a number of graphs; the edges of a run; the last level left out; `first` changed; a float; the file cut). The helper's 19 were all refused.

1. **Error in STATEMENT.md, not in the proof; no theorem is affected.** "Answer given here": "For n >= 7 a graph with one edge less that is not solvable is X_n". For n = 8 and n = 9 this is false: the answers are 9 and 11, and X_8 and X_9 have 7 and 9 edges. It is true for n = 7 and for n >= 10. The claim in `status.toml` has the right sentence ("a graph with C(n-6,2) + 6 edges that is not solvable"). (Found by the helper; checked by the reviewer.)
2. **Case (b) of section 6 holds no graph.** Its argument is right, but nothing satisfies its assumptions: six vertices of T of degree 9 make T a clique and are joined to x, p and c, so G has 9 + 21 + 18 + e' edges outside N(y) - x and its links to x, p, c, where e' is 2 or 3; the degrees of x, p, c leave at most 8 - e' - 2g further edge ends, with g the number of edges inside {x, p, c}; so the 8 vertices of N(y) - x would have at least 29 + g > 28 edges among them. The case could be closed by this count. (Helper; derived again by the reviewer with his own count, and in part 4.)
3. **Wording, (C2).** "Let v be another vertex of N*": v must differ from w and from w', since the pair (w, w') fails (L1). There are at least 3 such v, and the sentence "The same holds for w' in place of w" covers w and w' themselves. (Helper; checked.)
4. **Wording, section 1 and STATEMENT.md.** "This is Theorem 2.10 of Engbers and Weber": their Theorem 2.10 is about K_{m,n} only; the count is the first step of its proof and uses only the two classes. (Helper; the reviewer read the theorem and the beginning of its proof.)
5. **Wording, section 6.** "we get n >= 16, 19, 28, 56": for mu0 = 8 the inequality gives n >= 14, and 16 is the standing assumption. (Helper; checked.)
6. **What the theorem rests on.** For n >= 16 the written induction (derived again by two readers) and the finite lists; for n <= 15 and for R(14), R(15), programs. Three implementations of the lists follow the same plan, Lemma 1; the plan itself was tested against a run through all graphs only for n <= 10 (helper). The two programs that CI compiles share `canon.h`; the helper's code has another canonical form and gives the same lists. Lemma 3 as a whole, and the last sub-case tau3 = 0 of (E2), are checked by hand and by random search, not by an exhaustive program.
7. **Not checked:** `growth.cpp` was not run (nauty is not installed here); "An older way to R(13), R(14) and R(15)" in section 7, which the proof does not use. **Not opened:** every source of STATEMENT.md other than Engbers and Weber.

Programs: `docs/review-d/merging_peg_solitaire_edges_fable_own.py` (reviewer; 108,480 checks, exit code 0, a few seconds; it imports nothing from `problems/`; parts 5 and 6 are random tests, evidence only). The helper's programs are not in the repository.

**The folder could not be claimed:** `conjecture-lab claim` refuses it while the branch `fm/a-literature-notes` changes its STATEMENT.md without a claim. The review touches RESULT.md, claims.toml and `status.toml` only.

## Dead ends

- Taking away one vertex at a time (if y has neighbours x, z, and z is a good start of G - x, then y is one of G) leaves too many exceptions: vertices whose neighbours are all cut vertices or all of very large degree.
- For n = 14 and 15 the argument of section 4 needs more cases, and for n = 15 there is one graph without a legal pair (43 edges: a triangle joined completely to an independent set of 11 vertices, 7 of them joined to y). Starting the induction at 14 and 15 by computer avoids this.
