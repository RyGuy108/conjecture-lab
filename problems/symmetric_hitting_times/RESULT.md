# Result: Graphs with symmetric hitting times that are not regular

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, from the definition of the hitting times:** a graph with 24 vertices of degrees 7 and 8 has symmetric hitting times. So a reversible graph need not be regular, and the answer to Problem 2.1 of the source is no. The same check covers a graph with 112 vertices of degrees 31 and 32 and diameter two, one with 72 vertices, and a graph with 20 vertices that is
  regular but not walk-regular.
- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 3): an infinite family of such graphs; the two degrees can differ by any given positive integer. Theorem 1 gives a condition with one equation for each vertex, and Theorem 2 a general construction.

Every claim is at novelty level `none`: a thesis on this subject was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The hitting times of the four graphs, with whole numbers | `uv run python problems/symmetric_hitting_times/verify.py` | under 1 s |
| The steps of the proofs on small graphs; no graph with at most 7 vertices that is reversible and not regular | `uv run python problems/symmetric_hitting_times/check_lemmas.py` | 3 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

Once, not in CI and with floating-point numbers: no connected graph with at most 11 vertices is reversible and not regular (1,006,700,565 graphs with 11 vertices from geng; the condition of Theorem 1 was always missed by more than 0.06). So the least order is between 12 and 24. The programs are not in this folder. The proof was written by account A and read once more line by line on
the same model.

## Review

None yet by a different model.

## Dead ends

- The least order of a reversible graph that is not regular is not known. Among the graphs with 12 to 23 vertices only some with a cyclic automorphism were searched, and none was found.
- Joins of two regular graphs gave no example of diameter two in the cases tried.
