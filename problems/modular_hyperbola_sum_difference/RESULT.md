# Result: Sums against differences on the modular hyperbola xy = 1 mod n: densities and normal order of c(n)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md; Review below): ln c(n) is an additive function whose prime values are 0 except at p = 3 mod 4, where they are about 2/p. By the Erdős–Wintner theorem it has a limiting distribution G, and by Lévy's theorem G is continuous, because the sum of 1/p over p = 3 mod 4 diverges. Hence:
  - {n : c(n) = 1} has density 0 (EKSY's question 1: yes);
  - {n : c(n) < 1} has a density, G(0), and it is positive: the numbers 9m with m squarefree and free of 2, 3 and the primes p = 3 mod 4 in [7, 100] give lower density more than 0.012 (EKSY's question 2: the density exists and is non-zero; its value is not determined). Khan's set {n : #S(n) <= #D(n)} has the same density, so it is positive;
  - c has no non-decreasing normal order (EKSY's question 3, in this sense).
- **By program, in CI:** #S(n) and #D(n) for 2 <= n <= 3000 from the definition; multiplicativity and the values at primes, at prime powers p^k with p = 1 mod 4, at 9, 2 and 4 in that range; among 2 <= n <= 3000, 412 have c(n) < 1, 664 have c(n) = 1 and 1923 have c(n) > 1.

Numerically (floating point and multiplicative extrapolation, earlier in this round, not in this folder): the proportion with c(n) < 1 is 0.1387 (n <= 10^4), 0.13812 (10^5), 0.138079 (10^6), 0.138074 (3 * 10^6); the proportion with c(n) = 1 falls slowly, 0.205, 0.183, 0.166, 0.160 at the same points, as a continuous G predicts (convergence of order 1/(ln x)^(1/2)). So G(0) is about 0.138.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27, in a scratch copy of the repository (commit 31eae37 of main with this folder added).

| What | Command | Time |
| --- | --- | --- |
| #S(n), #D(n) for n <= 3000, the facts F1 to F5 in that range, the three counts, against the record | `uv run python problems/modular_hyperbola_sum_difference/verify.py` | 3 s |
| F1 to F5 with separate code, the constants of section 3 as exact rationals, the set M up to 60000 | `uv run python problems/modular_hyperbola_sum_difference/check_lemmas.py` | 1 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Tests: record, 3 good and 17 bad controls, search.py rewrites the record, three computations of the sizes agree for n <= 400 | `uv run pytest problems/modular_hyperbola_sum_difference -q` | |
| Records, claims, controls | `uv run conjecture-lab check` | |

search.py builds the table from the prime powers by multiplicativity; verify.py and check_lemmas.py compute every n from the definition, with separate code.

The proof was written in an earlier session of this round and reread here line by line by the same model. Changes in this pass: the continuity step now applies Lévy's criterion directly (max_x P(X_p = x) <= 1 - 1/p + 1/p^2 for p = 3 mod 4), instead of quoting the criterion for additive functions only; F2 for k >= 2 is attributed to Bower, Evans, Luo and Miller (Corollary 3.7) and is not used beyond the prime case; the prime case of F2 and F3 is proved; the uniform convergence in (d) is attributed to Pólya's lemma.

## Scratch-copy run

In /home/claude/lab-scratch-b, a copy of main at 31eae37 (history fetched in full with `git fetch --unshallow`, so that the reviewed commits of other folders resolve), with this folder in problems/ and its entry appended to status.toml, on 2026-12-27:

- `uv run pytest problems/modular_hyperbola_sum_difference -q`: 25 passed in 30 s.
- `uv run conjecture-lab status --write` and `uv run conjecture-lab paper-data` (README tables, docs/results.md, COLLAB.md board, papers/claims.sty), then `uv run conjecture-lab check --part 64/117` (all structural, claim-file and control checks for every problem; the verify scripts of this problem only): exit 0, "checked 117 problem(s), 0 settled: ok". The full `check` without `--part` was started and stopped after 20 minutes; it runs every problem's verify scripts.
- The check reported 10 folders waiting for a review by a different model, this one and concave_partition_growth_constant among them, which is the limit: with both added, `conjecture-lab new` makes no further folder until one is reviewed.

## Review

**PROOF.md changed after the review below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** section 4 fixes epsilon before the argument and says why the strict inequality in the second window is enough, the remark on c_2(a; n) claims no more than is shown, the cited theorem names equal values, and section 5 says that the last finite test cannot fail. No theorem changed.

**Review of this change by account D, 2027-01-01** (model `claude-fable-5-2`; no helper; correctness only, novelty not judged). Read: the change to the proof file on the branch `fm/a-proof-wording-5`, commit 3a0b61f74f5689803baa69bca4d0590a43f2a9db, which is the `reviewed_commit`; the rest of the file is as it was read before. **The change holds.** Derived again, section 4 in its new order: epsilon is fixed first with sup_t [G(t + eta) - G(t - eta)] < 1/2 for eta = -ln(1 - epsilon) >= ln(1 + epsilon); the first window gives G(tau_x + eta) >= 1 - o(1); in the second window at most o(x) numbers have g(n) < tau_x - eta, so G(t) <= o(1) for every t < tau_x - eta with one bound for all t, and the continuity of G gives G(tau_x - eta) <= o(1); the difference is then above 1/2 for large x, against the choice of epsilon. The remark on c_2(a; n) now claims nothing. The wording of the Erdős-Wintner theorem (probabilities of equal values are added) is right. The new sentence of section 5 repeats point 5 of the review below (the 72 primes from 103 to 971, 191 digits), which the reviewer computed then. Not checked: the original papers of Erdős and Wintner and of Lévy, which nobody opened, as the file now says.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on `claude-fable-5-2` (NT2), who read the whole proof independently, opened the sources and wrote four programs. The reviewer derived every step again himself, wrote his own program, and checked the helper's findings that are repeated below. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 63f755242066528eed68911064efe824e7ad3fd2, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds, given the three cited theorems.** Sections 1 to 4 were derived again by hand by the reviewer and, independently, by the helper; no error was found in the Theorem, parts (a) to (d), and no gap that affects it. Part (a) rests on the Erdős–Wintner theorem and on Lévy's criterion, and part (d) on Pólya's lemma; none of the three was opened in its original paper by the author, the helper or the reviewer (point 1). One reason in section 4 is compressed (point 3), one remark outside the Theorem is not literally right (point 4), and the rest is wording.

Compared with the sources (PDFs downloaded by the helper; the passages were read by the reviewer in the extracted text, which drops bars and subscripts): Eichhorn, Khan, Stein and Yankov, the definitions of the two sets and of c(n) (p. 5 and section 4) and the three questions of section 4.1 (p. 20), word for word as STATEMENT.md quotes them; Khan (2011), p. 2, the open question on {n : D(Z_n^*) <= 0}; Bower, Evans, Luo and Miller (arXiv:1212.2930), the definition of c_2(a; n) with (a, n) = 1. The helper also read Propositions 2 and 9 and Theorems 7, 8 and 13 of the first paper and compared their formulas with the definition at every prime power up to 6000.

| Statement | By hand (reviewer) | By program (`modular_hyperbola_sum_difference_fable_own.py`, whole numbers and fractions only) | Helper NT2 |
| --- | --- | --- | --- |
| F1 to F5 and (1) | derived again: the Chinese remainder theorem, and the two counts on the conics for F3 and the prime case of F2; 2/(p - 1) <= 3/p for p >= 3 | sizes from the definition for n <= 4000 (for n <= 150 also from all pairs); F1 at 7,658 coprime products, F2 at 281 prime powers, F3, F4, F5 | derived again; computed up to 6000, prime powers up to 10^6 |
| (a): the three series, the law of the sum of the X_p | derived again from the cited theorem | not tested | hypotheses derived again; the statement compared with arXiv:2002.07475, p. 1 |
| (a), continuity: P(X_p = 0) <= 1 - 1/p + 1/p^2, the other atoms at most 1/p, the product over p = 3 mod 4 is 0 | derived again: (1 - 1/p) / (p (p - 1)) = 1/p^2; the primes that are not 3 mod 4 give factors at most 1; Lévy's criterion is used in the direction "product 0 gives continuity" | the identity and 1/p <= 1 - 1/p + 1/p^2 for the primes below 1000 | derived again, computed for primes below 2000 |
| (b), and the existence of the density in (c) | derived again | not tested | derived again |
| Section 3: the density delta of M, c(9m), the sum of h, Markov's inequality, 0.074, 0.012 | derived again; 3/(100 ln(3/2)) = 0.07399 | E has 14 primes; delta between 0.19181993 and 0.19181994 from rational bounds of pi; c(9m) from the definition at 83 values of m; 3/(y ln(3/2)) <= 0.074, and with y = 99 it would fail; (delta - 0.074)/9 > 0.012; the sum of 3/p over M up to 60,000 is 30.54 against 1800 | derived again and computed; see point 5 |
| Section 4: the two windows, the uniform count, the contradiction | derived again; see points 2 and 3 | not tested (no table can test it) | derived again |
| Remarks after section 4 | G(t) < 1 derived again; the first sentence: see point 4 | not tested | computed for seven values of a |
| The counts 412, 664, 1923 for n <= 3000 | | the same counts | the same counts, and the proportions of RESULT.md up to 10^6 |

`verify.py` was read line by line. It computes both sizes from the definition for every n of the record and compares, then checks F1 to F5 on the table and the three counts; so it proves what it prints, and it says nothing about sections 2 to 4. It accepts result.json and refused 15 wrong records of the reviewer (two sizes exchanged at n = 7, one sum more at n = 2021, the counts exchanged, one count lowered, n_max = 3001 with the old table, a table one entry short, a shifted table, a pair as a string, a float, a count as a string, an extra key, n_max = 0 and 10^9, a truncated file, and ratios in place of sizes) and 19 of the helper. `check_lemmas.py` and its `--self-test`, and the tests of the folder, pass.

1. **The cited theorems.** The Erdős–Wintner theorem, Lévy's theorem on series of independent discrete variables and Pólya's lemma are classical and are stated correctly as far as the reviewer knows them; the helper found the first, and the continuity criterion in the form "continuous if and only if the sum of 1/p over the primes with f(p) != 0 diverges", on p. 1 of Tenenbaum and Verwee, arXiv:2002.07475, which gives the continuity in (a) directly. The original papers of 1931, 1938 and 1939 were not opened by anyone, and STATEMENT.md says so.
2. **Wording, section 4, order of the choices.** The proof fixes epsilon in (0, 1/4) and ends with "for small epsilon it is below 1/2". The order should be: choose epsilon, and with it eta, so small that the supremum of G(t + eta) - G(t - eta) is below 1, and then run the argument. This is allowed because a normal order satisfies its condition for every epsilon. (Found by the helper; checked by the reviewer.)
3. **A compressed reason, section 4.** The window (3x/4, x] shows that the number of n with g(n) < tau_x - eta is o(x), a strict inequality, while the uniform count is stated for "<=". The line "G((tau_x - eta)^-) = G(tau_x - eta)" covers it, since uniform convergence of the counts of {g <= t} gives the counts of {g < t} with G(t^-), and G is continuous; the proof does not say this. F(3x/4) means F at the integer part. The statement is true. (Found by the helper; checked by the reviewer.)
4. **The first remark after section 4 is not literally right.** Bower, Evans, Luo and Miller define c_2(a; n) only for (a, n) = 1 (the reviewer read this in their introduction), so for a other than 1 and -1 its logarithm is not an additive function on all positive integers, and "the same argument applies ... for every fixed a" needs an extension of the function and densities inside {n : (a, n) = 1}. The remark is not part of the Theorem or of claims.toml. (Found by the helper.)
5. **The finite tests of the Markov step cannot fail.** The smallest m in M with c(9m) >= 1 is the product of the 72 primes congruent to 3 mod 4 from 103 to 971, a number of 191 digits (computed by the helper and again by the reviewer). So in every range a program reaches, all of M has c(9m) < 1, and the lower bound of section 3 rests on the written argument alone, which both derived again. Section 5 of the proof could say so.
6. **Wording.** F2 for k >= 2 and c(4) = 1 are not used at all: the proof of (a) bounds the atoms only at p = 3 mod 4. In the statement of the Erdős–Wintner theorem, "P(X_p = f(p^k)) = (1 - 1/p) p^(-k)" is exact only when the values f(p^k) are different; the proof of (a) uses the right form ("possibly at some k >= 2"). On the table up to 4000 no prime power p^k with p = 3 mod 4 and k >= 2 has c = 1. The identity for the atom at 0 is not computed by `check_lemmas.py` and is not in its list of what is not checked.
7. **On the numbers in RESULT.md** (helper, not checked again by the reviewer beyond n <= 4000): the proportions up to 10^6 are right, and at 10^6 the proportion of c = 1 is still 0.166, so "G(0) is about 0.138" is supported by the counts only together with part (b). The proportions at 3 * 10^6 were not checked by anyone.
8. **Not opened:** Erdős and Wintner (1939), Lévy (1931), Erdős (1938), a source for Pólya's lemma, the books of Elliott and of Tenenbaum, the review MR2521951, Shparlinski's survey. Whether "no non-decreasing normal order" is the right reading of the third question is a matter of scope that this review does not judge; the claim names the reading.

Programs: `docs/review-d/modular_hyperbola_sum_difference_fable_own.py` (reviewer; 20,827 checks, exit code 0, 5 seconds; it imports nothing from `problems/`). The helper's four programs were run again by the reviewer (exit code 0 each); they are not in the repository, because one of them writes a table that another reads.

## Dead ends

- EKSY's suggested route to question 1 (show that every n with c(n) = 1 has all odd prime factors = 1 mod 4) cannot work: n = 192 = 2^6 * 3 has c(n) = 1, since c(64) = 1/2 and c(3) = 2; so do 960, 2496 and 2688 among n <= 3000 (from the record). The limit law avoids the question of which n give exactly 1.
- The value G(0) = 0.138... is not determined; the limit law is the law of an infinite sum of independent variables with no closed form found.
- A normal order in the unrestricted sense always exists (F = c itself), so question 3 needs a restriction; the answer here is for non-decreasing F.
