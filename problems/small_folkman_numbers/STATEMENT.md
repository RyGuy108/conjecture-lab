# Small Folkman numbers for arrowing K2 and K3

- **Field:** math (Ramsey theory)
- **Source:** Z. R. Hassan, S. Radziszowski and S. Van Overberghe, "On Small Folkman Graphs
  Arrowing K2 or K3", arXiv:2605.16542 (May 2026).
- **Added:** 2026-12-13

## Statement

For graphs G, H and integers a_1, ..., a_r: G →v (a_1, ..., a_r) means every colouring of
V(G) with r colours has, for some i, a K_{a_i} in colour i; G →e (a_1, ..., a_r) is the same
for colourings of E(G). The vertex Folkman number Fv(a_1, ..., a_r; H) is the fewest vertices
of an H-free graph G with G →v (a_1, ..., a_r); Fe is the edge version. **Target (one cell at
a time):** a smaller witness graph, or a higher certified lower bound, for any entry of the
tables in arXiv:2605.16542 that is not yet exact; or an answer to its Problem 1 (does
Fe(3,3; P2 ∪ P3) exist?).

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "edge Folkman number Fe(3,3;4) upper bound 786 new 2025 2026": found
    arXiv:1904.01937 and arXiv:1609.03468 (21 ≤ Fe(3,3;4) ≤ 786 still stands).
  - WebSearch "Exoo graph G127 Folkman arrows (3,3) SAT decided 2025 2026": found
    arXiv:2605.16542; no decision of G127.
  - WebSearch "Folkman number Fv(3,3;J4) OR Fv(3,3;C4) new bound after Hassan Radziszowski
    Van Overberghe 2026": nothing later than arXiv:2605.16542.
  - Refresh, 2026-12-13 (account B, session c4-j4-structured): WebSearch "Hassan Radziszowski
    Van Overberghe On Small Folkman Graphs Arrowing K2 or K3" found arXiv:2605.16542 and the
    RIT pages; WebSearch "vertex Folkman number Fv(3,3;C4) OR Fv(3,3;J4) bound 2026" found
    arXiv:2110.03121 and older Folkman papers, nothing newer than arXiv:2605.16542; WebSearch
    "smallest non-2-colorable 3-uniform hypergraph girth 5 property B" and "girth five
    3-uniform hypergraph not 2-colorable small example" found general Property B papers
    (arXiv:2303.03803, arXiv:2512.24850) but no small girth-5 non-2-colourable triple system
    that would bound Fv(3,3;C4).
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - Hassan, Radziszowski, Van Overberghe, arXiv:2605.16542, 15 May 2026. Tables of vertex and
    edge Folkman numbers for arrowing K2 and K3 with up to four colours, avoiding K4 to K6,
    J4 to J6 (K_n minus an edge), C4 and W5. Exact values include Fv(3,3;J5) = 11 and
    Fe(3,3;J6) = 11. Gaps include 24 ≤ Fv(3,3;J4) ≤ 45 and 30 ≤ Fv(3,3;C4) ≤ 63; also
    Fe(3,3;W5) ≤ 64 and Fe(3,3;J5) ≤ 43. They show Fe(3,3;W5) exists and that
    Fe(3,3;4) ≤ Fe(3,3;P2 ∪ P3). Tools: nauty geng with pre-filters, backtracking for vertex
    arrowing, SAT (kissat, glucose) for edge arrowing, semi-polycirculant and locally linear
    graph generators. Code on GitHub.
  - "On the independence number of (3,3)-Ramsey graphs and the Folkman number Fe(3,3;4)",
    arXiv:1904.01937: raises the lower bound to Fe(3,3;4) ≥ 21; the upper bound 786 is from
    Lange, Radziszowski and Xu (2014, cited there). Its longest step took about 4 months on a PC.
  - arXiv:2605.16542 again (2026-12-13, refresh): definitions as used here (H-free = no
    subgraph isomorphic to H; J4 = K4 minus an edge). Fv(3,3;J4) ≤ 45 is the vertex-transitive,
    locally linear graph HoG 51236, found by the semi-polycirculant generator with blocks
    [15,15,15]; all vertex-transitive graphs up to order 47 were checked (only that one arrows)
    and all polycirculants with at most 4 equal blocks and independence number below 11. The lower
    bound 24 comes from generating all maximal locally linear graphs on 23 vertices (Table 1
    prints 23; Section 4.5 derives 24). Fv(3,3;C4) ≤ 63 is G8 (HoG 51177): vertices
    F_8^2 minus 0, (x1,y1) ~ (x2,y2) iff x1 y2 + x2 y1 = 1; every vertex-deleted subgraph fails
    to arrow; the lower bound 30 comes from all C4-free maximal locally linear graphs on 29
    vertices. The fetch summary reports no broad search of C4-free graphs on 30 to 62 vertices.
  - Hassan, Jiang, Narváez, Radziszowski, Xu, "On Some Generalized Vertex Folkman Numbers",
    arXiv:2110.03121 (v3 2022), abstract page read 2026-12-13: Fv(3,3;J4) ≤ 135 by a J4-free
    process (superseded by 45), Fv(2,3;J4) = 14, Fv(2^4;J4) = 15, 22 ≤ Fv(2^5;J4) ≤ 25.
- **What is known:** the tables above. Fe(3,3;4) itself is out of reach for this lab.
- **Verdict:** open cells. This record reproduces Fv(3,3;C4) ≤ 63 and Fv(3,3;J4) ≤ 45 with
  exhaustive checks and records negative structured searches (RESULT.md); nothing new yet.

## Target screen

- **Why this target:** fresh tables with wide gaps, an expert group's code to start from,
  and witnesses that are cheap to check.
- **Best known and the gap:** per cell; the widest are Fv(3,3;J4) (24 to 45) and Fv(3,3;C4)
  (30 to 63).
- **What would count:** any table entry tightened, or Problem 1 answered. Partial: reproduced
  table values, and recorded negative searches by graph family and order.
- **First attack:** rerun the paper's circulant and semi-polycirculant generators one or two
  orders beyond where they stopped, on the J4- and C4-free vertex cells, where arrowing is a
  cheap backtracking check.

## Plan

search.py generates H-free candidates and tests arrowing. A witness goes to result.json as an
edge list with H and (a_1, ..., a_r). verify.py checks H-freeness by brute force over vertex
subsets, checks vertex arrowing by exhaustive search for small graphs, and accepts edge
arrowing only from a DRAT or LRAT certificate for the no-monochromatic-triangle CNF.
