# Result: Positive principal minors of order 2 in a product of two M-matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, with fractions:** for every n from 4 to 12 there are nonsingular M-matrices A and B of order n for which exactly n principal minors of order 2 of AB are positive and all others are negative. For n = 5 that is five; the authors of the source knew no example with fewer than eight.
- **Written proof, waiting for a review by a different model** (PROOF.md): for every n >= 3 at least n of these minors are positive (Theorem 1), and for every n >= 4 this number occurs (Theorem 2). So the least number is exactly n for n >= 3. The graph of the positive minors is connected and not a tree, and all its vertices of degree 1 have the same neighbour.

The question of the source about positive minors of order 3 stays open. Every claim is at novelty level `none`: the usual review databases were searched only in part, and two older papers were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The examples of the orders 4 to 12, with fractions | `uv run python problems/m_matrix_product_minors/verify.py` | under 1 s |
| The steps of the proof on 6,000 random products, and the formulas of section 3 for n up to 16 | `uv run python problems/m_matrix_product_minors/check_lemmas.py` | 5 s |
| Two wrong variants, both noticed | `... check_lemmas.py --self-test` | 5 s |
| Controls | `uv run conjecture-lab check` | |

An earlier run on 191,128 random products of the orders 4 to 7 with fractions found no exception to Theorem 1.

The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- Random products seldom come near the least number: the smallest numbers seen were 4, 7, 10 and 13 for n = 4, 5, 6 and 7. This may be why the source had no example below eight for n = 5.
- The same method says nothing yet about principal minors of order 3.
