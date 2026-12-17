# Ordered Ramsey numbers of two 5-vertex ordered graphs (Table 7 of arXiv:2511.04364)

- **Field:** math (Ramsey theory, ordered graphs)
- **Source:** D. Brosch, B. Lidický, S. Miyasaki, D. Puges, "Lower and Upper Bounds for Small
  Canonical and Ordered Ramsey Numbers", arXiv:2511.04364 (v1, Nov 2025), Table 7, rows 5
  and 6. The graphs are fixed by the authors' code, github.com/DanielBrosch/Ramsey, file
  OrderedRamsey-Table-7/Lower/ordered_ramsey.jl.
- **Added:** 2026-12-17

## Statement

An ordered graph is a graph on [k] = {1, ..., k} with its vertex order. For an ordered graph
G on [k], R_ord(G) is the least N such that every red/blue colouring of the edges of K_N on
[N] has a monochromatic copy of G: an increasing map f: [k] -> [N] that sends every edge of G
to edges of one colour (non-edges of G are unconstrained).

The source's code builds each Table 7 graph from a base graph on [5] and a permutation p
(edge {u, v} becomes {p(u), p(v)}):

- G5 (row 5): the 5-cycle 1-2-3-4-5-1 with p = [1, 3, 5, 4, 2]; edges
  {1,2}, {1,3}, {2,4}, {3,5}, {4,5}.
- G6 (row 6): the house (5-cycle plus the chord {2,5}) with p = [1, 2, 5, 4, 3]; edges
  {1,2}, {1,3}, {2,3}, {2,5}, {3,4}, {4,5}.

Controls from the same table: G1 (row 1, path 1-2-3-4-5 with p = [5, 3, 1, 2, 4]; edges
{1,2}, {1,3}, {2,4}, {3,5}; table value 14) and G7 (row 7, star K_{1,4} with centre 1 and
p = [2, 1, 3, 4, 5]; edges {1,2}, {2,3}, {2,4}, {2,5}; table value 13).

**Targets:** R_ord(G5) (table: 19 <= R <= 30) and R_ord(G6) (table: 24 <= R <= 33).

## Literature check

- **Searches (2026-12-17):**
  - WebSearch "\"ordered Ramsey\" numbers small 5-vertex graphs house pentagon 2026 arXiv lower
    bound": found the source (arXiv:2511.04364), arXiv:2611.08375, arXiv:2604.16188,
    arXiv:2608.02299 (Ramsey multiplicity for ordered graphs), the ordered Ramsey survey
    arXiv:2502.02155, DS1.18. None gives a value for G5 or G6 beyond the source.
  - WebSearch "site:zenodo.org ordered Ramsey number": no Zenodo record (only arXiv pages).
  - GitHub REST search (repositories and code), queries "2511.04364", "ordered ramsey house",
    "ordered ramsey pentagon", "canonical ordered ramsey brosch", "ordered ramsey 5-vertex":
    only the authors' own repositories, this repo's ordered_ramsey_alt_paths, and
    TRBF/kogaion's literature note on a different problem (non-nested matchings; it lists
    arXiv:2511.04364 as not relevant). No result on G5 or G6.
  - WebSearch "\"2511.04364\" ordered Ramsey" (second pass, 2026-12-17): the source, the
    survey arXiv:2502.02155, arXiv:2412.17599, arXiv:2604.16188, arXiv:2603.06799 (Basu, Dobak,
    Rodl, Sales, Ramsey numbers of Steiner systems; only asymptotic ordered k-graph bounds).
    None gives a value for G5 or G6.
  - Semantic Scholar citations of arXiv:2511.04364 (2026-12-17): one, arXiv:2608.22350
    (threshold graphs; induced, unordered). Nothing on G5 or G6.
  - Not searched: OEIS (no sequence involved), MathSciNet, zbMATH (the source is a 2025
    preprint), DataCite (blocked from this machine).
- **Sources (opened 2026-12-17):**
  - Brosch, Lidický, Miyasaki, Puges, arXiv:2511.04364 (PDF, read through a fetch tool's
    summary): Table 7 gives ordered Ramsey bounds for ten ordered graphs on 5 vertices: an ILP
    lower bound, an ILP upper bound when the ILP finished, and flag-algebra upper bounds.
    Rows 1-4 and 7-10 are exact (14, 16, 15, 14, 13, 15, 13, 12); row 5 has 19 (ILP) and
    30 (flag algebras, n = 6); row 6 has 24 (ILP) and 33 (flag algebras, n = 6). The ILP
    looks for a 2-colouring of K_n with no monochromatic copy (Gurobi).
  - The authors' code (raw file above, read 2026-12-17): the base graphs and permutations
    quoted in the Statement; the ILP has, for every 5-subset of [n] in increasing order, the
    constraints 1 <= sum of the copy's edge variables <= |E(G)| - 1. It was run with n = 18
    for row 5 and n = 23 for row 6 (matching the table's lower bounds 19 and 24).
  - G. Kucheriya, J. Petr, J. Yan, "New results on cyclic and ordered Ramsey numbers",
    arXiv:2611.08375 (Nov 2026; fetch summary): about cliques, monotone paths, nested
    matchings and alternating paths; nothing on G5 or G6; does not cite arXiv:2511.04364.
- **What is known:** 19 <= R_ord(G5) <= 30 and 24 <= R_ord(G6) <= 33 (source, Table 7).
- **Verdict:** open as far as these searches go. This problem adds R_ord(G5) = 19 and
  R_ord(G6) >= 26 (RESULT.md).

## Target screen

- **Why this target:** the only two rows of Table 7 that the source leaves open; small SAT
  instances (one variable per edge: 171 at n = 19, 325 at n = 26).
- **Best known and the gap:** [19, 30] and [24, 33].
- **What would count:** an exact value (a colouring for the lower bound plus an UNSAT
  proof checked by an LRAT checker), or a better bound on either side.
- **First attack:** plain CaDiCaL on the direct encoding, with the colour-swap symmetry
  broken by fixing edge {1,2} red.

## Plan

search.py builds the CNF and solves it; prove_unsat.py writes the CNF and an LRAT proof.
verify.py checks a colouring by enumerating every 5-subset with integers, rebuilding the
graphs from the source's base graphs and permutations. verify_unsat.py rebuilds the CNF with
its own code and checks it against the recorded SHA-256; the proof is checked by drat-trim's
lrat-check and by this folder's lrat_check.c and check_lrat.py (RESULT.md).
