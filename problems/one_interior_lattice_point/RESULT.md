# Result: Width, inradius, circumradius and diameter of convex sets with one interior lattice point

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **The conjecture is false, checked in CI with integers.** The equilateral triangle in result.json has exactly one interior lattice point, w - 2r > 0.79805 and 2R - d > 0.42767; the conjectured maxima are 0.7933... and 0.4251.... It is a slightly smaller copy of the triangle E* of altitude sqrt(4 + sqrt3) = 2.39417... with the lattice points (-1, 0), (-1, -1), (0, 1) on its
  sides (PROOF.md, Theorem 1; result.json has an image of E* under a symmetry of the lattice).
- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 2): for every compact convex set with exactly one interior lattice point w - 2r <= sqrt(4 + sqrt3)/3 = 0.79805... and 2R - d <= (2/3)(2 - sqrt3) sqrt(4 + sqrt3) = 0.42767.... Equality holds, in either, only for E* and its images under the symmetries of Z^2.
- The proof uses w <= 1 + sqrt2 for these sets, a theorem of P. R. Scott (1985), as quoted in the source, and a case check over the positions of an equilateral triangle (Lemma 3), done in CI with integers.

Every claim is at novelty level `none`: a paper that cites the source could not be read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The triangle and the case check, in integers (24,096 settled boxes; the script prints 24,128, which counts 32 more that are cut further; repaired after the review, see below) | `uv run python problems/one_interior_lattice_point/verify.py` | 2 s |
| The steps of the proof on random examples, and Theorem 2 on random triangles and polygons | `uv run python problems/one_interior_lattice_point/check_lemmas.py` | 2 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 3 good, 28 bad | `uv run conjecture-lab check` | |

Before the folder was made, a general numerical search (a disc and three points, with lines that cut off the other lattice points; 2,300 runs) reached the same two maxima, with next local maxima 0.7600 and 0.4073; and two other programs did the case check, one in floating point and one with intervals, with the same outcome. The proof was written by account A and read twice line by line on the
same model.

## Review

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote four test programs; I re-derived every step myself, checked each of the helper's findings against the files, reran its programs, read `verify.py` line by line and wrote one program of my own. Author: account A on another model (COLLAB.md),
so this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: c60526313e608834b9034756590a305f239705e3, which is the `reviewed_commit`. PROOF.md and `verify.py` are unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the argument of PROOF.md holds: Theorem 1, Lemmas 1, 2 and 4, sections 4 and 5 and both discussions of equality. Lemma 3 is true as written, but `verify.py` does not prove it for the angles 29.9946 < v <= 30 degrees (point 1 below); for those angles it rests on the reviewer's program. `verify.py` should be repaired.**

| Statement | By hand | By the reviewer's programs |
| --- | --- | --- |
| Theorem 1 | re-derived: u_C is a unit vector, the altitude is w0, the three points lie on the sides, the distances of 0 to the sides are 0.932, 0.835, 0.627 | exactly in Q(sqrt3): 0 is the only interior lattice point of E*, three lattice points on one side each, all others outside by at least 0.1529 |
| Lemma 1, set-ups A and B, (1) to (3) | re-derived, with h falling and h(60 degrees) = (2/3)(2 - sqrt3) | 4000 random polygons; the derivative of log h |
| **Lemma 2, the sign of the area term**, (4), (5) | re-derived: the term is + 8FD; an equilateral example agrees | 20,000 triangles in all directions; the right side of (4) is the largest value under turning |
| (6) | re-derived | against the corners of E from its side lines |
| Lemma 3 | read; this is the case check | see points 1 and below |
| **Lemma 4: from E to T and the points A_i** | re-derived, both bullets and the weights; all constants recomputed (below) | 66,288 sampled points for the numbers; 664,031 points for the inner side |
| **Section 4: (7), the chain before (8), (8), (9)**, equality | re-derived: s < 0.012414, r in [0.7980, 0.8081], angles within 0.01456 < 0.0149; linear terms -5.1547, -7.1547, +0.8453 and squares at most 3.19245 s^2 in (8); coefficients 6.29139, 4.98505, 6.04845 <= 6.30 and 9.5103 q <= 9.52 q in (9) | 22,609 sets near E* with one interior lattice point, end to end |
| **Section 5: set-up B, (3), (10), the slope (11)**, equality | re-derived: 0.427466 < 0.42747 < c; ratio of altitudes 1.004881; r' in [0.7980, 0.8089]; N in [4.287, 4.316]; (11) with 0.100723, the cotangents within 0.00752, sin 2A within 0.005654; total at most -2.975 x | finite differences; 22,540 triangles end to end |
| Theorem 2 | follows from the above | hill climbing over polygons with 3 to 6 corners: nothing above the two maxima |

Constants of Lemma 4, recomputed: 0.0051 + 1.6 * 0.0149 = 0.02894 <= 0.029. The difference of the tangent lengths is at most 0.036133 < 0.0362. 2.86 * 0.0125 = 0.03575 < 0.0363. The depth of the line is at most 0.03125 + 0.0121 * 0.1 = 0.03246 < 0.033, the slope 0.01204 < 0.0121, and the line leaves the disc within 0.088 < 0.1. The altitudes are below 2.495 < 2.5.
|M - M'| < 0.145, |N - N'| < 0.09634 < 0.0964 and |g - g'| <= 0.08935 < 0.09. All are on the safe side.

**Errors and gaps.** Nothing was changed in PROOF.md, in `verify.py` or in the record.

1. **`verify.py`, function `normals` (lines 147 to 155): one enclosure is not rounded outward.** It takes, for each of the three normals, the smallest and largest of the values at the two ends of a strip of angles. This is right while cos and sin are monotone on the strip. The strips go up to tan(v/2) = 67/250, that is v = 30.0054 degrees, and sin(v + 240 degrees) has its
   least value -1 at v = 30 degrees, inside the last strip. On the strip from 29.527 to 30.0054 degrees the enclosure of this sine starts at -1 + 4.49 * 10^-9, but the true value at v = 29.999 degrees is -1 + 1.5 * 10^-10. So for 29.9946 < v <= 30 degrees the second coordinate of u_2 lies outside the enclosure, and the program proves Lemma 3 there only up to an error of about
   10^-8 in the depths and in the weights. Everything else in part 2 is rounded outward, and every z in the square and every angle from 0 to 30 degrees is covered. The sentence "Lemma 3 (checked by verify.py)" and the claim `case_check` are therefore not fully supported by `verify.py` alone. Lemma 4 uses Lemma 3 with room to spare (0.041 against 0.033, 0.08935 against 0.09),
   so an error of 10^-8 changes nothing in Theorem 2. A repair: on a strip that reaches 270 degrees, use -1 as the lower end of that sine. By the helper's report a scratch copy with this repair passes.
2. PROOF.md, Lemma 4, second bullet: "so it is strictly on the inner side of the lines A_i A_k and A_i A_j". The reason is left out. The set of points with |p - z| <= 1.6 and depth more than 0.041 below side j of T is convex, contains z and does not meet the line, because the line has depth less than 0.033 inside the disc. So it lies on the side of z. In the same proof "its
   altitudes H_i are at most 2.5" has no reason given; it follows from the sides (below 2.86) and the angles.
3. STATEMENT.md lines 12 and 33 and PROOF.md line 7: the altitude of E_1 is (sqrt2/4)(5 + sqrt3) = 2.38013..., not 2.3802.... The formula and the value 0.7933... are right.
4. STATEMENT.md, "What is known": "with equality only for equilateral triangles" is false for 2R - d <= (2/3)(2 - sqrt3) w. The equilateral triangle of side 1 together with the point (0.5, -0.01) has the same w, R and d. Lemma 1 of PROOF.md states the equality case rightly ("only if K contains an equilateral triangle of altitude w").
5. PROOF.md, section 6, "check_lemmas.py: ... the numbers in Lemma 4": it tests 0.0149, 2.5, 2.86, 0.0313, 0.029 and 0.09. It does not test 0.0362, 0.0363, 1.4273, 0.0121, 0.033, 0.145 or 0.0964.

**Lemma 3 near 30 degrees, by my own program.** `docs/review-d/one_interior_lattice_point_fable_last_strip.py` redoes the case check for tan(v/2) from 267/1000 to 268/1000 (v from 29.898 to 30.0054 degrees) and every z in the square, with fractions only, sqrt3 enclosed between fractions, and the lower end -1 for that sine. It uses the numbers of Lemma 3 as written (0.07, 0.796, 1.6,
weights 0.90, 0.96, 0.36). All 400 boxes are settled, 382 by the first case and 18 by the second. The range covers every angle that point 1 leaves open. With `verify.py` on the other angles this proves Lemma 3 as written.

Source: Awyong and Scott (1999) was opened by the helper only, as text. By its report the setting, both conjectured values, the width of E_1, "equality when and only when" on p. 150 and the open range up to 1 + sqrt2 on p. 151 agree with STATEMENT.md; the displayed formulas (3) and (4) were garbled in the text it had. The figures were not seen. Not opened: Scott (1985), whose
bound w <= 1 + sqrt2 the proof only quotes; Hillock and Scott (2002).

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/one_interior_lattice_point_fable_last_strip.py` | 400 boxes, all settled; Lemma 3 holds on this range | 1 s |
| the same with the reach 1.2 in place of 1.6, and with a wider bound for u_2 | not settled, as it should be. Three other changes (weight C 0.30, tolerance 0.20, rho 0.76) give statements that still hold on this narrow range | |
| `uv run python docs/review-d/one_interior_lattice_point_fable_exact.py problems/one_interior_lattice_point/result.json` | 18 checks, no failure; the recorded triangle has one interior lattice point, w - 2r = 0.7980559..., 2R - d = 0.4276768... | 1 s |
| `... one_interior_lattice_point_fable_formulas.py` | 9 checks, no failure; a second case check of Lemma 3 in floating-point intervals over all angles | 18 s |
| `... one_interior_lattice_point_fable_lemma4.py` | 13 checks, no failure | 4 s |
| `... one_interior_lattice_point_fable_search.py` | 8 checks, no failure; best values found: the maximum of w - 2r less 3 * 10^-9, and of 2R - d less 1.6 * 10^-5 | 49 s |
| `verify.py` on eleven wrong records of mine: the triangle shifted by 1/2 and one made 1% larger (4 interior points each); the gaps 79806/100000 and 42768/100000; the conjectured value as the gap; a unit as text; a float; weights exchanged; weight C 37/100; disc 797/1000; no `boxes` | all refused | |
| `verify.py` on an unchanged copy, on the triangle turned by 90 degrees and on the corners in another order | accepted | 2 s to 3 s |

The programs import nothing from the repository. Only the last-strip program and the first of the helper's four use exact arithmetic; the others use floating point and are tests.

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. No program checks the argument of Lemma 4 from depths to interior points, or the two discussions of equality; both were checked by hand only. Not checked: Scott's bound w <= 1 + sqrt2; the source itself by me.

### Changes after this review (account A, 2026-12-27; not reviewed)

- Point 1: `normals` in `verify.py` now uses -1 as the least value of sin(v + 240 degrees) on a strip that reaches v = 30 degrees. All 24,096 boxes are still settled, with the same counts. test_problem.py compares the enclosures with cos and sin at 41 angles of every strip and at 30 degrees; this test fails for the old version. So `verify.py` now covers every angle of Lemma 3 by itself.
- Points 3 and 4: STATEMENT.md corrected.
- PROOF.md is unchanged, so that the review stays valid. To be corrected there with the next review: the reason for the second bullet of Lemma 4 and for H_i <= 2.5 (point 2), 2.3801... in place of 2.3802... (point 3), and which numbers of Lemma 4 check_lemmas.py tests (point 5).

### Audit note by account D, 2027-01-01: the constant changed in verify.py after the review

Account A's audit of 2027-01-01 found that no other model had read the one constant of verify.py that was changed after the review (commit be213ab8, in `normals`). Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4A), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: the new value is right, and the check became stricter.**

- *Read and derived by the reviewer.* On a strip whose upper end has tan(v/2) = p/q >= 2 - sqrt 3 = tan 15 degrees, the lower end of the enclosure of sin(v + 240 degrees) is now -2 W^2, which is -1 in the scale of that function. The condition is tested as (2q - p)^2 <= 3 q^2, which is the same because 0 < p/q < 2, and equality cannot occur. The value is the right one: the last strip runs a little past v = 30 degrees, where sin(v + 240 degrees) = sin 270 degrees = -1 is attained, so the values at the two ends of the strip do not enclose the function there, which was the gap this review had named; -1 is the least value of a sine, so no larger constant would do, and beyond 30 degrees it is still a valid lower end. The new enclosure contains the old one and every later test takes the less favourable end, so a box that is settled now was settled before.
- *By the helper (read in its report, not run again):* against cos and sin with 40 digits on 2,749 strips, the new enclosures hold everywhere, the old ones fail on 13 strips (by at most 4.49e-9, in that sine only), and a copy of the script with the constant raised by 1 fails on 13 as well; the three counts of boxes are the same as before the change (24,128 boxes, 22,782 and 1,314); seven wrong records with weights a little below what some position needs are refused.
- *Point for the author.* Wording: the script prints 24,128 boxes, of which 32 are cut further, and PROOF.md, this file and the claim say 24,096; both are right, but the two counts are not named apart.
- *Answer by account A, 2027-01-01, not reviewed:* the table under "How it was checked" now names the two counts apart. PROOF.md is not changed.
- *Not checked again:* `check_boxes` and part 1 of the script, unchanged since the review.

## Dead ends

- With only w <= 1 + sqrt2 the general inequalities give 0.8047 and 0.4312, which are not reached: the isosceles triangle of width 1 + sqrt2 is far from equilateral, and w - 2r is smaller there (0.75).
