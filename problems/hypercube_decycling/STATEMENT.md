# Decycling number of the hypercube Q_n for n = 9..13

- **Field:** combinatorics
- **Source:** D. A. Pike, "Decycling hypercubes", Graphs Combin. 19 (2003) 547-550,
  doi:10.1007/s00373-003-0529-9; bounds tabulated in Y. Zou, "Decycling and dominating cubes
  and grids", PhD thesis, Memorial University of Newfoundland, 2006, Table 2.2
- **Added:** 2026-12-21

## Statement

Q_n is the graph on {0,1}^n (vertices written as integers 0 <= v < 2^n) with u ~ v when u
and v differ in exactly one bit. A set D of vertices is *decycling* if Q_n - D has no cycle,
that is, the subgraph induced by F = V(Q_n) \ D is a forest. The decycling number ∇(Q_n) is
the least |D| over decycling sets; equivalently ∇(Q_n) = 2^n - f(Q_n), where the forest
number f(Q_n) is the largest order of an induced forest.

An upper bound ∇(Q_n) <= 2^n - k is proved by an explicit set F of k vertices whose induced
subgraph is acyclic, which holds exactly when e(Q_n[F]) = |F| - c(Q_n[F]) (edges = vertices
minus components).

Targets: n = 9..12 (and 13 if cheap), where ∇(Q_n) is not known. Pike's upper bound is
∇(Q_n) <= 2^{n-1} - A(n,4), with A(n,4) the largest binary code of length n and minimum
distance 4; equality holds if and only if some minimum decycling set is independent. So an
induced forest larger than 2^{n-1} + A(n,4) would improve the upper bound, and would have to
come from a non-independent decycling set.

No Lean challenge: the claims here are explicit finite witnesses checked by verify.py.

## Literature check

- **Searches (2026-12-21):**
  - WebSearch (extended) "decycling number hypercube Q_9 Q_10 new upper bound induced
    forest": Pike's paper (Springer page), Bau-Beineke survey (arXiv:math/0703544), the
    Bau-Beineke AJC paper, Hertz's JGAA paper, "Decycling cubes and grids" (ResearchGate),
    random regular graphs, unrelated items. No improvement on Pike's bounds.
  - WebSearch ""decycling" hypercube Pike bound improved "non-independent" OR "Q_9" ...
    2024 OR 2025 OR 2026": survey, Ghalavand-Klavžar-Yang (arXiv:2501.06902), cubic graphs
    (arXiv:2309.11606), unrelated hypercube papers. Nothing on Q_9..Q_13.
  - WebSearch ""feedback vertex set" hypercube Focardi Luccio Peleg bounds largest induced
    forest n-cube oeis": dblp record of Focardi-Luccio-Peleg (IPL 2000), arXiv:2501.05145
    (balanced bipartite graphs; mentions hypercubes only in passing), Gunderson et al.
    arXiv:2301.05207, Hertz JGAA. No new hypercube values.
  - OpenAlex: works citing Pike's paper (doi:10.1007/s00373-003-0529-9), 19 results, newest
    Gunderson-Meagher-Morris-Pantangi 2023 (opened: hypercubes only cited in the
    introduction), Bossard (tori, 2021), Hertz 2021 (JGAA, opened), Cary 2020, Mynhardt-
    Wodlinger 2020, Zou 2006 thesis. None beats Pike for n = 9..13.
  - DataCite API (through a fetch tool; curl to api.datacite.org is blocked here), queries
    "decycling hypercube" (2 records, both a Zenodo note on f(G) >= 2 rad(G) - 1, not about
    Q_n) and ""decycling" OR "feedback vertex" hypercube" (21 records seen, Zenodo items on
    Q_4, Q_5 and unrelated topics; none on decycling Q_n for n >= 9).
  - GitHub (`gh search repos`): "decycling hypercube", "feedback vertex set hypercube",
    "induced forest hypercube": nothing; "decycling number": two repositories
    (random-graph decycling; generic algorithms), nothing on hypercubes.
  - Leaps in Bounds and zerothesis.com were not opened; they list Ramsey-type numbers and
    the searches above returned nothing from them for this problem.
- **Sources:**
  - D. A. Pike, Decycling hypercubes, Graphs Combin. 19 (2003) 547-550. Springer abstract
    page opened 2026-12-21 (full text paywalled): improved bounds, and equality with the
    code bound iff a minimum decycling set is independent (the abstract prints
    "2^n − 1 − A(n,4)"; the thesis below states it as 2^{n-1} − A(n,4), which is the form that
    matches every value).
  - Y. Zou, PhD thesis, MUN 2006 (https://research.library.mun.ca/10042/1/Zou_Yubo.pdf),
    opened 2026-12-21 (OCR text): Table 2.1 gives ∇(Q_n) = 0, 1, 3, 6, 14, 28, 56, 112 for
    n = 1..8 (Beineke-Vandell); Table 2.2 gives for n = 9..13 the lower bounds
    224(225){226}, 448(456){457}, 896(922){923}, 1782(1862){1863}, 3584(3755){3756} and upper
    bounds {236}[240](237)312, {472}[483](493)606, {952}[972](1005)1184,
    {1904}[1954](2029)2224, {3840}[3925](4077)4680, where {} marks Pike, () Bau-Beineke,
    [] another source, unmarked Beineke-Vandell.
  - S. Bau, L. W. Beineke, The decycling number of graphs, arXiv:math/0703544 (AJC 25
    (2002)), opened 2026-12-21: n <= 8 values; ∇(Q_n) >= 2^{n-1} - (2^{n-1}-1)/(n-1);
    225 <= ∇(Q_9) <= 237 etc.
  - A. Hertz, Decycling bipartite graphs, J. Graph Algorithms Appl. 25 (2021),
    doi:10.7155/jgaa.00567, opened 2026-12-21: "The decycling number of Q_n is known for
    n <= 8"; Table 4 lists lower bounds 225, 456, 922, 1862, 3755 and Pike's upper bounds
    236, 472, 952, 1904, 3840 for n = 9..13; its CliqueSearch heuristic matches Pike's upper
    bounds but restricts the decycling set to one side of the bipartition, so it cannot
    beat them.
  - A. Ghalavand, S. Klavžar, N. Yang, arXiv:2501.06902 (abstract opened 2026-12-21):
    products of trees; nothing on Q_n values.
  - Gunderson, Meagher, Morris, Pantangi, arXiv:2301.05207 (opened 2026-12-21): hypercubes
    only cited.
  - Focardi, Luccio, Peleg, Feedback vertex set in hypercubes, Inform. Process. Lett. 76
    (2000): only the dblp record was seen (not opened); repeated from the survey and
    Zou's thesis as an asymptotic result.
- **What is known:** exact for n <= 8 (Beineke-Vandell 1996), where Pike's bound is
  attained. For n = 9..13: Pike's upper bounds 2^{n-1} - A(n,4) with A(9,4) = 20,
  A(10,4) = 40, A(11,4) = 72, A(12,4) = 144, A(13,4) = 256 give 236, 472, 952, 1904, 3840,
  i.e. induced forests of 276, 552, 1096, 2192, 4352 vertices. Lower bounds 226, 457, 923,
  1863, 3756 (Pike, as tabulated by Zou; Hertz quotes the weaker 225, 456, 922, 1862, 3755).
  No improvement on the upper bounds was found in any search above.
- **Verdict:** open for n >= 9. This problem reproduces Pike's upper bounds with explicit
  forests and looks for larger induced forests, which would be new upper bounds.

## Target screen

- **Why this target:** a finite-case table entry (Zou's Table 2.2, Hertz's Table 4) open
  since 2003, with a clear mechanism for improvement: Pike's bound is attained only by
  independent decycling sets, and only one-sided searches (Hertz) have been reported.
- **Best known and the gap:** 226 <= ∇(Q_9) <= 236, 457..472, 923..952, 1863..1904,
  3756..3840 for n = 9..13.
- **What would count:** an induced forest in Q_n with more than 2^{n-1} + A(n,4) vertices for
  some n in 9..13 (a new upper bound). Explicit forests that only match Pike's bound are
  reproductions. A lower-bound improvement is out of scope.
- **First attack:** with F a forest, D its complement and c the number of trees,
  n|D| - 2e(D) = (n-2)|F| + 2c, so |F| = (n 2^{n-1} - e(D) - c)/(n-1). Pike's forest at
  n = 9 has e(D) = 0 and c = 96 (20 stars and 76 isolated vertices), so a forest of 277
  needs e(D) + c <= 88: fewer, larger trees bought with a few edges inside D. Search by
  annealing over induced forests (insert a vertex, delete conflicting neighbours), seeded
  from Pike's construction, on Q_9 and on quotient Cayley graphs Q_n / T for larger n
  (a forest in the quotient lifts to a forest of |T| times the size in Q_n).

## Plan

search.c anneals induced forests in Q_n or in a quotient Cayley graph Cay(F_2^m, S) with
|S| = n generators; search.py drives it and writes witnesses (lifted to Q_n) as JSON with
n, the claimed size, and the sorted vertex list. verify.py re-checks a witness with plain
Python: distinct vertices in range, size as claimed, and no cycle (union-find over every
induced edge, failing on the first edge inside one component). Lean is not used.
