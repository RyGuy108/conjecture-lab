# Result: Ordered Ramsey numbers of the orderings of K4 minus an edge

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Every ordered Ramsey number R_ord(H1, H2) with H1, H2 orderings of K_4 minus an edge is
determined with certificates: explicit colourings for the lower bounds and LRAT-checked SAT
refutations for the upper bounds (D<ab> = all pairs of 1 < 2 < 3 < 4 except {a, b}). This is a
certified reproduction: every value equals the one in Overman et al.'s uncertified Minisat
Table 1 (Australas. J. Combin. 88 (2024)).

Diagonal:

| Ordering | Value | arXiv:2511.04364 Table 6 |
| --- | --- | --- |
| D12, D34 | 12 | 12 |
| D13, D24 | 14 | [14, 17] |
| D14 | 15 | [15, 16] |
| D23 | 13 | [13, 14] |

Off-diagonal (R_ord(H1, H2) = R_ord(H2, H1); the second column is the mirror pair, which has
the same value):

| Pair | Mirror pair | Value |
| --- | --- | --- |
| D12, D13 | D34, D24 | 14 |
| D12, D14 | D34, D14 | 14 |
| D12, D23 | D34, D23 | 13 |
| D12, D24 | D34, D13 | 14 |
| D12, D34 | (itself) | 13 |
| D13, D14 | D24, D14 | 15 |
| D13, D23 | D24, D23 | 14 |
| D13, D24 | (itself) | 15 |
| D14, D23 | (itself) | 14 |

arXiv:2511.04364 does not leave these cells open. Its Section 4.3 says of Table 6: "The lower
bounds shown here are the known exact Ramsey numbers, proven in [8] and [48]" ([48] is Overman
et al.); the intervals show that its flag-algebra upper bounds (17, 16, 14) do not reach three
of those values. What this record adds is a certificate for each value.

**Correction (2026-12-23, found in review).** Earlier versions of this record said the three
cells were open in arXiv:2511.04364 and were closed here. That misread the paper.

**Correction (2026-12-23).** The first version of this record (PR #108) said that Overman et
al.'s D13 entry (15) was wrong and that they print 14 for R_ord(D13, D14). Both statements came
from misreading their upper-triangular table (row 1-3 starts at column 1-3, not 1-2). Read
correctly, their table gives D13 = 14 and (1-3, 1-4) = 15, and every one of its 21 entries
agrees with the values here.

## How it was checked

- `python3 problems/ordered_ramsey_k4_minus_edge/verify.py` (under 2 s): 21 colourings in
  result.json, one at R - 1 for each of the 6 diagonal values and each of the 15 off-diagonal
  pairs, each checked over every 4-subset for a red copy of H1 or a blue copy of H2.
  Controls: 2 good, 11 bad (one-edge flip, claim one too strong, K_14 colouring claimed for
  K_15, D13 colouring relabelled D12, off-diagonal roles swapped, duplicate / out-of-range /
  reversed edges, empty list, float, truncated file).
- `python3 problems/ordered_ramsey_k4_minus_edge/verify_unsat.py` (under 1 s): rebuilds, with
  its own code, every refuted CNF and checks its SHA-256 against unsat.json, and checks that
  each split entry has exactly the 64 sign patterns of its six split edges. Diagonal entries:
  D12, D34, D23, D13, D24 at N = 12, 12, 13, 14, 14 (one CNF each), D14 at N = 15 (64 cubes; the first
  split edge {1, 2} is the edge the colour-swap unit fixes, so 32 of them are contradictory at
  once and the split is really 32 cubes).
  Off-diagonal entries (nine pairs; the mirror pairs follow by reversing the vertex order):
  (D12, D13), (D12, D14), (D13, D23) at N = 14 and (D12, D23) at N = 13 (one CNF each);
  (D12, D24) at 14, (D12, D34) at 13, (D13, D14) at 15, (D13, D24) at 15, (D14, D23) at 14
  (64 cubes each). With `K4E_LRAT_DIR=DIR` it also checks the size and SHA-256 of each proof
  file in DIR; a file that is not there is skipped without a message. Controls: 3 good, 11 bad.
  This script checks no proof: it shows that the recorded hashes belong to the CNFs of the
  stated (ordering, N, cube) and that every cube is listed. A record of a false bound whose CNF
  hash was recomputed passes it (six were tried in review, all exit 0).
- Why the CNFs prove the upper bounds is in verify_unsat.py's docstring. The only symmetry
  used is the colour swap, for diagonal entries only (unit clause x(1, 2) red); off-diagonal
  CNFs use none.
- Proofs: CaDiCaL 1.7.3 (Ubuntu package cadical 1.7.4-1), `cadical -q --lrat=true
  --binary=false F.cnf F.lrat`, on CNFs written by `search.py cnf` and `search.py cubes`
  (byte-identical to verify_unsat.py's rebuild). Diagonal: 69 text LRAT files, 2,260,144,153
  bytes, about 10 minutes of solver time. Off-diagonal: 324 files, 32,233,228,371 bytes; the
  cube runs took 2549, 1428, 1646, 822 and 483 s of solver time for (D12, D24), (D12, D34),
  (D13, D14), (D13, D24), (D14, D23) (longest single cube 264 s), and the four single CNFs
  under 3 minutes each. The proofs are kept outside the repo. Every file was accepted by
  lrat_check.c (gcc -O2), copied unchanged from problems/ordered_ramsey_five_vertex. The slower
  check_lrat.py (same source) accepted all 69 diagonal proofs, the four single off-diagonal
  proofs and 26 of the 64 (D12, D24) cube proofs; it was not run on the other 294 cube proofs,
  so the author's check of those rests on lrat_check.c alone. Both checkers were written in this
  repo.
- Proofs, second pass (2026-12-22/23, account D, off-CI): all 393 CNFs solved again with CaDiCaL
  3.1.1 (binary DRAT, default options); every proof accepted by drat-trim (commit 2e3b2dc, which
  also wrote a text LRAT proof), and that LRAT proof by lrat-check and by cake_lpr (commit
  2f20b14; exit 0 and "s VERIFIED UNSAT"): 393 of 393. Regenerated LRAT: 29,229,501,560 bytes.
- Stored proofs: the 69 diagonal ones are release assets listed in proofs/manifest.json, and
  cake_lpr checks them in CI (50 small ones on each pull request; 19 large ones when a pull
  request adds or changes them, and weekly). The 324 off-diagonal proofs were deleted after
  checking, so for them the record is that one run.
- `python3 -m pytest problems/ordered_ramsey_k4_minus_edge`: the two CNF builders agree byte for
  byte (diagonal, off-diagonal and cubes), the search reproduces D12, D34 and D23 end to end,
  the D13 witness reflects to a D24 witness, the recorded off-diagonal values match search.py,
  and both verify scripts accept the records.
- Tools: python-sat 1.9.dev27 (CaDiCaL 1.9.5) for the colourings; gcc 13; one 4-core cloud
  machine.

## Review

**Draft, 2026-12-23. The verdict is proposed and not signed: Ryan has not yet decided who signs
it.** (Ryan, 2026-12-22: keep these results marked unreviewed until a different model has checked
them.)

Drafted by account D's reviewer, model `claude-fable-5-2`, at commit
a7ea06fa836383441f67b8d18cdd59dcc65e029e (this folder is identical there to main a65a5cd, the
version the long runs used). Author: account B (Claude Opus; exact model id not recorded). No
receipt; the status stays `partial`.

**Proposed verdict: HOLDS WITH CORRECTIONS.** All 21 values hold. The corrections are to wording:
the record said it closes three cells that arXiv:2511.04364 leaves open, and that paper calls the
values known; it did not say that verify_unsat.py checks no proof; and two sentences were out of
date.

**The argument, re-derived by hand.**

- UNSAT gives the upper bound: the variables are the pairs of 1..N, one each; the clause of a
  4-subset in a colour is false exactly when that subset is a copy in that colour; all C(N, 4)
  subsets are present. So models are avoiding colourings. The value also needs monotonicity
  (restrict a colouring to fewer vertices).
- Colour-swap unit: exchanging colours maps the colourings avoiding (H, H) to themselves, so one
  with {1, 2} red exists if any does. For H1 != H2 it maps them to the colourings avoiding
  (H2, H1), a different set, so the unit is not justified there; the 324 off-diagonal CNFs have
  none.
- Cubes: an assignment satisfies the six units of exactly one of the 64 cubes, so refuting every
  "base + cube" refutes the base. verify_unsat.py requires all 64.
- 21 cells: reflection sends D<ab> to D<(5-b)(5-a)>, colour exchange swaps the roles. The 6
  diagonal entries are recorded; the 9 recorded off-diagonal entries and their 6 reflections are
  the 15 pairs of distinct orderings (3 pairs are their own mirror image). Lower bounds are
  recorded directly for all 21.

**What was run.**

- `docs/review-d/ordered_ramsey_k4_minus_edge_check.py`, separate code: 21 colourings; 393 CNFs
  rebuilt, equal to the pinned hashes and to the definition plus the listed units; the 21 cells
  covered; both symmetries on all colourings of K_5 and K_6. A second program by account D agrees.
- All 393 CNFs proved again (see "Proofs, second pass" above). The records of that run were audited
  against its logs: 393 distinct instances, every hash equal to its pin, no missing verdict.
- Repeated from CNFs built afresh, each accepted by drat-trim, lrat-check and cake_lpr: D23 N = 13,
  (D12, D13) N = 14, D14 cube 25, and cubes of (D12, D24), (D12, D34), (D13, D14), (D13, D24),
  (D14, D23): 8 of 8. The 69 stored diagonal proofs: cake_lpr accepts 69 of 69.
- The checkers can refuse: a cube's proof given with the neighbouring cube's CNF, 6 of 6 refused.
  (cake_lpr exits 0 when it refuses, so only its "s VERIFIED UNSAT" line counts.)
- This folder's scripts: verify.py 21 OK, verify_unsat.py 15 OK, controls 2 + 3 good accepted and
  11 + 11 bad rejected, 19 tests passed.

**Near misses.** Six false bounds, each with the CNF hash that verify_unsat.py itself would build:
R_ord(D12) <= 11, R_ord(D13) <= 13, R_ord(D14) <= 14, R_ord(D12, D13) <= 13, R_ord(D34, D24) <= 13,
R_ord(D13, D24) <= 14 (64 cubes). For each, CaDiCaL finds a model and the decoded colouring avoids
both patterns. verify_unsat.py accepts all six with exit 0, even with the proof field reading "no
proof exists". It rejects the same claim carrying the hash of the true N.

**Literature.** Read: Overman et al., journal pages 279 to 281 (all 21 entries of Table 1 equal the
values here); Brosch et al., Sections 1 and 4.3 with Table 6. Not opened: Balko, Cibulka, Král,
Kynčl 2015; Neidinger and West 2019; Lidický and Pfender, SIAM Review 2026; Damnjanović's thesis;
arXiv:2608.22350; the GitHub repositories named in STATEMENT.md. Not searched: MathSciNet, zbMATH,
Google Scholar.

**Least sure.** The 324 off-diagonal refutations: each was checked by three checkers in one run
whose proofs were then deleted; 6 of them were repeated.

**Missing before `proved`:** a frozen statement; stored proofs for the off-diagonal CNFs; a bad
control for "false bound, honest hash"; a receipt; the unread literature. The diagonal values are
nearest, since their proofs are stored and checked in CI.

## Dead ends

- D14 at N = 15 as one CNF: UNSAT after about 25 minutes of CaDiCaL 1.7.3 without a proof; the
  64-cube split was about 3.5 times faster in total and gave small proofs.
- Counting D14 colourings to try one-vertex extensions instead: more than 200,000 colourings of
  K_13 with {1, 2} red, so that route was dropped.
- Off-diagonal pairs (D12, D24) at 14, (D12, D34) at 13, (D13, D14) at 15, (D13, D24) at 15 and
  (D14, D23) at 14 each timed out at 600 s as one CNF; all were then split into 64 cubes.
