# Result: Total k-domination of the rook's graph

Status, claim, checks, and review live in `status.toml` at the repo root, not here. The formula f(n, m, k) is in STATEMENT.md.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): gamma_kt(K_n [] K_m) >= f(n, m, k) on every board (Theorem A), with equality for all k >= 2 and m >= n >= 6k + 12 (Theorem B), and gamma_kt = kn if m >= (2k + 1)n/3, m >= k and n >= 2 (Theorem C).
- So gamma_kt(K_n [] K_n)/n tends to (k^2 + 4k + 1)/(2(k + 2)) for odd k, for example 11/5 for k = 3.
- **By program, in CI:** for 2 <= k <= 20 the construction also applies on all boards with 2k + 2 <= n < 6k + 12, so with the theorems the formula is exact for all m >= n >= 2k + 2.
- **Explicit sets** in result.json, checked cell by cell. For k = 3: 20 cells on the 9 x 9 board and 27 on 12 x 12, where (19) of arXiv:2001.07850v4 has 21 and 28; and 14 cells on 5 x 10, where Theorem 6.1 of arXiv:1807.08104v1 has 15 (its journal version was not read).

For n < 2k + 2 the formula is a lower bound and not always the value: integer programming (off CI, before the folder was made) on 197 boards with n <= 8 and m <= 10 never went below it and was above it on 19 of them.

Every claim is at novelty level `none` (STATEMENT.md). The cases k = 2 and k = 3 were known.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Six explicit sets; the conditions of Lemma 1 for k <= 20 | `uv run python problems/rook_total_domination/verify.py` | 5 s |
| Exhaustive search on 11 boards with at most 16 cells against the formula, the counting argument on random sets, sets built by a flow, the estimates of section 3 with fractions | `uv run python problems/rook_total_domination/check_lemmas.py` | 8 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | 5 s |
| Controls: 2 good, 15 bad | `uv run conjecture-lab check` | |

The formula also agrees with the published values for k = 2 (2 <= n < 60, m < 150) and, apart from 19 boards like 5 x 10, with those for k = 3 (4 <= n < 60, m < 170); this comparison was run off CI. The proof was written and re-derived by account A, on one model.

## Review

None yet by a different model.

## Dead ends

- None so far. Open: all boards with n < 2k + 2, and a proof that 2k + 2 is enough for every k.
