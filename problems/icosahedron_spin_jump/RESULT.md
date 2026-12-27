# Result: Magnetization jump of the classical Heisenberg antiferromagnet on the icosahedron

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

With H_h = sum over the 30 edges of s_i.s_j - h M on the icosahedron graph, unit vectors s_i, M = sum of s_i^z:

- For no real h does a ground state have 4.7228 <= M <= 5.0992.
- There is exactly one field h* with M < 4.7228 in all ground states below it and M > 5.0992 in all ground states above
  it, and 2.93806 < h* < 2.93808. In units of the saturation field 5 + sqrt 5: 0.40602 < h*/h_sat < 0.40604.
- At h* both kinds of ground state exist, and the magnetization jumps by more than 0.3850. (From the window alone: 0.3764.)
- Every state with M >= 5 has exchange energy H_0 >= -5 sqrt 5 + (M - 2) + (4 + sqrt 5)(M - 2)^2/20. For M > 5 equality holds only
  for the decagon states (STATEMENT.md) and the state with all spins along the field.
- For h* < h < 5 + sqrt 5 the ground states are exactly the decagon states with M = mu(h) = 2 + 10 (h - 1)/(4 + sqrt 5), and
  E(h) = -5 sqrt 5 - 2 h - 5 (h - 1)^2/(4 + sqrt 5). For h >= 5 + sqrt 5 only the state with all spins along the field is one.
- So there is no jump above h*, at saturation included. The upper end of the jump is exactly mu(h*), and 5.10782 < mu(h*) < 5.10786.
- **Below h*:** for 0 < h < h* the ground states are exactly the 4-theta states s3(h) (STATEMENT.md, part (g)), up to automorphisms, rotations about the field and
  reflections in planes that contain it. Their magnetization increases strictly with h.
- **So there is exactly one jump:** E is differentiable at every h > 0 except at h*.
- 2.93806899745 < h* < 2.93806899747. The magnetization jumps from M_3(h*) in (4.71461490, 4.71461491) to mu(h*) in (5.10783815, 5.10783816), by an amount in
  (0.39322324, 0.39322325).
- On the way: E(2.938069) >= -20.068083. The two test states show E(2.938069) <= -20.06808028.

The three points on the fields below h*, on the single jump and on the sharper numbers rest on PROOF_LOWFIELD.md and on an interval computation of about 12 minutes (`single_jump/`) that CI does not repeat in full. The others are checked in
CI up to the deductions in PROOF.md.

This is the jump reported in Phys. Rev. Lett. 94, 207203 (2005) from numerical minimization (there B_c = 2h* = 5.87614, M from
4.71461 to 5.10784, and the same states on both sides). The formulas for the high-field states are in arXiv:1410.3444. The novelty level is "none": no complete novelty record has been made (STATEMENT.md).

Not shown: the exact h*, a closed formula for the angles of the 4-theta states. No part of this is a Lean proof.

## How it was checked

| What | Where | Checked by |
| --- | --- | --- |
| the graph, the test states, all inequalities of the deduction | result.json | verify.py (Fractions), check2.cpp (fixed point with error bound) |
| the two polynomial identities | result.json | verify.py (basis z, u, conj(u), class sums), check2.cpp (x, y, z, every coefficient) |
| the eight positive definite matrices | result.json | verify.py (integer Cholesky with remainder), check2.cpp (congruence, diagonal dominance) |
| above the jump: the 77 positive definite matrices over Q(sqrt 5) | branch.json.gz | verify_branch.py (leading minors, exact), check_branch.cpp (congruence, diagonal dominance, with error terms) |
| above the jump: the identity for the average over the automorphisms | branch.json.gz | verify_branch.py (class sums, integers), check_branch.cpp (all 120 images in x, y, z, modulo seven primes with a size bound) |
| above the jump: the 73 relations, the ten-vertex graph, the numbers | branch.json.gz, result.json | verify_branch.py, check_branch.cpp |
| below the jump: exclusion outside a tube (X), convexity in the tube (T), comparison of the axes (P), gluing, numbers | single_jump/ | run.py: x.cpp, t.cpp, p.cpp, glue.py, corollary.cpp (interval arithmetic). **Not in CI**, except one slab each of X, T, P with the gluing |
| the same boxes and patches again | single_jump/ | check_x.py (all boxes; part of run.py), check_tp.py (all P patches, every second T patch; run once), both off-CI |
| the lemmas and displayed formulas of PROOF.md and PROOF_LOWFIELD.md, on explicit states | both | check_lemmas.py with check_lowfield.py (floating point; a test of the text, not a proof) |
| the argument from these facts to the theorems | PROOF.md, PROOF_LOWFIELD.md | see Review |

```sh
uv run python problems/icosahedron_spin_jump/verify.py        # 15 to 25 s
cd problems/icosahedron_spin_jump
g++ -O2 -std=c++17 -o /tmp/check2 check2.cpp && /tmp/check2 result.json    # 10 to 17 s
cd ../..
uv run python problems/icosahedron_spin_jump/verify_branch.py      # 4 to 6 s
cd problems/icosahedron_spin_jump
gunzip -c branch.json.gz > /tmp/branch.json
g++ -O2 -std=c++17 -o /tmp/check_branch check_branch.cpp && /tmp/check_branch /tmp/branch.json result.json    # 15 to 25 s
uv run python problems/icosahedron_spin_jump/check_lemmas.py       # 30 to 35 s; with --controls about 60 s
uv run python problems/icosahedron_spin_jump/single_jump/run.py       # the whole low-field computation, 12 minutes on one core
uv run conjecture-lab check          # all problems
uv run pytest problems/icosahedron_spin_jump
```

Run on 2026-12-24 with Python 3.13.18 and g++ 13.3.0 on one core of a 2.6 GHz Xeon. Output of verify.py:

```text
two certificates with matrices of sizes 555, 468, 270, 92; 485 classes of monomials compared
CLAIM: E(2938069/1000000) >= -20068083/1000000
CLAIM: for no real h does a ground state of H_h on the icosahedron graph have magnetization M with 47228/10000 <= M <= 50992/10000
CLAIM: critical field h* > 293806/100000
CLAIM: critical field h* < 293808/100000
CLAIM: magnetization jump at h* > 3764/10000
```

Output of check2, which is not run by `conjecture-lab check`, but by pytest where g++ is present:

```text
graph, test states and deduction hold: M = 4.7146149111, 5.1078381540; H = -20.068080279477, -20.068080280476; bound on the window -20.068079947032
window_certificate: matrix of size 555 positive definite (dominance margin 1.000)
window_certificate: matrix of size 468 positive definite (dominance margin 1.000)
window_certificate: matrix of size 270 positive definite (dominance margin 1.000)
window_certificate: matrix of size 92 positive definite (dominance margin 1.000)
window_certificate: identity holds, 113680 Cartesian monomials compared
energy_certificate: matrix of size 555 positive definite (dominance margin 1.000)
energy_certificate: matrix of size 468 positive definite (dominance margin 1.000)
energy_certificate: matrix of size 270 positive definite (dominance margin 1.000)
energy_certificate: matrix of size 92 positive definite (dominance margin 1.000)
energy_certificate: identity holds, 113680 Cartesian monomials compared
ACCEPTED: window [47228/10000, 50992/10000], h* in (293806/100000, 293808/100000), jump > 3764/10000
```

A build with `-fsanitize=undefined` gives the same output and no report (34 s).

Output of verify_branch.py:

```text
77 positive definite matrices of total size 476; 1467 classes of monomials compared
premises from result.json, checked by verify.py: the window and the bounds for h*
CLAIM: no state with M >= 5 has H_0 < -5 sqrt(5) + (M - 2) + (4 + sqrt(5)) (M - 2)^2 / 20
CLAIM: no state with M > 5 has H_0 = -5 sqrt(5) + (M - 2) + (4 + sqrt(5)) (M - 2)^2 / 20, except the decagon states and the state with all spins up
CLAIM: upper end of the magnetization jump at h* > 510782/100000
CLAIM: upper end of the magnetization jump at h* < 510786/100000
CLAIM: magnetization jump at h* > 3850/10000
```

Output of check_branch, which pytest runs where g++ is present:

```text
graph and ring hold
deduction holds: upper end between 510782/100000 and 510786/100000, jump > 3850/10000
73 relations hold
77 matrices positive definite (smallest dominance margin 1.000)
identity holds: 373578 Cartesian monomials compared, 163 with a nonzero coefficient; coefficients below 2^323, modulus above 2^426
ACCEPTED: H_0 >= -5 sqrt 5 + (M - 2) + (4 + sqrt 5)(M - 2)^2 / 20 for M >= 5, and the relations for equality
```

A build with `-fsanitize=undefined` gives the same output and no report (18 s).

## The fields below h* (single_jump/)

`run.py` compiles the programs, runs all slabs, glues them, and checks every box again. It needs g++ and a processor with AVX. Full run from nothing on 2026-12-25 with the final code (g++ 13.3.0, Python 3.13, one core
of an Intel Xeon at 2.10 GHz):

```text
compiler: g++ (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0 -O2 -mavx -frounding-math -ffp-contract=off
exact checks passed; layers [[0, 2, 4], [5, 8, 9], [6, 10, 11], [1, 3, 7]]   [0 s]
interval operations: 2000000 random tests   [1 s]
T: all 57 slabs finished   [166 s]
P: all 47 slabs finished   [47 s]
X: all 63 slabs finished   [408 s]
T: slabs 57 columns 1689 cover the triangle, patches overlap; h range 0 24069/8192
P: slabs 47 patches 2411 cover; pairs with T columns 23884, distance of alpha_0 from the ends >= 0.245456
h=0: 4|e| inside the T intervals by 0.272322; least alpha_0 2.735457
X: slabs 63 tube boxes 114468 pairs 183500, distance from the ends of the T intervals >= 0.052890
GLUE OK   [8 s]
M_3'(h) on [0,TOP]: POSITIVE, between 1.524198 and 2.272506
branch starts at cos t_i=N_v.e3, h=0: yes
h* in [2.9380689974594128,2.9380689974617971]
M_3(h*) in [4.71461490465077,4.71461490465632]
mu(h*) in [5.10783815130322,5.10783815130704]; jump in [0.393223246646896,0.393223246656275]   [3 s]
second check of the boxes: CHECK X all:0/1 OK   [98 s]
compared with the recorded run: 169 of 169 files identical
VERIFIED   [731 s]
```

The logs of the slabs add up to 1,235,906 accepted boxes and 114,468 tube boxes in 63 slabs of h (X), 1689 columns with 21,797 patches in 57 slabs (T), and 2411 patches in 47 slabs (P). The SHA-256 sums of all 167 uncompressed
record files are in `single_jump/SHA256SUMS`; the T and P records are in `single_jump/records/`, the X records (20 MB) are not kept. Four full runs gave identical record files: the author's,
the second reader's, and two with the code here, after the repairs of the second reading. (The earlier of these two stopped before the last line, because check_x.py returned a wrong exit code after accepting all boxes; that is repaired.) (The code was also reformatted with clang-format and ruff; the programs compiled before and after that were
byte-identical.) One slab each of T, P and X (28, 25, 38) also gives the same file when compiled with -O0. T and P use only +, -, *, / and the square root. X takes its multipliers from a floating-point solver that uses the logarithm of
the C library, so another library may give other, equally valid records.

*Second checks.* `check_x.py` accepts all boxes, by another basis, another concave minorant and ordinary rounding with an a-priori error bound. `check_tp.py` (python-flint, balls of 100 bits; not a dependency of this
repository) was run once, on the same records, before they were moved here: all 2411 P patches and 10,897 of the 21,797 T patches pass, 37 of the latter only after they were cut into 8, because its norms are coarser. It takes
about 35 minutes for P and 2 hours for all of T.

*Negative controls* (`uv run python problems/icosahedron_spin_jump/single_jump/controls.py DIR`, DIR the work folder of a finished run; 25 s): all 12 fail as they must. Fields above h*; the 2-fold or the 5-fold axis as the reference; alpha windows that
are too wide on either side; multipliers changed by 0.1; boxes enlarged 1.5 times; one box, one column, one alpha patch or one P patch taken out of a record; an accepted box called a tube box.

pytest compiles the programs, runs the slabs T 0, P 0 and X 20, compares them with the recorded run, glues them with the recorded T and P, and runs five of the controls (about 20 s; skipped without g++ or AVX).

## The test of the text

`check_lemmas.py` tests the text of PROOF.md and PROOF_LOWFIELD.md: 217 statements, about 165000 cases, 92 of the statements on parts 1 and 2. The graph comes from the coordinates of the regular
icosahedron, energies from sums over edges, ground states at 18 fields from minimization with 60 random starts each, and the certificates are evaluated at random
states. It found no wrong formula. With `--controls` it replaces each of the 110 printed formulas and numbers by a wrong one, and every change is noticed.
pytest runs both. For part 3 the critical points come from Newton's method in separate code, and class minima from random starts. What it does not reach is listed at the top of each proof.

**Controls.** The good control is another certificate, from a rerun of `builder/`, with a weaker statement. There are 17 bad
ones, and both checkers reject each of them: g or the energy floor raised by 10^-9; one matrix entry changed by one unit of
the common denominator (about 10^-24 and 10^-21), in each certificate; an edge switch that keeps the graph 5-regular; the graph relabelled; a
test spin off the sphere by one unit in a numerator; a window wider by 0.0001 on either side; a bracket for h* that is
too narrow; a block missing, a block truncated, no blocks, an entry given twice, a float, a file cut short; and
one in which weight is moved between two entries so that the identity stays true while a matrix is no longer positive
definite.

*Controls for the branch above the jump.* The good control is a certificate from a rerun of `builder/branch/` with other rounding,
renamed sites and weaker bounds. There are 21 bad ones, and both checkers reject each of them. Among them: one matrix entry changed by one unit of the common
denominator (about 4 * 10^-85), in the rational or in the sqrt 5 part; one coefficient of a form; the denominator plus 1; blocks that are not positive definite but cancel, so
that the identity stays true; a block with the entry 2 - sqrt 5, which is negative for the root used and positive for the other one; a form with a
zero matrix, which would let any relation be "shown"; a relation missing, changed, or with a map that is not an automorphism; a 5-regular
graph that is not the icosahedron; bounds one unit too sharp; missing blocks, a wrong factor, a float, a cut file.

*Two further checks in floating point, not kept here.* The average over the 120 images was evaluated directly, with 120 digits, from the record at two random states
(M = -0.70 and M = 7.89), with the automorphisms from networkx: it agrees with f to 10^-116, while p itself varies between images from 8.1 to 20.5 and from 6.9 to 16.5.
And 40 constrained minimizations of f at each of 20 values of M found the minimum 0 to rounding for 4.93 <= M < 12, -0.006 at M = 4.9 and -0.028 at M = 4.8.

The script of the pilot work, which has a third expansion code, accepted the window certificate in its original
format (13 s, run again on 2026-12-24; its positivity step uses floats, so it is not kept here).

**What the two checkers share:** the file result.json, its reading as orbits of matrix entries (written twice), and the
author. verify_branch.py and check_branch.cpp share the file branch.json.gz, the bounds for h* read from result.json, and the author.

`search.py` looks for low-energy states numerically. Near h* it finds only the two known local minima among the lowest values
(200 random starts at each of 6 fields, 17 s). This is evidence, not part of the proof.

`builder/README.md` and `builder/branch/README.md` say how to make the certificates again (about 2 and 4 minutes).

## Review

### Review by account D, 2026-12-25, second part: the review completed (the interval programs read, every box and patch proved again with separate code, the certificate of part 2 checked with separate code)

Model: `claude-fable-5-2`, for account D and for the helper that did the reading of the programs (it was started on that model and its report
states it). Authors: account A or B on Claude Opus, so this is a review by a different model for correctness. It is not a novelty review: no source
was opened, no search was repeated, and nothing here is called new.

Commit read: f15de20065effe6ce36be536d9475528ef9e99a8. `reviewed_commit` is set to it. This part closes the two gaps of the first part below: the code of the interval
programs in `single_jump/`, and the certificate of part 2 (branch.json.gz).

**Verdict: the claim holds as stated.** The interval programs test what Propositions X, T and P need, no error was found that can let a false
statement pass, and all three propositions were proved a second time from the records alone by a program that shares no code with the authors'.
Eleven corrections are listed for the authors; none changes a record, a number or a statement.

| Part | Verdict | Who |
|---|---|---|
| The 15 programs of `single_jump/`, line by line | hold; eleven corrections that change no result (D1 to D11 below) | the helper; account D read the interval type and its operations in core.hpp and the source lines of D1 to D4 and D11 |
| Proposition X: 1,235,906 accepted boxes, 25,231 boxes outside the triangle, 3,266 boxes with alpha too large, complete trees in all 63 slabs | proved again in Arb balls of 128 bits | program by the helper; run in full by the helper and again by account D |
| Proposition T: 21,797 patches in 1,689 columns of 57 slabs, conditions (a) to (d) of Lemma L6; cover and overlap of the patches of every column | proved again in Arb balls | the same |
| Proposition P: 47 families and 2,411 patches (2,364 ordinary, 47 that contain e3) | proved again in Arb balls | the same |
| The certificate of part 2 (77 matrices, the identity over the group, Lemma 7, Lemma 8, the numbers) | accepted by an exact program with integers and fractions only | program by the helper; run by the helper and by account D |
| The gluing of section 5 and Corollary L10 | read (glue.py and corollary.cpp line by line), not proved again with separate code | the helper |

**Who did what.** The helper read the programs, wrote the two programs below and ran them. Account D then checked its main findings before writing
this: read `core.hpp` lines 14 to 110 (an interval is the pair (n, u) for [-n, u], so that every end comes from an operation rounded upward; the
product takes the largest of four upward-rounded products for each end; `inv` and `isqrt` stop the program on a divisor that contains 0 or a
negative radicand; `start()` sets upward rounding and tests it with volatile operands; `noexceptions()` stops on the invalid, division-by-zero
and overflow flags); looked up the source lines of D1 to D4 and D11; computed the least overlap of the T patches with a few lines of its own, which
corrected the helper's first figure (it had written "exactly 2^-29"; the value is 67108835/2^55); read in the Arb program the block of definitions,
`x_read`, `x_replay`, `x_box`, `x_slab`, `ldl_positive`, `newton_kantorovich`, `t_patch` and `t_overlaps`, and in the certificate program the
arithmetic in Q(sqrt 5), `positive_definite`, `expand`, `target20` and `identity`, and found no error in them; and ran both programs in full in
the form in which they are committed. `ClassSystem`, `family` and `p_patch` of the Arb program (systems 2 and 3 and the tests of Proposition P)
and the other routines of the certificate program were read by the helper only.

**The reading of `single_jump/`.** Read line by line: core.hpp (576 lines), ico.hpp (217), f3.hpp (139), x.cpp (617), t.cpp (133), t0.cpp (35),
p.cpp (387), corollary.cpp (159), glue.py (164), slabs.py (50), recs.py (97), exact.py (164), check_x.py (147), check_tp.py (729), run.py (165).
Not read: controls.py and the table tab.txt, which only proposes numbers. What was established:

- *Outward rounding.* Every interval operation encloses the exact result if the processor rounds upward: `+`, `-`, `*`, `pmul`, `ppmul`, `sqr`,
  `inv`, `/`, `isqrt`, `mag`, `pos`, `neg`. The mode is set once and tested at run time. With `-frounding-math -ffp-contract=off` the compiler may
  not fold or reorder what depends on the mode. Every constant that enters a bound is exact in binary or is an interval built at run time, with
  one exception (D3).
- *NaN and exceptions.* Every accepting test is written so that a NaN refuses, except through the maximum `mx` (D4); the sticky flags are tested
  before any record is written, and no source clears them.
- *The inequalities.* The matrices of `checkI` in x.cpp were derived again by hand from psi and psi_1 of Lemma L3 and agree with the code; the
  inequality is strict, a box whose kappa contains 0 is refused, all 16 corners are visited, and U(h) uses the upper end of the test energy.
  `validate` computes upper bounds Y, Z1, Z2 and accepts only if Z1 < 1, Y + Z1 r + Z2 r^2 <= r and Z1 + 2 Z2 r < 1, as Lemma L5 asks; t.cpp
  then tests (b), (c) with tau = 3/8, and (d); p.cpp tests the family, Lemma L5 in degree 6, (b), (c), the vertex condition, alpha_0, and the
  energy difference with the error of Lemma L8, in the first slab after division by t_0^6, which rests on Lemma L9 and not on a numerical test.
- *No box is dropped.* Every limit (depth, time, least radius) ends in a message and a non-zero exit with no record. No record holds a verdict:
  glue.py, check_x.py and check_tp.py compute again. What glue.py takes on trust is which boxes and patches the C++ programs accepted; the third
  check below does not.
- *The slabs.* slabs.py asserts that they are contiguous from 0 to TOP (T, P) and to HX (X) with exact ends, and glue.py that every record header
  is its slab.

**The third check, in ball arithmetic** (`docs/review-d/icosahedron_spin_jump_helper_arb.py`, 1,387 lines, written by the helper; needs
python-flint 0.9.0, which is not in the repository's environment). It loads no code from `problems/`. It reads the T and P records of
`single_jump/records` and the X records of a full run (they are not stored in the repository; the ones used are those of account D's run of
the first part, whose SHA-256 equal `single_jump/SHA256SUMS` for all 63). Everything else is built from the definitions of PROOF_LOWFIELD.md:
the vectors N_v in balls, the graph by rule (F1) in Z[phi], the layers and azimuth vectors of (F5), the Lagrangian of section 3, and Lemmas
L3, L5, L6 and L8. A comparison of two balls counts only if it is certain; floating point only proposes numbers. It differs from the authors'
programs: for X it uses no basis of the space orthogonal to m*, but shows the 13 x 13 matrix of (y, 1) -> 2 psi~ + 2^44 (m*.y)^2 positive
definite by an LDL^T decomposition in balls, with a test state of its own, and replays the bisection tree in exact fractions, where the volumes
of the leaves must add up to the root; for T and P it finds its own polynomials, so its enclosures are not those of t.cpp and p.cpp. It is
separate code, not a blind one: the helper had read the authors' programs first.

| Kind | Slabs | Proved | Failures | The helper's run | Account D's run of the committed file |
|---|---|---|---|---|---|
| X | all 63 (62 and the one with the cut) | 1,235,906 of 1,235,906 accepted boxes; 25,231 S and 3,266 A boxes; 114,468 tube boxes need no inequality | 0 | in parts, 29 min | exit 0, 1,567 s |
| T | all 57 | 21,797 of 21,797 patches in 1,689 columns: 21,760 as recorded, 37 after a split into 8 | 0 | in parts, about 2.5 h of processor time | exit 0 in three processes: 1,075 s, 3,929 s and 1,719 s |
| T | all 57, exactly | the patches of each column are ordered, reach both ends of its interval, and consecutive ones overlap by at least 67108835/2^55 (about 1.86e-9), over 20,108 pairs | 0 | | printed by each T run; also by account D's own lines |
| P | all 47 | 47 families; 2,411 of 2,411 patches: 2,364 ordinary and 47 that contain e3; alpha_0 within the recorded band widened by at most 1.4e-3, where glue.py has a margin of 0.245 | 0 | in parts, 33 min | exit 0, 1,711 s |
| self-test | | 20 cases: the recorded inputs pass and each of 16 wrong inputs fails (a shifted or enlarged box, a changed constant or multiplier, a reversed inequality, a changed byte of the tree, a tile at e3 treated as ordinary, a shifted field or band) | 0 | 18 s | exit 0 |

The numbers of accepted and tube boxes are those of the proof text. The helper's runs were made while it still corrected its program in two
places (a type error in the slab with the cut, and the printed form of the least overlap); account D's runs are of the file as committed
(SHA-256 a5216b145e69e9e5...).

The authors' second check, which the first part could not run, was run by the helper with python-flint: `check_tp.py P all` exit 0, 2,411 of
2,411 patches (37 min); `check_tp.py T all 2` exit 0, 10,898 patches, 34 of them after a split (72 min). Account D did not repeat these two runs.

**The certificate of part 2** (`docs/review-d/icosahedron_spin_jump_helper_branch.py`, standard library only, integers and fractions; a number
a + b sqrt 5 is a pair; nothing loaded from the repository). It checks what PROOF.md, part 2, takes from branch.json.gz: (1) the edge list is the
graph of the icosahedron, with 120 automorphisms by a search of its own; (2) Lemma 8 (a), (b) by exhaustive search, and for (c) that
x (x - 4)(x + 1)(x^2 - 5) annihilates the circulant matrix and the traces force the multiplicities; (3) all 77 matrices are positive definite, by
an exact LDL^T decomposition over Q(sqrt 5), the sign of a pivot a + b sqrt 5 decided by comparing a^2 with 5 b^2; (4) the identity
(1/120) sum over g of p(gs) = f(s) as an identity of polynomials: every one of 262,288 basis monomials in 2,554 orbits is compared, with no
random points; (5) Lemma 7: the five recorded combinations are polynomials in the z_v alone and give the 6 antipodal pairs and the 45 relations
(R1), the 15 relations (R2) and (R3); (6) identity (7) and the numerical bounds, exactly. Account D's run of the committed file: exit 0,
`ACCEPTED: 77 matrices positive definite, the identity and the relations hold exactly`; `--self-test`: 15 of 15 wrong records rejected for the
stated reason (a matrix entry changed by one unit in either part, a block with the entry 2 - sqrt 5, two blocks that cancel in the identity with
one of them indefinite, a combination left out, a map that is not an automorphism, a bound one unit too sharp, and others); the two runs and the self-test of the third check took 123 s together.
That each of the four later combinations is needed shows that the test of item (5) is not vacuous. This is another method than verify_branch.py
and check_branch.cpp, which compare classes of monomials; the first part of this review had tested the identity only at random points.

**Corrections for the authors.** None can let a false statement pass as the programs are used, and none was applied here, because a change of
the programs would need a new full run and new records. The file and line numbers are those of the commit read.

| # | Where | What | Why it does no harm now | Suggested correction |
|---|---|---|---|---|
| D1 | t.cpp:102-104, p.cpp:122, 216-217 | records are printed with `%.17g` while the rounding mode is upward, so a printed decimal can lie above its double by more than half an ulp: of the 64,423 numbers that are not box numbers, 288 are surely read back as the next double and 4,156 more may be | the box numbers print exactly; the overlaps (at least 1.86e-9) and the margins of glue.py (0.052, 0.245) are far above one ulp; the second and third checks prove the patches as they are read | print with `%a` and read with `float.fromhex` |
| D2 | t.cpp:59, glue.py:78 | the overlap of consecutive alpha patches is tested with `>=`, but Lemma L6 needs an overlap of positive length | the least overlap is 67108835/2^55 > 0 | `>` |
| D3 | p.cpp:88, corollary.cpp:40 | `third = 2. / 3` is correct only if it is rounded upward at run time | it is, under `-frounding-math` (confirmed for Apple clang 21 with a test program; the records of the g++ run are identical); the third check uses the exact 2/3 | `nextafter(2. / 3, 1.0)`, or a test `3 * third >= 2`, and a test in `start()` that a constant is not folded |
| D4 | core.hpp:46 | `mx(a, b) = a > b ? a : b` loses a NaN in a | `noexceptions()` runs before every record is written (x.cpp:594, t.cpp:124, p.cpp:378, corollary.cpp:156) | `(a > b \|\| a != a) ? a : b` |
| D5 | core.hpp:327, 331, 346 | `evalG` drops monomials silently and `evalH` can write out of bounds for degrees that are not used | every caller has d = 3 or 6 and dout = 2d | stop on d < 1 or dout < 2d |
| D6 | x.cpp:264, 581-583 | x.cpp does not assert that the corners of a box are exact doubles | recs.py and the third check replay the tree and assert it | assert it in x.cpp |
| D7 | f3.hpp:21-23 | the layers of e3 are found by sorting midpoints | the four values are more than 0.3 apart; exact.py and the third check find the layers in Z[phi] | assert in intervals that the layers are separated |
| D8 | corollary.cpp:118-119 | `ev` evaluates a polynomial without the test \|t\| <= 1 | it is called with \|t\| < 0.05; Corollary L10 is not used by X, T, P | add the test |
| D9 | PROOF_LOWFIELD.md, Proposition X and section 8 | "a second cover, for h = HX only": the program covers the slab [HX - 1/2048, HX]; and check_tp.py is not ball arithmetic throughout | wording | **applied** in this review (see below) |
| D10 | t0.cpp:12 | the reference of the test of the interval operations is `long double`, which is a double on arm64 | a test, not part of the proof; on x86 it has the extra precision | compare with exact integers |
| D11 | core.hpp:505-506 | a loop that does not end if Z2 = 0 | Z2 > 0 for every system used; a hang is not a false pass | stop on Z2 = 0 |

**What this review changed in the folder.** Text only: in PROOF_LOWFIELD.md the sentence on the second cover in Proposition X, the description of
check_tp.py in section 8 with a sentence on the third check, and the note at the top on who read it; in STATEMENT.md one sentence on the review;
this section. No program, record, control or test was changed. `uv run pytest problems/icosahedron_spin_jump` after the change: 46 passed, 1 skipped (196 s), as before.

**Not checked.** The gluing of section 5 and Corollary L10 with separate code (glue.py and corollary.cpp were read; the third check repeats only
the cover and overlap of the alpha patches and that alpha_0 lies in the recorded band); that the pieces of the 4-theta family on the 47 slabs are
one branch, beyond that band; in (F5) the matrix K, which the third check takes by rounding and compares with the printed one; `ClassSystem`,
`family` and `p_patch` of the third check by account D; the interval programs under g++ on Linux by the helper or by account D (the recorded run
is the authors'; account D's run on arm64 gave identical records); controls.py; verify.py, verify_branch.py, check2.cpp and check_branch.cpp
line by line; search.py and `builder/`; the written deductions of part 2 by a program (Proposition 6, Lemma 7, Proposition 9, Theorem 10 and
Corollary 11 were read by hand in the first part); every source and the literature search; the cited textbook facts of section 8. The third
check and the certificate program need python-flint or run for minutes, and are not run in CI.

### Review by account D, 2026-12-25, first part (both proofs read, all programs run; the code of the interval programs not yet read)

Model: `claude-fable-5-2`, for all of it (no helper). Author: account A or B on Claude Opus, so this is a reading by a different model for
correctness. It is not a novelty review: no source was opened and no search was repeated, and nothing here is called new.

Commit read: 3a081f998a1113b6efe9f58da5d7eadf9e47540e (the folder was last changed in d2000bac808fd3eddd9035015818edc92047998b). At the end of this first part `reviewed_commit` was **not** set, because two things
that the claim rests on were not checked independently: the code of the interval programs in `single_jump/`, and the certificate of part 2
(branch.json.gz). Both were checked in the second part above.

| Part | Verdict |
|---|---|
| PROOF.md, part 1: the window, the bounds for h*, the jump (Lemma 3, Propositions 4 and 5, the Theorem) | holds: text reworked by hand; the record checked again with separate code |
| PROOF.md, part 2: the ground states above h* (Proposition 6 to Corollary 11) | no error found in the text; the certificate checked only by the authors' two programs, which I ran; the conclusion agrees with my numerical minimization |
| PROOF_LOWFIELD.md: Lemmas L1 to L9, sections 5 to 7, Theorem L, Corollary L10 | no error found in the text, every step reworked by hand |
| Propositions X, T, P and the gluing (the interval computation) | run again in full on another compiler and processor, records identical; the code was not read |

**By hand.** PROOF.md, both parts, before this session's second half; PROOF_LOWFIELD.md line by line: Lemma L1 (the axis, the chamber, the sign of alpha),
L2 with its addition, L3 (the substitution z = (b/4) m* + y, concavity in the box, that C >= 0 on the complement of m), L4, L5 (the contraction, the
invertibility of J, uniqueness in the larger ball), L6 (om = 0, the splitting p = p_0 + p_1, Phi'' by Cramer's rule), L7 (independence of the three
functionals, the derivative of Phi at alpha_0), L8 (Taylor and Euler), L9 (i) to (v), the use of L9 for the division by t_0^6, the argument near the axis
e3, section 6 (the chain of inequalities; in (ii) the matrix R = B^T B - I, the sums over a layer, the cube roots of unity, the signs eps_i), and
section 7. No error found.

**By separate programs** (`docs/review-d/icosahedron_spin_jump_fable_check.py`; it loads no code from this folder).

- `facts` (exact arithmetic in Q(sqrt 5), under 1 s): 28 statements, 0 failures. (F1) to (F5): the products N_u.N_v, the graph of the rule and an
  isomorphism with the edge list of result.json, AN = -rN, N^T N = 4I, the minimal polynomial and the traces that give the multiplicities 1, 5, 3, 3,
  the rank of the N_v N_v^T, the three reflections, their angles and the group of order 120 they generate, the layers of e3 with J and K, and that
  every layer meets the mirror plane.
- `sos` (about 1 minute): 21 statements, 0 failures. From result.json: 120 automorphisms by a search of my own; the two test states; the deduction of
  the window and of the bounds for h*, written out again (the bound of the window exceeds the test energies by 3.3 * 10^-7; 2.9380619 < h* < 2.9380761);
  both polynomial identities at 12 random points of the twelve spheres over the field with p^2 elements, p = 2^61 - 1, which is another method than the
  comparison of classes of monomials in verify.py; and all eight matrices positive definite by an exact bound: numpy proposes a shift and a factor, and the
  remainder is computed in integers (least eigenvalues about 4 * 10^-10 to 1.5 * 10^-9, shifts at least 2.1 * 10^-10, remainders at most 1.6 * 10^-15).
- `numeric` (floating point, evidence only, 48 s): 32 statements, 0 failures. The least energy of 400 descents from random states at 14 fields from 0 to
  7.5 agrees with the 4-theta family below h*, the decagon family between h* and h_sat and the aligned state above, to 5 * 10^-9; no state found has M
  in the window; h* = 2.93806899746 as the zero of F_3 - E_u, the jump from 4.714614902 to 5.107838151; and at the ten fields from 2.2 on, every
  descent that reaches the least energy has the z components of the state of the family (largest difference 3.4 * 10^-4). At smaller fields the
  descents do not separate the axes, whose energies differ by a quantity of the size h^6, so part (ii) of Theorem L is not tested there.

**The authors' programs, run at the commit read** (Apple M1 Pro, Python 3.13.18, Apple clang 21.0.0). verify.py exit 0 (8 s) with its five CLAIM lines;
verify_branch.py exit 0 (5 s); check2 exit 0, ACCEPTED (3 s); check_branch exit 0, ACCEPTED, 77 matrices (13 s); check_lemmas.py exit 0, 217
statements, 165,608 cases, 0 failures (31 s); controls 1 good and 17 bad, 1 good and 21 bad, through `uv run conjecture-lab check`, exit 0;
`uv run pytest problems/icosahedron_spin_jump`: 46 passed, 1 skipped (155 s). The skipped test is the sample of the interval computation, which
asks for an x86 processor.

**The interval computation, on another platform.** `single_jump/run.py` does not run on this machine as it is, for two reasons that have nothing to do
with the mathematics: the flag -mavx does not exist for an arm64 target, and on a file system that ignores case the program `t` and the folder `T` of
the work folder are the same name. I ran it unchanged through a compiler wrapper that drops -mavx, with the work folder on a case-sensitive volume:
`--sample` exit 0 (T/0, P/0 and X/20 are the recorded files); the full run with 6 jobs ends with VERIFIED after 193 s, the interval operations pass
their 2,000,000 random tests, all 63 + 57 + 47 slabs finish, glue.py and the second check of all boxes pass, and 169 of 169 files are identical to the
recorded run, the X records included. `controls.py`: 12 of 12 changed inputs fail as they must. So the records do not depend on g++ or on x86.
This is a second run of the same code, not a check of the code.

**Not checked.** The code of core.hpp, x.cpp, t.cpp, p.cpp, corollary.cpp and glue.py line by line; check_tp.py (needs python-flint, not installed);
the certificate of part 2 with separate code; verify.py, verify_branch.py and the two C++ checkers line by line; search.py and `builder/`; every source
(Schroeder, Schmidt, Schnack and Luban 2005 and the others in STATEMENT.md) and the literature search; the cited textbook facts of section 8.

**For the authors.** (1) run.py and the test in test_problem.py could drop -mavx where the target is not x86 and name the three programs so that they
do not collide with the folders T, P, X. (2) Nothing else.

### Earlier readings by the author's side

PROOF.md: one reading by a second agent of the same model on 2026-12-24, both parts, with separate check code: no error found. Before 2026-12-25 no
other model had read it; the four checkers still need a reading by another model.

PROOF_LOWFIELD.md and `single_jump/`: one reading by a second agent of the same model on 2026-12-25, with separate check code: every step was derived again; no wrong step; verdict "holds after repairs". All repairs are in:
a sentence on T columns that only touch a P patch, with the test in glue.py extended to them; a sentence on why the coefficients a_k vanish on the whole patch; one line of corollary.cpp that used a rounded product as if it were
exact (the repair changed the last printed digit of the size of the jump); a test for floating-point exceptions at the end of each program; two comments. None changed a record or a number in the text. Its own checks included a
direct evaluation of the bound at 15,120 points of 2520 boxes, 174 of the tightest boxes in 200-bit balls, true zeros of 18 patches, and 3 million random interval operations against exact integers.
Before 2026-12-25 no other model had read this part either. It is the part that most needs it: the computation (X above all), Lemma L9 and Lemma L7. The review above reworked Lemmas L7 and L9, ran the computation again, and in its second part had the code read line by line and every box and patch proved again with separate code.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, f15de20065effe6ce36be536d9475528ef9e99a8, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff f15de20065ef 80a991488363 -- problems/icosahedron_spin_jump/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. PROOF_LOWFIELD.md lost the same remark in this change. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

From the notes of the pilot work (floating point, not repeated here):

- One Lagrange multiplier per spin (the diagonal semidefinite bound) fails in a field: it does not see that spins have only
  three components.
- Sums of squares with monomials of degree at most 2 are not enough at the jump: the bound is lower than the energy of the test
  states by 0.008 to 0.010 for every c that was tried.
- With degree 3 on single sites and edges but no triangles, a jump can be shown (at c = 1/2, m = 4.925, h0 = 2.938), but only
  the window 4.877 to 4.973. That certificate is implied by the one here and is not stored.
- The general solver clarabel stalled on this problem with a wrong fourth digit; the small solver in `builder/ipm.py` did not.

For the fields below h*:

- An exact sum of squares that touches the 4-theta family, as above h*: at h = 1 the magnetization of the family satisfies no integer polynomial of degree at most 40 with small coefficients (LLL with 1200 digits).
- One approximate certificate per cell of h or M: it excludes windows of M, but each has a positive error, so a jump smaller than that error always survives.
- Convexity alone: E is concave whatever the states are, and nothing in that excludes another kink.
- One multiplier per spin without the class C(e): not tight, because A + L has one negative eigenvalue on the family, about -0.033 h^2 for small h. On the vectors orthogonal to m it is >= 0, and this is what the proof uses.
- In a draft of the argument, the critical point with alpha free was taken for the minimum over alpha without proof (now Lemma L7), and the vanishing gradient at the 3-fold axis was drawn from a symmetry that F, defined only over the triangle D, does not have (now
  from n1 = n2 = 0, with a uniqueness radius).
