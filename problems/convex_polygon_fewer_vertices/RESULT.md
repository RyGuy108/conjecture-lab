# Result: Convex polygons with fewer vertices inside and around a convex polygon

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

P is a convex n-gon of area A; k vertices, or k sides, are given up.

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorem 1; Review below): for n >= 24k/7 P contains a convex polygon with n - k vertices and area at least A (1 - (4k/n) sin^2(pi/n)); this is best possible, and only affinely regular n-gons reach it. For k <= 12 the range begins a little earlier, for k = 2 at n = 6; with the known value for n = 5 the case k = 2 is complete.
- **Checked in CI with whole numbers:** a convex 89-gon in which every convex polygon with 59 vertices has less than A (1 - (120/89) sin^2(pi/89)); also a 77-gon with k = 26 and a 135-gon with k = 45. So the formula fails at n = 3k - 1 and n = 3k, although it cannot be refuted there by polygons close to the regular (n-1)-gon.
- **Written proof, same standing** (Theorem 2): the formula fails for 2k < n <= 3k - 2, and for all large n with 2k <= n <= 3.098 k, so at n = 3k + c for every c and all large k. The defect with d = 24 on which 3.098 rests is checked in CI; one with four points gives 3.04 and can be checked by hand.
  The part 2k < n <= 3k - 2 is a short step from the values for regular polygons of Du, Feng and Tan (2013), and for (n, k) = (7, 3) D. Ireland drew this conclusion on 24 December 2026 (STATEMENT.md). The three polygons above and the part for large n beyond 3k - 2 do not follow in this way.
- **Written proof, same standing** (Theorem 3): for k >= 2 and n >= 5k - 1 P lies in a convex polygon with n - k sides and area at most A (1 + (k/n) tan(pi/n) tan(2 pi/n)), with equality only for affinely regular n-gons. The formula fails for 2k < n <= 3k - 2, n >= 11.

The case k = 1 is known inside (Trela, November 2026, through an inequality of L. Fejes Tóth, which is also the key inequality here) and outside (Gronchi and Longinetti 2008, as quoted). Every claim is at novelty level `none`: Gronchi and Longinetti's paper was not read in full, and Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The three polygons, the two defects and the two finite ranges, with whole numbers and fractions | `uv run python problems/convex_polygon_fewer_vertices/verify.py` | under 1 s |
| The steps of the proofs on examples | `uv run python problems/convex_polygon_fewer_vertices/check_lemmas.py` | 9 s |
| Eleven wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| A search for a defect with four points (reaches 3.045) | `... search.py --climb` | 1 s |
| Controls: 3 good, 34 bad | `uv run conjecture-lab check` | |

Before the folder was made, another program (128-bit integers, all sets of exactly k dropped vertices) found the same least losses for the 77-gon, the 89-gon and the 135-gon, and interval arithmetic with Lemma 6 of PROOF.md gave them once more.

The proof was written by account A. Theorems 1 and 3 were read a second time line by line on the same model before the folder was made, Theorem 2 (b) and (c) when the folder was written. That last reading added the condition G >= 1 to Lemma 6, which its proof needs and which all uses satisfy, and Theorem 3 (b).

## Review

**PROOF.md changed after the reviews below (2027-01-01, account A), and the change has not been reviewed:** Lemma 2 says why the set of normalised lists is closed, section 8 that the chain of a defect runs from left to right, Lemma 7 that delta and D are positive, one digit in the proof of Lemma 10 is corrected, and the citation for k = 1 outside names the journal version. No theorem changed.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with two helpers on the same model that worked from the files on their own, one on sections 0 to 8 (polygons inside), one on sections 9 to 11 (polygons around); the reviewer read and derived every section before the helpers' reports came in, then checked each of their findings against the text and ran their programs again. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 2ecaa862c3f7dd8489834e91097d9ed20437eafd, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds, and `verify.py` has a hole (point 1).** No error was found in Theorems 1, 2 and 3 or in Lemmas 1 to 11; every printed constant came out as printed but one digit (point 2). The hole in `verify.py` does not touch the record: the three recorded polygons are convex, which the reviewer's program tests from the definition with whole numbers, and the least losses were computed again by two programs that do not use `verify.py`. But `verify.py` accepts a wrong record of the reviewer and prints a false claim for it, so it has to be repaired.

Compared with the sources. Ismailescu, Kim and Wang, arXiv:2104.12172v1 (opened by a helper): the question is quoted word for word; the source takes the minimum over polygons with exactly m vertices, which is the same number by section 5; it prints no conjecture on regular polygons, and its proved values agree with Theorem 1 in its range. Hong, Ismailescu, Kwak and Park, arXiv:2108.00326v1 (pp. 1 to 5 read by the reviewer, all of it by a helper): the sentence of the abstract is quoted rightly, g(n, n - k) is its r(n - k, n), its values r(4, 5) = 3/sqrt 5 and r(5, 6) = 7/6 agree with section 10, and the formula of its conjecture is a misprint, as STATEMENT.md says. See point 6 for "Theorem 2.2".

| Statement | By hand | By program (R: the reviewer's `convex_polygon_fewer_vertices_fable_own.py`; I: the helper for sections 0 to 8; O: the helper for sections 9 to 11; whole numbers and fractions unless said) |
| --- | --- | --- |
| Lemma 1 (the cube roots of the corner triangles), from Lemma 2 by Hölder | yes | R: 3000 polygons (floating point). I: the same, and the derivatives and (1) to (5) of Lemma 2 exactly |
| Lemma 2: the maximum exists; case (i), the three choices of weights; case (ii), strict convexity, the stationary point, (1) to (5), equal X_i, affinely regular | yes, with point 4 | I: the two kinds of boundary points on 240 cases; no program can test the compactness |
| Lemma 3 (extreme points, duality, (6)) | yes | I: exactly |
| Section 3: s > 1/8, Case 1, Case 2, G(1) > (7/4)n - 6k >= 0, G' > 0 | yes | R: s > 1/8 and G(1) > 0 for all 24k <= 7n, n <= 400 (30 digits). I: s > 1/8 for all pairs with n <= 1200, with fractions |
| Section 4: the ten extra pairs, n - 1 >= N_(k-1), and that N_k - 1 fails | yes | R, I: the ten pairs pass and N_k - 1 fails for k = 2, ..., 12 |
| Theorem 1 | yes | R: 2200 polygons with whole coordinates, all sets of n - k vertices, nine pairs (n, k) with n <= 10: the loss is below k eps(n) A each time (largest quotient 0.9991). I: 2211 polygons by all subsets (n <= 14) and 285 up to n = 103 by a count around the polygon, with near-regular, near-degenerate and one-defect shapes (closest 0.9954 at (103, 30)) |
| Lemma 4, Lemma 5 and its condition (sqrt 3, 1.7204, 1/2) | yes | R: regular n-gons, n <= 14, all sets, 43 cases with the condition (floating point). I: n <= 20 (30 digits) |
| Theorem 2 (a) and the remark after it | yes | R: (k - 1) eps(n - 1) > k eps(n) for the 7301 pairs with 2k < n <= 3k - 2, n <= 300, and < for the 14,749 pairs with n >= 3k - 1. I: seven polygons with a corner cut off, exactly |
| Section 7 and Theorem 2 (b): loss >= qk + V(q); the three polygons | yes | R: each polygon is convex by the definition (every corner left of every side); the least loss over all sets of exactly k vertices, by a count around the polygon, divided by k eps(n) A: 1.00002371 (77, 26), 1.00013173 (89, 30), 1.00000437 (135, 45). I: the same three numbers by a program of its own, and the 89-gon built again from the table of section 7 |
| Lemma 6, both cases; G >= 1 and m >= 4 | yes: G >= 1 is used only in the second case | R: on P_n with the small defect, n = 24, ..., 60, every k <= n/2, 210 cases (floating point). I: over all sets, also for G < 1, no violation (floating point) |
| Lemma 7: coordinates, orientation, areas, e/(eps A) = 1 + 3 delta/n + O(n^-2), uniform in k | yes, with points 3 and 5 | R: (e/(eps(n) A) - 1 - 3 delta/n) n^2 = 30.19, 30.15, 30.13 at n = 1000, 2000, 4000 (floating point). I: up to n = 10^6 with 30 digits |
| Theorem 2 (c): D = 221/100 and 3 delta/D = 672/221 for the small defect; more than 3.098 for the large one | yes for the small one | R: D over all 64 subsets and by a path, in fractions: 221/100; the large defect has d = 24, D = 10.239767, 3 delta/D = 3.098772. I: the same |
| Section 9: kappa_i, T_i = 1/kappa_i, (7), Lemma 8 (Brunn and Minkowski), Lemma 9 | yes | R: 2000 polygons (floating point). O: 1825 polygons with rational coordinates, exactly |
| Section 10: dropping sides; k = 1; Cases 1 and 2; Theorem 3 (a), upper bound | yes | R: the best k sides for (9, 2) and (14, 3) on 1900 polygons cost at most k c(n) A (largest quotient 0.984, floating point). O: Cases 1 and 2 apart, exactly, for (9, 2), (10, 2), (11, 2), (12, 2), (14, 3) |
| Lemma 10: (8); for n >= 40 the constants 0.843, 34, h, 4.6, 2.8, 40/m^3, 20/m^3 and 4/5 - (42/5)/m - 8/m^2 | yes, with point 2 | R: (8) for every k >= 2 and 5k - 1 <= n <= 600 (30 digits). O: exactly for 9 <= n <= 400 and every k, and the estimates for m = 39, ..., 400 |
| Lemma 11, cases (a), (b), (c) | yes | O: the least area over all supporting lines for 28 pairs (floating point) |
| End of Theorem 3 (a): 3.4980, 3.4852, 4.041, 3.661 against 2 + pi/2 = 3.5708 | yes | R: 3.49805, 3.48528, 4.0415, 3.66183 |
| Theorem 3 (b): the construction, 3.556, why n >= 11 | yes | R: the comparison and the condition of Lemma 11 for the 7298 pairs with n <= 300; 3.55601 at (10, 4). O: exactly for all 13,065 pairs with 11 <= n <= 400 |

`verify.py` was read line by line; it imports nothing from the folder. The bounds for pi and sin^2, the loss by shortest paths, the defects and the two ranges are right. It accepts the record (exit 0). Of 28 wrong records of the reviewer it refused 26 (a float, a vertex moved inwards, two vertices exchanged, the order reversed, k lowered, n lowered, a vertex left out, the penalty tripled, 0 and a string, both ratios raised, the gap below 1 and raised, a point of the defect moved, the points reversed, N_3 = 9, N_4 = 12, N_1 = 3, the outside range from 8 and reversed, no defects, a key more, a key less, a key twice, a record cut in the middle). One that it accepts is not wrong: with k = 31 for the 89-gon the statement is true (the quotient is 1.0027), and the claim line then differs from `claims.toml`. The other is point 1. The helpers' 19 wrong records were all refused; three shortened ranges (`outside_orders` [10, 40], [9, 38], [40, 40]) are accepted with a weaker claim line. `check_lemmas.py`, its `--self-test` and the tests of the folder pass (43 passed).

Errors and gaps. There is no error in a statement of the proof.

1. **A hole in `verify.py`, not in the proof.** Its test of convexity is: every corner turns left, and every triangle p_0 p_i p_(i+1) is positive ("goes round more than once" otherwise). A closed polygon that goes round twice passes both: take 16 points on a slow spiral of two turns, at the angles i pi/4 and the radii 1 + (pi^2/32)(i/16). The spiral turns left at every corner, the closing side too, and p_0 lies to the left of every side of the second turn. `verify.py` accepts this record with k = 1 (exit 0) and prints "for (n, k) = (16, 1) there is a convex n-gon such that every convex polygon with at most n - k vertices in it has less than 1 - (4k/n) sin^2(pi/n) times its area", which is false by Theorem 1. The reviewer's program writes the record (`--spiral=PATH`). A test that closes the hole: every corner lies strictly to the left of every side, or the directions of the sides go round once. The three recorded polygons pass the first of these, so the claim `three_polygons` is true as it stands; the record of this spiral should become a bad control. **Repaired by account A on 2027-01-01:** `verify.py` now asks that every other corner is strictly to the left of each side, and the spiral is the bad control `spiral_twice_round.json`.
2. A wrong digit, section 10, proof of Lemma 10: "at n = 9, k = 2: s = 0.4507...". The value is 0.45085673, so 0.4508. The rest of the sentence is right, and nothing depends on it (found by the helper; the reviewer computed it again).
3. A remark on wording, section 8, "The limit": "the chain Q is strictly convex (every turn is to the left ...)". Left turns and X_1 < ... < X_d do not give a chain that runs from left to right: with g = 1 the points (1.15, 1) and (1.2, 2) give four left turns and a loop. What is meant, and what Lemma 7 uses, is -g < X_1 < ... < X_d < g as well. `verify.py` tests exactly this, and both recorded defects have it (found by the helper; the example checked by the reviewer).
4. A small gap, section 1, proof of Lemma 2, "The set of all such lists of area 1 is bounded and closed (a limit of limits is a limit)". The bracket gives that a limit of normalised lists is again a limit of convex lists. That its hull again contains a disc of radius r and lies in the disc of radius 2r is not said: r lies in [1/(2 sqrt pi), 1/sqrt pi], so the radii converge along a subsequence and both inclusions pass to the limit, and the area is continuous. The statement is true (found by the helper).
5. A remark on wording, Lemma 7: the bound 3 delta/D needs D > 0 and delta > 0, which the lemma should say; both hold for the two defects. No n_0 is given; for 3.098 it is about 3.7 * 10^4 by the helper's computation.
6. A remark on a citation, PROOF.md after Theorem 3 and STATEMENT.md, "One side": "Gronchi and Longinetti, as quoted by Hong and others, Theorem 2.2". In arXiv:2108.00326v1, the only version on arXiv, 2.2 is a conjecture, Gronchi and Longinetti are not quoted in the pages read, and the abstract calls r(3, 4) = 2 "the only exact value currently known". So the citation must be to the journal version, which STATEMENT.md says was seen in excerpts only and which neither the reviewer nor the helper could open. No theorem rests on it: only the remark that k = 1 outside is known for n = 6 and 7.

Programs, in `docs/review-d/`, none imports from `problems/`; the record `result.json` is read as data. `convex_polygon_fewer_vertices_fable_own.py` (the reviewer's, 158,551 checks in 14 seconds). From the helper for sections 0 to 8: `..._fable_ears.py`, `..._fable_inside_ranges.py`, `..._fable_theorem1.py`, `..._fable_regular.py`, `..._fable_polygons.py`, `..._fable_defects.py`, `..._fable_theorem1_edge.py`, `..._fable_small_facts.py`, with `..._fable_common.py`. From the helper for sections 9 to 11: `..._fable_lemma10.py`, `..._fable_outside.py`, `..._fable_outside_search.py`, `..._fable_around_regular.py` (the last with numpy). Each prints `OK` and exits 0; the parts in floating point say so and are evidence only.

Not opened: P. Gronchi and M. Longinetti (2008), which STATEMENT.md names first among the papers not read; the journal versions of the two sources; L. Fejes Tóth; Rényi and Sulanke; Trela (arXiv:2611.33233); Ireland; Du and Ding; Du, Feng and Tan; Fleischer and others; DePano (1984). So the sentences on earlier work were not compared with these. Taken as known: John's theorem, the inequality of Brunn and Minkowski, Blaschke's selection theorem. Not checked: the remark with 3.045 to 3.114 on longer defects; the sentence of RESULT.md that non-adjacent sides alone miss the bound for (8, 2) and (12, 4) (a helper's short search gave it only for (7, 2)); the history and the searches in STATEMENT.md. Not read: `search.py`, `check_lemmas.py` (run), `test_problem.py`.

## Dead ends and open points

- Where the formula inside begins to hold is open: between 3.098 k and 24k/7 = 3.4285... k for large k. Longer defects seem to give up to about 3.114 (numerical). For small k no polygon worse than the regular one was found for n >= 3k - 1: k = 3 with n = 8, 9, k = 4 with n = 11, 12 and k = 5 with n = 14, 15, 16 are open. The 77-gon is the smallest counterexample found for n >= 3k - 1, not proved to be the smallest.
- The induction of section 3 uses only the sum of the cube roots of the ears and the induction hypothesis. For k = 3, ..., 12 it stops exactly at N_k. With the harmonic mean of the ears in place of the cube roots the same argument gives only n >= 5k - 1 (and n = 5k - 2 for k = 2, ..., 6).
- Outside, the range n >= 5k - 1 comes from the harmonic mean, and 3k - 2 < n < 5k - 1 is open. The inequality for cube roots has no direct counterpart there, because the triangles over the sides can be infinite. Leaving out non-adjacent sides alone does not give the bound for (n, k) = (7, 2), (8, 2) and (12, 4) (numerical).
- For k = 1 and n = 6, 7 outside, Lemma 11 is not enough: for n = 7 its estimate gives 2 + pi/2 = 3.5707..., the value needed is 3.661....
