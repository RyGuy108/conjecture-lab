# Result: Automorphisms of prime order without fixed vertices in products of graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): a Cartesian or strong product of two finite graphs is palindromic if and only if both are, or one is and has an even number of vertices. Hammack and Shive (2021) proved this for connected graphs; the proof here needs no connection.
- **More than was asked:** for every prime p the product has an automorphism of order p without fixed vertices if and only if one of the two graphs has one.
- **By program, in CI:** all 467 pairs of graphs with at least 2 vertices each and at most 12 vertices in the product, for p = 2 and 3.

The proof uses known theorems on products (unique factorisation, form of the automorphisms), which are quoted. Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The statement for all small pairs | `uv run python problems/product_prime_automorphisms/verify.py` | 1 s |
| The steps of the proof on small cases | `uv run python problems/product_prime_automorphisms/check_lemmas.py` | under 1 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 25 bad | `uv run conjecture-lab check` | |

Outside this folder about 1,000 more pairs were tried, among them strong products of graphs with many vertices of the same closed neighbourhood. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- There is no version with exactly one fixed vertex for odd primes: 2K1 times 2K1 has such a map of order 3, and 2K1 has none.
