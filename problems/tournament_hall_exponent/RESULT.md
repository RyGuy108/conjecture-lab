# Result: The largest Hall exponent of the line digraph of a strong tournament

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): the answer to the question of Brualdi and Kiernan is yes. For every n >= 3 the line digraph of T*_n has the largest Hall exponent among the line digraphs of the strong tournaments of order n.
- **Same standing** (Theorems 2 and 3): the exact value, which for n >= 13 is 1 plus the least j with floor((n-j)^2/4) <= j(j-1)/2 + 2; and for n >= 11 all powers of the matrix from this exponent on have a non-zero permanent.
- **By program, in CI:** the statement for n = 3, ..., 7 for all tournaments, and the values for T*_n with n up to 20: 1, 3, 4, 4, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 9, 9, 9, 10.

Every claim is at novelty level `none`: the usual review databases were not searched and a thesis on the subject was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Hall exponents from the definition | `uv run python problems/tournament_hall_exponent/verify.py` | 1 s |
| The steps of the proof, for all vertex sets in 90 strong tournaments with 8 to 10 vertices; the formulas for n up to 400 | `uv run python problems/tournament_hall_exponent/check_lemmas.py` | 3 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

Before the folder was made, 9.3 million strong tournaments with 8 to 13 vertices were tried against inequality (3) of PROOF.md with no failure (a program outside this folder). The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- Question 3 of the source, whether h* = h for the line digraphs of all tournaments, stays open. It held for all strong tournaments with up to 7 vertices and for 190,000 with 8 or 9.
- T*_n is not the only tournament with the largest exponent, so there is no short uniqueness statement.
