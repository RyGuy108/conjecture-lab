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
four diagonal values up to reflection. Task: determine R_ord(D<ab>) for all six orderings and
R_ord(D<ab>, D<cd>) for all fifteen pairs of different orderings, with checkable certificates
(explicit colourings for lower bounds, LRAT-certified SAT refutations for upper bounds).
Reflection maps (H1, H2) to (mirror H1, mirror H2), and R_ord(H1, H2) = R_ord(H2, H1) by
swapping colours, so nine off-diagonal pairs suffice for the upper bounds.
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
    Table 1, an upper-triangular table of r_<(K_4 - e, K_4 - e) by missing edge, rows and
    columns in the order 1-2, 1-3, 1-4, 2-3, 2-4, 3-4; row i lists the columns from i on:
    1-2: 12 14 14 13 14 13; 1-3: 14 15 14 15 14; 1-4: 15 14 15 14; 2-3: 13 14 13; 2-4: 14 14;
    3-4: 12. So the diagonal is 12, 14, 15, 13, 14, 12, consistent with reflection and with
    their Theorem 3.5. (Correction 2026-12-23: the first version of this record misread this
    table, taking row 1-3 to start at column 1-2, and wrongly said the D13 entry was 15 and
    the (1-3, 1-4) entry 14. Every entry of the table agrees with the values certified here.)
  - Brosch, Lidický, Miyasaki, Puges, arXiv:2511.04364 v1 (6 Nov 2025). Abstract: they
    determine R_ord(G) "for all graphs G on up to four vertices except K_4^-". Table 6, row
    K_4^-: 12, [14, 17], [15, 16], [13, 14] with, in Section 4.3: "The lower bounds shown here
    are the known exact Ramsey numbers, proven in [8] and [48]" ([48] is Overman et al., [8] is
    Balko, Cibulka, Král, Kynčl 2015, not opened here); the upper ends are their flag-algebra
    bounds. So they treat 12, 14, 15, 13 as known. (Corrected 2026-12-23 in the draft review of that day: this entry
    used to say they treat three classes as open.)
  - Bašić, Damnjanović, Stevanović, Stošić, arXiv:2604.16188 (Apr 2026) and Kucheriya, Petr,
    Yan, arXiv:2611.08375 (Nov 2026): SAT and proofs for paths, cycles, stars, cliques,
    nested matchings; nothing on K_4^-.
- **What is known:** Overman et al. printed all 21 values (diagonal and off-diagonal) from
  uncertified Minisat runs. Brosch et al., a year later, cite those diagonal
  values as known and report flag-algebra upper bounds that do not reach three of them: 17 for
  D13/D24, 16 for D14, 14 for D23.
- **Verdict:** settled in print without certificates. This problem is a certified
  reproduction: explicit colourings for every lower bound and LRAT-checked refutations for
  every upper bound, for all six diagonal values and all fifteen off-diagonal pairs (nine up
  to reflection). Every value agrees with Overman et al.'s Table 1. arXiv:2511.04364
  already cites the diagonal values as known. What this record adds is the certificates. None
  were found in the searches listed here; MathSciNet, zbMATH and Google Scholar were not
  searched, and Balko et al. 2015 was not opened.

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
repo were not opened. No source gives certified values, and none gives a value that differs
from the ones here (after the 2026-12-23 correction above, none at all).

Added in the draft review of 2026-12-23: OpenAlex lists of works citing Overman et al. (2) and Brosch et al.
(4), and one alphaXiv search ("ordered Ramsey number, K_4 minus an edge, diamond, SAT"): nothing
on ordered K_4^-.

## Target screen

- **Why this target:** the only row of Table 6 of a recent paper left open, with a short and
  inconsistent prior record; a small, SAT-sized obscure case.
- **Best known and the gap:** [14, 17], [15, 16], [13, 14] (Brosch et al.); uncertified point
  values for all 21 pairs (Overman et al.).
- **What would count:** exact values with explicit colourings (verify.py) and LRAT-checked
  refutations (verify_unsat.py plus two independent LRAT checkers); partial: any single cell.
- **First attack:** direct CNF (one variable per edge, two clauses per 4-subset, colour-swap
  unit) with CaDiCaL; cube-and-conquer on a few edges if a case is slow.
- **Correction (2026-12-23, draft review):** "left open" and "inconsistent prior record" above were
  this record's own misreadings. Overman et al. printed the values and Brosch et al. cite them as
  known; the target is a certification of known values.
- **Correction (2026-12-25, review):** the two LRAT checkers named above are this repo's own
  (lrat_check.c and check_lrat.py, written by one account), and check_lrat.py ran on 99 of the 393
  proofs; the established checkers (drat-trim, lrat-check, cake_lpr) were run in the second pass
  (RESULT.md). The intervals under "Best known and the gap" are a known value and a flag-algebra
  upper bound, not a gap in what was known.

## Plan

search.py builds the CNFs, finds the lower-bound colourings with CaDiCaL (python-sat) and
writes result.json and the cube CNFs. verify.py re-checks each colouring over all 4-subsets
with separate code. verify_unsat.py rebuilds every refuted CNF with its own code and checks its
SHA-256 against unsat.json; the LRAT proofs are made by the CaDiCaL binary and checked outside
CI by lrat_check.c, and some of them also by check_lrat.py (both copied from
problems/ordered_ramsey_five_vertex; RESULT.md says which). Since 2026-12-23 the 69 diagonal CNFs
also have stored proofs from a second run, checked in CI by cake_lpr (proofs/manifest.json).
