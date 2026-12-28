# Result: Odd dominating sets of complements of cycle powers

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proofs, waiting for a review by a different model** (PROOF.md):
  - Theorem A: all odd dominating sets of the complement of C_n^k, and the least size for all n and k. It proves Conjecture 1 of Caro, Klostermeyer and Goldwasser (2001) and answers their Problem 1.
  - Theorem B: graphs for which the odd domination numbers of the graph and its complement add up to 2n - 3, for every even n >= 6, and to 2n, for every odd n >= 5 (Problem 7 of 2001, Problem 4 of 2003).
  - Theorem C: which complements of cycle powers have a connected odd dominating set (the three problems of section 4 of the paper of 2005).
  - Theorem D: the largest period is 2k(k + 1) (Problem 2 of 2003).
- **Not ours:** the upper bounds 2n and 2n - 3 for the sum are Theorem 11 of Caro and Klostermeyer (2003).
- **By program, in CI:** the least sizes and the existence of connected sets for n <= 16, the sums for orders 5 to 13, and the periods for k <= 5, all by going through every set.

Every claim is at novelty level `none`: a thesis on the subject was not read, and Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Least sizes, connected sets, sums and periods for small orders, by listing all sets | `uv run python problems/odd_domination_cycle_powers/verify.py` | under 1 s |
| The steps of the proofs, from the definitions, for larger orders | `uv run python problems/odd_domination_cycle_powers/check_lemmas.py` | 1 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 28 bad | `uv run conjecture-lab check` | |

Outside this folder two separate programs compared Theorem A with a direct computation for n <= 60 and Theorem C for n <= 130, and found the largest sum over all graphs with at most 8 vertices. The proofs were written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- For even n the sum 2n - 4 was the aim at first; the families found reach the bound 2n - 3, so no separate family for 2n - 4 is given.
