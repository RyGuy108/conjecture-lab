# Result: Products of totally positive matrices with changed signs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, with whole numbers:** eight matrices of the orders 2 to 4, among them permutation matrices, a singular matrix and a Hadamard matrix, are written as products of three totally positive sign equivalent matrices. All minors of the factors are checked.
- **Written proof, waiting for a review by a different model** (PROOF.md): this is possible for every real square matrix, singular or not, and three is the least number for every order n >= 2. That two do not suffice is due to Hershkowitz and Pinkus (their Example 3.3, for n = 2). In the products A = (S P_1)(S P_2)(S P_3 E) only the last sign matrix E depends on A.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and a book by one of the authors of the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The eight products | `uv run python problems/totally_positive_sign_factors/verify.py` | under 1 s |
| The construction on 280 matrices of the orders 2 to 5 and of every rank, the facts used, and the case of two factors on random examples, with fractions | `uv run python problems/totally_positive_sign_factors/check_lemmas.py` | 11 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls | `uv run conjecture-lab check` | |

The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- Not studied: the number of factors of the form D Q D with one diagonal sign matrix D on both sides (totally positive sign similar matrices).
