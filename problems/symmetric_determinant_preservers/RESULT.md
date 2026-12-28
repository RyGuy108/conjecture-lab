# Result: Maps on symmetric matrices that keep det(A + tB)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, for all pairs of matrices:** over the field with 4 elements there is such a map on the symmetric 3 x 3 matrices that is not additive. So the theorem of Cao and Tang does not extend to characteristic 2 as it stands.
- **By program, in CI, without assuming linear maps:** for 2 x 2 matrices over 2, 3 and 4 elements and 3 x 3 matrices over 3 elements all these maps are counted, and all are of the known form.
- **Written proof, waiting for a review by a different model** (PROOF.md): in characteristic 2 with |F| >= n the theorem holds exactly if n is even or F is not perfect; for odd n and perfect F there is one more family, written out in Theorem 2.
- **Not first:** for |F| = 3 and n = 2 or 3 the maps were found by Y. Yang in 2005 (J. Shenyang Univ. Technol. 27, 593-595; seen 2026-12-28, abstract only). Theorem 1 is a second proof of that case.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and the book by the authors of the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 with numpy on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The counts and the example | `uv run python problems/symmetric_determinant_preservers/verify.py` | 15 s |
| The formulas (5) and (6) and the second family at random matrices over 4, 8 and 16 elements | `uv run python problems/symmetric_determinant_preservers/check_lemmas.py` | under 1 s |
| Two wrong variants, both noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

An earlier program, with other code, also counted 504 maps for 8 elements and n = 2, and 181,440 for 4 elements and n = 3, as Theorem 2 predicts.

The proof was written by account A and read twice line by line on the same model. The places to attack first are steps 2 and 3 of section 5.

## Review

None yet by a different model.

## Dead ends

- For |F| < n and even n in characteristic 2 nothing is shown. For 2 elements and n = 3 there are 40,320 maps, far more than those of the two families; for 2 elements and n = 4 the program found only the 20,160 known ones.
