# Result: Least sum of squared distances in a convex polygon of given perimeter

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): every convex n-gon of perimeter P has T_n >= (n^2-1)/(8n) P^2, and the constant is best possible for every n >= 3. For n = 3 only the equilateral triangle has equality. For n >= 4 no strictly convex polygon has equality; the polygons
  that come close are near the isosceles triangle with base (n-1)P/(2n), with the other n - 3 vertices near the midpoint of the base. This answers open problem 1 of the source.
  **Not the first proof:** A. Kravatskiy (alexlegeartis/MathNotSlop, `results/geometry/sharp-minimum-squared-vertex-distances`, 23 December 2026) has the same constant and the same limiting triangle, four days earlier, and credits the value to Januszewski (STATEMENT.md).
- **Same standing** (Theorem 2, a short addition): for closed polygons that need not be convex, T_n >= P^2/4 for even n and T_n >= P^2/(4 cos^2(pi/(2n))) for odd n; and the sum of the distances is at least (n+1)P/4 for odd n. All are best possible. Kravatskiy's note does not treat these polygons. The lower bounds sharpen Theorems 1 and 3 of arXiv:0912.3929, which already has the examples with equality.
- **By program, in CI:** for each n from 3 to 24 a strictly convex n-gon with integer corners whose T_n is within the factor 1 + 10^-7 of the bound.

Every claim is at novelty level `none`: a paper of 2012 whose title is close to the extremal example could not be read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| 22 polygons, in integers | `uv run python problems/polygon_squared_distances/verify.py` | under 1 s |
| The bound for triangles in exact arithmetic; the equations at a minimum against difference quotients; the case lists of section 4 on a grid; both theorems on random polygons | `uv run python problems/polygon_squared_distances/check_lemmas.py` | 1 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 4 good, 18 bad | `uv run conjecture-lab check` | |

Before the folder was made, two other programs looked for the minimum by numerical descent: one agrees with the constant to 9 digits for n = 3 to 9, the other to 5 or more for n = 3 to 5 and stays above it for n = 6 to 8. The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** section 1 gives the reasons why D is compact, and the paragraph after Theorem 2 says what arXiv:0912.3929v4 already has. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `953d103cd9b64ca0fb58a69c37eaa8e5515cb3ae`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Section 1, why D is compact up to translation: derived by hand. A convex set that contains a segment has at least twice its length as perimeter, so two of the points are at most 1/2 apart; the hull is continuous in the points for the Hausdorff distance, and the perimeter is continuous on compact convex sets when a segment counts twice, so the limit has perimeter 1 and is not a point; a limit of supporting lines through x_i is a supporting line of the limit hull through the limit point. The paragraph after Theorem 2 was compared with arXiv:0912.3929v4, opened by the reviewer on 2026-12-28: its Theorem 1 has s(n) >= n/4, equality for n even and s(n) <= (n+1)/4 for n odd, with the examples in its proof; its Theorem 3 has 1/8 <= t(n) <= 1/4 + o(1); the example with the value 1/4 for n even is in its Introduction; and the Remark after the proof of its Theorem 3 has the star polygon for n odd with the value 1/(4 cos^2(pi/(2n))). The sentence agrees with the paper. Whether the lower bounds are in other papers was not looked at.

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test program; I then re-derived every step myself, reran the program, read `verify.py` line by line and opened arXiv:0912.3929v4 in full. Author:
account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorem 1 and Theorem 2 hold. No failing step found. One step is only asserted, and four points of wording or citation outside the argument are listed below.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Section 1: T_n = nS, the minimum on D, k = 2, the extra points | re-derived. D is compact up to translation: the points lie in a disc of radius 1/2; the hull and its perimeter are continuous in the points (a segment counted twice); a supporting line at x_i has a limit that supports the limit hull at the limit point. The global minimum is used only to move the extra points; "nearest" is used only for the uniqueness at the end | T = nS and the parallel-axis identity, exactly, 5000 cases |
| Section 2: S, the two lower bounds, the ellipse, (3), both ends, the equality case | re-derived, every identity | 2548 triangles with rational sides, exactly; the limit triangle for n = 3 to 200 |
| Section 3: local minimum of F/P^2, the scaling, (4), (5), (6), (7), (8) | re-derived. The tilt of the line v_1 v_2 is of second order; the distance in (7) is a s_1 - d c_1; the Euler identity gives 1 + c_j for each corner, with <= for v_1, v_2 by 2d <= s_i | gradients by sympy; 1415 critical points of F/P^2 found by Newton's method for k = 4, 5, 6 and m = 0, 1, 2, 3, 5: all satisfy (5), (6), (7), all have P <= Q <= 4 and F/P^2 >= 1/8 |
| Section 4: (9), the list for m = 0 | re-derived, each of p = 0, 1, 2, 3, >= 4. Q = 4 is reached (p = 2, k = 4: every rhombus has S = 1/8) | all solutions for k < 400 |
| Section 4: m > 0, (10), the list | re-derived, each of p = 0, 1 (N = 0, 1, 2, >= 3), 2 (M = 2, 3), 3, >= 4. For p = 3 the inequality (10) alone fails, and the separate argument with (7) is needed and is right: G > pi forces theta_1 = theta_2, then sin x <= sin(3x/2) < 0.7072 against sin x > 0.866 | (10) on a grid for M < 60 |
| Equality and sharpness | re-derived: e = y(n-1)^2/(n(n+1)) > y/n exactly for n >= 4, so H is the only nearest boundary point and the extra points were there before they were moved | integer polygons for n = 3 to 40 come within 10^-12 of the bound and never go below; a descent over D for n = 3 to 8 ends at ratio 1.0000000 |
| Theorem 2, squares | re-derived: the largest eigenvalue of the cycle is 4 or 4 cos^2(pi/(2n)); both equality examples | eigenvalues for n < 80; examples |
| Theorem 2, distances | re-derived: at most 2 min(j, n-j) sides and exactly j(n-j) segments cross a point; the projection step; the equality example | 8660 configurations of integers on a line, exactly; random points in dimensions 1, 2, 3, 5 |

**Errors and gaps.** No error in the argument. Nothing was changed in PROOF.md or in the record.

1. PROOF.md, section 1, "Up to translation D is compact: the hull, its perimeter and the property of lying on the boundary behave continuously under limits." This is asserted in one sentence. It is true; the three reasons are in the first row of the table. The whole proof rests on this minimum.
2. PROOF.md, the sentence after Theorem 2, "A. Dumitrescu ... has 1/8 <= t(n) <= 1/4 + o(1)". The paper has more than that (I opened it): its Introduction has the example with value exactly 1/4 for even n, and the Remark after the proof of its Theorem 3 has, for odd n, the thrackle on n points of a circle with
   value exactly 1/(4 cos^2(pi/(2n))). That thrackle is the star polygon of section 5. So both equality examples for t(n) are in that paper, as is the example for s(n) with n odd (its Theorem 1); what Theorem 2 adds to it are the lower bounds for t(n), and for s(n) with n odd. The sentence in RESULT.md "They sharpen Theorems 1 and 3 of arXiv:0912.3929" is right for the lower bounds.
3. STATEMENT.md, "What is known": the bound n/(2 pi^2) is given as "Novotny 2009 ... as quoted by Dumitrescu". The text of arXiv:0912.3929v4 has no such bound. It cites Novotny 2009 for the example with n/8 only, and Januszewski 2011 for 2n/(3 pi^2).
4. `claims.toml`, claim `lower_bound`, and the `claim` in `status.toml`: "none with equality other than the equilateral triangle" is true for strictly convex polygons only. With an angle of 180 degrees allowed, n = 4 has equality, as Theorem 1 itself says.
5. `verify.py`, check 3, tests 8nT >= (n^2 - 1)(P + n/10^30)^2, which is a little more than Theorem 1. A triangle that the theorem allows, with corners (-5·10^39, 0), (5·10^39, 0), (0, isqrt(75·10^78)), is refused with the message "contradicts PROOF.md, Theorem 1" (I ran it). The script can only refuse too much here, so
   what it accepts is still right.

`verify.py` uses integers only; the perimeter is enclosed by integer square roots, and the test of strict convexity is right. It checks the claim `close_polygons`; the other two claims are the written proof.

Source: G. Larcher, F. Pillichshammer, Amer. Math. Monthly 115 (2008), was opened by the helper only (a copy at users.fmf.uni-lj.si): the definition of T_n, Theorem 4 and open problem 1 on p. 354 match STATEMENT.md. Not opened by the reviewer: the papers of Novotny and Januszewski in Geombinatorics, among them the
paper of 2012 that STATEMENT.md names as possibly having the extremal example.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/polygon_squared_distances_fable_check.py` | 7 blocks, no failure | 38 s |
| `verify.py` on seven wrong records of mine: apex 10 per cent higher, margin 10^-10, corners clockwise, a float, a corner missing, the 3-4-5 triangle for n = 3, and the triangle of point 5 | all refused; the last one wrongly, see point 5 | |
| `verify.py` on an unchanged copy | accepted | |

The program imports nothing from the repository. Its exact parts use fractions; the search for critical points and the descents use floating point, so they are tests of the written proof, not proofs.

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. Not checked: critical points for k >= 7 by program (the hand argument covers every k); the contents of the control files.

## Dead ends

- Estimates by projections give constants of the form (const)/pi^2 and miss the best one; the earlier bounds are of this kind.
