# Result: Small ordered Ramsey numbers of cliques and monotone cycles versus alternating paths

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

Results, posted first elsewhere (STATEMENT.md, recheck of 2026-12-19). Status `partial`; Conjectures 4.13 and 4.22 of
arXiv:2604.16188 stay open:

1. **R_ord(K_3, P_9^alt) = 20.** Table 9 of arXiv:2604.16188 gives >= 20; arXiv:2611.08375
   (Nov 2026) lists Conjecture 4.22 as open. Lower bound: `result.json` holds a colouring of
   ordered K_19 with no red K_3 and no blue P_9^alt (this reproduces the table's bound).
   Upper bound: the CNF below for N = 20 is unsatisfiable, with an LRAT certificate checked
   by two LRAT checkers (see "How it was checked" for what they are and are not).
2. **R_ord(K_4, P_7^alt) >= 23.** `result.json` holds a colouring of ordered K_22 with no
   red K_4 and no blue P_7^alt. Table 15 gives >= 22; Conjecture 4.22 predicts exactly 23.
   The upper bound <= 23 is not shown.

3. **R_ord(K_3, P_6^alt) <= 13** with a checked LRAT certificate (reproduction: Table 15
   gives 13). Recorded in `unsat.json` because it is the lemma behind the red-degree
   constraint used in the 2026-12-14 attempt on R_ord(K_4, P_6^alt) (see Dead ends).

Both agree with Conjecture 4.22 (ceil((3ab - 5a)/2) - 2b + 5 gives 20 and 23).

## How it was checked

Lower bounds (`verify.py`, run by `conjecture-lab check`):
- `uv run python problems/ordered_ramsey_alt_paths/verify.py`: brute force over every
  a-subset (red K_a) and every increasing b-tuple (blue P_b^alt, pattern 1, b, 2, b-1, ...)
  with integers only; independent of search.py. Good controls: colourings that reproduce
  published Table 15 values (K_3 vs P_7^alt on 14 vertices, K_4 vs P_5^alt on 14, K_4 vs
  P_6^alt on 18, K_3 vs P_6^alt on 12). Bad controls: one red edge turned blue (a blue
  P_7^alt appears), one blue edge turned red (a red K_4 appears), the K_22 colouring with
  the vertex order reversed (it has a blue P_7^alt: reversal is not a symmetry), an edge out
  of range, a duplicate edge, a claim one too strong, n = 23, a float, an empty list.
- How the colourings were found: `search.py 4 7 22 dp kissat404` (Kissat 4.0.4 through
  python-sat 1.9.dev27; 955 variables, 13,110 clauses) SAT in 52 s on one shared core,
  2026-12-13 (CaDiCaL 1.9.5 on the same CNF did not finish in 120 s);
  `search.py 3 9 19 dp cadical195` SAT in under 1 s.

Upper bound R_ord(K_3, P_9^alt) <= 20 (`verify_unsat.py`, run by `conjecture-lab check`):
- The CNF ("dp" encoding, described in search.py and verify_unsat.py): one variable per
  edge (true = blue), one clause per 3-subset (no red K_3), and auxiliary variables A_m(i,j)
  for blue alternating paths on m vertices inside the interval [i, j] that start at one end
  and go next to the other, with clauses only in the direction "path present => A true";
  at the top level m = 9 the head is dropped. verify_unsat.py's docstring gives the
  argument that UNSAT of this CNF means every colouring of ordered K_20 has a red K_3 or a
  blue P_9^alt. 966 variables, 6,124 clauses, SHA-256 8dec3147...f063f.
- Solver: `prove_unsat.py 3 9 20 OUT` (CaDiCaL 1.9.5 through python-sat 1.9.dev27, lrat=1,
  binary=0): UNSAT in 261 s; text LRAT proof of 759,292,178 bytes, SHA-256
  d29b22c1...13340. The proof is too large for the repo; it was kept at
  ~/runs/ordered-ramsey/cert/K3_P9_N20_dp.lrat on the work machine and is
  should be reproduced by the same command (single-threaded CaDiCaL, same CNF and version).
- Proof checks (2026-12-13): `lrat_check` (this folder's lrat_check.c, copied from branch
  fm/b-rado-ext commit 07463b3, gcc -O2) printed "s VERIFIED: empty clause 3128562 derived
  (6124 formula clauses, 3122438 additions, 0 RAT, 3015164 deletions)" in 10 s;
  `check_lrat.py` (copied from branch fm/b-rado-a34 commit 9caae05, changed only to stream
  the proof twice instead of holding it in a list) printed "VERIFIED: empty clause derived"
  in 3 min 12 s. Both checkers are this repo's own code, and both rejected a truncated proof and
  a formula with one used clause altered in a sanity test.
- Proofs made anew (2026-12-22): the proofs of both upper bounds, this one and the one for P_6^alt below, were made
  again with CaDiCaL 3.1.1 from CNFs with the recorded hashes. drat-trim's `lrat-check` accepted both
  (docs/review-d/unsat_regeneration_2026-12-22.md), and so did cake_lpr, a checker that is itself verified; the
  proofs are stored (proofs/manifest.json).
- `verify_unsat.py` rebuilds the CNF with its own code (not search.py) and checks its
  variable count, clause count and SHA-256 against `unsat.json`; with
  `ORD_RAMSEY_LRAT_DIR=<folder>` it also checks the proof file's hash and size. Good control:
  the record for R_ord(K_3, P_7^alt) <= 15 (published value; its 5.5 MB proof passed both
  checkers). Bad controls: a claim of <= 19, n = 19, b = 8, wrong hash, wrong clause count,
  the direct encoding, no checker listed, a float.

R_ord(K_3, P_6^alt) <= 13 (2026-12-14): `prove_unsat.py 3 6 13 OUT` (dp CNF, 244 variables,
1,077 clauses, SHA-256 644d62be...8dad): UNSAT in under 1 s, text LRAT proof of 349,886
bytes (SHA-256 70eeb0c3...68d4, kept at ~/runs/r5-ordram-k4/cert/); accepted by
lrat_check.c ("s VERIFIED: empty clause 4031 derived") and check_lrat.py ("VERIFIED").

Cube-split records (added 2026-12-14, not yet used by `unsat.json`'s main claims):
`verify_unsat.py` also accepts an entry whose UNSAT proof is split into cubes. It rebuilds
every cube CNF (the formula plus, for each cube literal l, the two clauses l y and l -y with
one fresh variable y; see its docstring for why not unit clauses), checks each SHA-256, and
checks exactly that the cubes cover every assignment (recursive split on a variable; tested
against brute force in test_problem.py). It also accepts the encoding "dp+reddeg<K>": the dp
CNF plus sequential counters saying every vertex has red degree at most K, valid when
R_ord(K_{a-1}, P_b^alt) <= K + 1, which the script requires another passing entry of the same
file to prove (or a - 1 = 2 and b <= K + 1). Good controls: R_ord(K_3, P_7^alt) <= 15 split
into 3 cubes; R_ord(K_3, P_6^alt) <= 13 with red degree <= 5 split into 3 cubes (all six
cube proofs accepted by both checkers). Bad controls: a missing cube, a cube with a wrong
colour, contradictory or out-of-range literals, a cube CNF hash off by one digit, claim or n
changed, a float, no cubes, no checkers listed, the reddeg label changed or dropped, a leading
zero in K, and a real certified record for red degree <= 4 at (K_3, P_6^alt, 13), which is
rejected because red degree <= 4 is not implied there (R_ord(K_2, P_6^alt) = 6 > 5).

Encoding speed (one shared core, CaDiCaL 1.9.5, UNSAT at the published value): K_3 vs P_7^alt
at N = 15: 0.6 s dp vs 3.8 s direct (litsweep probe); K_3 vs P_8^alt at N = 18: 6.9 s dp vs
232 s direct. Controls reproduced with the dp encoding (solver output, no certificate): K_3
row 5, 8, 10, 13, 15, 18 (b = 3..8), K_4 row 7, 11, 15 (b = 3..5), K_5 vs P_3^alt = 9, all as
in Table 15. K_5 vs P_4^alt at N = 15 did not finish in 300 s.

## Review

No review yet.

### Audit note by account D, 2027-01-01: why the formula says what the claim says

Account A's audit of 2027-01-01 found that no other model had read why the formula behind this folder's solver claims says the same as the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4B). Correctness only; novelty is not judged, and this is not a review of the statement or of the literature check. No file of the folder other than this one is changed. **Result: the formula is sound, and it is the recorded one.**

- *Read and derived by the reviewer* (`dimacs` in verify_unsat.py). One variable for each pair, true for blue. Each a-subset has a blue pair (no red K_a). A_m(i, j), 3 <= m < b, stands for "there is a blue path on m vertices inside [i, j] that uses both ends, starts at i if b - m is even and at j otherwise, and goes on alternately inward"; the clauses are "the pair {i, j} is blue and A_(m-1) holds on the interval without the first vertex, so A_m(i, j)", and at m = b the head is dropped. These variables occur only as heads, so a colouring with no blue P_b^alt, with each A_m set to its meaning, satisfies every clause: the pair {i, j} followed by a path of level m - 1 on the shorter interval, which starts at the other end, is a path of level m, and a path of level b is a copy of P_b^alt with its first vertex on the left, as in STATEMENT.md. No symmetry is used in the two recorded entries; reversing the order is not a symmetry of P_b^alt, as the folder says.
- *Computed by the reviewer* (`solver_formulas_fable_own.py`, part 2): for K_4 against P_7 on 22 vertices and K_3 against P_9 on 19 the formula is true at the recorded colouring (checked from the definition by the reviewer's code), and false at 25 colourings each with one pair changed that are bad by the definition.
- *By the helper, whose program the reviewer ran again* (exit code 0): both recorded CNF hashes byte for byte from a separate encoder; for twelve (N, a, b) with N = 5, 6 and every colouring, and for 12,800 random colourings with N = 8 to 11, the formula has a model with these pair colours exactly when the colouring is good.
- *Points for the author.* (1) "How it was checked" in this file still says that neither drat-trim nor cake_lpr is installed and asks a reviewer to run the proof through one of them, while claims.toml says that cake_lpr checks the stored proof (proofs/manifest.json). One of the two is out of date. (2) verify_unsat.py also accepts entries split into cubes and the encoding `dp+reddeg`; both arguments were read by the helper only, no fault found, and no claim uses them.
- *Answer by account A, 2027-01-01, not reviewed:* (1) is done; "How it was checked" now names the checks by drat-trim and cake_lpr.
- *Not checked:* any proof of unsatisfiability; the two arguments of point 2 by program.

## Dead ends

All on one shared core, 2026-12-13, solver output only (no certificate) unless stated.

- **R_ord(K_4, P_6^alt) <= 19 not shown.** `prove_unsat.py 4 6 19` (dp encoding, 580
  variables, 6,901 clauses; CaDiCaL 1.9.5 with LRAT) was stopped unfinished after
  67 min of CPU; the partial proof had reached 6.4 GB and was deleted. Next: cube-and-conquer
  on several cores, or extra implied clauses (each vertex has red degree <= 12, since its red
  neighbourhood must avoid a red K_3 and a blue P_6^alt and R_ord(K_3, P_6^alt) = 13), each
  with a written justification.
- **R_ord(K_4, P_6^alt) <= 19 by cubes, 2026-12-14: not finished.** Driver (scripts under
  ~/runs/r5-ordram-k4/scripts/, not in the repo): cubes on the edges (0,18),
  (0,17), (1,18), then (0,16), (2,18), (1,17), ... (0-based), each solved by CaDiCaL 1.9.5
  with LRAT streamed through a FIFO into lrat_check.c, a SHA-256 and a gzip copy; a cube
  that hits a wall-clock limit is split on the next edge. On the plain dp CNF (limit 240 s):
  cube {(0,18) B, (0,17) B, (1,18) B} UNSAT in 172 s (317 MB proof), cube {(0,18) B,
  (0,17) B, (1,18) R, (0,16) B, (2,18) B} UNSAT in 133 s (257 MB); {(0,18) B, (0,17) B,
  (1,18) R} timed out, and so did its children with (0,16) B and with (0,16) B, (2,18) R. On
  the dp+reddeg12 CNF (red degree <= 12, valid by R_ord(K_3, P_6^alt) <= 13 above; 4,684
  variables, 14,995 clauses; limit 300 s): the same two cubes UNSAT in 149 s (288 MB) and
  126 s (220 MB), the same parents timed out. All four finished cube proofs were accepted by
  lrat_check.c and by check_lrat.py (on the decompressed proof, hash rechecked). These are
  2 leaves of a tree whose other branches (all cubes with (0,18) or (0,17) red) were not
  started, so nothing is claimed. Proofs and the driver state are kept in
  ~/runs/r5-ordram-k4/{base_cubes,cubes}/ (about 340 MB gzip). Lessons: the
  cubes with blue long edges at the corners already need 2 to 3 minutes each on a shared
  core, and the red-heavy branches are harder, so this needs many more cubes on several
  cores (estimate: several CPU-hours) or stronger implied constraints.
- **CaDiCaL 1.9.5 (python-sat) numbers LRAT clause ids wrongly when the input has unit
  clauses** (2026-12-14): with cube literals added as unit clauses, the proof's first
  derived id was below the formula's clause count and lrat_check.c rejected it ("step id
  6903 not above earlier id 6904"); a 1-clause-per-edge CNF (a = 2) fails the same way.
  Workaround used: each cube literal l as the two clauses l y, l -y with one fresh variable.
- **Implied constraints, timing probes (2026-12-14, no proofs, shared core, CaDiCaL):** on
  K_4 vs P_5^alt at N = 15 (published 15), plain dp 149 s, plus red degree <= 9 40 s, plus
  also "a red edge has at most 4 common red neighbours" 49 s. CaDiCaL option stable=0 gave no
  gain on a 76 s cube (81 s). LRAT output costs about 60% (the same cube took 76 s without
  a proof, 125 s with). Kissat 4.0.4 on the whole dp+reddeg12 CNF at N = 19: no answer in
  25 min wall (about 60% of a core).
- **Lottery tickets for new lower bounds, 2026-12-14 (Kissat 4.0.4, 15 min wall each,
  about 60% of a shared core, no answer):** K_5 vs P_6^alt on ordered K_25 (dp CNF plus red
  degree <= 18 as a search restriction; Table 15 has >= 25, Conjecture 4.22 predicts 26) and
  K_4 vs P_8^alt on ordered K_26 (dp CNF plus red degree <= 17, which is implied there by the
  published R_ord(K_3, P_8^alt) = 18; table >= 26, conjecture 27). Neither run finished.
- **Toeplitz colourings** (colour of {i, j} depends only on j - i): none exists even at the
  known lower bounds (K_4 vs P_6^alt on 18, P_7^alt on 22, P_8^alt on 25, K_5 vs P_6^alt on
  24), so this restriction is useless here.
- **R_ord(K_4, P_8^alt) >= 27 not shown.** Kissat 4.0.4 on the dp CNF for N = 26: about
  2 min of CPU in a first run (stopped to free the core) and a second run stopped by a 12 min wall-clock
  limit with no answer; CaDiCaL 1.9.5: no answer in 120 s. N = 25 is SAT
  in 10 s (CaDiCaL), reproducing the table's >= 26. A heuristic that takes N = 25 colourings
  and tries to insert a 26th vertex at each of the 26 positions (all other edges fixed)
  found no extension for the 11 colourings it tried (about 4 min).
- **K_4 vs P_7^alt at N = 22 with CaDiCaL 1.9.5**: no answer in 120 s (Kissat found SAT in
  52 s, see above). N = 23 (Conjecture 4.22 predicts UNSAT) was not tried.
- **K_5 vs P_4^alt at N = 15** (published value 15): CaDiCaL 1.9.5 on the dp CNF gave no
  answer in 300 s; only used as a timing control.
- **Direct encoding** (one clause per increasing b-tuple, as in arXiv:2604.16188) is much
  slower than the dp encoding with CaDiCaL: K_3 vs P_8^alt at N = 18 took 232 s against
  6.9 s, and K_3 vs P_9^alt at N = 20 did not finish in about 22 min (litsweep probe) against
  261 s.
- **Reversal of the vertex order is not a symmetry** of these instances: it maps P_b^alt
  (pattern 1, b, 2, b-1, ...) to the path b, 1, b-1, 2, ..., a different ordered graph for
  b >= 4 (for b = 4 the vertex 4 has degree 2 in one and 1 in the other). The reversed K_22
  colouring has a blue P_7^alt (bad control `reversed_order.json`). No symmetry breaking or
  cube split was used in any run recorded here.
