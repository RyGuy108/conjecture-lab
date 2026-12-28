# Positive principal minors of order 2 in a product of two M-matrices

- **Field:** nonnegative matrices, M-matrices
- **Source:** D. A. Grundy, C. R. Johnson, D. D. Olesky, P. van den Driessche, "Products of M-matrices and nested sequences of principal minors", Electron. J. Linear Algebra 16 (2007) 380-388, https://doi.org/10.13001/1081-3810.1209.
  - p. 383, Theorem 3.5: "Let n >= 2 and A, B be nonsingular M-matrices. Then the product AB has at least ⌈n/2⌉ positive principal minors of order 2."
  - p. 383, after the proof: "From numerical evidence, the above lower bound of ⌈n/2⌉ is very conservative. For example, if n = 5, we know of no such product AB with fewer than eight positive principal minors of order 2."
  - p. 388: "However, we do not know how to ensure the existence of a positive 3-by-3 minor, nor how to determine the positions of the positive 2-by-2 principal minors in the product of the two M-matrices."
- **Added:** 2026-12-28
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

A nonsingular M-matrix is a real matrix with entries <= 0 off the diagonal and an inverse with entries >= 0.

**Target.** What is the least number of positive principal minors of order 2 of AB, over all nonsingular M-matrices A and B of order n?

The source does not state this as a problem. It calls its own bound very conservative and gives the numerical evidence quoted above.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, repeated 2026-12-28):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: products of M-matrices and the title: nothing.
  - OpenAlex: 2 citing works, by title and abstract: O. Kushel, "On the positive stability of P2-matrices", and arXiv:2608.14289 on queueing: neither is on this. A phrase search on products of M-matrices: only papers of the same authors (1984, 1985, 2003, 2007).
  - Two web search engines, alphaXiv, GitHub code search: nothing.
  - Hexagon (hexagonmath.org), through OpenAlex, 2026-12-28: nothing. The list of the public repositories of D. Ireland on GitHub, 2026-12-28, by title: nothing.
  - Google Scholar (by title: 3 citing works) and MathSciNet (review of the source, if any): a first look through a browser, 2026-12-28, no earlier answer to the target seen. It was not a complete search.
  - Not searched: zbMATH.
- **Sources:**
  - The source, opened and read 2026-12-27.
  - Not read: two papers of C. R. Johnson, D. D. Olesky and P. van den Driessche on products of M-matrices, Linear and Multilinear Algebra 16 (1984) and 17 (1985).
- **What is known** (source): at least ⌈n/2⌉ of these minors are positive; all principal minors of the orders 1, n-1 and n are positive.
- **Verdict:** no answer found in the places above. This folder adds the exact least number, which is n for all n >= 3.

## Target screen

- **Why this target:** a bound that its authors call very conservative, in a paper with few citations.
- **Best known and the gap:** between ⌈n/2⌉ and the number of all pairs; for n = 5 between 3 and 8.
- **What would count:** the exact number for all n.
- **First attack:** the graph of the positive minors, and what the signs of the entries of AB say about it.

## Plan

verify.py checks examples with exactly n positive minors. PROOF.md has the general statements.
