# Session: drat-trim-lrat-check (2026-12-21)

Problem: [m-bipartite Ramsey numbers BR_m(K_{s,s}, K_{t,t})](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Do the 20 CaDiCaL 1.7.3 LRAT proofs behind the upper bounds (unsat.json) pass drat-trim's lrat-check, an established checker, on the CNFs verify_unsat.py rebuilds?
- **Hypotheses:** The recorded CNF encoding is correct as argued in the verify script's docstring; the proof files are the ones recorded (checked by hash first).
- **Why it matters:** AGENTS.md: a solver UNSAT counts as proof only with an independently checked certificate; until now only this repo's own checkers had run.
- **First experiment:** Rebuild each CNF with verify_unsat.dimacs, compare size and SHA-256 with unsat.json, compare each proof file (/home/claude/work/r9_scratch_brm/lrat*/) with its recorded size and SHA-256, then run `nice -n 10 timeout 7200 lrat-check BR.cnf BR.lrat`.
- **Falsified if:** A hash mismatch, or lrat-check printing anything but `c VERIFIED`.
- **Stop when:** Every recorded proof checked or recorded as not checked; 2-hour timeout per proof.
- **Changed since earlier attempts:** First run of an established checker on these proofs (drat-trim commit 2e3b2dc, installed on Ryan's yes).

## Outcome

All 20 proofs: hashes match the record and lrat-check prints `c VERIFIED` (exit 0), 0.02 s to 23.4 s (K_{13,17}, 1.01 GB). Details in drat_trim_lrat_check.log; unsat.json's lrat_checks, RESULT.md, STATEMENT.md and the status.toml claim updated. Status stays partial until a review receipt.

## Next question

A separate review receipt, on a different model or by a person, re-running these checks; cake_lpr as a second established checker if it becomes available.
