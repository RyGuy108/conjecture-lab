# Result: Sets of distances that come back after two steps

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): an R(n)-fixed point contains no even number. This is the conjecture on p. 29 of Havel and Zelinka (2001).
- **By program, in CI:** all R(n)-fixed points for n <= 16; there are 170 for n = 15 and 96 for n = 16.

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| All fixed points for n <= 16 | `uv run python problems/two_periodic_distance_sets/verify.py` | under 1 s |
| The steps of the proof on small cases | `uv run python problems/two_periodic_distance_sets/check_lemmas.py` | under 1 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 20 bad | `uv run conjecture-lab check` | |

Outside this folder all fixed points for n <= 24 were listed, and a SAT solver found no counterexample to the Proposition for n <= 34. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

None worth recording.
