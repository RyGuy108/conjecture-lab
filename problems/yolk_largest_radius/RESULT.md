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
- **Written proofs, reviewed for correctness by account D on another model** (PROOF.md; Review below): the other entries (Theorems 1, 2 and 4), and a description of all configurations with the largest value for even n and, for odd n, in dimension 2 and 3 (Theorems 1 and 3). By this description the remark of 1988, that in the plane the largest value needs all voters at three places, is right for three voters and not for five or more.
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

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`. The author is account A on another model. Two helpers on `claude-fable-5-2` were started for this folder and both ended with a connection error before they wrote a report, so nothing of theirs is used as a finding; the verdict rests on the reviewer's own reading and programs. The copies of the two sources that one of them had downloaded were read by the reviewer in the passages named below. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 5f9c0f27ce535e3badcd46cfecbe902d61c85a17, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** Sections 0 to 8 and the remark of section 9 were derived again by hand, each step before its printed reason was read, and the places named for attack were then tested by a program of the reviewer. No error and no gap was found. Theorem 5 rests, as the record says, on the description of Klein's model in a book that neither the author nor the reviewer opened (point 6).

Compared with the sources. Tovey, author's version of July 2009: the two questions of section 6 (p. 17) are quoted word for word in STATEMENT.md; the definition of a median hyperplane and of the yolk (p. 4, closed sides with at least n/2 voters, n odd or even, repetitions allowed) is the one of section 0; the example with mass 1/3 at the corners of an equilateral triangle is in his section 4. Feld, Grofman and Miller (1988): Theorem 1 as quoted (p. 40), its form "in two dimensions" in the appendix with the proof from the two radii of a triangle, and the sentence of pp. 42-43 on "just three ideal points" or three locations, word for word. The journal version of Tovey's paper was not opened.

| Statement | By hand | By program (`yolk_largest_radius_fable_own.py`; parts 1 to 3 in whole numbers and fractions, parts 4 to 8 in floating point, which is evidence only) |
| --- | --- | --- |
| Lemma 0 and the remark on subspaces | derived again: for odd n the only median hyperplane orthogonal to u is x.u = M(u), and the two maxima agree | used in parts 5 to 7 (the radius from the hulls and from weighted directions) |
| Theorem 1 (even n) | derived again, with the interval [-M(-u), M(u)] of median hyperplanes and the set V | not tested |
| Lemma 1, formula (1), hulls | derived again | part 4: 3,000 random places, dimension 2 to 6 |
| Lemma 2 | derived again by completing the square; the set is an ellipsoid with half-axes t(1 - q^2)/(1 - q^2 t^2) and t sqrt((1 - q^2)/(1 - q^2 t^2)), both at most t | part 4: largest distance divided by the radius 0.999999973 |
| Lemma 3: c and t exist, the least value is reached inside the ball, (2) to (4), r(X) <= t | derived again: F(c) >= (1 - s)/sqrt(1 - abs(c)^2), the derivative of delta(sv, p_S) at s = 0, Carathéodory | part 5: at a random c the ball of Lemma 2 meets every hull; part 6: a c with t(c) below the bound is found by a search for random voters and for voters near the extremal configurations, m = 2 to 6, n = 3, 5, 7 |
| (5), (6), Theorem 4, the octahedron | derived again | part 6 for m = 5, 6 |
| Lemma 4, with the least value h(a, b) and the bracket of (7) | derived again, both orders of b and c and the cases with an empty group | part 1: 4,000 rational triples, exact |
| Theorem 2: the count (V), K <= 4, K = 5 with the graph H and the groups X = {d', e'}, Y = {b', c'}, Z = {a'} | derived again; K = 2 cannot occur for any t > 0 | part 2: all 763 graphs on five vertices with the two properties have the three edges; part 3: a division with (a) to (d) exists for every family of at most five majorities with no common voter, for n = 3 and 5 in full and for a sample with n = 7 |
| Theorem 3, "if" and "only if" (caps, k = 2 and k = 3), (8) to (10) | derived again line by line, with the equality cases | part 7: examples in space with k = 2 and k = 3 have radius 1/2; the "only if" part in space is not tested by any program |
| Corollary for the plane, the count v >= (n + 3)/2, and the comparison with 1988 | derived again; the examples for n = 5 (four places) and for odd n >= 7 were checked by hand | part 7: five voters at four places, and n = 7, 9, 11 with one voter anywhere in the disc, have radius 1/2 from below (weighted directions) and from above (centre 0); with the fifth voter inside the triangle the radius is at most 0.4333 |
| Theorem 5 | derived again from Lemma 1 to Lemma 3, given the model | part 8: 20,000 places |
| Remark of section 9 | derived again | not tested |

`verify.py` was read line by line. Its three checks prove what it prints: the voters are in the ball; every majority of (n + 1)/2 voters has a point within half the radius of the centre (the squared distance of 0 from a hull is computed exactly from points, segments, triangles and tetrahedra); and the weighted directions give the lower bound through the medians. It accepts result.json and refused 21 wrong records of the reviewer: a voter pulled inwards, the ball with N = 33 and N = 31, weights that do not balance, weights in another order, two opposite directions, the fifth voter at the centre or moved off the cap, one multiplicity changed, four and eleven voters, a string, a float, a vector of two coordinates, coordinates above 10^6, zero directions, a good entry followed by a bad one, a truncated file, a fractional weight, and five voters at the corners of two triangles. `check_lemmas.py` and its `--self-test`, and the tests of the folder, pass.

1. **Comparison with 1988.** The corollary contradicts the quoted sentence of Feld, Grofman and Miller for every odd n >= 5, and the reviewer confirms this: for n = 5 with voters at A, B, C, C and a fifth voter in the closed segment beyond AB, the three segments hold 3 voters each, the unit disc contains all voters, and the radius is exactly 1/2 (second and third entry of result.json, accepted by `verify.py`; the reviewer's program gives the same). The record says this in measured words, and it should stay so: the sentence of 1988 is a remark without proof there.
2. **The search in part 6 of the reviewer's program proves nothing when it fails.** One early run stopped at t = 0.500308 for m = 3, n = 5; a descent along the shortest vector in the hull of the gradients then gave t = 0.49949 for the same voters. This was a fault of the search, not of Theorem 2, and the program now ends every run with that descent.
3. **Wording, section 4, first sentence.** "In this section and the next two all voters lie in int B" also covers section 6, where the proof that 1/2 is best possible puts voters on the sphere. That paragraph does not use Lemma 3, so nothing depends on it.
4. **Wording, Lemma 4.** The case of an empty group is complete: with Y empty, (d) gives the voter for the length of W_X and (c) gives the one strict inequality. The proof says this briefly ("we give it any p"); nothing is missing.
5. **Not tested by a program of anyone:** the "only if" part of Theorem 3 in space and the equality case of Theorem 1. Both were derived again by hand only.
6. **Not opened:** J. G. Ratcliffe, Foundations of Hyperbolic Manifolds (section 6.1), on which Theorem 5 rests for the model; arXiv:2612.28949v1, through which it is cited; the journal version of Tovey's paper; Bailey (2023); Koehler (1990); Hu and Bailey (arXiv:2410.10788). Sections 1 to 7 use none of them.

Programs of the reviewer: `docs/review-d/yolk_largest_radius_fable_own.py` (76,618 checks, exit code 0, about 20 minutes; it imports nothing from `problems/`).

## Dead ends

- **Dimension 5 and more, odd n >= 7.** The proof needs three groups of majorities with common voters (Lemma 4 of PROOF.md). For six majorities a program found families, given by weights on the sets of majorities, that have no such division. A numerical maximisation over these families, and over random families of 5 to 8 majorities with 5, 7 and 9 voters, never went above 1/2. These programs are not in this folder and prove nothing. PROOF.md, section 9, has a finite statement that would be enough.
- **The way over Helly's theorem.** In dimension 3 a point close to any four majorities can be written down with one voter who belongs to three of them. From five majorities on there need not be a voter who belongs to all but one, and the point had to be found case by case. The proof through the hyperbolic centre replaced this.
- Using only that any two majorities have a common voter cannot give 1/2 in space (the octahedron in PROOF.md, section 5). With this alone one gets sqrt((m - 1)/(2m)), which the octahedron attains for m = 3.
