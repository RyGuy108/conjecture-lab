# Smallest planar graph that is not 4-choosable (beat Mirzakhani's 63)

- **Field:** math
- **Source:** M. Mirzakhani, "A small non-4-choosable planar graph", Bull. Inst. Combin. Appl.
  17 (1996) 15-18; the question "what is the fewest vertices of a planar graph that is not
  4-choosable?" is repeated in arXiv:1709.07540 and in the AAAI 2026 paper below.
- **Added:** 2026-12-18

## Statement

A graph G is k-choosable if for every assignment of lists L(v) of k colours to its vertices
there is a proper colouring with c(v) in L(v) for every v. Voigt (1993) showed some planar
graphs are not 4-choosable; Mirzakhani (1996) gave one with 63 vertices. Let N be the least
number of vertices of a planar graph that is not 4-choosable. Known: 27 <= N <= 63.

Target: a planar graph on at most 62 vertices with a 4-list assignment that has no proper list
colouring (N <= 62), or a stated special case: no such graph inside a named construction family.

## Literature check

- **Searches:** 2026-12-18. alphaXiv `discover_papers` with keywords "not 4-choosable",
  "planar graph", "Mirzakhani" and the question "smallest planar graph that is not
  4-choosable; has anyone found one with fewer than 63 vertices": no paper improving 63.
  Web search "smallest non-4-choosable planar graph", "Mirzakhani 63 vertices 4-choosable",
  "planar graph not 4-choosable fewer than 63 vertices": the AAAI 2026 paper and the Maple
  `MirzakhaniGraph` page, nothing smaller. OEIS not searched (no sequence indexed by this
  number as far as we know). OpenAlex not searched (its connection had lapsed in this session).
  Refreshed 2026-12-20: alphaXiv `discover_papers` with keywords "not 4-choosable", "planar
  graph", "Mirzakhani" (recency first): nothing improving 63. Web search "smallest
  non-4-choosable planar graph fewer than 63 vertices 2026": the AAAI 2026 paper, Martin's
  arXiv note, the dynamic survey and Seka's 2026 thesis (below), nothing smaller. OpenAlex
  again not searched (connection still lapsed).
  Refreshed 2026-12-23: alphaXiv `discover_papers` with keywords "non-4-choosable", "planar",
  "list coloring", "Combinatorial Nullstellensatz" (question: computer searches for small planar
  graphs that are not 4-choosable, or near-triangulations with 3-lists outside and 4-lists inside
  that are not colourable); web search "non-4-choosable planar graph construction smaller forcing
  gadget lower bound apex 4-choosable Mirzakhani improvement 2025 2026". Nothing on forcing
  disks or on lower bounds for the apex construction; nothing improving 63.
  Refreshed 2026-12-23 by the reviewer (account D): alphaXiv `discover_papers` (non-4-choosable
  planar graph, Mirzakhani, precolored vertex, Combinatorial Nullstellensatz, near-triangulation);
  web searches "planar graph not 4-choosable smallest precolored vertex lists of size 4 Mirzakhani
  gadget 17 vertices", "near-triangulation outer cycle lists size 3 inner vertices lists size 4
  not colorable smallest" (no results) and "Mirzakhani 63 vertices non-4-choosable planar graph
  smaller OR improved OR lower bound" since June 2026; `gh search repos "non-4-choosable planar"`
  and `gh search code "Mirzakhani choosable nullstellensatz"` (no results). Nothing below 63 and
  nothing on planar graphs with one precoloured vertex and 4-lists. Martin's note re-opened
  (HTML, v3). The AAAI paper's page refused automated access, so only its abstract was read.
- **Sources:**
  - M. Mirzakhani, "A small non-4-choosable planar graph", Bull. Inst. Combin. Appl. 17 (1996)
    15-18. Read 2026-12-23 as a preprint scan of 5 pages, from the page images; its pages are not
    matched to the journal's, so the numbers here are the scan's own.
    - p. 1: a planar graph with 63 vertices that is 3-colourable and not 4-choosable. It recalls
      Voigt's example with 238 vertices and her question whether that is the smallest.
    - p. 2, Figure 1 and Proposition: a block H with 17 vertices, 12 outer ones with lists of size 3
      and 5 inner ones with list 1234, that has no list colouring. Four disjoint copies and one
      vertex with list {5,6,7,8}, joined to every outer vertex, give a graph with 69 vertices.
    - pp. 3-4: 63 vertices, by letting 6 vertices of the copies overlap; the figure on p. 4 shows
      the graph with its lists, the apex list being 2345.
    - p. 5: thanks S. Akbari for introducing the problem; credits Roya Beheshti for going from 81 to
      69 vertices, and Beheshti, M. Mahdian and M. R. Salavatipour, who independently reduced the
      number to 63. It also answers Problem 2.13 of Jensen and Toft's book.
    - It does not say that 17 is the least size of a block, nor that small planar graphs are
      4-choosable. So it is not prior art for the 17-vertex theorem or for "no forcing disk with at
      most 16 vertices" (RESULT.md, items 2 to 4).
  - W. J. Martin, "On an early paper of Maryam Mirzakhani", arXiv:1709.07540 v3 (Jan 2026).
    Opened 2026-12-18 and 2026-12-23: apex with list {1,2,3,4}, four 17-vertex blocks, consecutive
    blocks share two vertices, 1 + 4*17 - 3*2 = 63; it says that the lists in its figure are slightly
    modified. (Until 2026-12-23 this file gave a wrong author initial and title.)
  - "Graph Choosability via SAT: Beyond the Nullstellensatz", AAAI 2026 (ojs.aaai.org,
    article 38441). Opened 2026-12-18: "We were unable to improve Mirzakhani's 63-vertex
    graph"; cites Nelsen for "every planar graph on at most 24 vertices is 4-choosable" and
    shows the smallest 4-NS-oblivious planar graph has 27 vertices (and is 4-choosable), so
    every planar graph on at most 26 vertices is 4-choosable.
  - Maple `GraphTheory:-SpecialGraphs:-MirzakhaniGraph` help page, opened 2026-12-18:
    63 vertices, 183 edges (a triangulation), chromatic number 3.
  - D. Seka, "Enumerating Graphs with respect to their Choosability", diploma thesis, TU Wien,
    15 May 2026 (repositum.tuwien.at, handle 20.500.12708/228822). Opened 2026-12-20 (first
    100,000 characters): its chapter 6 is the AAAI 2026 paper; it generates the triangulations
    with minimum degree 4 with plantri to search for 4-NS-oblivious graphs, and states "We were
    unable to improve Mirzakhani's 63-vertex graph". No forcing-disk search like ours.
  - The list-colouring survey arXiv:2606.31702 still states 63 as the record (cited by the
    lab's re-evaluation note of 2026-12-18; not re-opened here).
- **What is known:** 27 <= N <= 63 (lower: Nelsen plus the AAAI 2026 Nullstellensatz result;
  upper: Mirzakhani). The AAAI 2026 SAT search tried to beat 63 and failed.
- **Verdict:** open. This problem adds a checked graph with 63 vertices built from Mirzakhani's
  block, an independent checker that also accepts her own graph, and negative results on smaller
  blocks (RESULT.md). Nothing below 63 is claimed. The full text of the AAAI 2026 paper is still
  unread, MathSciNet was not searched, and no independent novelty review has passed.

## Target screen

- **Why this target:** a named open question with a 30-year-old record, in graph theory (the
  lab's current focus), small enough that exact search in a restricted family is feasible.
- **Best known and the gap:** 27 <= N <= 63.
- **What would count:** any non-4-choosable planar graph on <= 62 vertices (checked by
  verify.py). Partial: a proof that Mirzakhani's apex construction cannot be shortened within
  a precisely stated family of forcing pieces.
- **First attack:** keep Mirzakhani's apex scheme and look for a smaller forcing piece
  ("gadget"); see Plan.

## Plan

Apex scheme: an apex z with list {1,2,3,4}; for each colour c a disk B_c, every boundary
vertex adjacent to z, whose lists (boundary lists minus c) admit no colouring. When the four
disks are distinct and glued round z as in Mirzakhani's graph, each disk added shares at most
2 vertices with the earlier ones (an edge of the link of z), so n >= 1 + sum |B_c| - 6.
Beating 63 this way needs some gadget with at most 16 vertices (Mirzakhani's has 17).

Gadget search: within block c the palette is the other 4 colours; boundary vertices forbid one
palette colour, interior vertices get the whole palette. A gadget is then a near-triangulated
disk Q plus a choice f of one forbidden colour per boundary vertex such that every proper
4-colouring of Q uses f(v) on some boundary vertex v (a hitting-set problem over the boundary
restrictions of all 4-colourings). `gadget_search/gadget.c` enumerates the boundary
restrictions and searches f with symmetry breaking and a counting bound.

verify.py re-checks any recorded graph exactly (planarity via an explicit sphere
triangulation, then per apex colour an exhaustive list-colouring search of the block). Lean:
not attempted.
