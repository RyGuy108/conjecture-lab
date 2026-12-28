# Result: The inverse of the generalized Thue-Morse sequence for primes above 3

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): Conjectures 2.15, 2.16 and 2.17 of arXiv:1810.03533 hold for every prime p >= 5. With the cases p = 2 and p = 3, which the source has, they hold for all primes. The word (1, p-1), read from the least significant digit, already resets the automaton.
- **By program, in CI:** the automata for p = 3, 5 and 7 have 28, 2236 and 571306 states, with 20, 2224 and 571290 in the strongly connected part. The numbers for p = 3 and 5 are those of the source.

Every claim is at novelty level `none`: two public pages on the conjectures could not be read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The first 300 or 400 terms for p = 3, 5, 7, 11 from the definition against the automaton; all states for p = 3, 5, 7; the words that the proof uses for p = 5 and 11 | `uv run python problems/inverse_thue_morse_primes/verify.py` | 10 s |
| (2), part (a), the runs, (6) to (11), section 3 and section 4 (i) to (iii) of PROOF.md for the primes from 5 to 31; the operators of (5) and the formula (6) are taken from verify.py and search.py | `uv run python problems/inverse_thue_morse_primes/check_lemmas.py` | 2 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 3 good, 19 bad | `uv run conjecture-lab check` | |

Before the folder was made, a C++ program and another Python program gave the same numbers of states, and a third checked the terms from the definition. The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** section 4 (iii) has the step from the third eigenvector to y^2, and the sentence after the Theorem says that the source found its automata by computer. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `d22638971408985d09a738bb62ef7efaeb0f3595`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Section 4 (iii): y^2 = v + 8(y - 2) + 24/5 with v = y^2 - 8y + 56/5 was computed again by hand and by program, and the group of the upper triangular matrices with ones on the diagonal is transitive on the vectors v + alpha (y - 2) + beta, as a direct computation with its entries shows. So it moves y^2 to every y^2 + by + c. The sentence after the Theorem, that the source derives the cases p = 3 and p = 5 from automata found by computer, agrees with the remark of the review below; the source was not opened again. Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the three test programs; I then re-derived every step myself and reran the programs. Author: account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a
novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: parts (a), (b) and (c) of the Theorem hold for every prime p >= 5. No error found. One step in section 4 (iii) is terse, and three points of wording in the record are listed below.**

| Statement | By hand | By the reviewer's programs |
| --- | --- | --- |
| Section 1: (1), (2), (3), part (a) | re-derived | C from F(C) = X by the definition; (1), (2), part (a), for p = 3, 5, 7, 11, 13 |
| Section 2: (4), (5), formula (6) | re-derived: (6) from (5) by the binomial theorem, with both ranges of i and r | the operators L_r from (5) against (6) |
| (7) to (11) and part (b) | re-derived, each of them; the count O((p^2 - 1)^(k/2)), the p^k zeros in a row, the bound (p+3)/2 for a run | (7) to (11); the longest run for p = 3 to 13 |
| Section 3: the list of states, the letters, that the parts are different, the reset word (1, p-1) | re-derived | the kernel of (c_m) from its definition for p = 3: 28 classes, 20 of them in one strongly connected part, and (1, 2) resets it |
| Section 4 (i) | re-derived | |
| Section 4 (ii): the ratio of the e_u is -(2u-1)/(8u); the chain 4, -2, 3/2, 9/5, -3, 9, 5, 3, -1, 2; the induction; the group | re-derived | the group for p = 5 to 31 |
| Section 4 (iii): the matrices A and N, the eigenvectors 1, y - 2, y^2 - 8y + 56/5, the entries 2, 33/16, -429/80 of N, k_1 = 8/3, k_2 = 88/75, the unitriangular argument | re-derived. p = 11 is left out because 33/16 = 0 mod 11, and p = 5 because n = 2 < 3 and two eigenvalues agree; the two explicit words cover them | A, N and the orbit of the quadratics for p = 5 to 31; the words for p = 5 and p = 11 |

**Errors and gaps.** No error. Nothing was changed in PROOF.md or in the record.

1. PROOF.md, section 4 (iii), "and so y^2 to every polynomial y^2 + by + c". The step is right but is not what the lines before it show. They treat the third eigenvector v_2 = y^2 - 8y + 56/5, and y^2 is not that vector: y^2 = v_2 + 8 v_1 + (24/5) v_0 with v_1 = y - 2 and v_0 = 1. What makes the step right is that the orbit of any
   vector of v_2 + span(v_0, v_1) under the whole group of unitriangular matrices is that coset, and y^2 lies in it. One more sentence would close it.
2. RESULT.md, the table: "Every formula of PROOF.md for the primes from 5 to 31" says more than `check_lemmas.py` does. It tests (2), part (a), the runs, (6) to (11), section 3 and section 4 (i) to (iii). It has no test of (1), (3) or (4), and it takes the operators of (5) from `verify.py` and formula (6) from `search.py`, not
   from the series C.
3. `claims.toml`, claims `automaton_3`, `automaton_5`, `automaton_7` (method `exhaustive`, check `ci`): `verify.py` counts the states in the form of PROOF.md, section 2, that is with the operators of (5) acting on polynomials, not from the coefficients c_m. So the three counts rest on sections 1 and 2, and the claims have no
   `rests_on` that says so. Sections 1 and 2 are right (first two rows), and for p = 3 the count from the definition of the kernel gives the same 28 and 20.
4. PROOF.md, the sentence after the Theorem, "The source proves this for p = 3 ... and p = 5". By the helper's reading of the source, for Conjecture 2.17 it reports automata found by computer for p = 3 and p = 5. I did not open the source, so I pass this on unchecked.

Source: arXiv:1810.03533v3 was opened by the helper only; by its report Conjectures 2.15, 2.16 and 2.17 agree with the Theorem, and equation (4) of the source is (2).

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/inverse_thue_morse_primes_fable_check.py` | no failure | 51 s |
| `uv run python docs/review-d/inverse_thue_morse_primes_fable_kernel.py` | p = 3: 28 classes, 20 in one strongly connected part, reset by (1, 2) | |
| `uv run python docs/review-d/inverse_thue_morse_primes_fable_mutate.py` | five wrong variants of the formulas, all noticed | |
| `verify.py` on 13 wrong records | all refused | |
| `verify.py` on two changed but right records | accepted | |

The programs import nothing from the problem folder; the second and third import the first.

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. Not checked: the counts 2236 and 571306 from the definition of the kernel (only through `verify.py`, see point 3); the two MathDB pages that STATEMENT.md names as not read.

## Dead ends

- No formula for the number of states in the strongly connected part was found: 20, 2224, 571290.
- For p = 11 the two maps A and N of PROOF.md do not reach all quadratics, because an entry 33/16 vanishes; the words in result.json use the single letters instead.
