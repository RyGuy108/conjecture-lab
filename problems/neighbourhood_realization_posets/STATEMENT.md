# Finite neighbourhood realizations of posets

- **Field:** graph theory (digraphs with a given neighbourhood)
- **Source:** B. Zelinka, "Every connected acyclic digraph of height 1 is neighbourhood-realizable", Arch. Math. (Brno) 27 (1991) 133-135, https://dml.cz/bitstream/handle/10338.dmlcz/107412/ArchMath_027-1991-1_16.pdf (a scan), p. 134:
  "Problem, Has every finite connected acyclic diagraph of height 1 a finite neighbourhood realization!" (read "digraph" and "?")
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-28).

## Statement

A digraph G with at least one vertex is a neighbourhood realization of a digraph H if for every vertex v of G the out-neighbours of v induce a copy of H. The height of an acyclic digraph is the largest number of arcs in a directed path.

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
  - The source, opened 2026-12-27 and again 2026-12-28, read. Its height is the largest length of a directed path, as here.
  - Read 2026-12-28, all by B. Zelinka unless named: "Neighbourhood tournaments", Math. Slovaca 36 (1986) 241-244; "Neighbourhood digraphs", Arch. Math. (Brno) 23 (1987) 69-70; "Small directed graphs as neighbourhood graphs", Czechoslovak Math. J. 38 (1988) 269-273, with corrections by S. Y. Alsardary, Czechoslovak Math. J. 44 (1994) 577-578.
  - No later work on the question was found among the works that cite the source, the 1988 paper or Alsardary's note.
- **What is known:** the source shows that every connected acyclic digraph of height 1 has a neighbourhood realization; the one it builds is infinite (Theorem 1). Finite realizations were known for
  - the digraph with p sources, q sinks and all arcs between them (1987, Theorem 1; again as Theorem 2 of the source);
  - every acyclic tournament (1986, Corollary);
  - every digraph with at most 3 points that does not have exactly two pairs of opposite arcs (1988);
  - a digraph that has a finite realization, together with one more point that receives arcs from all others, or that sends arcs to all others (1987, Theorems 2 and 3).

  Of the 15 connected posets with at most 4 points, these give 14; only the one with the arcs a -> c, b -> c, b -> d is left. The undirected form of the question is the problem of Zykov (1963), which graphs are the neighbourhood of every vertex of some graph.
- **Verdict:** open in the source; no answer found in the places above. This folder adds a written proof that the answer is yes, for all finite posets, and that in height 2, where a digraph need not be a poset, one with 6 points has no realization.

## Target screen

- **Why this target:** a yes or no question with small cases.
- **Best known and the gap:** the source has an infinite realization for every connected digraph of height 1, and finite ones only for all arcs from p sources to q sinks.
- **What would count:** a construction for all digraphs of height 1, or one without a finite realization.
- **First attack:** a product of directed triangles, one for each point, in which a step in one coordinate resets those below it.

## Plan

Write down the product, prove it for every poset, and look for the smallest obstacle in height 2. verify.py checks the small cases from the definition.
