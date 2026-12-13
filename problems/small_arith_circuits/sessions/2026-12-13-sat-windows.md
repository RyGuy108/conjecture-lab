# Session: sat-windows (2026-12-13)

Problem: [Small B2 circuits for bit sums, majority and sorting bits](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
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

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
