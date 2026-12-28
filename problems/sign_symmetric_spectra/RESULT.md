# Result: Eigenvalues of sign symmetric P-matrices and Q-matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, with fractions:** three sign symmetric P-matrices of order 4 have eigenvalues with an argument larger than pi/6; for the best one Im/Re is above 0.635, against 0.577 for pi/6.
- **Written proof, waiting for a review by a different model** (PROOF.md): for order 3 the eigenvalues other than 0 of sign symmetric P-matrices, and also of sign symmetric Q-matrices, are exactly the numbers with |arg λ| < pi/6 (Theorem 1). So the two doubts in the source have the answer no. The bound (5.4) of the source is strict for every n >= 2 (Theorem 3). From order 4 on every λ ≠ 0 with |arg λ| < 0.18013955 pi occurs, where the constant is given by a cubic equation (Theorem 4).

Problem 5.3 stays open for n >= 4: for n = 4 the bound known from above is 3 pi/8. Every claim is at novelty level `none`: the usual review databases were searched only in part (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The three matrices of order 4 | `uv run python problems/sign_symmetric_spectra/verify.py` | under 1 s |
| The lemma with whole numbers on 3,250 matrices, Theorems 1 and 2 on 12,000 matrices, Theorem 3 on examples, the minors, the characteristic polynomial and the two identities of Theorem 4 with fractions | `uv run python problems/sign_symmetric_spectra/check_lemmas.py` | 1 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls | `uv run conjecture-lab check` | |

The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- For n = 4 no larger argument than that of Theorem 4 was found: a search with floating-point numbers over about 950 patterns of signs and zeros ended at 0.16667 pi or 0.18014 pi each time (not in the repository). So the sector of Theorem 4 may be the whole region for n = 4, but there is no proof. The lemma alone allows about 0.225 pi (on a grid, not proved).
- For n = 5 the same search found nothing beyond n = 4.
