# Result: Colouring the orientation distance graphs of paths

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem A): the orientation distance graph of the path with 2k vertices has chromatic number 1 for k = 1, 3 for k = 2 and 4 for every k >= 3. So the conjecture of the source, that it is always 3 for even n (printed "odd", see STATEMENT.md), is false, first for the path with 6 vertices.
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

None yet by a different model.

## Dead ends

- The converse of the general form of Theorem B (an automorphism with odd c gives an odd cycle, apart from K_2 and K_3) held on all graphs tested, but is not proved.
- Cycles: the same item of the source asks for the clique and chromatic numbers for odd cycles. The chromatic numbers from C_5 to C_15 are 3, 3, 4, 5, 5, 5 by a SAT solver; nothing is proved, and no file here holds them.
