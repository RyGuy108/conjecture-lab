# Result: Existence proofs for numerically found three-body periodic orbits

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Computer-assisted existence proofs, checked by verify.py in exact integer arithmetic, for
**seventeen** equal-mass free-fall periodic orbits of Hristov, Hristova, Dmitrašinović and Tanikawa
(arXiv:2308.16159 and its companion 80-digit tables `sol_80.txt` and `sd_80.txt`). For each seed
(x0, y0, T0) in result.json there are (x, y, T) with |x - x0|, |y - y0| <= 2^-90 and
|T/k - T0/k| <= 2^-90 (k = 2 for the brake test, k = 4 for the reflection tests) such that the
free fall from (x, y) is collision-free, not an equilibrium, and periodic with period T:

| name | source | test | earlier proof found? | every squared pair distance, all time, at least |
|---|---|---|---|---|
| selfdual_1 | Table 2, self-dual 1 | brake at T/2 | yes: control (Takimoto 2026, Euler row 1) | 9/100000 |
| table1_ic2 | Table 1, i.c. 2 (same orbit as i.c. 1) | brake at T/2 | none | 1/2000000000 |
| table1_ic4 | Table 1, i.c. 4 (same orbit as i.c. 3) | brake at T/2 | none | 9/100000000 |
| selfdual_5 | Table 2, self-dual 5 | brake at T/2 | none | 3/100000000 |
| selfdual_4 | Table 2, self-dual 4 | syzygy at T/4 | none | 1/100000000 |
| selfdual_6 | Table 2, self-dual 6 | syzygy at T/4 | none | 7/1000000000 |
| selfdual_7 | Table 2, self-dual 7 | isosceles at T/4 | none | 1/2000000000 |
| sol_15 | `sol_80.txt` row 15 (same orbit as row 14) | brake at T/2 | none | 1/125000000 |
| sol_17 | `sol_80.txt` row 17 (same orbit as row 16) | brake at T/2 | none | 9/100000000 |
| sol_19 | `sol_80.txt` row 19 (same orbit as row 18) | brake at T/2 | none | 7/100000000 |
| selfdual_15 | `sd_80.txt`, self-dual 15 | syzygy at T/4 | none | 9/1000000 |
| selfdual_23 | `sd_80.txt`, self-dual 23 | syzygy at T/4 | none | 1/100000 |
| selfdual_24 | `sd_80.txt`, self-dual 24 | syzygy at T/4 | none | 1/100000000 |
| selfdual_29 | `sd_80.txt`, self-dual 29 | syzygy at T/4 | none | 1/100000 |
| selfdual_33 | `sd_80.txt`, self-dual 33 | syzygy at T/4 | none | 9/1000000000 |
| selfdual_43 | `sd_80.txt`, self-dual 43 | syzygy at T/4 | none | 1/100000 |
| selfdual_47 | `sd_80.txt`, self-dual 47 | syzygy at T/4 | none | 3/500000000 |

Round 2026-12-21 (account C) added ten more orbits (`sol_15`, `sol_17`, `sol_19`, and
`selfdual_15`, `23`, `24`, `29`, `33`, `43`, `47`), accelerated the exact-integer Taylor
convolution inner loops in `verify.py` (`selfdual_1` took about 30 s on 18 December and about 20 s after this round), re-verified all 17 orbits within the 10-minute limit, and added the `isosceles_12`
reflection test (body 3 on the symmetry axis, swapping bodies 1 and 2; tested in `test_problem.py`
and bad control `selfdual_1_isosceles_12.json`). A follow-up pass on 2026-12-21 (session
`2026-12-21-verify-speedup.md`) made `verify.py` 1.10 to 1.22 times faster with byte-for-byte identical
output across all 48 recorded and control runs (pruning unused top variational slices `H_w[K+1]`
and `H_x[K]` and unused `pgx/pgy` force terms, reusing `W`'s `k = 0` evaluation and `xx, yy`
self-convolutions in `Bser`, direct `force(y)`, pre-classified `fundamental` rows, dyadic-shift
polynomial evaluation, and block `matmul(Pw, Mb)`).

Self-dual 5 is also certified by the syzygy test at T/4 (good control
controls/verify/good/selfdual_5_syzygy.json), a second route to the same orbit; self-dual 15 is
also recorded as good control `controls/verify/good/selfdual_15_syzygy.json`.

"None" means: not among the orbits certified in the sources listed in
STATEMENT.md (searched 2026-12-18, 2026-12-20, 2026-12-21 and 2026-12-24; the files of Zenodo 25450358 are
restricted, so an overlap with them is not excluded); MathSciNet, zbMATH and a full
cross-match of sol_80.txt against the certified records' files were not searched. Nothing
is claimed about uniqueness or stability; for the least period see Second proof below. The reflection lemma (step 1'
below) was added on 2026-12-20 (extended with `isosceles_12` on 2026-12-21) and re-derived in the reviews of
2026-12-22 (Review).

## How it was checked

`uv run python problems/three_body_orbit_proofs/verify.py problems/three_body_orbit_proofs/result.json all`
re-runs every proof from the seeds and parameters in result.json (in parallel, one process
per orbit; under 1 to about 5 minutes per orbit on one core of the 4-core machine used here). CI runs the recorded result in eight parts, each in one process, so that every run stays well inside
`conjecture-lab check`'s 600 s limit per run when four runs share the runner:
`verify.py` with no arguments checks selfdual_1, table1_ic2 and table1_ic4, and
`verify_selfdual_4.py` ... `verify_selfdual_7.py` check one orbit each, and `verify_sol_15_19.py`,
`verify_selfdual_15_29.py` and `verify_selfdual_33_47.py` the other ten (all symbolic links to verify.py, listed in
status.toml), chosen by the name the script runs under (verify.py's
PARTS). Each part run first checks that PARTS assigns every recorded orbit to exactly one
part, and test_problem.py checks that status.toml lists every part. The part scripts' own
controls (controls/verify_selfdual_*/) are copies of verify.py's cheap ones. Measured
2026-12-21, before the split into eight parts, with all 32 runs of that time four at a time on the 4-core machine: verify.py
282 s, verify_selfdual_5.py 284 s, verify_selfdual_6.py 187 s, verify_selfdual_4.py 163 s,
verify_selfdual_7.py 141 s, every control under 130 s (wall time, about equal to CPU
time); every good control accepted and every bad one rejected. (Until
2026-12-21 a single run checked all seven orbits in parallel and timed out under CI load.
The interval dot products in taylor, fundamental, matmul and matvec were then rewritten as
one loop each, dot and dot_w, with the sign cases of each product split finer than in mul;
each case still takes the exact minimum and maximum of the endpoint products and rounds
each product as mul does, so the integers are exactly those of the old per-term mul and
add. test_problem.py checks this on random intervals; separately, taylor, fundamental,
matmul and matvec gave identical output to the old code on random inputs, and the whole
proof of selfdual_1 gave the identical step count, distance bound and inclusion ratio.
About 30% less CPU time.)
`search.py` chooses the parameters:
`uv run python problems/three_body_orbit_proofs/search.py selfdual_1 table1_ic2 table1_ic4 selfdual_5`
(2026-12-18) and `... search.py selfdual_4`, `selfdual_6`, `selfdual_7` (2026-12-20, one
seed per run so one core is used; the outputs were merged into result.json). Seeds in
search.py's SYMMETRY table use the reflection test at T/4, the others the brake test at T/2.

The argument, as verify.py implements it:

1. **Brake lemma.** Total linear and angular momentum vanish for all time (zero initial
   velocities, centre-of-mass frame). Suppose the motion is collision-free on [0, tau] and
   at time tau three of (v1x, v1y, v2x, v2y) vanish while the coefficient of the fourth in
   the angular momentum is nonzero. Then the angular momentum forces the fourth to vanish,
   and linear momentum gives v3 = 0, so all velocities vanish at tau. The equations are
   reversible, so q(tau + s) = q(tau - s); hence q(2 tau) = q(0) with zero velocities, and
   the motion is periodic with period 2 tau, collision-free for all time, and is not an
   equilibrium because the initial acceleration is nonzero (checked).
1'. **Reflection lemma** (self-dual 4, 6, 7, 15, 23, 24, 29, 33, 43, 47). Let S be the reflection of the plane in a
   line through the centre of mass (the origin of the frame used), and P either the
   identity ("syzygy") or the swap of bodies 2 and 3 ("isosceles"; or of 1 and 2, "isosceles_12",
   used only in a control); since the masses are
   equal, PS maps solutions of Newton's equations to solutions, and so does
   q(t) -> PS q(c - t) for any constant c (reversibility). Suppose the motion is
   collision-free on [0, s] and its state at time s is fixed by the reversing symmetry,
   PS q(s) = q(s) and -PS v(s) = v(s). Then q~(t) = PS q(2s - t) is a solution with the
   same state at time s, so by uniqueness q(t) = PS q(2s - t) wherever both sides are
   defined; this extends the motion collision-free to [0, 2s], and
   v(2s) = -PS v(0) = 0. All velocities vanish at 2s, so step 1's time reversal at 2s gives
   period 4s, collision-free for all time. In coordinates (q3 = -q1 - q2, v3 = -v1 - v2):
   - syzygy: q1 x q2 = 0, v1 . (q1 - q2) = 0, v2 . (q1 - q2) = 0. The first says all three
     bodies lie on a line l through the origin; q1 - q2 is a nonzero vector along l
     (collisions are excluded), so the other two say every velocity is perpendicular to l.
     That is exactly S q_i = q_i, -S v_i = v_i with S the reflection in l.
   - isosceles: q1 . (q1 + 2 q2) = 0, v1 . q1 = 0, q1 x (v1 + 2 v2) = 0, with q1 != 0
     (checked on the final box). With l the line through q1: q2 - q3 = q1 + 2 q2 is
     perpendicular to l and q2 + q3 = -q1 lies on l, so q3 = S q2; v1 is perpendicular to
     l, so -S v1 = v1; v2 - v3 = v1 + 2 v2 is parallel to l and (v2 + v3) . q1 = -v1 . q1 = 0,
     so v3 = -S v2. That is exactly PS q = q, -PS v = v.
   test_problem.py checks on random exact states that both sets of conditions vanish on
   states built to be fixed and not on generic states, and that the gradients verify.py
   uses are exact. This is the standard reversing-symmetry argument for symmetric periodic
   orbits. Hristov et al. (arXiv:2308.16159, Sect. 3.4, read 2026-12-20) describe exactly
   these symmetries for self-dual orbits 4-7: reflection in a line, with the bodies in
   syzygy on the axis at T/4 for 4, 5, 6 (mass labels fixed) and, for 7 (labels 2 and 3
   swapped), body 1 on the axis and bodies 2, 3 mirror images at T/4; they credit the
   symmetry to Montgomery, "Dropping bodies", Math. Intelligencer (2023) (cited there, not
   opened here). Their description is numerical; the proof above is self-contained and
   does not rely on a citation.
2. **Validated flow.** Fixed-point interval arithmetic on Python integers (precision 2^-192), every operation rounded outward. Each Taylor step (order 24 or 28) first finds a
   box W with X + [0, h] f(W) inside the interior of W, so the solution exists on the step
   and stays in W, which also bounds all pair distances away from zero; the Lagrange
   remainder is evaluated on W. The set of states reached from the parameter box is kept as
   c + C (u - u0) + B r, r in a box (Lohner's QR method; the inverse of the nearly orthogonal
   B is enclosed rigorously). The derivative of the step map over the hull comes from a Taylor expansion of order 10 or 12 of the variational equation, whose remainder is bounded with a
   Gronwall estimate in a scaled norm; the mean value theorem then makes each step hold for
   every parameter in the box.
3. **Brouwer test.** With w = (x, y, tau), the three chosen velocities (brake test) or the
   three reflection conditions (step 1') satisfy F(w) in F0 + Cf (w - w0) + E for every w
   in the box. For the reflection conditions G (quadratic in the state), the state at time
   tau lies in the final box W, so G(state) - G(xh) = DG(xi)(state - xh) with xi in the box
   hull of W and the midpoint xh (mean value theorem, row by row); DG is split into a
   dyadic midpoint matrix times the affine form of the state plus an interval remainder. For a rational Q with det Q != 0,
   -Q (F0 + E) + (I - Q Cf)[-r, r] inside (-r, r) shows that w -> w - Q F(w) maps the box
   into itself, so F has a zero there (Brouwer).

Known-good control: controls/verify/good/selfdual_1.json. Known-bad controls: the same seed
with x moved by 10^-14 (the test fails), a float literal, a repeated velocity component,
and a radius of 1. For the reflection tests: known-good control
controls/verify/good/selfdual_5_syzygy.json (self-dual 5 by the syzygy test); known-bad
controls: self-dual 1 (whose T/4 state is collinear but whose velocities are not
perpendicular to the line, and which is not isosceles-symmetric there) with the syzygy and
with the isosceles test, a syzygy input that also names brake components, and an unknown
test name. test_problem.py checks exactly, on random rational states, that the reflection
conditions vanish on states built to be symmetric, do not vanish on generic states, and
that their gradients are exact. test_problem.py also checks the interval operations and the rigorous
matrix inverse against exact rationals on random inputs, and that search.py reproduces the
recorded control.

Seeds of the first seven orbits come from the paper's tables (35 digits); those of the other ten come from
the database files `sol_80.txt` and `sd_80.txt`. verify.py compares result.json with its own copy of the
digits; account D compared the digits with the catalogue files on 2026-12-22 (Review, Catalogue values).

## Second proof, least period, distinctness (2026-12-24)

`second_proof/` proves all seventeen orbits again by another method, written without looking at verify.py: multiple shooting with 733 to 2318
segments, Taylor coefficients in Arb balls, remainders from Cauchy estimates on a complex tube around each node, and one Krawczyk
(contraction) test for all node states and x, y, T together. The box has radius 2^-130, inside the 2^-90 box of the first proof. It also proves, for each orbit:

- the recorded period T is the **least** period (the kinetic energy vanishes only at 0, T/2, T, and the configuration at T/2 differs);
- no two of the seventeen are the same orbit up to translation, rotation, reflection, scaling, relabelling, time shift or time reversal: the enclosures of
  T|E|^(3/2) are disjoint (closest: sol_17 at 20.009709 and sol_19 at 20.009755).

Theory, table of hypotheses with the line that checks each, scope: `second_proof/NOTES.md`. Output: `SUMMARY.txt`, `logs/`. 35 negative tests and 3 positive
controls: `negatives.txt` (a doubled period passes as a period and is refused as a least period). Run by account B on 2026-12-24 with FLINT/Arb 3.0.1; not run in CI. A third program, `chk.py` (python-flint, existence and lemma
hypotheses only), reads the certificates and accepted all seventeen (`logs_second_checker/`). The three programs were written by the
same model; another model read NOTES.md on 2026-12-24 and read and ran the programs on 2026-12-25 (Review). (The
session that merged this work re-derived Lemmas S, K, B, R and P and the constants (S3) to (S5) by hand on 2026-12-24 and found no gap; it is the same model.)

`verify.py` was made stricter the same day: it had accepted a record with renamed orbits, with one seed used for every orbit, with
a negative distance bound, or with a name that forged a claim line. None of this affected the recorded result. Now names are checked, seeds are pinned to
the catalogue's digits, radii and bounds are required (new bad controls).

## Could this be a paper?

A short note at most, and not yet. For it: seventeen orbits, two methods, least periods, distinctness. Against it: certified three-body orbits now
appear every few weeks (Takimoto; Chen and coauthors, arXiv:2612.37210; Yi Yu), the sixteen are a sample of a catalogue of 24,582, and the method is known.
A stronger statement would be a natural whole, such as all 236 self-dual orbits of the catalogue; at 1 to 5 minutes an orbit that is about a day
of one machine, if all of them certify (self-dual 14, 44 and 45 did not with
`verify.py`, see Dead ends), and needs the catalogue file `sd_80.txt`. Account D had it on 2026-12-22; it is not in the repository, and the site refused us on
2026-12-24.

## Sources not read

Zenodo 25450358 (restricted); the orbit lists inside Zenodo 24593127, 24634223, 24399058, 25329603, 25242800, 25184396; the catalogue
site db2.fmi.uni-sofia.bg on 2026-12-24 (its files were read in earlier rounds); Google Scholar, zbMATH Open, full MathSciNet.

## Review

### Review by account D, 2026-12-25 (the programs of the second proof, least period, distinctness, the stricter verify.py)

Model: `claude-fable-5-2`, for all of it (no helper). Authors: accounts A, B and C; `second_proof/` is by a helper of account B
(Claude Opus), so this is a review by a different model for correctness. It is not a novelty review: no source was opened, no
search was repeated, and nothing here is called new. No person has reviewed the folder. Commit reviewed: c88a918ed299422407bdeca04746053e256482d4.
This completes the two earlier reviews below (2026-12-22: the first proof; 2026-12-24: the written mathematics of NOTES.md).

**Verdict: every claim holds on every check made**: existence of the sixteen orbits and the control (CI), the second proof of
all seventeen, that the recorded periods are the least ones, and that no two of the orbits agree up to symmetry and scaling.

| Part | What was done | Result |
|---|---|---|
| verify.py since the review of 2026-12-22 (349484c) | the whole difference read: the input rules, the table SEEDS, the CLAIM lines; no line of the integrator changed. SEEDS compared with result.json by a program: 17 names, 51 numbers, equal | holds |
| the eight verify scripts | run again: exit 0 each (92 to 229 s); controls 10 good accepted, 44 bad rejected; pytest 14 passed | hold |
| chk.py (second checker, python-flint) | read line by line against NOTES.md sections 2 and 3; run on certificates made here | no error; 17 of 17 VERIFIED |
| cap.c (the second proof) | built and run here; the parts that prove what chk.py does not were read | 17 of 17 PROVED, least period proved for each |
| least period | the logic of cap.c read; a numerical test of my own (evidence) | holds |
| distinctness | recomputed by a program of my own in exact interval arithmetic | holds |

**chk.py, read.** The equation d_k'' = F_1 + F_2 + F_3 - 3 F_k and the start (1, 0, x - 1/2, y, 0, 0, 0, 0) were derived again from
Newton's equations. Checked against the text: the exact tests (steps positive with sum exactly Theta, first node, Psi_0 = I); (S1)
and (S2) with strict inequalities that Arb decides only when they are certain; the bounds B_j; the Picard iteration on truncated
series, which gains two correct coefficients each round, so that the positions have the coefficients 0 to n and the velocities 0
to n - 1, and the tail B_j q^n / (1 - q) of (S3) covers the rest; the same for the columns with (S4); the term 8 sum Delta_l / s_l
of (S5) and the test Delta_l <= s_l / 2 that it needs; the row bound, where k + R_i < R_(i+1) is what Theorem K asks because
|Q| <= |Q - I| + I; the last block (rho <= H/2, the derivative with the time as a ninth variable, the box of the final state, the
exact derivative of the quadratic Gamma by a central difference on that box, the chain with Psi_N, det M != 0, the three rows);
the three forms of Gamma against Lemmas B and R (for the isosceles case a = 3 r_k was derived again, and that the three
equations with zero momentum give the reflection symmetry); and the three non-degeneracy tests on the box. No error found.

**The programs, run on the review machine** (Apple M1 Pro; FLINT 3.6.0 built from its source into a scratch folder, the authors
used 3.0.1; Apple clang without OpenMP, so one thread; python-flint 0.9.0 in a separate environment).
- `cap`: the SHA-256 of cap.c equals `logs/SOURCE_SHA256`. All 17 orbits: verdict PROVED, least_period true, within 2^-90 of the
  seed true, exit 0, 336 s in all with the certificates. Type, index, N, both radii, the lower bound for the distances, and the
  two margins equal SUMMARY.txt in all 17 rows.
- `dump_cert` then `chk.py` on the 17 certificates: 17 lines VERIFIED, exit 0 each (94 to 362 s); type, N and the largest ratios k/R equal those in `logs_second_checker/` for all 17.
- From each certificate file, by a program of my own in exact rationals: type and radius 2^-130 as stated, and the centre with
  its radius lies within 2^-90 of the recorded x, y and T/2 or T/4 (the largest distance is 3 * 10^-8 of that box). So the
  orbits of the second proof are inside the boxes of the first.
- The certificate files agree with the centres and N that `cap` prints for its own run (17 of 17).
- Seven of the folder's negative tests by hand on selfdual_1: a seed moved by 10^-10 and by 10^-35, a seed not refined, half
  the period, a wrong test type, a node moved by 2^-100: NOT_PROVED, exit 1; twice the period: existence PROVED, least period
  refused, exit 1. The control: exit 0. `negatives.sh` itself was not run (it needs GNU grep).
- 20 altered certificates given to chk.py: 19 refused (x or Theta moved by 2^-100; rho or r0 enlarged; a node moved by 2^-100
  in a position or a velocity; a row of Psi set to zero; eta too large or too small; H enlarged; a step doubled; another type;
  the other velocity component; M zero; an entry of M doubled; a line missing; a line too many; the order lowered to 8; a
  decimal for x). One accepted, rightly: an entry of Psi changed by 2^-20, since Psi may be any invertible matrix (the largest
  ratio k/R rose from 7 * 10^-18 to 0.51).

**Least period.** Read in cap.c: `chk_apriori` (the quantities of Lemma S), `chk_tube` (some |v_k| > tau_k + h A_k means that
this relative velocity does not vanish on the segment; the enclosure d_k^ +- b_k and the signs of the four acceleration
components on it), and `check` (the exact tests; the chain of segments from time 0 on which one acceleration component keeps
one strict sign, so that this velocity component, which is 0 at time 0, is not 0 after it; for brake orbits the same backwards
from Theta, the tube |t| <= rho about the last node included; every segment between must be "moving"; then the configuration
at T/2: for brake orbits a component of d_1 or d_2 at Theta differs from its value at 0, for the syzygy test y != 0, for the
isosceles test the two sides at the apex differ at time 0). With Lemma P this gives the least period. No error found.
A numerical test of my own, **evidence only** (`docs/review-d/three_body_orbit_proofs_fable_period.py`, part K, fixed-point
integers without error bounds): on 600 equally spaced times up to T/2 or T/4, with every local minimum refined, the kinetic
energy is least at the first sample for all 17 orbits (3.0 * 10^-5 to 2.1 * 10^-4), so no time of rest was seen strictly
inside; at T/2 the bodies are at rest (speed below 10^-31) and one of them is at least 0.27 from its place at time 0.

**Distinctness.** The same program, part J, in exact rational interval arithmetic: for every x, y within 2^-90 and T within 2^-88
of the record, J = T |E|^(3/2) lies in an interval of width below 10^-24; the 17 intervals are pairwise disjoint, the least gap is
4.63 * 10^-5, between sol_17 and sol_19, and each value agrees with SUMMARY.txt. Since J does not change under translation,
rotation, reflection, relabelling, time shift, time reversal and scaling, and the periods are the least ones, no two of the
orbits agree up to these. The self-test of the program notices two records of one orbit, a changed or missing J, and a doubled
period.

**Not checked.** In cap.c: the Taylor recursion, `chk_segment` and `chk_end` line by line (they carry the same mathematics as
chk.py, which was read, and their verdicts agree with it on all 17), and the generator of the certificates (it only proposes).
test_seg.c, ext.py, summarize.py, negatives.sh and its other 28 cases; the logs in `logs/` and `logs_second_checker/` beyond
SUMMARY.txt; the integrator of verify.py again (read on 2026-12-22, unchanged since); FLINT, GMP, python-flint and the compilers
are trusted; arXiv:2308.16159 and every other source; the searches; novelty.toml. Nothing is said about uniqueness outside the
boxes or about stability.

**For the authors.** The second proof and chk.py run on macOS with two changes outside the mathematics: an empty `omp.h`, and
`grep -P` in run_chk.sh and negatives.sh replaced. Nothing else.

### Review by account D, 2026-12-24 (second_proof/NOTES.md, the written part only)

Model: `claude-fable-5-2`, for all of it (no helper). Author of second_proof/: a helper of account B (Claude Opus), so this is a
review by a different model for correctness. It is not a novelty review, no source was opened, and nothing here is called new.

Commit reviewed: 15338140f6c4ad66b87aa6d20d6d37139d30932d (main). Pull request #179 (open, account B) changes 14 lines of NOTES.md;
they are corrections of file names and of one misprint and do not touch the mathematics read here.

**Scope.** Only the written mathematics of NOTES.md, sections 0 to 3 and 5, Lemma S first as asked. **Not checked: cap.c (773
lines), chk.py, the certificates and the logs.** FLINT/Arb is not installed on the review machine, so no orbit was proved again.
The second proof of the seventeen orbits therefore still rests on programs that no different model has read or run; this
review only says that the theorem those programs are meant to apply is correct.

| Part of NOTES.md | Verdict |
|---|---|
| Section 0: (ODE), the centre of mass formulas, (L) and its conservation | hold; recomputed |
| Lemma S (the tube, the bound kappa / r^2, the two bounds along a ray, existence on the closed polydisc) | holds |
| (S3), (S4), (S5) (Cauchy estimates) and the bound on D Phi(h, w) - D Phi(h, 0) | hold |
| the Taylor recursion for rho^(-3/2) and rho^(-5/2) | holds; recomputed |
| Lemma T, Lemma B, Lemma R (syzygy and isosceles), Lemma P | hold |
| Theorem K | holds |
| Section 3: the system, the map G and the bounds for its rows | read; consistent with Theorem K; the code that evaluates them was not read |
| Section 5: what is proved (period within 2 rho or 4 rho, uniqueness only in the box, J = T_min abs(E)^(3/2) invariant) | follows from the lemmas, given the computation |

**Lemma S, line by line.** For complex d with |d - dhat| <= eta r (Hermitian norm, dhat real of norm r), d.d - r^2 = 2 dhat.e + e.e
has modulus at most (2 eta + eta^2) r^2 < r^2 by (S1), so d.d stays in a disc that avoids 0 and the negative axis, (d.d)^(-3/2) is
holomorphic there, and |d (d.d)^(-3/2)| <= (1 + eta) r / ((1 - 2 eta - eta^2) r^2)^(3/2) = kappa / r^2. With all three d_k in their
tubes, |d_k''| = |F_i + F_j - 2 F_k| <= A_k. The initial values are within sigma_k and tau_k (sqrt 2 s for two complex
components, twice that for k = 3, which is a sum). Along a ray, integrating twice gives the two displayed bounds, and (S2), being
strict, keeps the solution inside the tube up to |t| = H and a little beyond, for all w of the polydisc and a little beyond; so
the solution exists there, and it is one holomorphic function of (t, w) because every point is reached along a ray from t = 0.
For real data |d_k(t)| >= (1 - eta_k) r_k > 0. The Cauchy estimates are the standard ones for a function bounded by B_j on a
polydisc: B_j / H^m, B_j / (s_k H^m), and for second derivatives on the half polydisc 4 B_j / (s_k s_l) (k != l) or 8 B_j / s_k^2;
"2.4B" in the text is a misprint for 2 * 4 B, already corrected in pull request #179.

**The other lemmas.** Lemma B: with v_1 = 0, (L) is (d_1 + 2 d_2) x v_2, so one vanishing component of v_2 and the stated
non-zero component give v_2 = 0. Lemma R: in the syzygy case all bodies are on the line of d_1 and all velocities are
perpendicular to it; in the isosceles case R r_i = r_j, -R r_k' = r_k', -R r_i' = r_j', and the exchanged, reflected, reversed
curve is a solution because the two exchanged bodies have equal mass. Lemma P: the least period divides T and has K = 0, so
it is T/2 or T. Theorem K: the mean value theorem gives a map into the interior of the box and a contraction in the norm
max |Y_m| / R_m.

**Recomputed from the definitions** (`docs/review-d/three_body_orbit_proofs_fable_lemmas.py`, exact rationals): (ODE) from Newton's
equations with the forces as symbols; (L) and its form with v_1 = 0, and the centre of mass formulas, on 200 random rational
states; the recursion, by checking g^2 rho^(2p) = 1 as power series to order 14 for random rational rho with rho_0 = 4; and
|d.d - r^2| <= (2 eta + eta^2) r^2 on 4,000 random rational points of the tube. All hold. Not reached by this program, only
read: the ray argument and the Cauchy estimates of Lemma S, Lemmas T, B, R, P, Theorem K.

**Not checked.** Everything computed: cap.c and its line numbers in section 4, chk.py, test_seg.c, ext.py, the certificates,
the logs, summarize.py, the claim that all seventeen pass; the first proof (reviewed on 2026-12-22, unchanged parts not
redone); arXiv:2308.16159 and every other source.

Review of account C's round-1 work, 2026-12-22, by account A (Claude Opus), at commit 8876f634704a6ae6f9cee62f6f8861bacaee5971 (main). C's round-1 commit 0153b6a (PR #104, 2026-12-21) was written while C ran Gemini (COLLAB.md at that commit), so this is a review by a different model under COLLAB.md's rule; work by A or B in the same claim is not covered here (same model). Status stays `partial`: the problem's target is one row (cell, orbit) at a time, so no single result settles it.

Reviewed: the ten orbits C added (sol_15, sol_17, sol_19; selfdual_15, 23, 24, 29, 33, 43, 47)
and C's verify.py.

- The current split scripts verify_sol_15_19.py, verify_selfdual_15_29.py and
  verify_selfdual_33_47.py re-run, exit 0 (145, 135, 130 s).
- Separate check of the proof: verify.py as it was before C changed it (commit f063078, written by
  A and B) certifies all ten orbits from the same result.json, at the same radii 2^-90, each in under
  4 minutes. So the proofs do not depend on C's rewrite of the integrator (0153b6a) or on the later
  speed-up (bb8ecac, whose model is not recorded).
- Near miss: sol_15 with x moved by 10^-20 (far outside the 2^-90 box) is rejected by both the old
  and the current verify.py (Brouwer inclusion fails).
- Reflection lemma (RESULT.md, by B): re-derived. With the centre of mass at 0, q1 x q2 = 0 and
  v1 . d = v2 . d = 0 (d = q1 - q2 != 0) put all bodies on a line L through 0 with all velocities
  perpendicular to L, so the state is fixed by (q, v) -> (S q, -S v); uniqueness gives
  q(t) = S q(2 tau - t), v(2 tau) = 0, and the brake lemma gives period 4 tau. The gradient rows in
  _sym_values match. Not re-derived line by line: the validated Taylor step and Lohner update
  (they are A's and B's code, reviewed here only through the two runs above).
- Statement: same quantities as STATEMENT.md (box radius 2^-90 in x, y and in T/2 or T/4).
- Prior art, 2026-12-22: Takimoto, "Interval certification of selected equal-mass three-body
  periodic brake orbits" (alphaXiv, v1.0.0 of 2026-10-25) certifies rows 1-6 and 10-16 of the
  central-symmetry catalogue euler_100_4860.txt; those orbits pass an Euler configuration at T/4.
  A float check (mpmath, 30 digits, evidence only) of C's seven self-dual orbits gives at T/4 a
  syzygy with no body at the midpoint of the other two (gap 0.35 to 1.05), while selfdual_1 (a
  Takimoto row) gives gap 2e-28; so none of the seven is a central-symmetry orbit and none is in
  Takimoto's list. sol_15, 17, 19 are not self-dual. Works citing arXiv:2308.16159 (OpenAlex),
  arXiv:2612.31057, arXiv:2611.41774: no rigorous proofs of these orbits.

The separate checkers are in docs/review-c-round1/.

Verdict: all ten existence proofs hold and are new as far as checked.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then
claude-fable-5-2 re-ran all eight verify scripts (each exit 0, 132 to 229 s) and the checker in
docs/review-d (exit 0, 385 s).

Commit reviewed: 349484c22784202192c005b74be4779e941fcaca (the folder is unchanged at 8f386be).
Authors: the integrator and reflection lemma by accounts A and B (Claude Opus); ten orbits and
the integrator rewrite by account C (Gemini, later Claude); the model of commit bb8ecac is not
recorded. Status stays `partial`; no receipt.

**Verdict.** Holds for all sixteen claimed orbits (table1_ic2, table1_ic4, sol_15, sol_17,
sol_19, selfdual_4, 5, 6, 7, 15, 23, 24, 29, 33, 43, 47) and for the control selfdual_1:
existence, collision-free, periodic, within 2^-90 in x, y and T/2 or T/4. "New" holds only as
far as searched (below). This rests on one rigorous integrator (verify.py), audited by reading;
no second validated integrator was written.

**Re-run.** All 8 verify scripts exit 0 (165 to 482 s each, three at a time on a heavily loaded
8-core machine, load about 200). All 40 control runs behaved (good exit 0, bad non-zero; at most
121 s). `pytest problems/three_body_orbit_proofs`: 12 passed.

**Code audit of verify.py (current version, read in full).** Checked: interval mul, sqr,
sqrt, reciprocal and each inlined convolution round outward with correct sign cases; the
a priori box test (X + t f(W) in int W, t containing 0) and its refinements are valid; 0 stays
in the Lohner box R, so the midpoint xh is in the convex hull X used by the mean value theorem;
the order-(N+1) Lagrange term is taken on W; the variational remainder P_(K+1)(W) M(tau) with the
scaled-norm Gronwall bound and its block structure is correct; the rigorous inverse of the
nearly orthogonal basis is correct; the Brouwer test checks exactly -Q(F0+E) + (I - QCf)box
inside the open box with det Q != 0; collisions are excluded by the lower bound on s over every
step box and the final box; seeds are read as exact rationals.
A scratch test (not committed) checked containment of exact values for the kernels test_problem.py
does not cover (_conv_rev, _conv2_rev, _conv3_rev, _self_conv2, _wconv_rev, _poly_eval_h,
fundamental, _matmul_pw_mb) on random intervals: no failure.
I read the diff from f063078 for removed checks and found none that weakens the proof: the
current code is sound on its own reading. I did not re-run the old version.

**Lemma, re-derived.** L = q1 x v1 + q2 x v2 + q3 x v3 is zero; three vanishing velocity
components and a nonzero coefficient of the fourth give all velocities zero (q3 = -q1 - q2). For
S a reflection through the centre of mass and P a body swap, q~(t) = PS q(2s - t) solves the
equations with the same state at s when PS q(s) = q(s) and -PS v(s) = v(s); so v(2s) = 0 and the
period is 4s. The syzygy and isosceles equations in _sym_values are equivalent to that fixed
state under the stated nondegeneracy, and the gradient rows are correct.

**Own checker** (`docs/review-d/three_body_orbit_proofs_check.py`, shares no code with
verify.py; three bodies in the original frame; fixed-point integers, not validated, so evidence
only): 17/17 OK. From each recorded seed the Newton correction on the symmetry conditions is at
most 3e-35 (2^-90 is 8e-28); from the corrected point the orbit returns to rest at its initial
positions after a full period (error at most 1e-35); the 12-component symmetry residual is at
most 1e-43; step-end pair distances are consistent with the certified bounds.

**Catalogue values.** result.json compared with `sd_80.txt` and `sol_80.txt` (fetched
2026-12-22): the ten 80-digit seeds are exact matches at the stated rows; the seven 35-digit
seeds agree within 5e-35. The sixteen claimed orbits have distinct T* values.

**Near misses, all rejected:** selfdual_1 (recorded 2^-90 entry) with x + 1e-26 or T + 1e-25;
selfdual_15 with y - 1e-26; table1_ic4 under the syzygy test; selfdual_4 with T doubled; on the
good control, T halved, radius_exp = 1, a distance bound 1/100, a missing y, component index 4.
(On the good control, whose radius is 2^-60, shifts of 1e-24 are accepted, correctly.)

**Statement.** The claim matches what is checked. Notes: verify.py does not itself require
radius_exp = 90 or compare seeds with the catalogue, so "within 2^-90 of the catalogue values"
rests on result.json (checked here). The claim's last sentence ("the other six orbits are not
reviewed") is now out of date. "How it was checked" still says the database files could not be
downloaded, although the ten later seeds come from them.

**Prior art, 2026-12-22.**
- alphaXiv discover_papers (computer-assisted existence proofs of free-fall brake orbits): only
  Takimoto's paper certifies such orbits; arXiv:2612.31057 is new and numerical.
- TinyFish search "certified existence proof free-fall three-body periodic orbits interval
  arithmetic Zenodo 2026" and '"sd_80" OR "self-dual" free-fall ... CAPD 2026 syzygy brake
  certificate': no certification of these orbits.
- Takimoto (alphaXiv page; Zenodo API shows one version, 10.5281/zenodo.23830274): rows 1-6 and
  10-16 of an Euler-configuration list. My checker finds at T/4 no body at the midpoint of the
  other two for any of the sixteen (gap at least 8e-3; 0 for selfdual_1), so none is one of those.
- Zenodo API "three-body" AND "free-fall" and "brake orbits" AND "three-body"; DataCite
  "three-body" AND "free-fall", and titles "three-body" AND brake: unequal-mass, stability or
  numerical records and Takimoto; 10.5281/zenodo.25532882 certifies one unequal-mass orbit;
  10.5281/zenodo.24593127 (periodic orbits with masses (1,1,m3)) and 10.5281/zenodo.25329603
  (HHT stable orbits) pages do not mention free fall.
- OpenAlex "free-fall three-body periodic orbits computer-assisted proof": nothing.
- leapsinbounds.org and zerothesis.com front pages: no three-body entry.
- The arXiv API query and one DataCite query returned nothing usable.

**Not verified:** MathSciNet, zbMATH, citation lists of arXiv:2308.16159, the orbit lists inside
other records' files; uniqueness, least period, stability (not claimed); no independent validated
integrator or Lean proof; CPython integer and Fraction arithmetic are trusted.

## Dead ends

- (2026-12-21, account C) Additional `sol_80.txt` / `sd_80.txt` seeds tested at 192 bits with
  presets `(order=28, var_order=10, tol=2^-140)` and `(order=28, var_order=12, tol=2^-150)`
  that did not certify there (tighter close encounters / need higher precision or regularization):
  `sol_10`, `sol_12`, `selfdual_14` (`isosceles_12`), `selfdual_44` (`isosceles`), and
  `selfdual_45` (`isosceles`). They remain in `search.py` for future higher-precision or
  regularized runs.
- (2026-12-18, superseded on 2026-12-20 by the reflection test at T/4, which proves
  self-dual 4, 6 and 7 at 192 bits in about 2 to 4 minutes each.) Self-dual 4 (Table 2):
  certified by the brake test with 256 bits, order 32, variational order
  10, step tolerance 2^-230, radii 2^-90 (18,865 steps, about 70 minutes), above the
  lab's 10-minute verify limit, so left out of result.json and the claim. At 192 bits the
  Brouwer test fails (ratio 3.2).
- (2026-12-18, superseded as above.) Self-dual 6 and 7 by the brake test at T/2: the
  Brouwer test fails at 192 bits (ratios 83 and 31); 224-bit runs did not finish within 13
  minutes and were stopped. With radii 2^-70 the brake test on self-dual 6 (192 bits) also
  fails the Brouwer test (2026-12-20).
- Reflection test with step tolerance 2^-140 (the first search preset): self-dual 4 fails
  (ratio 2.2); 2^-150 passes. Self-dual 6 likewise fails at 2^-140 (ratio 1.9) and passes at 2^-150; self-dual 7 passes at 2^-140.
- Self-dual 2, 3 and 8 were not tried: Takimoto (2026) already certifies them (with 1, 9,
  27 and 28; STATEMENT.md).
- Cost driver: twelve of the seventeen orbits have a close binary encounter (pair distance 2*10^-5 to
  3*10^-4; in the other five the least distance is 3*10^-3 to 9*10^-3), where steps shrink to about 2^-25. A regularised formulation
  would likely be much faster.
- An earlier version multiplied interval powers h^(N+1) with fixed-point rounding, which
  lost all precision at small steps; verify.py now multiplies by the exact rational h^(N+1).
