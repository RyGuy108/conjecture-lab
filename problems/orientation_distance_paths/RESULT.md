# Result: Colouring the orientation distance graphs of paths

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem A): the orientation distance graph of the path with 2k vertices has chromatic number 1 for k = 1, 3 for k = 2 and 4 for every k >= 3. So the conjecture of the source, that it is always 3 for even n (printed "odd", see STATEMENT.md), is false, first for the path with 6 vertices.
- **Same standing** (Theorem B): if some orientation of a graph G is isomorphic to no other one, then the whole graph D_o(G) is bipartite. This proves the claim of Chartrand, Erwin, Raines and Zhang whose proof the source calls incomplete.
- **By program, in CI:** the chromatic numbers for 2, 4, ..., 14 vertices, from the definition.

Every claim is at novelty level `none`: a thesis that cites the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Colourings, and nine orientations that need four colours, for all even paths up to 14 vertices | `uv run python problems/orientation_distance_paths/verify.py` | under 1 s |
| The steps of the proof for 4, 6 and 8 vertices; Theorem B on the 26 connected graphs with 2 to 5 vertices and at most 7 edges | `uv run python problems/orientation_distance_paths/check_lemmas.py` | 1 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good, 18 bad | `uv run conjecture-lab check` | |

Before the folder was made, a SAT solver gave the same chromatic numbers for the paths with 2 to 12 vertices, and Theorem B was tested on 133 connected graphs. The proof was written by account A and read twice line by line on the same model.

## Review

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. Author: account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorem A, Theorem B and its more general form hold. No error or gap found.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Section 1: names of the orientations, the neighbours, s and t | re-derived | D_o(P_n) built from the definition (sets of arcs up to the automorphisms of the graph) for 2 to 12 vertices, against the description |
| Section 2: the colouring with four colours | re-derived | proper for 4 to 14 vertices |
| Section 3: the nine points, the vectors v_i, the unit squares with sum 0, the sign argument for E_i | re-derived, each of the nine points and each edge among them | the nine points and their edges from the definition; all 3^9 maps with three colours: 246 are proper on the grid edges, none of them on the other edges too; the steps of the sign argument on each of the 246 |
| k = 1 and k = 2 | re-derived | chromatic numbers 1, 3, 4, 4 for 2, 4, 6, 8 vertices by search |
| Theorem B | re-derived | 1107 graphs (every labelled graph with at most 5 vertices, and eight graphs with 6): whenever an orientation is isomorphic to no other, D_o(G) has no odd cycle |
| The more general form: c does not depend on D, it is a homomorphism, c = 0 gives a bipartite graph, c(turn) = m - 1 | re-derived | on the same graphs; c of the turn of P_m for m = 2 to 9, and D_o(P_m) bipartite for odd m <= 9 |

No error and no gap. Nothing was changed in PROOF.md or in the record.

The statement was compared with the authors' copy of W. Goddard, K. Kanakadandi, "Orientation distance graphs revisited" (13 pages, at goddard.people.clemson.edu; the journal's own file was not opened). Items 2 and 3 of its last section and Corollary 1.1 are as STATEMENT.md quotes them. The conjecture is printed for "n odd"; the
sentence before it is about the paths whose graph has clique number 3, which are the even ones, and by Corollary 1.1 the graph is bipartite for odd n. So the reading "even" in STATEMENT.md is right. The paper of Chartrand, Erwin, Raines and Zhang (2001) was not opened.

`verify.py` builds the graph from the definition (a path has one non-trivial automorphism, which reverses the string and changes every digit), checks that the recorded colouring is proper, and tries every colouring with one colour less on the recorded hard orientations. It uses integers and strings only.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/orientation_distance_paths_fable_check.py` | 605,167 cases, no failure | 185 s |
| `verify.py` on eight wrong records of mine: 5 colours for 6 vertices, eight of the nine hard orientations, one colour changed, 2 colours for 4 vertices, 3 colours for 6 vertices, a float, an entry missing, a colouring one digit short | all refused | |
| `verify.py` on an unchanged copy and on the first three entries alone | accepted, the second with its own shorter claim | |

The program imports nothing from the repository.

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. Not checked: the chromatic numbers for 10, 12 and 14 vertices by a search of my own (the proof covers them, and `verify.py` checks the recorded colourings and the nine orientations); the SAT run that RESULT.md mentions.

## Dead ends

- The converse of the general form of Theorem B (an automorphism with odd c gives an odd cycle, apart from K_2 and K_3) held on all graphs tested, but is not proved.
- Cycles: the same item of the source asks for the clique and chromatic numbers for odd cycles. The chromatic numbers from C_5 to C_15 are 3, 3, 4, 5, 5, 5 by a SAT solver; nothing is proved, and no file here holds them.
