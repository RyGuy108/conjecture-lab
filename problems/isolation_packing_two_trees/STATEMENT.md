# Isolation number, domination number and packing number in 2-trees and outerplanar graphs

- **Field:** math (graph theory: domination and packing)
- **Source:** G. Boyer, W. Goddard, M. A. Henning, "On the Relationships between Domination, Isolation, and
  Packing", arXiv:2606.18172v1 (16 June 2026), p. 18: "For a MOP G, does it hold that iota(G) <= rho(G)?"; and p. 15
  (the sun as the only MOP with gamma = 2 rho, see below)
- **Added:** 2026-12-24

## Statement

Graphs are finite, simple and undirected; N[v] is the closed neighbourhood of v and N[S] the union of N[v] over S.

- iota(G), the isolation number (also: vertex-edge domination number): least |S| such that every edge has an end in N[S].
- gamma(G), the domination number: least |S| with N[S] = V(G).
- rho(G), the packing number (also: 2-packing number): largest number of vertices with pairwise disjoint closed neighbourhoods.
- MOP: maximal outerplanar graph, that is, a triangulated polygon with at least 3 vertices.
- sun: the MOP on 6 vertices made of a triangle with one more vertex joined to both ends of each side.

Three statements are treated, each on its own:

- **A.** iota(G) <= rho(G) for every chordal graph G without K4, not necessarily connected. This contains every 2-tree
  (K2 included), so every MOP: if the proof stands, a positive answer to the question on p. 18 of the source. Whether that question was answered elsewhere before is not known (Literature check).
- **B.** gamma(G) <= 2 rho(G) - 1 for every MOP G other than the sun. (The sun has gamma = 2, rho = 1.) So the sun is the only MOP
  with gamma = 2 rho.
- **C.** iota(G) <= 2 rho(G) - 1 for every connected outerplanar graph G other than C5, one vertex included. (C5 has
  iota = 2, rho = 1.)

In each case also: equality for every value of rho. Proofs: PROOF.md. There is no Lean statement of A, B or C; the part of R about Conjecture 3 has one (below).

Added on 2026-12-26 (RATIO.md):

- **R.** The least order of a MOP other than the sun with gamma > (3/2) rho is 17, and there are exactly 15 such MOPs on 17 vertices. For every k >= 2 there is
  a MOP on 7k - 4 vertices with gamma >= 2k - 1 and rho <= k. This refutes Conjecture 3 of Gómez and Gutiérrez, Discrete Math. 348 (2025) 114393, p. 8.

### The Lean statement (added 2026-12-26)

`ConjectureLab/Challenges/IsolationPackingTwoTrees.lean`, frozen before any proof was written (commit 3f14a48). It states the part of R that is
proved by hand in RATIO.md, section 1, and nothing about the least order 17 or the count 15. Graphs are Mathlib's `SimpleGraph` on a type `V`;
Mathlib has no domination number, packing number or outerplanar graph, so these are defined in the file:

| Lean | Says | Why it is the paper's notion |
| --- | --- | --- |
| `closedNbhd G v` | the set made of `v` and the neighbours of `v` | N[v] above |
| `IsDominating G D` | for every vertex `v` some member of the finite set `D` lies in N[v] | "N[S] = V(G)": every vertex is in `D` or next to a member of `D` |
| `dominationNumber G` | the infimum of the sizes of dominating sets | gamma above; for a finite graph the set of sizes is not empty, and the infimum of a non-empty set of natural numbers is its least element |
| `IsPacking G S` | N[u] and N[v] are disjoint for all different `u`, `v` in `S` | "pairwise disjoint closed neighbourhoods" |
| `packingNumber G` | the supremum of the sizes of packings | rho above; for a finite graph the set of sizes is not empty and bounded, so the supremum is its greatest element |
| `MopStage G S O`, `IsMOP G` | the part of `G` on the vertex set `S` is built from a triangle of `G` by adding, one at a time, a vertex outside `S` whose neighbours in `S` are exactly the two ends of an outer edge; `O` is the set of outer edges, and a covered edge is replaced by the two new ones. `IsMOP G`: all vertices are reached | a triangulated polygon with at least 3 vertices is a triangle, or one with one vertex less plus a vertex of degree 2 on a side of that polygon; the sides are the outer edges. The proof in RATIO.md uses this very description. Graphs with one or two vertices are left out, as above |
| `sun`, `IsSun G` | the graph on `0, ..., 5` with the triangle `0 1 2` and `3` on `0 1`, `4` on `1 2`, `5` on `0 2`; `G` is isomorphic to it | the sun above |
| `Conjecture3` | for every finite type `V` and graph `G` on it: if `IsMOP G` and not `IsSun G`, then `2 * dominationNumber G <= 3 * packingNumber G` | Conjecture 3 as quoted in RATIO.md, with gamma <= (3/2) rho multiplied by 2 |
| `Claim` | `Conjecture3` does not hold | "it is false" |
| `family m` | the graph of RATIO.md, section 1, with `m = k - 1` blocks, on `b, y, z` and seven vertices `c, p, q, r, s, u, v` for each `j < m`; block `j` there is block `i = j + 1` of RATIO.md and `c j` is its `c' = c(i-1)` | edge for edge the list of RATIO.md (the comments in the file follow its sentences); checked for k = 2, ..., 5 by printing the edges from Lean and comparing (`lean_export.lean`, test_problem.py) |
| `FamilyCase` | for every k >= 2: `family (k - 1)` has 7k - 4 vertices, is a MOP, and has rho = k and gamma = 2k - 1 | Theorem 1 of the note; RATIO.md, section 1, has gamma >= 2k - 1 and rho <= k and gets the equalities from Theorem B, which the Lean proof does not use |
| `SeventeenVertexCase` | `family 2` has 17 vertices, is a MOP, is not the sun, and has rho = 3 and gamma = 5 | the case k = 3 |

`Conjecture3` is about graphs with at least 3 vertices only, so it asks for less than the paper's sentence if that includes K1 and K2; a counterexample to it is one to the paper's.
The graph G_k of Ryan's note on Conjecture 3 (its Section 2) and the one of RATIO.md, section 1, are the same: the same vertices, the same edges, and the same order of adding them.

## Literature check

- **Searches** (all on 2026-12-24):
  - alphaXiv `lookup_paper` "Domination and packing in graphs (Gómez, Gutiérrez)": no candidates (the paper opens by its arXiv number).
  - alphaXiv `discover_papers`, keywords "domination number; packing number; maximal outerplanar graphs; sun graph; 2-trees", question whether the
    sun is known to be the only MOP with gamma = 2 rho: the source and general domination-packing papers, no answer.
  - alphaXiv `discover_papers`, keywords "isolation number; vertex-edge domination; 2-packing number; outerplanar graph; treewidth 2;
    series-parallel graph": the source, papers on isolation in other settings, nothing that compares iota with rho in these classes.
  - alphaXiv `discover_papers`, published after 2025-12-24, keywords "isolation number; packing number; domination number; chordal graphs;
    outerplanar graphs": nothing on these inequalities.
  - arXiv math.CO, the last twelve months in full: every item of the daily RSS files 2025-12-20 to 2026-12-23 in the GitHub repository
    ehijano/rss_fetch (365 files, 13,783 items), titles and abstracts filtered by two regular expressions (isolation number, isolating
    set, vertex-edge domination, packing number, 2-packing, domination-packing; and domination, packing or isolation together with outerplanar, 2-tree,
    series-parallel, chordal or treewidth); about 100 titles read by eye. Nothing on A, B or C besides the source.
  - Web search "Gómez Gutiérrez "Domination and packing in graphs" arXiv maximal outerplanar graphs domination number at most three times packing number
    conjecture"; "maximal outerplanar graph domination number twice packing number sun graph only, 2-trees gamma <= 2 rho, conjecture proof 2026";
    ""isolation number" "packing number" maximal outerplanar graph iota(G) <= rho(G) proof 2026 Boyer Goddard Henning question answered 2-trees";
    "Gómez Gutiérrez "Domination and packing in graphs" Discrete Mathematics 348 114393 sun graph "only" maximal outerplanar conjecture"; "chordal graph
    without K4 vertex-edge domination number at most 2-packing number": the papers below, nothing that settles A, B or C.
  - pith.science page of the source: lists two citing papers, arXiv:2612.08962 and arXiv:2607.13424; neither title concerns these questions, and the
    second was opened and does not treat them.
  - DataCite, query `"isolation number" AND packing`: 3 results (the source and two papers on graph products). Zenodo's own search refuses automated
    access (robots), so Zenodo was searched only through DataCite.
  - GitHub code search: "2606.18172"; "isolation number" "outerplanar"; "isolation number" "packing number" outerplanar; "gamma(G)" "2rho(G)" "sun graph";
    "vertex-edge domination" "2-tree"; repository search "isolation number packing number graph" and "domination packing outerplanar". One related hit:
    paulklemstine/Lean, "Packing isolating sets exist in finite block graph", which cites the source; its article was read from a clone: it
    treats complete graphs and paths and leaves its conjecture on block graphs open. Its file names were searched for outerplanar and 2-tree: nothing.
  - zerothesis.com and leapsinbounds.org, front pages: no domination, isolation or packing numbers of graphs.
  - **2026-12-25, by Ryan's browser agent in his own browser** (its report, quoted here and not checked again except where the next item says so): Google Scholar, "Boyer Goddard Henning
    isolation packing" and "Domination and packing in graphs Gómez Gutiérrez 114393": both papers that cite the source, all 13 that cite Gómez and Gutiérrez, about 10 more results, by title or snippet.
    MathSciNet: three searches (isolation, packing, Boyer; the titles of both papers); it holds MR4850923. zbMATH: the preprint record of the source; no list of citing papers.
    Zenodo's own search: "2606.18172"; "isolation number" AND "packing number". House of Graphs: "isolation number packing number", no match. arXiv: "isolation number" "outerplanar". GitHub code: "2606.18172";
    "isolation number" "outerplanar". It found nothing that states A, B or C. It missed the Zenodo item below. OEIS was not searched.
  - **2026-12-26** (this account, for A, B and R): DataCite `outerplanar AND domination AND packing` (2 results), `"maximal outerplanar"` in 2026 (31, titles) and domination with packing in 2026 (18, titles).
    OpenAlex: the 9 works listed as citing Gómez and Gutiérrez and the 9 citing Bonamy and others, by title; three of them opened, below. alphaXiv `discover_papers`, newest first, on a counterexample to
    gamma <= (3/2) rho for MOPs. Three web searches with that inequality. GitHub code: "2402.05088"; "maximal outerplanar" with "packing number" and domination; outerplanar with "3/2", packing, "domination number" and sun;
    "MOP" with "sun graph"; "maximal outerplanar" with Gutiérrez; two repository searches. One proposal found, lefttosolve2/open-math-agents pull request 333370 (21 Dec 2026), read: it is on Conjecture 2 of Gómez and Gutiérrez,
    gamma <= (Delta - 1) rho + 1, not on MOPs. Front pages of zerothesis.com and leapsinbounds.org again. **Nothing found on R.** For A and B, see "Prior announcement" below.
  - **2026-12-26, second search** (this account, after the text of Conjecture 3 came in). OpenAlex: the 9 works citing the journal version, and the works citing Bonamy and others (9), Boyer and others (2), Dúcz and Gujgiczer (5), Henning and
    others (3) and Gutiérrez and Paul (4), by title and abstract; full-text search outerplanar, domination and packing number since 2024 (20, titles). Opened again for outerplanar graphs: arXiv:2503.05562, 2602.18402, 2606.18172 and 2608.15525. Crossref: 40 titles.
    alphaXiv; eight web searches, two of them in Spanish and Portuguese. **GitHub issues and pull requests**: "maximal outerplanar packing", "Gutierrez domination packing conjecture", "outerplanar 3/2 domination sun". The issue search led to github.com/FlareZ123/sniper, below;
    GitHub code search returns nothing for that repository, which is why the earlier searches missed it. Of the two works that cite Gutiérrez and Paul, doi:10.5281/zenodo.24672602 was opened in part
    (its domination counterexample is on cubic graphs) and doi:10.5281/zenodo.24902060 was not.
    Not done: Zenodo's own search (no answer), Semantic Scholar (not reachable), the trackers of machine-found results, the arXiv listings after 23 December.
  - Two screenings of this problem by other sessions, earlier on the same day, had searched for follow-ups of the source with the same result.
  - **Not searched:** Google Scholar and Zenodo's own search (both refuse automated access), House of Graphs (the site needs JavaScript and was not reached), OEIS (host not reachable; no
    integer sequence is claimed), MathSciNet, zbMATH, MathOverflow, theses other than the next one.
  - G. Boyer, "On Variations of Isolation in Graphs", thesis, Clemson University 2025: partly searched by a second agent (about 5/6 of the text, through a fetch tool): no packing number and no sun.
  - **2026-12-26, on Conjecture 3 alone** (by Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here)): Google Scholar, all 13 works citing Gómez and Gutiérrez (journal and arXiv are one entry there), full text where it was open; the two citing works in MathSciNet (MR4850923) and zbMATH
    (Zbl 1559.05144) and the reviews; keyword searches in Scholar (about 115 results, by title), Zenodo (none), ResearchGate and GitHub issues; zbMATH lists of Gómez, Gutiérrez, Henning and Goddard. No proof and no counterexample. Not opened: the chapter
    doi:10.1007/978-3-032-13555-1_35. It did not find the two folders of FlareZ123/sniper named below.
- **Sources opened** (2026-12-24):
  - The source, arXiv:2606.18172v1, page text through alphaXiv, all 20 pages.
  - R. Gómez, J. Gutiérrez, "Domination and packing in graphs", arXiv:2402.05088v2 (8 February 2024, the current arXiv version), all 12 pages. Theorem 6:
    gamma <= 3 rho for MOPs. Conjecture 3 (p. 11): gamma <= 2 rho for MOPs, with the sun as an example of equality. This version does **not** conjecture that the
    sun is the only example. The source says (p. 15) of the journal version, Discrete Math. 348 (2025) 114393: "it is observed that the
    sun graph of order 6 is an example where gamma/rho = 2, and they conjecture that this is the only such MOP". The journal
    version says something stronger (below).
  - M. Bonamy, M. Csikós, A. Gujgiczer, Y. Yuditsky, "On graph classes with constant domination-packing ratio", arXiv:2503.05562v1, Theorem 1.9:
    gamma <= k rho for treewidth at most k. This proves Conjecture 3, and it does not discuss equality for MOPs.
  - The journal version of Gómez and Gutiérrez, Discrete Math. 348 (2025) 114393. Its public page was opened on 2026-12-26: abstract, introduction and the first lines of each section, with Theorem 5,
    gamma <= min(3 rho, (9/4) rho + t/4) for MOPs, t the number of vertices of degree at most 3. The final remarks are cut off before Conjecture 3. Ryan's browser agent opened the published PDF through UT Austin and
    copied from p. 8 (2026-12-26): "Conjecture 3. For any maximal outerplanar graph G distinct from the sun graph, gamma(G) <= (3/2) rho(G)." By its report, the paragraph before says that all MOPs through 14 vertices were tested except the sun, whose ratio is 2, and the
    sentence after it that the family of Figure 5(b) attains the bound. So arXiv:2606.18172, p. 15, describes the conjecture differently from its text (above). **R refutes it** (RATIO.md).
  - M. A. Henning, P. V. Maniya, D. Pradhan, "Domination number versus packing number in graphs", Discuss. Math. Graph Theory 46 (2026) 655-676 (opened 2026-12-26): for MOPs only gamma <= 3 rho, quoted from Gómez and
    Gutiérrez and marked as improvable; no conjecture on MOPs. J. Gutiérrez, K. Paul, arXiv:2606.29199v2 (8 Dec 2026, opened 2026-12-26): cubic graphs; nothing on MOPs.
  - Á. Dúcz, A. Gujgiczer, "Domination and packing in graphs", arXiv:2602.18402v1; W. Cames van Batenburg, "Domination-packing ratio for planar and unit disk
    graphs", arXiv:2607.13424v1; A. L. P. Vidal and others, "Domination versus packing in P5-free graphs and related classes", arXiv:2612.25776v1: read for these classes, nothing on A, B or C.
- **What is known:**
  - rho <= gamma and iota <= gamma always; gamma = rho for trees (Meir and Moon 1975, cited in all the papers above), so iota <= rho for trees; the source also proves
    this by a set that is both a packing and isolating (Theorem 2), and says that some MOPs have no such set (p. 6).
  - gamma <= 2 rho for graphs of treewidth at most 2 (Bonamy and others), so also iota <= 2 rho; both B and C improve the constant term by one, with one exception each.
  - The source notes (p. 15) that iota/rho is unbounded for chordal graphs, and that infinitely many 2-trees have gamma = 2 rho.
- **Prior announcement of A for MOPs and of B (found 2026-12-26).** Zixuan He (University of Glasgow), "Boundary states for isolation and domination in maximal outerplanar graphs", Zenodo, doi:10.5281/zenodo.24665873
  (version 10.5281/zenodo.24665874), dated 30 Nov 2026. Its abstract, still in DataCite, states for every maximal outerplanar graph iota <= rho, and gamma <= 2 rho - 1 except for the sun, which is the only one with
  gamma = 2 rho; it names the same two questions of arXiv:2606.18172, and a method like the one here (finite comparisons of states at the boundary vertices). Zenodo removed the item on 18 Dec 2026 (noted here on 2026-12-24), so
  its proof could not be read, and the reason is not known here. The abstract says nothing on K4-free chordal graphs or 2-trees beyond MOPs, on C, or on R. The searches of 2026-12-24 had seen the title only.
- **Earlier proofs of A and B, and of the family in R (found 2026-12-26, in the second search of that day).** The public repository github.com/FlareZ123/sniper, an AI project, read at commit 45f5eec7cb99. All of this was committed there on 30 Nov 2026 and
  reviewed inside the project only (its issues 165, 166, 232, 233 carry the same date):
  - `problems/maximal-outerplanar-isolation-packing`: iota <= rho for MOPs, for 2-trees and for every chordal graph without K4, which is Theorem A; also that K4 cannot be replaced by K5, and sharp constants for larger cliques.
  - `problems/maximal-outerplanar-domination-equality`: gamma <= 2 rho - 1 for every MOP but the sun, which is Theorem B, and MOPs on 7j + 3 vertices with gamma = 2j + 1, rho = j + 1. The one with 17 vertices is among the 15 of R
    (rebuilt and compared here). It says that the journal text of Gómez and Gutiérrez could not be retrieved, and it does not mention the bound 3/2.
  - Theorem C, the least order 17 and the count 15 are not in these two folders. The proofs were read for their statements and not checked.
- **Verdict (2026-12-26):** A, B and the family in R were public on 30 Nov 2026, so they are not first here. Not found stated anywhere: C, that Conjecture 3 of the journal version is false, the least order 17 and the count 15. No claim of novelty is
  made: several required places are unread or were searched only in part.

## Target screen

- **Why this target:** an explicit question from a recent paper, with a finite method that should decide it: all three parameters can be computed along the
  construction of a graph of treewidth 2 with a small table for two boundary vertices.
- **Best known and the gap:** for MOPs only iota <= gamma <= 2 rho was known in the sources read. The gap for A is the factor 2, for B and C the additive constant and the case of equality.
- **What would count:** a proof for all MOPs answers the question. Partial results worth recording: a bounded range of orders, or a proof for a subclass.
- **First attack:** find a finite list of table pairs, closed under the gluing operations up to a common shift, which implies the inequality; check it with separate code; then try to read a
  proof by hand from the list.

## Plan

The tables, the gluing formulas and the finite conditions are defined in PROOF.md. `certificate.cpp` finds lists of table pairs; `verify.py` checks the lists with its own code, compares the
formulas with the definitions on small graphs, and checks the examples; `census.py` looks for counterexamples among all small graphs without using the
formulas. A counterexample to A would be a K4-free chordal graph with iota > rho, and it would make every such list fail.
