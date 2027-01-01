# Automorphisms of prime order without fixed vertices in products of graphs

- **Field:** graph theory (products, symmetry)
- **Source:** J. L. Shive, "Palindromic Products", thesis, Virginia Commonwealth University (2021), https://scholarscompass.vcu.edu/cgi/viewcontent.cgi?article=7883&context=etd, section 1.1:
  "At this time, we are only considering cases where the product is connected, and we leave any cases where the product is disconnected to conjecture."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-27 and 2027-01-01), and none in five more: alexlegeartis/MathNotSlop, alvinhhh/solved-conjectures, Theo7c/open-maths-results, 73is37backwards/loose-ends, LuminaBench/solved-conjectures (text searched 2027-01-01).

## Statement

A graph with n vertices is palindromic if it has an automorphism f with f^2 = 1 that has no fixed vertex (n even) or exactly one (n odd).

**Target.** Show for all finite graphs G and H, connected or not: the Cartesian product and the strong product of G and H are palindromic if and only if both G and H are palindromic, or one of them is and has an even number of vertices.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27; the repositories and the web search again 2027-01-01):
  - The AI repositories of prior-repos.toml: "Shive", "Beeler", "palindromic graph", "palindromic product" and the DOI of Hammack and Shive: nothing on products. Two of the 29 copies could not be updated on 2027-01-01.
  - OpenAlex: the works that cite Hammack and Shive, and Beeler, by title: nothing on disconnected products.
  - alphaXiv, GitHub code search, two web search engines: nothing on the question. A. Abiad, G. Coutinho, E. Juliano, V. F. dos Santos and S. Zeijlemaker, "Computing fixed point free automorphisms of graphs" (arXiv:2603.26006, 2026), is about algorithms and has nothing on products.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened 2026-12-27: section 1.1 and the statements of Theorems 2.3.2 (Cartesian) and 3.3.1 (strong), both for connected G and H.
  - R. A. Beeler, "Palindromic graphs", Bull. Inst. Combin. Appl. 86 (2019) 85-100, opened 2026-12-27 and again 2026-12-28. Theorem 4.4: the Cartesian product is palindromic if both graphs are, or if one is and has an even number of vertices. P. 99: "Whether the conditions given in Theorem 4.4 are necessary for a Cartesian product to be palindromic is unknown at this time." It does not ask for connected graphs only.
  - Not opened: the Handbook of Product Graphs, for the known theorems (P1) and (P2) in PROOF.md.
- **What is known:** "if" for all graphs (Beeler, Theorem 4.4, for the Cartesian product), and the whole statement for connected G and H (R. H. Hammack, J. L. Shive, "Palindromic products", Art Discrete Appl. Math. 4 (2021), doi:10.26493/2590-9770.1312.5b4, Lemma 2.1 and Theorem 2.3, and the source). So only "only if" for disconnected graphs was left.
- **Verdict:** open in the source for disconnected graphs; no answer found in the places above. This folder adds a written proof, for all primes and not only 2.

## Target screen

- **Why this target:** a published theorem with one assumption that looks unnecessary.
- **Best known and the gap:** connected graphs done, disconnected graphs left.
- **What would count:** a proof for all graphs, or a disconnected counterexample.
- **First attack:** graphs as polynomials in the prime graphs, with coefficients modulo 2.

## Plan

Prove the connected case for every prime p, and carry it over to all graphs with the polynomial ring over F_p. verify.py checks all small graphs.
