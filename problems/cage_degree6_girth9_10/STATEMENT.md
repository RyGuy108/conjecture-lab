# Cages n(6,9) and n(6,10): small 6-regular graphs of girth 9 and 10

- **Field:** math
- **Source:** cage problem; Table 2 of G. Exoo, J. Goedgebeur, J. Jooken, L. Stubbe, T. Van den
  Eede, arXiv:2511.07247 (2025, v3 2026); Exoo–Jajcay Dynamic Cage Survey (EJC DS16)
- **Added:** 2026-12-16

## Statement

A (k,g)-graph is a finite simple k-regular graph of girth g (length of a shortest cycle). The
cage number n(k,g) is the least number of vertices of a (k,g)-graph. Here k = 6 and g = 9, 10.
The task is upper bounds: an explicit (6,g)-graph on n vertices shows n(6,g) <= n. (A 6-regular
graph of girth >= g also gives n(6,g) <= n, since n(k,g) is nondecreasing in g (Erdős–Sachs),
but the witnesses here have girth exactly g.) Lower bounds are the Moore bounds plus one:
n(6,9) >= 938 and n(6,10) >= 1563. No Lean challenge.

## Literature check

- **Searches (2026-12-16):** arXiv abs and HTML of 2511.07247 (opened; PDF blocked by the proxy);
  web searches "new record cages 2025 2026", "cage problem degree 6 girth 9 upper bound",
  "voltage lift small regular graphs given girth 2026" (found 2511.07247, the EJC version
  v33i3p48, the Exoo–Jajcay survey, Araujo-Pardo et al. on mixed cages; nothing with a value for
  (6,9) or (6,10)); EJC page of the Dynamic Cage Survey DS16 (opened v3, 2013-07-26, listed as
  current). House of Graphs cage pages not opened.
- **Sources:** G. Exoo, J. Goedgebeur, J. Jooken, L. Stubbe, T. Van den Eede, "New small regular
  graphs of given girth: the cage problem and beyond", arXiv:2511.07247 (v3, 2026-11-30),
  Electron. J. Combin. 33(3) P48; read 2026-12-16. G. Exoo, R. Jajcay, "Dynamic Cage Survey",
  Electron. J. Combin. DS16 v3 (2013); read 2026-12-16.
- **What is known:** Table 2 of 2511.07247 lists (6,9): lower 938, upper "?"; (6,10): lower 1563,
  upper "?"; neighbours (6,8) = 312, (6,11) <= 7783 (new in that paper), (6,12) = 7812. The paper
  says "?" means a graph is known to exist but is orders of magnitude larger than the lower bound.
  DS16 Table 6, row k = 6, has entries only for g = 5..8 and 12 (g = 9, 10, 11 blank).
- **Verdict (2026-12-16):** open. Neither cell has a recorded upper bound of reasonable size, so any
  explicit graph of a few thousand vertices is a new entry. This problem adds such graphs.
- **Correction (2026-12-17):** the first check missed House of Graphs. Its cage meta-directory
  (houseofgraphs.org/meta-directory/cages, read 2026-12-17) lists n(6,9) <= 3420 and n(6,10) <= 4896
  (Saint, Nov 2026, Zenodo record 24522113) and n(6,9) <= 3422, n(6,10) <= 6250, n(6,11) <= 7780
  (Taghiyev, Nov 2026). House of Graphs records a first bound for an open cell only when the graph
  has at most 10,000 vertices. So both cells were filled before this problem was added, and the
  graphs here (3960, 6480) are not records. Other degree 7 and 8 cells were also filled there in
  Nov 2026 (Stubbe, Jooken, Taghiyev), so cages are a crowded target right now.

## Target screen

- **Why this target:** two empty cells in the current cage table, next to cells the 2025 search
  filled; easy to state, exact to check, and tracked by the community (Exoo–Jajcay survey, House
  of Graphs).
- **Best known and the gap:** no recorded upper bound; lower bounds 938 and 1563.
- **What would count:** any explicit 6-regular graph of girth 9 (resp. 10) gives a first recorded
  upper bound; smaller graphs improve it. Exact values are out of reach.
- **First attack:** Cayley graphs Cay(G, {x1^±1, x2^±1, x3^±1}) of groups of order 1000–8000
  (SL(2,q), PSL(2,q), times a cyclic factor), with random generators; girth of a Cayley graph is
  read off a BFS from the identity. Later: voltage lifts with local search, as in 2511.07247.

## Plan

search.py (with C helpers) samples generator triples and keeps those whose Cayley graph has
girth >= g. result.json records each graph compactly as its group and generators. verify.py
rebuilds the graph independently from that description (group closure by BFS from the
identity, plain integer arithmetic), and checks: generators and inverses are six distinct
non-identity elements, the vertex count, simplicity, 6-regularity, connectivity, and the girth
by BFS from every vertex.
