# Graphs with no regular induced subgraph on six vertices: lower bounds for N_6 and N_{>=6}

- **Field:** combinatorics
- **Source:** P. W. Dyson, "Upper bounds for Ramsey numbers for regular induced subgraphs of
  order six", arXiv:2612.14762 (9 Dec 2026), data doi:10.5281/zenodo.24970318; the lower
  bounds are from P. W. Dyson and B. D. McKay, "Ramsey numbers for regular induced
  subgraphs", arXiv:2604.08215 (Apr 2026), Theorem 1.2 and Section 4.1.
- **Added:** 2026-12-21

## Statement

All graphs are finite, simple and undirected. A graph is *regular* if all its vertices have
the same degree; the empty graph (no edges) and the complete graph on any number of vertices
count as regular. For a graph G and a set S of vertices, G[S] is the induced subgraph.

- R_6(n): graphs on n vertices with no S, |S| = 6, such that G[S] is regular.
- R_{>=6}(n): graphs on n vertices with no S, |S| >= 6, such that G[S] is regular.
- N_6 = min{n : R_6(n) is empty}, N_{>=6} = min{n : R_{>=6}(n) is empty}.

Both classes are closed under induced subgraphs and under complementation (the complement of
a regular graph is regular). So a member of R_6(28) proves N_6 >= 29, and a member of
R_{>=6}(21) proves N_{>=6} >= 22. Known: 28 <= N_6 <= 52 and 21 <= N_{>=6} <= 29.

Targets of this problem: (a) an explicit graph in R_6(28); (b) an explicit graph in
R_{>=6}(21); failing that, (c) exhaustive statements about named classes of candidates
(which classes contain no member of R_6(28) or R_{>=6}(21)), each stated exactly.

## Literature check

- **Searches (2026-12-21):**
  - alphaXiv full text of arXiv:2612.14762 (Dyson) and arXiv:2604.08215 (Dyson-McKay):
    opened and read (definitions, lower-bound witnesses, search methods).
  - McKay's data page users.cecs.anu.edu.au/~bdm/data/ramsey.html (fetched through a fetch
    tool; direct download from this machine is refused by the proxy): section "Regular
    induced subgraphs" gives N_6 >= 28 with a sample of 8 graphs of order 27
    (regsub_eq6.27some.g6, fetched and stored here as `known_r6_27.g6`), N_{>=6} >= 21
    with a sample of 10^6 graphs of order 20 (not fetched), N_7 >= 71 (the page; the
    paper says 48).
  - Zenodo record 24970319 (= doi 10.5281/zenodo.24970318, v1.0.0, 9 Dec 2026) DATA.md
    preview: file eq6_6_6_n27_witness_only.g6 holds "16 (6,6)-graphs of R_eq6 of order 27
    (the lower bound 28 in the introduction)"; nothing of order 28 or of R_ge6 order 21.
  - DataCite, through a fetch tool: `query=regular induced subgraph&sort=-created` (top
    hits unrelated) and `query="regular induced" Ramsey&sort=-created`: arXiv:2612.14762,
    Zenodo 24970318/9, Zenodo 24787615/6, 24789592, 24846050 ("Certificates and verifiers
    for upper bounds on Ramsey numbers of regular induced subgraphs", the data of the
    hexagon paper below), arXiv:2604.08215. No lower-bound record.
  - hexagonmath.org/abs/2612.00338v2 (A. Freitas Ramos, D. Barros Hulak, R. J. G. B. de
    Queiroz): abstract read; upper bounds N_{>=6} <= 35, N_{>=7} <= 106 only.
  - erdosproblems.com/82 (fetched 2026-12-21): G(6) >= 21 (= N_{>=6}), no newer lower bound.
  - OEIS A394564 (N_k): "a(6)>=28 and a(7)>=71"; A394563 (N_{>=k}): "a(6)>=21 and
    a(7)>=30" (both last modified 21 Dec 2026, fetched).
  - WebSearch (extended) "regular induced subgraph order six lower bound N_6 28 vertices
    graph Dyson McKay 2026": the two papers, OEIS, GitHub TheodorNEngoy/six-people
    (README read: an unrefereed proposed upper bound N_6 <= 39, later 36, 12-14 Dec 2026,
    and a note on "the exact minimum counts at 28" of regular 6-sets when a 28th vertex is
    added to the 27-vertex examples, i.e. those examples do not extend), a Lean repository
    lean4human/...RegularInducedSubgraphsSuperlogarithmicGrowth (asymptotic claim),
    mirrors of arXiv:2612.14762. No graph of order 28 in R_6 or order 21 in R_{>=6}.
  - GitHub API access to pwdyson/regular_upper_bound is not enabled in this session; its
    README was not read.
- **Sources:**
  - Dyson and McKay, arXiv:2604.08215v1 (opened 2026-12-21). Theorem 1.2: N_5 = 21,
    N_{>=5} = 17, N_6 >= 28, N_{>=6} >= 21. Section 4.1: 16 graphs in R_6(27), 173 to 178
    edges, "all supergraphs of the lexicographic product C_5[C_5]"; 48,923,120 graphs in
    R_{>=6}(20), 86 to 104 edges, "none extend to 21 vertices". Methods for the lower
    bounds: delete one vertex (or more) and re-extend in all ways; single-edge
    add/remove/move and 2-switchings, keeping good graphs.
  - Dyson, arXiv:2612.14762v1 (opened 2026-12-21). Theorem 1.1: N_{>=6} <= 29, N_6 <= 52;
    N_6(5,6) = 27 (every K_5-free graph in R_6 without an independent 6-set has at most 26
    vertices), N_{>=6}(5,6) = 20; every degree of a graph in R_{>=6}(21) lies in [3, 17]
    (Theorem 8.1). Corollary 7.2: the 49,871,540 known graphs of R_{>=6}(20) miss 187 of
    the 127,740 with maximum degree 18, so that collection is incomplete. Section 13: "it
    is not known whether R_{>=6}(21) is empty".
  - Freitas Ramos et al., hexagon:2612.00338v2 (abstract read 2026-12-21).
- **What is known:** 28 <= N_6 <= 52 (lower: 16 explicit graphs of order 27; upper: Dyson)
  and 21 <= N_{>=6} <= 29 (lower: explicit graphs of order 20; upper: Dyson). The known
  order-27 and order-20 graphs do not extend by one vertex (Dyson-McKay).
- **Verdict:** open. Any member of R_6(28) or R_{>=6}(21) would be new. This problem
  reproduces the order-27 witnesses and records which candidate classes were exhausted.

## Target screen

- **Why this target:** finite cases of the Erdős-Fajtlowicz-Staton problem (Erdős
  problem #82), with fresh bounds from December 2026 and public witness data.
- **Best known and the gap:** N_6 in [28, 52], N_{>=6} in [21, 29]; the lower bounds rest
  on local searches around one family (supergraphs of C_5[C_5] for R_6).
- **What would count:** a graph in R_6(28) (N_6 >= 29) or in R_{>=6}(21) (N_{>=6} >= 22).
  Partial: exhaustive non-existence inside named classes (all Cayley graphs of each group of
  order 28 and 21; all one-vertex extensions of the known witnesses; all graphs of order 28
  containing C_5[C_5] as an induced subgraph), each with how it was checked.
- **First attack:** exhaust Cayley graphs of all groups of orders 21 and 28 (cheap and
  structurally different from the C_5[C_5] family), then SAT over the three extra vertices
  of a C_5[C_5]-based graph of order 28.

## Plan

1. `verify.py` decodes a graph6 string and checks every 6-set (for R_6) or every subset of
   size >= 6 (for R_{>=6}, by bitmask over all 2^n subsets for n <= 21) for regularity, in
   plain Python with integers. It never imports search code.
2. `cayley.c` (driven by `search.py`): all connection sets of all groups of orders 21, 27,
   28 (and small orders for calibration); report the largest order with a Cayley member.
3. SAT (CaDiCaL) on a fixed induced C_5[C_5] plus three free vertices for n = 28, and on each
   known order-27 witness plus one free vertex; UNSAT is computational evidence only (no
   certificate checked) unless a proof is checked.
4. Tabu / annealing on n = 28 (R_6) and n = 21 (R_{>=6}) from random and seeded starts.
