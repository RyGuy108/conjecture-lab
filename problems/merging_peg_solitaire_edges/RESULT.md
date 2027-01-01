# Result: Merging peg solitaire: how many edges make every connected graph solvable

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof that rests on computations, waiting for a review by a different model** (PROOF.md): for every n >= 10 the least k such that every connected graph with n vertices and k edges is solvable in merging peg solitaire is C(n-6,2) + 7. For n = 4, ..., 9 it is 4, 5, 6, 7, 9, 11. This answers the question of Engbers and Weber (2018), p. 66.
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

None yet by a different model.

## Dead ends

- Taking away one vertex at a time (if y has neighbours x, z, and z is a good start of G - x, then y is one of G) leaves too many exceptions: vertices whose neighbours are all cut vertices or all of very large degree.
- For n = 14 and 15 the argument of section 4 needs more cases, and for n = 15 there is one graph without a legal pair (43 edges: a triangle joined completely to an independent set of 11 vertices, 7 of them joined to y). Starting the induction at 14 and 15 by computer avoids this.
