# Result: Markov inequalities for general norms on polynomials

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorem 1; Review below): for every unbounded nondecreasing w >= 1 there is a weighted coefficient norm q with ||P'|| <= n w(n) ||P|| and Chebyshev constant 1 that does not have V. Markov's property. So Problems 5.1 and 5.2 of the 2017 list have the answer no, not every norm is in the class KL, both questions of Remark 6.12 of arXiv:1808.01604 have the answer no, and Conjecture 1 of the 2024 paper fails in one variable. The condition on w cannot be weakened: for bounded w V. Markov's property follows.
- **Same standing** (Theorem 2): the norm about which the 2017 list asks does not have V. Markov's property, for every m > 1. For any compact set in place of D u {2}, it has the property exactly if the set has the Hoelder continuity property.
- **Same standing** (Theorem 3): Problem 5.3 has the answer no, by a norm for which no compactly supported measure works, and by the maximum norm on a star with three rays for measures on the star. The Chebyshev polynomial of degree 0 is counted (PROOF.md, Remark 5).
- **Same standing** (Theorem 4): Conjectures 1 and 2 of the 2024 paper fail for explicit compact sets in C^2.
- **By program, in CI:** the weights of Theorem 1 for w(n) = 1 + floor(log_4 n) up to degree 512, with whole numbers.

Every claim is at novelty level `none`: two papers of the authors of the questions and three databases were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine shared with other work, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The two inequalities for the recorded weights | `uv run python problems/markov_norm_properties/verify.py` | under 1 s |
| The statements of the four theorems on small cases, from the definitions | `uv run python problems/markov_norm_properties/check_lemmas.py` | 11 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 4 s |
| Controls: 3 good, 20 bad | `uv run conjecture-lab check` | |

Theorem 1 is checked with exact arithmetic. The checks for Theorems 2 to 4 use floating point numbers and are evidence only. Before the folder was made, other programs had compared the same statements numerically, among them a linear program for the least norms in Theorem 4. The proof was written by account A and read line by line once more, on the same model, when it was moved here.

## Changes against the first draft

- The first draft did not say that Theorem 3 (a) needs the Chebyshev polynomial of degree 0. Without it the point mass at 0 is a solution, and Remark 5 now says so.
- The value t = 1/sqrt(2) for the ball and the threshold m = 1 (Remark 3) were added.

## Review

**PROOF.md changed after the review below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** Theorem 2 (d) says why E is infinite before Proposition 2.1 of the 2024 paper is used, and Remark 5 that part (b) uses T_0 as well. No theorem changed.

**Review of this change by account D, 2027-01-01** (model `claude-fable-5-2`; no helper; correctness only, novelty not judged). Read: the change to the proof file on the branch `fm/a-proof-wording-5`, commit 459ee252124ebbcbb79b4f3a348747ddc902cb7b, which is the `reviewed_commit`; the rest of the file is as it was read before. **The change holds.** Derived again: for a finite E the polynomial P = c prod (z - e) has ||P||_E = 0 <= 1 for every c, and for zeta != 0 the set E + zeta is not inside E (look at a point of E that is farthest in the direction of zeta), so ||P(. + zeta)||_E > 0 and grows with |c| without bound; hence phi(E, r) is infinite for every r > 0, a bound log phi(E, r) <= A r^alpha forces E to be infinite, and then the maximum on E is a norm on the polynomials, as Proposition 2.1 of the 2024 paper asks. In Remark 5 the new sentence is right: the integral of T_(3l) against nu is the inner product of T_(3l) with T_0 = 1. Not checked again: Proposition 2.1 itself, which was read in the earlier review.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`. The author is account A on another model. A helper on `claude-fable-5-2` was started for this folder and ended with a connection error before it wrote a report, so nothing of it is used as a finding; the three papers that it had downloaded were read by the reviewer in the pages named below. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 5f9c0f27ce535e3badcd46cfecbe902d61c85a17, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** Section 0, Theorems 1 to 4 and the remarks were derived again by hand, each step before its printed reason was read, and then tested by a program of the reviewer. No error was found. There is one small gap in Theorem 2 that does not affect its statement (point 2), one sentence of Remark 5 that can be misread (point 3), and two observations on the 2024 paper that the record does not mention (point 4).

Compared with the sources, all three opened by the reviewer: Dolomites Res. Notes Approx. 10 (2017), pp. 164-165 (the definitions, Definition 2.7, the HCP property for q, Problems 5.1 to 5.3); arXiv:1808.01604v1, pp. 20-23 (Definitions 6.1 and 6.5 of (KL), Theorem 6.7, Remarks 6.9 and 6.12, Corollary 6.10) and Propositions 4.4, 4.5 and Theorem 4.6; Dolomites Res. Notes Approx. 17 (2024), pp. 115-119 (M_j, t, t*, C_inf, formula (4), Propositions 2.1 and 2.4, Conjectures 1 and 2). Section 0 repeats the definitions faithfully: V. Markov's property with M and s, A. Markov's with the degree of P, phi with degree at most n in 2017 and exact degree in 2024 (the proof's argument that the two agree is right), and M_q(n, k), which the source restricts to k <= deg P <= n and which has the same value.

| Statement | By hand | By program (`markov_norm_properties_fable_own.py`; part 1, the first half of part 2 and part 3 in whole numbers and fractions, the rest in floating point or with 30 to 40 digits of mpmath, which is evidence only) |
| --- | --- | --- |
| Theorem 1 (a) to (f), the weights b_k, "What this answers", Remarks 1 and 2 | derived again; (e) uses M_n(q, n) = n! only for n = 2 N_j, where b_n = 1, as written | part 1: (a) to (f) from the definition of the weights for four functions w up to degree 512; part 2: Remark 1 for a bounded w |
| q is not in KL | derived again from Definition 6.1/6.5; Theorem 6.7 of arXiv:1808.01604v1 gives a second way | part 2: the left side of (KL) divided by the right side with C = 1, for j = 1 to 5: 2.10, 3.77, 5.59, 7.44, 9.29 for w = 1 + floor(log_4 n), and 3.33 to 994.08 for w = n |
| Theorem 2 (a) to (d), the exact condition on E, the set D u {2} | derived again; the power P^s is needed, the polynomial alone does not show it | part 5: (a) for m = 1.5, 2, 3; (b) q(P^s)^(1/s) for s = 1, 5, 10, 20, 40 decreases towards the maximum on E (12.667, 7.6169, 6.2077, 5.2174, 4.5352 against 3, and 9.5 to 6.2723 against 5; whole-number coefficients, 40 digits); the inequalities of (d) |
| Theorem 3 (a), (b), Remark 5 | derived again; see point 3 | part 3: the coefficient of T_n, the moments, 7/10, 64827/2560000 and 69120/2560000 as fractions; part 4: a* = 0.704067063291, least maximum 0.295932936709 |
| Theorem 4, the two sets in C^2 | derived again from the printed definitions: C_inf(E) = 1/2, t*(E) = 1, t(E) >= exp(-2G/pi) = 0.55815; C_inf(B) = t(B) = 1/sqrt(2), t*(B) = 1 | part 6: 2G/pi = 0.5831218081 and the two integrals with 30 digits; the least values found for degrees 1 to 6 (1.0000, 0.7071, 0.6937, 0.6751, 0.6655, 0.6636) stay above exp(-2G/pi) |
| Section 0, the two forms of phi | derived again | part 7 |
| Remark 4 (arXiv:2611.33131v1) | only read; nothing uses it | not tested |

`verify.py` was read line by line. It proves what it prints: every weight is at least 1, the step inequality k b_(k-1) <= k (1 + floor(log_4 k)) b_k gives A. Markov's inequality because the factor does not decrease, and for n = 2 * 4^j it computes the derivative of order n/2 of z^n exactly. It accepts result.json and refused 16 wrong records of the reviewer: one weight lowered, the middle weight of degree 256 lowered by one factor, b_512 = 2, all weights 1, a base 0, a base 101, a negative exponent, a float, a string, 512 and 514 weights, two neighbouring weights exchanged, a truncated file, NaN, weights written as numbers, and the weights of the first levels followed by ones. `check_lemmas.py` and its `--self-test`, and the tests of the folder, pass.

1. **Theorem 1 and the source.** Remark 6.9 of arXiv:1808.01604v1 says literally "norm in C^N", and STATEMENT.md quotes it so; the reading as a norm on the polynomials of N variables is supported by Corollary 6.10 there. The weaker condition of Remark 6.12 is repeated rightly.
2. **A small gap in Theorem 2.** The proof uses Proposition 2.1 of the 2024 paper, which is stated for a norm, while Theorem 2 allows every nonempty compact set E; for a finite E the maximum on E is only a seminorm. This does no harm: a bound log phi(E, r) <= A r^alpha on (0, 1] forces E to be infinite, since for a finite E the number phi(E, r) is infinite for every r > 0. The proof does not say it, and one sentence would close it.
3. **Theorem 3 and the polynomial of degree 0.** Part (a) is right with T_0 counted; without T_0 the point mass at 0 works, as Remark 5 says. Part (b) uses T_0 too: the step "the integral of T_(3l) against nu is 0" is the orthogonality to T_0 = 1. So the sentence of Remark 5, "In (a) the convention on degree 0 matters", must not be read as saying that (b) is free of it. The source (p. 165) defines the Chebyshev polynomials for every n without excluding n = 0, so the reading of the proof is the natural one, and the record already says that (b) excludes only measures on the star.
4. **Two observations on the 2024 paper, for the author; they are not errors of the proof.** Remark 2 of that paper (p. 119) states t(R) = t*(R) for spectral norms, which the ball B of Theorem 4 contradicts (t = 1/sqrt(2), t* = 1). The table on p. 119 gives C_inf = 1/(2 sqrt(2)) for the real disc, while the sentence before Conjecture 2 gives t* = 1/2 for it, so the table's own value already does not agree with the equality conjectured. RESULT.md mentions neither. The failure of Conjecture 1 for the coefficient norm rests on phi being infinite by the literal Definition 2.1, and the record says so.
5. **Not opened:** arXiv:2611.33131v1 (Remark 4); Baran, Kowalska, Milówka and Ozorka 2015 (Remark 2); Ann. Polon. Math. 2019; Baran and Sroka 2023; Baran and Kowalska 2022. Siciak's formula (4) and Propositions 2.1 and 2.4 were read in the 2024 paper and not proved again.

Programs of the reviewer: `docs/review-d/markov_norm_properties_fable_own.py` (53,476 checks, exit code 0, about 30 seconds; it imports nothing from `problems/`).

## Dead ends

- The direct proof for D u {2} with P = (z - 2)^i z^(n - i) and i near n/log n works, but gives less than Theorem 2; check_lemmas.py uses these polynomials.
- Not settled: whether Problem 5.3 has the answer no for the three-ray star if the measure may live on another compact set.
