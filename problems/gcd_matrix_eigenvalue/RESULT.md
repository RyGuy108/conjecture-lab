# Result: A lower bound for the largest eigenvalue of the gcd matrix

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof with a finite check by program, waiting for a review by a different model** (PROOF.md): for every n >= 1 the sum s_n of the entries of the gcd matrix of order n satisfies s_n/n > (6/pi^2) n log n. So its largest eigenvalue is larger than (6/pi^2) n log n, as Merikoski conjectures, and his stronger conjecture holds too.
- **By program, in CI, with whole numbers:** the inequality for n = 1, ..., 20000. The proof needs only n <= 2000 from it.

Every claim is at novelty level `none`: the usual review databases were searched only in part and a paper of 1969 was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The inequality for n <= 20000, with whole numbers | `uv run python problems/gcd_matrix_eigenvalue/verify.py` | under 1 s |
| Every estimate of the proof for x up to 20000, and the constants | `uv run python problems/gcd_matrix_eigenvalue/check_lemmas.py` | 1 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

Before the folder was made, a program outside it checked the inequality for n up to 2 * 10^7 with floating-point numbers: s_n/n^2 - (6/pi^2) log n is least, about 0.2344, at n = 503. The proof was written by account A and read once more line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- A first proof used the hyperbola method for the function g of PROOF.md directly. It has smaller error terms but many more of them; writing g with the sums of tau and sigma is shorter and still leaves only a small range for the program.
