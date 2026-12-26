# Result: Equally spaced lines minimize the p-frame energy of N points on the circle for 2 floor(N/2) - 2 < p < 2 floor(N/2)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

N >= 5 and m = floor(N/2). Definitions are in STATEMENT.md, proofs in PROOF.md.

1. **The range left open in arXiv:2612.29816:** for 2m - 2 < p < 2m the N equally spaced lines are the only minimum of the p-frame energy, for every N >= 5. The proof is written out. For N >= 80 it is by hand. For 6 <= N <= 81 and for N = 5 it reduces the claim to finitely many inequalities, which `verify.py` checks in exact integer arithmetic.
2. **The lower end is right:** just below p = 2m - 2 the equally spaced lines are not a minimum (PROOF.md, Section 5, by hand).

Together with the source's own theorems and the earlier results quoted there, not checked here, the equally spaced lines would be the only minimum for every p > 2m - 2. For N = 5 this contains the last case (p > 2) of Conjecture 3.4 of arXiv:2212.04444.

What is not established: a review by a person or a different model, and a Lean proof.

**On novelty.** Every claim has level `none`. The source is eight days old, its author expects the statement and may be working on it, and several sources were not read (STATEMENT.md). The reduction to the first m power sums by Newton's identities is the source's method; the comparison of the coefficients with binomial coefficients and the treatment of N = 5 are what is added.

## How it was checked

Python 3.13 on a shared cloud machine, 2026-12-26.

| What | Command | Time | Where |
| --- | --- | --- | --- |
| All inequalities for N = 5 (14 intervals of p, 59,246 boxes) and N = 6 to 81 | `uv run python problems/pframe_circle_ngon/verify.py` | 10 s | CI |
| Controls: 1 good, 15 bad | `uv run conjecture-lab check` | | CI |
| The lemmas from the definitions: energies as sums of cosines, coefficients by numerical integration, random configurations | `uv run python problems/pframe_circle_ngon/check_lemmas.py` | 7 s | CI (through pytest) |
| Fourteen wrong variants of the lemmas, all noticed | `uv run python problems/pframe_circle_ngon/check_lemmas.py --self-test` | 2 s | CI (through pytest) |
| Direct minimisation of the energy, N = 5 to 9, eight exponents each, 200 random starts | `uv run python problems/pframe_circle_ngon/search.py` | 20 s | off-CI; two cases in CI |

- search.py knows nothing of the proof. Inside the range it never finds less energy than the equally spaced lines (differences of rounding size), and at p = 2m - 2.2 it always does.
- How much room there is: the largest ratio of the two sides of (3) found by direct maximisation was 0.52 (N = 7) and 0.26 (N = 6), and it is smaller for other N up to 16. For N = 5 the proof has little room near p = 2, where the terms of the series decrease slowly.

## Review

None yet by a person or a different model. A second agent of the same model family read PROOF.md and verify.py line by line on 2026-12-26 and found no mathematical error; it asked for three clearer wordings and for the reference for p = 4m - 2, all changed since. With programs of its own (not kept) it compared the bounds of verify.py with values computed from the definition of the energy: 168,000 random tests for N = 5 and several thousand configurations for 11 values of N from 6 to 81, without a violation.

Check first: inequality (3) and the set B; Lemma 3 (why one value of Q settles all smaller ones); the constants in Lemma 6; for N = 5 the bound for the tail in Lemma 9 and the function `settled` in verify.py.

## Dead ends

- Linear programming bounds (two-point bounds) are not sharp in this range: for N = 5, 6, 7 a discretised program gives a value 0.003 to 3 percent below the energy of the equally spaced lines. So a proof has to use that there are N points.
- For N = 5, dropping all terms that are not negative fails for p near 2, because Σ k² D_k diverges. Hence the separate treatment.

Next, not started:

- a Lean proof of the part for N >= 80, and a proof of Lemma 5 for smaller N by hand;
- N = 5 without a computer;
- the other open exponents of the source: 2 < p < 2m - 2 (not even), where the minimum is another configuration, and p < 2 for odd N.
