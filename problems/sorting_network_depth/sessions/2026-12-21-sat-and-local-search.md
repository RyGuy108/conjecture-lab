# Session: sat-and-local-search (2026-12-21)

Problem: [Sorting networks: new depth or size records for 18 to 40 channels](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** For some `n` in `18..40`, can we construct an explicit `n`-channel sorting
  network whose `(size, depth)` pair strictly beats Bert Dobbelaere's live table (updated
  2026-12-19, read 2026-12-21), either by reducing depth below the listed minimum or by
  reducing comparator count at a listed Pareto depth?
- **Hypotheses:** A comparator network on `n` channels is a sequence of `d` layers of
  disjoint pairs `(i, j)` with `0 <= i < j < n` and total comparator count `s`. By the 0-1
  principle, it sorts all inputs iff it sorts every vector in `{0, 1}^n`. Two specific
  hypotheses motivate our attacks:
  1. Recent SAT depth records (`n = 27` `(152, 13)` and `n = 28` `(159, 13)` from Wang25)
     and Batcher odd-even merge entries (`n = 30..32` at depth 14, and SorterHunter Pareto
     points like `n = 26` `(141, 13)`, `n = 25` `(131, 13)`, `n = 24` `(122, 12)`, `n = 34`
     `(213, 15)`) were not optimized by multi-layer SAT re-synthesis with cardinality
     constraints, so re-synthesizing a 3-to-7 layer suffix or middle window with CaDiCaL/Kissat
     or running a fast bit-parallel C SorterHunter/SA optimizer can strictly reduce `size`
     at fixed `depth`.
  2. Extending Wang's reflection-symmetric prefix + greedy middle layer + SAT suffix method
     (`arXiv:2511.04107`) with stronger SAT solvers (`cadical300`/`kissat404`) and broader
     prefixes can test whether depth 13 is achievable for `n = 29, 30` or depth 12 for
     `n = 25, 26`.
- **Why it matters:** Any verified network strictly beating a Pareto pair in Dobbelaere's
  live table directly achieves the problem target and establishes a new upper bound for
  `S(n, d)` or `D(n)`. Even a negative depth search plus exact reproductions builds the
  independent verification infrastructure and maps dead ends for follow-up sessions.
- **First experiment:** Implement exact zero-float `verify.py`, good/bad controls, and
  `test_problem.py`; verify Dobbelaere's live networks for `n = 18, 27, 28, 30` as
  reproductions; then run windowed SAT re-synthesis (`cadical300`) and a fast C bit-parallel
  shrink search on `n = 27` `(152, 13)`, `n = 28` `(159, 13)`, and `n = 30` `(172, 14)`,
  followed by Wang-style depth searches for `n = 25, 26` (depth 12) and `n = 29, 30` (depth 13).
- **Falsified if:** (1) Windowed SAT proves UNSAT for strictly smaller suffixes/windows
  across all tested cuts and C local search fails to shrink any tested `(n, d)` target; and
  (2) Wang-style prefixes yield UNSAT or solver timeout for depth 12 (`n = 25, 26`) and
  depth 13 (`n = 29, 30`).
- **Stop when:** We obtain and independently verify one or more new `(size, depth)` records
  beating Dobbelaere's live table (and explore whether further depth/size records fall within
  the session budget), or exhaust our ~40-minute compute budget across both attacks, leaving
  time for full verification, tests, and documentation.
- **Changed since earlier attempts:** First attempt in this repository.

## Outcome

- Refreshed the literature check live on 2026-12-21: confirmed Bert Dobbelaere's table (updated `2026-12-19`, all `(size, depth)` Pareto pairs for `n = 18..40` unchanged from 2026-12-13), Wang (`arXiv:2511.04107v2`), and Tomar (`Zenodo 24845910`, size lower bounds only).
- Built the independent exact-integer bit-parallel `verify.py` (0-1 principle across all `2^n` inputs, zero floats, zero imports from `search.py`), 2 good reproduction controls (`dobbelaere_n18_s77_d12_repro.json`, `dobbelaere_n18_s78_d11_repro.json`), 10 bad controls, and `test_problem.py` (all passing).
- The search phase (`search.py` windowed SAT re-synthesis and Wang-style prefix + SAT search) did not finish before the session's model quota was exhausted; no new record claimed yet (`status` remains `open`).

## Next question

Starting from Dobbelaere's live `(152, 13)` (`n = 27`) and `(159, 13)` (`n = 28`) networks, can windowed SAT re-synthesis (`cadical300` with cardinality constraints) strictly reduce comparator count at depth 13?
