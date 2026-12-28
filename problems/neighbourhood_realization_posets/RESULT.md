# Result: Finite neighbourhood realizations of posets

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): every finite poset, seen as a digraph, has a finite neighbourhood realization. Digraphs of height 1 are posets, so the answer to Zelinka's problem of 1991 is yes. A poset with n points gets a realization with 4^n vertices.
- **One step further it fails:** a digraph of height 2 with 6 points and 9 arcs has no realization at all.
- **By program, in CI:** realizations of all 15 connected posets with at most 4 points, and the digraph with none. For 14 of the 15 a finite realization already follows from Zelinka's papers of 1986 to 1991 (STATEMENT.md).

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| 15 posets with their realizations, and the digraph without one | `uv run python problems/neighbourhood_realization_posets/verify.py` | under 1 s |
| The steps of both proofs on small cases | `uv run python problems/neighbourhood_realization_posets/check_lemmas.py` | 2 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 26 bad | `uv run conjecture-lab check` | |

The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

None worth recording.

## Open

Which acyclic digraphs of height 2 have a realization is open here. The test in verify.py excludes none with fewer than 6 points.
