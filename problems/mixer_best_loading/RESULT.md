# Result: The best way to load a one-dimensional mixer

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): for every even n the optimal half loads, in the order that the source defines, are exactly 1001 1001 ..., cut after n cells, and its complement. The source proves this for n = 2^m and says that it has no similar theorem for other n.
- **Same standing** (Theorem 2), for the distance from the uniform mixture after N steps, where q is the probability of a move to one side: for q > 1/3 these two loads are the only best half loads from the first step on, for q = 1/3 from the second step on. For q < 1/3 and n >= 4 the alternating loads 1010 ... are the only best ones after one step, but from step 1 + (3n)^(1/3) (1-2q)/q on, at the latest, 1001 1001 ... and its complement are the only best ones.
- **Same standing** (Theorems 3 and 4, short additions): if a third of the cells hold the first kind of particles, 010 010 ... is best after every number of steps; and the best half loads on a closed loop, for q <= 1/3 and, if 4 divides n, for q >= 1/3.
- **By program, in CI:** Theorem 1 for all even n <= 16, exactly; and the first step at which the two loads are the only best ones, for 30 pairs (n, q). For q = 1/4, the model of the source, this is step 2 for n = 4 and step 3 for n = 6, 8, 10, 12, 14.

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Theorem 1 for n <= 16 with polynomials modulo cyclotomic polynomials; first steps for 30 pairs (n, q), with integers | `uv run python problems/mixer_best_loading/verify.py` | under 1 s |
| Every numbered formula of the proof and all theorems on small mixers, by moving the loads cell by cell | `uv run python problems/mixer_best_loading/check_lemmas.py` | 2 s |
| Eight wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 25 bad | `uv run conjecture-lab check` | |

The proof was written by account A and read line by line again on the same model when this folder was made; no gap was found.

## Review

None yet by a different model.

## Dead ends

- The bound for the number of steps is not sharp: for q = 1/4 it gives 6 to 8 steps for n = 4 to 14, where 2 or 3 are enough. Whether the first step stays bounded as n grows, for fixed q < 1/3, is not known here.
- Other fractions of the first kind than 1/2 and 1/3 are not treated. The source looks at n = 16 with 4 ones.
- On a closed loop with q > 1/3 and n even but not divisible by 4, the best half load is not determined.
