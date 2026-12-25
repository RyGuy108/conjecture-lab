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

In each case also: equality for every value of rho. Proofs: PROOF.md. There is no Lean statement.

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
  - Two screenings of this problem by other sessions, earlier on the same day, had searched for follow-ups of the source with the same result.
  - **Not searched:** Google Scholar and Zenodo's own search (both refuse automated access), House of Graphs (the site needs JavaScript and was not reached), OEIS (host not reachable; no
    integer sequence is claimed), MathSciNet, zbMATH, MathOverflow, theses other than the next one.
  - G. Boyer, "On Variations of Isolation in Graphs", thesis, Clemson University 2025: partly searched by a second agent (about 5/6 of the text, through a fetch tool): no packing number and no sun.
- **Sources opened** (2026-12-24):
  - The source, arXiv:2606.18172v1, page text through alphaXiv, all 20 pages.
  - R. Gómez, J. Gutiérrez, "Domination and packing in graphs", arXiv:2402.05088v2 (8 February 2024, the current arXiv version), all 12 pages. Theorem 6:
    gamma <= 3 rho for MOPs. Conjecture 3 (p. 11): gamma <= 2 rho for MOPs, with the sun as an example of equality. This version does **not** conjecture that the
    sun is the only example. The source says (p. 15) of the journal version, Discrete Math. 348 (2025) 114393: "it is observed that the
    sun graph of order 6 is an example where gamma/rho = 2, and they conjecture that this is the only such MOP". The journal
    version was **not read**, so that attribution rests on the source.
  - M. Bonamy, M. Csikós, A. Gujgiczer, Y. Yuditsky, "On graph classes with constant domination-packing ratio", arXiv:2503.05562v1, Theorem 1.9:
    gamma <= k rho for treewidth at most k. This proves Conjecture 3, and it does not discuss equality for MOPs.
  - Á. Dúcz, A. Gujgiczer, "Domination and packing in graphs", arXiv:2602.18402v1; W. Cames van Batenburg, "Domination-packing ratio for planar and unit disk
    graphs", arXiv:2607.13424v1; A. L. P. Vidal and others, "Domination versus packing in P5-free graphs and related classes", arXiv:2612.25776v1: read for these classes, nothing on A, B or C.
- **What is known:**
  - rho <= gamma and iota <= gamma always; gamma = rho for trees (Meir and Moon 1975, cited in all the papers above), so iota <= rho for trees; the source also proves
    this by a set that is both a packing and isolating (Theorem 2), and says that some MOPs have no such set (p. 6).
  - gamma <= 2 rho for graphs of treewidth at most 2 (Bonamy and others), so also iota <= 2 rho; both B and C improve the constant term by one, with one exception each.
  - The source notes (p. 15) that iota/rho is unbounded for chordal graphs, and that infinitely many 2-trees have gamma = 2 rho.
- **Open lead (2026-12-24):** a Zenodo item titled "Boundary states for isolation and domination in maximal outerplanar graphs" (record 24665874) was removed by Zenodo on
  18 Dec 2026 before it could be read. Its content is unknown; the title is close to this problem. GitHub repository, code and issue search found nothing on these statements.
- **Verdict:** open in the places listed, on 2026-12-24: the question behind A is asked in the source, and B is attributed there to Gómez and Gutiérrez as a conjecture. C was not
  found stated anywhere. A for K4-free chordal graphs, and not only MOPs, is this record's extension. No claim of novelty is made, because several required places
  could not be searched.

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
