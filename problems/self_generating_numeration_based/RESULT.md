# Result: A self-generating numeration system of Garth, Palmer and Ta is based and greedy

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Corollary 1): for F = {2x, 4x + 1, 16x + 3, 32x + 11}, S_F is based with base 1, 2, 4, 7, 13, b_n = b_{n-1} + b_{n-2} + b_{n-4} + b_{n-5}, and greedy, as conjectured in Garth, Palmer, Ta, INTEGERS 9 Supplement (2009), Article 4, Section 5, p. 14. Its non-zero elements are the binary words that start with 1 and avoid 111 and 11011.
- **Same standing** (Theorem): for a binary simple Parry word d, S_{F_d} is based if and only if every minimal forbidden word of the beta-shift of d is a palindrome, if and only if the beta-shift language is closed under reversal; then it is greedy, with the base U of PROOF.md. (Corollary 2): the based systems of Theorem 2 of the source are greedy too.
- **By program, in CI:** the conjecture on all 173244 elements of S_F below 2^20 (N(w) = pi_b(w)); greediness for every n < b_16 = 2697 against all binary words of at most 16 letters; S_F - {0} below 2^20 equals the set of words starting with 1 that avoid 111 and 11011.

Every claim is at novelty level `none` (STATEMENT.md). Not claimed: the characterization of all based self-generating systems that the source asks for; the theorem covers only the family F_d.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27, in a scratch copy of the repository at commit 31eae37 (main) with this folder and its status.toml entry added.

| What | Command | Time |
| --- | --- | --- |
| The record: based below 2^20, greedy below b_16, avoided words | `uv run python problems/self_generating_numeration_based/verify.py` | 2.4 s |
| Lemmas 1 to 5, the theorem and the corollaries, on all 69 Parry words of length <= 8 and all words of <= 11 letters | `uv run python problems/self_generating_numeration_based/check_lemmas.py` | 8 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 0.3 s |
| Tests (record, 2 good and 15 bad controls, search writes the record, lemma checks) | `uv run pytest problems/self_generating_numeration_based -q` | 21 passed, 10 s |
| Records, claims, controls | `uv run conjecture-lab check --part 91/117` | see below |

`conjecture-lab check --part 91/117` runs the record checks for every problem and the verify script of this one only. In the scratch copy its only remaining errors were the `reviewed_commit` lines of 28 other problems, which come from the scratch copy's shallow git history, not from this folder (with `status --write`, `paper-data` and a COLLAB.md row done first). The full `conjecture-lab check` was not run to the end (more than 30 minutes here).

Among the 69 Parry words of check_lemmas.py, the theorem's three conditions agree for every one; 110011 is a palindrome whose system is not based (its minimal forbidden word 1101 is not a palindrome), and 1101 gives F = {2x, 4x + 1, 16x + 3}, which is not based.

The proof was written by the search task (its notes: work/integers-1-9/proofs.md) and re-derived from the start for this folder by account A, on one model. Changes made on the way: Lemma 4 now includes the step that a word whose suffixes all have value below U_{|u|} is the radix-largest representation (part (c)), which the theorem's greediness and the direction (a) => (b) need; Lemma 2 now argues the uniqueness of the factorization; Corollary 2 now checks the Parry condition. The exact wording of the conjecture was read on the PDF (STATEMENT.md).

## Review

None yet by a different model.

## Dead ends

- None in the proof. The search task first proved the conjecture through an 8-state minimal automaton of S_F (scripts/dfa.py of the search task), which is the beta-shift automaton of 11011; the written proof replaced it by the general lemmas.
