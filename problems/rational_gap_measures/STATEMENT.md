# Compact sets on the line whose gaps all have rational equilibrium measure

- **Field:** potential theory
- **Source:** G. Alpan, A. Goncharov, "Some open problems concerning orthogonal polynomials on fractals and related questions", Dolomites Res. Notes Approx. 10 (2017), special issue; arXiv:1612.00862v1 (2 December 2016), https://arxiv.org/abs/1612.00862, p. 7:
  "Problem 9. Let K be a regular non-polar compact subset of R and α be the leftmost end point of K. Let μ_K([α, c]) ∈ Q for all c ∈ R \ K. What can we say about K? Is it necessarily a polynomial generalized Julia set? Does this imply that there is a sequence of admissible polynomials (f_n)_{n=1}^∞ such that (F_n^{-1}[-1, 1])_{n=1}^∞ is a decreasing sequence of sets such that K = ∩_{n=1}^∞ F_n^{-1}[-1, 1]?"
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match for the source in the repositories of prior-repos.toml.

## Statement

K is a compact subset of the real line that has positive logarithmic capacity and is regular for the Dirichlet problem. μ_K is its equilibrium measure. A gap of K is a bounded component of R \ K. Its position is the number μ_K([α, c]) for c in the gap, and its height is the largest value of the Green function of the complement of K, with pole at infinity, on the gap.

Definitions of the source (pp. 2, 3 and 6): F_n = f_n ∘ ... ∘ f_1. For rational functions f_n of degree at least 2, the Fatou set of (f_n) is the domain of normality of (F_n), and the Julia set is its complement in the Riemann sphere. A real polynomial T of degree N >= 2 is admissible if it has N real and simple zeros and N - 1 critical points y_1 < ... < y_{N-1} with |T(y_i)| >= 1 for each i.

**Target.** Decide the two questions at the end of Problem 9, and describe the sets K for which the second one has the answer yes.

The question "What can we say about K?" is open-ended. PROOF.md answers it only by this description.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, the first ones in the morning, all repeated in the evening):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source, nothing. Words "generalized Julia set", "Alpan", "Goncharov", "comb function", "comb domain", "polynomial inverse image", "equilibrium measure": matches in 14 repositories, seen by file name and line, all on other subjects (other people named Goncharov, parts of longer words, equilibrium measures in other problems).
  - GitHub code search: `"generalized Julia set" equilibrium measure rational` (1 file, a word list), `"comb domain" polynomial preimage rational` (0), `"Parreau-Widom" "generalized Julia"` (the same word list), `Alpan Goncharov "rational" "admissible polynomials" Julia` (0), `"1612.00862"` (55 files, the first 8 are tables of numbers).
  - GitHub repository search: "julia set equilibrium measure rational gaps", "orthogonal polynomials fractals open problem", "comb function green function real line", "generalized julia sets polynomials", "equilibrium measure cantor set": nothing.
  - OpenAlex: no work is listed as citing the source. Search for polynomial preimages, inverse polynomial images and generalized Julia sets from 2017 on: 3 titles, none on the question.
  - alphaXiv: "Compact subsets of the real line whose gaps all have rational equilibrium measure; generalized Julia sets and polynomial inverse images": 15 titles, two of them looked at (below).
  - One web search, "compact set real line gaps rational equilibrium measure generalized Julia set decreasing sequence polynomial inverse images admissible polynomials Alpan Goncharov problem": only copies of the source and papers of its authors.
  - Again on 2027-01-01, before this folder was added: `conjecture-lab prior` in the 29 repositories (source, "generalized Julia", "Goncharov", "comb domain", "polynomial inverse image": only other subjects); copies of alexlegeartis/MathNotSlop, alvinhhh/solved-conjectures, Theo7c/open-maths-results, 73is37backwards/loose-ends and LuminaBench/solved-conjectures, searched for the same words and for "equilibrium measure", "admissible polynomial", "Alpan" and "Parreau-Widom": nothing on this question (the nearest, widom-factors-shabat-preimages by Theo7c, is about Chebyshev polynomials on inverse images of a segment); GitHub code and repository search, alphaXiv and one web search: nothing. G. Alpan, arXiv:2508.15131 (August 2025), opened: it uses the sets K(γ) and does not mention the question. OpenAlex was out of its daily allowance, so the citing works were not listed again.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources** (read 2026-12-27):
  - The source, opened and read in full.
  - G. Alpan's thesis (Bilkent University, May 2017), read in part: it repeats the question as Problem 10.0.6.
  - G. Alpan, A. Goncharov, "Orthogonal polynomials on generalized Julia sets", Complex Anal. Oper. Theory 11 (2017) 1845-1864, arXiv:1503.07098, read through an extract: Theorem 5.6 gives a condition under which the intersection of the sets F_n^{-1}[-1, 1] is the Julia set of the sequence.
  - A. Eremenko, P. Yuditskii, "Comb functions", arXiv:1109.1464v1, opened: sections 1, 2 and 4.
  - T. Bayraktar, "The Parreau-Widom constant and critical escape in polynomial dynamics", arXiv:2612.01919v1 (1 December 2026), read in part: it approximates regular sets by polynomial Julia sets and cites papers of the source's authors, but the pages read do not treat rational gap positions.
  - A. N. Fletcher, "On the ternary Cantor set and Julia sets", arXiv:2607.05265 (July 2026), abstract only: Cantor sets on the line that are not Julia sets of one rational map. This is a neighbour of the first question, for the iteration of a single map and with a condition on the lengths of the gaps.
- **What is known:** for a finite union of intervals the positions of the gaps are rational if and only if the set is T^{-1}[-1, 1] for an admissible polynomial T (Theorem 1 of the source, which quotes V. Totik, Acta Math. 187 (2001) 139-160). The sets K(γ) of A. Goncharov have rational gap positions (the source, p. 7). The description of regular sets on the line by comb domains is known (Eremenko and Yuditskii).
- **Verdict:** open in the source, and no answer was found in the places above. This folder adds written proofs that both questions have the answer no, and a description of the sets for which the second has the answer yes.

## Target screen

- **Why this target:** a precise question by two authors who work with these sets as standard examples for orthogonal polynomials on Cantor sets; no paper is listed as citing it.
- **Best known and the gap:** the case of finitely many gaps is settled, with one polynomial. For infinitely many gaps nothing was found.
- **What would count:** one set with rational gap positions that is not of the two kinds, or a proof that there is none; and a description.
- **First attack:** a composition F_n = G ∘ f_1 forces a mirror symmetry between neighbouring inverse images. Comb domains allow any positions and heights of the gaps, so one can break the symmetry.

## Plan

Put gaps at 1/3, 1/9, 1/27, ... . A mirror image of the small gaps in 1/N would need infinitely many gaps to the right of 1/N. For the description, fold the comb of K along the lines at multiples of π/N_n. verify.py re-checks the arithmetic of the counterexample and a small example with four intervals.
