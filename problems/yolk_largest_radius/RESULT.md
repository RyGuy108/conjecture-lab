# Result: How large can the yolk of a spatial election be?

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Voters in a closed ball of radius 1 in R^m, largest yolk radius r_max(m, n):

| | m = 2 | m = 3, 4 | m >= 5 |
| --- | --- | --- | --- |
| even n | 1 | 1 | 1 |
| n = 3, 5 | 1/2 | 1/2 | 1/2 |
| odd n >= 7 | 1/2 | 1/2 | **open**, between 1/2 and sqrt((n - 1)/(3n - 1)) < 0.578 |

- The bound 1/2 in the plane for odd n is Theorem 1 of Feld, Grofman and Miller (1988).
- **Written proofs, waiting for a review by a different model** (PROOF.md): the other entries (Theorems 1, 2 and 4), and a description of all configurations with the largest value for even n and, for odd n, in dimension 2 and 3 (Theorems 1 and 3). By this description the remark of 1988, that in the plane the largest value needs all voters at three places, is right for three voters and not for five or more.
- **Hyperbolic form** (Theorem 5, same proof): for an odd number of points of hyperbolic space some ball of radius artanh(1/sqrt(3)) = 0.658... meets all median hyperplanes, and in dimension at most 4 the radius (1/2) ln 3 of the inscribed circle of an ideal triangle is enough. That number is best possible.
- **By program, in CI:** eight configurations with radius exactly 1/2, among them five voters at four places in a plane.

Every claim is at novelty level `none` (STATEMENT.md lists what was not read).

**Change on 2026-12-28.** The draft of this folder from 2026-12-27 had the bound 1/2 for m <= 3 (Theorem 2) and for n = 3, 5 (Theorem 4) by two different proofs, and the bound sqrt((m - 1)/(2m)) for every m (Theorem 5). Theorem 2 now has one proof for m <= 4 and for n <= 5. Theorem 4 is now the bound sqrt((n - 1)/(3n - 1)), which is better for every m >= 3, and Theorem 5 is the hyperbolic form. Theorems 1 and 3 and Lemma 0 are as before; the other lemmas are different ones.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27 and 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| Eight configurations, radius from the definition, exact | `uv run python problems/yolk_largest_radius/verify.py` | under 1 s |
| Writing that record | `uv run python problems/yolk_largest_radius/search.py` | under 1 s |
| The steps of the proof on examples, mostly in floating point | `uv run python problems/yolk_largest_radius/check_lemmas.py` | 11 s |
| Twelve wrong variants, all noticed | `... check_lemmas.py --self-test` | 3 s |
| Controls: 5 good, 27 bad | `uv run conjecture-lab check` | |

Before the folder was made, a separate program moved random voters uphill, with the radius computed from the definition. The largest values were 0.49999 (three voters in the plane), 0.498 (five in space) and 0.497 (five in dimension 4), and never above 1/2. Another program computed the radius for 45 configurations of 5 and 7 voters in dimension 4; the largest value was 0.496. The proof was written by account A and read again line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- **Dimension 5 and more, odd n >= 7.** The proof needs three groups of majorities with common voters (Lemma 4 of PROOF.md). For six majorities a program found families, given by weights on the sets of majorities, that have no such division. A numerical maximisation over these families, and over random families of 5 to 8 majorities with 5, 7 and 9 voters, never went above 1/2. These programs are not in this folder and prove nothing. PROOF.md, section 9, has a finite statement that would be enough.
- **The way over Helly's theorem.** In dimension 3 a point close to any four majorities can be written down with one voter who belongs to three of them. From five majorities on there need not be a voter who belongs to all but one, and the point had to be found case by case. The proof through the hyperbolic centre replaced this.
- Using only that any two majorities have a common voter cannot give 1/2 in space (the octahedron in PROOF.md, section 5). With this alone one gets sqrt((m - 1)/(2m)), which the octahedron attains for m = 3.
