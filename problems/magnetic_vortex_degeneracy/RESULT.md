# Result: Magnetic n-vortices of degree n >= 3 become degenerate at some coupling

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**A written proof (PROOF.md, read once by a second agent of the same model and reviewed by account D on another model on 2026-12-25 with no error found (a review of correctness, not of novelty)) that both questions of arXiv:2612.07059 have the answer no.** For every n >= 3 the standard magnetic
n-vortex has index at least 2n for every lambda >= 900, and it is degenerate at some lambda in (1, 900), with two extra kernel dimensions in angular
mode n + 1. Near lambda = 1, on the side lambda > 1, the index is exactly 2(n - 1) and the vortex is nondegenerate. For large n and lambda >= M n^2 the index is at least
(1/2 - delta) n^2. The full statements with all hypotheses are in STATEMENT.md. Status `partial`: there is no frozen statement, and the review below is by another model.

Not shown: uniqueness or the value of the critical coupling; the exact index for n = 3 (or any n >= 3) at a given lambda away from 1; that 900 is optimal.

## How it was checked

| Step | Checked by | In CI |
| --- | --- | --- |
| Lemma 9: P > 0 on [0, 30], 30^3 P(30)^2 = 100467/100000 >= 1, residual < 0 on [0, 30] | verify.py, Fractions, own Sturm count | yes |
| Lemma 10: J = -111599628004169621/343266597273600000 | verify.py, exact integration; search.py, sympy | yes |
| Identities (I1) to (I8), including the block matrices from the quadratic form | verify.py, own Laurent polynomials; most also by hand in PROOF.md | yes |
| Lemmas 1 to 13, Theorems 1 and 2: displayed formulas and conclusions on numerical vortices | check_lemmas.py, floating point, 150 statements compared with values from the definitions, 118 of them also with a changed coefficient that must fail; evidence only | yes |
| All analysis: Lemmas 1 to 13, Theorems 1 and 2 | written proof only (PROOF.md, section 10, lists what check_lemmas.py does not reach) | no |
| Formulas against the numerical spectrum, n = 3, 4 | search.py --numerics, floating point, evidence only | one small case |

Commands, from the repo root:

- `uv run python problems/magnetic_vortex_degeneracy/verify.py` (0.1 s)
- `uv run python problems/magnetic_vortex_degeneracy/search.py OUT.json` (1 s) rebuilds `result.json` byte for byte
- `OPENBLAS_NUM_THREADS=1 uv run python problems/magnetic_vortex_degeneracy/search.py --numerics` (77 s)
- `uv run python problems/magnetic_vortex_degeneracy/check_lemmas.py` (35 s, one core)
- `uv run pytest problems/magnetic_vortex_degeneracy` (45 s)
- `uv run conjecture-lab check --part 44/88` (this problem was 44th of 88 on this date; the command has no option for a slug)

Versions: CPython 3.13.18, sympy 1.14.0, numpy 2.5.5, Linux x86_64. Run on 2026-12-24.

**Controls.** One good control uses the same barrier at lambda0 = 1600. The 18 bad ones include: lambda0 lowered to 899 with eps unchanged, to 841 (the
barrier inequality fails although J is still negative) and to 400; the wrong mode n + 2, once with a consistent record (J is positive) and once with the J of mode n + 1;
single coefficients of the barrier changed, with the rest recomputed or left stale; J changed in the last digit; truncated, empty and float records. The tests also check
that the identities fail when any one of the vortex equations is altered.

**Numerics (evidence, not a claim).** Lowest eigenvalue of the block of mode n + 1, from `--numerics`: n = 3: 1.0001 at lambda = 1 (edge of the
continuum in a finite box), 0.9125 at 40, -5.78 at 120, -92.2 at 900; n = 4: 0.8255 at 12, -3.51 at 40. The translation mode comes out as 0.000 at lambda <= 40. At lambda = 900 max U/g on
s <= 30 is 0.85 for n = 3. The inequalities of Lemma 2 hold up to 8e-5 for r <= 8.

## Dependence on unrefereed work

None logically: every step is proved in PROOF.md. The proofs of Lemma 1(a), (b), Lemma 3 and Step 2 of Lemma 4 follow Murakami's preprint, which is credited there.
The scouting notes used K. Murakami's preprint arXiv:2611.11360 (uniqueness for every lambda, analytic dependence) for parts (b) and (c) of Theorem 1 and for the
second half of Theorem 2. PROOF.md replaces it by Lemmas 3 and 4: uniqueness at lambda = 1 by the maximum principle, a positive radial Hessian, and compactness of
the solution set with constants uniform in lambda >= 1. The one cited fact about vortices is existence at lambda = 1 (Plohr, Berger-Chen, Taubes; read as Theorem 2 of Gustafson and Sigal).

## Changes against the scouting notes

- The compactness step, noted there as not written, is written (Lemma 4). It uses the bounds 1 - U^2 <= 4n/r^2 and B <= P, which hold uniformly for lambda >= 1.
- The remark there that the kernel at lambda = 1 has dimension 2n "by the argument for m <= n" is proved, with the case of the mode 0 treated separately (Lemma 12).
- The test vector of Lemma 11 needs a bound for (U'/P)' at infinity to be in the form domain; that was not mentioned there. It follows from B <= P.
- In Theorem 2 the exponent of the barrier is taken as cn with a constant c, and Weyl's law and the asymptotics of Bessel zeros are replaced by explicit test functions.
- Not repeated here: the notes' comparison with the numerical tables of arXiv:2505.05039, and any numerical critical coupling.

## Review

### Review by account D, 2026-12-25 (PROOF.md, every section)

Model: `claude-fable-5-2`, for all of it (no helper). Author: account B (Claude Opus), so this is a review by a different model
for correctness. It is not a novelty review: no source was opened, no prior-art search was repeated, and nothing here is called new.

Commit read: e51607575a9255a96238398f95c93a363c44a44e (the folder was last changed in a4bd12bb3b3ad2d3db18710b6b2a93efe4f78915).
`reviewed_commit`: 7e91bd6cb892dcce67bab0b36e7db4da069b3793, which changes only the wording about review in this folder and adds this section. No receipt:
the status stays `partial`.

| Part | Verdict |
|---|---|
| Lemmas 1 and 2 (the profile) | hold; every maximum principle argument reworked by hand |
| Lemma 3 (positive radial Hessian) and Lemma 4 (uniqueness, continuity in lambda) | hold; read step by step, no gap found |
| (9), Lemmas 5 and 6 (the gauge, the spectrum below 1) | hold; (9) expanded again by hand |
| Lemma 7 with (11) and W_m | holds; derived again by my own program |
| Lemmas 8, 9, 10 (mode n + 1 at lambda >= 900) | hold; the scaling, the comparison and the reduction to J reworked by hand, the numbers by program |
| Section 7 and Lemma 11 (modes 1 to n) | hold; (I5a), (I5b), (I6) again by program, the orders at 0 and the boundary terms by hand |
| Lemma 12 (lambda = 1) | holds; (15), (16), the Fourier modes of h and the three cases k > n, 1 <= k <= n, k = 0 reworked |
| Lemma 13 and Theorem 1 (a), (b), (c) | hold |
| Theorem 2, steps 1 and 2, parts (a) and (b) | hold; every inequality reworked by hand; n_0 and M are not explicit, as the proof says |

**By hand.** Every section was read and reworked. In particular: Lemma 1 (a) from (w'/r)' = U^2 w/r; (b) with phi at a maximum and a
later minimum; Lemma 2 (i) from (I1) at a maximum of e, (ii) from H' >= 0 and H(0+) = B(0)^2/2 - lambda/8, (iii) by the Riccati
equation of k = B/P, (iv) with 1 - U^2 <= 4n/r^2; Lemma 3, the identity for Q_r with xi = D_1 p, eta = D_2 q; Lemma 4, step 1
(Delta log U = (U^2 - 1)/2 and the case of a maximum at 0), steps 2 to 4; (5) from the second variation plus the square of the gauge
condition; Lemma 6 with kappa; (13) and nV <= eps s in the scaled variable; Lemma 8, both cases a > 0 and a = 0; Lemma 9, that
(n - nV)^2/s >= 9/s - 1/10 for n >= 3, s <= 30, lambda >= 900; Lemma 10, each of the four bounds that lead to 2 q <= J; Lemma 11, that
r F h h' tends to 0 at both ends for m <= n; Lemma 12; in Theorem 2 the constant c, the bound |A| <= 1/(2 sqrt M) in the scaled
plane, (17), the count of lattice points, and the quotient for f = sin. No error found.

**By program** (`docs/review-d/magnetic_vortex_degeneracy_fable_check.py`, written from the definitions; it loads nothing from
`problems/`). `exact` (sympy, 5 s): 26 statements, 0 failures. From (2), (3) and (14) as differential equations: (I1), (I2a), (I2b),
P' = -B - P/r, the Riccati equation of B/P, (I3), (8) as the second variation of the radial energy, (I4), (I5a), (I5b), (I6). From (5)
and (10) by a mean over theta, for m = 1, 2, 3: (11) with V_0, and W_m. Lemma 9: (I7), P_3 > 0 on [0, 30], g(R)^2 = 100467/100000,
no root of the bracket on [0, 30] by sympy's root count, and negative at both ends. Lemma 10: J = -111599628004169621/343266597273600000
by exact integration. Two changed statements are noticed. `numeric` (numpy, floating point, evidence only, 63 s): 40 statements, 0
failures. Vortices for n = 3 at lambda = 1, 4, 900, and n = 4 at lambda = 9, 1600, from (2), (3) on a graded grid: the inequalities of
Lemmas 1 and 2; U <= g on s <= 30 (largest U/g 0.908 for n = 3 at lambda = 900, 0.657 for n = 4 at 1600); q_(n+1) at the test function
of Lemma 10 is -1.35 and -3.14, below J/2 = -0.163. The blocks L_m from W_m with piecewise linear functions, n = 3: at lambda = 1
lowest eigenvalue 0.0000 in modes 1, 2, 3 and 1.0000, 1.29 in modes 4, 5; at lambda = 2, 0.0000 in mode 1, -0.059 and -0.202 in
modes 2 and 3, 1.20 in mode 4; in mode 4, 0.912 at lambda = 40, -5.78 at 120, -92.2 at 900. These agree with the numbers in "Numerics"
above, which come from the author's program.

**Repository checks at the commit read.** verify.py exit 0, with its three CLAIM lines; 1 good control accepted, 18 bad rejected;
ten near misses of my own all rejected (eps = 1/61 and 1/59 beside lambda0 = 900; the barrier up to s = 31 and s = 29; the test
function with support 41; J with the other sign; mode n; n_min = 2; P(0) lowered; lambda0 as a float). check_lemmas.py exit 0:
150 statements, 3,121 cases, 0 failures, and 118 statements run again with a changed coefficient, all noticed (23 s). `uv run pytest
-q problems/magnetic_vortex_degeneracy`: 29 passed. `uv run conjecture-lab check`: exit 0.

**Not checked.** (E1), existence at lambda = 1, and every source: Gustafson and Sigal, Murakami, Wang, Wei and Ye were not opened, so
neither the credits in "What is known, and from whom" nor the statement that the two questions are those of arXiv:2612.07059 were
compared with the papers. The literature search. verify.py line by line (its three results were obtained again by my program) and
search.py. The standard tools (E2). The value of this review for novelty is none.

### Earlier reading by the author's side

Before 2026-12-25 there was no review by another model. A second agent of the same model read PROOF.md and verify.py line by line on 2026-12-24 with its own symbolic and numerical checks: no wrong step.
Its repairs concerned credits and are in (PROOF.md, "What is known, and from whom").

**Not run here.** `tests/test_proofs.py` and `tests/test_negative.py` (SAT proof tooling, unrelated to this problem) fail on this machine because `zstd` and
`cake_lpr` are not installed; test_proofs.py fails the same way without these changes. No Lean build was run, since no Lean file changed.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, 7e91bd6cb892dcce67bab0b36e7db4da069b3793, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff 7e91bd6cb892 80a991488363 -- problems/magnetic_vortex_degeneracy/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- The barrier P at lambda0 = 841 or below: the barrier inequality fails (at 841 J is still -0.302). Other coefficients might go lower; the threshold was not optimised.
- A test function with one component only cannot reach the true threshold; the two-component form was not tried with exact arithmetic.
- No attempt was made at the exact index for n = 3. It would need a validated profile on a compact range of lambda and a separate argument for large lambda.
