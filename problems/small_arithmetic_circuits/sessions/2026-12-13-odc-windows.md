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

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
