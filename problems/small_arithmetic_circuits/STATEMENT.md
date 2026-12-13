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
  - Not yet searched: IWLS 2024, 2025 and 2026 contest results. Do this before any session.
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
- **What is known:** the sizes above, as of the Cirbo paper.
- **Verdict:** open; any circuit below the newest published size for its (function, n,
  basis) would be new. Recheck against later contest results first.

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

search.py runs the local-improvement loop with a SAT solver (pysat or CaDiCaL); a circuit
goes to result.json as a gate list (type, two input indices, negation flags) and output
indices. verify.py simulates the circuit on all 2^n inputs with bit-parallel Python ints and
compares with the function computed directly. Minimality claims would need checked DRAT/LRAT
proofs.
