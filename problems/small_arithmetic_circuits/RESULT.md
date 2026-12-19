# Result: Small Boolean circuits for SUM, MAJ and SORT

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

Three XAIG (equivalently B2) circuits smaller than the newest published sizes found
(STATEMENT.md, Literature check, searched 2026-12-13):

| Function | Gates here | Published | File |
| --- | --- | --- | --- |
| SORT_12 | 57 | 58 | `circuits/sort12_size57.ckt` |
| SORT_16 | 81 | 82 | `circuits/sort16_size81.ckt` |
| MAJ_13 | 41 | 45 | `circuits/maj13_size41.ckt` |

Published sizes are from Averkov et al., Cirbo, arXiv:2412.14933 (AAAI-25), Tables 3 to 5.
All three are upper bounds only; no lower bound is claimed. The IWLS 2024 contest results
were not searched separately.

The MAJ_13 gap is partly not new: fixing x4 = 0 and x5 = 1 in the published 48-gate MAJ_15
circuit and simplifying already gives 42 gates (`restrict.py`). The search took that to 41.
For SORT_12, cutting down the published SORT_13..16 circuits the same way gives 59 at best,
so 57 is not explained by this.

## How it was checked

- `python3 problems/small_arithmetic_circuits/verify.py` (exit 0, under 1 s): parses each
  circuit in `result.json`, requires every gate operand to be defined on an earlier line,
  recounts the gates, evaluates the circuit on every input (4,096, 65,536 and 8,192) one at
  a time in plain integers, and compares with the definition (SORT_n output i is
  [w(x) >= i], either order; MAJ_n is [2w > n]). It imports nothing from the search code.
- Controls: `controls/verify/good/published_small.json` (published SUM_3, MAJ_3, SORT_5) is
  accepted; seven near misses in `controls/verify/bad/` are rejected (a flipped gate table,
  an understated size, a forward reference, MAJ with even n, a wrong family label, a
  truncated circuit, a missing SORT output).
- `test_problem.py` re-simulates every recorded circuit with search.py's bit-parallel
  simulator, checks the .ckt files against result.json, checks the start circuits, and checks
  `restrict.py` and the search on small cases (`python3 -m pytest -q problems/small_arithmetic_circuits`, 7 passed).
- search.py checks the whole circuit on all inputs after every accepted window change.
- Each result reproduces bit for bit from its start circuit with the commands in the session
  files (`sessions/2026-12-13-sat-windows.md` for SORT_12, 618 s;
  `sessions/2026-12-13-odc-windows.md` for SORT_16 and MAJ_13). Python 3.13, python-sat
  1.9.dev27 (CaDiCaL 1.9.5), one core of a 4-core cloud machine. Start circuits from
  alexanderskulikov/circuit_improvement commit 451e420.

## Review

Not reviewed. New upper bounds are `partial` here and need no review receipt, but a second
check by account A or Ryan is welcome.

## Dead ends

- Session sat-windows (pattern don't-cares, plateau moves, windows of 4 to 8 gates with at
  most 7 inputs, conflict budget 200k, 700 s per circuit, about 2.7 CPU-hours): no
  improvement on SUM_11..16 (34, 41, 43, 48, 51, 59), MAJ_11 (31), MAJ_15 (48), SORT_13 (62),
  SORT_14 (68), SORT_15 (73).
- Session odc-windows (full don't-cares, 900 s per circuit, about 2.5 CPU-hours): no
  improvement on SORT_12 below 57, SORT_13..15, MAJ_11, MAJ_15; MAJ_13 from the 45-gate
  start stopped at 43.
- Fixing one or two inputs of the published circuits beats no other record.
