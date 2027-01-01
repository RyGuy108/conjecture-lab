# How to lose as little as possible: the best number of tosses

- **Field:** probability (coin-tossing games, Legendre polynomials)
- **Source:** V. Addona, S. Wagon, H. Wilf, "How to lose as little as possible", Ars Math. Contemp. 4 (2011) 29-62, doi:10.26493/1855-3974.178.12b, arXiv:1002.1763, section 11, "Some open questions", pp. 60-61:
  - "4. Prove the second derivative conjectures ... (a) lim_{q->0+} p_n''(q) = (2n^2+5n+2)/(6(n+1)), and (b) lim_{q->(n/(2n+1))-} p_n''(q) = 4(2n+1)/(n(2n^2+n-1))."
  - "5. (Asymptotic closed form conjectures) (a) If q and p are chosen uniformly from the harmonically rescaled domain then the probability that N(q,p) = N^-(q,p) approaches 1 as N -> infinity.
    (b) Same as above, but with the conclusion that N = ceil(1/(2(p-q)) - 3/2 + 1/(4p(1-p))) with asymptotic probability 1."
  - and pp. 59-60: "It appears that n_0 < 3j^2, but we have no proved bound ... Open problems ... Find estimates for n_0(j)."

  The formulas in the quotations are written here as plain text, and "..." marks words left out.
- **Added:** 2026-12-28

## Statement

Alice's coin shows heads with probability q, Bob's with probability p > q. Each tosses n times, and Alice wins if she has strictly more heads. f(n) is her chance to win, and N(q, p) is the smallest n for which f(n) is largest.

- **Question 4.** p_n(q) is the p for which f(n + 1) = f(n), for 0 < q < n/(2n + 1). Find p_n'' at both ends of the interval.
- **Question 5.** The rescaled domain has the coordinates X = p + q and Y = 1/(2(p - q)) - 1/2. N^-(q, p) is the root of a quadratic equation, rounded up (PROOF.md gives the equation). Show that N = N^-, and that N = ceil(1/(2(p - q)) - 3/2 + 1/(4p(1 - p))), with a probability that tends to 1.
- **The number n_0(j).** Defined in PROOF.md, before Theorem D: from n_0(j) on, f(k + 1) < f(k) with k = n + 2j - 1 at a certain point of the line p = q + 1/(2(n + j) - 1). Estimate it.

**The reading of question 5.** The rescaled domain has infinite area, and N is a function of the point (q, p). So "chosen uniformly" and "as N -> infinity" have to be made precise. The reading used here: choose (q, p) uniformly from all points of the rescaled domain with N(q, p) <= M, and let M -> infinity.
Another reading, with the points where N(q, p) is exactly M, is not treated. The words of the question are quoted above, so that a reader can judge the choice.

**Answer given here** (PROOF.md):

- Both limits of question 4 are as conjectured, for every n >= 1 (Theorem C).
- Both parts of question 5 are true in the reading above. The proportion of exceptions is O(M^(-1/2)) (Corollary B). Behind it is a formula for N with an error bound, for p - q <= q(1 - q)/100 (Theorem A).
- n_0(j) = 2j^2 + O(j), and n_0(j) < 3j^2 for all j >= 3000 (Theorem D). The guess n_0(j) < 3j^2 is false for j = 2, 3 and 4.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-28):
  - Citing works in OpenAlex: 5 (all listed below).
  - arXiv, the authors' pages (Song, Dong) and the web for the paper of Dong, Li and Song; the web for the asymptotic formula, for quotients of Legendre polynomials in this game, and for S. Wagon's pages (his own page could not be opened, error 404); alphaXiv; Zenodo, Hexagon, MathOverflow and Mathematics Stack Exchange: nothing on the open questions.
  - GitHub code search: one hit, a bibliography file. `conjecture-lab prior` in 34 repositories (copies of 26 to 28 December): no match.
  - Google Scholar (5 citing works, all titles) and MathSciNet (3: MR5041046, MR3646698, MR3012096), 2026-12-28: nothing on the open questions.
  - Repeated on 2026-12-31: the citing works in OpenAlex (the same 5), web, alphaXiv and `conjecture-lab prior` (29 repositories; two could not be updated and were searched as older copies): nothing new on the open questions.
  - Not searched: Google Scholar and MathSciNet by words, zbMATH.
  - A separate check through a browser, 2027-01-01: questions 4 and 5 (b) were read in the arXiv version of the source (section 11, p. 40). Searches on arXiv and by title: no answer found. The paper of Li and Vysotsky below has equal coins and extra tosses, so other assumptions. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources:**
  - The source: read for this folder, December 2026.
  - Li and Vysotsky, arXiv:1010.4063v2, checked through a page reader: equal coins; it says that its Fourier method could simplify arguments of the source; nothing on N(q, p).
  - Volkov and Wiktorsson, arXiv:2506.08782v3, checked the same way: another game, one passing mention.
  - Chen and Rosenberg, arXiv:1112.2117, abstract and a summary only: another game.
  - Z. Dong, W. V. Li, C. Song, "Integral representations for binomial sums of chances of winning", Ars Math. Contemp. 12 (2017) 329-336, looked through on 2026-12-28: it treats this game, also with different numbers of tosses and a margin for the win. On p. 330 it credits the unimodality and the sharp bounds for N(q, p) to the source, and Example 3.3 on p. 336 gives back the integral for the first difference. It has no new formula for the best number of tosses and does not settle the open questions.
  - Not read: Stan 2011, a summary of a thesis on two pages. The thesis itself was read in part through a page reader and does not treat this game there.
- **What is known** (from the source): f increases up to N and does not increase after it; for p + q < 1 the sign of f(n + 1) - f(n) is given by a quotient of Legendre polynomials; p_n satisfies a differential equation (Lemma 8.8). The limits, the asymptotic formulas and the bound for n_0(j) are stated there as conjectures or observations.
- **Verdict:** open in the source; no answer found in the places above. This folder adds written proofs.

## Target screen

- **Why this target:** a list with the title "Some open questions", with exact formulas that can be tested by computer.
- **Best known and the gap:** formulas found by computation, and bounds for N that differ by a factor of about 2.
- **What would count:** a proof or a counterexample for any of the questions 4(a), 4(b), 5(a), 5(b), or a bound for n_0(j).
- **First attack:** find N to second order from a differential equation for the quotient of neighbouring Legendre polynomials.

## Plan

The logarithmic derivative of sqrt(sinh th) P_n(cosh th) satisfies a Riccati equation. Compare it with the first terms of its formal solution, with an explicit error. This gives the change of sign of f(n + 1) - f(n) as a power series in (p - q)/(q(1 - q)), and with it Theorem A. Question 5 and n_0(j) follow. For question 4, write the curve f(n + 1) = f(n) with a rational parameter.
