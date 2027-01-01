# Result: Markov inequalities for general norms on polynomials

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): for every unbounded nondecreasing w >= 1 there is a weighted coefficient norm q with ||P'|| <= n w(n) ||P|| and Chebyshev constant 1 that does not have V. Markov's property. So Problems 5.1 and 5.2 of the 2017 list have the answer no, not every norm is in the class KL, both questions of Remark 6.12 of arXiv:1808.01604 have the answer no, and Conjecture 1 of the 2024 paper fails in one variable. The condition on w cannot be weakened: for bounded w V. Markov's property follows.
- **Same standing** (Theorem 2): the norm about which the 2017 list asks does not have V. Markov's property, for every m > 1. For any compact set in place of D u {2}, it has the property exactly if the set has the Hoelder continuity property.
- **Same standing** (Theorem 3): Problem 5.3 has the answer no, by a norm for which no compactly supported measure works, and by the maximum norm on a star with three rays for measures on the star. The Chebyshev polynomial of degree 0 is counted (PROOF.md, Remark 5).
- **Same standing** (Theorem 4): Conjectures 1 and 2 of the 2024 paper fail for explicit compact sets in C^2.
- **By program, in CI:** the weights of Theorem 1 for w(n) = 1 + floor(log_4 n) up to degree 512, with whole numbers.

Every claim is at novelty level `none`: two papers of the authors of the questions and three databases were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine shared with other work, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The two inequalities for the recorded weights | `uv run python problems/markov_norm_properties/verify.py` | under 1 s |
| The statements of the four theorems on small cases, from the definitions | `uv run python problems/markov_norm_properties/check_lemmas.py` | 11 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 4 s |
| Controls: 3 good, 20 bad | `uv run conjecture-lab check` | |

Theorem 1 is checked with exact arithmetic. The checks for Theorems 2 to 4 use floating point numbers and are evidence only. Before the folder was made, other programs had compared the same statements numerically, among them a linear program for the least norms in Theorem 4. The proof was written by account A and read line by line once more, on the same model, when it was moved here.

## Changes against the first draft

- The first draft did not say that Theorem 3 (a) needs the Chebyshev polynomial of degree 0. Without it the point mass at 0 is a solution, and Remark 5 now says so.
- The value t = 1/sqrt(2) for the ball and the threshold m = 1 (Remark 3) were added.

## Review

None yet by a different model.

## Dead ends

- The direct proof for D u {2} with P = (z - 2)^i z^(n - i) and i near n/log n works, but gives less than Theorem 2; check_lemmas.py uses these polynomials.
- Not settled: whether Problem 5.3 has the answer no for the three-ray star if the measure may live on another compact set.
