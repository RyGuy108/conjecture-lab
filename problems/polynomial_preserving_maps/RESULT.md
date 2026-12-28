# Result: Maps that preserve a polynomial and are not linear

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Neither condition of Yurkov's Theorem 5.5 can be omitted.

- **By program, in CI, for all points:** over the field with 4 elements a cubic form in 6 variables, the determinant of symmetric 3 x 3 matrices, with rad P = 0 and dim L_P = 3 is preserved by a map that is not linear. Here only the condition dim L_P + dim rad P = n fails.
- **By program, in CI, for all points:** over the fields with 2, 3, 4 and 5 elements there are such examples in 2 or 3 variables where only the condition deg P < |F| fails.
- **Written proof, waiting for a review by a different model** (PROOF.md): examples of the first kind over every perfect field of characteristic p with more than 2p - 1 elements, and of the second kind over every finite field.

Every claim is at novelty level `none`: the usual review databases were not searched, and the journal version of the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 with numpy on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The five examples, for all x, y and c | `uv run python problems/polynomial_preserving_maps/verify.py` | 3 s |
| The identity (2) as an identity of polynomials for p = 2, 3, 5, and Theorem 1 at random points over the fields with 8, 9 and 25 elements | `uv run python problems/polynomial_preserving_maps/check_lemmas.py` | under 1 s |
| Two wrong variants, both noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

An earlier program, with other code, tested the examples over the fields with 4, 9 and 25 elements for 4,800 random pairs and those of the second kind also for 7 and 9 elements.

The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

None. For which polynomials the condition on dim L_P is needed was not studied.
