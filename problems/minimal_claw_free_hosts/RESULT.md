# Result: Claw-free graphs inside minimal claw-free graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **The answer is no, by program and by a written proof:** a claw-free graph with 9 vertices and 20 edges is not an induced subgraph of any minimal claw-free graph, finite or infinite. This answers a question of Dankelmann, Swart, van den Berg, Goddard and Plummer (2008).
- **Nine is the least order:** every claw-free graph with at most 8 vertices is an induced subgraph of a minimal claw-free graph. This rests on Theorems B and C and on a list of 60 graphs that verify.py makes itself.
- **Written proof:** the answer is yes for all line graphs and for all graphs without three independent vertices.

The written proofs (PROOF.md) wait for a review by a different model. Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The graph with 9 vertices, the list of 60 graphs and their hosts | `uv run python problems/minimal_claw_free_hosts/verify.py` | 2 s |
| The steps of the proofs on small cases | `uv run python problems/minimal_claw_free_hosts/check_lemmas.py` | 1 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 29 bad | `uv run conjecture-lab check` | |

The proofs were written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

None worth recording.
