# Result: Zeros of the inverse period-doubling sequence

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): the increasing sequence b of all n with u_n = 0, where u is the inverse period-doubling sequence, is not k-regular for any k >= 2. This answers Problem 29 of arXiv:1807.11899 with no.
- **By program, in CI:** for m = 3 to 22, the least t >= 0 for which b has a gap of 2 at the index 2^m + t: 1, 1, 7, 15, 4, 10, 5, 30, 100, 0, 1, 125, 4, 395, 1424, 3866, 226, 1110, 432, 3733. If b were 2-regular, this list would become periodic. It illustrates the proof and is not a part of it.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The list above from the recurrence of the sequence, and the recurrence against the definition for 1024 terms | `uv run python problems/inverse_period_doubling_zeros/verify.py` | 1 s |
| The equations of Lemma 1 to 1500 terms; the words and the counts of the ones below 2^20; the formulas of sections 3 and 5 | `uv run python problems/inverse_period_doubling_zeros/check_lemmas.py` | 1 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good, 15 bad | `uv run conjecture-lab check` | |

Before the folder was made, two other programs gave the same list up to m = 20. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- A first proof used the theorem of Cobham and Durand for k that is not a power of 2. The pumping lemma is enough, so it is not needed.
