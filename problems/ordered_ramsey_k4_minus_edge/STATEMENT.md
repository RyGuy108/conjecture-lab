# Ordered Ramsey numbers of the orderings of K4 minus an edge

- **Field:** math
- **Source:** D. Brosch, B. Lidický, S. Miyasaki, D. Puges, "Lower and Upper Bounds for Small
  Canonical and Ordered Ramsey Numbers", arXiv:2511.04364 (v1, Nov 2025), Table 6, row K_4^-;
  W. Overman, J. F. Alm, K. Coffey, C. Langhoff, "Some ordered Ramsey numbers of graphs on four
  vertices", Australas. J. Combin. 88(3) (2024) 266–281 (arXiv:1805.09518), Section 6, Table 1.
- **Added:** 2026-12-21

## Statement

For 1 <= a < b <= 4 let D<ab> be the ordered graph on the vertices 1 < 2 < 3 < 4 whose edges
are all six pairs except {a, b} (an ordering of K_4 minus an edge, the "diamond"). An ordered
graph H on [4] has a copy in a red/blue colouring of the ordered complete graph K_N (vertices
1 < ... < N) if there is an increasing map f: [4] -> [N] with {f(p), f(q)} of the same colour
for every edge {p, q} of H. For ordered graphs H1, H2 the ordered Ramsey number R_ord(H1, H2) is
the least N such that every red/blue colouring of the ordered K_N has a red copy of H1 or a blue
copy of H2; R_ord(H) = R_ord(H, H).

Reversing the vertex order maps D12 <-> D34, D13 <-> D24 and fixes D14 and D23, so there are
four diagonal values up to reflection. Task: determine R_ord(D<ab>) for all six orderings, with
checkable certificates (explicit colourings for lower bounds, LRAT-certified SAT refutations
for upper bounds). Off-diagonal values R_ord(D<ab>, D<cd>) are recorded only where noted.
No Lean challenge.

## Literature check

- **Searches (2026-12-21):** web search `ordered Ramsey number "K_4^-" OR "K4 minus an edge"
  ordering exact value 2026` (found arXiv:2511.04364, arXiv:1805.09518 and its AJC version,
  arXiv:2604.16188, arXiv:2611.08375, and R(K_4-e, K_7) papers on unordered numbers); alphaXiv
  full-text queries of arXiv:2511.04364 (all tables), arXiv:1805.09518, the AJC 88(3) PDF,
  arXiv:2604.16188 and arXiv:2611.08375 for K_4^- / diamond orderings; this repo's problems
  (grep for K4^-, diamond: only hypergraph_ramsey_k4e_k5, unrelated) and the claims board
  (`conjecture-lab claims`: no branch on it).
- **Sources (all opened 2026-12-21):**
  - Overman, Alm, Coffey, Langhoff, AJC 88(3) (2024) 266–281 (arXiv:1805.09518v2). Hand upper
    bounds 17 (ordering A), 15 (ordering B) and 14 (ordering C, Theorem 3.5, whose proof uses
    the pattern with the edge {1, 3} missing). Section 6 (Minisat, no certificates) gives
    Table 1 of r_<(K_4 - e, K_4 - e) by missing edge: diagonal 1-2: 12, 1-3: 15, 1-4: 15,
    2-3: 13, 2-4: 14, 3-4: 12, and off-diagonal values, e.g. (1-3, 1-4): 14. The diagonal
    entries 1-3 (15) and 2-4 (14) contradict the reflection symmetry D13 <-> D24, and the
    entry 1-3 = 15 also contradicts their own Theorem 3.5 and the sentence after it ("14 is
    indeed the correct Ramsey number").
  - Brosch, Lidický, Miyasaki, Puges, arXiv:2511.04364 v1 (6 Nov 2025). Abstract: they
    determine R_ord(G) "for all graphs G on up to four vertices except K_4^-". Table 6, row
    K_4^-: 12, [14, 17], [15, 16], [13, 14] (lower bounds from [8] and Overman et al., upper
    bounds from ordered flag algebras). So they treat three of the four classes as open.
  - Bašić, Damnjanović, Stevanović, Stošić, arXiv:2604.16188 (Apr 2026) and Kucheriya, Petr,
    Yan, arXiv:2611.08375 (Nov 2026): SAT and proofs for paths, cycles, stars, cliques,
    nested matchings; nothing on K_4^-.
- **What is known:** R_ord(D12) = R_ord(D34) = 12 (Overman et al., consistent everywhere).
  For the other classes the published record is the Brosch et al. table: D13/D24 in [14, 17],
  D14 in [15, 16], D23 in [13, 14]; Overman et al.'s uncertified SAT table claims 15/14, 15
  and 13, with the 15/14 pair inconsistent.
- **Verdict:** partly settled in print without certificates. This problem gives certified
  values for all six orderings: a reproduction for D12, D34 and D23 (agreeing with Overman et
  al.), a correction for D13 (the printed 15 is wrong; the value is 14, matching their 2-4
  entry and their Theorem 3.5), and the first certified value for D14 (agreeing with their
  printed 15). It closes the three open K_4^- cells of arXiv:2511.04364 Table 6. It also
  records one off-diagonal colouring that contradicts a printed off-diagonal value.

### Literature recheck 2026-12-22

Asked for by Ryan before calling any value new. Searches: alphaXiv full-text search for
ordered Ramsey numbers of small ordered graphs, K_4^- and the diamond (newest first; the
2026 hits are on matchings, forests, trees, paths and hypergraphs); full-text queries of
Damnjanović–Đorđević arXiv:2607.06817 (reflective and dihedral numbers; paths, cycles, stars,
cliques, nested matchings only), Kucheriya–Lo–Petr–Sgueglia–Yan arXiv:2603.12358 (alternating
paths) and Balko's survey arXiv:2502.02155 (no small K_4^- values); Balko's ordered-Ramsey data
page at Charles University (paths and C_4 orderings only, last updated 2015); GitHub repository
search `ordered ramsey` (sorted by update: lflowers01/non-nested-matching, DylanGerloski/
ordered-ramsey-K3-P9alt, lvgeek200110-hub/OrderedRamseyZ3, Ivan-Damnjanovic/ord-ram-num,
cjnott1999/ordered-ramsey, marismmm/Ordered-Ramsey-numbers-utility; none names K_4^- or the
diamond in its description); web searches for `"ordered Ramsey" diamond "K_4^-"` and for works
citing Overman et al. (nothing beyond the sources above). Repository contents outside this
repo were not opened. Verdict unchanged: no source gives certified values, and none gives a
value that differs from the ones here except Overman et al.'s D13 entry. What is new here is
the certificates and the D13 correction, not the values 12, 13 and 15, which Overman et al.
printed first. Not reviewed by a second model.

## Target screen

- **Why this target:** the only row of Table 6 of a recent paper left open, with a short and
  inconsistent prior record; a small, SAT-sized obscure case.
- **Best known and the gap:** [14, 17], [15, 16], [13, 14] (Brosch et al.); uncertified point
  values (Overman et al.).
- **What would count:** exact values with explicit colourings (verify.py) and LRAT-checked
  refutations (verify_unsat.py plus two independent LRAT checkers); partial: any single cell.
- **First attack:** direct CNF (one variable per edge, two clauses per 4-subset, colour-swap
  unit) with CaDiCaL; cube-and-conquer on a few edges if a case is slow.

## Plan

search.py builds the CNFs, finds the lower-bound colourings with CaDiCaL (python-sat) and
writes result.json and the cube CNFs. verify.py re-checks each colouring over all 4-subsets
with separate code. verify_unsat.py rebuilds every refuted CNF with its own code and checks its
SHA-256 against unsat.json; the LRAT proofs are made by the CaDiCaL binary and checked outside
CI by lrat_check.c and check_lrat.py (copied from problems/ordered_ramsey_five_vertex).
