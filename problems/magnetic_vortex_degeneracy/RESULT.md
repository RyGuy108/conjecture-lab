# Result: Magnetic n-vortices of degree n >= 3 become degenerate at some coupling

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**A written proof (PROOF.md, read once by a second agent of the same model, by no person and no other model) that both questions of arXiv:2612.07059 have the answer no.** For every n >= 3 the standard magnetic
n-vortex has index at least 2n for every lambda >= 900, and it is degenerate at some lambda in (1, 900), with two extra kernel dimensions in angular
mode n + 1. Near lambda = 1, on the side lambda > 1, the index is exactly 2(n - 1) and the vortex is nondegenerate. For large n and lambda >= M n^2 the index is at least
(1/2 - delta) n^2. The full statements with all hypotheses are in STATEMENT.md. Status `partial`: there is no frozen statement and no review.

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

No review by a person or another model yet. A second agent of the same model read PROOF.md and verify.py line by line on 2026-12-24 with its own symbolic and numerical checks: no wrong step.
Its repairs concerned credits and are in (PROOF.md, "What is known, and from whom").

**Not run here.** `tests/test_proofs.py` and `tests/test_negative.py` (SAT proof tooling, unrelated to this problem) fail on this machine because `zstd` and
`cake_lpr` are not installed; test_proofs.py fails the same way without these changes. No Lean build was run, since no Lean file changed.

## Dead ends

- The barrier P at lambda0 = 841 or below: the barrier inequality fails (at 841 J is still -0.302). Other coefficients might go lower; the threshold was not optimised.
- A test function with one component only cannot reach the true threshold; the two-component form was not tried with exact arithmetic.
- No attempt was made at the exact index for n = 3. It would need a validated profile on a compact range of lambda and a separate argument for large lambda.
