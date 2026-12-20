# Session: t42-harmonic-basis (2026-12-20)

Problem: [Rigorous spherical t-designs on S^2 at Gräf's symmetric sizes for t >= 15](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** does a T-symmetric spherical 42-design with 924 points (k = 77 generic
  T-orbits) exist, provably?
- **Hypotheses:** the two numerical solutions found on 2026-12-18 had Jacobian condition
  number about 1e17 in the invariant-product basis. Hypothesis: that is the basis (powers of
  g1, g2 are nearly dependent on S^2), not the solution; in an orthonormal basis of
  spherical harmonics the same solutions are well-conditioned.
- **Why it matters:** t = 42 is the only size in the table not yet proved (926 proved before).
- **First experiment:** at fresh numerical solutions, the singular values of the Jacobian of
  the Weyl sums sum_x Y_lm(x), l = 1..42, w.r.t. the 154 stereographic coordinates.
- **Falsified if:** the smallest singular values stay near zero in the orthonormal basis
  (a genuinely singular or non-isolated solution).
- **Stop when:** a certificate passes verify.py, or the solutions are shown singular.
- **Changed since earlier attempts:** the residual and the Levenberg-Marquardt step use the
  orthonormal harmonic basis (search_harmonic.py) instead of the invariant products; the
  invariant-product system is used only for the 80-digit Newton step and the Krawczyk test,
  where its conditioning does not matter.

## Outcome

- Conditioning: at three solutions the Jacobian of the Weyl sums has condition number 384 to
  960 (smallest singular value 12 to 28, largest about 1.1e4). The 1e17 was the basis.
- `uv run python problems/symmetric_spherical_designs/search_harmonic.py T 42 4 3`: certified
  at start 0 (residual 4.5e-23, min distance 0.0981, about 70 s), wrote `certificates/T42.json`.
- `uv run python problems/symmetric_spherical_designs/verify.py
  problems/symmetric_spherical_designs/certificates/T42.json`: passes (about 11 s).
- Two other solutions (seeds 1 and 3, other starts) also passed both Krawczyk tests; not
  recorded as certificates.
- Same method finds 216-point 20-designs from random starts in about 2 s (2 of 3 starts),
  where PR #58's LM failed in 1,203 starts.

## Next question

Do T-symmetric designs at about t^2/2 points exist provably for t >= 46, where the smallest
proved size found is (t+1)^2?

## Follow-up (same day): t = 46 to 58

The next question was tried at once. `search_harmonic.py T t 8 1000+t` found and certified
T-symmetric designs at t = 46, 48, 49, 50, 52, 53, 54, 56, 57, 58 (N = 12k at the square
T-system), all passing verify.py (34 to 74 s each). Only t <= 54 is committed, for CI time;
see RESULT.md. O-symmetric starts at t = 46 to 51 failed. t = 60: numerical solution only.
