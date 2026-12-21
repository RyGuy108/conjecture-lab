# Session: drat-trim-lrat-check (2026-12-21)

Problem: [Graphs with no regular induced subgraph on six vertices: lower bounds for N_6 and N_{>=6}](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Do the 10 LRAT proofs in proofs/ pass drat-trim's lrat-check on the CNF verify.py builds itself?
- **Hypotheses:** The recorded CNF encoding is correct as argued in the verify script's docstring; the proof files are the ones recorded (checked by hash first).
- **Why it matters:** AGENTS.md: a solver UNSAT counts as proof only with an independently checked certificate; until now only this repo's own checkers had run.
- **First experiment:** Write verify.py's build_cnf clause list for each refutation in result.json as DIMACS (same order), gunzip the proof, run `nice -n 10 timeout 3600 lrat-check X.cnf X.lrat`.
- **Falsified if:** A hash mismatch, or lrat-check printing anything but `c VERIFIED`.
- **Stop when:** Every recorded proof checked or recorded as not checked; 2-hour timeout per proof.
- **Changed since earlier attempts:** First run of an established checker on these proofs (drat-trim commit 2e3b2dc, installed on Ryan's yes).

## Outcome

All 10: `c VERIFIED` (exit 0), under 1 s each. Details in drat_trim_lrat_check.log; RESULT.md and the status.toml claim updated. The uncertified CaDiCaL runs (C_5[C_5] minus 2 or 3 vertices, witness deletions, Cayley bases) have no proofs kept and stay evidence.

## Next question

A separate review receipt, on a different model or by a person, re-running these checks; cake_lpr as a second established checker if it becomes available.
