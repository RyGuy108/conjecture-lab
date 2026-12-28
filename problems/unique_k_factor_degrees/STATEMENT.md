# Graphs with exactly one k-factor

- **Field:** graph theory (factors)
- **Source:** S. Akbari, A. H. Ghodrati, M. A. Hosseinzadeh, "On the structure of graphs having a unique k-factor", Australas. J. Combin. 69(1) (2017) 63-73, https://ajc.maths.uq.edu.au/pdf/69/ajc_v69_p063.pdf, p. 66:
  "Problem 2.5. Is there a graph G with δ(G) = k + 1 and a unique k-factor, for k ≥ 3?"
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-27).

## Statement

A k-factor of a finite simple graph is a spanning subgraph in which every vertex has degree k. δ(G) is the least degree.

**Target.** For which k >= 3 is there a graph with δ(G) = k + 1 and exactly one k-factor? More precisely: how few vertices of degree k can a graph have that has exactly one k-factor and is not k-regular?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - The AI repositories of prior-repos.toml: the source, "unique k-factor", "Ghodrati": no match.
  - OpenAlex: one work cites the source, Z. Yang's arXiv:2611.00950 (November 2026), on the largest number of edges of a graph with a unique k-factor; 15 works on unique k-factors, by title.
  - alphaXiv, GitHub code search, two web search engines: nothing on the question.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened 2026-12-27, read.
  - arXiv:2611.00950, opened 2026-12-27, read through a page tool that answers questions on the text: it does not treat least degree k + 1.
  - Not read: P. Johann, J. Graph Theory 35 (2000) 227-243; L. Volkmann, Combinatorica 24 (2004) 531-540; A. Hoffmann, L. Volkmann, Discrete Math. 278 (2004) 127-138; G. R. T. Hendry, J. Combin. Theory Ser. B 37 (1984) 53-63; and the original of the theorem used, B. Jackson, R. W. Whitty, J. Graph Theory 13 (1989) 577-580, which is quoted from the source, Theorem 1.4 (the reference there says volume 9; 13 is right, doi:10.1002/jgt.3190130507).
- **What is known** (from the source): δ(G) >= k + 2 is impossible for k >= 2 (Corollary 2.3); two examples with δ(G) = 3 (Figure 1), for k = 1, where this is k + 2, and for k = 2, where it is k + 1; a graph with a unique k-factor, k >= 2, has a vertex of degree k or two of degree k + 1 (Corollary 1.5, from Volkmann 2004).
- **Verdict:** open in the source; no answer found in the places above, but four papers on graphs with a unique k-factor were not read. This folder adds a written proof that settles the question for every k.

## Target screen

- **Why this target:** a numbered problem with a yes or no for each k.
- **Best known and the gap:** examples for k = 1 and 2, nothing for k >= 3.
- **What would count:** an example or a proof of impossibility for each k.
- **First attack:** build examples by hand from bridges, and look for an invariant that forces vertices of degree k.

## Plan

Colour the factor red and the rest blue. Give each vertex a weight that grows with its missing red edges, and go through the bridges of the graph. verify.py checks the examples from the definition.
