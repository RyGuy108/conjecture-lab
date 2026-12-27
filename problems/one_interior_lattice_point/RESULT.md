# Result: Width, inradius, circumradius and diameter of convex sets with one interior lattice point

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **The conjecture is false, checked in CI with integers.** The equilateral triangle in result.json has exactly one interior lattice point, w - 2r > 0.79805 and 2R - d > 0.42767; the conjectured maxima are 0.7933... and 0.4251.... It is a slightly smaller copy of the triangle E* of altitude sqrt(4 + sqrt3) = 2.39417... with the lattice points (-1, 0), (-1, -1), (0, 1) on its
  sides (PROOF.md, Theorem 1; result.json has an image of E* under a symmetry of the lattice).
- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 2): for every compact convex set with exactly one interior lattice point w - 2r <= sqrt(4 + sqrt3)/3 = 0.79805... and 2R - d <= (2/3)(2 - sqrt3) sqrt(4 + sqrt3) = 0.42767.... Equality holds, in either, only for E* and its images under the symmetries of Z^2.
- The proof uses w <= 1 + sqrt2 for these sets, a theorem of P. R. Scott (1985), as quoted in the source, and a case check over the positions of an equilateral triangle (Lemma 3), done in CI with integers.

Every claim is at novelty level `none`: a paper that cites the source could not be read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The triangle and the case check, in integers (24,096 boxes) | `uv run python problems/one_interior_lattice_point/verify.py` | 2 s |
| The steps of the proof on random examples, and Theorem 2 on random triangles and polygons | `uv run python problems/one_interior_lattice_point/check_lemmas.py` | 2 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 3 good, 28 bad | `uv run conjecture-lab check` | |

Before the folder was made, a general numerical search (a disc and three points, with lines that cut off the other lattice points; 2,300 runs) reached the same two maxima, with next local maxima 0.7600 and 0.4073; and two other programs did the case check, one in floating point and one with intervals, with the same outcome. The proof was written by account A and read twice line by line on the
same model.

## Review

None yet by a different model.

## Dead ends

- With only w <= 1 + sqrt2 the general inequalities give 0.8047 and 0.4312, which are not reached: the isosceles triangle of width 1 + sqrt2 is far from equilateral, and w - 2r is smaller there (0.75).
