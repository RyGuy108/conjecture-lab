# Result: Graphs with exactly one k-factor

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): a graph with least degree k + 1 and exactly one k-factor exists for k = 3 and k = 5, and for no other k >= 3. This answers Problem 2.5 of Akbari, Ghodrati and Hosseinzadeh (2017) for every k.
- **The exact count behind it:** apart from k = 1, 2, 3, 5, a graph with exactly one k-factor that is not k-regular has at least k - floor(log2 k) vertices of degree k, and for every k >= 4 there is one with just so many.
- **By program, in CI:** the examples for k = 3 (72 vertices) and k = 5 (4,668 vertices), and those with the fewest vertices of degree k for k = 4, 6, 7, 8.

The proof uses a theorem of Jackson and Whitty (1989), quoted from the source. Every claim is at novelty level `none`: four papers on the subject were not read, and Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Six graphs: the red edges are a k-factor, there is no other one, and the degrees | `uv run python problems/unique_k_factor_degrees/verify.py` | under 1 s |
| The theorem used, the lemmas and the bound on small and random graphs | `uv run python problems/unique_k_factor_degrees/check_lemmas.py` | 2 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 26 bad | `uv run conjecture-lab check` | |

Outside this folder an integer program found no second k-factor in the graphs for k = 3 and 5, and all graphs with at most 8 vertices for k = 4, and 10 for k = 6 and 7, agreed with the bound. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

None worth recording.
