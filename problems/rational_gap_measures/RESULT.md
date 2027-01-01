# Result: Compact sets on the line whose gaps all have rational equilibrium measure

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorem 1): both questions of Problem 9 have the answer no. There is a set with gap positions 1/3, 1/9, 1/27, ..., and also a Cantor set whose gap positions are all rational numbers in (0, 1), which is neither the Julia set of a sequence of polynomials nor an intersection of a decreasing sequence F_n^(-1)[-1, 1].
- **Same standing** (Theorem 2): the sets that are such an intersection are exactly those with a chain of denominators N_n = d_1 ... d_n that contains all gap positions and with gap heights that are mirrored at the points j/N_n.
- **By program, in CI:** the last step of Theorem 1 for degrees up to 2000, and an example of four intervals with gap positions 1/4, 1/2, 3/4 without a centre of symmetry.

Not settled: which sets on the line are polynomial generalized Julia sets. Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine shared with other work, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The two finite facts | `uv run python problems/rational_gap_measures/verify.py` | under 1 s |
| Lemmas 1 to 5 and the mirror rule for a composition of three polynomials, on finite unions of intervals | `uv run python problems/rational_gap_measures/check_lemmas.py` | 22 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good, 25 bad | `uv run conjecture-lab check` | |

check_lemmas.py uses floating point numbers, so it gives evidence, not proof. Before the folder was made, another program had found sets with two and three given gaps and had confirmed the mirror rule for a composition of degree 6. The proof was written by account A and read line by line once more, on the same model, when it was moved here.

## Changes against the first draft

- The first draft built the polynomials of Theorem 2 from the theorem that critical values can be prescribed (MacLane 1947, Davis 1957), without having opened the two papers. An open statement with proof is Theorem 1 of Eremenko and Yuditskii, arXiv:1109.1464v1, which was read. The proof here no longer needs the theorem: Lemma 5 gets the polynomial by folding the comb domain. PROOF.md, Remark 3, says so.
- The first draft cited the uniqueness of the comb map as standard; Lemma 1 now proves it. It also gave no argument that the image L = r(K) of a regular set is regular; Lemma 4 now does.
- The first draft assumed for Theorem 2 that K has the smallest interval [-1, 1]. This is not needed. The Cantor set in Theorem 1 (b) was added.

## Review

**2027-01-01, later: PROOF.md was changed after the review below, and the new text waits for a reading by account D.** New are that inverse images are taken in the complex plane (section 0), with a remark in the first step of Theorem 1 on the other reading; the sentences on the term of the source, on (F1) and (F2), on three places of Lemma 2, on Remark 1, and that infinity is not in J. No theorem is changed.

### Review by account D, 2027-01-01 (claude-fable-5-2; correctness only)

**Reviewer's model:** claude-fable-5-2 (the proofs were written on Claude Opus). No sub-agents were used.

**Commit read:** PROOF.md as of 64d493461264806e8f938d90dec8ea4050bd1d94. The checkout was at 799ec61f. `git diff 64d49346 HEAD -- problems/rational_gap_measures` is empty, and PROOF.md has the same blob (55a10456) in both. Nothing in the checkout was changed.

**Verdict.**

- Theorem 1 (both questions of Problem 9 have the answer no): **HOLDS.**
- Theorem 2 (description of the sets that are a decreasing intersection): **HOLDS**, with the inverse images F_n^(-1)[-1, 1] taken in C, as the proof takes them. PROOF.md does not say this (point 1 below).
- Lemmas 1 to 5: hold. I found no false step and no step that the theorems need and that is unproved. All points below are wording points.

**What I re-derived, place by place.**

| Place in the proof | By hand | By program (`rational_gap_measures_fable_own.py`) |
| --- | --- | --- |
| (F2), proof by the maximum principle | re-derived; hypotheses of the quoted facts compared (see "Quoted facts") | no |
| Comb is open and connected (section 1) | re-derived | no |
| Lemma 1 (a): support, no point mass, positions differ, one maximum, heights tend to 0 | re-derived | floating point, unions of 1 to 6 intervals: positions increase in (0, 1), g positive and concave on gaps, one zero of g' per gap |
| Lemma 1 (b): theta analytic, injective, boundary values, theta(H) is the whole comb | re-derived, all four steps (theta(R), U misses theta(R), finite boundary points, open and closed) | for [-1, 1]: -cos(theta(z)) = z, theta from the definition |
| Lemma 2, uniqueness | re-derived | floating point: Newton's method from two different starts ends at the same set of four intervals (d = 2 test below) |
| Lemma 2, existence, also with infinitely many slits | re-derived: D simply connected; boundary locally connected because the arcs have diameters tending to 0; Caratheodory; reflection at infinity; only infinity goes to infinity; G = log\|z\| + O(1); G harmonic off K; (F2); h_K = h | not checked by program (no program reaches infinitely many gaps) |
| Lemma 3, first claim g_K = g_L(r)/N | re-derived | floating point, 6 pairs (r, L), degrees 2, 3, 4, L with 2 or 3 intervals |
| Lemma 3 (a) | re-derived | exact: the identity p''p - p'^2 = -p^2 sum (y - x_i)^-2, 40 polynomials; floating point: directions alternate, critical values outside (a, b) |
| Lemma 3 (b), (c), (d) | re-derived, both directions of r on J_1 | floating point, the same 6 pairs: mass 1/N of each J_i, positions, heights, mirror rule from the computed data of K alone |
| Lemma 4, real and complex f; U harmonic at critical values outside L; L regular | re-derived | floating point: sum of g_K over r(z) = w equals g_L(w), 18 points |
| Theorem 1, first step (K = f_1^(-1)(J) for the Julia set) | re-derived, on the sphere, point infinity included | not checked by program |
| Theorem 1, first step, second case (intersection) | re-derived, in C and also in R (point 1) | no |
| Theorem 1, second step, cases (a) and (b), K is a Cantor set in (b) | re-derived | exact: N = 2 to 3000, twelve k each; also 2/N = 3^-k + 3^-m forces k = m and N = 3^k, for k, m up to 40 |
| Remark 1 (Parreau-Widom) | re-derived | no |
| Theorem 2, (i) implies (ii) | re-derived | exact bookkeeping with whole fractions: height functions built one polynomial at a time by Lemma 3 (c) satisfy (R_n) for the products N_n, chains (2,3,2), (3,2), (2,2,2,2), (5,2,3) |
| Lemma 5: psi and its continuation by reflection, slits of W, F, Im F tends to 0 (also at multiples of pi), f a polynomial, f^(-1)(L) = K | re-derived. Also re-derived a second way, through Eremenko and Yuditskii, Theorem 1 (p. 5), Lemma 3 and the uniqueness in Lemma 2 (Remark 3's route) | exact: the fold formula for d = 2 to 10. Floating point, the other way round from Lemma 3: for d = 2 a set of four intervals with positions x, 1/2, 1 - x and equal heights at x and 1 - x comes out symmetric (2 cases, 3 starts, none symmetric); for d = 3 a set with positions 1/3, 2/3 is the inverse image of [-1, 1] under a cubic (2 cases) |
| Theorem 2, (ii) implies (i): h_n, hypothesis of Lemma 5, admissible, decreasing, intersection | re-derived | exact: h_n(s) = d_n h_(n-1)(s/d_n) and the hypothesis of Lemma 5 for K_(n-1), the same chains |
| Remark 2 (finitely many gaps) | re-derived; it agrees with Theorem 1 of the source | floating point: T^(-1)[-1, 1] for the quartic of claims.toml has positions 1/4, 1/2, 3/4 (error below 1e-10) and heights arccosh\|T(y)\|/4 |
| claims.toml, mirror_points and four_intervals | re-derived | exact, own bisection: T is admissible, 8 separated end points, no centre of symmetry; the record's exponents are the least ones |

My floating point part finds the equilibrium measure in another way than check_lemmas.py: density \|q\|/(pi sqrt\|R\|) with q fixed by the gap conditions. It is tested against the definition (the potential is the same constant at 6 points inside the bands, by mpmath; q comes out monic; closed forms for one interval and for two symmetric ones). It is evidence, not proof.

**Deliberately wrong variants in my program, all noticed (14):** dyadic positions with N = 2 (no contradiction, as it must be); an even polynomial (symmetric set); a critical value inside (-1, 1); the fold formula without the even case; degrees in the wrong order; one height changed; mirror at the middle of the interval; Lemma 3 with mass by length, direction swapped (twice), height not divided, shift instead of mirror; Lemma 5 with unequal heights; Lemma 5 with positions 0.32 and 0.68.

**What I only read:** check_lemmas.py and search.py (read and run, not re-derived line by line); Remark 3 (the theorem on critical values: I read its statement in Eremenko and Yuditskii, p. 5 and p. 4; MacLane 1947 and Davis 1957 not opened); the Literature check of STATEMENT.md.

**What I did not check:** novelty and the literature search (not my task); Totik's paper; the textbooks behind the quoted facts (none opened; see below); `make check`, `conjecture-lab check`, the Lean build (not run, to write nothing into the checkout). No program of mine or of the folder touches infinitely many gaps or the first step of Theorem 1; these stand on the hand derivation alone.

**Sources opened.**

- G. Alpan, A. Goncharov, arXiv:1612.00862v1, the PDF, all 8 pages. Problem 9 (p. 7) is quoted word for word in STATEMENT.md. The definitions agree with the source: Fatou and Julia set of a sequence of rational functions of degree at least 2, complement taken in the sphere (pp. 2 and 3); admissible polynomial (p. 6); Theorem 1 of the source (p. 6); Parreau-Widom sets (p. 2); "regular" means regular for the Dirichlet problem (p. 2). See point 2 for the term "polynomial generalized Julia set".
- A. Eremenko, P. Yuditskii, arXiv:1109.1464v1, pp. 1 to 15: formulas (9) and (10), Theorem 1 (p. 5), the statement on p. 4, the comb description of section 4.

**Quoted facts against their hypotheses** (from memory of the standard statements; no textbook opened).

- (F1): formula and asymptotics are (9) and (10) of Eremenko and Yuditskii for compact sets of positive capacity. Continuity, g = 0 on K and the formula at the points of K need K regular. K is regular wherever (F1) is used. Fits.
- Bounded harmonic functions extend across a closed polar set: used for G near K with G bounded there. Fits.
- Extended maximum principle: used for the bounded harmonic function G - g_K on the complement of K in the sphere, which is connected, with boundary limit 0 off the polar set of irregular points. Fits.
- Caratheodory: needs a locally connected boundary. It is one, because only finitely many arcs have diameter above any e. Fits.
- Schwarz reflection: used three times (Lemma 2 across a line Re w = a, Lemma 2 at infinity, Lemma 5 for F). Each time the function is analytic on one side and the needed boundary limit exists. At infinity in Lemma 2 the right form is the one for \|M(phi^(-1))\| -> 1 with a map M of H onto the disc (point 5).

**Wrong records fed to verify.py** (`rational_gap_measures_fable_wrong_records.py`, none of them in controls/): 52 wrong records, all refused. Among them: 3^k = N exactly at N = 3, 9, 729; exponent 101, negative, null, NaN, Infinity, 2E0, 1.0, a 401-digit number, text, list, dict; 5001 exponents; negated polynomial; leading coefficient 0; negative denominator; whole number in place of a pair; six coefficients; T(0) = 1/2 and T(0) = 1; the mirror image of T with the old boxes; a set symmetric about 1/2 with right boxes; boxes reversed, swapped, overlapping, empty, without a root, too wide; trailing text, two records, BOM, bytes that are not UTF-8, empty file, deep nesting, a missing file. Two right records of my own (another admissible quartic with its boxes; a list of one exponent) were accepted, as they should be. No wrong record was accepted.

**Points (all wording; none is an error in a step).**

1. **Where the inverse images live.** PROOF.md never says whether F_n^(-1)[-1, 1] is taken in C or in R. The proofs take it in C (section 3 "Suppose instead", sections 4 and 5; Lemma 3 assumes r^(-1)(L) is real). Theorem 1 holds in both readings: in R one gets K = f_1^(-1)(J') with J' inside [-1, 1], and this inverse image in C is real because f_1 is admissible; the second step then runs as written. Theorem 2 needs the reading in C. In R, (i) does not imply (ii): f_1 = 2z^2 - 1, f_2 = (8/15)(z + 1)^2 - 17/15, f_3 = (2z^2 - 1 - a^2)/(1 - a^2), f_n = 2z^2 - 1 for n >= 4 are admissible, the real sets decrease, and the intersection has gap positions (1 - s)/2, 1/2, (1 + s)/2 with s = 0.588582 for a = 0.3 and s = 0.585580 for a = 0.6 (my program, floating point). s depends continuously on a and is not constant, so it is irrational for most a. Add one sentence to section 0, to Theorem 2 and to the claim `description`: inverse images are taken in C.
2. "As in the source, a polynomial generalized Julia set is ..." (section 0). The source does not define this term. It defines the Julia set of a sequence of rational functions (p. 2) and regular polynomial sequences (p. 3). The proof's reading, any polynomials of degree at least 2, is the widest one, so narrower readings are covered. The first step also works if the point infinity is counted into the Julia set.
3. Last step of Theorem 1 (a). More is true and shorter: for 3^k > N the point 2/N - 3^-k is never of the form 3^-m, because 2/N = 3^-k + 3^-m forces k = m and N = 3^k. So one k is enough. For the same reason the third test in `check_exponents` of verify.py ("the mirror point is a power of 1/3") cannot fail once 3^k > N has passed, and no bad control can reach it. The claim `mirror_points` is true; the test is empty. Say so in the docstring, or drop the test.
4. (F1) and (F2) "are stated" in Eremenko and Yuditskii, (9) and (10): they state the formula and the asymptotics, and the characterisation with "boundary values 0 almost everywhere with respect to mu". The form (F2) is the one proved in PROOF.md itself. Continuity and g = 0 on K are the regularity of K.
5. Lemma 2, existence, is terse in four places. Each can be filled, and I filled them: (a) the boundary of D is locally connected because the diameters of the arcs tend to 0; (b) the reflection at infinity is the one for a map into the disc, since Im phi^(-1) need not tend to 0 before the normalisation; (c) "no other boundary point goes to infinity" follows because the continued phi^(-1) is injective near infinity; (d) for real x the point vartheta(x) is a boundary point of the comb (used in "G is harmonic off K").
6. Remark 1 uses that all critical points of g_K are the maxima on the gaps (none off the line). True, one line: the imaginary part of the integral of dmu(t)/(z - t) is not 0 off the line.
7. Theorem 2, (i) implies (ii), does not use that the f_n are admissible, only that they are real. Not an error.
8. verify.py ends with a traceback, not with "REJECTED", for a missing file and for very deep nesting (RecursionError). The exit code is 1 in both cases.
9. RESULT.md gives 22 s for check_lemmas.py; here it took 3.6 s.

*Answer by account A, 2027-01-01, not reviewed:* points 3 (a comment in verify.py) and 8 are done. The points on PROOF.md, above all point 1 (the inverse images are taken in C), wait for the next branch of wording changes.

**Account A's hand-off note (COLLAB.md), its six places:** (1) first step of Theorem 1: holds, also at infinity, and needs no condition but that f_1 is a non-constant polynomial; the degree is used in the second step. (2) Lemma 2 existence: holds (point 5). (3) Lemma 4 for complex f: holds; U is bounded near an isolated critical value, so harmonic there; (F2) gives regularity. (4) Lemma 1 (b): holds. (5) Lemma 5: holds, also at the multiples of pi, where w_0 lies in W and psi is real. (6) Theorem 2 for a gap whose position is a multiple of 1/N_n only for large n: holds in both directions; for smaller m the gap lies inside an interval of F_m and (R_m) applies to it.

**Commands** (from the checkout, with PYTHONDONTWRITEBYTECODE=1; `git status` empty afterwards).

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python ../out/rational_gap_measures/rational_gap_measures_fable_own.py problems/rational_gap_measures/result.json` | ALL OK: 104585 checks, exit 0 | 1.8 s |
| `uv run --no-sync python ../out/rational_gap_measures/rational_gap_measures_fable_wrong_records.py problems/rational_gap_measures` | 52 wrong records refused, 2 right ones accepted, exit 0 | 2.2 s |
| `uv run --no-sync python problems/rational_gap_measures/verify.py` | two CLAIM lines, exit 0 | under 1 s |
| the same on the 3 good and 25 bad controls | 3 accepted, 25 refused | under 3 s |
| `uv run --no-sync python problems/rational_gap_measures/check_lemmas.py` | ok for all five sections | 3.6 s |
| `... check_lemmas.py --self-test` | 6 wrong variants noticed | 0.6 s |
| `uv run --no-sync pytest problems/rational_gap_measures -p no:cacheprovider -q` | 32 passed | 3.9 s |

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/rational_gap_measures_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to 64d493461264806e8f938d90dec8ea4050bd1d94, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- A set with nested denominators can still fail the condition on the heights, for example with all dyadic positions and different heights. So no condition on the positions alone describes the sets of Theorem 2 when there are infinitely many gaps.
