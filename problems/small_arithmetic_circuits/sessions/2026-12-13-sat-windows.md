# Session: sat-windows (2026-12-13)

Problem: [Small Boolean circuits for SUM, MAJ and SORT](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does windowed SAT re-synthesis with satisfiability don't-cares and equal-size plateau moves shrink any published circuit below its record: SUM_n (n = 11..16), MAJ_n (n = 11, 13, 15), SORT_n (n = 12..16)?
- **Hypotheses:** B2 basis and functions exactly as in STATEMENT.md; start circuits are the circuit_improvement files at commit 451e420; windows are convex gate sets of 4 to 8 gates with at most 7 window inputs; a replacement must match the window outputs on every occurring window-input pattern.
- **Why it matters:** any smaller circuit is a new upper bound (no optimality is known at these n); a clean failure tells the next session to change the method, not repeat it.
- **First experiment:** search.py on each start circuit, 4 processes at a time, about 12 minutes per circuit with plateau moves, CaDiCaL conflict budget 200k per SAT call.
- **Falsified if:** no circuit drops below its record within the budget.
- **Stop when:** CPU budget of 3 CPU-hours (4 cores, about 45 minutes wall) is spent, or a record falls (then verify and record it first).
- **Changed since earlier attempts:** first attempt in this lab. Compared with the published tool (windowed exact re-synthesis), this adds don't-cares from occurring patterns and equal-size plateau moves.

## Outcome

Ran 2026-12-13 on a 4-core, 15 GB cloud machine, 4 processes at a time, 700 s wall per
circuit (14 circuits, about 2.7 CPU-hours), pattern don't-cares only, plateau moves on,
seed 11. Start circuits: circuit_improvement commit 451e420.

- **SORT_12: 58 -> 57, below the published 58** (Cirbo Table 5). Found at iteration 858.
  Recorded as `circuits/sort12_size57.ckt` and in `result.json`; `verify.py` accepts it.
  Reproduced bit for bit, run alone (618 s):
  `python3 problems/small_arithmetic_circuits/search.py <circuit_improvement>/circuits/sort/sort12_size58.ckt sort OUT.ckt --seed 11 --plateau --sdc-only --iters 870 --seconds 100000`
  (python-sat 1.9.dev27 with CaDiCaL 1.9.5, Python 3.13.)
- MAJ_13: 46 -> 45 (equals the published 45). SORT_16: 83 -> 82 (equals the published 82).
- No change: MAJ_11 (31), MAJ_15 (48), SORT_13 (62), SORT_14 (68), SORT_15 (73).
- SUM_11..16: see RESULT.md (finished after this note was written).

## Next question

Do full (observability) don't-cares find more, starting from SORT_12 = 57? Session
odc-windows.
