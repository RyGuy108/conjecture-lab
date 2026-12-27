# Largest spectral norm and least trace norm of tournament matrices

- **Field:** linear algebra (singular values)
- **Source:** D. A. Gregory, S. J. Kirkland, "Singular values of tournament matrices", Electron. J. Linear Algebra 5 (1999) 39-52, doi:10.13001/1081-3810.1030, https://journals.uwyo.edu/index.php/ela/article/download/61/61.
  - Pages 51-52: "Let S_n be the matrix obtained from the upper triangular matrix U_n by replacing u_1n by 0 and u_n1 by 1. [...] This leads us to conjecture that an irreducible tournament matrix M_n of order n which maximizes σ1(M_n) must be permutation similar to S_n. This conjecture has been verified for n ≤ 8."
  - Page 43, Remark 2.3(4): "For n ≤ 8, a computer search shows that |||U_n|||_tr ≤ |||M_n|||_tr for all tournament matrices M_n. We have been unable to prove this inequality for all n, however."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

A tournament matrix of order n is an n x n matrix M with entries 0 and 1 and M + M^T = J - I, where J is the matrix of ones and I the identity. It is irreducible if the tournament with an arc i -> j for M_ij = 1 is strongly connected. The singular values are σ1(M) >= ... >= σn(M) >= 0, and the trace norm is their sum. U_n has a 1 in the place (i, j) exactly if i < j. S_n is U_n with
the entry (1, n) replaced by 0 and the entry (n, 1) by 1.

**Target.**

1. For n >= 3, every irreducible tournament matrix M of order n with the largest σ1(M) among these is permutation similar to S_n.
2. For every n and every tournament matrix M of order n, the trace norm of M is at least that of U_n.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source, "singular values of tournament": nothing.
  - OpenAlex: the 10 works listed as citing the source, by title and abstract; none answers either question. Works with "tournament" and "singular value", "trace norm" or "spectral norm" in title or abstract: 12, none answers them. "Skew energy" and tournament: 3, listed below.
  - A web search engine, alphaXiv, GitHub code search: nothing on the two questions.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened and read in full 2026-12-27.
  - Y. Fang, H. Huang, "Maximizing directed cycles in tournaments", arXiv:2608.06238, read 2026-12-27. Theorem 1.4: for the skew-symmetric matrix K = M - M^T the trace of K^(4k) is largest for the transitive tournament.
  - M. A. Bhat, P. A. Manan, "On singular values and trace norm of signed digraphs", arXiv:2606.15829, read 2026-12-27: nothing on tournaments.
  - Only the abstract was read: B. Deng, X. Li, B. L. Shader, W. So, "On the maximum skew spectral radius and minimum skew energy of tournaments", Linear Multilinear Algebra 66 (2018) 1434-1441. Among tournaments K has the largest spectral radius and the least sum of the moduli of its eigenvalues for the transitive one, up to switching.
  - Not read (the sites refused): K. Ito, "The skew energy of tournaments", Linear Algebra Appl. 518 (2017) 144-158; L. Guo, L. Wang, "Optimum skew energy of a tournament", Linear Algebra Appl. 530 (2017) 405-413. Not read, known by abstract: R. A. Brualdi, "Spectra of digraphs" (2010); C. Hoppen, J. Monsalve, V. Trevisan, "Spectral norm of oriented graphs" (2019).
- **What is known:** σ1(M) <= σ1(U_n) for every tournament matrix, and the singular values of U_n (Theorem 2.2 of the source); both targets for n <= 8 by computer (source). The papers on skew energy and arXiv:2608.06238 are about K and not about M.
- **Verdict:** open in the source; no solution found in the places above, which leave out the usual review databases. This folder adds written proofs of both.

## Target screen

- **Why this target:** two precise questions left open in a paper on small matrices, one of them stated as a conjecture, with few later papers.
- **Best known and the gap:** n <= 8 by computer; nothing for general n.
- **What would count:** a proof for all n, or a counterexample.
- **First attack:** for the first question, order the vertices by the ratio of the entries of the two singular vectors, and change single arcs; for the second, compare the determinants det(yI + M M^T) for all y > 0.

## Plan

Written proofs for all n. verify.py goes through all tournaments with 3 to 7 vertices with whole numbers: the characteristic polynomials of M M^T show both statements for these orders. check_lemmas.py tests the steps of the proofs.
