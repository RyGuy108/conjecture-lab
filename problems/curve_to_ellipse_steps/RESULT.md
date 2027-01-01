# Result: turning a closed curve into an ellipse by the steps 1 + D^2/(2 pi k)^2

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorem 1): a C^infinity closed curve with a straight piece that is run through with constant velocity keeps this piece in every step, so the sequence does not converge, in no order of the steps and in no usual sense. So Schuster's conjecture of 1998 is false for smooth curves.
- **Same standing** (Theorem 2): in the natural order z_m converges, as distributions, exactly if |a_l| <= C |l|^N (1 + sqrt 2)^(-2|l|) for some C, N. So the conjecture is also false for real-analytic curves, and the number e^2 in his Satz 2 may be replaced by (1 + sqrt 2)^2 = 5.828... and by nothing smaller.
- **Same standing** (Theorem 3): an ellipse in its arc-length parameter diverges if the ratio of its axes is below b* = 0.96862..., and converges otherwise.
- **Same standing** (Theorem 4, Corollary 5): the order matters. One fixed order of the steps k = 2, 3, 4, ... works for all real-analytic closed curves. For the classes C(omega), some order works exactly if the class is quasi-analytic.
- **By program, in CI:** for the curve with a_l = 5^(-|l|), an order of 155 steps that keeps all coefficients with |l| >= 2 small, for every l, while the natural order makes one of them larger than 10^10.

Every claim is at novelty level `none`: Google Scholar and MathSciNet were not searched, and a citing book and two works of Carleman were not read, and a three-page note of 1996 with the same title was seen only through a page reader (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2027-01-01.

| What | Command | Time |
| --- | --- | --- |
| The recorded order, with whole numbers | `uv run python problems/curve_to_ellipse_steps/verify.py` | under 1 s |
| The lemmas and formulas of the proof on examples | `uv run python problems/curve_to_ellipse_steps/check_lemmas.py` | 7 s |
| Twelve wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 5 good, 29 bad | `uv run conjecture-lab check` | |

(3), (4) and the identity behind (5) are checked with exact arithmetic for l <= 90. The other checks use floating-point numbers and are evidence only. PROOF.md, section 6, lists what no program reaches. Every step was derived twice, with separate programs, on the same model family.

## Review

### Review by account D, 2027-01-01 (correctness of PROOF.md and of the recorded order; novelty not judged)

- **Reviewer's model:** claude-fable-5-2 (the proofs were written on Claude Opus). I did not write any part of this folder.
- **Commit read:** PROOF.md as of b40051b6e2ed2cbc8662f95b5575cd29dbca4e37. The checkout was at 43246c66. `git diff b40051b6 HEAD -- problems/curve_to_ellipse_steps` is empty, and PROOF.md has the same blob (d7960197) in both.
- **Verdict:** Theorem 1 HOLDS. Theorem 2 HOLDS. Theorem 3 HOLDS. Theorem 4 and Corollary 5 HOLD. The claim that verify.py prints HOLDS. I found no false step and no step that the theorems need and that is not proved. There are wording points, numbered below; none is a failure.

**Is the refuted statement the conjecture as its author wrote it?** Yes, in both readings that STATEMENT.md gives. I opened the source and read all twelve pages. The four quotations in STATEMENT.md agree with the pages word for word.

| Point | In the source | In the folder |
| --- | --- | --- |
| The curve | p. 63: any function z: R -> C of period 1. No condition that it is regular or simple. | The same. Theorem 1 (d) and Theorem 3 also give regular, simple, convex examples. |
| Smoothness | p. 65: "hinreichend glatt, d.h. hinreichend oft stetig differenzierbar". p. 63, as a standing assumption of section 1: a Taylor series at every point. | Reading 1 (C^infinity) is refuted by Theorem 1. Reading 2 (real-analytic) is refuted by Theorem 2 (b). |
| The step | (3) and (7): z_1 = z, z_m = P_m z_(m-1), P_k = 1 + D^2/(2 pi k)^2, so the order 2, 3, 4, ... | The same. Theorem 1 covers every order, so also this one. Theorem 2 is this order. |
| Convergence | p. 65: the sequence of functions converges. No mode is named. Satz 2 has uniform convergence on [0, 1]. | Divergence as distributions, so also no uniform and no L^p convergence. For pointwise convergence see point 1. |
| "Ellipse" | (10), (21): z_infinity = a_0 + (a_1 e_1 + a_(-1) e_(-1))/2. The author does not exclude a segment or a point. | The same function Ez, and degenerate cases are included. By (1) no other limit is possible. |
| Arc length | p. 72: steps 1 + (L D)^2/(2 pi k)^2, "sofern z(s) eine hinreichend glatte Kurve ist". Written as a statement, not as a conjecture. | The same steps with t = s/L. Refuted by Theorem 1 (a) and by Theorem 3. |

**Which part of the refutation is proved and which is computed.**
- Reading 1: proved, by Theorem 1 (a). The proof is a few lines and uses no program. I re-derived it by hand. There is nothing to compute.
- Reading 2: proved, by Theorem 2 (b) with (6). I re-derived it by hand. Computed, as an illustration only: for a_l = 5^(-|l|) I applied the operators P_2, ..., P_m to the closed form of the curve with exact fractions, without Fourier coefficients. |T_m z(0)| is 10^4.01 at m = 100, 10^12.31 at m = 193 and 10^12.95 at m = 200. For a_l = 6^(-|l|) the distance from the ellipse part at t = 0 falls to 10^-10.01 at m = 200 (1/6 < 1/rho < 1/5). A finite computation does not show divergence; the proof does.
- Theorem 3: proved. The number b* is computed: interval arithmetic gives 0.96862 < b* < 0.96863, using the proved monotonicity (8). The Fourier coefficients of ellipses in arc length are multi-precision evidence only.

**What I re-derived, place by place.**

| Place in the proof | By hand | By my program |
| --- | --- | --- |
| Section 0, (1), arc length | re-derived | operator side against Fourier side, exact, 7 orders at t = 0 and t = 1/2 |
| Theorem 1 (a), (b), (c) | re-derived | nothing to compute |
| Theorem 1 (d) and (2), with the curvature Im(conj(z') z'') | re-derived | none |
| Closed curves with straight pieces exist | re-derived | none |
| (3) | re-derived | exact, from the product, all 1 <= m < l <= 160 (12720 pairs) |
| (4) | re-derived | exact, same pairs, comparison in Z[sqrt 2] |
| (5) | re-derived; Laplace's integral taken as a textbook fact | sum of t_m = P_l(3) by the three-term recurrence, and the inequality (5), exact, l <= 300 |
| (6) | re-derived | max_m c(l,m) l^5/rho^l >= 23.5 for 12 <= l <= 160 |
| Theorem 2 (a), (c), (b) "if" | re-derived | a_l = 6^(-|l|), exact, see above |
| Theorem 2 (b) "only if" | re-derived; uniform boundedness principle for C^infinity of the circle taken as a textbook fact | a_l = 5^(-|l|), exact, see above |
| Remark on Satz 2 | re-derived; Satz 2 read in the source | 5 < rho < 6, exact |
| (7) h = K - E | re-derived | quadrature of the definitions, 5 values of b |
| (8) | re-derived from the two derivative formulas; these and Legendre's relation taken as textbook facts | numerical derivative and Legendre's relation, 5 values of b |
| b* exists and is unique | re-derived | interval arithmetic, see above |
| Theorem 3, b < b* | re-derived | z'(-iy); coefficients for b = 0.5, 0.9, 0.95: decay rate equals 2 pi h/L to 3 digits, largest coefficient of T_m z grows (for b = 0.5: 10^8, 10^39, 10^88 at m = 10, 30, 90) |
| Theorem 3, (9): zeros of w, G, S one-to-one on Q, boundary values on both sides, S(pi - conj phi) = L/2 - conj S(phi), the two ends, S(Q) contains R_0, extension over Re s = 0 and Re s = L/2, one bound for all heights | re-derived, each step | boundary value of sqrt(w) beyond the branch point; b = 0.985: coefficients of T_m z fall |
| Theorem 4, (a) => (b) | re-derived | none |
| (b) => (c), the function g | re-derived | bound for ghat, omega = sqrt t, 11 values of y (evidence) |
| (10), two integrations by parts | re-derived | none |
| (11), (12), both series and the sums 2 - 2 log 2 and 2 log 2 | re-derived | quadrature at 7 points; (12) at 3999 points |
| (13), with 1/16, 1/8, 1/4 | re-derived | I(l) from its definition by quadrature, omega = c t for c = 1, 4, 16, and t/(2 + log t) through the form with nu. Largest I(l)/omega(l) found: 0.307 and 0.317. The bound is 0.5. |
| (14), with |u| <= 2 and the unit interval around l | re-derived | 126 densities (6 chosen, 120 random, not monotone), S exact, every l outside S up to three times the support. Largest (log c - I)/log l found: 1.05. The proof allows 17. |
| (16) | re-derived | exhaustive and exact: 2187 pairs S in S' in {2..8}, l <= 26, every stage |
| Step 4 | re-derived | the recorded order, exact, with my own bound for large l |
| Corollary 5, phi' and phi'' | re-derived | numerical derivatives |
| Remarks 2 and 4 | re-derived | 2 e^8 - 2 > 2000 log 10 |

My program made 56527 checks and noticed its 62 wrong variants (for example: the step with the other sign, (3) without l - m, (4) with 5.5 for rho, (16) in increasing order, (13) with 1/4 for 1/16, (14) without the power of l, the natural order in place of the recorded one).

**What I only read.** verify.py (its argument for large l I re-derived by hand). search.py. check_lemmas.py: I ran it and read only its head. claims.toml and RESULT.md.

**What I did not check.** Novelty and prior art. The sentence in STATEMENT.md on the zbMATH review by D. Lesley. The note of 1996, the polygon paper, Trott's book, Carleman. `make check`, `conjecture-lab check` and pytest were not run. Textbook facts used as such: Banach-Steinhaus, Laplace's integral for Legendre polynomials, Legendre's relation, the derivatives of K and E, the integral of (1 - b^2 sin^2)^(-3/2), and that a closed regular curve with positive curvature whose tangent turns once is simple and convex.

**Sources opened.** W. Schuster, Elem. Math. 53 (1998) 61-72, from https://ems.press/content/serial-article-files/45070, 2027-01-01, all twelve pages. No other source.

**Wrong records tried on verify.py.** 41 wrong records of my own, all refused: steps 2 and 3 exchanged; the last mark at 10^-12; each of the first three marks one step early; base 4; base 6 with the natural claim unchanged and with exponent 1; natural exponent 11; m = l, m > l, m = 1; a false natural claim [100, 50, 5]; the steps in increasing order; the natural order as the order; step 8 moved to the end; steps 1, 0, -23, true, 23.0, 1001; base 5.0, "5", 101, NaN; Infinity and 1000 as an exponent; an exponent 0; a mark with three entries; a mark after the end; equal exponents; natural with two and with four entries and with 1e1; nested lists; the record inside a list; an extra key; two records in one file; the key "base" twice. Four true records of my own were accepted, among them the last step 23 replaced by 274 and the one step [2] with the mark 10^-2, where the coefficient at 3 is exactly 10^-2. My own code agrees with verify.py on every one of these records.

**Errors, gaps and wording points.**
1. Wording. Section 0 calls convergence as distributions "the weakest usual meaning", and RESULT.md says "in no usual sense". Pointwise convergence is a usual meaning and does not imply convergence as distributions. The theorems as stated are right. The refutation also holds pointwise, by two short arguments of mine that PROOF.md does not contain. (i) On the straight piece I every T_S z equals u + v t, so the pointwise limit on I is u + v t; it is not Ez there, and it is no function a + b e_1 + c e_(-1). (ii) For a_l = r^|l| with r > 1/rho, at t = 0 all terms with l > m have the sign (-1)^(m-1), so |T_m z(0)| >= 2 c(l, m) r^l - 3 for each l > m. By (6) this is unbounded in m. This route needs no uniform boundedness principle. PROOF.md does not show that T_(S_j) z fails to converge pointwise to some other function, and the conjecture does not need that.
2. Scope. Theorem 1 (c) excludes only ellipses with two positive axes, as it says. Convergence of the sets to a segment is not excluded in general. The conjecture speaks of the sequence of functions, so this does not touch the refutation.
3. Wording. The example after Theorem 2, a_l = r^|l|, is a real function, so the curve is a segment run to and fro. That is a closed curve in the sense of p. 63. If a regular simple curve is wanted: add A e_1 with A large, as in Theorem 1 (d); only a_1 changes, so Theorem 2 (b) gives the same answer. I checked this by hand.
4. Reading. "Hinreichend glatt" alone could mean "in some class that is small enough", and then Satz 2 makes the statement true. The author's own gloss, "hinreichend oft stetig differenzierbar", excludes this. So "false" is right for the statement as the author glossed it, and STATEMENT.md is right to give the two readings. The box on p. 61, which says that the author shows the result for curves that are regular enough, is the editor's.
5. Remark. (14) and (13) have room: see the table. No change is needed.
6. Remark. RESULT.md gives 7 s and 2 s for check_lemmas.py. Here it took 4.4 s and 1.2 s.

**Commands, from the checkout, with `uv run --no-sync python`.**

| Command | Outcome | Time |
| --- | --- | --- |
| `problems/curve_to_ellipse_steps/verify.py` | exit 0, prints the claim of claims.toml | 0.2 s |
| the same on the 5 good and 29 bad controls | 5 accepted, 29 refused | under 10 s |
| the same on my 45 records | 41 refused, 4 accepted, as they should be | under 15 s |
| `problems/curve_to_ellipse_steps/check_lemmas.py` | exit 0, 7 sections ok | 4.4 s |
| `problems/curve_to_ellipse_steps/check_lemmas.py --self-test` | exit 0, 12 wrong variants noticed | 1.2 s |
| `problems/curve_to_ellipse_steps/search.py <my folder>/search_out.json` | the file equals result.json | under 2 s |
| `curve_to_ellipse_steps_fable_own.py` (mine) | exit 0: 56527 checks, 62 wrong variants noticed, 0 failures | 2 min 36 s |

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0), copied the reviewer's program to `docs/review-d/curve_to_ellipse_steps_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to b40051b6e2ed2cbc8662f95b5575cd29dbca4e37, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends and limits

- Theorem 1 says nothing about real-analytic curves, because such a curve with a straight piece is not closed. Theorem 2 is needed for them.
- The order of Theorem 4 is not a usable procedure: its first block already contains numbers with more than 2000 digits (PROOF.md, remark 2).
- Not settled: whether there is an order that works for all real-analytic curves and can be written down simply.
