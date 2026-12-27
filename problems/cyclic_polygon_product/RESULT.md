# Result: Area of a cyclic polygon against the product of s - a_i

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof with a small computation in CI, waiting for a review by a different model** (PROOF.md, Theorem): for n >= 5 and every convex n-gon inscribed in a circle, A <= (n/(n-2))^2/(n tan(pi/n)) * (product of (s - a_i))^(2/n), with equality only for the regular n-gon.
- **By program, in CI:** six inequalities in one variable on six intervals (Lemma 9), proved with fractions and outward rounding. Their least values are between 0.038 and 0.105.

With (16) and (18) of the source this answers the first half of its Question 3.5, inequality (21), with yes. The second half, inequality (22), is not treated.

Every claim is at novelty level `none`. Two papers of X.-M. Zhang (1997 and 1998) that may contain a proof have not been read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Lemma 9 | `uv run python problems/cyclic_polygon_product/verify.py` | 1 s |
| The lemmas from the definitions: identities, derivatives from the side lengths alone, 3,000 merges, about 17,000 random polygons for section 5, 20,000 for the Theorem | `uv run python problems/cyclic_polygon_product/check_lemmas.py` | 4 s |
| Four wrong variants of the lemmas, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Random polygons with n = 5 to 12 | `uv run python problems/cyclic_polygon_product/search.py` | 5 s |
| Controls: 2 good, 17 bad, among them for each case a margin just above the least value | `uv run conjecture-lab check` | |

Before the folder was made, a direct numerical minimisation for n = 5 to 12 found the regular polygon and the ratio 1. The proof was written and re-derived by account A, on one model.

## Review

None yet by a different model.

## Dead ends

- In a first version the step for large q (section 4) rested on an inequality in two variables checked on a grid. The bound sin(m)/m >= (1 + cos m)/2 made it a hand proof.
- Bounding each angle's part by a line through 0 (Lemma 8(i)) is not enough for n = 5 with q near pi/4 and for n = 6 with q near pi/5, where the other angles are nearly equal. Jensen's inequality closes these cases.
