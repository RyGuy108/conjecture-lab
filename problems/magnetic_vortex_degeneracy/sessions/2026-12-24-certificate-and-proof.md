# Session: certificate-and-proof (2026-12-24)

Problem: [Magnetic n-vortices of degree n >= 3 become degenerate at some coupling](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** is the block of mode n + 1 negative at an explicit lambda, for every n >= 3 at once, and does a degenerate coupling follow without unrefereed input?
- **Hypotheses:** n >= 3 integer; lambda >= 1; the standard n-vortex is the positive radial solution with the usual limits.
- **Why it matters:** it decides both questions of arXiv:2612.07059, "Further questions (1)".
- **First experiment:** recompute the barrier inequality and the integral of the scouting notes (threshold 900) with separate exact code.
- **Falsified if:** the Sturm count finds a root on [0, 30], the integral is not negative, or mode n + 1 has a kernel at lambda = 1.
- **Stop when:** every lemma is written out with its hypotheses, or one of them fails.
- **Changed since earlier attempts:** first session in the repo; the scouting notes relied on arXiv:2611.11360 for continuity in lambda.

## Outcome

Certificate confirmed: `uv run python problems/magnetic_vortex_degeneracy/verify.py`. PROOF.md has all lemmas, and the preprint is no longer needed (Lemmas 3 and 4).
The formulas agree with a separate finite-element computation (`search.py --numerics`). No review yet.

## Next question

Does a second reader agree with Lemma 4 (compactness and uniqueness), Lemma 11 (form domain and boundary terms) and Lemma 12 (dimension 2n)?
