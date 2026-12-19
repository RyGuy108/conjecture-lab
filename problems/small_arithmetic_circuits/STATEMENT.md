# Small Boolean circuits for SUM, MAJ and SORT

- **Field:** computer science (circuit complexity, logic synthesis)
- **Source:** "Cirbo: A New Tool for Boolean Circuit Analysis and Synthesis",
  arXiv:2412.14933 (Kulikov's group); IWLS 2023 contest benchmarks.
- **Added:** 2026-12-13

## Statement

A circuit over a basis B is a DAG whose sources are input variables x_1..x_n and whose other
nodes are 2-input gates from B; its size is the number of gates. AIG: B = {AND} with free
negations on wires; XAIG: B = {AND, XOR} with free negations. The functions: SUM_n outputs
the binary representation of x_1 + ... + x_n; MAJ_n (n odd) outputs 1 iff at least
(n+1)/2 inputs are 1; SORT_n outputs the n inputs sorted.

XAIG size equals size over B2 (every gate any of the 16 functions of two inputs, no free
negations): an AND- or XOR-type gate with negated inputs or output is one B2 gate, and a
negation on a wire is absorbed by the gates that read it. verify.py checks B2 gate lists.
SORT_n output i (1 <= i <= n) is 1 iff at least i inputs are 1 (either output order).

**Target (one function and basis at a time):** an explicit circuit for one of these
functions, for a fixed n, with fewer gates than the best published size for that n and basis.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "SAT-based search minimal Boolean circuits improved upper bounds small
    functions arXiv 2025": found arXiv:2102.12579 (SAT-based circuit local improvement),
    arXiv:2412.14933 (Cirbo), arXiv:2503.19103 (Simplifier), arXiv:2603.09379.
  - WebSearch "exact minimum AIG size all 4-input NPN classes 222 SAT exact synthesis":
    found Soeken et al. 2017, "Classifying Functions with Exact Synthesis" (not opened), so
    the 4-input classes were not taken as a target.
  - (B, 2026-12-13) WebSearch "smallest Boolean circuits SUM_n MAJ_n AIG XAIG gates new upper
    bounds 2026 SAT local improvement" and "Kulikov majority function circuit size upper
    bound 2025 2026 arXiv sorting bits XAIG MAJ": Cirbo, arXiv:2102.12579, arXiv:2310.12270
    (monotone model), arXiv:2408.16406 (lower bounds). No 2025-2026 paper with new XAIG/B2
    bounds for these families.
  - (B) WebSearch "IWLS 2025 programming contest results AIG circuits majority sum":
    github.com/alanminko/iwls2025-ls-contest (cloned at HEAD 2026-12-13). Its benchmarks
    ex10-ex15 are MAJ_n (n = 5..15 odd) and ex16-ex27 SORT_n (n = 5..16), scored in AIG ANDs.
    B re-simulated all four teams' submissions: best MAJ_15 66, SORT_15 95, SORT_16 105
    ANDs, all correct and all above the XAIG records, so they do not move XAIG bounds.
  - (B) WebSearch "IWLS 2026 programming contest benchmarks results": nothing relevant.
    Cirbo 1.1.0 (2026-10-13) ships an IWLS 2026 `ex215` frontier, not one of these families.
    IWLS 2024 was not searched separately; Cirbo's 2024 numbers are the newest found.
  - (B, 2026-12-17 refresh) IWLS 2024: cloned github.com/alanminko/iwls2024-ls-contest
    (commit 3d5ea87, 2025-04-12). Its 100 benchmarks were tested by simulation for outputs
    that are symmetric threshold functions of all inputs (up to input negation). Only ex10,
    ex26, ex42 and ex61 are threshold-like, and none is MAJ_13, SORT_12 or SORT_16 (for
    example ex26 has 15 inputs and 7 outputs), so the 2024 XAIG results do not bound these
    functions. A helper search of IWLS 2025/2026 pages and arXiv found no XAIG value newer than
    Cirbo for MAJ_9..15 or SORT_12..16. Our claim is only about MAJ_13, SORT_12 and SORT_16.
  - (B) GitHub: alexanderskulikov/circuit_improvement (cloned, commit 451e420, 2026-03-31)
    holds explicit B2 circuits sum02..sum16, maj03..maj15, sort05..sort16 in .ckt format;
    SPbSAT/cirbo (commit ca19a9f, 2026-10-13).
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - arXiv:2412.14933 (Cirbo). Improvements over the IWLS 2023 bests, for example XAIG MAJ_n
    (n = 7, 9, 11, 13, 15): 18→17, 29→24, 40→31, 52→45, 68→48; XAIG SORT_n (n = 12..16):
    64→58, 90→62, 77→68, 114→73, 109→82. For SUM_n the paper says no AIG construction
    better than 7n is known; XAIG has 4.5n + o(n) (Demenkov et al. 2010); best known sizes at
    n = 15 are XAIG 51 and AIG 77. It calls the best way to sum partial products in
    multipliers "unclear". Some 3-input/3-output AIG classes lack minimality proofs. No
    runtimes reported.
  - arXiv:2603.09379 (Krinkin): 4-input AIG classes; two classes without exact values per
    that note. Not used as a target, because Soeken et al. 2017 may settle them.
  - (B) arXiv:2412.14933 Table 3, XAIG SUM_n for n = 3, 5, 7, 9, 11, 15: 5, 11, 19, 27, 34,
    51 (AIG 7, 17, 28, 41, 52, 77). Authors: D. Averkov, T. Belova, G. Emdin, M. Goncharov,
    V. Krivogornitsyna, A. S. Kulikov et al. (11 authors), AAAI-25.
  - (B) circuit_improvement circuits, re-simulated on all inputs: SUM_n for n = 2..16 sizes
    2, 5, 9, 11, 16, 19, 25, 27, 31, 34, 41, 43, 48, 51, 59; MAJ_n odd n = 3..15: 4, 9, 17,
    27, 31, 46, 48; SORT_n n = 5..16: 16, 23, 27, 34, 38, 44, 49 (file has 55 gates, 6 dead),
    58, 62, 68, 73, 83. The paper's MAJ_9 = 24, MAJ_13 = 45 and SORT_16 = 82 circuits are not
    in the repo.
- **What is known:** the sizes above. XAIG records: SUM_n as in the repo for n <= 16;
  MAJ_9 24, MAJ_11 31, MAJ_13 45, MAJ_15 48; SORT_12..16 58, 62, 68, 73, 82. No optimality
  is known at these n.
- **Verdict:** open; any circuit below the newest published size for its (function, n,
  basis) would be new. Recheck against later contest results first.

### Literature recheck 2026-12-19

D. Rebellato, "A 41-gate Boolean circuit for the 13-input majority function (MAJ13)", Zenodo
record 25174387 (14 Dec 2026), gives MAJ_13 <= 41 over the full binary basis by restricting the
published MAJ_15 circuit to 42 gates and running the Kulikov-Pechenev-Slezkin SAT improvement
tool. Our 41-gate circuit was public in PR #18 on 13 Dec 2026; the two are independent. No
SORT_12 or SORT_16 improvement found elsewhere; Cirbo's latest release is still v1.1.0.

## Target screen

- **Why this target:** finite witnesses checked by simulating every input, and these are
  basic hardware building blocks (adders, comparators, majority voters).
- **Best known and the gap:** published upper bounds above versus weak lower bounds (linear
  in n); for AIG SUM_n nothing below 7n is known.
- **What would count:** a smaller circuit for any (function, n, basis). Partial: an exact
  reproduction of a published size, and recorded failed local-improvement runs.
- **First attack:** SAT-based local improvement: take the best known circuit, cut windows of
  up to about 8 inputs, and resynthesize each window exactly with a SAT solver (as in
  arXiv:2102.12579). Start with AIG SUM_n for n = 8..15.

## Plan

search.py runs the local-improvement loop with a SAT solver (python-sat, CaDiCaL) on B2
circuits in Kulikov's .ckt format. result.json holds each circuit as .ckt text with its
family, n and size. verify.py (separate code) parses it, requires each gate's operands to be
defined on earlier lines (so the circuit is acyclic), recounts the gates, evaluates it on all
2^n inputs one by one with Python ints, and compares with the function computed from the
input weight. Minimality claims would need checked DRAT/LRAT proofs.
