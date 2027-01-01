# Products of totally positive matrices with changed signs

- **Field:** totally positive matrices, matrix factorisations
- **Source:** D. Hershkowitz, A. Pinkus, "On nonnegative sign equivalent and sign similar factorizations of matrices", Electron. J. Linear Algebra 16 (2007) 162-170, https://doi.org/10.13001/1081-3810.1191.
  - Abstract: "Finally, it is proved that every real n × n matrix is a product of totally positive sign equivalent matrices. However, the question of the minimal number of such factors is left open."
  - p. 168: "However we do not know the minimal number of totally positive sign equivalent matrices in such a factorization. The number is at least three, as we shall show. But this question remains open."
- **Added:** 2026-12-28
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

A real matrix is totally positive if all its minors are >= 0. It is totally positive sign equivalent if it is D_1 Q D_2 with Q totally positive and D_1, D_2 diagonal matrices with diagonal entries 1 and -1 (Definition 3.1 of the source).

**Target.** What is the least m such that every real n x n matrix is a product of m totally positive sign equivalent matrices?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, repeated 2026-12-28 also in Hexagon, alphaXiv and the repositories of D. Ireland, by title):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: sign equivalent factors: nothing.
  - OpenAlex: no work listed as citing the source; keyword and semantic searches: nothing on this question. Two web search engines: nothing.
  - Google Scholar (by title: no list of citing works) and MathSciNet (review of the source, if any): a first look through a browser, 2026-12-28, no earlier answer to the target seen. It was not a complete search.
  - Not searched: zbMATH, GitHub code search.
- **Sources:**
  - The source, opened and read 2026-12-27.
  - Not read: A. Pinkus, "Totally Positive Matrices" (Cambridge 2010), which is the likeliest place for a later remark; S. M. Fallat, C. R. Johnson, "Totally Nonnegative Matrices" (2011); C. W. Cryer's papers of 1973 and 1976.
- **What is known** (source): some number of factors suffices, by a factorisation into bidiagonal matrices (Proposition 3.2, which names no number; for the least number the source points to its reference [7], which was not read); for n = 2 at least three are needed (Example 3.3).
- **Verdict:** open in the source; no answer found in the places above, but the book by one of its authors was not read. The lower bound three is due to Hershkowitz and Pinkus. This folder adds that three factors suffice for every n, and carries their example for n = 2 over to every n >= 2, so the number is 3 for every n >= 2. (For n = 1 it is 1.)

## Target screen

- **Why this target:** a question named in the abstract of a paper with no listed citations; examples can be checked with whole numbers.
- **Best known and the gap:** at least 3, and finite for each n; the source names no upper bound.
- **What would count:** the exact number.
- **First attack:** write A as a product of a lower triangular, a diagonal and an upper triangular matrix, and make the triangular ones quotients of totally positive matrices.

## Plan

verify.py checks products of three factors. PROOF.md has the general statement.
