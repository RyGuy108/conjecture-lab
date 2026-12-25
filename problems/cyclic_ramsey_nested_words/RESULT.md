# Result: Circular words with few nested pairs, against R_cyc(NM_2k, K_l) = kl

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Conjecture 4.36 of arXiv:2604.16188, R_cyc(NM_2k, K_l) = kl, was already refuted for every fixed l >= 3 and
arbitrarily large k that are not named (Kucheriya, Petr, Yan, arXiv:2611.08375, Theorem 4.1). Here are explicit
cases, each a word of a few hundred letters that anyone can check in seconds:

| k | l | kl | lower bound here | word |
| --- | --- | --- | --- | --- |
| 18 | 10 | 180 | 181 | Theorem 1 |
| 30 | 7 | 210 | 211 | pattern, PROOF.md Section 4 |
| 42 | 8 | 336 | 337 | Theorem 9 |
| 31 | 9 | 279 | 281 | Theorem 9 |
| 35 | 9 | 315 | 321 | pattern |
| 40 | 11 | 440 | 451 | pattern |

`result.json` has five more words, which PROOF.md uses. They are not claimed separately.

**Theorem 1 (PROOF.md, a proof by hand).** R_cyc(NM_{2(l+8)}, K_l) >= l^2 + 9l - 9 for every l >= 5. With k = l + 8
this is kl + l - 9, so it is above kl exactly from l = 10 on.

PROOF.md also has two more families (Theorem 9, which rests on a finite check by `verify_lowgroup.py`) and a
blow-up lemma. With the published theorem above, the lemma gives a value above kl for all large k, for every l >= 3; that is a
consequence of the published theorem and is not claimed as ours.

**What this does not show.** Upper bounds, the smallest k for any l, or anything explicit for l <= 6.

## How it was checked

- `uv run python problems/cyclic_ramsey_nested_words/verify.py` (a few seconds): from the definition, with
  integers only. It counts the letters (no blue K_l) and finds the largest red nested matching by an interval recursion for
  every starting point.
- `test_problem.py` compares that recursion with the literal definition on random words, recomputes each recorded
  word by a second method (common subsequences), and compares Theorem 1 and Theorem 9 with exact maxima for small r.
- `verify_lowgroup.py`: the finite check in Theorem 9.
- Controls: a smaller k, a smaller l, a longer word, one letter changed, empty records and others are rejected.
- Off-CI, 2026-12-24: a second helper of account B worked from the statements alone, recomputed the words with its own code and
  went through the proof line by line; a third session recomputed all eleven words with separate code.

What a reviewer should look at first: Lemma 2 of PROOF.md (the case distinction), then the claim inside Theorem 9 that the
finite check covers all r >= 4.

## Review

None by a person or by a different model.

## Dead ends

- l = 5 and 6: no word with n >= kl was found. Closest kl/n: 1.012 for l = 5 and 1.009 for l = 6 (heuristic search).
- l = 10: no k below 18 was found (heuristic search, no evidence that none exists).
- The construction in arXiv:2611.08375 with its smallest parameter stays below kl for l = 3 to 12 (computed).
- Block products as in arXiv:1901.07502, Theorem 13, with up to four blocks stay far below kl at (18, 10).
