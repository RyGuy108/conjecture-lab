# Rules for agents in conjecture-lab

This repo turns conjectures and theorems into reproducible checks: search programs,
independent verify scripts, and Lean 4 proofs. A confident claim without a reproducible
check is worse than no claim. These rules bind every agent and person working here.

## Working a problem

1. Create the record: `uv run conjecture-lab new <slug> --title "..." [--lean]`.
2. **Literature check first.** Before any search or proof, fill in the Literature check in
   STATEMENT.md: what is known, with citations (authors, title, venue, year, and DOI, arXiv
   id, or URL), plus the searches you ran. Cite only sources you have opened; when you
   repeat a citation from another source, say whose it is. If the
   literature already settles the statement, record that and stop unless the task is to
   reproduce it.
3. **State it precisely.** Define every symbol, domain, and edge case. A Lean statement must
   say exactly what STATEMENT.md says; a proof of the wrong statement proves nothing.
4. **Build test-first:** `search.py` looks for (counter)examples and records what it finds;
   `verify.py` re-checks it; `test_problem.py` tests both.
5. **Record** the outcome in RESULT.md: what was shown, the exact commands that reproduce
   it, tool versions, and run times.

## Rules for claims

- **No claim without a check.** `proved` or `disproved` needs a verify script that exits 0,
  a Lean theorem listed in `lean_theorems`, or both. `partial` states exactly what was
  checked (for example "no counterexample for n ≤ 10^6") and how.
- **No `sorry`, `admit`, `axiom`, or `native_decide`** in the Lean module of a settled
  problem. Every declaration in it may depend only on `propext`, `Classical.choice`, and
  `Quot.sound`. `conjecture-lab audit-lean` enforces this, and leanchecker re-checks the
  compiled module in the kernel.
- **Re-verify counterexamples independently.** `verify.py` re-checks from the recorded data
  with different, simpler code. It never loads `search.py` or other code in `problems/`;
  the check flags such imports, and the reviewer confirms independence. Use exact
  arithmetic (integers, fractions, sympy); a float computation is evidence, not proof.
- **Solver answers need certificates.** A SAT or SMT "unsatisfiable" counts as proof only
  with an independently checked certificate (for example DRAT or LRAT checked by drat-trim
  or cake_lpr) or a Lean proof. Without one, record it as computational evidence.
- **Separate-agent review before any status change.** A reviewer who did not do the work
  re-runs the checks, compares the Lean statement with STATEMENT.md, and writes the Review
  section of RESULT.md; set `reviewed_by` to that reviewer. Never review your own work.
- **Record dead ends** in RESULT.md: approaches tried, why they failed, ranges searched.
  Do not delete them.
- **Never weaken a check to pass it.** Do not edit CI, the checker, a test, or a recorded
  witness to make a claim pass. Fix the claim or downgrade its status.

## Checks

`make check` runs what CI runs: pytest, record checks with every settled problem's verify
scripts, `lake build` with leanchecker, and the axiom audit. See README.md for each step.
