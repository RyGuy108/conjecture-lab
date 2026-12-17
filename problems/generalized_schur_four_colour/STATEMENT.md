# Four-colour off-diagonal generalized Schur numbers S(4; t0, t1, t2, t3)

- **Field:** math
- **Source:** T. Ahmed and D. Schaal, "On generalized Schur numbers" (preprint,
  https://tanbir.github.io/files/preprints/ahmed_schaal_gen_schur.pdf); Y. Song and Y. Mao,
  arXiv:2604.11030 (2026)
- **Added:** 2026-12-17

## Statement

For t >= 3 let L(t) be the equation x_1 + x_2 + ... + x_{t-1} = x_t in positive integers;
the x_j need not be distinct (repeats allowed), so L(3) is Schur's x + y = z with x = y allowed.
For t0, t1, t2, t3 >= 3, a 4-colouring chi: [1, n] -> {0, 1, 2, 3} is **good** if for no
colour i is there a solution of L(t_i) with all of x_1, ..., x_{t_i} of colour i.
The generalized Schur number S(4; t0, t1, t2, t3) is the **least** n such that no good
4-colouring of [1, n] exists (the convention of Ahmed-Schaal and Song-Mao). So a good colouring
of [1, m] proves S(4; t) >= m + 1, and the largest such m is S(4; t) - 1. The number is
symmetric in (t0, .., t3); we list the t_i in non-decreasing order.

Task: values and bounds of S(4; t) for the cases not in the literature, starting with
(3,3,3,6), (3,3,3,7), (3,3,4,4), (3,3,4,5), (3,4,4,4). Lower bounds are explicit good
colourings (checked by `verify.py`); upper bounds are SAT refutations at n with LRAT proofs.
No Lean challenge.

## Literature check

- **Searches (2026-12-17):** web search "generalized Schur" four colours with the strings
  "S(4;3,3,4,4)", "S(4;3,3,3,6)", "four-color generalized Schur" (found only Song-Mao 2026,
  Gaiser's restricted numbers arXiv:2608.08789 and older 2- and 3-colour work); web search
  "off-diagonal Schur numbers" 2026 (Song-Mao; A. Robertson, "Off-diagonal generalized Schur
  numbers", two colours only); web search "Ahmed Schaal generalized Schur numbers four colours
  2026" (nothing new). GitHub repository search ("generalized schur", "schur numbers" sorted by
  update, "off-diagonal schur", "schur ahmed schaal", "generalized schur numbers sat", "schur
  numbers four colours"): no repository with generalized off-diagonal Schur values; the active
  2026 Schur repos are about classical, weak, modular or restricted Schur numbers. GitHub code
  search "generalized Schur number": only modular Schur numbers (facebookresearch/atlas-lean).
  DataCite (covers Zenodo; zenodo.org itself refused our fetch) queries "generalized Schur
  number" (4 records: Song-Mao, modular Schur, a restricted S_3(k;2) deposit of Aug 2026) and
  schur AND colour/color/coloring (classical S(4) = 44, S(5) = 160 deposits, weak Schur; no
  generalized 4-colour values). Leaps in Bounds families file (copy fetched 2026-12-17 from
  github.com/daniel-munro/leaps-in-bounds): tracks only Schur S(k) and weak Schur WS(k), not
  generalized ones. V3R1T4S (github.com/elder-plinius/V3R1T4S, README): no Schur entries.
  OEIS search for 45, 77, 107: could not be fetched (robots block); not checked.
- **Prior art found after the work (2026-12-17, opened through a fetch tool's summary):**
  T. Ahmed, L. Boza, M. P. Revuelta, M. I. Sanz, "Valores exactos del número de Schur
  S(2, a, b, c)", XIII Encuentro Andaluz de Matemática Discreta, Cádiz, 5–7 July 2023,
  https://xiiieamd.uca.es/wp-content/uploads/2023/06/Luis-Boza.pdf. Least-n convention with
  equations x_1 + ... + x_a = x_{a+1}, so their S(2, a, b, c) is our S(4; 3, a+1, b+1, c+1).
  They give S(2,2,2,c) for 5 <= c <= 17 (137, 175, 203, ...), S(2,2,3,c) for 3 <= c <= 14 (101,
  143, 155, ...), S(2,2,4,c), S(2,2,5,c), S(2,2,6,6), S(2,2,6,7) and some lower bounds. Their
  S(2,3,b,c) rows did not extract from the PDF, so our 135 for (3,4,4,4) is not yet matched.
  Every value in this problem therefore reproduces theirs. Pointed out by another account-B
  scouting session; our original searches below missed this conference abstract.
- **Sources (all opened 2026-12-17):**
  - T. Ahmed, D. Schaal, "On generalized Schur numbers", preprint (no venue stated in the PDF),
    https://tanbir.github.io/files/preprints/ahmed_schaal_gen_schur.pdf.
  - Y. Song, Y. Mao, "On two conjectures for generalized off-diagonal Schur numbers",
    arXiv:2604.11030 (April 2026).
  - Y. Chang, J. A. De Loera, W. J. Wesley, "Rado numbers and SAT computations",
    arXiv:2210.03262 (2022).
- **What is known:** S(4;3,3,3,3) = 45 (classical Schur S(4) = 44); S(4;3,3,3,4) = 77 and
  S(4;3,3,3,5) = 107 (Ahmed-Schaal: good colourings of [1,76] and [1,106] printed in Section
  2.2, exactness by SAT solvers). Diagonal S(4;4,4,4,4) = 171, S(4;5,5,5,5) = 469,
  S(4;6,6,6,6) = 1037 (Chang-De Loera-Wesley, via R4(x - y = (m-2)z) = m^4 - m^3 - m^2 - m - 1).
  General lower bound (Ahmed-Schaal Thm 2.11, restated as Song-Mao Thm 3): for
  3 <= k_0 <= ... <= k_{r-1}, S(r; k) >= prod k_j - sum_{i=1}^{r-1} prod_{j>=i} k_j - 1, which
  gives only 69 for (3,3,3,5). Song-Mao compute many 3-colour values S(3; s, t, u) but give no
  4-colour value. We found no off-diagonal 4-colour value beyond (3,3,3,4) and (3,3,3,5).
- **Verdict (revised 2026-12-17):** reproduction; see the prior art above. Original verdict: open. Every off-diagonal case other than (3,3,3,4) and (3,3,3,5) has, as far as
  these searches show, no published value or computed bound better than the general formula.
  This problem adds explicit lower bounds (new) and SAT evidence for exact values; the
  (3,3,3,4) and (3,3,3,5) runs are reproductions of Ahmed-Schaal.

## Target screen

- **Why this target:** finite cases of a studied family (an easy, obscure variant): the 3-colour
  table is being filled in 2026 (Song-Mao), the 4-colour off-diagonal table is empty.
- **Best known and the gap:** only the general bound above (e.g. 83 for (3,3,3,6), 75 for
  (3,3,4,4)); no exact value for any open case.
- **What would count:** explicit good colourings giving lower bounds well above the formula; an
  exact value when SAT also refutes n = lower bound + 1 with an LRAT proof (computational
  evidence unless an established checker re-checks it, AGENTS.md).
- **First attack:** SAT (CaDiCaL 1.9.5 through python-sat) with a direct encoding and
  value-precedence symmetry breaking for interchangeable colours, laddering n upward; reproduce
  77 and 107 first.

## Plan

`search.py` builds the CNF (one clause per solution multiset per colour), finds good colourings
and, at the first unsatisfiable n, writes an LRAT proof checked by `lrat_check.c` (copied from
problems/rado_three_colour_b11, written in this repo). `verify.py` re-checks every recorded
colouring with its own sumset computation (k-fold sums of each colour class up to n) and exact
integers only; it never imports search.py.
