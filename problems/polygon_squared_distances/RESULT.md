# Result: Least sum of squared distances in a convex polygon of given perimeter

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): every convex n-gon of perimeter P has T_n >= (n^2-1)/(8n) P^2, and the constant is best possible for every n >= 3. For n = 3 only the equilateral triangle has equality. For n >= 4 no strictly convex polygon has equality; the polygons
  that come close are near the isosceles triangle with base (n-1)P/(2n), with the other n - 3 vertices near the midpoint of the base. This answers open problem 1 of the source.
- **Same standing** (Theorem 2, a short addition): for closed polygons that need not be convex, T_n >= P^2/4 for even n and T_n >= P^2/(4 cos^2(pi/(2n))) for odd n; and the sum of the distances is at least (n+1)P/4 for odd n. All are best possible. They sharpen Theorems 1 and 3 of arXiv:0912.3929.
- **By program, in CI:** for each n from 3 to 24 a strictly convex n-gon with integer corners whose T_n is within the factor 1 + 10^-7 of the bound.

Every claim is at novelty level `none`: a paper of 2012 whose title is close to the extremal example could not be read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| 22 polygons, in integers | `uv run python problems/polygon_squared_distances/verify.py` | under 1 s |
| The bound for triangles in exact arithmetic; the equations at a minimum against difference quotients; the case lists of section 4 on a grid; both theorems on random polygons | `uv run python problems/polygon_squared_distances/check_lemmas.py` | 1 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good, 18 bad | `uv run conjecture-lab check` | |

Before the folder was made, two other programs looked for the minimum by numerical descent: one agrees with the constant to 9 digits for n = 3 to 9, the other to 5 or more for n = 3 to 5 and stays above it for n = 6 to 8. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- Estimates by projections give constants of the form (const)/pi^2 and miss the best one; the earlier bounds are of this kind.
