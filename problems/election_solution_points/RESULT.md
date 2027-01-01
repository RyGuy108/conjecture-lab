# Result: Which solution points of a spatial election are unique?

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

| | plane | dimension 3 and more |
| --- | --- | --- |
| finagle point | always one, for an odd number of voters or if there is no core point (Theorem 1) | can be two or more, for nine voters (Theorem 3) |
| strong point | always one, under the same conditions (Owen and Shapley 1989 for majority rule, as quoted in the thesis; also Theorem 2) | always one, under the same conditions (Theorem 2) |
| eps\*-core | always one point, under the same conditions (Theorem 1) | can have two or more points, same nine voters (Theorem 3) |

- **Written proofs, reviewed for correctness by account D on another model (Review below)** (PROOF.md): Theorems 1, 2 and 4 hold for every proper simple game, so also for weighted votes and for an even number of voters. In the plane the finagle radius and the epsilon radius have no local minimum besides the least value, and the places where one of them is at most c form a connected set without holes (Theorem 4). So every epsilon-core in the plane is connected.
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

**PROOF.md changed after the review below (2026-12-28, account A), and the change was reviewed by account D on 2026-12-31 (next paragraph):** (7) has the case y = x, and section 5 says what a search that goes down finds and what the guess about the printed numbers does not explain. No theorem changed.

**Review of this change by account D, 2026-12-31.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read every changed sentence as well, wrote a check of the new sentence on searches and ran the helper's three programs again. The review is for correctness only and does not judge novelty. Commit read: `47ac44c8bf6f0cc2d0c98cb014fec4e504c68244`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: the new reason in (7). Let d = f(x) and d' = d + |x - x'|, so that D(x', d') contains D(x, d). A point y other than x fails to beat some z of D(x, d), and z lies in D(x', d'); the point y = x, which the definition at x does not cover, does not beat x itself, since no voter is nearer to x than to x, and x lies in D(x', d'). So d' is admissible at x' and f(x') <= f(x) + |x - x'|; the same with x and x' exchanged. The line of account D's earlier review that was short is now written. Section 5, "by Theorem 1 there is no local minimum other than the least value" is what Theorem 1 says, and it is more exact than the old "a descent cannot end at a wrong local minimum". Computed again (floating point, evidence only): for the five voters of the paper, a search over the four axis directions stops at (4.907819, 5.303137), where eps = 0.542160; no point at distance 0.001, 0.01 or 0.1 along the axes is lower, and a point at distance 0.01 in another direction is lower by 0.0021, while the least value is 0.4425 (the point is from the helper's program; the values are from the reviewer's own, `proof_wording_2_fable_checks.py`, part 6, by the definition and halving of squares). So "such a search can stop at a point that is not a local minimum" is true of some fixed sets of directions. By the helper: with the 24 directions of the program epscore5.c no such stop was found (10 starts, and 3 starts for each of 40 random sets of five voters); the function of steps 1 and 2 alone is 0.26136, 0.23553 and 0.25153 at the three printed places and falls at rate 1 from each of them and from every point of the box of half side 0.0005 around it, so these are not local minima of that function, as the new sentence says; (7) for f and eps from their definitions on 315 pairs of points, the largest quotient being 0.99973; eps at 0 and at (0, 0, 4) is 4.7583 and 4.4871 (`election_solution_points_fable_change.py`, `..._fable_lipschitz.py`, `..._fable_nine.py`; the last two use numpy). Points, none an error. (1) The sentence "such a search can stop at a point that is not a local minimum" has neither a proof nor a program in the folder; the example above is the only support, and for the 24 directions of the author's own program it is not shown. (2) "does not need it, if it finds a lower point nearby whenever there is one": this proviso gives that the search cannot stop outside the least set, by Theorem 1; it does not give that the search converges to it, since the steps can shrink too fast. No theorem uses the sentence. (3) In text that was not changed, "Both radii are continuous ... by section 1": for m >= 3 the continuity of f comes from the bound after the colon; section 2 proves it only in the plane. Not checked: f at 0 and at (0, 0, 4) (about 4.758 and 4.487 by `check_lemmas.py`; the helper computed eps only), and the unchanged text. Not opened by the reviewer: Tovey's paper of 2010 and epscore5.c were opened for the earlier review and by the helper now, not again by the reviewer; Tovey 2011, Bräuninger 2007.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every lemma and theorem of PROOF.md by hand, read both papers of Tovey in the author's copies, read `verify.py` and `verify_plane.py` line by line, wrote two programs (the list of cubes of Part B in fractions; the table of section 5) and fed the two verify scripts 34 records of his own. The helper re-derived the proof separately, wrote a third program and made 73 records; the reviewer ran that program and those records again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: 1293cda93570d29a815048e7898540077a5f8796, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold, and section 5 is right about the printed example.** No false statement and no step that fails was found in (1) to (8), (A), (B), Lemmas 1 to 4 or Theorems 1 to 5. The points below are one reason that is a line short, three matters of wording, and remarks on the sources and on the two verify scripts.

| Statement | By hand | By program, nothing taken from this folder but the recorded data (R: the reviewer's, H: the helper's) |
| --- | --- | --- |
| (1), (2), (3), (4) | yes | H: (1) and (2) in fractions, 31,204 and 76,740 cases, plane and space, 300 random proper games |
| Lemma 1, with balls and not single points | yes; the remark that it fails for single points is right | H: the identity along rays in fractions; the form with balls in floating point for 3,600 pairs; the version for single points fails in 3,331 of 5,977 cases |
| Lemma 2, the epsilon radius as a ball in one Win_S | yes | H: 72,000 points y against the definition |
| Both radii tend to infinity | yes | H: floating point |
| (A) for both examples; (B), the limit of discs; continuity | yes | (A) is (2) |
| Lemma 3: the single point p that may lie outside O, and the shift of the disc | yes | H: the epsilon radius at 2,010 shifts with both extreme directions; the finagle radius at 50 |
| Lemma 4: Step 1; Step 2, K and -K disjoint and the choice of q, also when an arc reaches 90 degrees; Step 3, the limit | yes | H: for the epsilon radius at 15 minima |
| Theorem 5 and Theorem 1, (i) to (iii) | yes | H: descents for 36 games (epsilon radius) and 2 (finagle radius), floating point |
| Theorem 4: compact, connected, no holes | yes | H: on grids, 30 games and 3 games, no violation |
| Theorem 2: (6), convexity, the equality case | yes | H: (6) against counting; the strict inequality in fractions for m = 2, 3, 4, 7 |
| Theorem 3, Part A: (8), the three centres, the triangle of the vectors w | yes | H: in fractions, the margins of (8) and the corners; 1,500 points of the plane |
| Theorem 3, Part B: the first cube holds every point that beats p; the list covers it; both reasons for dropping a cube | yes | R: in fractions, the reviewer's own walk: 177 cuts, 588 cubes marked d, 652 marked w, 1 + 8 * 177 = 1,417 letters, the volumes add up to the first cube, five voters at least as far from each closed d cube as from p, each witness does not beat p and is nearer than 93/20 to every point of its cube; the points (0, 0, 0) and (0, 0, 5) and the radius 23/5 are refused. H: the same with its own walk |
| The step to R^m and the 9h voters | yes | H: one inequality in fractions, 3,000 cases |
| Section 5, the table | row 1 | R: the 18 distances as printed; the least gains 0.787, 0.637, 0.959 against the printed 0.261, 0.235, 0.251; eps = 0.7988, 0.6436, 1.0059 at the three places; descents from four starts end at (5.1784, 5.7557) with 0.44254; eps(2, 2) = 3.5200, eps(2, -1) = 5.2209, eps(2, 0.5) = 4.4166 against the mean 4.3704. Floating point, by a search that is exact for each three voters (a concave function). H: the same values; with steps 1 and 2 of the paper only: 0.26136, 0.23553, 0.25153 |
| Remark on a continuum of voters | read; the compactness and (A) checked | no |

Errors and gaps:

1. Section 4, (7): "|f(x) - f(x')| <= |x - x'| holds because D(x', d + |x - x'|) contains D(x, d)." The definition of f at x' also asks for a point not beaten by y = x, and about y = x the radius d at x says nothing. One line is missing: x lies in D(x', d + |x - x'|), and x does not beat x.
2. Section 5, last paragraph: "by Theorem 1 a descent cannot end at a wrong local minimum. So a search ... that always goes down ... does not need it." Theorem 1 says that there is no other local minimum. It does not say that a search with a fixed set of directions arrives: eps is not smooth, and such a search can stop at a point that is not a local minimum (the helper's first searches did so in 4 of 40 games). The sentence is right for a search that finds a descent whenever there is one.
3. Section 5, "Where the printed numbers may come from": the guess is called a guess, and the three values are confirmed. Two things to add to it (helper's program, run again by the reviewer): with steps 1 and 2 only, the three places are not local minima either, the value falls next to each of them; so the guess explains the three numbers, not why these places were printed.
4. STATEMENT.md quotes Tovey 2010, p. 1, as "a point x is in the ϵ-core if for all y ≠ x"; the copy has "a point x ∈ ℜ² is in the ϵ-core if for all y ≠ x". Two signs are left out without a mark.
5. Section 6: "f and eps at 0 and at (0, 0, 4), about 4.758 and 4.487" does not say that the first number is the value at 0 and the second the value at (0, 0, 4).
6. `verify.py` and `verify_plane.py` take the voters, the point and the radius from the record and print them in the claim; they do not fix them. A record with other voters that passes all tests prints a true claim about those voters. `verify_plane.py` refuses a true record written with unit 100,000 (the helper's p_true_03): it is stricter than needed there, no wrong record is accepted. A record nested very deeply ends with an error of Python and exit 1, without the line REJECTED.

`verify.py` (154 lines): read line by line. Part A: (8) is squared twice with the signs kept, the centres lie in the plane, and the corners of the triangle are tested with whole numbers. Part B: the first cube, each cube marked d and w, the count of the letters and of the witnesses, as in the table above. Sound. `verify_plane.py` (123 lines): the lower bounds through three voters, the upper bounds through pairs of voters, the midpoint, square roots enclosed with 20 digits. Sound.

Sources. The reviewer read in full the two author's copies named in STATEMENT.md. C. A. Tovey, "The finagle point and the epsilon-core: a comment on Bräuninger's proof", copy of 12 August 2010: the sentence on p. 3 is as quoted; the definitions of the finagle radius and of ≽ agree with STATEMENT.md; the definitions are for the plane and an odd number of voters, Theorem 1 for R^n. (On p. 1 that copy words the epsilon preference with x and y exchanged against the formula of the other paper; STATEMENT.md uses the formula, and the example on p. 4 of the copy, three voters (-M, 0), (0, 0), (M, 0) and x = (0, 1), agrees with the formula: checked by hand.) C. A. Tovey, "A finite exact algorithm for epsilon-core membership in two dimensions", copy of 16 August 2010: the five voters, the three places, the values 0.261, 0.235, 0.251, the four steps of section 3 and both sentences quoted (p. 1, p. 4) are as PROOF.md and STATEMENT.md give them, apart from point 4. Both journal references were found in OpenAlex (doi 10.1016/j.mathsocsci.2010.07.004 and 10.1177/0951629810390901). **Not opened by the reviewer:** the journal versions of both papers; Nganmeni's thesis and the program epscore5.c (the helper opened both and found the passages as quoted); Feld, Grofman and Miller 1988; Bräuninger 2007; Owen and Shapley 1989.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's walk through the cubes of Part B, in fractions | `uv run python docs/review-d/election_solution_points_fable_cubes.py` | exit 0, 0 failures, under 1 s |
| The reviewer's program for section 5, floating point | `uv run python docs/review-d/election_solution_points_fable_table.py` | exit 0, 0 failures, about 3 minutes |
| The helper's program, with 26 wrong variants that must fail | `uv run python docs/review-d/election_solution_points_fable_check.py` | 170,781 checks, 0 failures, 81 s; all 26 noticed |
| `verify.py` on 21 wrong records of the reviewer: the radius 94/20, 92/20, 5 and as a float; the point in the plane, (0, 0, 3), (0, 0, 8); a voter moved, a voter without its mirror image, eight voters; a centre off the plane, moved, too near, the three in the other sense; half side 128; the first w as d; the last d left out; a witness missing, at the origin, moved by 3; the tree "d" | `uv run python problems/election_solution_points/verify.py <record>` | exit 1 each |
| `verify.py` on 2 true records of the reviewer (unchanged; the voters in another order) | the same | exit 0 each |
| `verify_plane.py` on 9 wrong records of the reviewer: a lower bound 4.5; an upper bound 3.4; the first lower bound 0.9; not the midpoint; bounds that allow convexity; a voter moved; y = x; a float; three lower bounds | `uv run python problems/election_solution_points/verify_plane.py <record>` | exit 1 each |
| `verify_plane.py` on 2 true records of the reviewer (unchanged; unit 100 with everything scaled) | the same | exit 0 each |
| Both scripts on the helper's 73 records | the same | 64 wrong ones exit 1; 8 true ones exit 0; 1 true one exit 1, see point 6 |

Read in part: `check_lemmas.py`. Not read: `search.py`, `test_problem.py`, the controls. Not checked: Lemma 4 for the finagle radius, the remark on a continuum of voters and Theorem 4 have no exact program test and rest on the hand derivation; the finagle radius in space was not computed, f(p) < 93/20 rests on the cube list; the program epscore5.c was not run; whether the thesis's definition of the finagle radius (p. 104, with strict domination) gives the same radius.

## Dead ends

- **The eps\*-core in the plane, first attempt.** 341 random and 479 weighted or clustered configurations with 3 to 9 voters, with descents from 10 starts each, always ended at one point. The proof for the finagle radius was then thought to fail, because the directions from x to two critical coalitions could be opposite to each other. That was a mistake: two winning coalitions have a common voter, and so these directions are never opposite (PROOF.md, (A) and Step 2 of Lemma 4).
- **Reading the example of Tovey (2010).** The first version of this folder supposed that the coordinates are misprinted. Changing one coordinate in steps of 1/2, or two to whole numbers from 0 to 15, does not give the printed values. The coordinates also stand in the program on the author's page. Leaving out the last two steps of the test for three discs gives them (PROOF.md, section 5).
- The first proof attempt for Lemma 1 used that y beats z exactly if x + y - z beats x. This is false for single points; it is true for whole balls.
- A triangular prism with one voter in its centre does not give two finagle points: there the radius grows on both sides of the plane of symmetry.
- It is not known here whether fewer than nine voters are enough in space.
