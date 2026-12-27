# Result: Largest spectral norm and least trace norm of tournament matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): among the irreducible tournament matrices of order n >= 3 exactly the copies of S_n have the largest spectral norm. This is the conjecture of Gregory and Kirkland. Theorem 2 gives the value of this norm as 1/(2 sin(t/2)) with t the root of an explicit equation.
- **Same standing** (Theorem 3 and its Corollary): the transitive tournament has the least trace norm among all tournament matrices of order n, and only its copies have it. More generally it has the least det(yI + M M^T) for every y > 0, the least sum of p-th powers of the singular values for 0 < p < 2, and the largest for 2 < p <= 4.
- **By program, in CI:** both statements for n = 3, ..., 7, for all tournaments and with whole numbers.

Every claim is at novelty level `none`: the usual review databases were not searched and some neighbouring papers were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Both statements for all tournaments with 3 to 7 vertices | `uv run python problems/tournament_singular_values/verify.py` | 1 s |
| The steps of the proofs on examples | `uv run python problems/tournament_singular_values/check_lemmas.py` | 2 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 2 good, 22 bad | `uv run conjecture-lab check` | |

Once, not in CI: the same functions with 8 vertices added (the limit in verify.py raised to 8, bound 41/2) accepted all tournaments, as the source reports for its own search.

Before the folder was made, all labelled tournaments with 3 to 6 vertices were tried with floating-point numbers: the largest norm occurs n! times for n = 4, 5, 6, which is the number of copies of S_n. The proof was written by account A and read once more line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- The squares of the singular values of M are in general not majorised by those of the transitive tournament. This fails first for n = 5, so a proof of the second statement cannot go that way.
- Not proved: the inequality between the coefficients of det(yI + M M^T), which holds for n <= 8, and the inequality for p-th powers with 4 < p < infinity, which holds for n <= 6 and p = 5, 6, 8, 12.
