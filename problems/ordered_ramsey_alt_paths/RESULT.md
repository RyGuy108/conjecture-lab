# Result: Small ordered Ramsey numbers of cliques and monotone cycles versus alternating paths

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

New results (status `partial`; Conjectures 4.13 and 4.22 of arXiv:2604.16188 stay open):

1. **R_ord(K_3, P_9^alt) = 20.** Table 15 of arXiv:2604.16188 gives >= 20; arXiv:2611.08375
   (Nov 2026) lists Conjecture 4.22 as open. Lower bound: `result.json` holds a colouring of
   ordered K_19 with no red K_3 and no blue P_9^alt (this reproduces the table's bound).
   Upper bound: the CNF below for N = 20 is unsatisfiable, with an LRAT certificate checked
   by two LRAT checkers (see "How it was checked" for what they are and are not).
2. **R_ord(K_4, P_7^alt) >= 23.** `result.json` holds a colouring of ordered K_22 with no
   red K_4 and no blue P_7^alt. Table 15 gives >= 22; Conjecture 4.22 predicts exactly 23.
   The upper bound <= 23 is not shown.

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
  /home/claude/runs/ordered-ramsey/cert/K3_P9_N20_dp.lrat on the work machine and is
  should be reproduced by the same command (single-threaded CaDiCaL, same CNF and version).
- Proof checks (2026-12-13): `lrat_check` (this folder's lrat_check.c, copied from branch
  fm/b-rado-ext commit 07463b3, gcc -O2) printed "s VERIFIED: empty clause 3128562 derived
  (6124 formula clauses, 3122438 additions, 0 RAT, 3015164 deletions)" in 10 s;
  `check_lrat.py` (copied from branch fm/b-rado-a34 commit 9caae05, changed only to stream
  the proof twice instead of holding it in a list) printed "VERIFIED: empty clause derived"
  in 3 min 12 s. Both checkers are this repo's own code, not an established checker such as
  drat-trim or cake_lpr (neither is installed here), and both rejected a truncated proof and
  a formula with one used clause altered in a sanity test. A reviewer should re-run the
  proof through cake_lpr or drat-trim's lrat-check before any status change.
- `verify_unsat.py` rebuilds the CNF with its own code (not search.py) and checks its
  variable count, clause count and SHA-256 against `unsat.json`; with
  `ORD_RAMSEY_LRAT_DIR=<folder>` it also checks the proof file's hash and size. Good control:
  the record for R_ord(K_3, P_7^alt) <= 15 (published value; its 5.5 MB proof passed both
  checkers). Bad controls: a claim of <= 19, n = 19, b = 8, wrong hash, wrong clause count,
  the direct encoding, no checker listed, a float.

Encoding speed (one shared core, CaDiCaL 1.9.5, UNSAT at the published value): K_3 vs P_7^alt
at N = 15: 0.6 s dp vs 3.8 s direct (litsweep probe); K_3 vs P_8^alt at N = 18: 6.9 s dp vs
232 s direct. Controls reproduced with the dp encoding (solver output, no certificate): K_3
row 5, 8, 10, 13, 15, 18 (b = 3..8), K_4 row 7, 11, 15 (b = 3..5), K_5 vs P_3^alt = 9, all as
in Table 15. K_5 vs P_4^alt at N = 15 did not finish in 300 s.

## Review

No review yet.

## Dead ends

All on one shared core, 2026-12-13, solver output only (no certificate) unless stated.

- **R_ord(K_4, P_6^alt) <= 19 not shown.** `prove_unsat.py 4 6 19` (dp encoding, 580
  variables, 6,901 clauses; CaDiCaL 1.9.5 with LRAT) was stopped unfinished after
  67 min of CPU; the partial proof had reached 6.4 GB and was deleted. Next: cube-and-conquer
  on several cores, or extra implied clauses (each vertex has red degree <= 12, since its red
  neighbourhood must avoid a red K_3 and a blue P_6^alt and R_ord(K_3, P_6^alt) = 13), each
  with a written justification.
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
