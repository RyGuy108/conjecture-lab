# Small B2 circuits for bit sums, majority and sorting bits

- **Field:** math
- **Source:** D. Averkov, T. Belova, G. Emdin, M. Goncharov, V. Krivogornitsyna, A. S. Kulikov et al., "Cirbo: A New Tool for Boolean Circuit Analysis and Synthesis", arXiv:2412.14933 (AAAI-25), Tables 3-5; circuits from github.com/alexanderskulikov/circuit_improvement.
- **Added:** 2026-12-13

## Statement

A **B2 circuit** on inputs x_1..x_n is a sequence of gates g_1..g_s, each g_i = phi_i(u, v)
where u, v are inputs or earlier gates and phi_i is any of the 16 Boolean functions of two
variables. Its **size** is s (inputs are free; there are no free negations). Each output is
an input or a gate; no constant outputs. B2 size equals the XAIG size used in the source
(AND/XOR gates with free negations), because every B2 gate is an AND-type or XOR-type gate
with negated inputs and output, and a negation can be pushed into the consumers.

For x in {0,1}^n let w(x) = x_1 + ... + x_n. The functions:
- **SUM_n:** the k = floor(log2 n) + 1 output bits of w(x) in binary.
- **MAJ_n** (n odd): 1 if and only if 2 w(x) > n.
- **SORT_n:** n outputs; output i (1 <= i <= n) is 1 if and only if w(x) >= i.

Output order is irrelevant to size. **Target:** for some (f, n) in these families, a B2
circuit of size smaller than the best published upper bound listed below. Each such circuit
is an upper bound on size_B2(f), not a claim of optimality.

## Literature check

- **Searches** (all 2026-12-13):
  - web: `smallest Boolean circuits SUM_n MAJ_n AIG XAIG gates new upper bounds 2026 SAT local improvement` -> Cirbo (arXiv:2412.14933, AAAI-25), Kulikov-Slezkin et al. "SAT-based circuit local improvement" (arXiv:2102.12579, MFCS 2022), arXiv:2603.09379 (truth-table perturbation bound, not about these families). No 2025-2026 paper with new B2 bounds for these families found.
  - web: `Kulikov majority function circuit size upper bound 2025 2026 arXiv sorting bits XAIG "MAJ"` -> Cirbo again; arXiv:2310.12270 (monotone circuits, sorting networks: a different model); arXiv:2408.16406 (lower bounds). Nothing newer on B2 sizes.
  - web: `IWLS 2025 programming contest results AIG circuits majority sum` -> github.com/alanminko/iwls2025-ls-contest (opened, cloned at HEAD 2026-12-13).
  - web: `IWLS 2026 programming contest benchmarks results` -> nothing relevant. The IWLS 2026 benchmark set was not found; Cirbo 1.1.0 (2026-10-13) ships an IWLS 2026 `ex215` frontier, which is not one of these families.
  - GitHub: `SPbSAT/cirbo` (cloned, commit ca19a9f, 2026-10-13) and `alexanderskulikov/circuit_improvement` (cloned, commit 451e420, 2026-03-31; folders circuits/sum, maj, sort).
- **Sources:**
  - D. Averkov, T. Belova, ..., A. S. Kulikov et al. (11 authors), "Cirbo: A New Tool for Boolean Circuit Analysis and Synthesis", AAAI-25, arXiv:2412.14933. Opened 2026-12-13 (HTML). Table 3: best known XAIG sizes of SUM_n: n = 3, 5, 7, 9, 11, 15 -> 5, 11, 19, 27, 34, 51 (AIG 7, 17, 28, 41, 52, 77). Table 4: MAJ_n XAIG, n = 7, 9, 11, 13, 15 -> 17, 24, 31, 45, 48. Table 5: SORT_n XAIG, n = 12..16 -> 58, 62, 68, 73, 82. States size_XAIG(SUM_n) <= 5n and cites 4.5n + o(n) by Demenkov et al. (2010) (citation repeated from Cirbo, not opened).
  - circuit_improvement repo, commit 451e420: explicit circuits sum02..sum16 (sizes 2, 5, 9, 11, 16, 19, 25, 27, 31, 34, 41, 43, 48, 51, 59), maj03..maj15 (odd n: 4, 9, 17, 27, 31, 46, 48), sort05..sort16 (16, 23, 27, 34, 38, 44, 49 [file has 55 gates], 58, 62, 68, 73, 83). All re-simulated here; every sum/odd-maj/sort file computes its function.
  - IWLS 2025 contest repo (alanminko/iwls2025-ls-contest): majority ex10-ex15 (n = 5..15 odd) and sorters ex16-ex27 (n = 5..16), metric AIG AND count. Best 2025 submissions re-simulated here: MAJ_15 66 ANDs, SORT_15 95, SORT_16 105, all above the XAIG records (an AIG is a B2 circuit of at most the same size, so these do not move the B2 bounds).
- **What is known:** the upper bounds above (Cirbo tables; for n not in the tables, the repo circuits). The B2 bound 4.5n + o(n) for SUM_n (Demenkov et al., via Cirbo). Optimality is known only for very small n (Cirbo's database of small functions); no optimality is claimed for the sizes above.
- **Verdict:** open (upper bounds only). This problem would add smaller explicit circuits, each checked exhaustively; a failure to improve is recorded as a bounded negative for the stated search.

## Target screen

- **Why this target:** listed in the lab's research-topics shortlist (2026-12-13). Small circuits for arithmetic are logic synthesis, the checks are exhaustive simulation, and SAT local improvement is cheap enough for one machine.
- **Best known and the gap:** records as in the Literature check (Cirbo tables, else repo circuits). Records: SUM_n for n <= 16 as in the repo; MAJ_9 24, MAJ_11 31, MAJ_13 45, MAJ_15 48; SORT_12..16 58, 62, 68, 73, 82. No optimality known, so any smaller circuit is new.
- **What would count:** a circuit smaller than a record, verified on all 2^n inputs (new upper bound). Partial: circuits for n not covered by the tables (for example MAJ_17, SUM_17), recorded as first explicit bounds there and labelled as such.
- **First attack:** SAT-based local improvement of the published circuits: re-synthesize convex windows of up to 8 gates and 7 window inputs, requiring agreement only on window-input patterns that actually occur (satisfiability don't-cares), with equal-size plateau moves to escape local minima. The authors' own tool does windowed improvement; don't-cares and plateau walks are the difference worth testing.

## Plan

`search.py` (run from this folder) applies windowed SAT re-synthesis (python-sat, CaDiCaL)
to a circuit in Kulikov's `.ckt` format and writes any smaller circuit it finds. Found
circuits go in `circuits/<family><n>_size<s>.ckt`. `verify.py` re-reads each recorded circuit
with separate parsing code, rejects malformed or cyclic circuits, recounts the gates,
simulates it on all 2^n inputs with Python integers, and compares every output with the
function computed directly from w(x).
