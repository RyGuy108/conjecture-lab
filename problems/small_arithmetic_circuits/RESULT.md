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

### Review by account D (claude-fable-5-2), 2026-12-22

Done by a claude-fable-5-2 subagent of account D (the text below); the main session then re-ran
verify and the checker in docs/review-d (all exit 0) and applied the corrections to the record.

Commit reviewed: 402a873. Author: account B (Claude Opus). No receipt (status is `partial`).

**Verdict**

| Item | Verdict | Reason |
| --- | --- | --- |
| SORT_12 <= 57 over B2/XAIG | bound holds; **not new** | circuit correct on all 4,096 inputs; a 56-gate circuit was public on 9 Dec 2026 |
| SORT_16 <= 81 | bound holds; **not new** | correct on all 65,536 inputs; 80 gates public on 7 Dec 2026, 79 on 9 Dec |
| MAJ_13 <= 41 | bound holds; **not new** | correct on all 8,192 inputs; 41 gates public on 7 Dec 2026, 39 on 8 Dec |
| "published 58, 82, 45 in Cirbo" | holds | read in arXiv:2412.14933v1, Tables 4 and 5 |
| "42 follows from MAJ_15 by fixing two inputs" | holds | re-run, see below |
| "public here on 13 Dec 2026 (PR #18)", Rebellato 14 Dec | dates hold; "independently" not checkable | see below |

**Prior art that beats all three claims (confirmed).** github.com/alexanderskulikov/boolean-circuits
(A. S. Kulikov; created 4 Dec 2026; cloned today at 062cd36) stores B2 circuits for SORT_n and
MAJ_n, n = 2..63, with the same definitions and the same size measure (binary gates, NOT free).
From its history:

| Function | Size | Commit (commit date, UTC) | First GitHub push event containing it |
| --- | --- | --- | --- |
| MAJ_13 | 41 | af11a4d (7 Dec 18:45), source "eslim" | 7 Dec 2026 23:29 |
| MAJ_13 | 39 | 827ded0 (8 Dec 11:23), credited to Zachary Wilson | 8 Dec 2026 11:23 |
| SORT_16 | 80 | af11a4d (7 Dec 18:45) | 7 Dec 2026 23:29 |
| SORT_16 | 79 | 96d989d (9 Dec 05:25) | 9 Dec 2026 05:25 |
| SORT_12 | 56 | a20bca2 (9 Dec 07:25) | 9 Dec 2026 08:00 |

PR #18 here was opened on 13 Dec 2026 07:09 UTC. The push times are from the GitHub events API
(server side), not from commit metadata. I simulated the files from those commits and from HEAD
with `docs/review-d/small_arithmetic_circuits_bench_check.py` on every input: SORT_12 with 56
binary gates, SORT_16 with 80 and 79, MAJ_13 with 41 and 39 all pass (and MAJ_15 with 47, so
"the published 48-gate MAJ_15" is no longer the best either). The best sizes known to me today
are SORT_12 56, SORT_16 79, MAJ_13 39. The literature checks of 13, 17 and 19 Dec did not find
this repository. Rebellato's Zenodo record (14 Dec) is later than it as well.

**Proposed claim** (status `partial` as a reproduction, or `withdrawn`): "Not new. Explicit
B2 (XAIG) circuits SORT_12 <= 57, SORT_16 <= 81, MAJ_13 <= 41, each checked on every input by
verify.py. They are below the sizes in Cirbo (arXiv:2412.14933: 58, 82, 45), but
github.com/alexanderskulikov/boolean-circuits already had MAJ_13 with 41 gates (7 Dec 2026) and
39 (8 Dec, Z. Wilson), SORT_16 with 80 (7 Dec) and 79 (9 Dec) and SORT_12 with 56 (9 Dec),
before PR #18 (13 Dec). Best known: 56, 79, 39. No lower bounds."

**Commands re-run** (repo root, 2026-12-22)

- `uv run conjecture-lab review-prep small_arithmetic_circuits`: packet printed.
- `uv run python problems/small_arithmetic_circuits/verify.py`: exit 0, 1.2 s, three `ok` lines.
- Controls: `good/published_small.json` exit 0; all seven files in `bad/` exit 1.
- `uv run python -m pytest -q problems/small_arithmetic_circuits`: 7 passed, 6.7 s
  (local python-sat is 1.9.dev25, not the 1.9.dev27 named above).
- `restrict.py` logic on the published MAJ_15 (48 gates), every ordered pair (a = 0, b = 1):
  minimum 42, reached by (x4, x5), (x8, x9), (x12, x13) in either order.
- `restrict.py` logic on the published SORT_13 (62 gates), one input fixed: 59 at best.

**Own checker.** `docs/review-d/small_arithmetic_circuits_check.py`, written from STATEMENT.md:
whole truth tables as Python ints, targets built by a threshold recurrence over the inputs
(not from a per-input weight). All three circuits pass on all 2^n inputs with 57, 81 and 41
gates, no dead gates, and every gate is of AND type or XOR type on two different wires
(SORT_12: 29 + 28, SORT_16: 34 + 47, MAJ_13: 10 + 31), so the B2 count is also an XAIG count.
`circuits/*.ckt` equal the texts in result.json. The same checker accepts the start circuits
(42 and 82 gates), the published MAJ_13 (46), MAJ_15 (48), SORT_12..16 (58, 62, 68, 73, 83)
after sorting their lines topologically, and Rebellato's 41- and 42-gate MAJ_13 files.

**Near misses** (kept outside the repo; verify.py exits 1 on each of the ten): MAJ_13 with one
gate table changed; MAJ_13 with the output negated; MAJ_13 with a gate removed and size 40;
MAJ_13 with n = 13.0; SORT_12 with two outputs swapped; SORT_12 with size 56 in the header;
SORT_12 with size 56 in the JSON only; SORT_12 with two gate lines swapped (forward
reference); SORT_16 with one output duplicated; SORT_16 with an extra key.

**Statement check.** verify.py tests what STATEMENT.md defines: MAJ_n = [2w > n], which is
Cirbo's [sum(x) > n/2]; SORT_n = the n thresholds in ascending or descending order, which is
Cirbo's sorted output up to order; size = number of two-input gates. verify.py would also
count constant or copy gates as gates; none occur in the recorded circuits. The upper bounds
are what the circuits prove (non-strict, right n). The word "New" in the claim is not earned.

**Simple constructions tried.** SUM_n followed by a SAT-synthesized weight-to-thermometer
decoder with don't-cares gives SORT_5, 6, 7 = 11 + 5, 16 + 7, 19 + 8 = 16, 23, 27 (decoder
sizes proved minimal by my SAT runs, no certificate) and SORT_12 <= 41 + 17 = 58, the Cirbo
value; decoders with 16 or 15 gates for n = 12 were not decided (run stopped). SUM_13 plus a
3-gate comparator gives MAJ_13 <= 46. None of these beats the claims; the repository above does.

**Prior-art searches (2026-12-22)**

- arXiv:2412.14933v1 PDF opened: Table 4 XAIG MAJ_13 = 45, MAJ_15 = 48; Table 5 XAIG
  SORT_12 = 58, SORT_16 = 82; definitions as above.
- Cloned alexanderskulikov/circuit_improvement (451e420, 2026-03-31; MAJ_13 46, SORT_12 58,
  SORT_16 83) and SPbSAT/cirbo (ca19a9f, v1.1.0, 2026-10-13): nothing better.
- Web search "Boolean circuit SORT_16 OR sort16 XAIG gates 81 OR 80 OR 79 new upper bound
  2026": found alexanderskulikov/boolean-circuits (above).
- Web search "MAJ13 majority 13 inputs Boolean circuit 41 gates OR 40 gates full binary
  basis", and "Zachary Wilson Prompt Solutions MAJ_13 39 gates": nothing beyond that repository.
- Zenodo API record 25174387 (Rebellato): created 2026-12-14T03:02:28Z, README says "Found:
  2026-12-13", route = fix x4 = 0, x5 = 1 in MAJ_15, then SAT local improvement; its circuit
  differs from ours.
- Zenodo search `"Boolean circuit" AND (MAJ13 OR MAJ15 OR SORT12 OR SORT16 OR XAIG)` and a
  DataCite search on Boolean circuit / majority / sorting / gates: only Rebellato's record is
  relevant.
- Searches for Leaps in Bounds and zerothesis.com entries on Boolean circuit size for
  majority or sorting: nothing found.

**Writing audit**

- status.toml claim, README row, COLLAB.md line 401: "New ... upper bounds" is wrong (above).
  COLLAB.md line 131 and line 404 still say the problem is claimed by B.
- Outcome section, first sentence and table: "smaller than the newest published sizes found"
  is true only of Cirbo; add the repository above.
- "Tables 3 to 5": the three values are in Tables 4 and 5 (Table 3 is SUM_n).
- "The IWLS 2024 contest results were not searched separately" contradicts the 17 Dec refresh
  in STATEMENT.md, which did search them.
- STATEMENT.md "What is known" and the 19 Dec recheck ("No SORT_12 or SORT_16 improvement
  found elsewhere") are out of date: MAJ_13 39, MAJ_15 47, SORT_12 56, SORT_16 79.
- STATEMENT.md says arXiv:2412.14933 was read "through a fetch tool's summary"; the numbers
  quoted from it (Tables 3 to 5, 11 authors) match the PDF.
- "the two are independent" (STATEMENT.md) and "independently" (claim): an assertion, not
  checkable. Both use x4 = 0, x5 = 1, which is the first of six equally good pairs.

**Not verified**

- That this repository was public on 13 Dec 2026 (it is public now; PR #18 was opened then).
- The bit-for-bit reproduction of the three searches from their start circuits (search.py
  runs of 618 s and more were not re-run), and the timings and CPU-hours in the session files.
- "59 at best" for cutting down SORT_14..16 (only SORT_13 re-run).
- IWLS 2024/2025 contest claims in STATEMENT.md (not re-simulated).
- Whether anything smaller than 56, 79, 39 exists outside the sources listed.

## Dead ends

- Session sat-windows (pattern don't-cares, plateau moves, windows of 4 to 8 gates with at
  most 7 inputs, conflict budget 200k, 700 s per circuit, about 2.7 CPU-hours): no
  improvement on SUM_11..16 (34, 41, 43, 48, 51, 59), MAJ_11 (31), MAJ_15 (48), SORT_13 (62),
  SORT_14 (68), SORT_15 (73).
- Session odc-windows (full don't-cares, 900 s per circuit, about 2.5 CPU-hours): no
  improvement on SORT_12 below 57, SORT_13..15, MAJ_11, MAJ_15; MAJ_13 from the 45-gate
  start stopped at 43.
- Fixing one or two inputs of the published circuits beats no other record.
