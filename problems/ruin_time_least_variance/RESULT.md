# Result: Several gamblers: least variance of the time to ruin

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): for any number of players and any start, a strategy that always plays two players with the least difference of fortunes has the least variance of T. This answers problem (7) of doi:10.1017/apr.2016.17.
- **Same standing:** the least variance is sum_{M >= 1} M C_M(a), where C_M(a) is the largest value of N^2 - sum x_i^2 - 2M sum (i - 1) x_i over the partitions x of N that majorize the start a.
- **Same standing** (Theorem 2): the closest pair also makes the mean number of rounds with a difference of at least M, plus that with a difference of at least M + 1, as small as possible, for every M at once.
- **By program, in CI:** the least variances for all 914 states with at most 16 units, found from the formula and checked against the rules of the game alone. For (2, 2, 1) the value is 22, as in the source.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Mean and least second moment of T for all states with N <= 16, from the rules | `uv run python problems/ruin_time_least_variance/verify.py` | 1 s |
| Every part of Lemmas 1 to 3, with the sets and sequences that the proof uses, and both theorems for all 84 stationary strategies with N <= 6 | `uv run python problems/ruin_time_least_variance/check_lemmas.py` | 2 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good, 20 bad | `uv run conjecture-lab check` | |

Before the folder was made, two other programs agreed with the formula: value iteration over all strategies for 823 starts with up to 6 players, and a test of Lemmas 2 and 3 on 3,125 states. The proof was written and re-derived by account A, on one model.

## Observations without a proof

- For four or more players other pairs can be as good as a closest one. From (4, 3, 1, 1), where the value is 270, playing 4 against 3 also attains it.
- The closest pair makes the mean of min(T, t) as large as possible, and the two largest fortunes make it as small as possible, in every case computed: 3 players with N <= 30 and t <= 200, 4 with N <= 20 and t <= 120, 5 with N <= 16 and t <= 80, 6 with N <= 13 and t <= 60 (`horizon.py`, 3 s). For all t this would say that T is the smallest and the largest in the convex order.

## Review

None yet by a different model.

## Dead ends

- Two smallest fortunes, and smallest against largest: ruled out by the example in the source.
