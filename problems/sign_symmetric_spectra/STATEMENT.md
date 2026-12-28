# Eigenvalues of sign symmetric P-matrices and Q-matrices

- **Field:** spectra of matrices, P-matrices
- **Source:** D. Hershkowitz, N. Keller, "Spectral properties of sign symmetric matrices", Electron. J. Linear Algebra 13 (2005) 90-110, https://doi.org/10.13001/1081-3810.1152.
  - p. 109: "Problem 5.3. Characterize those complex numbers that serve as eigenvalues of sign symmetric P-matrices (or Q-matrices, or PM-matrices, or QM-matrices)."
  - p. 109: "We even showed in Corollary 4.1 that (5.4) |arg(λ)| ≤ (n−1)π/(2n). However, even in the case n = 3 we do not know whether every number λ satisfying (5.4) belongs to the spectrum of some sign symmetric n × n P-matrix."
  - p. 103: "The converse of Corollary 4.3 does not necessarily hold, that is, it is not clear that for every choice of a nonzero complex number λ such that |arg(λ)| ≤ π/3 there exists a sign symmetric 3 × 3 Q-matrix with λ as an eigenvalue."
- **Added:** 2026-12-28
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml. S. Bouchebaba, Zenodo 25611559 (24 December 2026), on powers of P-matrices, cites the source but does not treat this problem for sign symmetric matrices (opened 2026-12-27).

## Statement

A complex square matrix A is sign symmetric if A[a|b] A[b|a] >= 0 for all sets a, b of rows and columns of the same size, where A[a|b] is the minor. It is a P-matrix if all principal minors are positive, and a Q-matrix if for each k the sum of the principal minors of order k is positive.

**Target.** Which complex numbers are eigenvalues of sign symmetric P-matrices (or Q-matrices) of order n?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, repeated 2026-12-28):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: sign symmetric matrices: nothing.
  - OpenAlex: all 9 citing works, by title; one opened (above). Two web search engines, alphaXiv: nothing.
  - Hexagon (hexagonmath.org), through OpenAlex, 2026-12-28: nothing. The list of the public repositories of D. Ireland on GitHub, 2026-12-28, by title: nothing.
  - Google Scholar (by title: 11 citing works) and MathSciNet (review of the source, if any): a first look through a browser, 2026-12-28, no earlier answer to the target seen. It was not a complete search.
  - Not searched: zbMATH, GitHub code search.
- **Sources:**
  - The source, opened and read 2026-12-27.
  - C. R. Johnson, C. Marijuán, M. Pisonero, "Matrices and spectra satisfying the Newton inequalities", Linear Algebra Appl. 430 (2009) 3030-3046 (opened, most pages): has the two inequalities (a) and (b) of PROOF.md for spectra of order 3, and a relative of its lemma for k = 1. It does not mention sign symmetry.
  - O. Holtz, H. Schneider, arXiv:math/0109030, and O. Kushel's survey arXiv:1907.07089 (relevant pages opened): nothing on this.
  - M. G. Tzoumas, "On sign symmetric circulant matrices", Appl. Math. Comput. 195 (2008) 604-617 (searched for everything on eigenvalues, 2026-12-28): classes of circulant matrices, when they are sign symmetric and stable. No region for the arguments, nothing on Problem 5.3.
  - Not read: C. R. Johnson, R. L. Smith, M. J. Tsatsomeros, "Matrix Positivity" (2020).
- **What is known** (source): the bound (5.4); for n = 3 the bound pi/3, and for circulant Q-matrices of order 3 exactly |arg λ| < pi/6 (Theorem 4.4).
- **Verdict:** open in the source; no answer found in the places above. This folder adds the answer for n = 3, that (5.4) is never attained, and a larger sector that belongs to the region from n = 4 on.

## Target screen

- **Why this target:** a numbered open problem whose first case is small.
- **Best known and the gap:** for n = 3 between pi/6 and pi/3.
- **What would count:** the exact region for n = 3 or 4.
- **First attack:** the traces of the squares of the compound matrices.

## Plan

verify.py checks the examples of order 4. PROOF.md has the statements for n = 3, the strict bound and the sector for n >= 4.
