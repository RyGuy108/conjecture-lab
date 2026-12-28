# Result: Which solution points of a spatial election are unique?

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

| | plane, odd number of voters | dimension 3 and more |
| --- | --- | --- |
| finagle point | always one (Theorem 1) | can be two or more, for nine voters (Theorem 3) |
| strong point | always one (Owen and Shapley 1989, as quoted in the thesis; also Theorem 2) | always one (Theorem 2) |
| eps\*-core | **open** | can have two or more points, same nine voters (Theorem 3) |

- **Written proofs, waiting for a review by a different model** (PROOF.md): Theorems 1 and 2 hold for every proper simple game without a core point, so also for weighted votes and for an even number of voters. In the plane the finagle radius has no local minimum besides the least value.
- **By program, in CI:** the finite part of Theorem 3. For the nine voters both radii are at least 93/20 on the whole plane x_3 = 0 and below 93/20 at (0, 0, 4). The passage from there to two solution points is two lines by symmetry (PROOF.md, section 4).

Every claim is at novelty level `none`: several papers on these points were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The nine voters: three balls, and 1240 cubes with 652 witness points | `uv run python problems/election_solution_points/verify.py` | under 1 s |
| Writing that record | `uv run python problems/election_solution_points/search.py` | 1 s |
| The steps of the proof on examples, in floating point | `uv run python problems/election_solution_points/check_lemmas.py` | 30 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 4 good, 32 bad | `uv run conjecture-lab check` | |

Before the folder was made, the largest inscribed ball was computed for the nine voters by a separate branch-and-bound program (4.758 at 0, and least values about 4.391 near (-0.08, 0, ±5.5), in floating point), and for 245 random configurations in the plane with 5, 7 or 9 voters every descent on the finagle radius ended at one point. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- **The eps\*-core in the plane.** 341 random and 479 weighted or clustered configurations with 3 to 9 voters, with descents from 10 starts each, always ended at one point. A search that tried to make a second local minimum deeper, step by step, for 5 and for 7 voters, found only grid effects. This is numerical evidence and proves nothing. The proof of Theorem 1 fails, because the directions from x to two critical coalitions can be opposite to each other.
- The example of Tovey (2010) with three local minima of the epsilon radius in the plane could not be reproduced with the coordinates printed in the author's copy (STATEMENT.md).
- The first proof attempt for Lemma 1 used that y beats z exactly if x + y - z beats x. This is false for single points; it is true for whole balls.
- A triangular prism with one voter in its centre does not give two finagle points: there the radius grows on both sides of the plane of symmetry.
- It is not known here whether fewer than nine voters are enough in space.
