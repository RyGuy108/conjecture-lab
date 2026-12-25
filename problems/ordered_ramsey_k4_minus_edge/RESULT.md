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

**Correction (2026-12-23, found in the draft review of that day).** Earlier versions of this record said the three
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
  hash was recomputed passes it (six were tried in the unsigned draft review of 2026-12-23 and two more in the review of 2026-12-25, all exit 0).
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
- Stored proofs: the 69 diagonal proofs of the second pass (not the author's files; the
  `lrat_sha256` values in unsat.json are the author's and equal the stored ones only for the 32
  contradictory D14 cubes, whose proofs have 19 bytes) are release assets listed in proofs/manifest.json, and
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

### Review by account D, 2026-12-25 (all 21 values; a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the author is account B on a Claude Opus model, so this is another
model, and no person has reviewed the record. Commit reviewed: 39cdbf8e7e3c8b8e78799390426dacbdea36dbca (the folder is unchanged since
1533814, where the work started on 2026-12-24). The long solver runs were done by a helper on the same model under
my direction; I checked its findings myself as listed below. The checker is
`docs/review-d/ordered_ramsey_k4_minus_edge_fable_check.py` (standard library, integers only, nothing imported from
`problems/`; its encoder was written from STATEMENT.md before the author's programs were read).

**Verdict: the 21 values hold. No value is presented as a discovery, and none is one: this is a reproduction of
Table 1 of Overman, Alm, Coffey and Langhoff.** Eight defects of wording were found; none changes a value. All are
corrected in this commit (list below).

What was done.

- Lower bounds. All 21 recorded colourings pass a brute force over all 4-subsets written from the definition
  (`lower`). A CNF built by the checker at N = R - 1 is satisfiable for all 21 pairs, and each model passes the same
  brute force. Separately I wrote a second encoding of my own, 40 lines, and it gives SAT at R - 1 for all 6 diagonal
  cases and for 11 of the 15 off-diagonal ones, the models checked against the definition.
- Upper bounds, solver answers. CaDiCaL 3.1.1 answers UNSAT at N = R on CNFs with no symmetry breaking: 13 single
  CNFs (D12, D34, D23, D13, D24, four off-diagonal pairs and their four mirror pairs), D14 as 64 cubes on a split of
  the checker's own, (D14, D23) as 64 cubes on a split of its own and on the recorded one, and (D12, D24),
  (D12, D34), (D13, D14), (D13, D24) as 64 cubes each on the recorded split, where the checker's encoder produces the
  recorded CNFs byte for byte (SHA-256 equal, 64 of 64 each). So all 324 recorded off-diagonal CNFs were solved
  again. Longest cube: 870 s. My own second encoding gives UNSAT at R for D12, D34, D13, D24, D23, (D12, D13),
  (D13, D23), (D34, D24) and (D24, D23) (0.5 s to 30 s each). Minisat 2.2 and Glucose 4 give UNSAT for D12, D34, D13
  and D24.
- Upper bounds, proofs. For the 13 single CNFs a text LRAT proof from CaDiCaL was accepted by two LRAT checkers,
  both written in this repo's reviews and neither an established one. No proof was taken for any cube. So for the
  320 off-diagonal cube CNFs this review adds solver answers, which are evidence and not a certificate.
- The encoder against the definition: for all 36 ordered pairs, the models of the CNF at N = 5 and N = 6 are exactly
  the colourings in which the brute force finds no copy (all 2^10 and 2^15 colourings).
- The records. All 393 recorded CNF hashes equal a rebuild from the checker's clauses; the colour-swap unit is in
  69 of 69 diagonal CNFs and in none of the 324 others; the cubes cover all 64 sign patterns; the mirror map sends
  each claimed pair to its partner. `verify.py` exit 0 (21 colourings), `verify_unsat.py` exit 0 (15 entries);
  controls 2 good and 11 bad, 3 good and 11 bad, all as they must; pytest 19 passed.
- Near misses of our own: 15 inputs for `verify.py` (13 rejected; the 2 accepted are true statements) and 16 for
  `verify_unsat.py` (11 rejected; of the 5 accepted, 3 are true statements and 2 are false bounds with honest
  hashes, R_ord(D12) <= 11 and R_ord(D13, D24) <= 14). The two false bounds confirm the limit the claim states:
  `verify_unsat.py` checks no proof. A differential test on 2,478 variants of the recorded colourings: `verify.py`
  and the brute force agree on all.
- Sources, read by me on 2026-12-25: arXiv:1805.09518v2, Section 6 and Table 1 (all 21 entries equal the values
  here; the journal version was not opened), and arXiv:2511.04364v1, Table 6 and Section 4.3 (the row for K_4^- is
  12, [14, 17], [15, 16], [13, 14], and the lower ends are called "the known exact Ramsey numbers").

What I checked of the helper's work myself: its checker's `lower`, `table`, `hashes` and `selftest` modes (all
pass again), both verify scripts, the cube logs (64 UNSAT lines and no other answer in each of the seven), the count
of stored proofs that differ from unsat.json (37 of 69; the 32 equal ones have 19 bytes), each of the eight
defects against the files, and nine values end to end with the second encoding named above.

Defects found, all of wording, all corrected here:

1. The status claim and this file ran together the author's proofs (hashes in unsat.json) and the stored ones,
   which are from the second pass; 37 of 69 differ. The repo holds no log of the second pass on the 324
   off-diagonal CNFs. Both are now said.
2. In the status claim a parenthesis describing the CNFs stood after "would accept a false bound".
3. `sessions/2026-12-21-sat-all-orderings.md` still had the three withdrawn statements; a correction is appended.
4. The header of `claims.toml` said the mirror cases are not claimed; the status claim does state them.
5. "In review" in this file and in STATEMENT.md meant the unsigned draft of 2026-12-23; now it says so.
6. "Two independent LRAT checkers" in STATEMENT.md are this repo's own; a correction is added there.
7. The Plan in STATEMENT.md did not mention the stored proofs.
8. The claim said "Not reviewed".

Not checked: the author's 393 proofs (not available); the second pass of 2026-12-22/23 with drat-trim, lrat-check
and cake_lpr on the 324 off-diagonal CNFs (no log, proofs deleted, and those checkers are not installed on this
machine); any CI run of the stored proofs; the journal version of Overman et al.; Balko, Cibulka, Kral and Kyncl
2015; the literature search. The status stays `partial` and `sat_proofs` stays `off-ci`: 324 of the 393 refutations
have no stored proof.

### Before this review

No verdict yet. Ryan (2026-12-22): keep these results marked unreviewed until a different model
has checked them. A review by account D is drafted and waits for a signature; the draft is in
commit 850a468 of this file. The wording errors it found are already corrected above and in
`status.toml` (2026-12-23). Its separate checker is
`docs/review-d/ordered_ramsey_k4_minus_edge_check.py`.

## Dead ends

- D14 at N = 15 as one CNF: UNSAT after about 25 minutes of CaDiCaL 1.7.3 without a proof; the
  64-cube split was about 3.5 times faster in total and gave small proofs.
- Counting D14 colourings to try one-vertex extensions instead: more than 200,000 colourings of
  K_13 with {1, 2} red, so that route was dropped.
- Off-diagonal pairs (D12, D24) at 14, (D12, D34) at 13, (D13, D14) at 15, (D13, D24) at 15 and
  (D14, D23) at 14 each timed out at 600 s as one CNF; all were then split into 64 cubes.
