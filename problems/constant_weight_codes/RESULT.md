# Result: Constant-weight codes: new lower bounds in Brouwer's table

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

<What was established, in one or two sentences, with every bound. It must match `claim` in
status.toml. For a counterexample, give the object itself or the data file that holds it.>

## How it was checked

<Each check and the exact command that reproduces it: verify scripts and their controls,
Lean theorems, solver runs with versions and run times.>

## Review

<Who reviewed the latest status change, with which model, at which commit; what they re-ran
and what they concluded. The receipt in reviews/ is the machine-checked record.>

## Dead ends

- 2026-12-13, account B, prescribed-automorphism orbit search (orbit_search/, our own C code:
  orbits, conflict graph, iterated local search for maximum-weight independent set), table
  read 2026-12-13:
  - d = 8, n = 22..32, 19 cells: best 50-75% of the table (sessions/2026-12-13-d8-orbits.md).
    Large groups have no admissible orbits at d = 8.
  - d = 6, w = 5, 6, n = 29..33, 10 cells, more than 300 runs: ties at A(31,6,5) = 372,
    A(32,6,5) = 416, A(33,6,5) = 462; every other cell below the table, closest
    A(33,6,6) 1829/1870 and A(31,6,6) 1426/1457 (sessions/2026-12-13-d6-w5w6-n29-33.md).
  - Every (cell, group, order, admissible orbits, best size, cap, seed) is in
    orbit_search/summary_pass1.txt and orbit_search/summary_pass2.txt.
