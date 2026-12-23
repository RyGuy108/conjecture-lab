# Result: Chromatic Gallai-Ramsey numbers for cliques (Budden-Poudel)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Notation as in STATEMENT.md. Every lower bound below is an explicit colouring that verify.py
re-checks exactly. Every upper bound is either a CaDiCaL 1.7.3 refutation with a text LRAT
proof, or a cited published result (marked *). All 361 refutations were accepted on
2026-12-21 by drat-trim's `lrat-check` (github.com/marijnheule/drat-trim, commit 2e3b2dc, an
established checker), after their CNF and proof SHA-256 were matched to the records
(`drat_trim_lrat.json`), so these upper bounds are certified by independently checked
certificates (AGENTS.md); they were also accepted earlier by this folder's own
`check_lrat.py`. New computations, not reproductions, except where a cited value is reached.

**Three colours: the complete table.** G3(i, j, k) for 2 ≤ i ≤ j ≤ k ≤ 6 (35 cells, all with
witness and LRAT refutation); by symmetry and saturation (STATEMENT.md facts 1, 3) this is
G3 for all arguments ≥ 2.

| i | (j, k) = value |
| --- | --- |
| 2 | (2, k) = 2 for all k; (j, k) = 3 for 3 ≤ j ≤ k |
| 3 | 33 = 3, 34 = 4, 35 = 5, 36 = 6, 44 = 5, 45 = 5, 46 = 6, 55 = 5, 56 = 6, 66 = 6 |
| 4 | 44 = 5, 45 = 6, 46 = 7, 55 = 7, 56 = 8, 66 = 8 |
| 5 | 55 = 9, 56 = 11, 66 = 11 |
| 6 | 66 = 11 (= gr_3(K3), Chung-Graham) |

Cross-checks (not used in any proof): every cell is ≤ min(11, g(i, j, k)) for the published
values g = gr^3_2 of arXiv:2610.41971 and arXiv:2611.40188, with equality at (3,4,4), (3,4,5),
(3,4,6), (4,4,4), (4,4,5), (4,4,6), (4,5,5), (4,5,6), (5,5,5); strictly smaller at (3,5,5) (5
vs 6), (3,5,6) (6 vs 7) and (4,6,6) (8 vs 9), where the monochromatic-K3 argument matters. A
side consequence: our witness for G3(5,5,6) > 10 is a Gallai colouring of K10 with no
{0,1}- or {0,2}-coloured K5 and no {1,2}-coloured K6, so g(5,5,6) ≥ 11, and with
g(5,5,6) ≤ g(5,5,7) = 11 (arXiv:2611.40188) g(5,5,6) = 11. Wang-Zhang's bound g(5,5,6) ≤ 11
is quoted there; whether the equality is already stated somewhere was not checked.

**Four colours, (1,2): every cell with all six arguments in {3, 4, 5, 6}** (276 cells up to
colour permutation; by saturation this covers all arguments ≥ 3). Cells are written
p01 p02 p03 p12 p13 p23, lexicographically least under colour permutations. Unmarked: witness +
LRAT refutation (255 cells, values 3 to 15). *: witness + cited upper bound (7 cells).
+: witness only; the value is from the Gallai-partition programme dp.py (computational
evidence) and only the lower bound is checked (14 cells, kept in `lower_bounds`).

- 3: 333333
- 4: 333334, 334433
- 5: 333335, 333344, 333345, 333355, 333444, 334344, 334345, 334355, 334434, 334435, 334533,
  334534, 334535, 335355, 335533, 335534, 335535, 344443, 344453, 344553, 345543, 345553, 355553
- 6: 333336, 333346, 333356, 333366, 333445, 334346, 334356, 334366, 334436, 334444, 334445,
  334536, 334633, 334634, 334635, 334636, 335356, 335366, 335444, 335445, 335536, 335633,
  335634, 335635, 335636, 336366, 336444, 336445, 336633, 336634, 336635, 336636, 344444,
  344463, 344563, 344663, 345563, 345643, 345653, 345663, 346643, 346653, 346663, 355563,
  355663, 356653, 356663, 366663, 444444
- 7: 333446, 333455, 334446, 334455, 334544, 334545, 335446, 335455, 335544, 335545, 336446,
  336455, 336544, 336545, 344445, 344454, 344554, 345454, 345544, 345554, 355554, 444445
- 8: 333456, 333466, 334456, 334466, 334546, 334644, 334645, 334646, 335456, 335466, 335546,
  335644, 335645, 335646, 336456, 336466, 336546, 336644, 336645, 336646, 344446, 344455,
  344464, 344564, 344664, 345464, 345564, 345644, 345654, 345664, 346464, 346554, 346564,
  346644, 346654, 346664, 355564, 355664, 356564, 356654, 356664, 366664, 444446, 444455, 445544
- 9: 333555, 334555, 335555, 336555, 344456, 344465, 344466, 344555, 345455, 345545, 345555,
  345645, 346645, 355555, 444456, 444466, 445455, 445545, 445644
- 10: 345456, 345465, 345466, 345546, 345646, 346555, 346646, 444555, 445456, 445546, 445645,
  445646, 446644, 455554
- 11: 333556, 333566, 333666, 334556, 334566, 334655, 334656, 334666, 335556, 335566, 335655,
  335656, 335666, 336556, 336566, 336655, 336656, 336666, 344556, 344565, 344566, 344665,
  344666, 345556, 345565, 345566, 345655, 345656, 345665, 345666, 346465, 346466, 346556,
  346565, 346566, 346655, 346656, 346665, 346666, 355556, 355565, 355566, 355665, 355666,
  356565, 356566, 356655, 356656, 356665, 356666, 366665, 366666, 445466, 445555, 446466,
  446645, 446646, 455564, 455664
- 12: 444556, 444566, 444666, 446555, 456654, 456664, 466664
- 13: 445556, 445566, 445655, 445656, 445666, 446556, 446566, 455555
- 14: 446655, 446656, 446666
- 15: 455565, 455665, 456565
- 16: 455556+, 455566+, 455666+, 456566+
- 17: 456655+, 456656+, 456665+, 456666+, 466665+, 466666+, 555555*
- 21: 555556+, 555566+, 555666+, 556566+
- 26: 556655*, 556656*, 556666*, 566665*, 566666*, 666666*

Diagonal: G4_12(3^6) = 3, G4_12(4^6) = 6, **G4_12(5^6) = 17**, G4_12(6^6) = 26. The screen's
range 13..26 for the K5 diagonal is closed at 17: the lower bound is the blow-up K16 below
(checked by verify.py); the upper bound is published (gr^2_4(K5) = 17, Li-Broersma-Wang 2022,
as cited in arXiv:2611.40188: every Gallai 4-colouring of K17 already has a 2-coloured K5), and
it also follows from the short argument below. The 26-cells reach gr_4(K3) = 26 (Chung-Graham),
so only their lower bounds are new; the witnesses are DP blow-ups.

**Four colours, (1,3).** All 70 cells with q0..q3 in {3, …, 7} (witness + LRAT), and the
diagonal:

- 3: 3333, 3334, 3335, 3336, 3337
- 4: 3344, 3345, 3346, 3347, 3444, 4444
- 5: 3355, 3356, 3357, 3445, 3446, 3447, 3455, 3456, 3457, 3555, 3556, 3557, 4445, 4446,
  4447, 4455
- 6: 3366, 3367, 3377, 3466, 3467, 3477, 3566, 3567, 3577, 3666, 3667, 3677, 3777, 4456,
  4457, 4466, 4555, 4556, 5555
- 7: 4467, 4477, 4557, 4566, 4567, 4666, 4667, 5556, 5557, 5566
- 8: 4577, 4677, 4777, 5567, 5666, 6666
- 9: 5577, 5667, 5677, 5777, 6667, 6677
- 10: 6777, 7777
- diagonal: G4_13(q^4) = 3, 4, 6, 8, 10, 12 for q = 3, …, 8 (witness + LRAT; q = 8 refuted at
  n = 12 in 57 s, 293 MB proof); G4_13(9^4) ≥ 17 and G4_13(10^4) ≥ 19 (witnesses; dp.py gives
  exactly 17 and 19, not refuted by SAT); G4_13(11^4) = 26 (C5[C5] witness, Chung-Graham*).

**Hand proof that G4_12(5^6) ≤ 17** (from published results only). Take a Gallai 4-colouring
of K17 with no monochromatic K3 and no 2-coloured K5, and a Gallai partition whose base B (in
colours a, b) has the fewest parts. B has no monochromatic triangle, so |B| ≤ 5 (R(3,3) = 6);
|B| ≠ 3 (Lemma 1.2 of arXiv:2612.23738); |B| = 5 gives an {a, b}-coloured K5 (one vertex per
part). If |B| = 4, minimality gives each part a neighbour in each base colour, so a part has no
edge of colour a or b (else a monochromatic triangle); a part is then a {c, d}-coloured clique,
so it has at most 4 vertices, and n ≤ 16. If |B| = 2 with base colour a, each part avoids colour
a, so it is a Gallai 3-colouring in the other colours with no monochromatic K3 and no
2-coloured K5; gr^2_3(K5) = 9 (Budden-Wimbish 2022) bounds each part by 8, so n ≤ 16. The
matching construction: base K4 in colours 0/1 (colour 0 on a path P4), each part a K4 in colours
2/3 (colour 2 on a 4-cycle, colour 3 on the diagonals); `search.py blowup16`.

## How it was checked

- `python3 problems/chromatic_gallai_ramsey_cliques/verify.py` (both records, about 3 s):
  re-checks 381 witness colourings (Gallai, no monochromatic triangle, exact clique numbers by
  its own branch and bound), rebuilds 361 CNFs and compares clause counts and SHA-256, checks
  each symmetry unit's justification, and checks that each value has a witness at value − 1 and
  a refutation or an allowed citation at value. `table3.json`: 35 values; `four_colour.json`:
  334 values and 16 lower bounds.
- Controls: `controls/verify/good/` (2 files) are accepted, `controls/verify/bad/` (16 near
  misses: a bit flip creating a monochromatic triangle, a truncated colouring, a float n, n one
  less, wrong SHA, clause count off by one, unchecked proof, SAT result, swapped params, an
  unjustified symmetry unit, a value one too high, wrong params, C5[C5] against 2-coloured K5,
  a misapplied LBW citation, a Chung-Graham citation at n = 25) are rejected.
- drat-trim certificate check (2026-12-21): `python3
  problems/chromatic_gallai_ramsey_cliques/drat_trim_check.py --lrat-check
  drat-trim/lrat-check --scratch DIR --kept
  ~/work/r9_scratch_gr/proofs4 --kept ~/work/r9_scratch_gr/proofs
  --jobs 2` (drat-trim built from github.com/marijnheule/drat-trim at commit 2e3b2dc). For
  each of the 361 upper runs it rebuilds the CNF and matches its SHA-256 and clause count,
  takes the kept proof only if its SHA-256 equals the record (116 proofs; six older files
  with the same names were proofs of the CNFs without the `sort0` clauses and were not
  used), otherwise regenerates it with the recorded CaDiCaL command (245 proofs, 10 s of
  solver time; every regenerated proof had the recorded size and SHA-256, so CaDiCaL 1.7.3 is
  deterministic here), and runs `nice -n 10 timeout 3600 lrat-check CNF PROOF`. Result: 361
  of 361 `c VERIFIED`, 45 s of checking in all (≤ 6 s each; the largest is the 293 MB
  G4_13(8^4) proof at n = 12), 33 s wall time on 2 cores (times in ms in the log; three
  runs gave 33 to 40 s). Regenerated proofs were deleted
  after checking; the per-cell table (record, CNF SHA-256, proof SHA-256 and bytes, kept or
  regenerated, check time, result) is `drat_trim_lrat.json`. On a regenerated G3(5,5,5) n = 9
  proof, lrat-check rejected a truncated proof, a proof missing the empty clause, a step with
  a dropped hint and a step with a dropped literal.
- `python3 -m pytest problems/chromatic_gallai_ramsey_cliques/test_problem.py` (15 tests,
  about 5 s): brute force over all colourings agrees with four small G3 cells; search.py's CNF
  equals verify.py's rebuild; the symmetry rules agree; constructions; dp.py agrees with all 35
  G3 cells; a dp.py witness verifies; a fresh LRAT run is accepted by check_lrat.py and a
  corrupted or truncated proof is rejected; controls; records and monotonicity of the G3 table;
  `drat_trim_lrat.json` has a VERIFIED row with the recorded hashes for each of the 361 upper
  runs; with `DRAT_TRIM_LRAT_CHECK` set to drat-trim's `lrat-check`, one refutation is
  regenerated with its recorded hash and accepted and a proof with a dropped hint is rejected
  (skipped otherwise).
- Commands that produced the records (CaDiCaL 1.7.3, `--lrat=true --binary=false`, under
  `nice -n 10` and `timeout`):
  - `python3 search.py table3 --out DIR`: 35 cells in 45 s total; solver ≤ 6 s per cell,
    proofs ≤ 26 MB, check_lrat.py 47 s total. The unit "edge 01 has colour 0" was added where
    the cell's symmetry allows it.
  - four colours: dp.py over {3..6}^6 (276 cells, 18 s for {3,4,5}^6, about 20 min in all,
    the 26-cells 90 to 123 s each) and {3..7}^4 (70 cells, 12 s); then `search.py
    upper-sorted FAMILY N PARAMS` (the CNF with the vertex-0 sorting clauses, `sort0`) at each
    dp value up to 15: 326 refutations, 639 s of solver time in all (≤ 57 s each), proofs up to
    293 MB, 733 s of check_lrat.py (and all later accepted by drat-trim, above). The proofs
    for values ≤ 10 were deleted after checking;
    those for 11 to 15 are kept outside the repo in ~/work/r9_scratch_gr/proofs4
    (1.7 GB). CaDiCaL is deterministic, so rerunning the command regenerates each proof, whose
    SHA-256 is in the record.
- dp.py (Gallai-partition programme, documented in its docstring) reproduces all 35 G3 values,
  every SAT value in the four-colour tables, gr_4(K3) = 26 at 6^6 and 11^4, and the published
  gr^2_4(K5) = 17 at 5^6. It is not a proof: it relies on the structure theorem and on its own
  code. Its table is in `dp_table.json`.

## Review

Not reviewed. The status is `partial`; any promotion needs a review receipt (AGENTS.md).

### Review by account D (claude-fable-5-2), 2026-12-22

Done by a claude-fable-5-2 subagent of account D (the text below); the main session then re-ran
verify and the checker in docs/review-d (all exit 0) and applied the corrections to the record.

Commit reviewed: 402a873. Authors: account A (Claude Opus) per COLLAB.md; the commits are
under the repository owner's name. No receipt is written; the status stays `partial`.

**Verdict per item**

- Every recorded value (35 three-colour cells, 262 gr^4_{1,2} cells, 72 gr^4_{1,3} cells) and
  every recorded lower bound (16): **the numbers hold.** Checked three ways by me: all
  witnesses by my own checker; all 361 recorded formulas re-proved unsatisfiable with fresh
  LRAT proofs accepted by my own LRAT checker; all 369 values and 16 bounds reproduced by my
  own programme based on Gallai's structure theorem.
- "Upper bounds ... certified by independently checked certificates": **holds**, on my
  re-proof (361 of 361), not on the recorded drat-trim run, which I did not repeat and whose
  proofs no longer exist.
- "New values; no prior computation found": **partial.** No source gives these tables, but
  several cells, including the ones the claim features, are immediate from published
  results (below). The claim should say so.
- gr^4_{1,2}(K3 x 4; K5 x 6) = 17 presented as a result of this work: **not new.** It is
  Li-Broersma-Wang Theorem 1.11 together with the colouring in its own proof.

**Not new, confirmed in the sources (opened 2026-12-22)**

- G4_12(5^6) = 17. Li, Broersma, Wang, arXiv:2011.01592v2, Theorem 1.11: g^k_2(5) = 2^k + 1
  for k >= 2. Its proof builds a Gallai k-colouring of K_{2^k} "in which there is neither a
  monochromatic K3 nor a 2-colored K5" (Section 6), so for k = 4 both bounds of
  G4_12(5^6) = 17 are in that paper. Budden-Wimbish 2022, Theorem 2.2, has the same
  colouring ("every K3-subgraph is spanned by edges using exactly two colors").
- G3(5,5,5) = 9: Budden-Wimbish 2022, Theorems 2.2 and 2.3, same remark (their K8 has no
  monochromatic triangle).
- G3(5,5,6) = G3(5,6,6) = G3(6,6,6) = 11 and the six gr^4_{1,2} cells with value 26: the
  upper bound is gr_3(K3) = 11, gr_4(K3) = 26, and the lower bound is the classical extremal
  colouring. My programme finds that every Gallai colouring of K10 in 3 colours with no
  monochromatic K3 has pair-clique numbers (4,4,5) up to order, and every such 4-colouring
  of K25 has (5,4,4,4,4,5) up to colour permutation and triple-clique numbers (10,10,10,10).
  So these cells are read off the extremal colouring; "only their lower bounds are new"
  (Outcome) overstates it.
- Upper bounds equal to a published gr^3_2 value: G3 <= g, and by Budden-DeJonge
  (arXiv:2610.41971, Theorems 3.3, 3.4, 4.1, 4.2) and arXiv:2611.40188, G3 = g at (2,2,k),
  (2,3,k), (3,3,k), (3,4,4), (3,4,5), (3,4,6), (4,4,4), (4,4,5), (4,4,6), (4,5,5), (4,5,6),
  (5,5,5). At these cells only the lower bound (a critical colouring with no monochromatic
  triangle) is added here. I could not check whether the papers' critical colourings (given
  as figures) already have that property, except for (5,5,5).
- The side remark g(5,5,6) = 11 is implicit in the literature: the K10 of arXiv:2611.40188
  Figure 7 (two red/green pentagons joined in blue, "the n = 6 coloring from" Budden-Wimbish
  Theorem 2.4) has pair-clique numbers (4,4,5), and Wang-Zhang give g(5,5,6) <= 11.

Cells for which I found no source and no one-line derivation: the three-colour cells below
g, namely (3,5,5), (3,5,6), (3,6,6), (4,6,6) (and the trivial (2,j,k) = 3 for j >= 4), and
the four-colour cells other than 5^6, the 26-cells and 11^4.

**Commands re-run**

- `python3 problems/chromatic_gallai_ramsey_cliques/verify.py`: exit 0, 1.7 s, 385 lines.
- Controls: 2 of 2 good files accepted (exit 0), 15 of 15 bad files rejected (exit 1).
- `uv run python -m pytest problems/chromatic_gallai_ramsey_cliques/test_problem.py`:
  13 passed, 1 skipped, 1 failed (`test_upper_run_and_checker`). The failure is local:
  `search.py` calls GNU `timeout`, which this macOS machine does not have, so the run
  returns UNKNOWN. The test is skipped only when cadical is missing, not when `timeout` is.
- drat-trim: not run (instruction). `drat_trim_lrat.json` was read, not re-established.

**My own checks** (`docs/review-d/chromatic_gallai_ramsey_cliques_check.py`,
`..._reprove.py`, `..._lrat.c`; none import from `problems/`)

- A. Witnesses: 381 lower runs (380 distinct keys; 5^6 at n = 16 has two colourings), each
  checked for exactly two colours on every triangle and for no forbidden clique. All pass.
- B. Structure programme. From Gallai's theorem, a Gallai colouring with no monochromatic
  K3 on >= 2 vertices is a one-colour join of two colourings that avoid that colour, or a
  (P4, P4) or (C5, C5) base with blocks avoiding both base colours (derivation in the file's
  docstring). The programme generates all 3558 profiles (n, largest S-coloured clique for
  each colour set S); largest n by colours used is 2, 5, 10, 25. Result: 369 of 369 recorded
  values agree, 350 of 350 `dp_table.json` cells agree, and the 16 lower-bound cells have
  exact value equal to the recorded bound (16, 16, 16, 16, 17 x 6, 21 x 4; 9^4 = 17,
  10^4 = 19). 14 s. This is a second proof route for every upper bound, valid as far as my
  code is right; it is not a formal certificate.
- C. Brute force over all 4-colourings of K_n with two colours on every triangle, n <= 6:
  the profile sets equal those of B (1, 4, 6, 22, 43, 78 profiles). n >= 7 not run.
- D. Re-proof of the recorded refutations. For each of the 361 upper runs the script
  rebuilds the recorded formula (SHA-256 and clause count equal to the record, 361 of 361),
  checks that its clauses are exactly the plain encoding of STATEMENT.md minus the clique
  clauses of saturated arguments plus the symmetry clauses (361 of 361), has CaDiCaL 3.1.1
  write a text LRAT proof (`--lrat=true --binary=false --factor=false`), and checks it with
  my C checker (RUP steps only, hints in order, empty clause required). **361 of 361
  accepted**; 662 s of solving, 44 s of checking, 395 s wall on 2 cores, 2.0 GB of proofs
  in all (largest 343 MB, G4_13(8^4) at n = 12), deleted after checking. The proofs are new
  (different solver version), so their hashes are not the recorded `lrat_sha256`. The
  checker's self-test rejects a truncated proof, a dropped hint, a dropped literal and a
  proof run against a formula with a clause removed.
- Symmetry clauses, checked by hand: with `sort0`, permute vertices 1..n-1 so the colours at
  vertex 0 are non-decreasing; with the unit as well, first apply a colour permutation that
  fixes the cell and sends a colour present at vertex 0 to colour 0 (verify.py checks one
  exists for every colour). Dropping clique clauses only weakens the formula. Sound.
- E. Evidence only: with my plain encoding and no symmetry breaking, CaDiCaL gives SAT at
  v - 1 and UNSAT at v for 270 of the 369 values within a 1200 s budget (stopped at value
  10; two cells timed out).
- Hand proof of G4_12(5^6) <= 17: read line by line; correct (it uses the no-monochromatic-K3
  hypothesis, so it is weaker than the cited theorem, which does not need it).
- RESULT.md tables against the JSON: 276 gr^4_{1,2} cells (255 unmarked, 7 `*`, 14 `+`) and
  70 gr^4_{1,3} cells all agree; 276 is the number of orbits of {3..6}^6 under colour
  permutations and every recorded cell is the canonical representative.

**Near-misses tried on verify.py** (kept in scratch, not added to controls)

Rejected: a rainbow triangle with no monochromatic one; colour symbol 3 in a three-colour
run; value one too high; params lowered under a genuine witness; a lower bound one above its
witness; `n: true`.
**Accepted (defect):** an "upper" run for G3(5,5,5) at n = 8, a satisfiable formula, with the
correct rebuilt SHA-256 and `result: "UNSAT", lrat_checked: true`, plus a 7-vertex witness:
verify.py exits 0 and prints `gr3_12[5, 5, 5] = 8`. verify.py checks that the formula is the
recorded one, not that it is unsatisfiable; the docstring says so, but the upper half of
every value rests on what the record asserts. With the off-repo proofs gone, nothing in the
repository lets a reader re-check an upper bound except by re-solving (script D does this).

**Statement check**

Definitions match arXiv:2612.23738 (opened): colourings need not use all colours; an
S-coloured clique may use fewer colours; the three clique families are the ones named in its
Conclusion. Counts in the claim (35; 262 of 276; 70; diagonal 3, 4, 6, 8, 10, 12, 26; the 16
lower bounds) match the records and my programme. Direction and off-by-one are right: a
colouring of K_{v-1} and a refutation at v.

**Writing audit**

- status.toml claim / README row: "New values; no prior computation found" and the featured
  examples; see above. Proposed wording at the end.
- STATEMENT.md line 119: "No source found computes G3, G4_12 or G4_13 for any clique
  arguments" is wrong for 5^6 and (5,5,5); the two sources were cited "not opened here"
  (lines 99-104).
- STATEMENT.md lines 120-123: "refutations as solver evidence" is out of date against
  RESULT.md and the claim.
- RESULT.md line 14: "New computations, not reproductions, except where a cited value is
  reached" omits the cells listed above.
- RESULT.md lines 28-31: the comparison with g is incomplete: equality also at (3,3,k) and
  the i = 2 cells with j <= 3; strictly smaller also at (3,6,6) (6 against g(3,6,6) = 7,
  Budden-DeJonge Theorem 3.6).
- RESULT.md lines 78-83: the K5 diagonal and the 26-cells are presented as closed here.
- RESULT.md line 117: "381 witness colourings" is 381 runs, 380 distinct cells.
- RESULT.md lines 127-144 and 163-167, and the claim: they point to proofs kept in
  `~/work/r9_scratch_gr`, which no longer exist.
- COLLAB.md line 232 ("UNSAT halves are evidence only") is superseded by line 225; fine in
  sequence.
- Timings and counts I could compare with the records agree (326 four-colour refutations,
  639 s; 45 s and 47 s for the three-colour table; 57 s and 293 MB for 8^4; 245 regenerated,
  116 kept; 45 s of checking; 15 tests).

**Prior-art searches (2026-12-22)**

- alphaXiv full text: arXiv:2612.23738, 2610.41971, 2611.40188, 2011.01592. alphaXiv search
  "chromatic Gallai-Ramsey / weakened Gallai-Ramsey", newest first: those papers and
  Budden-Gregory (books); nothing on the clique versions with a monochromatic K3.
- Budden-Wimbish, Australas. J. Combin. 84 (2022) 375-387: full text read at the journal.
- Web: `"chromatic Gallai-Ramsey" numbers complete graphs K_3 two-colored clique Budden`;
  `"Gallai-Ramsey" "monochromatic" triangle "two-colored" clique chromatic Ramsey Chung Liu`:
  nothing further.
- DataCite: `chromatic Gallai-Ramsey` (5 records, none on these numbers), `Gallai-Ramsey
  clique two-colored` (0), `Gallai-Ramsey K3 chromatic Budden` (0), `weakened Gallai-Ramsey`
  (2, known). Zenodo `"Gallai-Ramsey"`: 2 records, unrelated.
- Leaps in Bounds (front page, family list) and zerothesis.com (challenge list): no
  Gallai-Ramsey family or challenge.

**Not verified**

- The recorded drat-trim run and the recorded proof hashes.
- Chung-Graham 1983 itself (not opened); the formula was read in arXiv:2611.40188 and
  arXiv:2011.01592 (Conjecture 1.6), and my programme reproduces 11 and 26.
- Wang-Zhang 2026 and Budden's book (not available); the non-Gallai values of Chung-Liu 1978.
- Whether the critical colourings drawn in arXiv:2610.41971 have monochromatic triangles.
- Brute-force confirmation of the structure step for n >= 7.

**Proposed claim**

"gr^3_{1,2}(K3,K3,K3; K_i,K_j,K_k) for all i,j,k >= 2 (35 cells up to symmetry, arguments
>= 6 saturate), gr^4_{1,2}(K3 x 4; ...) for 262 of the 276 cells with arguments in
{3,...,6}, and gr^4_{1,3}(K3 x 4; ...) for all 70 cells with arguments in {3,...,7} and
q^4 = 3,4,6,8,10,12,26 for q = 3..8, 11; lower bounds only for the other 14 gr^4_{1,2} cells
and gr^4_{1,3}(9^4) >= 17, (10^4) >= 19. Lower bounds by explicit colourings checked by
verify.py; upper bounds by 361 LRAT refutations (regenerate with
docs/review-d/chromatic_gallai_ramsey_cliques_reprove.py; proofs are not kept), except the
n = 26 cells (Chung-Graham 1983) and 5^6 = 17. Known before: 5^6 = 17 (Li-Broersma-Wang
2022, Theorem 1.11 and its construction), (5,5,5) = 9 (Budden-Wimbish 2022), and the cells
equal to gr_3(K3) = 11 or gr_4(K3) = 26 (extremal colouring); the three-colour upper bounds
at cells where the value equals gr^3_2 follow from Budden-DeJonge 2026. No source found for
the remaining cells, e.g. (3,5,5) = 5, (4,6,6) = 8 and the four-colour off-diagonal tables."

## Dead ends

- Plain CNF (one symmetry unit, no sorting clauses) for G4_12(5^6) at n = 17: not refuted in
  about 7 minutes of CaDiCaL; the LRAT proof passed 1 GB and the run was stopped. The upper bound
  rests on the citation and the hand proof instead.
- The plain CNF for G4_13(7^4) at n = 10 ran for over 3 minutes without the sorting clauses;
  with `sort0` it took 3 s.
- SAT was not attempted for the dp values 16, 17 (off-diagonal), 21, and for G4_13(9^4) = 17,
  G4_13(10^4) = 19 (time budget); these cells are lower bounds only.
- Cells with an argument equal to 2 in the four-colour families were not computed.
