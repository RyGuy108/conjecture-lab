# Equally spaced lines minimize the p-frame energy of N points on the circle for 2 floor(N/2) - 2 < p < 2 floor(N/2)

- **Field:** math (discrete geometry, energy minimisation, frames)
- **Source:** D. Riley, "A sufficient condition for minimizing the energy of configurations on S^1 with an application to the p-frame potentials", arXiv:2612.29816v1 (18 December 2026). Section 1.3, last sentence before Table 1: the results there and earlier ones "cover everything except" a set of p that contains this range. Section 2.3, after Corollary 2.7: "it would be natural to suspect" that the projective N-gon is the minimizer as soon as floor(N/2) <= floor(p/2) + 1; "This in fact appears to be the case according to numerical experimentation, but our proof technique relies on the series given by Lemma 2.8 being small."
- **Added:** 2026-12-26

## Statement

N >= 5 is an integer, m = floor(N/2), and p is a real number. For unit vectors x_1, ..., x_N in the plane (repetitions allowed) the **p-frame energy** is the sum of |<x_i, x_j>|^p over all ordered pairs with i != j. It does not change if a vector is replaced by its negative, so it is an energy of N lines through the origin.
The **equally spaced lines** are x_j = (cos(pi j/N), sin(pi j/N)), j = 0, ..., N - 1. (The source calls them the projective N-gon. For even N this is not a regular N-gon on the circle, whose lines coincide in pairs.)

**Statement.** If 2m - 2 < p < 2m, the equally spaced lines have the smallest p-frame energy among all N points on the circle, and every configuration with the same energy arises from them by a rotation and by replacing vectors by their negatives.

**Also shown** (PROOF.md, Section 5): for p < 2m - 2 close enough to 2m - 2 they do not have the smallest energy.

There is no Lean challenge.

## Literature check

- **Searches (2026-12-26):**
  - alphaXiv discover_papers, "minimizers of the p-frame energy on the circle for N points, equally spaced lines optimal, 2 floor(N/2) - 2 < p < 2 floor(N/2)", recent first: the source, arXiv:2212.04444, 1907.10861, 1902.03505, 2609.32973, 1901.06096. arXiv listing page of the source: only version 1.
  - Web search, two queries (p-frame, circle, projective N-gon, proof, since October 2026; "2612.29816" or Riley with GitHub or Zenodo): the source and its author's home page, which names no sequel.
  - OpenAlex: "frame potential" with circle, plane, S^1 or regular polygon and minimizers since 2024 (3 works), "p-frame" with energy or potential since 2025 (22 works, all titles read).
  - Zenodo's search interface, "p-frame" and "frame potential" with circle, newest first, and DataCite, "p-frame": titles read, none on this question.
  - GitHub code search for "p-frame energy" (20 files), "p-frame potential" (20), "2612.29816" (8), "2212.04444" (first 30 of 40), "projective N-gon" (none); repository search for frame energy. Cloned and searched as text: FlareZ123/sniper (state of 19 December 2026), aadrianvv/kiwi-math-slopdrop, mxym/math, 1337isnot1337/solved-conjectures, oneski/left-to-solve-dossiers, and the three frame-energy repositories of ShrishPremkrishna. sparklesviii23/solved-conjectures was fetched incompletely. All that was found on the circle concerns p < 2.
  - Second search the same day, before the paper (`papers/pframe_polygon`) was written: arXiv pages of the source and of arXiv:2212.04444 (both still only version 1) and the recent lists of math.MG and math.CA; alphaXiv; OpenAlex, all works on p-frame potentials or energies since 2022, the 3 works that cite arXiv:2212.04444 and the 17 that cite Hong (1982) since 2024 (the source has no citations yet); DataCite, titles with p-frame energy or potential; web; GitHub code search; FlareZ123/sniper again as text. No proof of this range was found. The text search of three other repositories (oneski, aadrianvv, blakestone) did not finish.
- **Not read:** Google Scholar, MathSciNet, zbMATH, every arXiv listing of the last twelve months, the trackers of machine-found results, Leaps in Bounds, zerothesis.com. A literature agent working for the owner reported on the same day no solution in Google Scholar (first ten results), MathSciNet and zbMATH; that report was not checked here.
- **Sources opened (2026-12-26):**
  - The source, Sections 1 and 2 and the beginning of Section 3 (text extraction).
  - R. Ben-Av, X. Chen, A. Goldberger, S. Kang, K. A. Okoudjou, "Phase transitions for the minimizers of the p-th frame potentials in R^2", arXiv:2212.04444v1 (SIAM J. Discrete Math. 2024), all pages (text extraction).
  - S. Premkrishna, "The exact transition of the p-frame energy for large multiplicities", GitHub, 23 December 2026: README and the section on the plane. It is about p < 2.
  - J. Park, "Polynomial potential minimization on the unit circle and related optimization problems", arXiv:2501.10397v1. No result on this range.
  - S. Fujita, figshare 10.6084/m9.figshare.35306881 (13 December 2026), abstract only: linear programming bounds on projective spaces of dimension at least 2.
  - Opened for the paper: X. Chen, V. Gonzalez, E. Goodman, S. Kang, K. A. Okoudjou, arXiv:1902.03505 (Theorem 3.7: p > 4m - 2), and D. Bilyk, A. Glazyrin, R. Matzke, J. Park, O. Vlasiuk, "Optimal measures for p-frame energies on spheres", Rev. Mat. Iberoam. 38 (2022), arXiv:1908.00885 (Theorem 1.1 and Corollary 1.2). M. Ehler, K. A. Okoudjou, "Minimization of the probabilistic p-frame potential", arXiv:1101.0140v2 (Theorem 3.5: k copies of an orthonormal basis for N = kd and 0 < p < 2). DLMF, Section 5.12 (Eq. 5.12.5).
  - Read later the same day from PDF files that Ryan supplied, the stated results only: Y. Hong, "On spherical t-designs in R^2", European J. Combin. 3 (1982) 255-258 (Theorem A(i): for t + 1 <= n <= 2t + 1 a spherical t-design of n points on the circle, repeated points allowed, is a regular n-gon; with t = floor(N/2) this is the last statement of Lemma 2), and J. J. Benedetto, M. Fickus, "Finite normalized tight frames", Adv. Comput. Math. 18 (2003) 357-385 (the frame potential, with the terms i = j, is (6.1)).
  - He, "Optimal measures for the p-frame energy", Zenodo, 25 December 2026, abstract only: measures in dimensions 3, 6 and 7, so not this question.
- **What is known** (the first three points as reported in the source):
  - Unique minimum for 2m <= p < 2N - 2 (source, Theorem 1.1; for p up to 4m - 2 this is the source's own result, a preprint of last week with a computer-assisted part) and for p > 4m - 2; also for every even p >= 2m (source, Theorem 1.2), which includes p = 4m - 2.
  - For even p with 2 <= p <= 2m - 2 there are uncountably many minima, the equally spaced lines among them (source, Theorem 1.2).
  - For N = 5, 6, 7 the numerical experiments of arXiv:2212.04444 have the equally spaced lines from p = 2, 4, 4 on. Its Conjecture 3.4 for N = 5 contains the statement for all p >= 2.
  - Below the range, for even N: Theorem 1.1 and Corollary 1.2 of arXiv:1908.00885 give the only minimum for 2m - 4 < p < 2m - 2, which is m equally spaced lines, each taken twice. So for even N the second result above ("Also shown") was already known, in a stronger form. For odd N it was not found.
- **Verdict:** open in the source, eight days old, and expected there. No proof was found, but the search is incomplete. The author of the source knows the question and may well be working on it. This folder adds a proof with a computer-assisted part, which a different model has reviewed for correctness (RESULT.md, Review). No claim of priority is made.

With the source's Theorems 1.1 and 1.2 and the earlier result for p > 4m - 2 it would follow that the equally spaced lines are the only minimum for every p > 2m - 2, and for N = 5 that the last case (p > 2) of Conjecture 3.4 of arXiv:2212.04444 holds.

## Target screen

- **Why this target:** a gap named in a recent paper, with an explicit expected answer for every N. It is a variant of a known type of result, not a famous conjecture.
- **Best known and the gap:** p >= 2m is settled in the source, p = 2m - 2 is a case with many minima. Missing: the open interval between them.
- **What would count:** full: the whole interval for every N >= 5. Partial: some N, or part of the interval. A better configuration would refute it.
- **First attack:** write the energy as a series in the squares of the power sums S_k. In this range the coefficients of S_1, ..., S_m are positive and grow at least like binomial coefficients as k goes down from m, so either the energy is large or S_1, ..., S_{m-1} are small, and then Newton's identities control the rest.

## Plan

- PROOF.md: the proof. By hand for N >= 80; for smaller N a finite number of inequalities.
- verify.py checks these inequalities in exact integer arithmetic: for 6 <= N <= 81 bounds for power sums, for N = 5 a convexity argument near the pentagon and a covering of the other configurations by boxes.
- search.py minimises the energy directly, without the proof, and chooses the parameters. check_lemmas.py tests each lemma from the definitions.
- Falsified by a configuration with less energy, or by a box that cannot be settled.
