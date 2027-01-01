# Result: A lower bound for the largest eigenvalue of the gcd matrix

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof with a finite check by program, reviewed for correctness by account D on another model** (PROOF.md; Review below): for every n >= 1 the sum s_n of the entries of the gcd matrix of order n satisfies s_n/n > (6/pi^2) n log n. So its largest eigenvalue is larger than (6/pi^2) n log n, as Merikoski conjectures, and his stronger conjecture holds too.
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

**PROOF.md changed after the reviews below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** the page of the stronger conjecture is 1037, section 1 has the reason for the upper bound of Delta, and section 5 says that the digits are cut off. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence himself and ran the helper's program again (it is not in the repository, imports nothing from `problems/`, and ended with OK). The review is for correctness only and does not judge novelty. Commit read: `6b3b5878031793d24d7f1b6284e947828549516f`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the text of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: the displayed line for D(x) minus x log x + (2 gamma - 1)x is Delta(x) = s - {s}^2 + 2x rho - 2 sum {x/k}; |2x rho| <= 1/4, and -{s}^2 and the sum with its sign are not positive, so Delta(x) <= s + 1/4; the sum is at most M = s - {s}, so Delta(x) >= -s + {s}(2 - {s}) - 1/4 >= -s - 1/4. The digits: c = -0.168035..., zeta'(2) = -0.937548..., zeta(3/2) = 2.612375..., kappa = 0.244341... (helper's program, 50 digits, run again), so the four printed numbers are these cut off. The page: the helper opened the paper at dml.cz and found the sentence on p. 1037; the reviewer did not open it again for this change. Not checked: nothing else of the file.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: bff9cfb059870caba8cfef30572f60158b090474, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** Every step of sections 1 to 4 was derived again by hand before the printed reason was read, and every displayed bound was then tested by a program of the reviewer. No error and no gap was found in the argument. One page number of the source is wrong (point 1), and two remarks on wording follow.

Compared with the source (the PDF of the journal at dml.cz, opened and read by the reviewer on 2027-01-01): A_n, lambda_n, s_n and l_n = s_n/n are defined on p. 1027, with lambda_n > l_n in (1) there; the conjecture (3), lambda_n > (6/pi^2) n log n =: v_n, is on p. 1029, word for word as STATEMENT.md quotes it; the sentence of the abstract is quoted rightly. The source takes n > 1; for n = 1 the statement is 1 > 0. The values l_n and v_n of its Examples 2, 5, 6 and 7 (n = 4, 20, 50, 150) came out of a direct count as printed.

| Statement | By hand | By program (`gcd_matrix_eigenvalue_fable_own.py`; intervals of mpmath with 30 digits unless said) |
| --- | --- | --- |
| Section 1: D(x) = 2 sum_{k <= M} floor(x/k) - M^2 | yes | |
| The harmonic sum up to s with the remainder rho; rho = -P(s)/s^2 + 2 int P(t) t^(-3), both terms between the stated bounds, \|rho\| <= 1/(8x) | yes, signs included | |
| Delta(x) = s - {s}^2 + 2x rho - 2 sum {x/k}; Delta <= s + 1/4 and Delta >= -s - 1/4 | yes | (1) for every whole x <= 200,000 and just below every whole x (where Delta is least): Delta/x^(1/2) lies in [-0.812, 0.961] |
| (2): Abel summation, the main terms give the expression plus gamma - 3/4, the terms with Delta give (5/3)x^(3/2) + x/2 - 11/12, and \|gamma - 3/4\| < 11/12 | yes | at whole x <= 20,000 and just below |
| (3): N(N+1)/2 between y(y-1)/2 and y(y+1)/2, the harmonic sum, the tail of 1/k^2 is at most 1/(x - 1/2) <= 2/x | yes | the same range |
| Section 3: g(x) is twice the sum of (2) minus the sum of (3); (4) with c = 2 gamma - 1/2 - Z/2 | yes | the identity for x <= 400 in whole numbers; (4) for x <= 20,000 |
| (5): s_n = sum phi(d) floor(n/d)^2 = sum mu(m) g(n/m) | yes | s_n by the double sum of gcd(i, j), by phi and by (5): equal for n <= 300 ((5) for n <= 150) |
| The main terms: sum mu(m)/m^2 = 1/Z, sum mu(m) log m/m^2 = zeta'(2)/Z^2, kappa = (c - zeta'(2)/Z)/Z | yes | c = -0.16804, zeta'(2) = -0.93755, zeta(3/2) = 2.61238, kappa = 0.24434 |
| The tails m > n: sum 1/m^2 <= 1/n; log(t/n)/t^2 rises to 1/(2e n^2) at t = n e^(1/2) and falls, so the sum is at most the integral 1/n plus the largest value; together at most 1.17n + 0.2 <= 2n | yes (a sum of a function with one maximum is at most its integral plus the maximum) | in floating point, for n = 1, 8, ..., 295 and m up to 4 * 10^6 with the rest bounded by an integral |
| The error terms: (10/3) zeta(3/2) n^(3/2) + (n/2)(5 + log n)(1 + log n) | yes | |
| (6); the subtracted terms fall; at n = 2000 they are 0.1948, 0.0271 and 0.0010, together 0.2229 < 0.224 < 0.244 | yes | (6) against the true s_n for every n from 2000 to 30,000: the least slack is 0.0531 n^2 |
| The finite part, n <= 2000 | | s_n > (6/pi^2) n^2 log n for every n <= 30,000; from 2000 on the least value of (s_n - (6/pi^2) n^2 log n)/n^2 is 0.23979 |
| "Hence lambda_n > v_n" | yes (Rayleigh quotient of the vector of ones) | |

`verify.py` was read line by line: phi from sum_{d | n} phi(d) = n, the growth of s_n, an upper bound z < (pi^2/6) 10^30 and a lower bound for the logarithm; it is right and imports nothing from the folder. It accepts the record (exit 0) and refused all ten wrong records of the reviewer: a float, a string, the sum at n = 100 raised by 1, two sums exchanged, `last` = 50,001, `last` as a float, a sum beyond `last`, the sums left out, an entry for n = 0, and a record cut in the middle. `check_lemmas.py`, its `--self-test` and the tests of the folder pass (23 passed).

Errors and gaps. There is no error in a statement of the proof.

1. A wrong page number. The sentence "The examples suggest a stronger conjecture that actually l_n > v_n" stands on p. 1037 of the source (section 10), not on p. 1036. STATEMENT.md and `status.toml` are corrected with this review; PROOF.md, line 9, still says p. 1036 and is left as it is, because the proof file must not change after the review. Nothing depends on it.
2. A remark on wording, section 1: "So Delta(x) <= s + 1/4" uses that -{s}^2 and the sum of the {x/k} are not positive and 2x rho <= 1/4; the text gives the reason only for the lower bound.
3. A remark on wording, section 5: the constants are cut off, not rounded (c = -0.168036..., zeta'(2) = -0.937548..., zeta(3/2) = 2.612375...). The bounds used in section 4 (\|c\| < 0.17, kappa > 0.244, zeta(3/2) < 2.613) are right.

Program, in `docs/review-d/`: `gcd_matrix_eigenvalue_fable_own.py`, 578,787 checks in 23 seconds, prints `OK` and exits 0. It imports nothing from `problems/`.

Not opened: F. Balatoni (1969, in Hungarian), to which the source credits the case of large n, so the sentence of STATEMENT.md on what follows from it was not compared; Haukkanen and Tóth, arXiv:1707.09473, named in section 6 for the asymptotic formula (the proof does not use it); Hong and Loewy (2004). Not read: `search.py`, `test_problem.py`, and `check_lemmas.py` (run only). Not checked: the history and the searches in STATEMENT.md, and the run to 2 * 10^7 that RESULT.md mentions.

## Dead ends

- A first proof used the hyperbola method for the function g of PROOF.md directly. It has smaller error terms but many more of them; writing g with the sums of tau and sigma is shorter and still leaves only a small range for the program.
