# Result: Largest subsets of Z/nZ that split into two or three sum-free sets (OEIS A396815, A396816)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Exact values of S_k(n) (definition in STATEMENT.md), each with a witness re-checked by
`verify.py` and, unless the value is n - 1, a CaDiCaL refutation of size value + 1 whose LRAT
proof drat-trim's `lrat-check` accepted (`verify_upper.py` rebuilds every refuted CNF and
matches its hash).

**New terms of A396816 (k = 3), n = 41..70:**

| n | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 | 50 | 51 | 52 | 53 | 54 | 55 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S_3(n) | 36 | 39 | 38 | 40 | 40 | 40 | 40 | 44 | 42 | 45 | 44 | 48 | 46 | 48 | 50 |

| n | 56 | 57 | 58 | 59 | 60 | 61 | 62 | 63 | 64 | 65 | 66 | 67 | 68 | 69 | 70 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S_3(n) | 52 | 50 | 52 | 52 | 55 | 52 | 53 | 56 | 56 | 60 | 60 | 58 | 59 | 60 | 65 |

a(41) = 36 settles the "concrete target" on Towell's tracker page. Composite n whose value
exceeds the divisor-lifting bound max (n/d) a(d): n = 51 (44 > 42), 57 (50 > 48),
62 (53 > 52), 68 (59 > 58); every other composite n in 41..70 attains it.

**New terms of A396815 (k = 2), even n = 42..72:**

| n | 42 | 44 | 46 | 48 | 50 | 52 | 54 | 56 | 58 | 60 | 62 | 64 | 66 | 68 | 70 | 72 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S_2(n) | 28 | 33 | 32 | 36 | 40 | 39 | 36 | 42 | 40 | 48 | 41 | 48 | 48 | 51 | 56 | 54 |

Odd n = 43..65 were computed too and agree with the published formula S_2(n) = 2·A211316(n)
(28, 36, 32, 32, 36, 36, 44, 38, 40, 40, 42, 52); those are reproductions, not new. Among even n = 42..72
only n = 62 (41 > 40) exceeds the lifting bound; the others attain it. S_2(49) = 32 also matches the A396815 comment.

**Reproductions:** every published term (A396815 n = 2..41, A396816 n = 2..40) was recomputed
and agrees; their upper bounds now also have checked LRAT proofs (the published values had
solver agreement only).

Scope: values only for the n listed (k = 3: all n <= 70; k = 2: all n <= 66 and even n <= 72). No
general formula is claimed. The proofs are of the CNF that `verify_upper.py` describes; the
argument that UNSAT of that CNF implies the bound is in its docstring and is exercised by
`test_good_colourings_satisfy_the_cnf`.

## How it was checked

All runs on one core (`nice -n 10`), 2026-12-21, CaDiCaL 1.7.3 (`/usr/bin/cadical`),
drat-trim `lrat-check` (`/home/claude/tools/drat-trim/lrat-check`), Python 3.13.

- Witnesses: `python3 problems/sumfree_partition_cyclic/verify.py` (direct enumeration of all
  pairs in each part; also requires agreement with the published terms where they exist).
  Controls: `controls/verify/good` (4 files), `controls/verify/bad` (13 near misses: value off
  by one, 0 or n used, an element in two parts, one element moved into a part where it makes a
  sum, two parts for k = 3, below a published term, float, truncated, duplicate entry, ...).
- Upper bounds: `python3 problems/sumfree_partition_cyclic/verify_upper.py` rebuilds each CNF
  (own code), matches clause count and SHA-256, requires a recorded accepted lrat-check run,
  and requires the matching witness of size m - 1 in result.json. Controls in
  `controls/verify_upper/{good,bad}`.
- Regenerate the data (from the repo root):
  - witnesses: `python3 problems/sumfree_partition_cyclic/search.py scan 2 2 41`,
    `scan 3 2 41`, `scan 3 42 70 --cap 600`, `scan 2 42 66 --cap 600`,
    `scan 2 68 72 --even --cap 600` (later scans use earlier values for the lifting start;
    any SAT model is a valid witness, so a rerun may record a different partition);
  - each proof: `python3 problems/sumfree_partition_cyclic/search.py prove K N M --dir
    SCRATCH --checker /home/claude/tools/drat-trim/lrat-check --cap 900` with M = value + 1,
    for every (K, N) in result.json with value < N - 1 (the list is generated from result.json;
    see `upper_bounds.json` for each run's solve and check times, proof size and SHA-256).
    The CNF and proof are deleted after checking; the solver is deterministic for a fixed CNF,
    so the same command regenerates them.
- Checker sanity test: removing one clause from a refuted CNF (k = 3, n = 41, m = 37) makes
  lrat-check reject the same proof ("c FAILED: multiple literals unassigned in hint").
- `PYTHONPATH=src python3 -m pytest -q problems/sumfree_partition_cyclic`: brute force
  reproduces the published terms for small n (k = 2: n <= 10, k = 3: n <= 8); verify.py agrees
  with brute force on 500 random colourings; the two CNF builders agree; random good
  colourings satisfy the CNF under the assignment of the soundness argument; every new term
  has a run.
- Totals for the 120 refutations (upper_bounds.json): 804 s of solving, 169 s of checking.
  Slowest: k = 3, n = 61, m = 53 (122 s, 496 MB proof, checked in 9 s); n = 62 (94 s, 477 MB),
  69 (86 s), 67 (84 s), 68 (68 s); k = 2, n = 61 (53 s). All others under 35 s. verify.py and
  verify_upper.py each finish in under a second.
- Process note: while switching the k = 2 scan to even n, a second scan process kept running
  for a few minutes (two cores briefly) and both wrote result.json. That cannot affect the
  claim: every recorded witness passes verify.py and every non-full value has its own refuted,
  hash-matched CNF of size value + 1 (verify_upper.py and `test_recorded_runs_cover_new_terms`).

## Review

None yet. The status is `partial` (finite table); no review receipt.

## Dead ends

- k = 2, n = 74: m = 49 is SAT at once (witness found, not recorded), m = 50 did not finish in
  about 4 minutes; the scan was stopped there for time. n = 74 and above are not covered.
- k = 2 odd n beyond 61 and k = 3 beyond 70 were not attempted (time budget).
- No symmetry breaking beyond colour precedence was used (e.g. multiplication by units of
  Z/nZ); it was not needed in this range but would be the first thing to add for larger n.
