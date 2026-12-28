# Neighbourhoods in line graphs

- **Field:** graph theory
- **Source:** Ľ. Šoltés, "Neighbourhoods in line graphs", Math. Slovaca 42 (1992) 427-436, http://dml.cz/dmlcz/136562, section 4, pp. 434-435:
  - "Problem 1. Are there graphs G and H with the vertex-set {v_1, ..., v_n} such that N_G(v_i) ≅ N_H(v_i) for i ≤ n and where G is a line graph, but H is not?"
  - "Problem 2. A graph is said to be a graph with nonisomorphic neighbourhoods if for all distinct u, v ∈ V(G) we have N(u) ≇ N(v). Sedláček in [9] has found for every n ≥ 6 a connected graph on n vertices with nonisomorphic neighbourhoods. But none of them was a line graph. For which n ≥ 6 is there a line graph on n vertices with nonisomorphic neighbourhoods?"
  - The signs were read from the image of the pages, since the text layer of the scan prints them wrongly.
- **Added:** 2026-12-27
- **Other AI projects on this source:** none of the 27 repositories of prior-repos.toml names it (1,043,606 files, 2026-12-27; 15,470 files above 256 kB were not read).

## Statement

All graphs are finite, without loops and multiple edges. The neighbourhood N(v) of a vertex v is the subgraph induced by the vertices adjacent to v. The source defines it for vertices that are not isolated; here an isolated vertex has the empty graph as its neighbourhood. A line graph is a graph L(R) whose vertices are the edges of a graph R, where two are adjacent if they have a common end. Two graphs with n vertices have the same neighbourhoods if their vertices can be numbered v_1, ..., v_n so that N_G(v_i) and N_H(v_i) are isomorphic for every i.

K_r ∪_t K_s (0 <= t <= r <= s) consists of disjoint complete graphs with r and s vertices and t independent edges between them. The source's set f contains these graphs for r = 2 or s = 2, without K_2, P_3 and C_4. Its Theorem 5 (C2), p. 430: if no neighbourhood of a graph G without isolated vertices is in f, then G is a line graph if and only if every neighbourhood is some K_r ∪_t K_s.

**Target.** Problem 1: decide whether such a pair exists, and for which n. Problem 2: find all n. Then: for which members of f is condition (C2) needed?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab new` and `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source, "link-irregular", "neighbourhoods in line graphs", "nonisomorphic neighbourhoods", "nonisomorphic neighborhoods", "Soltes", "Šoltés", "locally irregular". Four repositories have work on link-irregular tournaments and on regular link-irregular graphs; none is on line graphs.
  - GitHub code search: `"link-irregular" graphs` (49 files, the names of the first 15 seen), `"link-irregular" "line graph"` (2 files, lists of abstracts in which the words belong to different papers), `"nonisomorphic neighbourhoods"`, `Soltes "Neighbourhoods in line graphs"`, `"neighbourhoods in line graphs"`: nothing. GitHub repository search: `link-irregular graphs`, `link irregular graph`, `link-irregular line graph`, `nonisomorphic neighbourhoods graph`, `neighbourhoods line graphs`, `locally irregular neighbourhood graph conjecture`: one repository of O. Khormali on link-irregular graphs, with the code of his papers by its name.
  - OpenAlex: the one work that cites the source (Maksak and Orlovich, below); the nine works that cite Ali, Chartrand and Zhang 2025, by title and abstract; all works for "link-irregular" and "nonisomorphic neighbourhoods", by title and abstract: none is on line graphs.
  - alphaXiv, one search with the words of both problems, and two web search engines: nothing on line graphs except the two notes of Šoltés himself.
  - Not searched: Google Scholar, MathSciNet, zbMATH. Zenodo was searched only through OpenAlex and web search.
- **Sources** (all read 2026-12-27):
  - The source, read in full.
  - Ľ. Šoltés, "Neighborhoods in line graphs", Acta Univ. Carolin. Math. Phys. 31 (1990) no. 2, 105, http://dml.cz/dmlcz/701961, one page, read in full. It already has Problem 1, in the words "Are there such graphs G and H with common vertex set that the neighbourhood of each vertex in graph G is isomorphic to its neighbourhood in a graph H, and G is a line graph while H not?"
  - D. E. Maksak, Yu. L. Orlovich, a paper in Russian on regular graphs of small degree with pairwise nonisomorphic neighbourhoods, Belarusian State University 2025, pp. 402-405, https://elib.bsu.by/bitstream/123456789/346564/1/402-405.pdf, read in full. On p. 403 it repeats Problem 2 as an open question.
  - In an earlier search of the same day: A. Bastien, O. Khormali, arXiv:2503.21916, 2506.24080 and 2512.20494, on link-irregular graphs, labelings and digraphs: nothing on line graphs.
  - Only the abstract: A. Ali, G. Chartrand, P. Zhang, "On link-irregular graphs", Discuss. Math. Graph Theory 45 (2025) 95-110; S. Schubr, "The sparsest link-irregular graphs and oriented graphs", doi:10.5281/zenodo.24853046 (December 2026), on the least number of edges.
  - **Not read:** Z. Ryjáček, Čas. Pěst. Mat. 112 (1987) 390-394; J. Sedláček, Čas. Pěst. Mat. 106 (1981) 290-298 and 114 (1989) 381-390; A. Diánez, A. Márquez, "On Sedlacek's C-graphs", Bull. Math. Soc. Sci. Math. Roum. 37 (1993) 15-17; Ľ. Šoltés, Acta Math. Univ. Comenian. 62 (1993), a paper that a search listed next to the source (the server did not answer).
- **What is known:** for every n >= 6 there is a connected graph with n vertices and pairwise nonisomorphic neighbourhoods (Sedláček 1981 as quoted in the source), and for 2 <= n <= 5 there is none (Ali, Chartrand and Zhang 2025, abstract: "if and only if n ≥ 6"). Such graphs are now called link-irregular. If all neighbourhoods in a graph are isomorphic, they decide whether it is a line graph (source, Theorem 7). The least number of edges of link-irregular graphs has been studied since 2025, not for line graphs as far as we saw.
- **Verdict:** both problems open in the source, and Problem 2 still in a paper of 2025; no answer found in the places above. This folder adds written proofs of both answers.

## Target screen

- **Why this target:** two questions that close a paper, with short answers, on graphs that are being studied again since 2025.
- **Best known and the gap:** nothing was known in either direction beyond Theorems 5 and 7 of the source.
- **What would count:** one pair for Problem 1 and the list of all n for Problem 2; beyond that, the least n and the exact role of the set f.
- **First attack:** by Lemma 1 of the source the neighbourhoods in L(R) are the degree pairs of the edges of R with the number of triangles at each edge. So Problem 2 asks for graphs whose edges all have different such types.

## Plan

search.py finds the small graphs, verify.py re-checks them and goes through all graphs with at most 7 vertices with its own list, and check_lemmas.py tests every lemma and construction from the definitions. The general statements are the written proof.
