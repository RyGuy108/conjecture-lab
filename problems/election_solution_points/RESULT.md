# Result: Which solution points of a spatial election are unique?

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

| | plane | dimension 3 and more |
| --- | --- | --- |
| finagle point | always one, for an odd number of voters or if there is no core point (Theorem 1) | can be two or more, for nine voters (Theorem 3) |
| strong point | always one, under the same conditions (Owen and Shapley 1989 for majority rule, as quoted in the thesis; also Theorem 2) | always one, under the same conditions (Theorem 2) |
| eps\*-core | always one point, under the same conditions (Theorem 1) | can have two or more points, same nine voters (Theorem 3) |

- **Written proofs, waiting for a review by a different model** (PROOF.md): Theorems 1, 2 and 4 hold for every proper simple game, so also for weighted votes and for an even number of voters. In the plane the finagle radius and the epsilon radius have no local minimum besides the least value, and the places where one of them is at most c form a connected set without holes (Theorem 4). So every epsilon-core in the plane is connected.
- **By program, in CI:** the finite part of Theorem 3. For the nine voters both radii are at least 93/20 on the whole plane x_3 = 0 and below 93/20 at (0, 0, 4). The passage from there to two solution points is two lines by symmetry (PROOF.md, section 4).
- **By program, in CI:** bounds for the five voters of an example that was printed with three local minima of the epsilon radius in the plane (Tovey 2010, author's copy, section 5). The printed values are too small, and by Theorem 1 there is one local minimum. The other point of the example, that the epsilon radius is not convex, is right and is checked for the same voters (PROOF.md, section 5).

Every claim is at novelty level `none`: several papers on these points were not read (STATEMENT.md).

**Change on 2026-12-28.** The first version of this folder (2026-12-27) left the eps\*-core in the plane open and said that the proof of Theorem 1 does not carry over to it. It does carry over. Theorem 1 now covers both radii and also says what happens if there are core points; Theorems 4 and 5, section 5 of PROOF.md and verify_plane.py were added. Theorems 2 and 3 are as before. Lemma 2 is a different statement now (the epsilon radius as the radius of a disc), Lemmas 3 and 4 are stated for both radii, and the old section 5 is section 6.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27 and 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The nine voters: three balls, and 1240 cubes with 652 witness points | `uv run python problems/election_solution_points/verify.py` | under 1 s |
| The five voters in the plane | `uv run python problems/election_solution_points/verify_plane.py` | under 1 s |
| Writing both records | `uv run python problems/election_solution_points/search.py` | 1 s |
| The steps of the proof on examples, in floating point | `uv run python problems/election_solution_points/check_lemmas.py` | 40 s |
| Twelve wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 4 good and 32 bad, and 5 good and 27 bad for the five voters | `uv run conjecture-lab check` | |

Before the folder was made, the largest inscribed ball was computed for the nine voters by a separate branch-and-bound program (4.758 at 0, and least values about 4.391 near (-0.08, 0, ±5.5), in floating point), and for 245 random configurations in the plane with 5, 7 or 9 voters every descent on the finagle radius ended at one point. For the epsilon radius, 748 random simple games in the plane with 4 to 6 voters had one local minimum each on a grid, by a program that is not in this folder. The proof was written by account A and read again line by line on the same model, the part on the epsilon radius three times.

## Review

None yet by a different model.

## Dead ends

- **The eps\*-core in the plane, first attempt.** 341 random and 479 weighted or clustered configurations with 3 to 9 voters, with descents from 10 starts each, always ended at one point. The proof for the finagle radius was then thought to fail, because the directions from x to two critical coalitions could be opposite to each other. That was a mistake: two winning coalitions have a common voter, and so these directions are never opposite (PROOF.md, (A) and Step 2 of Lemma 4).
- **Reading the example of Tovey (2010).** The first version of this folder supposed that the coordinates are misprinted. Changing one coordinate in steps of 1/2, or two to whole numbers from 0 to 15, does not give the printed values. The coordinates also stand in the program on the author's page. Leaving out the last two steps of the test for three discs gives them (PROOF.md, section 5).
- The first proof attempt for Lemma 1 used that y beats z exactly if x + y - z beats x. This is false for single points; it is true for whole balls.
- A triangular prism with one voter in its centre does not give two finagle points: there the radius grows on both sides of the plane of symmetry.
- It is not known here whether fewer than nine voters are enough in space.
