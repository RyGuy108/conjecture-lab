# Result: Zeros of the inverse period-doubling sequence

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): the increasing sequence b of all n with u_n = 0, where u is the inverse period-doubling sequence, is not k-regular for any k >= 2. This answers Problem 29 of arXiv:1807.11899 with no. **Not the first answer:** A. Kravatskiy (alexlegeartis/MathNotSlop, `results/number-theory/rampersad-stipulanti-ipd-zero-positions-nonregular`, 26 December 2026) proved the same a few hours earlier (STATEMENT.md).
- **By program, in CI:** for m = 3 to 22, the least t >= 0 for which b has a gap of 2 at the index 2^m + t: 1, 1, 7, 15, 4, 10, 5, 30, 100, 0, 1, 125, 4, 395, 1424, 3866, 226, 1110, 432, 3733. If b were 2-regular, this list would become periodic. It illustrates the proof and is not a part of it.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The list above from the recurrence of the sequence, and the recurrence against the definition for 1024 terms | `uv run python problems/inverse_period_doubling_zeros/verify.py` | 1 s |
| The equations of Lemma 1 to 1500 terms; the words and the counts of the ones below 2^20; the formulas of sections 3 and 5 | `uv run python problems/inverse_period_doubling_zeros/check_lemmas.py` | 1 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 4 good, 16 bad | `uv run conjecture-lab check` | |

Before the folder was made, two other programs gave the same list up to m = 20. The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** sections 4 and 5 give a reference and a reason for the two standard facts, and in section 5 every z' is in A, so the term O(log z) is gone. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `e13ed4aac9b62b1d264c59531739236388427119`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Section 4: the reversal of a regular language is regular, so the direction of reading does not matter; only read as a standard fact, and alpha > 0 follows as the text says. Section 5: derived again by hand that f(2^(sq+r) n + j) is the subsequence f(k^q n' + i) taken at n' = 2^r n + j', with j = k^q j' + i, 0 <= i < k^q and 0 <= j' < 2^r, so a finite k-kernel gives a finite 2-kernel; that z' > 0; and that z' is in A by Lemma 2 in both cases, so that i = O(z^c) without the term O(log z). The book of Allouche and Shallit (Theorem 6.6.4) was not opened by the reviewer; the direction that is used is proved in the text.

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test program; I then re-derived every step myself, reran the program and read `verify.py` line by line. Author: account A on another model (COLLAB.md), so this is a review by a different model for
correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the Theorem holds. No error found. Two standard facts are used without a reference, and three remarks on wording are listed below.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Lemma 1: the equation of D, (1), uniqueness, V, E, the left side of (1) is X E^2 | re-derived, each product over the field with two elements | U from D(U) = X by the definition for 8192 terms; the recurrence for every n < 8192; (1), V, E = 0 |
| Lemma 2 and the remark on the blocks of zeros | re-derived as an induction on the length of the word; the case of an empty w (the word 0 1^(e+1) loses its leading 0) is right | the language against the set A below 2^24 |
| (2) | re-derived | no element of A below 2^24 starts with 1010 or with 1 0^e 1010 |
| Lemma 3, both sums of Fibonacci numbers, K_m; c irrational | re-derived, also m = 0, 1, 2 | the counts for m = 0 to 23 |
| Section 3: g is 1 or 2, (3), a_j = n + O(n^c) | re-derived | (3) from b directly; the values a_j - j - 1 are strictly increasing |
| Section 4: n_i = alpha k^(si) + beta with alpha > 0; density; a word that starts with 1010 | re-derived. alpha = k^|w| ([x] + [y]/(k^s - 1)) is positive because a word has no leading zero; log_2 k is irrational exactly when k is not a power of 2 | the formula for n_i only |
| Section 5: the state after 1 0^r, (4), T_m not empty, the constant least element q | re-derived. The word of 2^m + t is 1 0^(m-l) followed by the word of t with m - l >= r_0, so (4) holds; T_m is not empty because t < z < 2^(m-e) <= 2^(m-r_0-1) and t >= 0 for large m | the word that shows T_m is not empty, for e = 2, 4, 6 |
| Section 5: (5), the bound for i, the last step | re-derived. j = O(2^(cm)), so z < 2^(m-1); each of the i elements is 2^m + z' with z' in A; i = o(z); z = K_m (1 + o(1)); Pc is irrational | (5) and the bound for i for m <= 23 |

**Errors and gaps.** No error. Nothing was changed in PROOF.md or in the record.

1. Sections 4 and 5 use two standard facts without a reference: the base-k words, first digit first and without leading zeros, of a k-automatic set form a regular language; and for k = 2^s a set is k-automatic exactly if it is 2-automatic. Both are in the book of Allouche and Shallit (Automatic Sequences, 2003). Section 3 cites its two facts.
2. Section 5, "by Lemma 2 z' is in A or all digits of z' are 1": true, and more is true. If all digits of z' are 1, the word is 1 0^e 1^(2i+1), so z' is in A as well. The term O(log z) is therefore not needed. The helper's program found no exception below 2^24.
3. Section 5, "other than 2^m": 2^m is even for m >= 1 and so never in A; the exception is empty.
4. `claims.toml`, claim `first_gaps` (method `exhaustive`, check `ci`): `verify.py` compares D(U) = X with the definition for 1024 terms and then uses the recurrence of Lemma 1 up to about 2^24. Beyond 1024 terms the claim rests on Lemma 1 (Proposition 10 of the source), and the claim has no `rests_on` that says so. Lemma 1 is right (first row).
5. `verify.py` refuses the true record with `first_m` 0 and values 2, 1, 0, 1 (helper's test, not repeated by me): it asks for t < 2^m, and for m = 0 the value is 2. The recorded claim starts at m = 3 and is not affected.

Source: arXiv:1807.11899v1 was opened by the helper only. By its report Problem 29 and the definitions agree with STATEMENT.md word for word; Lemma 1 is Proposition 10 there, Lemma 2 is the language of Definition 15, Lemma 3 agrees with Proposition 18, and the two facts of section 3 are Proposition 3, items (3) and (5). Not
opened: the journal version, and Allouche and Shallit 1992.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/inverse_period_doubling_zeros_fable_check.py 13 24` | no failure; the least t for m = 3 to 22 agree with `claims.toml` | 159 s |
| `verify.py` on five wrong records of mine: one value + 1, the last value - 1, the list started at m = 4, a float, two values swapped | all refused | |
| `verify.py` on an unchanged copy and on the first ten values alone | accepted, the second with its own shorter claim | |

The program imports nothing from the repository and uses integers. Sections 4 and 5 argue from an assumed automaton, so no program tests them beyond the formulas named in the table.

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. Not checked: u from the definition beyond 8192 terms; anything beyond 2^24; the two cited facts and the two of point 1 in their sources.

## Dead ends

- A first proof used the theorem of Cobham and Durand for k that is not a power of 2. The pumping lemma is enough, so it is not needed.
