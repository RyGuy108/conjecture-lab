# Result: Neighbourhoods in line graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem A): the answer to Problem 1 is yes. For every n >= 7 there are connected graphs G and H with n vertices and the same neighbourhoods, where G is a line graph and H is not. There are none with at most 6 vertices, and one pair with 7.
- **Same standing** (Theorem B): the answer to Problem 2 is n >= 7. For these n there is a connected line graph with pairwise nonisomorphic neighbourhoods.
- **Same standing** (Theorem C): condition (C2) of Theorem 5 of the source cannot be weakened. For every graph in his set f there is a pair as in Problem 1 in which it is the only member of f that occurs. The graphs can be connected except for P_4, where G is never connected.
- **By program, in CI:** the statements for at most 7 vertices, by going through all graphs, and the 18 graphs that start the induction for Theorem B.

Every claim is at novelty level `none`: some older papers and three databases were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| All graphs with at most 7 vertices, and the 18 graphs | `uv run python problems/line_graph_neighbourhoods/verify.py` | 2 s |
| Every lemma and construction on small cases, from the definitions (list in PROOF.md, section 5) | `uv run python problems/line_graph_neighbourhoods/check_lemmas.py` | 6 s |
| Eight wrong variants, all noticed | `... check_lemmas.py --self-test` | 3 s |
| Controls: 2 good, 21 bad | `uv run conjecture-lab check` | |

verify.py and search.py share no code. The first makes its own list of graphs, shows by counting that none is missing, and tests line graphs from the definition; the second uses the list of graphs and the line graph algorithm of networkx. Before the folder was made, two other programs had gone through all graphs with at most 10 vertices in which every neighbourhood is some K_r ∪_t K_s, with the same result for at most 7 vertices, and the construction for Theorem B had been checked for n up to 3000 by degrees and triangles.

The proof was written by account A and read again line by line on the same model while it was put into this form, Theorem C with special care. That reading changed three things: Lemma 3 is now stated for k >= 2, since its proof does not hold for k = 1, where more degrees are equal (that case is not used), Theorem C (d) does not need Theorem 5 of the source, and the exceptional isomorphism in Lemma 1 plays no part.

## Review

None yet by a different model.

## Dead ends

- No proof without a program was looked for in the cases with at most 7 vertices.
