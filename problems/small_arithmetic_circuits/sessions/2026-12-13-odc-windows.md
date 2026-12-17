# Session: odc-windows (2026-12-13)

Problem: [Small Boolean circuits for SUM, MAJ and SORT](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** With full don't-cares (any window output vector that keeps every circuit output correct is allowed), does windowed re-synthesis shrink SORT_12 below 57, or SORT_13..16, MAJ_11, MAJ_13, MAJ_15, SUM_11..16 below their records?
- **Hypotheses:** as in session sat-windows; start circuits are the best from that session (SORT_12 57, MAJ_13 45, SORT_16 82) or the circuit_improvement files; window replacements must keep all 2^n circuit outputs correct, checked exactly per pattern by simulating the rest of the circuit for each of the 2^m window-output vectors (m <= 6).
- **Why it matters:** session sat-windows found SORT_12 57 with pattern don't-cares only; full don't-cares strictly enlarge each window's solution set, so they test whether the records are local optima of this larger neighbourhood.
- **First experiment:** search.py (default full don't-cares, --plateau) on each start circuit, 4 processes, 15 minutes each.
- **Falsified if:** no circuit drops below its record (or below the session-1 result) within the budget.
- **Stop when:** 4 CPU-hours spent, or a new record appears (then verify it and record it before going on).
- **Changed since earlier attempts:** full observability don't-cares instead of pattern don't-cares; starts from session-1 circuits.

## Outcome

Ran 2026-12-13 on the same 4-core machine, full don't-cares, plateau moves, 900 s wall per
circuit, about 2.5 CPU-hours in all.

- **SORT_16: 82 -> 81, below the published 82** (Cirbo Table 5). Start: the 82-gate circuit
  from session sat-windows, kept as `circuits/start/sort16_size82_session1.ckt`. Found at
  iteration 105 (373 s). Recorded as `circuits/sort16_size81.ckt`. Reproduce:
  `python3 problems/small_arithmetic_circuits/search.py problems/small_arithmetic_circuits/circuits/start/sort16_size82_session1.ckt sort OUT.ckt --seed 21 --plateau --iters 105 --seconds 100000`
  The start file itself is reproduced by
  `search.py <circuit_improvement>/circuits/sort/sort16_size83.ckt sort OUT.ckt --seed 11 --plateau --sdc-only --iters 11 --seconds 100000`
  (checked bit for bit).
- **MAJ_13: 41 gates, below the published 45.** The published 45 is already beaten without
  search: fixing x4 = 0 and x5 = 1 in the published MAJ_15 circuit (48 gates) and
  simplifying gives a 42-gate MAJ_13 (`restrict.py`, kept as
  `circuits/start/maj13_size42_from_maj15.ckt`). Search from that 42 found 41 at iteration
  54 (297 s). Recorded as `circuits/maj13_size41.ckt`. Reproduce:
  `python3 problems/small_arithmetic_circuits/search.py problems/small_arithmetic_circuits/circuits/start/maj13_size42_from_maj15.ckt maj OUT.ckt --seed 31 --plateau --iters 54 --seconds 100000`
  From the session-1 45-gate MAJ_13 the same search reached only 43.
- No change: SORT_12 (57), SORT_13 (62), SORT_14 (68), SORT_15 (73), MAJ_11 (31), MAJ_15 (48).
  SUM_n was not rerun.
- A naming bug crashed the first SORT_16 run at once (new gate names could clash with names
  left in a start file from an earlier run; the full-circuit check after every substitution
  caught it, so no wrong circuit was ever accepted). Fixed in search.py before the rerun.
- Restriction check of the other records (fix one or two inputs of a larger published
  circuit, simplify, check on all inputs): SORT_13..16 give SORT_12 at 59 at best, so 57
  stands; no other published record is beaten this way.

## Next question

Do larger windows (9 to 12 gates) or many seeds starting from the 41-gate MAJ_13 and the
81-gate SORT_16 find more?
