# Result: How to lose as little as possible: the best number of tosses

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Everything in this list is about questions 4 and 5 of section 11, and the number n_0(j), of Addona, Wagon and Wilf (Ars Math. Contemp. 4 (2011) 29-62).

- **Written proof, reviewed for correctness by account D on another model; Review below** (PROOF.md, Theorem A): for p + q < 1, d = p - q <= v/100 and v = q(1 - q), the best number of tosses is N = ceil(1/(2d) - 3/2 + 1/(4v) - kappa d + mu d^2 + eps) with |eps| <= 26 d^3/v^4. The numbers kappa and mu are given there.
- **Same standing** (Corollary B): both parts of question 5 are true in this reading: among all pairs with N <= M, the proportion of exceptions is O(M^(-1/2)). The reading is discussed in STATEMENT.md.
- **Same standing** (Theorem C): both limits of question 4 are as conjectured, for every n >= 1.
- **Same standing** (Theorem D): |n_0(j) - 2j^2| <= 1600j for j >= 3000, so n_0(j) = 2j^2 + O(j), and n_0(j) < 3j^2 for j >= 3000.
- **By program, in CI:** the best number of tosses for 191 pairs (q, p); the limits of question 4 for n = 1 to 12; and n_0(j) >= 16, 31, 48 for j = 2, 3, 4. As 3j^2 = 12, 27, 48, the guess n_0(j) < 3j^2 is false for these three j.

Every claim is at novelty level `none`: Google Scholar and MathSciNet were searched for citing works only, and zbMATH not at all (STATEMENT.md).

## What is not settled

- The other reading of question 5, with the points where N is exactly M.
- Whether n_0(j) < 3j^2 for all j from 5 to 2999. The numbers in the table below say so for j <= 12, as far as they go.
- The exact values of n_0(j). For j <= 8 the programs cover n up to 6j^2 + 20, not all n.

| j | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| least n_0 that works for all n from n_0 to 6j^2 + 20 | 1 | 16 | 31 | 48 | 69 | 93 | 121 | 153 | 190 | 230 | 275 | 323 |
| 3j^2 | 3 | 12 | 27 | 48 | 75 | 108 | 147 | 192 | 243 | 300 | 363 | 432 |

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| Best n for 191 pairs, limits of question 4 for n <= 12, and the line of n_0(j) for j <= 8 and n <= 3j^2 + 10, from the binomial sums with integers and fractions | `uv run python problems/lose_little_best_tosses/verify.py` | 3 s |
| Every numbered formula and bound of PROOF.md on examples; the coefficient of t^3 as an identity | `uv run python problems/lose_little_best_tosses/check_lemmas.py` | 5 s |
| Eleven wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| The table above, 50 digits, not exact | `uv run python problems/lose_little_best_tosses/search.py --line 12` | 7 s |
| How often the formulas of question 5 hold, random points, 50 digits | `... search.py --sample` | 8 s |
| Controls: 3 good, 39 bad | `uv run conjecture-lab check` | |

The random points have X uniform in (0, 1) and Y uniform in (M/2, M):

| M | points | N is not the formula of 5(b) | N is not N^- |
| --- | --- | --- | --- |
| 10 | 2000 | 686 | 127 |
| 30 | 2000 | 506 | 166 |
| 100 | 2000 | 259 | 96 |
| 300 | 1000 | 93 | 23 |
| 1000 | 300 | 17 | 4 |

The proofs were written and re-derived by account A, on one model. Before the folder was made, a separate program compared the rule of Lemma 1 with the binomial sums, the limits of question 4 for n = 1 to 4, and n_0(j) for j <= 8, with the same results.
The bounds in the proofs are not sharp: in the examples the error in Theorem A is below d^3/v^4 (the proof gives 26 d^3/v^4), and n_0(j) - 2j^2 is about 3j for j = 12.

The coefficient of t^3 in the expansion (it gives mu, and Theorem D needs it) was first found by computer algebra. PROOF.md derives it by hand, and check_lemmas.py compares both sides at enough points to prove the identity.

## Review

**PROOF.md changed after the review below (2027-01-01, account A), and the change is reviewed in the next paragraphs:** the misprint in F_2 (Lemma 3) is corrected, the definition of n_0(j) names the misprint in the source, the numbers of the arXiv version are given, and it is said for which a Phi is defined. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D on `claude-fable-5-2`, without a helper; the author is account A on another model. Read: the branch `fm/a-proof-wording-6` at dad66794; the commit that last changed PROOF.md is 513c18a57530ad10c69ccd5483f7f9d35f508441. Only the change since the signed review was reviewed (`git diff origin/fm/d-review-proofs-14...HEAD`), with as much of the proof as the changed sentences use; it is a review of correctness and calls nothing new. **The changed text holds. No error and no gap; no theorem changed.** *Derived again by hand:* that the proof uses Phi only at numbers a that belong to a whole n (in the proof of Theorem A, and in (19) with k in place of n and a = a_0, where |a_0| <= 1/4); that steps 2 and 3 of section 5 bound the bad part of the half X < 1 and step 4 gives the area of that half of R_M, so the new sentence after Corollary B follows; that the source's line L_(n+j-1) is p = q + 1/(2(n + j) - 1) = q + d_(n,j); and that the line L_(n+j+1), as the source's Definition prints it, cannot be meant, because by the source's own bound L_k <= p_k it lies below the curve p_(n+1) and so never meets p_(n+2j-1) for j = 1. *Computed again* (`lose_little_best_tosses_change_fable_own.py`: exact arithmetic, nothing from `problems/`, 599 checks, exit code 0, 2.5 minutes): Phi from the game itself, as (n + 1)((1 - d) - Z_(n+1)/Z_n) with the ties summed over the numbers of heads, and a second way from Legendre polynomials, at 60 exact points (five values of q, t = 1/100, 1/160, 1/300, n from about 200 to about 1,700): with F_2 = -qh/4 + v xi the remainder of Lemma 3 is at most 0.35 t^4, and with the old print "v X" the bound 25 t^4 fails at 59 of the 60 points; the coefficients of t, t^2 and t^3 of (12) as polynomials in q and a, by an exact series; on 36 lines p = q + d_(n,j) with j = 1, 2, 3 the polynomial f(k+1) - f(k) has exactly one zero with q > 0 and p + q < 1 (for n = 1 the zero is q = 0), it is positive to the left of the zero, and "the zero is left of q_j" agrees with "f(k+1) < f(k) at q_j" on every line (30 left, 6 right; q_j is handled exactly as x + y sqrt(j(j+1))); the line as printed has no zero at all on 16 lines with j = 1 and 2; f(k+1) >= f(k) at n = 15, 30, 47 and f(k+1) < f(k) at n = 16, 31, 48 for j = 2, 3, 4. *Compared with the source in both versions* (arXiv:1002.1763, the TeX source, and the journal PDF from amc-journal.eu): the Definition prints L_(n+j+1) in both; "after substituting p = L_(n+j-1)(q)", the proof of the theorem and the open problems after it have L_(n+j-1); the theorem is Theorem 9.13 in the journal and the thirteenth theorem of the arXiv source; the derivative formula is Lemma 8.8 and the eighth lemma, and it is (18) of PROOF.md; T is the triangle p > q, p + q < 1, so the source's rescaled domain is the half X < 1 of the new sentence.

**Points for the author; none touches a theorem.** (1) "Phi_0 is defined for all a": (12) divides by 1 + 2at, so it is defined where 1 + 2at is not 0; "for all a with |a| <= 1/2" is what the proof uses. (2) The note at the head of this Review section does not list the new sentence after Corollary B. (3) Two more places of the source support the reading L_(n+j-1) and could be named: its text on Figure 13 ("L_n and p_(n+1)", "L_(n+1) and p_(n+3)") and the first two sentences of the proof of Theorem 9.13, which are also the reason for "this condition is f(k + 1) < f(k) at q = q_j". **Not checked:** the parts of PROOF.md that did not change (not derived again); the remainder of Lemma 3 for all t (60 points are not a proof; the signed review derived it); check_lemmas.py and verify.py of the folder (unchanged, not run); the numbers 13 and 8 in the arXiv PDF as printed (they were counted in the TeX source, which numbers theorems and lemmas with two plain counters).

*How this review was run.* The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when the review was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself, worked alone and wrote the two paragraphs above; its programs are in `docs/review-d/` (`lose_little_best_tosses_*_fable_own.py`). The coordinating session did not run the program again and set `reviewed_commit` to 513c18a57530ad10c69ccd5483f7f9d35f508441.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on `claude-fable-5-2` (TOSS), who read the whole proof independently, opened the source in both versions and wrote eight programs. The reviewer derived every step again himself, wrote his own program, and checked the helper's findings that are repeated below. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 7189ece73de2d8b59ca8e76aa35b60e5eeaf23af, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** Theorems A, C and D and Corollary B follow as written. One displayed formula has a misprint (point 1), and the tie of n_0(j) to the source rests on reading a misprint of the source in the only way that fits its own proof (point 2). No constant is wrong; every one has room to spare.

Compared with the source (arXiv:1002.1763 and the journal version, the copies downloaded by the helper; read by the reviewer in the extracted text): questions 4 and 5 of section 11, the sentences of section 9.1 and Figure 12 quoted in point 3, the definition of q_{n,j}, "after substituting p = L_{n+j-1}(q)", and "let n_0(j) be the least integer n guaranteed by the theorem, i.e., q_{n,j} < q_{oo,j} for n >= n_0. It appears that n_0 < 3j^2, but we have no proved bound."

| Place in PROOF.md | By hand (reviewer) | By program (`lose_little_best_tosses_fable_own.py`) | Helper TOSS |
| --- | --- | --- | --- |
| (1), (2), (3), (5), Lemma 1 | derived again | part 1, exact, from the walk of the difference of heads: 70 pairs, n <= 39; one change of sign; N >= (1 - p)/p; the mirror pair | computed exact, 105 pairs |
| (4), (6) | derived again; Laplace's integral is quoted | (6) exact at n = 1, 2, 5, 9 | computed exact, n <= 9 |
| (7), (8), (9) | derived again | (8), (9) exact at 35 points | identities, n <= 7 |
| Lemma 2, step 1: (10), with g_1', g_2', g_3' and the six powers of nu | derived again, every coefficient | not by program | exact identities (sympy) |
| Lemma 2, step 2: 0.82, 0.999, 0.28 | derived again: 0.8125 + 0.0033 + 0.0002 + 0.0001; 1 - 0.00035; 5/190 + 5/20 | | computed |
| Lemma 2, step 3: the comparison, 1.141, 3.28 * 10^6, 38, 2 * 10^(-12) | derived again: delta' = r - (G + g) delta with r > 0 and G + g >= 0.999 nu; 0.82/0.719; 1.025 * 20^5; 40/1.05; e^(-27.3) | | derived again |
| Lemma 2, the statement | | part 2, exact, g from P_n and P_n' by their rules: 35 points, nu = 190.5 to 700.5, nu s from 60 on; largest quotient 0.42 against 6/5 | 55 exact points, 0.13 to 0.43 |
| Phi, (11), (12), (13) | derived again, term by term; 1.2/(0.99^4 (1 - t^2/4)^2) = 1.2493 <= 1.25 | through part 3 | exact identities |
| Lemma 3, the coefficients | the table was not multiplied out by hand | part 3: Phi from its definition (a rational number) against t F_1 + t^2 F_2 + t^3 F_3, 91 exact cases, largest remainder 0.38 t^4 against 25 t^4 | exact identities (series) |
| Lemma 3, the remainder: 0.683, 0.298, 2.904, 0.3444, the four parts, 1.43, 23.4 | derived again, every number | | derived again; grid with 40 digits |
| a_1, a_2, (14), (15) | derived again | part 3: the sign of Phi is that of -b whenever \|b\| >= 26 t^3 | computed exact |
| Theorem A | derived again: both intervals are longer than v, so each holds an n; Lemma 1 gives the rest; the ceilings | part 4: N from the walk at 12 pairs with d <= v/100 (N up to about 1,500) and their mirror pairs | 67 exact pairs, and 26 next to a jump of N |
| Corollary B, "one half is enough" | derived again: b and (1 - p)q are kept by the mirror | part 5, exact | derived again |
| Corollary B, step 1: 0.035, 0.26, 2.4, 2.7 | derived again: 0.0345; 0.25001; 0.761 + 0.127 + 1.2 + 0.27 = 2.36 | part 5: \|n^- - A_0\| <= 2.4 t/v from the sign of the quadratic, 10 exact pairs; off the bad set N = ceil(n^-) = ceil(A) = ceil(A_0) at 8 of them | 54 exact points |
| Corollary B, step 2 | derived again: the Y with d <= v/100 form an interval; dp/dY = -d^2; 21.8 <= 22; an interval of length at most 1.01 meets at most two periods, so the measure is at most 4r; 88.9 <= 90; 2 sqrt(90) <= 19; the sum is at most 38 sqrt(M + 1) | the numbers 22, 90, 19 | derived again |
| Corollary B, steps 3 and 4 | derived again: 133.4 <= 134; (269/2) log(270M); 39/256; 334; 167; N < Y + 1.34 | the numbers | derived again |
| Theorem C: (16), y increasing, (17), (18), both ends | (17) and the equation for p'' at the second end derived again; the expansion at q = 0 not by hand | part 7, exact (sympy), n = 1 to 7: the curve by the parameter z, points of it tested with the walk, (18), p' and p'' at both ends | exact, n <= 30 |
| Theorem D: v, a = a_0, (19), 8K - 1/2, 628, 10050, both bounds | derived again, every number: 627.55; 1/0.788 = 1.269; 2j^2 + 1599j + 1599.5; 2j^2 - 1255j - 1256.5 | part 8 (60 digits, evidence only): the last n with f(k + 1) >= f(k) is 2j^2 + 54, 154, 379 for j = 20, 60, 150 | intervals, j <= 1000, and j = 3000 at both ends of the band |
| Small j: n = 15, 30, 47 | | part 6, exact in a + b sqrt(j(j + 1)), from the walk: f(k + 1) > f(k) at n = 15, 30, 47 and f(k + 1) < f(k) at n = 16, 31, 48 | exact, j <= 5 |

`verify.py` was read. It accepts result.json and refused all 25 changed records of the reviewer with exit code 1: a value changed in each of the four lists (7), limits of two n exchanged, a limit off by a thousandth, q < 0, p > 1, n = 13, j = 9, a range that ends before `last`, four floats, a number as text, `true`, q and p exchanged, three cut or incomplete files, a fraction with one entry. The helper's 24 were refused too.

1. **Misprint, PROOF.md, Lemma 3, second displayed line.** "F_2 = -qh/4 + vX" must read F_2 = -qh/4 + v xi, with xi = a - a_0 as in the line above; X is p + q everywhere else. The proof's own line for t^2, (14), (19) and `check_lemmas.py` use v xi. With p + q in its place the bound of Lemma 3 fails in 80 of the 91 exact cases of part 3. (Found by the helper; confirmed by the reviewer's program.) No theorem is affected.
2. **The number n_0(j) and the source.** The source's Definition prints "the intersection point of L_{n+j+1} and p_{n+2j-1}" (both versions). PROOF.md takes L_{n+j-1}, that is p = q + 1/(2(n + j) - 1), without saying that it corrects the print. It is the right reading: the source's own formula is "after substituting p = L_{n+j-1}(q)". PROOF.md or STATEMENT.md should say so in one sentence, because "the guess n_0(j) < 3j^2 fails for j = 2, 3, 4" depends on it. (Helper; the two places were read by the reviewer.)
3. **The reading of question 5.** The proof takes (X, Y) uniform on the part N <= M of the rescaled domain. The source supports this reading in two sentences that STATEMENT.md does not quote: "For the region defined by N <= 5000 we found that N = N^- in > 99% of the region while N and H agree 96% of the time. Thus we can conjecture that the probability of either equation holding is asymptotically 1", and, at Figure 12, "The proportion of the space in which H is correct is 76%, but it appears to converge to 100% as N -> oo". The reading "N = M exactly" is not treated, as PROOF.md says, and does not follow from Corollary B. Steps 2 to 4 bound the half X < 1 by itself, so the statement holds for the image of the source's triangle p + q < 1 alone as well; the proof could say so. (Helper; the two sentences were read by the reviewer.)
4. **Wording.** "Theorem 9.13" and "Lemma 8.8" are the numbers of the journal version; in arXiv:1002.1763, which PROOF.md also names, they are Theorem 13 and Lemma 8. Lemma 3 and (15) are stated "for \|a\| <= 1/2", but Phi is defined only for a of the form v(n + 1/2 - 1/(2d)) with a whole n >= 1; the proof uses them only so. (Helper.)
5. **What rests on the written argument alone.** Lemma 2 for all nu >= 190 and Lemma 3 for all t <= 1/100 (programs test points); the areas in steps 2 to 4 of Corollary B, which the reviewer and the helper both derived by hand and no program checks exactly; Theorem D for j >= 3000, where the reviewer's program reaches only j = 150, in floating point. Laplace's integral and the rule (u^2 - 1) P_n' = (n + 1)(P_(n+1) - u P_n) are classical and were not looked up.
6. **Not opened:** Szegő's book and every other paper that STATEMENT.md names. The helper's remark that a complete but shorter record is accepted by `verify.py`, with CLAIM lines for the smaller ranges, was not checked again by the reviewer.

Programs: `docs/review-d/lose_little_best_tosses_fable_own.py` (reviewer; 14,788 checks, exit code 0, about 8 minutes; it imports nothing from `problems/`; parts 1 to 7 are exact, part 8 uses 60 digits and is evidence only). The helper's programs are not in the repository.

**The folder could not be claimed:** `conjecture-lab claim` refuses it while the branch `fm/a-literature-notes` changes its STATEMENT.md without a claim. The review touches RESULT.md, claims.toml and `status.toml` only.

## Dead ends

- Comparing the logarithmic derivative with an upper and a lower solution of the Riccati equation: it works, but the constants are then in the tens of thousands or not explicit. The linear equation for the difference gives small ones.
