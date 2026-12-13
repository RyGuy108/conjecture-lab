# Constant-weight codes: new lower bounds in Brouwer's table

- **Field:** math (coding theory)
- **Source:** A. E. Brouwer's tables of lower bounds for constant-weight codes (cited by the
  paper below; not opened here); C. Dzoba, "New lower bounds for binary constant-weight codes
  from prescribed-automorphism search, and two quantum codes meeting their upper bounds",
  arXiv:2610.24025.
- **Added:** 2026-12-13

## Statement

A(n, d, w) is the largest number of words in {0,1}^n, each of Hamming weight exactly w, with
pairwise Hamming distance at least d (d even). **Target (one cell at a time):** an explicit
code C of length n, weight w and minimum distance ≥ d with |C| larger than the lower bound
for A(n, d, w) in Brouwer's table at the time of the check.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "codetables.de quantum codes qubit n up to 128 gaps lower upper bound new
    stabilizer codes found 2026 arXiv": found arXiv:2610.24025 (constant-weight codes) and
    arXiv:2611.08744 (qubit tables, supercomputer).
  - Brouwer's live table itself: not opened yet. Open it first, before any session.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - C. Dzoba, arXiv:2610.24025 (15 Oct 2026; says it was written by Claude under the
    author's direction). Prescribed-automorphism search: fix a permutation group, take
    unions of its orbits, solve maximum-weight independent set on the orbit conflict graph
    (weighted branch and bound, then iterated local search). One laptop, at most four
    processes. Raised d = 6 cells: A(27,6,11) ≥ 19305, A(27,6,12) ≥ 24453,
    A(28,6,10) ≥ 18642, A(28,6,9) ≥ 11154 in round 1; round 2 improved A(29,6,10),
    A(29,6,11), A(29,6,9), A(28,6,10), A(27,6,12), A(28,6,9), A(27,6,13) (values not
    recorded here). Searches were time-capped; no optimality claimed.
- **What is known:** the table's lower bounds, plus the improvements above for d = 6,
  n = 27..29. Other AI-agent groups now work these tables.
- **Verdict:** open table cells. New only if above the live table value on the day checked.

## Target screen

- **Why this target:** explicit finite witnesses with a trivial exact check, and a recent
  paper improved cells on a laptop, so other (d, n) blocks are likely loose.
- **Best known and the gap:** per cell, Brouwer's lower bound versus the upper bound in the
  same table. Choose cells the October paper did not touch: d = 8 or 10, or d = 6 with
  n outside 27..29.
- **What would count:** any cell raised above the live table. Partial: exact reproductions of
  table values by the same method, and recorded negative searches (groups and cells tried).
- **First attack:** the October paper's method (prescribed automorphism group, orbit conflict
  graph, maximum-weight independent set) on d = 8, n = 24..32, with cyclic and affine groups
  first.

## Plan

search.py builds orbits and the conflict graph and runs a MWIS solver (C helper if needed);
a code goes to result.json as a list of integer bitmasks with n, d and w. verify.py checks
every word has weight w and every pair has distance ≥ d with int popcounts, and counts the
words.
