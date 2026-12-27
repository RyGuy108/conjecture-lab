# Result: Taking one token from one or two piles: when 3 | T decides

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof with a finite computation in CI, waiting for a review by a different model** (PROOF.md, Theorem 1): with no odd pile the player to move loses, with one or two odd piles the player to move wins, and for each n all but finitely many positions with at least three odd piles and all piles at most n are lost for the player to move
  exactly when 3 divides the number of tokens T.
- **Same standing** (Theorem 2): there is a polynomial f, for example f(n) = 16 n^10 + 3, such that a_i >= f(n) for i = 1, ..., n makes the rule right. This answers the question in Remark 3.1 of hexagon:2612.01254v1 with yes.
- **By program, in CI, complete by the lemmas of PROOF.md:** no exceptions for n = 1 and 2; 15 for n = 3, the largest with 18 tokens; 49 for n = 4, the largest with 24; 557 for n = 5, the largest with 54.

For n = 3 the only exception with all a_i >= 2 is (2, 2, 3), the one that arXiv:2605.23213 names.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| All outcomes for n <= 5 up to the totals that the proof needs (at most 96) | `uv run python problems/token_game_mod_three/verify.py` | 3 s |
| Parts (a) to (e) of Lemma 1, Lemma 2 and the bounds, on outcomes from a third program that plays on lists of piles | `uv run python problems/token_game_mod_three/check_lemmas.py` | 12 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 12 s |
| Controls: 2 good, 14 bad | `uv run conjecture-lab check` | |

Before the folder was made, other code gave the same lists for n = 3 and n = 4. The proof was written and re-derived by account A, on one model.

## Review

None yet by a different model.

## Dead ends

- For n = 3 and n = 5 the induction alone does not stop, because each layer may add up to 6 tokens while a pile has only n. Two consecutive layers without exceptions, found by computation, close these cases.
