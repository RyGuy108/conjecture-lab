# Result: Strong orientations with different degree pairs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Harminc's conjecture of 1999 is false, and not only for graphs with a bridge:** a 2-connected graph with 14 vertices and 33 edges satisfies the condition and has no strongly connected orientation in which all degree pairs are different. The proof is half a page of counting, and CI repeats it.
- **More connectivity does not help** (written proof, waiting for a review by a different model): for every even b there is a b-connected example. CI checks those for b = 2 (28 vertices) and b = 4 (104 vertices).

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Three graphs: degrees, connectivity, and the counting | `uv run python problems/strong_orientation_degree_pairs/verify.py` | under 1 s |
| The steps of the proof; the 14 vertices once more, over all sets of vertices | `uv run python problems/strong_orientation_degree_pairs/check_lemmas.py` | 22 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 4 good, 28 bad | `uv run conjecture-lab check` | |

Outside this folder a constraint solver found no orientation for the graphs with 14 and 28 vertices, and found one as soon as the condition on the cuts was left out. Also outside, the conjecture was confirmed for the 1,987 connected bridgeless graphs with at most 8 vertices that satisfy the condition. So the least bridgeless counterexample has between 9 and 14 vertices, if that search is right.

The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- Testing small graphs shows nothing: there is no counterexample without a bridge up to 8 vertices.
