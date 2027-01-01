# Markov inequalities for general norms on polynomials

- **Field:** approximation theory
- **Source:** M. Baran, L. Bialas-Ciez, R. Eggink, A. Kowalska, B. Nagy, R. Pierzchala, "Selected open problems in polynomial approximation and potential theory", Dolomites Res. Notes Approx. 10 (2017), special issue, 161-168, doi:10.14658/pupj-drna-2017-special_issue-15, https://drna.padovauniversitypress.it/system/files/papers/BaranCiezEgginkKowalskaNagyPierzcha%25C5%2582a_DRNA2017.pdf, section 5 (by M. Baran), p. 165:
  - "Problem 5.1. Does A.Markov's property together with t(q) > 0 imply V.Markov's property for any norm q?"
  - "For example, a new question is: does the norm q(P) = ||P|| := sum_{k=0}^infinity (1/k!)^m ||P^(k)||_{D u {2}}, m > 1 (here D is the unit closed disc) possess V.Markov's property? In this case t(q) >= 1, m(q) <= m."
  - "Problem 5.2. Does A.Markov's property with m(q) = 1 or m*(q) = 1 imply V.Markov's property?"
  - "Problem 5.3. Does there exists for a given norm q a probability measure mu on a compact subset E of the plane C such that all Chebyshev polynomials for q are orthogonal with respect to mu?"
- **Second source:** M. Baran, L. Bialas-Ciez, "Convexity properties related to extremal functions", arXiv:1808.01604v1, https://arxiv.org/abs/1808.01604, p. 23: "Remark 6.9. If q is a norm in C^N then we conjecture q in KL." Remark 6.12 on the same page asks whether q in AM(M, m) implies q in M*(a', m') "or (a weaker condition)" M_n(q, l) <= a'^l l! (n/l)^(l m') (M_n(q, n)^(1/n)/n!^(1/n))^l.
- **Third source:** M. Baran, L. Bialas-Ciez, "Around some extremal problems for multivariate polynomials", Dolomites Res. Notes Approx. 17 (2024), no. 3, 114-126, https://drna.padovauniversitypress.it/system/files/papers/DRNA-2024-3-13.pdf:
  - p. 118: "Conjecture 1. For any norm R on P(C^N) C_inf(R) = t(R). In particular, C_inf(E) = t(E) for any compact set E in C^N."
  - p. 119: "Conjecture 2. For any norm R on P(C^N) with generalised Nikolski property the following equality holds t*(R) = C_inf(R_inf). In particular, t*(E) = C_inf(E) for any compact set E in C^N."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match for the sources in the repositories of prior-repos.toml.

## Statement

A norm q(P) = ||P|| on the polynomials in one complex variable has **A. Markov's property** if ||P'|| <= M n^m ||P|| for some constants M, m and all P of degree at most n, n >= 1. It has **V. Markov's property** if ||P^(k)||/k! <= M^k (n^k/k!)^s ||P|| for some constants M, s and all P of degree at most n and 1 <= k <= n. The Chebyshev constant t(q) is the infimum over n >= 1 of the n-th root of the least norm of a monic polynomial of degree n. m(q) is the least exponent in A. Markov's property, and m*(q) = limsup m_k(q)/k, where m_k(q) is the least exponent for the k-th derivative.

KL is the class of norms for which M_n(q, k), the largest norm of the k-th derivative of a polynomial of degree at most n and norm 1, satisfies log M_n(q, k)^(1/k) <= log C + (1 - a) log M_n(q, 1) + a log M_n(q, n)^(1/n) with a = log k/log n, for one constant C and all n > 1, 1 <= k <= n.

C_inf(R) = liminf r/phi(R, r) as r -> infinity, where phi(R, r) is the supremum of R(P(. + z))^(1/deg P) over polynomials P of degree at least 1 with R(P) <= 1 and points z with all |z_j| <= r. For several variables t(R) is the lower limit, over the monomials ordered by degree and then lexicographically, of the (1/degree)-th power of the least norm of the monomial plus earlier ones; t*(R) is the lower limit over the monomials z_k^n only.

**Target.** Decide the questions and conjectures quoted above. PROOF.md section 0 repeats the definitions in full, with the small differences between the three papers.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, the first ones in the morning, all repeated in the evening):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: both sources of status.toml, nothing. Words "V. Markov", "Vladimir Markov", "Bialas-Ciez", "Białas-Cież", "Plesniak", "Pleśniak": 11 files in 5 repositories, all on other subjects (people with similar names, and a problem on Hadamard powers of stable polynomials).
  - GitHub code search: `"V. Markov" norm polynomials Chebyshev constant` (7 files), `"Markov property" norm polynomials "Holder continuity"` (2), `"Kolmogorov-Landau" polynomials norm` (2), `arXiv 1808.01604` (0), `"Markov" "Chebyshev constant" norm polynomials Dolomites` (3). Two files are in planicrand/normed-space-markov-lean. Excerpts of its preprint were read in the search results: it is on Harris's Markov constants for the unit balls of normed spaces, a different question. The repository was not read in full.
  - GitHub repository search: "markov inequality norm polynomials", "markov brothers inequality polynomials", "chebyshev constant norm polynomials conjecture", "polynomial inequalities markov": nothing.
  - OpenAlex: no work is listed as citing the first source. Search for "V. Markov" or "Markov brothers" from 2018 on: 15 titles seen, nothing on the questions.
  - alphaXiv: "Does A. Markov's inequality for an arbitrary norm on polynomials with positive Chebyshev constant imply V. Markov's inequality?": 8 titles, nothing on the questions.
  - One web search, "norm on polynomials A. Markov inequality holds but V. Markov inequality fails positive Chebyshev constant counterexample": nothing.
  - Repeated on 2026-12-31: `conjecture-lab prior` with both sources of status.toml and the words "V. Markov", "Bialas-Ciez", "Białas-Cież", "Plesniak", "Markov's property", "Chebyshev constant" in 29 repositories (two of them in an older copy): nothing on the questions. GitHub code search: `"V. Markov" norm polynomials Chebyshev constant` (7 files), `"Chebyshev constant" norm polynomials Dolomites` (4): the repository named above and files on other subjects. OpenAlex, six wordings since 2017: 7 works, all named here or on other questions. The preprints of hexagonmath.org with Markov and polynomials: T. Murakami, 2612.01017, by its title on Markov constants on real normed spaces, a different question. alphaXiv and one web search: arXiv:2611.33131, arXiv:2612.37684 (22 December 2026, on Schur's inequality from Markov's) and older works on other questions.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
  - A separate check through a browser, 2027-01-01: Problems 5.1 to 5.3 of the 2017 source (p. 165) and Conjectures 1 and 2 of the 2024 source (pp. 118-119) were read again, and p. 135 of Baran and Sroka (2023), which treats special sets. Searches at the Dolomites Research Notes, Springer and IMPAN: no general answer found. Not read: the full text of the paper of 2019 (restricted). Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources** (all read 2026-12-27):
  - The three sources above, opened, the pages with the questions and definitions read.
  - L. Bialas-Ciez, R. Pierzchala, "Hölder continuity of Green functions for Markov sets", arXiv:2611.33131v1 (24 November 2026), opened and read. It treats maximum norms on sets only.
  - M. Baran, A. Kowalska, B. Milowka, P. Ozorka, "Identities for a derivation operator and their applications", Dolomites Res. Notes Approx. 8 (2015) 102-110, read through extracts of a page reader. Theorem 2.6: "The A. Markov property with an exponent m > 1 does not imply the V. Markov property." Remark 2, p. 107, asks whether two necessary conditions, whose formulas the reader did not show clearly, are sufficient for V. Markov's property.
  - M. Baran, A. Kowalska, "Spectral norms in spaces of polynomials", Dolomites Res. Notes Approx. 15 (2022) 1-9, read through extracts. P. 2 repeats the conjecture on KL: "There is the conjecture that it is satisfied in very general case, maybe always".
  - Not read: M. Baran, L. Bialas-Ciez, "On the behaviour of constants in some polynomial inequalities", Ann. Polon. Math. 123 (2019) 43-60, doi:10.4064/ap180803-23-4. Only its abstract was seen, which speaks of compact sets. The open copy did not load.
  - Not read: M. Baran, G. Sroka, Constr. Approx. (2023), doi:10.1007/s00365-023-09653-1, on V. Markov's inequality for certain sets in R^N.
- **What is known:** V. Markov's property is equivalent to a Hoelder condition on phi(q, r) ([2018 source, Theorem 4.6]). A. Markov's property with exponent 1 implies V. Markov's ([2017 source, p. 165]). A. Markov's property alone does not imply V. Markov's: Theorem 2.6 of the 2015 paper has a norm with t(q) = 0. For the maximum norm on a compact set the implication is true (arXiv:2611.33131, preprint). C_inf <= t always, with equality for products of plane sets ([2024 source]).
- **Verdict:** open in the sources, and no answer was found in the places above. Two later papers of the same authors were not read. This folder adds written proofs that all the quoted questions have a negative answer, for general norms, and for Conjectures 1 and 2 of 2024 also for explicit sets in C^2.

## Target screen

- **Why this target:** five questions printed by the same group between 2015 and 2024, on the setting of Plesniak's problem of 1990. That problem was solved for sets in November 2026; the case of general norms was left.
- **Best known and the gap:** a norm with A. Markov's property but without V. Markov's was known, with Chebyshev constant 0; a positive Chebyshev constant is necessary for V. Markov's property, and the question was whether it is enough.
- **What would count:** a proof, or one norm that breaks the implication; for the conjectures of 2024 also one compact set.
- **First attack:** weighted sums of the moduli of the coefficients, with weights that rise in the middle of the degrees and return to 1.

## Plan

Weights b_k that equal 1 at infinitely many degrees keep the Chebyshev constant at 1, and a slow fall from a high value in between keeps A. Markov's inequality. search.py writes the weights up to degree 512, and verify.py re-checks the two inequalities with whole numbers.
