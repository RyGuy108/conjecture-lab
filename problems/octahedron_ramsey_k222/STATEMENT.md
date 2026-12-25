# Two-colour Ramsey number of the octahedron K_{2,2,2}

- **Field:** math (graph Ramsey theory)
- **Source:** S. P. Radziszowski, "Small Ramsey Numbers", Electron. J. Combin. Dynamic Survey
  DS1.18 (24 Apr 2026), item 5.13: 30 <= R(K_{2,2,2}, K_{2,2,2}) <= 31.
- **Added:** 2026-12-21

## Statement

The octahedron K_{2,2,2} is the complete tripartite graph with three parts of size 2
(6 vertices, 12 edges); equivalently K_6 minus a perfect matching. A copy of K_{2,2,2} in a
graph G is a set of 6 distinct vertices split into three pairs {a,a'}, {b,b'}, {c,c'} such
that every pair of vertices from different pairs is an edge of G (12 edges). Copies are
subgraphs, not induced: edges inside a pair are unconstrained.

R(K_{2,2,2}, K_{2,2,2}) is the least N such that every red/blue colouring of the edges of
K_N has a red copy or a blue copy of K_{2,2,2}.

Target question: is there a red/blue colouring of K_30 with no monochromatic K_{2,2,2}?
If yes, R = 31; if no, R = 30. More generally, a colouring of K_n with no monochromatic
K_{2,2,2} proves R >= n + 1.

What a record here shows: a colouring of K_n (the red adjacency matrix; every other pair is
blue) such that neither colour class contains K_{2,2,2}. verify.py re-checks this by
exhaustive search over pairs and prints the implied lower bound n + 1.

## Literature check

- **Searches (2026-12-21):**
  - Web search "Ramsey number octahedron K_{2,2,2} two colour": found DS1 revisions (rev 4,
    6, 8, 11, 18), Harborth-Mengersen "Ramsey numbers in octahedron graphs" (a different
    notion: colourings of the host graph O_n = K_2n - nK_2), and unrelated lecture notes.
  - DS1 rev 18 (cs.rit.edu/~spr/ElJC/ejcram18.pdf, read through the fetch service; direct
    download is blocked here): every K_{2,2,2} mention. Item 5.13 gives
    "30 <= R(K2,2,2, K2,2,2) <= 31 ... [HaKr2, LidP]"; items 3.3.1(i) and 5.5 give
    R(K_{1,4}, K_{2,2,2}) = 11 [GuSL]. No R(K_{2,2,2}, K_n) entry.
  - Web search for Lidicky-Pfender SDP + octahedron: arXiv:1704.03592.
  - Web search "R(K_{2,2,2}" / octahedron Ramsey 30 31 circulant Harborth Krause: found
    arXiv:2608.18769 (circulant IP, only R(m,n)) and other classical-Ramsey papers; nothing
    on K_{2,2,2}.
  - Web search (extended) "octahedron K_{2,2,2} Ramsey ... 2025 OR 2026 arXiv": K_{2,n} vs
    cycles papers, odd Ramsey numbers of multipartite graphs; nothing on this cell.
  - alphaXiv discover (octahedron, K_{2,2,2}, Ramsey number): 2026 papers on K_{1,4} vs
    K_{m,n}, Petersen, wheels, R(K_5, K_5-e), r(4,t); none on the octahedron.
  - OpenAlex "octahedron Ramsey number K2,2,2": one hit, Harborth-Mengersen 2001 (host
    graph notion, not this cell).
  - DataCite (Zenodo etc.) `octahedron Ramsey` and `"K_{2,2,2}" OR "K2,2,2" OR octahedral
    Ramsey` (first 25 records each, newest 21 Dec 2026): book Ramsey, R(5,5) Lean, Folkman,
    and B. Quintero, "Turán and multicolour Ramsey bounds for suspensions of even cycles"
    (doi:10.5281/zenodo.25501828, 21 Dec 2026; abstract read: asymptotic hypergraph results
    for suspensions of C_6, C_10, no octahedron value). Nothing on this cell.
  - Leaps in Bounds (leapsinbounds.org, family list and Ramsey constants page): no K_{2,2,2}
    entry. zerothesis.com: no K_{2,2,2} challenge (only classical R(k,l) lower bounds).
  - GitHub `gh search repos "octahedron ramsey"`, `"K222 ramsey"`: nothing. Code search
    `"K_{2,2,2}" ramsey`: elder-plinius/V3R1T4S known-unknowns note "Octahedron Ramsey
    number: is R(K_{2,2,2}, K_{2,2,2}) 30 or 31?" (snippet read: restates DS1 5.13, no
    attempt); google-deepmind/formal-conjectures ErdosProblems/579.lean (Ramsey-Turán, not
    this cell); plasma-ai/erdos wiki (size-linearity, not this cell).
- **Searches (2026-12-23, account D):** nothing newer than 30..31, and no earlier symmetry,
  circulant or SAT screen of K_30 or K_29 for this cell.
  - Web: `"octahedron" Ramsey number R(K_{2,2,2},K_{2,2,2}) 30 31`; `K_{2,2,2}-free 2-coloring
    K_29 K_30 circulant SAT search Ramsey octahedron symmetry 2025 2026`; `Ramsey number of the
    octahedron "30" Paley graph 29 K_{2,2,2}`; `Harborth Krause "Distance Ramsey numbers"
    Utilitas Mathematica 70 2006 octahedron`. The DS1 page lists no revision after 18.
  - OpenAlex full text since 2015, `Ramsey AND (octahedron OR "K_{2,2,2}" OR "K(2,2,2)")`: 289
    hits, only the first 30 titles read; and the titles of 41 works since 2021 that cite Lidický
    and Pfender. alphaXiv discover (Ramsey number, octahedron, K_{2,2,2}, since 2021); OEIS
    `octahedron ramsey`; GitHub repositories `octahedron ramsey`, `K222 ramsey`: nothing.
  - The V3R1T4S note found on 2026-12-21 is a public list of open tasks. It names "no circulant,
    2-block or 3-block polycirculant graph on 30 vertices works" as a partial goal, so others may
    be working on such screens.
  - Not read: the expanded version of Lidický and Pfender, SIAM Review 68 (2026) 385-403,
    doi:10.1137/25M1827554 (the site refused the fetch), and the full text of Harborth and
    Krause. Not searched: MathSciNet, Google Scholar.
- **Sources:**
  - S. P. Radziszowski, Small Ramsey Numbers, Electron. J. Combin. DS1.18 (2026),
    doi:10.37236/21; opened 2026-12-21 (through the fetch service), items 5.13, 3.3.1, 5.5.
  - B. Lidický, F. Pfender, "Semidefinite programming and Ramsey numbers", SIAM J. Discrete
    Math. 35 (2021), arXiv:1704.03592 (v2, 11 Sep 2020); opened 2026-12-21. Theorem 7 table:
    "R(K2,2,2,K2,2,2) 30 [24] 31"; appendix: flag-algebra bound 31.9106 at order 9.
  - H. Harborth, S. Krause, "Distance Ramsey numbers", Util. Math. 70 (2006) 197-200: the
    lower bound 30, cited as [24] by Lidický-Pfender and [HaKr2] by DS1; only the publisher's
    abstract and the zbMATH review (Zbl 1112.05069) opened, 2026-12-23. The abstract names
    R(K_{2,2,2}) among the improved bounds and says that distance colourings are more general
    than circulant ones; it does not give the colouring.
  - H. Harborth, I. Mengersen, "Ramsey numbers in octahedron graphs", Discrete Math. 231
    (2001) 241-246, doi:10.1016/S0012-365X(00)00320-4; abstract opened 2026-12-21; a
    different problem (host graph K_2n - nK_2).
- **What is known:** 30 <= R(K_{2,2,2}, K_{2,2,2}) <= 31. Lower bound by Harborth and Krause
  (2006) from a distance colouring of K_29 (circulant or not is not known here); upper bound 31 by
  Lidický and Pfender (flag algebras, 2017/2021). No later change found (DS1.18, Apr 2026,
  still lists 30-31).
- **Verdict:** open (one bit: a K_{2,2,2}-free colouring of K_30 would give 31, a proof that
  none exists would give 30). This problem first reproduces R >= 30 with an independent
  exact check, then searches K_30.

## Target screen

- **Why this target:** a named, listed open cell of DS1 with a gap of one; the lower bound
  comes from a restricted (distance colouring) family, so a wider search on K_30 has a real chance.
- **Best known and the gap:** 30 <= R <= 31. Nothing is recorded about K_30 colourings.
- **What would count:** a K_{2,2,2}-free colouring of K_30 (R = 31, new) or an LRAT-checked
  UNSAT proof for K_30 (R = 30, new). Partial: an independent reproduction of R >= 30, and
  recorded negative screens on K_30 (all circulants; all colourings with a given cyclic
  automorphism, SAT; best simulated-annealing cost), stated as computational evidence.
- **First attack:** exhaustive circulants on Z_29 and Z_30; simulated annealing on K_30
  minimising the number of monochromatic copies, seeded from one-vertex extensions of the
  K_29 colourings; SAT (CaDiCaL) on K_30 with an imposed cyclic automorphism.

## Plan

Lower bounds: colourings of K_n checked exactly. The C counter (c/oct.h) counts copies with
bitmasks: for each pair {a,a'} with common neighbourhood N, the other two parts form a
4-cycle in N. verify.py re-checks a recorded colouring in pure Python with different code
(pairs {b,b'}, pairs {c,c'} in their common neighbourhood, two more common neighbours of
all four) and exits 0 only if neither colour has a copy.

Symmetric K_30 screens: for a permutation sigma of prime order, a CNF with one variable per
edge orbit of <sigma> and, for every copy of K_{2,2,2}, the clauses "not all red" and "not
all blue". c/gen.c builds it for search; verify_unsat.py rebuilds it independently in
Python, and an UNSAT answer counts only with an LRAT proof accepted by cake_lpr
(`proofs/manifest.json`; the first plan named drat-trim). Lean:
nothing planned.
