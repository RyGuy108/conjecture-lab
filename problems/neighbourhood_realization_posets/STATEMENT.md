# Finite neighbourhood realizations of posets

- **Field:** graph theory (digraphs with a given neighbourhood)
- **Source:** B. Zelinka, "Every connected acyclic digraph of height 1 is neighbourhood-realizable", Arch. Math. (Brno) 27 (1991) 133-135, https://dml.cz/bitstream/handle/10338.dmlcz/107412/ArchMath_027-1991-1_16.pdf (a scan), p. 134:
  "Problem, Has every finite connected acyclic diagraph of height 1 a finite neighbourhood realization!" (read "digraph" and "?")
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-28).

## Statement

A digraph G is a neighbourhood realization of a digraph H if for every vertex v of G the out-neighbours of v induce a copy of H. The height of an acyclic digraph is the largest number of arcs in a directed path.

**Target.** Decide whether every finite connected acyclic digraph of height 1 has a finite neighbourhood realization. If so, which acyclic digraphs of larger height do?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, repeated 2026-12-28):
  - The AI repositories of prior-repos.toml: "neighbourhood realization" (both spellings), "neighbourhood-realizable" and "Zelinka": other problems of Zelinka, not this one.
  - OpenAlex: one work cites the source, an obituary of its author.
  - alphaXiv, GitHub code search, two web search engines: nothing on the question.
  - The preprint server hexagonmath.org, by its own search: "Zelinka", "neighbourhood realization" and "neighborhood realization" give no work; among its works on digraphs none on this question was seen.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened 2026-12-27, read.
  - Not read: B. Zelinka, "Neighbourhood tournaments" (1986).
- **What is known:** the source shows that every connected acyclic digraph of height 1 has a neighbourhood realization, but not a finite one. The undirected form of the question is the problem of Zykov (1963), which graphs are the neighbourhood of every vertex of some graph.
- **Verdict:** open in the source; no answer found in the places above. This folder adds a written proof that the answer is yes, for all finite posets, and that it is no for height 2.

## Target screen

- **Why this target:** a yes or no question with small cases.
- **Best known and the gap:** the source has realizations for height 1, not finite ones.
- **What would count:** a construction for all digraphs of height 1, or one without a finite realization.
- **First attack:** a product of directed triangles, one for each point, in which a step in one coordinate resets those below it.

## Plan

Write down the product, prove it for every poset, and look for the smallest obstacle in height 2. verify.py checks the small cases from the definition.
