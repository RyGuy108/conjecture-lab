# Result: The inverse of the generalized Thue-Morse sequence for primes above 3

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): Conjectures 2.15, 2.16 and 2.17 of arXiv:1810.03533 hold for every prime p >= 5. With the cases p = 2 and p = 3, which the source has, they hold for all primes. The word (1, p-1), read from the least significant digit, already resets the automaton.
- **By program, in CI:** the automata for p = 3, 5 and 7 have 28, 2236 and 571306 states, with 20, 2224 and 571290 in the strongly connected part. The numbers for p = 3 and 5 are those of the source.

Every claim is at novelty level `none`: two public pages on the conjectures could not be read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The first 300 or 400 terms for p = 3, 5, 7, 11 from the definition against the automaton; all states for p = 3, 5, 7; the words that the proof uses for p = 5 and 11 | `uv run python problems/inverse_thue_morse_primes/verify.py` | 10 s |
| Every formula of PROOF.md for the primes from 5 to 31 | `uv run python problems/inverse_thue_morse_primes/check_lemmas.py` | 2 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 3 good, 19 bad | `uv run conjecture-lab check` | |

Before the folder was made, a C++ program and another Python program gave the same numbers of states, and a third checked the terms from the definition. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- No formula for the number of states in the strongly connected part was found: 20, 2224, 571290.
- For p = 11 the two maps A and N of PROOF.md do not reach all quadratics, because an entry 33/16 vanishes; the words in result.json use the single letters instead.
