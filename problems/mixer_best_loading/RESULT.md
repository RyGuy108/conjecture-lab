# Result: The best way to load a one-dimensional mixer

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorem 1): for every even n the optimal half loads, in the order that the source defines, are exactly 1001 1001 ..., cut after n cells, and its complement. The source proves this for n = 2^m and says that it has no similar theorem for other n.
- **Same standing** (Theorem 2), for the distance from the uniform mixture after N steps, where q is the probability of a move to one side: for q > 1/3 these two loads are the only best half loads from the first step on, for q = 1/3 from the second step on. For q < 1/3 and n >= 4 the alternating loads 1010 ... are the only best ones after one step, but from step 1 + (3n)^(1/3) (1-2q)/q on, at the latest, 1001 1001 ... and its complement are the only best ones.
- **Same standing** (Theorems 3 and 4, short additions): if a third of the cells hold the first kind of particles, 010 010 ... is best after every number of steps; and the best half loads on a closed loop, for q <= 1/3 and, if 4 divides n, for q >= 1/3.
- **By program, in CI:** Theorem 1 for all even n <= 16, exactly; and the first step at which the two loads are the only best ones, for 30 pairs (n, q). For q = 1/4, the model of the source, this is step 2 for n = 4 and step 3 for n = 6, 8, 10, 12, 14.

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Theorem 1 for n <= 16 with polynomials modulo cyclotomic polynomials; first steps for 30 pairs (n, q), with integers | `uv run python problems/mixer_best_loading/verify.py` | under 1 s |
| Every numbered formula of the proof and all theorems on small mixers, by moving the loads cell by cell | `uv run python problems/mixer_best_loading/check_lemmas.py` | 2 s |
| Eight wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 25 bad | `uv run conjecture-lab check` | |

The proof was written by account A and read line by line again on the same model when this folder was made; no gap was found.

## Review

### Review by account D, 2027-01-01 (model claude-fable-5-2; the proof was written on Claude Opus)

**Commit read.** PROOF.md and the rest of `problems/mixer_best_loading` as of commit 3b255375ad2e8c414a605ac7dc198298540f1e43. The review checkout was at 43246c66; `git diff --quiet 3b255375 -- problems/mixer_best_loading` found no difference, so the folder read is the one of that commit.

**Verdict.** Correctness only; novelty was not judged. Theorem 1 HOLDS. Theorem 2 (a)–(d) HOLDS. Theorem 3 HOLDS. Theorem 4 HOLDS. Lemmas 5 and 6 and the formulas (1)–(8) hold. I found no error and no gap that a theorem needs. There are four wording points, listed below.

**What I re-derived, place by place.**

| Place in the proof | By hand | By program (`mixer_best_loading_fable_own.py`) |
| --- | --- | --- |
| Model against the source: matrix (3.1), reflecting ends, p + 2q = 1, 1 > p >= 1/2; measure (3.4), Euclidean norm; order (3.15)–(3.17); normalisation (3.21); theorem for n = 2^m, m >= 2; the quotation from p. 100 | compared with the page images of the source, all agree | the step of the chain, written from the words of the model, equals (3.1) for n = 2..8 |
| Section 1: A u_k = 2 c_k u_k also at both ends, l_k, y* with A y* = 0 (left end, inner cells, right end for n = 0 and 2 modulo 4), the converse, (2) | re-derived | eigenvectors in floating point, n <= 12; (2) exact for every (n, q, N) run |
| (1) and Lemma 5, with the case of equality | re-derived | Lemma 5 exact for every load with 1..n-1 ones, n <= 8, five q, 1 <= M <= N <= 5; (1) in floating point, n <= 6 |
| Lemma 6, (3) for a polynomial f of degree 5 | re-derived: the extension of Ay is (S + S^-1)Y for every real y, so it holds for powers and for small n too | the identity E A = (S + S^-1) E of matrices, exact, n <= 40 |
| Lemma 6, (4) and its factor 32 | re-derived: T*T = (2 + 2C) 4C^2 and 1 + 2C + (2C^2 - 1) = 2C(1 + C), C = (S + S^-1)/2, so the operator is 16 C^3 (1 + C)^2, and (3) doubles it | exact as integers: R_0 + 2R_1 + R_2 = y^T A^3 (2 + A)^2 y for every sign vector, n = 2..22; as quadratic forms, n <= 40; against the cosine sum of the lemma in floating point, n <= 12 |
| Lemma 6, R_1 >= 0 and (5) | re-derived | every product x_j x_(j+1) >= 0, and (5), every sign vector, n = 2..22 |
| Lemma 6, R_0 + R_2 >= 4: all z_j = 0 forces x = 0; the four places -2..1; period 4; the right end forces n even | re-derived. The kernel step is right because S is diagonalisable. For n = 3 the circle has 6 places, periods 4 and 6 give period 2, and the text still reaches its contradiction | for every sign vector, n = 2..22: all z_j = 0 happens exactly for +-y* with n even, and then x = 0 |
| Lemma 6, the case -6-j = j modulo 2n, and small n (2, 3, 4) | re-derived. The parity arguments use only the sums of the coefficients (8 and 4), so windows that overlap themselves do no harm. I wrote out n = 2, j = 1 | R_0 + R_2 >= 4 and R_0 + 2R_1 + R_2 >= 4 for every sign vector other than +-y*, n = 2..22, odd n included |
| Theorem 1 | re-derived from Lemma 6 | exact, in Z[2cos(2 pi/4n)], every half load, every even n from 2 to 24 (to 26 with `--big`): only the pattern and its complement are orthogonal to u_1..u_(n/2-1) |
| Theorem 2, (6) | re-derived | exact, all half loads |
| Theorem 2 (a), q > 1/3 and q = 1/3 with the case of equality in Lemma 5 | re-derived: c_k = 0 or -1, and -1 does not occur | q = 1/3, 17/50, 7/20, 2/5, 9/20, 1/2 for n = 2..12, and q = 1/3, 2/5 for n = 14: only best from N = 1 for q > 1/3; at q = 1/3 best at N = 1 with a tie for n >= 4, only best from N = 2 |
| Theorem 2 (b) | re-derived; n = 4, q = 1/4 worked out by hand for N = 1 and 2 | alternating load the only best after one step, with the stated value, every q < 1/3 run, n = 4..22 |
| Theorem 2 (c), from Lemma 6 to (7), and the arithmetic 192 = 64 * 3 | re-derived | (7) exact for every other half load and every N run; only best for N from the bound to the bound + 3 |
| Theorem 2 (d) | re-derived | "best" and "only best" never switch back within the steps run |
| First steps, 30 pairs (n, q) of claims.toml; "2 for n = 4, 3 for n = 6..14" and "between 6 and 8" at q = 1/4 | (4, 1/4) by hand | all 30 agree; the bound of (c) at q = 1/4 is 6, 7, 7, 8, 8, 8 |
| Theorem 3, (8), the value, uniqueness with the cases 1 - 3q = 0 and the right end | re-derived. The right end needs no extra step: s_0..s_(n-2) fix x_1..x_(n-1) | all loads with n/3 ones, n = 3, 6, 9, 12, 15, six q, N <= 5. At q = 1/2 there are 3 best loads for each of these n |
| Theorem 4 | re-derived | all half loads on the loop, n = 4..16, seven q, N <= 5 |

**Places named for account D, in order.** (1) Lemma 6, R_0 + R_2 >= 4: holds, rows above. (2) (4) with 32 and (3) for degree 5: hold. (3) Theorem 2 (c): holds. (4) Theorem 2 (a) at q = 1/3, equality in Lemma 5, and (d): hold. (5) Theorem 3, only one best load: holds. (6) The order: it is the one of the source; see wording point 1.

**What I only read.** `search.py`, `test_problem.py`, `claims.toml`, `result.json`, all 28 controls. Of `check_lemmas.py` I read the head, the section names and the list of wrong variants, not the bodies; I ran it.

**What I did not check.** Theorems 1–4 for n beyond the ranges above rest on my reading of the proof, not on a program. I did not run `make check` or `conjecture-lab check`. I did not read section 4 and the appendix of the source (its own proof for n = 2^m). I made no search for earlier work. Nothing was formalised.

**Sources opened.** The source, K. Uchimura, T. Yoshizawa, K. Shimura, J. Oper. Res. Soc. Japan 26 (1983) 85–104, as the PDF from J-STAGE (`.../26_KJ00001202386/_pdf/-char/ja`, 20 pages; the plain `_pdf` address timed out), on 2027-01-01. I read pp. 88–93 and 99–100 as page images and the abstract in the machine-read text. Not opened: Akao, Shindo and Angel (1982); Satoh and Terashita (KONA 1983).

**Wrong records tried on `verify.py`** (mine, not in controls/, kept in `records/`): 36 wrong records, all refused with a message and exit 1. Among them: a first step one too early or one too late for (10, 1/8), (12, 1/4), (14, 1/4), (8, 1/3), (4, 2/5), (4, 1/20), (6, 1/2); step 3 for (16, 1/4), where it is 4; one wrong row deep in a long list; negative a or b; the same (n, q) with two steps; a key twice; order_up_to as a string, true, 0, -2, 1e1 and NaN; rows with a string, null, Infinity, five entries, a nested list; a list at the top; b = 1001; 61 steps; a step of 401 digits; an empty file; text after the record. Three right records of mine were accepted. None was accepted wrongly.

**Errors and gaps.** None.

**Wording points.**

1. Theorem 1, "in the sense of the source". The source defines its order under 1 > p >= 1/2 (its (3.2)), where all eigenvalues are positive and fall with k (its (3.6)); that is what makes the first mode the slowest one. The folder allows q up to 1/2, where the last eigenvalues are negative and can be larger in size than earlier ones. Theorem 1 is a statement on orthogonality and does not depend on q, so it is true as written. For 1/4 < q <= 1/2 the order is then only formal, and that the patterns are really the fastest rests on Theorem 2. PROOF.md and STATEMENT.md give the range of the source; a sentence saying this at Theorem 1 would help. In my runs ((n, q) = (8, 2/5), (8, 1/2), (10, 1/2), (12, 3/10), (12, 2/5), (12, 9/20), (12, 1/2)) I found no two half loads that the order ranks against their distances at all of the steps 181–200. That is a search in small cases and proves nothing for larger n.
2. After Theorem 2: "3 for n = 6, 8, 10, 12, 14" at q = 1/4 is right. My program gives 4 for n = 16, 18, 20 and 22 (for n = 16 and 18 the best half load after 3 steps is the alternating one). The folder does not claim these, and RESULT.md says the growth is not known. The text should not be read as "3 for all n".
3. Lemma 6 is not sharp. The least value of R_0 + 2R_1 + R_2 over sign vectors other than +-y* is 256, 40, 16, 24, 12, 20 for n = 2..7, then 8 for even and 16 for odd n up to 22. So 1/4 holds in place of 1/8 in this range. No change is needed.
4. `claims.toml`, `third_and_loop`, leaves the conditions "n a multiple of 3" and "n >= 4 on the loop" to PROOF.md.

**Commands** (from the checkout, 8-core Mac, Python of the repository, numpy 2.5.5, sympy 1.14.0).

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python problems/mixer_best_loading/verify.py` | exit 0, both claims printed | 0.2 s |
| `uv run --no-sync python problems/mixer_best_loading/check_lemmas.py` | exit 0, five sections ok | 1.9 s |
| `... check_lemmas.py --self-test` | exit 0, 8 wrong variants noticed | 0.1 s |
| `uv run --no-sync python -m pytest -p no:cacheprovider -q problems/mixer_best_loading` | 32 passed | 2.9 s |
| `verify.py` on each control | 3 good accepted, 25 bad refused | |
| `verify.py` on each of my 39 records | 36 wrong refused, 3 right accepted | |
| `uv run --no-sync python mixer_best_loading_fable_own.py` | ALL OK, 44406 checks, 11 wrong variants noticed, exit 0 | 16 s, 1.1 GB |
| `... mixer_best_loading_fable_own.py --big` (Theorem 1 to n = 26) | ALL OK, 44420 checks, exit 0 | 19 s, 1.3 GB |

My program imports nothing from `problems/`. Its distances are integers. Its test of the order is exact; floating point is used only for cross-checks against the cosine formulas, and each such check says so in the code.

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/mixer_best_loading_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to 3b255375ad2e8c414a605ac7dc198298540f1e43, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- The bound for the number of steps is not sharp: for q = 1/4 it gives 6 to 8 steps for n = 4 to 14, where 2 or 3 are enough. Whether the first step stays bounded as n grows, for fixed q < 1/3, is not known here.
- Other fractions of the first kind than 1/2 and 1/3 are not treated. The source looks at n = 16 with 4 ones.
- On a closed loop with q > 1/3 and n even but not divisible by 4, the best half load is not determined.
