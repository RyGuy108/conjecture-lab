# Result: the geometric median is not the only anonymous, neutral and Maskin monotonic rule

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Is the geometric median the only rule with the three axioms? For dimension d >= 2:

| Agents | Answer | Where |
| --- | --- | --- |
| n = 3 | yes | Brady and Chambers 2017 |
| odd n >= 5 | **no**, for every d >= 2 | PROOF.md, Theorem 1 |
| n = 4 | yes at every profile that is not on a line, among set-valued rules that give one point there | Theorem 2 |
| even n >= 6 | no, among the same kind of rules | Theorem 1 |
| even n, one point at every profile | there is no such rule at all | Theorem 3(b) |

- For n >= 5 the other rule lets agent i pull towards the ideal point z_i with a force w_i, which depends only on the directions in which all agents pull. It is also continuous, commutes with similarities, stays in the convex hull of the ideal points, and chooses a point where more than half of the agents stand. So these further properties do not single out the geometric median either.
- On a line the median is the only rule for odd n (Theorem 3(a)).
- The conjecture for set-valued rules (p. 55-56 of the source) fails as it is stated for every n >= 3 and d >= 2, for the simple reason that the set of all ideal points is a rule with the three axioms (Theorem 4). The authors may have had a stronger axiom in mind. Theorem 1 for even n >= 6 is the more serious answer: there the rule gives one point at each profile that is not on a line, and it is not always the geometric median.
- **By program, in CI:** twelve profiles with whole-number coordinates, with 5 to 12 agents in a plane and 5 and 6 agents in dimension 3 and 4, where the rule does not choose the geometric median.

Every claim is at novelty level `none` (STATEMENT.md lists what was not read).

**How far the two rules are apart.** The proof needs a small number eps. Then the two outcomes are very close. For the five directions with cosines 1, 1/4, 1/4, -3/4, -3/4 the geometric median is 0, and the program finds:

| eps | outcome | status |
| --- | --- | --- |
| 1/200 | (-1.0e-9, 0) | near the size that Lemma 1 allows, if K is close to the largest ratio seen in tests, 2.3 |
| 1000 | (-2.0e-4, 0) | one outcome not proved |
| 100000 | (-8.4e-3, 0) | one outcome not proved |

In tests with such large eps (120 profiles, 4 starting points each) only one outcome was ever found; some runs did not converge and say nothing. That is an observation, not a claim.

## How it was checked

Python 3.13 on a cloud machine, 2027-01-01.

| What | Command | Time |
| --- | --- | --- |
| Twelve profiles, exact | `uv run python problems/geometric_median_uniqueness/verify.py` | under 1 s |
| Writing that record | `uv run python problems/geometric_median_uniqueness/search.py` | 2 s |
| The steps of the proof on examples, mostly in floating point | `uv run python problems/geometric_median_uniqueness/check_lemmas.py` | 6 s |
| Eleven wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 6 good, 25 bad | `uv run conjecture-lab check` | |

Before the folder was made, separate programs looked for a second outcome from many starting points (60 profiles for each of (n, d) = (5, 2), (5, 3), (6, 2), (7, 3), 24 starts) and tested Lemma 1 on 24000 random inputs. They found no failure. The proof was written by account A and read again line by line on the same model; that reading led to three clearer passages (the centroid in Step A, the density argument at the end of section 6, the scope of the statement for n = 4) and changed no statement.

## Review

### Review by account D, 2027-01-01 (correctness only; Theorems 1 to 4 hold)

**Reviewer.** Model claude-fable-5-2. I did not write any part of this folder. No sub-agents were used.

**Commit read.** 8015eaca32bb3d618c147881fb3cf48c8e117063. The folder in checkout main15 was identical to it at the start (HEAD 43246c66) and at the end (HEAD 84f0e8aa) of the review (`git diff --quiet 8015eaca HEAD -- problems/geometric_median_uniqueness`).

**Verdict.** PROOF.md holds: Theorem 1, Theorem 2, Theorem 3 (a) and (b), Theorem 4, with Lemmas 1 to 5. I found no false step and no gap that a theorem needs. There are five wording points (below). The statement agrees with the source as far as I could open it. I did not judge novelty.

**What I re-derived, place by place.** "Re-derived" means I worked the step through myself. The program is `geometric_median_uniqueness_fable_own.py` (3587 checks, 0 failed, 26 s). It imports nothing from `problems/`.

| Place in the proof | By hand | By program |
| --- | --- | --- |
| Axioms and domain against the source | Compared with the thesis (Axioms 2.2.1 to 2.2.3, Lemma 2.3.1, p. 40, p. 55-56) and with the authors' preprint. Same: X = R^d for any d, a rule is a map from all profiles to one point, agents may share a point, n odd is assumed, neutrality is for all distance-preserving maps, Maskin monotonicity is with upper contour sets {y : \|y - z_i\| <= \|x - z_i\|}. I re-derived Lemma 2.3.1: a closed ball through x lies in another closed ball through x exactly when its centre is on the segment from the other centre to x; this covers z'_i = x and z_i = x. | none |
| (1), the two standard facts of section 0 | read only | used (the program's geometric median is the case eps = 0) |
| Section 1, anonymity, neutrality, similarities | re-derived | 23 profiles (n = 5, 6, 7; d = 2, 3), each with one random permutation, one random isometry (rotation, reflection, translation) and one scaling; the outcome is solved again from scratch and agrees to 1e-30 |
| Section 1, Maskin monotonicity | re-derived, at every profile: an agent moved onto x gets the whole unit ball, which contains the old vector; a collinear image has phi = GM, which contains x; for odd n the rule is single-valued there | the same 23 profiles, 3 images each: inner points of the segments, agents not moved, and one or several agents moved exactly onto x; solved again from scratch, equal to 1e-30 |
| Section 1, convex hull | re-derived | none |
| Section 1, collinear profiles | re-derived, with the cases "all agents at one point" and "at most one agent away from x" | 6 exactly collinear profiles (n = 5, 6, 7; d = 2, 3): the middle point for odd n, a point of the middle segment for n = 6; all agents at one point |
| Section 1, majorities | re-derived (needs m >= 2, true since n >= 5) | 3 profiles |
| Lemma 1, (3) | re-derived. I also derived an explicit constant: \|grad_{p_i} s_ik\| = 2\|p_k\| sqrt(s_ik), \|sum a_l p_l\| <= n^2 and the norm of its derivative is at most 5n, so K = 4n^2(n-1) + 5n works for every d | exact (Fraction, derivatives by dual numbers): 576 matrices B_i for n = 3 to 6, d = 2, 3, with zero vectors, parallel and nearly parallel pairs; B_i = 0 exactly when two vectors are dependent |
| Lemma 1, N, (4), (5), conclusion | re-derived, also for s = 0 (then N M = T) and for ties in t | exact, with K as above and eps = 1/(16 n K): 82 cases, t over more than 12 orders of magnitude; s = s_12 was exactly 0 in 23 and below 1e-6 in 16; \|N\| <= 2, det N > 0, (4), (5), sym(N M) >= T/2, det M >= 0 |
| Lemma 2 | re-derived (derivative, det M > 0, degree 1, one zero) | -Df = M to 45 digits at 24 points; det M > 0 at these and at 60 more points next to agents with lambda down to 1e-12; 8 cases with c != 0, Newton from 4 starts: every run that converged gave the same solution |
| Lemma 3, existence | re-derived | the program's solver is this construction (lambda to 0, then a polish of the unsmoothed equation) |
| Lemma 3, uniqueness | re-derived: the formula for z_i^lambda, the shell W, the bounds that do not depend on lambda (also with agents at x or x'), the length argument | only through the statement: at the 23 profiles every ideal point was tested as an outcome and Newton was started from 3 random points (42 of 69 runs converged); always one outcome |
| Continuity | re-derived | none |
| Lemma 4 | re-derived | exact: the general identity on 36 sets of rational unit vectors; the scaled form on 8 own examples in the hexagonal lattice |
| Lemma 5 | re-derived, n = 5 and n = 6 separately (n = 6: S_3 = 24 c_1 c_2 c_3) | exact: the three formulas on 25 sets; an explicit rational point for each n = 5 to 14; from the unit vectors themselves in 60 digits |
| Section 5, examples and the case cos = 1/4, -3/4 | recomputed | exact: 8680, 8506, 4250, 5704, 8422; both weighted sums; S_2 = -1/2, S_3 = 3/4 |
| "Why n >= 5" | re-derived | exact: all a_i equal for 3 and for 4 equal-length integer vectors with sum 0. In 60 digits: the rule of (2) for n = 3 and n = 4 equals the geometric median at 24 profiles, as Brady and Chambers and Theorem 2 require |
| Theorem 2, Step A | re-derived | exact on integer quadruples of squared length 50, 66, 98: the three equalities of products, the three permutations, the mean of y and its images is 0 |
| Theorem 2, Step B | re-derived: Case 1 (it does not use GM(Z) != {y}; consistent, since the geometric median cannot see two agents in one direction at a non-collinear profile), Case 2 (m >= 3; Omega for m = 3 and m = 4; codimension 2; the index k is constant; sigma_k tends to -3 v_k) | exact: the criterion 1/r_k = alpha_k/r_i + beta_k/r_j on 120 cases, collinear and not |
| Theorem 3 (a), (b) | re-derived | exact: the counts, the symmetric profile, the median |
| Theorem 4 | re-derived | exact: the rule of all ideal points is monotonic; regular n-gons for n = 3 to 12 |
| RESULT.md, table for larger eps | not a proof step | reproduced: -1.003e-9, -1.979e-4, -8.384e-3 (each within 0.2 per cent); for the eps that I can justify, 1/34000, the outcome is (-5.90e-12, 0) |

The rule differs from the geometric median at 11 of the random profiles by 2.1e-32 to 4.1e-13, each time equal to the first-order prediction T_0^{-1} eps G(u) within 0.1 per cent.

**Wrong variants in my program, all noticed (11).** chi with first powers of s_jk (then (3) fails); weights without chi (det M < 0 for two close agents in nearly opposite directions, exact); Lemma 4 with 1/2; n = 4 in Lemma 5; "all a_i equal" for five vectors; the collinearity criterion with r in place of 1/r; the mean on a line and in the plane as a Maskin monotonic rule; weights that depend on distances; a fixed vector added to the forces (not neutral); the geometric median as "different from the geometric median".

**What I only read.** The two standard facts on the geometric median in section 0. check_lemmas.py and search.py (I ran check_lemmas.py; I did not check its code line by line). The literature record of STATEMENT.md.

**What I did not check.** Novelty and prior art. The journal pages of the source (not opened). `make check` and `conjecture-lab check` for the whole repository (I ran only this folder's scripts). The separate programs that RESULT.md says were run before the folder was made. Uniqueness of the outcome for eps larger than the proof allows (the folder does not claim it). Continuity and the convex hull by program. There is no Lean statement.

**Sources opened (2027-01-01).**
- R. L. Brady, thesis, UC San Diego 2016, https://escholarship.org/uc/item/8fj6j7mr, chapter 2: model, Axioms 2.2.1 to 2.2.3, Lemma 2.3.1, p. 40, conclusion p. 55-56. The quotes in STATEMENT.md are exact.
- R. L. Brady, C. P. Chambers, "A spatial analogue of May's theorem", preprint from the second author's page (file Mays_7-6-15.pdf), all 13 pages.
- Crossref records of both DOIs (titles, volumes, pages only).
- Not opened: the journal article itself, and every other work listed in STATEMENT.md.

**Wrong records of my own for verify.py.** 28 wrong records, all refused (exit 1); 2 good records of my own search (n = 5 to 12, and one with coordinates turned), both accepted. The wrong ones: weighted sum off by one, negated, doubled, as floats, one coordinate short; one voter negated; two coordinates of one voter exchanged; floats equal to the integers; exponent notation; NaN; a boolean; six permutations of (2, 3, -5), which balance, with weighted sum 0 and with a made-up one; an opposite pair with sum 0; two equal triangles (agents in pairs at one place); sum 0 with unequal lengths; four voters; five voters on a line; dimension 1; a good entry followed by a bad one; an entry that is a list; a record that is an object; coordinates above the limit; ragged rows; an extra key; a key twice; a file cut off; an empty file. The folder's own controls: 6 good accepted, 25 bad refused. The four-dimensional records have rank 4 and the two "dimension 3" records rank 3, so the printed kinds are right.

**Errors, gaps and wording points.** No error and no gap. Wording points:

1. RESULT.md, "How far the two rules are apart": the row "eps = 1/200, near the size that Lemma 1 allows, if K is close to the largest ratio seen in tests, 2.3" holds at most for small d. K depends on d. For n = d = 5 an orthonormal frame has all s_jk = 1 and \|B_1 p_1\|^2 = 1465 exactly, so K >= 38.27 and Lemma 1 allows at most eps = 1/3062 there (exact, in my program). In a side run that is not in my program, a short search in floating point gave a ratio of 2.90 for (n, d) = (5, 3), above 2.3, and at most 0.005 for (5, 2). No theorem uses this row.
2. PROOF.md section 0 and RESULT.md call the statement on set-valued rules a conjecture of "they" and of "the source". I found it in the thesis (p. 56) only. The preprint of 2015 ends differently: it says the question is open for more than three agents and that "multi-valued concepts would need to be admitted". So these places should say "thesis version", as status.toml does, until the journal text is read. The reading of "natural counterparts" that Theorem 4 uses agrees with both remarks the thesis makes there: the convex hull rule has the three axioms under it, and monotonicity with neutrality no longer gives Pareto efficiency (the rule that always gives all of R^d).
3. STATEMENT.md, source line: Crossref has the article twice, 47(1) (2016) 127-139 and 49(3-4) (2017) 657-669. The authors' page cites the first. STATEMENT.md names both DOIs; the pages of the first could be added.
4. PROOF.md section 0 uses two standard facts without a citation (one geometric median off a line or for odd n; continuity). The source cites Haldane, Biometrika 35 (1948) 414-417 for the first (citation taken from the source, not opened by me). Continuity of g(r) in Theorem 2, Case 2 is stated but not needed: the sets of r with \|sigma_k(r)\| < 1 are open because sigma_k is continuous.
5. PROOF.md section 9, "Besides the cited result for n = 3": no proof in the file uses that result. It is only compared with.

A remark, not a point: Lemma 1 could name the constant K = 4n^2(n-1) + 5n (derivation in the table). It does not depend on d. The proof needs only that some K exists.

**Commands, outcome, run time** (from checkout main15, 2027-01-01, Python 3.13.18, mpmath 1.3.0):

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python problems/geometric_median_uniqueness/verify.py` | exit 0, prints the claim with the 12 kinds | under 1 s |
| the same on each file of `controls/verify/good` and `bad` | 6 accepted, 25 refused | under 1 s each |
| `uv run --no-sync python problems/geometric_median_uniqueness/check_lemmas.py` | exit 0, sections 1 to 7 ok | 6 s |
| `... check_lemmas.py --self-test` | 11 noticed | under 1 s |
| `uv run --no-sync python -m pytest -q -p no:cacheprovider problems/geometric_median_uniqueness/test_problem.py` | 35 passed | 9 s |
| `uv run --no-sync python <out>/geometric_median_uniqueness_fable_own.py` | 3587 checks, 0 failed, exit 0 | 26 s |
| `... geometric_median_uniqueness_fable_own.py --records <out>/wrong_records`, then verify.py on each file | 28 refused, 2 accepted, as expected (`wrong_records_outcome.txt`) | under 1 s each |

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/geometric_median_uniqueness_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to 8015eaca32bb3d618c147881fb3cf48c8e117063, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- **Plain weights.** A weight for each agent that depends only on the direction pattern keeps the axioms for free, but w_i = 1 + eps a_i without the factor chi is not enough for the proof: when two agents are much closer to x than the others and lie in nearly parallel directions, the main matrix is nearly singular in this direction, and a fixed perturbation can outweigh it. The factor chi makes the perturbation smaller than what is left.
- **n = 4 with the same construction** gives the geometric median again. The symmetry of four unit vectors with sum 0 explains it and led to Theorem 2.

## What stays open

- Which further axiom singles out the geometric median for a fixed number of agents. With a variable number of agents Brady and Chambers (2015) have such a list.
- All rules with the three axioms for n >= 5, and whether the distance between the outcome of such a rule and the geometric median can be large.
- For even n, rules whose value off the line has more than one point.
