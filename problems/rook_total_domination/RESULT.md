# Result: Total k-domination of the rook's graph

Status, claim, checks, and review live in `status.toml` at the repo root, not here. The formula f(n, m, k) is in STATEMENT.md.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): gamma_kt(K_n [] K_m) >= f(n, m, k) on every board (Theorem A), with equality for all k >= 2 and m >= n >= 6k + 12 (Theorem B), and gamma_kt = kn if m >= (2k + 1)n/3, m >= k and n >= 2 (Theorem C).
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

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test programs; I then re-derived every step myself. Author: account A on another model (COLLAB.md), so
this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorems A, B and C, Corollary D and the statement of section 4 hold. No error and no gap found.**

| Statement | By hand | By the reviewer's programs |
| --- | --- | --- |
| (1); the left side of (4) grows with T | re-derived | f_a by a scan against a scan from 0 |
| Theorem A: (5), (6), (7), (8) and the four cases | re-derived; the four cases cover every R1, C1 >= 1 and give g >= 1 | every step on all 172,954 pairs (set, k) of 10 boards with at most 16 cells, and on 6,000 random sets; g >= 1 for a, b <= 12 and R1, C1 <= 29 |
| gamma >= f | | all subsets of 38 boards with at most 28 cells, every k; a second exact method on 613 more cases (n <= 16, k <= 6) |
| Lemma 1 (the flow argument) | re-derived: the fractional matrix has entries in [0, 1] because a <= C, b <= R and 0 <= y <= RC; its row and column sums are a + (T - an)/R and b + (T - bm)/C; all bounds of the network are integers, so a feasible circulation can be taken integral | 4,392 cases, each set built by the program's own flow and checked against (1) |
| Lemma 2, Lemma 3, (10) to (12), Theorem C | re-derived | 144,000 cases with fractions; gamma = kn exactly in 145 cases |
| Theorem B, (13), the constant 6k + 12 | re-derived: N/(k + 2) >= 12 is used for 2(k + 2)/N <= 1/6 and for (1 - e)N/(k + 2) > 4; n >= 6 for 5n/6 + 1 <= n; k >= 2 for a >= 1 and for 4(k - 1) >= k + 2; n <= m only for A >= k/2 | every inequality and every minimising a on 26,859 boards, k <= 60 |
| Corollary D | re-derived | |
| Section 4 | re-derived: the range checked, Theorem B and Theorem C together cover m >= n >= 2k + 2 for k <= 20 | 565,290 boards counted again; gamma = f in all 308 cases computed exactly in that range |
| Section 5 | | 3 x 3, k = 3: f = 7 and gamma = 8 |

The statement was compared with the source, arXiv:2001.07850v4, which the helper opened in full: the definition and Open Problems 1 and 2 (p. 19) are as quoted, and (19) does print 21 and 28 where this folder has 20 and 27. The recorded sets of 20 and 27 cells were
checked from the definition by the program. On other published values: f agrees with the source's formulas for k = 2 (Theorems 3.9, 3.11, 3.12) for 6 <= n < 80, and with Theorem 5.1 of arXiv:1807.08104v1 on squares; it differs from Theorem 6.1 of that paper as printed on 19 boards with n < 60, the
smallest 5 x 10, where an exact search gives 14 and not 15.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/rook_total_domination_fable_check.py problems/rook_total_domination/result.json` | 0 failures | 17 s |
| `uv run python docs/review-d/rook_total_domination_fable_extend.py` | 613 exact values, none below f | 102 s |
| `uv run python docs/review-d/rook_total_domination_fable_published.py` | the comparison with published formulas above | 1 s |
| `verify.py` on eight wrong records (a cell moved, the number of boards less 1, k lowered, `k_to` 21, `k_to` 19, a size as text, a wrong board, a key twice) | each refused | |

The programs import nothing from the folder. `verify.py` uses integers only; I read its formula for f, its conditions of Lemma 1 and 2 and its loop over the boards of section 4, and they are those of the proof.

Remarks, not errors: Lemma 1 would be easier to check if it named the theorem it uses (a feasible circulation with integral bounds can be taken integral) and listed the bounds; f is a minimum over k + 1 numbers, each a least integer, and whether that is the closed formula the
source asks for is not a matter for this review.

Only read: `check_lemmas.py`, `search.py`. Not checked: boards with k > 20 below 6k + 12, which the folder does not claim; arXiv:1509.08208, not opened.

## Dead ends

- None so far. Open: all boards with n < 2k + 2, and a proof that 2k + 2 is enough for every k.
