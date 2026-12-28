# Result: Largest spectral norm and least trace norm of tournament matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): among the irreducible tournament matrices of order n >= 3 exactly the copies of S_n have the largest spectral norm. This is the conjecture of Gregory and Kirkland. Theorem 2 gives the value of this norm as 1/(2 sin(t/2)) with t the root of an explicit equation.
- **Same standing** (Theorem 3 and its Corollary): the transitive tournament has the least trace norm among all tournament matrices of order n, and only its copies have it. More generally it has the least det(yI + M M^T) for every y > 0, the least sum of p-th powers of the singular values for 0 < p < 2, and the largest for 2 < p <= 4.
- **By program, in CI:** for n = 3, ..., 7 and all tournaments, with whole numbers: only the copies of S_n have the largest spectral norm, and every coefficient of det(yI + M M^T) is at least that of U_n, which gives Theorem 3 for these n. The program computes no trace norm; that step is the integral in the proof of the Corollary.

Every claim is at novelty level `none`: the usual review databases were not searched and some neighbouring papers were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The largest spectral norm and the coefficients of det(yI + M M^T) for all tournaments with 3 to 7 vertices | `uv run python problems/tournament_singular_values/verify.py` | 1 s |
| The steps of the proofs on examples | `uv run python problems/tournament_singular_values/check_lemmas.py` | 2 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 2 good, 22 bad | `uv run conjecture-lab check` | |

Once, not in CI: the same functions with 8 vertices added (the limit in verify.py raised to 8, bound 41/2) accepted all tournaments, as the source reports for its own search.

Before the folder was made, all labelled tournaments with 3 to 6 vertices were tried with floating-point numbers: the largest norm occurs n! times for n = 4, 5, 6, which is the number of copies of S_n. The proof was written by account A and read once more line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** the equality case of the Corollary leaves out p = 2, and section 7 names the order of the rows for the Pfaffian. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `ee05374cb88addd957f555546ce74dd6ea56f140`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Corollary: for p = 2 the sum of the squares of the singular values is the trace of M^T M, the number of arcs, for every tournament matrix, so equality always holds and p = 2 has to be left out of the equality case; by hand. Section 7: with the rows in the order i, j, k, 0 the Pfaffian is K_ij K^_k0 - K_ik K^_j0 + K^_i0 K_jk = K_ij - K_ik + K_jk, which is 3 for a 3-cycle i -> j -> k -> i, and another order of the rows changes only the sign; by hand.

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test program; I then re-derived every step myself, reran the program and read `verify.py` line by line. Author: account A on another model (COLLAB.md), so this is a review by a different model for
correctness. It is not a novelty review, and nothing here is called new.

Commit read: c60526313e608834b9034756590a305f239705e3, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorems 1, 2, 3 and the Corollary hold. No error found in an argument. Three remarks on wording are listed below.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Set-up, s > 1, (1.1) | re-derived | exact counts of roots for all tournaments with n <= 8 |
| (1.2) | re-derived: B^T B is irreducible (n >= 4 is needed for the columns 3 and n), and B has more ones than the block of U_(n-1) | n = 4 to 40; false for n = 3, which the proof treats apart |
| (1.3), (1.4), (1.5) | re-derived: (N' - N)x = 0 gives x_i = x_j = 0, and the transpose gives y_i = y_j = 0 | all strongly connected N for n = 4 to 7 at the vectors of S_n |
| Section 2: the cover, the chains are irreducible | re-derived | all chains, n = 3 to 10 |
| **(2.1), the exchange when two pairs overlap** | re-derived. With a_1 < a_2 < b_1 < b_2: the two changes of the cost are (q - q')D and (p' - p)D, and both positive would give qp' > q'p against [a_2, b_1] >= 0; D = 0 gives four parallel vectors. After either replacement the listed properties hold again (a_3 > b_1 > a_2 and b_0 < a_2 < b_1), and exactly this one overlap is gone | all strongly connected F for n = 4 to 7 with 462 sets of integer vectors, ties included; 2174 replacements with their invariants |
| **(3.1): P and Q outside p, k, q, with p' and q'; E' = E** | re-derived. Outside the triple: p beats all above it and p'; k all above it; q all above it but q'. p is beaten by all below it but p'; k by all below it; q by all below it and by q'. So P_k - P_q and Q_q - Q_k are the sums over B, and P_p - P_k and Q_k - Q_p the sums over A. The maximum formula: H^2 = I, so (sI - H)^(-1) = (sI + H)/(s^2 - 1) | exact fractions, 192 pairs (chain, k), n = 4 to 8; the maximum against Phi from its definition |
| **(3.2) with (1.5): the turned tournament stays irreducible** | re-derived. The turned arc jumps over the member k, so it is none of the arcs i_r -> h -> i_(r+1), and no arc of the path n -> ... -> 1. It is 1 -> n only for i = p' = 1 and j = q' = n, and then (1, k) and (k, n) are not pairs of the chain, so 1 -> k -> n is there | all chains for n = 4 to 11: 8464 turned arcs, 210 of them 1 -> n, all irreducible |
| **Section 4, the list and the equality part** | re-derived. Each of the four chains is a copy of S_n in the order given. The pair x, y of S_n is unique; for 2 <= j <= n-1, x_j rises and y_j falls strictly, v_1 lies on one axis and v_n on the other, so the angles are different and the numbering of section 2 is that of S_n. Then y_n = 0 and x_i > 0 for i >= 2 force n to beat only 1, and the equal costs give F = {(1, n)} | the vectors of S_n for n = 4 to 25 and 40 |
| **Theorem 2: the equations, the end equation, the single root** | re-derived. The equations listed are M^T y = sx, and Mx = sy follows from the symmetry; the end equation is (s^2 + s - 1) x_2 = s y_2; the derivative of the right side has the sign of 1 - 2z^3 with z < 1/2 because t < pi/3; all x_j > 0 at the root | n = 4 to 30, 50, 80 to 40 digits; one change of sign on a grid of 2000 points |
| **(5.1)** | re-derived, every entry of the 2 x 2 matrix and g = a r f | exact fractions, 122 tournaments: every class with n <= 6, 41 of order 7, and U_n |
| **Section 6: both expansions, the Pfaffians of U_n** | re-derived: g is the determinant of the bordered matrix by the Schur complement; a Pfaffian of order 2j has an odd number of terms; for U_n it is 1 by expanding along the first row | Pfaffians from the definition; f >= f_U and g >= g_U |
| **Section 7: convexity, the two derivatives, equality** | re-derived: the Hessian is positive definite for a > 1; a h_g = (a^2 - 1)((a+1)^(n-1) - (a-1)^(n-1)) is positive for n >= 2; a 3-cycle has a Pfaffian of square 9 | derivatives for n = 2 to 12 |
| Corollary | re-derived: the first integral converges for 0 < p < 2, the second for 2 < p < 4 | both integrals against z^(p/2); N_p for all classes with n <= 8 |

**Errors and gaps.** No error in an argument. Nothing was changed in PROOF.md or in the record.

1. PROOF.md, Corollary, "For p < 4 equality holds only for copies of U_n": this is meant for the two ranges just named. Read alone it includes p = 2, where every M has the same sum n(n-1)/2, as the next paragraph says. "For p < 4, p != 2" would be exact.
2. RESULT.md, "By program, in CI: both statements for n = 3, ..., 7": `verify.py` computes no trace norm. It checks that every coefficient of det(yI + M M^T) is at least that of U_n, which gives Theorem 3 for these n; the trace norm then follows by the integral of the Corollary, which is by hand. `claims.toml` words the claim `small_orders`
   rightly, with the determinant only.
3. PROOF.md, section 7, "the Pfaffian of K^ on i, j, k, 0 is ... = 3": this is for the rows in the order i, j, k, 0. In the increasing order of the indices it is 3 or -3. Only its square is used.

**`verify.py`.** Whole numbers only. It goes through every tournament of order n up to renumbering (each class of order n - 1 with one more vertex in all ways), takes the characteristic polynomial of M M^T by the recursion of Faddeev and LeVerrier, and decides "all roots below b" by the signs of the shifted polynomial, which is right because the roots are real. It
checks the claim `small_orders` as worded.

Source: D. A. Gregory, S. J. Kirkland, Electron. J. Linear Algebra 5 (1999), was opened by the helper only, at the address in STATEMENT.md. By its report the conjecture on pp. 51-52, the definition of S_n and Remark 2.3(4) on p. 43 agree with STATEMENT.md; the proof of Theorem 2.2 there could not be read line by line in the extracted text, and the
singular values of U_n that PROOF.md quotes from it were confirmed by the program for n = 2 to 40 instead. No other cited paper was opened.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/tournament_singular_values_fable_check.py` | 104 checks, no failure. Among the strongly connected tournaments with n <= 8 only the copies of S_n have the largest spectral norm (n = 8: 20.7536 against 20.3983 for the next); only the copies of U_n have the least trace norm | 53 s |
| `verify.py` on seven wrong records of mine: for n = 6 a bound above S_6 and one below the next tournament; a coefficient + 1 for n = 7 and - 1 for n = 5; a list one short; a float; a wrong order | all refused | |
| `verify.py` on an unchanged copy, and with another true bound for n = 6 (1033/100) | accepted | |

The program imports nothing from the repository. Its counts of roots and its determinants are exact; the trace norms, Theorem 2 and the hill climbing for n = 9 to 14 use floating point or mpmath, so those are tests.

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. Not checked: all tournaments with n >= 9; the trace norm for n <= 8 in exact arithmetic (the margins in floating point are at least 0.39); the proofs in the source.

## Dead ends

- The squares of the singular values of M are in general not majorised by those of the transitive tournament. This fails first for n = 5, so a proof of the second statement cannot go that way.
- Not proved: the inequality between the coefficients of det(yI + M M^T), which holds for n <= 8, and the inequality for p-th powers with 4 < p < infinity, which holds for n <= 6 and p = 5, 6, 8, 12.
