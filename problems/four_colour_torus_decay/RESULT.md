# Result: Exponential decay of correlations on tori for 4-colourings of the square lattice and the antiferromagnetic Potts model

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Two written proofs with exact finite inputs: proper 4-colourings (PROOF.md, `verify.py`), and the antiferromagnetic Potts model
(PROOF_POTTS.md, `verify_potts.py`), which is described in its own section below. Account D reviewed both on another model (Review).

**Proper 4-colourings.**

- **A. Uniform gap.** For every W >= 2 the largest eigenvalue of T_W is simple and every other eigenvalue
  has modulus at most 0.96 of it (0.94 for even W).
- **B. Decay on all tori**, any parity and any aspect ratio, with the explicit bound
  2 exp(max(20, r/50)) |A| |B| exp(-d/100).
- **C. One limit measure** mu along all tori, with decay 0.94^d between half planes.
- **D. Uniqueness in the translation-invariant class:** mu is the only Gibbs measure invariant under a
  finite-index group of translations, and the only translation-invariant measure of maximal entropy.

This answers a part of the case q = 4 of Sokal's Problem 3.2. Uniqueness among all Gibbs measures is
not shown and stays open; neither is decay in boxes with arbitrary boundary colours. The doubling
criterion is known (Grover, arXiv:2611.07400; Lu, arXiv:2611.11049), and Theorem D follows a scheme
of Tasaki (arXiv:2610.34330). Nothing is claimed about novelty.

## What a script checks, and what rests on the text

| Part | Checked by |
| --- | --- |
| Z(W,8), Z(W,16) for W = 2..8, N_5, N_7 | `verify.py` (exact integers); `crosscheck.c` (second method) |
| recursion bounds q_N, p_N for N = 8..128, all inequalities behind Theorem A | `verify.py` (exact fractions) |
| Lemmas 1 to 7: from these numbers to every W | PROOF.md only |
| Theorems B, C, D | PROOF.md only |
| the lemmas and displayed formulas of both proofs on small tori | `check_lemmas.py` (floating point; a test of the text, not a proof) |
| small instances of three steps (sharpness of Lemma 2, lists on even cycles, reflected strips) | `test_problem.py` |

## How it was checked

Python 3.13.18, gcc 13.3.0, one core of an Intel Xeon at 2.6 GHz.

- `uv run python problems/four_colour_torus_decay/verify.py`: 2 to 4 s. Counts by one trace for each
  symmetry class of starting words, in plain integers (no primes, no rounding). The strips C_16 x P_h
  are read along C_16 as tr M_h^16 (at most 2916 states). It then checks the recorded recursion
  bounds, which are rounded up to 12 decimals, and the gap constants for every range of widths.
- `gcc -O3 -march=native -o crosscheck problems/four_colour_torus_decay/crosscheck.c && ./crosscheck`:
  78 s, 1.3 GB. Output in `crosscheck_output.txt`. It counts modulo three primes near 2^62 and uses no
  symmetry: Z(W,n) from all starting rows, site by site, and N_3, N_5, N_7 along the other direction, with rows
  of length 16 (57,395,628 path words, 43,046,724 of them closed), as |T_16^k 1|^2. The three residues
  determine each count (bound in `search.py`).
- `uv run python problems/four_colour_torus_decay/search.py`: joins the residues and writes
  `result.json`. All integers agree with `verify.py`, and with two earlier programs of the scouting pass (numpy, not in the
  repository). The colourings of C_8 x P_h agree when read along the two directions, for h = 2,...,5 (test).
- For Z(8,16) the two programs use the same direction (rows of length 8): rows of length 16 would need the trace
  of a matrix of size 43 million. They differ in method (symmetry classes with exact integers, against all rows modulo primes).
- `uv run python problems/four_colour_torus_decay/check_lemmas.py`: 25 to 30 s, 143 statements of PROOF.md and PROOF_POTTS.md, about 35,000
  cases. Partition functions, spectra and expectations come from the definitions, by listing colourings where possible; the formulas of the
  text are only the other side of the comparison. With `--controls` (about 50 s) it replaces each of the 80 printed formulas and numbers by a
  wrong one, and every change is noticed. pytest runs both. It found no false step. It found nine entries of the tables of q_N and p_N in PROOF_POTTS.md, Section 2, that were
  one unit in the third digit above the value rounded up; they are corrected there. The old entries were valid upper bounds, and no step uses the printed tables. The first
  section of each proof lists what the script does not reach.
- `uv run pytest problems/four_colour_torus_decay`: 64 tests, about 80 s (26 of them in `test_problem.py`).
- Controls: two good (the record; weaker constants with coarser rounding) and fourteen bad: each main
  count off by one, one digit of Z(8,16) changed, a changed small-width count, the two gap constants exchanged,
  each gap constant too small, p and q exchanged, q_16 rounded down by one unit, a shortened chain, a
  missing width, a float, an empty record.

## Changes against the notes this came from

The scouting notes had a sketch of the proof. These points were changed or made precise here.

- The gluing step in Theorem D no longer needs the published strong irreducibility theorem. A ring of thickness one is an even
  cycle on which every site keeps two colours, and even cycles are 2-choosable (PROOF.md, 5.2). The hypotheses of the published theorem
  (arXiv:1903.11685, Theorem 4.4(2)) were checked at the source; it is cited only for context.
- The part on maximal entropy is proved directly from the counting bound. The theorem of Lanford and Ruelle (see Burton and Steif)
  and the variational existence argument are not used. Neither source could be opened.
- The first uniqueness step needs no ergodic theorem: translation invariance and convergence in probability suffice.
- The cells in the reflection step share boundary lines. The notes assign each window to one cell but do not say how; for
  windows of size 1 this matters. Here the windows are counted in half-open cells (5.3), which keeps the reflected sums
  equal in law.
- The constants in Theorems B and C are explicit (rate 1/100 and 1/200). The notes had only existence.
- For 9 <= W <= 31 the notes use fractional powers for each odd width; here one bound each for [8,16] and [16,32] suffices, in rational arithmetic.
- The notes' tail constant "p_{2N} <= .51 q_N^2" from N = 128 on is right (0.501), and their even-width constant .71 is replaced by .72 after rounding.
- Tasaki's paper, which has the closest argument to Theorem D, was not in the notes. It is now credited.

## The antiferromagnetic Potts model (PROOF_POTTS.md)

**Outcome.** For q = 4 and 5 at every weight w = exp(-beta) in [0,1], and for q = 3 at every w in [61/256,1], with constants that do not
depend on w: the gap of T_W for all widths, decay on all tori, one limit measure, uniqueness among translation-invariant Gibbs
measures and equilibrium states, concentration of box averages for every boundary condition, and a free energy that is
continuously differentiable in beta with a Lipschitz derivative.

**Not shown:** uniqueness among all Gibbs measures where it was not published (q = 4, w < 0.262; q = 5, w < 0.127; q = 3, w < 0.393); decay with
given boundary colours; q = 3 with w < 61/256; analyticity. The method is known (PROOF_POTTS.md, first paragraph). Nothing is
claimed about novelty.

**What the script proves and what it only tests.** Every claim needs partition functions as polynomials in w. `verify_potts.py` computes a polynomial
again with all its coefficients when that is cheap. For the others it compares the values at w = 0, w = 1 and w = 2 only.

| Record | Range of w | Seed | Recomputed in full in CI | Only values at w = 0, 1, 2 in CI |
| --- | --- | --- | --- | --- |
| `potts_q5.json.gz` | [0, 1] | N = 6 | everything: C_2 to C_6 (lengths 6, 12), C_12 x P_3, C_12 x P_5 | nothing |
| `potts_q4_upper.json.gz` | [3/32, 1] | N = 6 | everything: C_2 to C_6, C_12 x P_3, C_12 x P_5 | nothing |
| `potts_q3_upper.json.gz` | [19/64, 1] | N = 6 | everything: C_2 to C_6, C_12 x P_3, C_12 x P_5 | nothing |
| `potts_q4.json.gz` | [0, 1] | N = 8 | C_2 to C_6 (lengths 8, 16), C_16 x P_5 | C_7 and C_8 (lengths 8, 16), C_16 x P_7 |
| `potts_q3.json.gz` | [61/256, 1] | N = 8 | C_2 to C_7 (lengths 8, 16) | C_8 (lengths 8, 16), C_16 x P_7, C_16 x P_9 |

So the claims for q = 5, for q = 4 with w >= 3/32 and for q = 3 with w >= 19/64 are checked in CI down to the written proof. The claims for the
whole ranges at q = 4 and q = 3 are marked `off-ci`. The value at w = 0 of the q = 4 polynomials is the count that `verify.py` proves, so at w =
0 itself nothing rests on the test; for 0 < w < 3/32 the upper coefficients of three kinds of polynomials do.

**The programs that computed all coefficients (off CI).**

- `crosscheck_potts.c` (this folder): exact integers with GMP 6.3.0, w replaced by a power of two larger than any coefficient, no prime moduli.
- The scouting program that first produced the polynomials (tr.cpp and polys.py, not in the repository): evaluation at w = 0, 1, ..., degree
  + 2 modulo 31-bit primes, interpolation, Chinese remaindering with one spare prime.
- On 2026-12-24 `crosscheck_potts.c` was run for every polynomial of the five records: all 39 runs (one for each record and strip, all lengths) gave the recorded coefficients. The
  scouting program's stored output holds all polynomials for q = 4 and 5 and the three largest strips for q = 3 (C_8, C_16 x P_7, C_16 x P_9); it equals the records there too. The smaller
  strips for q = 3 are recomputed in full by `verify_potts.py`.
- `search_potts.py` builds the records from `crosscheck_potts.c`, or compares them with it.

**Commands and times** (Python 3.13.18, gcc 13.3.0, GMP 6.3.0, one core of an Intel Xeon at 2.6 GHz).

- `uv run python problems/four_colour_torus_decay/verify_potts.py`: 79 s, the first three records.
- `uv run python problems/four_colour_torus_decay/verify_potts.py problems/four_colour_torus_decay/potts_q4.json.gz`: 144 s; the same with `potts_q3.json.gz`: 167 s. `conjecture-lab check`
  runs these two once as well; for this problem it takes about 8 minutes in all.
- `gcc -O3 -march=native -o /tmp/crosscheck_potts problems/four_colour_torus_decay/crosscheck_potts.c -lgmp`, then `/tmp/crosscheck_potts q sites
  cyclic lengths`: under 11 s for each strip except these, on three cores at once: C_8 at q = 3 44 s, C_7 at q = 4 81 s, C_16 x P_7 at q = 4 350 s, C_8 at q = 4 1505 s, C_16 x P_9 at q = 3 3063 s
- `uv run pytest problems/four_colour_torus_decay/test_potts.py`: 38 tests, 9 s. They compare the polynomials with the definition on small tori
  (double edges included), test the ring filling of Section 5.2 for all lists and for 8000 random boundary conditions, most of them improper, and check the
  reflection step with half weights in exact fractions at w = 1/4.
- Controls in `controls/verify_potts/`: one good, 22 bad. Among the bad ones: coefficients changed so that the values at w = 0, 1, 2 stay the same, a
  single edge instead of the double edge for C_2, each constant one step too small, a range that starts too low, a negative coefficient, a missing width.

**Limit of the test at three points.** A changed large polynomial in `potts_q4.json.gz` or `potts_q3.json.gz` whose values at w = 0, 1 and 2 are right
would pass in CI. The comparison modulo 2^61 - 1 recorded under Second reading and `crosscheck_potts.c` cover this off CI. `--full` closes this gap and takes hours in Python for q = 4 (estimated from single orbits: more than 3 hours for C_8 alone; not run).

**Changes against the scouting notes.** The notes had the theorems with their own script. They were read line by line; no false step was found. Changed here:

- The gluing lemma with a buffer of four layers and special rules at bad corners (Lemma 8 of the notes) is right: its recipe was run again on 157,768 boxes.
  It is not needed. The ring of thickness one of PROOF.md 5.2 works for every boundary condition and every inner colouring, equal
  neighbours included, because a site of the ring has only two neighbours outside the ring.
- For q = 3 the notes used compactness for finitely many widths, with a gap that was not computed. Here Lemma 7(b) and exact numbers for W = 2 to 7 give 973/1000 for
  all widths. For q = 5 the ratio for all widths is 77/100 instead of 88/100. The separate treatment of odd widths 9 to 31 is gone.
- All constants of Theorems B and C are explicit. The trace bound is exp(-ak) with no factor in front.
- The statement on equilibrium states is proved directly; the theorems of Dobrushin and of Lanford and Ruelle are not used.
- The notes call w^(1/2) for an edge on the outer boundary an increase of the sum; this and the place where the two half weights meet are now written out (5.3).
- The derivative of the free energy is identified, and its limit does not go through convexity.
- The published ranges were checked at the source. The source announces better ranges in a thesis that was not found (STATEMENT.md).

**Dead ends.** N = 6 does not start the recursion for q = 4 below w = 0.07, nor for q = 3 below w = 0.29 (floating point). For q = 3 the scouting notes estimate that N = 10 would reach
w = 0.202 in two to three hours of computing; not done. Polynomials for C_8 x C_16 at q = 4 are too slow for CI in exact Python integers.

## Second reading

On 2026-12-24 PROOF.md was read in full, every inequality redone, by an agent of the same model family that did not write it; the notes it came from had been read in the same way before.
This is no independent review. Result: no false step. Checked with most care: the explicit constants of Lemma 8, Lemma 9, Theorem B (sums 1700, 2400, 4100) and Theorem C (215000,
2.2 * 10^5, 10); the sets of windows and the order of the two reflections in 5.3; and that N, t, C and l_0 in 5.4 do not depend on the boundary condition. Repairs from the first reading are in: the ring lemma
instead of strong irreducibility, the tail for odd widths written out, Tasaki credited, the hexagonmath.org number, the reason why Dober's paper does not apply, and
credit for the manuscript of Sussman and Alpoge.

On 2026-12-24 another agent of the same model, which had not written it, read PROOF_POTTS.md and verify_potts.py with its own check code. Result: no false step. Its repairs are in: tori in Corollary E are now
square tori of any side (Section 6), the two shorter ranges have their own paragraph after the proof of Theorem A, and the constant at the end of 5.4 covers both signs of V. Its checks: all
39 polynomials of the five records against a separate C program (diagonal entries straight from the definition, no reduction beyond a colour shift) at two random w modulo 2^61 - 1, 78 of 78 runs equal; the
seed inequalities for real w certified a second time, by tangents and chords in log w; spectra, the double edges at W = 2, the reflection bound with half weights and the boundary bound tested numerically.

## Review

### Review by account D, 2026-12-25 (both proofs; a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the authors' account runs on a Claude Opus model, so this is another model. Commit reviewed: e989f5a9cebc806641cef0c2512e8e2139612367. The reviewer's program is
`docs/review-d/four_colour_torus_decay_fable_check.py`; it was written from PROOF.md and PROOF_POTTS.md before the folder's programs
were read, and uses no code of this folder.

**Verdict: no error found in PROOF.md or PROOF_POTTS.md.** Every step of both files was worked through by hand, and every number
that a step uses was computed again. One slip was corrected in this commit: Lemma 4 of PROOF.md said "if f(q_N) <= 1", and the
proof needs f(q_N) < 1 (Lemma 2 is applied with u = 1 - (1 - f(q_N))(1 - q_N)^2, which must be below 1); PROOF_POTTS.md already
had "< 1", and the lemma is only used with f(q_N) below 1/50. Nothing else in a proof was changed.

Recomputed by the reviewer (2,246 statements, 0 failures):

- `exact` (1,442 statements, 212 s, exact integers and fractions). The transfer-matrix formulas (0.1) and (1.1) against a count of all
  colourings of small tori and cylinders at integer weights, with the double edge for C_2, and Z(n,m) = Z(m,n). The integers of
  PROOF.md, Section 1: Z(W,8) and Z(W,16) for W = 2, ..., 8, N_5 and N_7, with full 0/1 matrices and no use of symmetry (so not by
  Lemma 1), modulo 13 primes and the Chinese remainder theorem; all equal the printed integers. The seed q_8, p_8; the table of
  Section 2 from Lemma 4; the five cases of the proof of Theorem A with the printed ratios; Lemma 7; the constants of Lemma 8,
  Lemma 9 and Theorems B and C (1700, 2400, 4100, 215000 and the others). For PROOF_POTTS.md: the three tables from the seeds of
  Lemma 5, the level K, the inequalities of Lemmas 6, 7 and 8 at every level, the two shorter ranges, and the constants of Lemmas 9
  and 10 and Theorems B and C.
- `spectra` (223 statements, floating point). Eigenvalues of T_W for W = 2, ..., 8 for proper 4-colourings, and for the Potts weights
  at several w for q = 4 (W <= 6), q = 5 (W <= 5) and q = 3 (W <= 8): the largest eigenvalue is simple and the ratios are below the
  bounds of Theorem A (largest ratios found: 0.604 against 0.94 for proper 4-colourings at W = 8, 0.39 against 0.74 for q = 5,
  0.645 against 0.97 for q = 3), and Lemma 8 holds for the k tried.
- `potts` (241 statements, floating point). Lemma 5 of PROOF_POTTS.md at 7 or 8 values of w for each q, the ends of the ranges
  included: q_(N_0), p_(N_0) and the inequality for the widths below N_0, from traces computed from the definition; at q = 4, w = 0
  these equal the exact counts.
- `records` (340 statements, floating point). Every polynomial in the five Potts records at five values of w against the same
  traces, to nine digits.

Read and found sound, in `verify_potts.py`: `value`, `on_interval` (the cells that turn finitely many evaluations into an inequality
for all w) and `check` (which inequality is asked of which polynomials, the degrees, and that coefficients are >= 0).

Checked by reading only, since no program can check them: the proofs of Lemmas 1 to 9 of PROOF.md and 1 to 10 of PROOF_POTTS.md,
Theorems B, C and D of both files, Sections 5.1 to 5.6 of PROOF.md, and Corollary E. The points the authors named (PROOF_POTTS.md
5.3 and Lemma 7(b); PROOF.md 5.3, 5.4, Lemma 8, Case 2 of Theorem B) were read with most care; no gap was found.

The folder's own checks, run again: `verify.py` exit 0; `verify_potts.py` exit 0 on its three default records and on
`potts_q4.json.gz` and `potts_q3.json.gz`; `check_lemmas.py` 143 statements, 34,805 cases, 0 failures, and `--controls` 80 changed
formulas, all noticed; pytest 64 passed.

Not checked:

- No source was opened: arXiv:2611.07400, arXiv:2611.11049, arXiv:2610.34330, arXiv:cond-mat/0004231, arXiv:math-ph/0507067 and
  the others named in the proofs. So the credits, and the
  statement that the doubling criterion is theirs, are the authors'. The literature search was not repeated.
- The coefficients of the Potts polynomials were not computed again as polynomials, only tested at five points each. For q = 4 below
  w = 3/32 and q = 3 below w = 19/64 the largest polynomials therefore rest on the authors' two programs, on the three values that CI
  recomputes, and on that test. `verify_potts.py --full` (hours) was not run.
- Not read: `verify.py` (every number it checks was computed again independently), the routines of `verify_potts.py` that recompute
  coefficients, `crosscheck.c`, `crosscheck_potts.c` and the search programs.

### Before this review

No review by another model yet; the readings by agents of the same model are recorded below. A reader should look first at PROOF_POTTS.md 5.3 (half weights) and Lemma 7(b), and at PROOF.md 5.3 (cells that share lines, and the two changes of reading
direction), 5.4 (uniformity in the boundary condition), Lemma 8, and Case 2 of Theorem B.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, e989f5a9cebc806641cef0c2512e8e2139612367, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff e989f5a9cebc 80a991488363 -- problems/four_colour_torus_decay/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. PROOF_POTTS.md lost the same remark in this change. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- The recursion fails to start at N = 4 and N = 6: the defects are 0.634 and 0.365, above the fixed point 0.206
  (scouting pass, floating point).
- Lu's two-number recursion does not converge from the seed at N = 8 (scouting pass, floating point). The one-number form, which
  uses Z(n,m) = Z(m,n), does.
- For odd widths between 16 and 32 the general bound (Lemma 6) at N = 16 gives only a ratio near 0.978; the exact numbers at N = 8 are used instead.
- A gap alone does not give decay on tori, because the number of eigenvalues grows exponentially with the width. The purity gives the needed trace bound (Lemma 8).
- Uniqueness among all Gibbs measures: the argument never sees a boundary on all four sides. On a cylinder the dependence on the top and bottom rows is
  forgotten only at heights of the order of the circumference. Not attempted further.
