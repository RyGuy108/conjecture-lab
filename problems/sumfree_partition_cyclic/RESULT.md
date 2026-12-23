# Result: Largest subsets of Z/nZ that split into two or three sum-free sets (OEIS A396815, A396816)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Exact values of S_k(n) (definition in STATEMENT.md), each with a witness re-checked by
`verify.py` and, unless the value is n - 1, a CaDiCaL refutation of size value + 1 whose LRAT
proof drat-trim's `lrat-check` accepted (`verify_upper.py` rebuilds every refuted CNF and
matches its hash).

**A396816 (k = 3) beyond the OEIS data, n = 41..70 (known, see Review):**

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
  colourings satisfy the CNF under the assignment of the soundness argument; every term beyond the OEIS data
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

### Review by account D (claude-fable-5-2), 2026-12-22

Done by a claude-fable-5-2 subagent of account D (the text below); the main session then re-ran
verify and the checker in docs/review-d (all exit 0) and applied the corrections to the record.

Commit reviewed: 402a873. Author: account A (Claude Opus). No receipt (status stays `partial`).

**Verdict per item**

- Values S_3(n), n = 41..70, and S_2(n), even n = 42..72 (46 values): **hold** as exact values.
  Lower bounds: all witnesses pass my checker. Upper bounds: re-proved by me with a different CNF
  and my own LRAT checker (below); the author's off-repo proofs were not re-checked.
- "New terms": **not enough**. The values are not in the OEIS data (A396815 still ends at n = 41,
  A396816 at n = 40, fetched 2026-12-22), but a public page, https://jeffdoesmath.com/research
  (H. "Jeff" Narasimhan), gives both sequences for every n <= 100 with a witness for each term and
  says each new term has a drat-trim-checked DRAT proof. Its source says the section exists "since
  2026-12-17" and loads `/research/sumfree-data.js?v=2026-12-17`, four days before this work. All
  58 values recorded here beyond the OEIS data (the 46 claimed terms and the 12 odd-n k = 2 terms)
  equal that file's values, and all 198 of its witnesses pass my checker. The date is the page's
  own; I found no Wayback snapshot to confirm it. STATEMENT.md's literature check does not have
  this page.
- Reproduction of published terms (A396815 n <= 41, A396816 n <= 40) and of odd n = 43..65 for
  k = 2: **holds** (same checks; for odd n the upper bound is also the one-line bound 2*A211316(n)).

**Commands re-run** (repo root, macOS arm64, Python 3.14, 2026-12-22)

- `uv run conjecture-lab review-prep sumfree_partition_cyclic`: packet printed.
- `python3 problems/sumfree_partition_cyclic/verify.py`: exit 0, 137 witnesses, 0.1 s. Controls:
  4 good accepted, 13 bad rejected.
- `python3 problems/sumfree_partition_cyclic/verify_upper.py`: exit 0, 120 CNFs rebuilt and
  hash-matched, 0.6 s. Controls: 2 good accepted, 12 bad rejected.
- `PYTHONPATH=src uv run python -m pytest -q problems/sumfree_partition_cyclic`: 17 passed, 2.4 s.

**Own checker** (`docs/review-d/sumfree_partition_cyclic_check.py`, with
`docs/review-d/sumfree_partition_cyclic_lrat.c`)

- Static run (no arguments, 0.3 s): all 137 partitions are disjoint, inside 1..n-1, sum-free
  (x = y included) and of the stated size; result.json equals the OEIS data fetched today;
  verify.py's PUBLISHED lists equal that data; S_2(n) = 2*A211316(n) for every recorded odd n
  (3..65), with the A211316 formula checked against its OEIS terms for n = 2..71; the 46 values in
  the `claim` and the tables above equal result.json; every value satisfies v <= n - 1,
  v <= k*A211316(n), S_3 >= S_2 and v >= (n/d) S_k(d) for all d | n; the lifting exceptions listed
  above (k = 3: 51, 57, 62, 68; k = 2: 62) are exactly right; brute force gives the same S_2(n) for
  n <= 11 and S_3(n) for n <= 9; upper_bounds.json holds exactly the 120 triples (k, n, value + 1)
  with value < n - 1, and its times sum to 804 s and 169 s.
- Upper bounds: for all 120 triples I built my own CNF (it counts used elements with a
  different counter and does not force disjoint parts; soundness argument in the file's docstring),
  ran CaDiCaL 3.1.1 with `--lrat=true --binary=false`, and checked each proof with my own LRAT
  checker (RUP hints only, about 100 lines of C). All 120 were UNSAT and VERIFIED: 815 s of
  solving, 125 s of checking, 3.9 GB of proofs (deleted). This covers every n in the claim
  (k = 3: n = 15..70; k = 2: n = 6..66 and 68, 70, 72). For all 137 (k, n) the same CNF at
  m = value was SAT and the model decoded to a valid partition. Controls on my checker: 30 of 40
  proofs were rejected after one CNF clause was replaced by a tautology (the other 10 clauses were
  not used by the proof), and a proof with its last line removed was rejected.
- Limits: my LRAT checker is new and has no independent audit; drat-trim was not run; the
  author's LRAT files and their recorded SHA-256 values could not be compared with anything.

**Near misses tried** (kept outside the repo), all rejected: for verify.py, a part with only
1 + 1 = 2, a part with only a wrap-around sum (40 + 41 = 38 mod 43), one unused element added to
the k = 2, n = 72 witness, `true` in place of 1, an element written as x + n and as x - n, the
value as a string, the value one less; for verify_upper.py, self-consistent records with
m = value and m = value + 2 (hash recomputed), n = 71, `"c VERIFIED\n"`, `checker_exit: false`,
`lrat_bytes: 0`, an upper-case hash, a missing field. Two inputs are accepted: a record whose
`lrat_sha256` is replaced by 64 zeros, and the same run listed twice. The first is the known
limit of verify_upper.py: it checks that the CNF is the right one and that a checker run was
recorded, not that a proof exists.

**Statement check.** The definition agrees with both OEIS entries (x, y, z not necessarily
distinct; 0 is excluded because 0 + 0 = 0; "partitioned into k sum-free sets" with empty sets
allowed, as a(2) = 1 for k = 2 shows). verify.py tests that definition. The claim's direction and
ranges match the data: each value has a partition of that size and a refutation of value + 1.
The word "New" is the overclaim (above). Proposed claim opening: "Exact values (finite range),
beyond the OEIS data as of 2026-12-22 but not first: the same values for n <= 100 are on
jeffdoesmath.com/research (dated 2026-12-17 there, DRAT-checked per that page); independent
confirmation with witnesses and LRAT proofs: A396816(n) = S_3(n) for n = 41..70 = ...", and
"New terms" removed from RESULT.md, STATEMENT.md's verdict and the COLLAB.md note.

**Prior-art searches** (2026-12-22)

- oeis.org `search?q=id:A396815&fmt=text`, `id:A396816`, `id:A211316`, and both b-files: data and
  definitions as in STATEMENT.md; no new terms or extension notes.
- Web search `A396816 OR A396815 sum-free sets Z/nZ partitioned three sum-free a(41)`: the OEIS
  entries, Towell's repositories, and jeffdoesmath.com (above). I fetched /research, /cv and
  `/research/sumfree-data.js`; SHA-256 of the data file as fetched: b53357e2...2b2fc3.
- DataCite `"sum-free" cyclic`: A. Towell, "Sum-Free Partitions in Finite Abelian Groups and
  Multiplicative Schur Numbers", Zenodo 10.5281/zenodo.19058652 (v2 dated 2026-06-10, submitted
  to J. Integer Seq. per its abstract), the working paper behind the two sequences; cyclic groups
  only to order 40. STATEMENT.md says its DataCite queries found "nothing on these quantities";
  this record should be cited there.
- raw.githubusercontent.com `queelius/computational-frontier`, sumfree-partition-zmod-3 README:
  a(41) still listed as the first open target.
- `gh search code A396816`: Towell's repositories and this one only.
- leapsinbounds.org and zerothesis.com front pages: integer Schur and weak Schur numbers only.
- Research-paper search `maximum subset of cyclic group Z_n covered by k sum-free sets`: nothing.
- One-line theory: none of the 46 values equals k*A211316(n); 34 of them equal the divisor
  lifting bound (the other 12 are k = 3 at the primes 41, 43, 47, 53, 59, 61, 67 and at 51, 57,
  62, 68, and k = 2 at 62), which gives only the lower bound.

**Writing audit**

- RESULT.md "All others under 35 s": upper_bounds.json has k = 2, n = 63, m = 43 at 52 s.
- RESULT.md Dead ends, "k = 2 odd n beyond 61 ... were not attempted": n = 63 and 65 are recorded
  (and listed in Outcome); should read "beyond 65".
- sessions/2026-12-21-sat-extend.md: "odd n = 43..61" (data has 43..65) and "n = 61, 62, 67, 68,
  69 (75-120 s)" (n = 68 took 68 s, n = 61 took 122 s).
- STATEMENT.md Verdict and "What would count", RESULT.md headings, COLLAB.md note: "new terms".

**Not verified**

- The author's LRAT proofs (off-repo) and the recorded drat-trim `lrat-check` runs.
- The DRAT proofs behind the external page (not published there) and the date it went up.
- Values on the external page for n > 72 (k = 2) and n > 70 (k = 3): only their witnesses (lower
  bounds) were checked.
- The Zenodo PDF was not opened (abstract only, via DataCite).

## Dead ends

- k = 2, n = 74: m = 49 is SAT at once (witness found, not recorded), m = 50 did not finish in
  about 4 minutes; the scan was stopped there for time. n = 74 and above are not covered.
- k = 2 odd n beyond 61 and k = 3 beyond 70 were not attempted (time budget).
- No symmetry breaking beyond colour precedence was used (e.g. multiplication by units of
  Z/nZ); it was not needed in this range but would be the first thing to add for larger n.
