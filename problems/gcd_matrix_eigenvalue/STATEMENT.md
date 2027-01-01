# A lower bound for the largest eigenvalue of the gcd matrix

- **Field:** matrices and number theory
- **Source:** J. K. Merikoski, "Lower bounds for the largest eigenvalue of the gcd matrix on {1, 2, ..., n}", Czechoslovak Math. J. 66 (2016) 1027-1038, https://dml.cz/handle/10338.dmlcz/145886.
  - Page 1029: "Experiments make us conjecture that (3) λ_n > (6/π²) n log n =: v_n."
  - Page 1037: "The examples suggest a stronger conjecture that actually l_n > v_n."
  - Abstract: "We also conjecture that λ_n > 6π^{-2} n log n for all n. If n is large enough, this follows from F. Balatoni (1969)."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

For n >= 1 let G_n be the n x n matrix with the entries gcd(i,j), 1 <= i, j <= n. λ_n is its largest eigenvalue, s_n the sum of its entries and l_n = s_n/n. log is the natural logarithm.

**Target.** For every n >= 1: λ_n > (6/π²) n log n, and also l_n > (6/π²) n log n. The second is stronger, because λ_n >= l_n.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source: nothing.
  - OpenAlex: 2 works citing the source (Kaarnioja 2020; Kaarnioja and Zepernick 2025), by title and abstract; neither is on this. Two web search engines: nothing.
  - OpenAlex by title and abstract, in English and Chinese, 2026-12-28: nothing on this inequality. W. Xue, https://github.com/MewBeyond/dilation-spectral-threshold (26 Dec 2026, unrefereed, made with AI programs, overview read) is on the largest eigenvalue of the normalised matrices gcd(m,n)^(2s)/(mn)^s with 1/2 < s < 1, for large N, not on gcd(m,n).
  - Again on 2026-12-31, before this folder was added: `conjecture-lab prior` (27 repositories), OpenAlex by title and abstract from 2016 on (56 titles read, English and Chinese), alphaXiv, one web search engine: nothing on this inequality.
  - Google Scholar (by title: 2 citing works) and MathSciNet (review of the source, if any): a first look through a browser, 2026-12-28, no earlier answer to the target seen. It was not a complete search.
  - Not searched: zbMATH.
  - A separate check through a browser, 2027-01-01: the source (pp. 1027, 1029, 1037) credits Balatoni (1969) with the inequality for all large n and leaves (3) as a conjecture for all n. Web searches and the Czech Digital Mathematics Library: no proof for all n found. Not read: Balatoni's paper, in Hungarian. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources:**
  - The source, opened and read 2026-12-27.
  - P. Haukkanen, L. Toth, arXiv:1707.09473, formula (6.1): the asymptotic formula for s_n with an error term and no explicit constant.
  - Not read: F. Balatoni, "On the eigenvalues of the matrix of the Smith determinant" (1969, in Hungarian), cited by the source for large n.
- **What is known:** the inequality for all n from some number on that is not given; the asymptotic formula for s_n.
- **Verdict:** open in the source for all n; no answer found in the places above. This folder adds a proof for all n, with a computer check for small n, reviewed for correctness by account D on another model (RESULT.md, Review).

## Target screen

- **Why this target:** a precise inequality that is known for large n, so an explicit error bound and a finite check settle it.
- **Best known and the gap:** no explicit number from which it holds.
- **What would count:** a proof for all n.
- **First attack:** bound the error in the divisor sum with explicit constants and check the rest by program.

## Plan

PROOF.md proves the stronger inequality for n >= 2000 with elementary estimates. verify.py checks it with whole numbers for n up to 20000.
