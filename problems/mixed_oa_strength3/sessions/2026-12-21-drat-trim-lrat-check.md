# Session: drat-trim-lrat-check (2026-12-21)

Problem: [Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does the a = 13 regular-block LRAT proof (1.56 GB, SHA-256 52fb9fe2...) pass drat-trim's lrat-check on the CNF sat/regular_sat.py builds?
- **Hypotheses:** The recorded CNF encoding is correct as argued in the verify script's docstring; the proof files are the ones recorded (checked by hash first).
- **Why it matters:** AGENTS.md: a solver UNSAT counts as proof only with an independently checked certificate; until now only this repo's own checkers had run.
- **First experiment:** Rebuild the CNF with `regular_sat.py encode 5 4 13 1,2`, compare its SHA-256 (ca3a3af9...), hash the proof in /home/claude/work/r7_scratch_oa, run `nice -n 10 timeout 7200 lrat-check a13.cnf a13.lrat`.
- **Falsified if:** A hash mismatch, or lrat-check printing anything but `c VERIFIED`.
- **Stop when:** Every recorded proof checked or recorded as not checked; 2-hour timeout per proof.
- **Changed since earlier attempts:** First run of an established checker on these proofs (drat-trim commit 2e3b2dc, installed on Ryan's yes).

## Outcome

Hashes match; lrat-check prints `c VERIFIED` (exit 0) in 31.5 s. Details in drat_trim_lrat_check.log; RESULT.md and the status.toml claim updated. The counting proof in regular_bound.py remains the primary argument.

## Next question

A separate review receipt, on a different model or by a person, re-running these checks; cake_lpr as a second established checker if it becomes available.
