# Session: rational-split-blowup (2026-12-12)

Problem: [Small dense Kuramoto networks with a stable unsynchronized state](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an equitable clique blow-up of O'Keeffe's split state S7 (7 classes, densities 1/q/0 plus corrections) with rational-point phases, mu > 11/16 and N < 80,002, whose equilibrium and strict stability check exactly?
- **Hypotheses:** Witness as in STATEMENT.md (exact equilibrium, nonsync, H >= 0 with ker H = span(1)); mu = delta/(N-1) > 11/16 strictly. Reflection symmetry phi -> pi - phi used only to reduce the search, all conditions re-checked in verify.py on the full graph.
- **Why it matters:** A yes gives a new, exactly verified small witness (record repo N = 80,002) and a partial answer to O'Keeffe's modest-order question.
- **First experiment:** Float model: 7-class S7 with q in (0.62, 0.65), solve for phases and density corrections, measure quotient gap vs split s; then round to integers with rational-point phases and fix the 3 symmetric equilibrium equations exactly.
- **Falsified if:** No strictly stable S7 equilibrium with mu > 11/16 at split s large enough for integer rounding (quotient gap below rounding error for all N < 80,002).
- **Stop when:** An exact verify.py pass for some N < 80,002, or about 60 minutes of work.
- **Changed since earlier attempts:** first attempt

## Outcome

The S7 rational-point route failed on scale: float model gives normalized quotient gap ~0.017 s^2
with s <~ 0.004 forced by mu > 11/16, i.e. ~1e-7, so integer rounding needs N >~ 1e6 (see
RESULT.md, Dead ends). Pivoted to twisted states on clique blow-ups of circulants, checked
exactly by `verify.py` (Cayley-graph characters + rigorous fixed-point cosine enclosures):
mu > 2/3 at N = 44 and mu > 17/25 at N = 198 (C_22(+-{1..7})[K_m]). No mu > 11/16 witness in
that family (exhaustive n <= 30, k-NN rings n < 400). Reproduce: `python3
problems/kuramoto_small_witness/search.py && python3 problems/kuramoto_small_witness/verify.py`.

## Next question

Optimize the normalized quotient gap over 6-8 class weighted states with mu >= 0.6876 (not only S7): is any gap above ~1e-4 achievable, which would allow an exact rational-point blow-up with N in the low thousands?
