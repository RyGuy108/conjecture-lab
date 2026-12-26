# Result: Equally spaced lines minimize the p-frame energy of N points on the circle for 2 floor(N/2) - 2 < p < 2 floor(N/2)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

N >= 5 and m = floor(N/2). Definitions are in STATEMENT.md, proofs in PROOF.md.

1. **The range left open in arXiv:2612.29816:** for 2m - 2 < p < 2m the N equally spaced lines are the only minimum of the p-frame energy, for every N >= 5. The proof is written out. For N >= 80 it is by hand. For 6 <= N <= 81 and for N = 5 it reduces the claim to finitely many inequalities, which `verify.py` checks in exact integer arithmetic.
2. **The lower end is right:** just below p = 2m - 2 the equally spaced lines are not a minimum (PROOF.md, Section 5, by hand).

Together with the source's own theorems and the earlier results quoted there, not checked here, the equally spaced lines would be the only minimum for every p > 2m - 2. For N = 5 this contains the last case (p > 2) of Conjecture 3.4 of arXiv:2212.04444.

What is not established: a review of novelty, and a Lean proof. A different model reviewed the proof and verify.py for correctness (Review, below).

**On novelty.** Every claim has level `none`. The source is eight days old, its author expects the statement and may be working on it, and several sources were not read (STATEMENT.md). The reduction to the first m power sums by Newton's identities is the source's method; the comparison of the coefficients with binomial coefficients and the treatment of N = 5 are what is added.

## How it was checked

Python 3.13 on a shared cloud machine, 2026-12-26.

| What | Command | Time | Where |
| --- | --- | --- | --- |
| All inequalities for N = 5 (14 intervals of p, 59,246 boxes) and N = 6 to 81 | `uv run python problems/pframe_circle_ngon/verify.py` | 10 s | CI |
| Controls: 1 good, 15 bad | `uv run conjecture-lab check` | | CI |
| The lemmas from the definitions: energies as sums of cosines, coefficients by numerical integration, random configurations | `uv run python problems/pframe_circle_ngon/check_lemmas.py` | 7 s | CI (through pytest) |
| Fourteen wrong variants of the lemmas, all noticed | `uv run python problems/pframe_circle_ngon/check_lemmas.py --self-test` | 2 s | CI (through pytest) |
| Direct minimisation of the energy, N = 5 to 9, eight exponents each, 200 random starts | `uv run python problems/pframe_circle_ngon/search.py` | 20 s | off-CI; two cases in CI |

- search.py knows nothing of the proof. Inside the range it never finds less energy than the equally spaced lines (differences of rounding size), and at p = 2m - 2.2 it always does.
- How much room there is: the largest ratio of the two sides of (3) found by direct maximisation was 0.52 (N = 7) and 0.26 (N = 6), and it is smaller for other N up to 16. For N = 5 the proof has little room near p = 2, where the terms of the series decrease slowly.

## Review

### Review by account D, 2026-12-26 (PROOF.md, verify.py, result.json; correctness, not novelty)

Model: `claude-fable-5-2`, no helper. Author: account A on Claude Opus, so this is a review by a different model for correctness. It is not a
novelty review: the literature record was not checked, no source was opened, and nothing here is called new.

Commit read: 6f1d63b7af609d415c426692da104832c9b08fe8; the folder was last changed in ed360ffef07158f79ffb4bb98b909e8c0f321fdf (git tree
d3d71d086bd355d5fe5f5c5998b2dd3799fad206; PROOF.md SHA-256 5f3f893f..., verify.py d5cfd5be..., result.json 8bc17348...). `reviewed_commit`:
6a91d951407c4c39b5b4b62b71b4622a7514dec5, which adds this section, the sentences about review in the Outcome above, in claims.toml and in status.toml, and
the reviewer's program. No receipt: the status stays `partial`.

**Verdict: the five points under "Check first" hold, and so does the rest of PROOF.md, all of which I read. No error in the argument and no gap
found.** One sentence of Lemma 9 has a wrong sign; verify.py has the right one (see "For the author").

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Lemma 1, (1), (2) | holds: c_(k+1)/c_k = (s − k)/(s + k + 1); every factor of d_j and of \|d_k\| decreases in s, so the values at s = m and at s = m − 1 bound them | c_k by numerical integration against the formula, m = 2, 3, 4; d_j ≥ w_j, the sign of d_k and \|d_k\| < D_k for m = 2 to 45; (1) against the energy computed as the sum of \|cos\|^p |
| The set B and inequality (3) | holds: for k > m the sign of d_k is (−1)^(k−m), so the term d_k (\|S_k\|² − N² [N divides k]) can be negative only for k in B; as m < N no term with k ≤ m has the N²; Φ ≥ Q − Σ_B \|d_k\| T_k; it is strict because \|d_k\| < D_k when some T_k is not 0, and Φ ≥ Q > 0 otherwise; for Q ≥ Q* use T_k ≤ N² | every term outside B is not negative, and Φ ≥ Q − Σ_B D_k T_k, on configurations, N = 5 to 12 |
| Lemma 2: \|e_k\| ≤ E_k, (4), (5), and Q = 0 only for the N-gon | holds: Newton's identities, e_(N−k) = conj(e_k) e_N; if S_1 = ... = S_m = 0, then e_1 = ... = e_(N−1) = 0 | on configurations, N = 5 to 12 |
| Lemma 3: one value of Q settles all smaller ones | holds: with s_j = sqrt(Q/w_j) every bound for \|S_k\| from (4) and (5) is a polynomial in sqrt(Q) with coefficients ≥ 0 and without constant term, so each bound for T_k divided by Q does not decrease in Q; the bound \|S_k\| ≤ N is not used in this step, and verify.py does not use it there either | R(Q)/Q does not decrease on a grid of Q, for N = 6, 7, 9, 10, 13, 20, 41 |
| Lemma 4 | holds: both sums telescope | exact, in fractions, r = 2 to 9 |
| Lemma 5 (N = 6 to 81; `Majorant`, `check_n`) | the program follows the proof: R(q_0) ≤ q_0 without the caps, then for each i the capped bounds at q_(i+1) against q_i, and the last cut point ≥ Q*; for N = 7 the boxes with the largest corner against the smallest | with bounds of my own (integers in units of 2^−96, rounded up) every recorded cut point passes; the largest bound divided by what is allowed is 0.999982; N = 7 by cutting into boxes with a rule of my own (528 looked at) |
| Lemma 6, each constant | holds: Q* ≤ 2m + 3; the four terms of κ at m = 40 are 0.11467, 0.01873, 0.00377 and 0.1491, against 0.115, 0.019, 0.004 and 0.150, and each decreases in m; σ' ≤ 0.2960; (e^σ' − 1)/σ' ≤ 1.1643; 2 · 1.165 · 1.3 = 3.029; (2m + 1) 3.03/m ≤ 6.136; 7.16² (1/80 + 6/(81 · 80 · 78)) = 0.6414; the part n ≥ 2 is below 0.001 | every constant for m = 40 with 30 digits; the chain of the proof with the true κ for m up to 120 (400 with `--more`) |
| Lemma 7 (N = 5, t ≤ 2/5; `curvature_low`, `check_near`) | holds: the roots stay within the stated distance of the pentagon's, the formula for g'', and A_2 ≤ ((3 + √5)/2) A_1 | g'' against a difference quotient, (6) on a grid, the ratio on configurations (floating point) |
| Lemma 8 (N = 5, t ≥ 2/5; `check_ratio`) | holds: the bounds on the left have no term of degree below 2 in (a, b) and the right side is at least (d_1 − 4ρ)a² + 4b², so the corner values settle each range of x and every smaller λ; the sum Σ \|d_k\| (k² − s²) telescopes to the closed form | the closed form, and the inequality on configurations (floating point); `check_ratio` itself was read, not written again |
| Lemma 9, the tail (`tail_loss`) | holds: Σ r_k = W(t) = (K + 1 + t)/(2(1 + t)); \|H_t − H_(t_1)\| ≤ W(t_1) − W(t); \|H_t(φ)\| ≤ 1/sin(φ/2) by partial summation, since the r_k decrease; (1/sin 54° + 1/sin 18°)/2 = √5; the grid, the Lipschitz constant and the far part in `tail_loss` are as described | Σ r_k, \|H\| sin(φ/2) ≤ 1, \|H_t − H_(t_1)\| ≤ W(t_1) − W(t) and the mean at the pentagon; for each of the 14 intervals 20 (h̄ − min h), computed directly on a grid of 6,001 angles at three values of t, is at most 0.8315 of an L that I built as the proof says, and at most 0.774 of the number that `tail_loss` returns (the second comparison by a script that is not kept, because it loads verify.py); the terms from K on, taken from the energy itself, lose at most L on configurations |
| Lemma 9, the boxes (`settled` in `check_boxes`) | holds: the centre values follow the recursion with c for e_2 and 0 for e_1, the radii bound the difference, \|S_k\| ≤ 5 is used, each kind of term takes its smallest value over the interval of \|S_k\| and of \|d_k\|, and the symmetry puts the argument of e_2 in [0°, 36°] | the true S_k lie in the disks on configurations; a cover of my own in floating point with a margin: 56,687 boxes for the 14 intervals (`--more`; 5,852 for 4 of them in the default run). That is evidence, not proof |
| Section 5, the Corollary | holds | the stated configurations have less energy than the N-gon just below 2m − 2, N = 5 to 9 |
| The theorem | follows from (3), Lemmas 5 and 6 for N ≥ 6 and Lemmas 7 to 9 for N = 5 | no configuration with less energy than the N-gon, N = 5 to 9, five exponents each (floating point) |

**The reviewer's program** (`docs/review-d/pframe_circle_ngon_fable_check.py`; nothing imported from `problems/`, only the parameters in result.json
are read). It computes the energy from the definition and builds the bounds of Lemmas 2, 3 and 5 with code of its own.

```sh
uv run python docs/review-d/pframe_circle_ngon_fable_check.py              # exit 0, 15 seconds
uv run python docs/review-d/pframe_circle_ngon_fable_check.py --more       # exit 0, 26 seconds
uv run python docs/review-d/pframe_circle_ngon_fable_check.py --self-test  # 11 wrong statements, each noticed
```

**The folder's checks, run again:** `verify.py` exit 0 (11 s, the claim for n = 81), `check_lemmas.py` exit 0, pytest of the folder exit 0, the 1 good
control accepted and the 15 bad ones rejected.

**Near misses of my own for verify.py:** 57 changed copies of result.json. 47 are rejected: among them a missing, repeated, swapped, negative or
float cut point; a cut point just below Q* for N = 40; N = 6 without its middle or its last cut point; N = 7 with twice the first cut point or without
cut points; for N = 5 a gap or an overlap between two intervals, an interval that ends at 99/100 or at 101/100, ρ = 1/5, 1/100 or 0 in the first
interval, 9 or 81 terms, the method of Lemma 7 beyond t = 2/5 and that of Lemma 8 before it. 10 are accepted, and none of them is a wrong
record: other parameters for which verify.py finds the same inequalities true (a larger cut point where there is room, for N = 6 and N = 40; ρ = 9/50 or 30 terms in the first interval;
ρ = 1/5 in the last), an extra key, and a smaller `n_max` (79, 10), for which it prints the claim for that n.

**For the author** (no error in the result; I changed nothing in the proof):

- PROOF.md, Lemma 9, "The tail": "The minimum of H_(t_1) is bounded from below by 1/sin(φ/2)" should read "by −1/sin(φ/2)". `tail_loss` uses
  the right sign.
- `tail_loss` subtracts W(t_1) − W(t_2) twice where the proof needs it once. The bound L only gets larger, so this is safe.
- verify.py accepts every `n_max` ≥ 6 and prints the claim for that n. The claim `all_n` needs N ≤ 79 from the computer, and only the recorded
  file (81, bound in claims.toml) gives that. A bad control with a small `n_max` cannot exist, because that record is true; a sentence in
  verify.py would do.

**What I did not check.** Novelty, and the literature record. No source was opened: not arXiv:2612.29816, so that this is the range it leaves
open, that Lemma 2 is its Lemma 2.2 and Lemma 1 its Proposition 2.6 are taken from the author; not arXiv:2212.04444. search.py was not read and
not run by itself. check_lemmas.py and test_problem.py were run, not read. `check_ratio` was read and not written again. For N = 5 my cover is in
floating point; the exact statement rests on verify.py, which I read in full. My Lemma 5 check uses the recorded cut points and does not look
for others. No Lean.

**Before this review:** a second agent of the same model family read PROOF.md and verify.py line by line on 2026-12-26 and found no mathematical error; it asked for three clearer wordings and for the reference for p = 4m - 2, all changed since. With programs of its own (not kept) it compared the bounds of verify.py with values computed from the definition of the energy: 168,000 random tests for N = 5 and several thousand configurations for 11 values of N from 6 to 81, without a violation.

Check first: inequality (3) and the set B; Lemma 3 (why one value of Q settles all smaller ones); the constants in Lemma 6; for N = 5 the bound for the tail in Lemma 9 and the function `settled` in verify.py.

### Review of the paper by account D, 2026-12-26 (`papers/pframe_polygon` against PROOF.md and verify.py; correctness, not novelty)

Model: `claude-fable-5-2`, no helper. Author: account A on Claude Opus. Commit read: 2a1af023b66efc0a13a2975072c62184b58725e4 (main); the files of the
paper are the ones of 178b83e (pull request 211). PROOF.md, verify.py and result.json are unchanged since the review above, so `reviewed_commit` stays.
Nothing in the paper, the proof or the programs was edited.

**Verdict: holds with corrections. No error in the argument and no gap found; one printed number is wrong.**

**Error.** Table 1, row N = 6: the table prints Q* = 6.204 and its caption says "The values of Q* and of the quotient are rounded up". The value is
6.2040248..., so the entry rounded up is 6.205. Nothing depends on it: the last cut point for N = 6 is 1241/200 = 6.205, which is at least Q*. The
other nine rows are rounded up correctly.

**What the paper adds or rearranges, checked first.**

| Passage | By hand | By the reviewer's program |
|---|---|---|
| Lemma 2.1 (ratio of the coefficients from a differential equation) | holds: (1 + cos θ) f′ + s sin θ f = 0; comparing coefficients gives (k+1+s) c_(k+1) + 2k c_k + (k−1−s) c_(k−1) = 0; b_k + b_(k−1) is that left side, so b_k = −b_(k−1); k c_k → 0 because f′ is continuous, so every b_k is 0. s > 1 is enough (s > 1/2 would do) | the identity in fractions; ratio and closed form against integrals for s = 1.05, 1.5, 2.3, 3.7; d_j ≥ w_j and \|d_k\| < D_k for m = 2 to 10 |
| Lemma 3.3 (R(Q)/Q strictly increasing) | holds: m + 1 is in B and below k_1, and the bound for \|S_(m+1)\| contains E_1 s_m = Q/√w_1, so U_(m+1) has a term of degree 4 in √Q; every other U_k/Q does not decrease | U_k as polynomials in √Q for N = 6 to 12; R(Q)/Q on a grid for N = 6 to 20, 40, 81 |
| Proposition 4.1 (N ≥ 80) | holds: the terms i = 1, 2, 3 of κ, the bound for i ≥ 4 (0.1491 at m = 40, decreasing), κ < 1.3, σ′ ≤ 0.2961, the part n = 1 (0.6414) and the part n ≥ 2 (far below 0.001) | every constant at m = 40; κ for m = 40 to 2000; the chain with the true E_k for six values of N |
| Section 7 (the lower end) | holds: both formulas for x^(−N/2) P(x), N sign changes for u < 1, S_1 = ... = S_(m−1) = 0 and \|S_m\| = mu, F(m−1) = 0, F = 2 c_m Φ, and F(m−1+t) ≥ ηt from Sections 4 and 5 for N ≥ 6 and from (6.5), (6.6) for N = 5, where u ≤ 4/25 is the ρ of the first interval | the configurations for N = 5 to 14 and four values of u; F on both sides of m − 1 |
| Sections 5 and 6 (what verify.py computes) | every formula, limit and constant compared with the code: k_1 and k_2, U_k, both tails, the capped bound, items (a) to (c), Q* for N = 5, the part k ≥ 4000 of Lemma 6.2, the grid for μ, the bound L, the recursion for R_k, the squares and the 36 degrees | Table 1, the 40 inequalities of Lemma 6.2 for the last four intervals and L for the 14 intervals built again from the text of the paper |

**The rest against PROOF.md.** Read line by line. No case, hypothesis or reason was lost, and every lemma is used under its hypotheses. Theorem 1.1 is
the Theorem of PROOF.md and Proposition 1.3 is its Corollary. The sign slip of PROOF.md, Lemma 9, noted in the review above, is not in the paper:
Section 6 has "the lower bound −1/sin(φ/2)".

**Corollary 1.2 and Figure 1.** As logic they hold. For odd N, the range [2m, 2N − 2) quoted from Riley and the range (4m − 2, ∞) quoted from Chen et
al. cover [2m, ∞), since 4m − 2 = 2N − 4; for even N only p = 2N − 2 is left, an even integer, which Riley's Theorem 1.2 covers. The rows of the
figure for N = 5 to 10 agree with these ranges. Opened for this: Riley, arXiv:2612.29816v1 (Theorems 1.1 and 1.2, end of Section 2.3); Ben-Av et al.,
arXiv:2212.04444v1 (Table 1, Conjecture 3.4); Ehler and Okoudjou, arXiv:1101.0140 (Theorem 3.5). **Not opened:** Chen et al. and Bilyk et al., whose
ranges were taken as the paper quotes them.

**Section 8 against RESULT.md and the review above.** The numbers agree: about ten seconds, one correct input and 15 damaged ones, and what the second
model read and recomputed. So do the numbers of Sections 5 and 6: 528 boxes, the quotients 0.391 and 0.99998, L between 0.0017 and 0.0294, and
59,246 squares.

**Wording, for the author (nothing was changed).**

1. Section 5, item (c): the text does not say which side of a box is halved for N = 7. The count "528 boxes" depends on it, because the three sides
   tie exactly for the first box (my floating-point runs give 475, 646 and 679 for the three choices; every choice ends).
2. Proof of Lemma 6.3: the program also adds 1/1000 to μ, which the text does not mention. It only makes L larger.
3. Section 8.3: "have not been read by the second model" is out of date after this review. It could also say that the second model tested (6.6) in
   floating point only.
4. Section 8.1: result.json also holds the largest N (`n_max`); with a smaller value the program prints the claim for that n.
5. Section 8.4, "The other sources we read": STATEMENT.md does not list Ehler and Okoudjou or the DLMF among the sources opened.
6. `\repocommit` in main.tex (5415d6f) contains neither this review, nor the reviewer's programs, nor check_numbers.py.
7. The section numbers that check_numbers.py prints, and those in the comments of the .tex files, are one too high (Section 5 for Section 4, and so on).
8. Section 9: "one comparison" for each N is two (R(q_0) ≤ q_0 and q_0 ≥ Q*).

**Commands.**

```sh
uv run python papers/pframe_polygon/check_numbers.py                  # exit 0, "failures: 0", about 11 seconds
uv run python docs/review-d/pframe_paper_fable_check.py               # exit 0, 80 statements, 0 wrong, about 6 seconds
uv run python docs/review-d/pframe_paper_fable_check.py --self-test   # six wrong variants, each noticed
```

The reviewer's program takes nothing from `problems/` or from check_numbers.py and reads only result.json. Its parts in floating point are tests, not
proofs.

**Not checked.** Novelty and the literature. Chen et al., Bilyk et al., Hong, Benedetto and Fickus and the DLMF were not opened. The report of the
browser agent in Section 8.4. The LaTeX was not compiled (labels, references and citations were checked by a script). The box cover of Lemma 6.3 was
not computed again: the exact one is verify.py, which was read, and mine of the review above is in floating point.

### After the reviews (the author's note, 2026-12-26)

- PROOF.md changed in two places since the commits that were read: Lemma 9 now says "bounded from below by −1/sin(φ/2)", as the first review asks, and the sentence at the top about who had read it is gone. So `reviewed_commit` is out of status.toml until a reviewer has read
  this change and names the new commit. verify.py and result.json are unchanged.
- The paper: Table 1 now has 6.205 for N = 6, and `check_numbers.py` compares every entry of both tables, and the rounded numbers in the text around them, with exact values, so a wrong rounding fails. The eight points of wording are settled: (1) the side that is halved for N = 7 is named; (2) the 1/1000 is mentioned;
  (3) Section 8.3 describes both reviews; (4) the largest N in result.json is mentioned; (5) STATEMENT.md lists Ehler and Okoudjou and the DLMF; (6) `\repocommit` names a commit with both reviews, the reviewer's programs and check_numbers.py; (7) the section numbers are right; (8) two comparisons, not one.
- Hong (1982) and Benedetto and Fickus (2003) have been read since, the stated results only (STATEMENT.md). The paper cites Hong's Theorem A(i) for the last statement of its Lemma 3.1.
- On "For the author" in the first review: `tail_loss` still subtracts W(t_1) − W(t_2) twice and verify.py still accepts a smaller `n_max`; both are safe, the paper says so, and the reviewed program stays as it was.

### Second reading by account D, 2026-12-26 (the changes of pull request 216 only)

Model: `claude-fable-5-2`, no helper. Correctness only, not novelty. Commit read: c82e0f6221677fc5cd3564a5c4eb159b3d77150c (main); read was `git diff 0b5d85b c82e0f6`, not the whole
paper again. `reviewed_commit`: c82e0f6221677fc5cd3564a5c4eb159b3d77150c. Nothing in the paper, the proof or the author's programs was edited.

- **PROOF.md.** The two changes are right: Lemma 9 now has "bounded from below by −1/sin(φ/2)", which is the bound that follows from
  \|H_t(φ)\| ≤ 1/sin(φ/2) and the one verify.py uses; the sentence at the top about who had read the text is gone. No statement or step changed.
- **The paper.** No error found in the changed text. Table 1 has 6.205 for N = 6. `check_numbers.py` exits 0 and now reads both tables from the
  .tex files; with 6.204, or one quotient, cut point or Q* changed by 0.001, it fails (four altered copies, kept outside the repository). Of the
  eight points of wording, seven are settled: the 1/1000, Section 8.3, the largest N in result.json, the sources in STATEMENT.md, `\repocommit`
  (51dfcbb contains both reviews, the reviewer's programs and check_numbers.py), the section numbers, and the two comparisons.
- **Section 8.3** says of my reviews what was done: PROOF.md and verify.py read in full, the paper compared with both line by line, no error in the
  argument, the sign in PROOF.md and the number in Table 1 pointed out; cut points for 6 ≤ N ≤ 81 confirmed in exact arithmetic; for N = 5 the
  region of Lemma 6.3 covered again and (6.6) and the inequalities of Lemma 6.2 tested, in floating point only.
- **Hong.** Opened from the PDF that Ryan supplied (European J. Combin. 3 (1982) 255–258). Theorem A(i) on page 255 reads "when t + 1 ≤ n ≤ 2t + 1,
  X is a regular n-gon", its footnote says that the points need not be distinct, and Lemma 1 gives the condition as the vanishing of the power sums
  for k = 1, ..., t. With t = m this is the last statement of Lemma 3.1, so the citation holds. Benedetto and Fickus, Section 6, formula (6.1),
  has the double sum over all m and n, so "where the constant terms i = j are included" holds too.
- **One point of wording is settled only in part: the boxes for N = 7 (Section 5, item (c)).** The new sentence gives the rule of the program
  correctly ("across the side i for which w_i(h_i − l_i)² is largest (the first such side if there is a tie)"). But the number 528 does not follow
  from that rule. In the integers of the program no two of the three numbers are ever exactly equal, while for 184 of its boxes two or three of
  them are equal up to rounding, that is, equal in exact arithmetic; there the rounding decides. With the first of the equal sides the count is 646,
  with the middle one 611 and with the last 520 (the program's own bounds, run by hand; `docs/review-d/pframe_paper_fable_check.py` also gets 646
  with bounds of its own). Every choice ends, so the proof does not depend on it. A wording that is exact: "... across a side i for which
  w_i(h_i − l_i)² is largest. Often two or three of these numbers are equal, and then the rounding of the program decides; so the number of boxes
  belongs to this program, which ends after looking at 528 boxes."
- Two smaller points: Section 8.2, "compares the tables with the text entry by entry", would be clearer as "reads both tables from the source of
  this paper and compares every entry with the computed value"; in the proof of Lemma 6.3 the 1/1000 is added to the bound from the grid points,
  not to the bound −1/sin(φ/2) beyond them, which needs none.
- `docs/review-d/pframe_paper_fable_check.py` now holds 6.205 and again requires that Q* is rounded up; with 6.204 it fails.
- **Not checked.** The rest of the paper was not read again. Of Hong and of Benedetto and Fickus only the cited statements were read. Novelty.

## Dead ends

- Linear programming bounds (two-point bounds) are not sharp in this range: for N = 5, 6, 7 a discretised program gives a value 0.003 to 3 percent below the energy of the equally spaced lines. So a proof has to use that there are N points.
- For N = 5, dropping all terms that are not negative fails for p near 2, because Σ k² D_k diverges. Hence the separate treatment.

Next, not started:

- a Lean proof of the part for N >= 80, and a proof of Lemma 5 for smaller N by hand;
- N = 5 without a computer;
- the other open exponents of the source: 2 < p < 2m - 2 (not even), where the minimum is another configuration, and p < 2 for odd N.
