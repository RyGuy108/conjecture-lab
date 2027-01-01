# Result: At how many points does a matrix from l_2^n to l_p^n attain its norm?

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): for every real p > 2 and every invertible real matrix the number of these points is finite. There is a bound that depends on n only, the same for all p > 1 other than 2. For even p the number is less than (p-1)^n.
- **By program, in CI, with fractions:** for five 2 x 2 matrices and p = 4, 6 and 8 the exact numbers are 2 or 4. This is a small test and does not support the proof.

The proof for p that is not even uses three deep theorems: Ax's theorem on exponentials of power series, the o-minimality of the real numbers with the exponential function, and the structure of tropical varieties.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and the source was read only in its abstract (STATEMENT.md).

## How it was checked

Python 3.13 with numpy on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The numbers of points for five matrices | `uv run python problems/norm_attaining_points/verify.py` | under 1 s |
| Equation (1) at maxima for seven values of p and n = 2, 3, 4; the maxima of symmetric matrices are isolated | `uv run python problems/norm_attaining_points/check_lemmas.py` | 1 s |
| Two wrong variants, both noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

The proof was written by account A and read three times line by line on the same model. The places to attack first are inequality (3), where Ax's theorem is used, and (4) and (5) on the tropical variety. Sections 1, 2 and 5 are elementary.

## Review

None yet by a different model.

## Dead ends

- No explicit bound N(n) comes out of the proof.
- The largest number of points for given n was not studied. The most seen is 2n, for the identity matrix and matrices near to it.
