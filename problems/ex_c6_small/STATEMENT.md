# Turán numbers ex(n, C6) for n = 38..41: beat the known lower bounds

- **Field:** math (extremal graph theory)
- **Source:** N. Afzaly and B. D. McKay, table of extremal C6-free graphs on B. McKay's
  extremal-graph data page, https://users.cecs.anu.edu.au/~bdm/data/extremal.html
- **Added:** 2026-12-18

## Statement

ex(n, C6) is the largest number of edges in a simple graph on n vertices with no cycle of
length 6 as a subgraph (not necessarily induced; triangles, 4-cycles and 5-cycles are allowed).

Target question: is ex(n, C6) larger than the best known lower bound for some
n in {38, 39, 40, 41}, that is, is there a C6-free graph with at least 99, 102, 106 or 109
edges on 38, 39, 40 or 41 vertices?

What a record here shows: explicit C6-free graphs (edge lists in result.json), each giving
ex(n, C6) >= its number of edges. verify.py re-checks simplicity, the edge count and the
absence of a 6-cycle by brute force.

## Literature check

- **Searches (2026-12-18):**
  - Web search "McKay extremal graphs C6-free maximum edges table" and "Afzaly McKay extremal
    graphs without 6-cycles C6-free n=38 41": found McKay's data page; nothing else with
    small-n values.
  - Web search (extended) `"C6-free" graphs maximum number of edges small order computer
    search lower bound 2025 OR 2026`: asymptotic papers (arXiv:2609.10003), C6 saturation
    work (GitHub FlareZ123/sniper issues on sat(n, C6)), nothing on ex(n, C6) at n = 38..41.
  - alphaXiv search "Extremal number ex(n, C6) for small n: exact values and computational
    lower bounds": arXiv:2609.10003 (asymptotic upper bound), 2108.03910 (saturation),
    2607.03856 (generalized Turán), hypercube and C4 papers. No small-n table.
  - GitHub: repository search "C6-free extremal" and "turan number C6 graphs" (no hits);
    code search "c6_n38e98" (one hit, an index of graph catalogue names in
    KiringYJ/agent-workbench, no new graphs); issue search `"C6-free"` and `"ex(n,C6)"`
    (no work on ex(n, C6) for n = 38..41).
  - Not searched: MathSciNet and zbMATH (no access), Google Scholar.
- **Sources:**
  - B. D. McKay, "Extremal graphs" data page, section on C6-free graphs (credited to
    N. Afzaly and B. D. McKay), https://users.cecs.anu.edu.au/~bdm/data/extremal.html, read
    2026-12-18 through a web fetch (stored copy dated 2026-12-08). The graph files themselves
    (c6_n38e98.maybe.s6 and so on) could not be downloaded from this machine.
  - arXiv:2609.10003, "An Improved Upper Bound for the Turán Number of the Hexagon" (Sept 2026):
    title and abstract only; asymptotic, no small-n values.
- **What is known:** ex(n, C6) is known exactly for n <= 37 (for example 89, 92, 95 at
  n = 35, 36, 37), with all extremal graphs for n <= 35. For n = 38, 39, 40, 41 the page lists
  lower bounds 98, 101, 105, 108 ("maybe" files), with at least 258, 292, 7, 10 graphs, and
  says the authors are confident these are all the extremal graphs. No upper bounds are given
  for n >= 38. The search method is not described.
- **Verdict:** open. A C6-free graph with more edges than the listed bound at any of
  n = 38..41 would be new. This problem first reproduces the four lower bounds independently.

## Target screen

- **Why this target:** a small finite table with four open entries and no recent activity
  found; the extremal structures are dense blocks of K4s and K5s, so large-neighbourhood local
  search is plausible.
- **Best known and the gap:** ex(n, C6) >= 98, 101, 105, 108 for n = 38..41 (lower bounds
  only). The trivial averaging bound ex(n) <= floor(n * ex(n-1) / (n-2)) gives
  ex(38, C6) <= 100.
- **What would count:** a C6-free graph with 99 / 102 / 106 / 109 edges on 38 / 39 / 40 / 41
  vertices (new). Partial: independent reproductions of the four bounds, and recorded search
  effort with no improvement.
- **First attack:** simulated annealing on edges minus a penalty per 6-cycle, plus a one-vertex
  extension step (a new vertex can join a set S iff no two members of S are joined by a simple
  path of length 4, so the best extension is a maximum independent set), and an iterated local
  search that re-inserts one vertex at a time optimally.

## Plan

Search with c6_anneal.c and c6_lns.c (see search.py). Record witnesses as edge lists in
result.json; verify.py re-checks each with a separate brute-force 6-cycle test.
