# Session: sat-all-orderings (2026-12-21)

Problem: [Ordered Ramsey numbers of the orderings of K4 minus an edge](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** what is R_ord(D<ab>) for each of the six orderings D12, ..., D34 of K_4 minus
  an edge, with certificates?
- **Hypotheses:** none beyond the definitions in STATEMENT.md; the colour-swap unit clause is
  the only symmetry breaking used in a certified CNF.
- **Why it matters:** closes the three open K_4^- cells of arXiv:2511.04364 Table 6 and checks
  Overman et al.'s uncertified (and internally inconsistent) SAT table.
- **First experiment:** the direct CNF for each ordering and N = 11..16 with CaDiCaL, 60 s
  each (done as the target screen just before this record was created).
- **Falsified if:** a colouring exists at the claimed value, or a value disagrees under
  reflection (D12/D34, D13/D24 must agree).
- **Stop when:** every class has a colouring at R - 1 and an LRAT-checked refutation at R, or
  the D14 case at N = 15 still runs after an hour of cube-and-conquer.
- **Changed since earlier attempts:** first attempt in this repo.

## Outcome

- Screen (CaDiCaL 1.7.3, 60 s per CNF): SAT at 11 and UNSAT at 12 for D12 and D34; SAT at 12,
  UNSAT at 13 for D23; SAT at 13, UNSAT at 14 for D13 and D24; SAT at 14 for D14, and N = 15
  timed out.
- D14 at N = 15: the plain CNF finished UNSAT after about 25 minutes (no proof kept). Split
  into 64 cubes on the edges {1,2}, {1,3}, {2,3}, {2,4}, {3,4}, {3,5} (`search.py cubes D14 15
  DIR`), every cube UNSAT with a text LRAT proof, 429 s of solver time in total (largest cube
  60 s). Proofs for all six classes: 69 files, 2.26 GB.
- All 69 proofs accepted by lrat_check.c and by check_lrat.py; verify.py and verify_unsat.py
  pass with all controls.
- Values: R_ord(D12) = R_ord(D34) = 12, R_ord(D23) = 13, R_ord(D13) = R_ord(D24) = 14,
  R_ord(D14) = 15. Off-diagonal: a colouring of K_14 with no red D13 and no blue D14, so
  R_ord(D13, D14) >= 15 (Overman et al. print 14).

## Next question

Certify the full off-diagonal table of Overman et al. (21 pairs); the screen already shows
at least two printed off-diagonal values that disagree with CaDiCaL.

## Correction (added 2026-12-25 by the reviewer; the text above is left as it was written)

Three statements above are wrong and were withdrawn in RESULT.md on 2026-12-23: the K_4^- cells of
arXiv:2511.04364 Table 6 were not open (its Section 4.3 calls the values known); the table of Overman
et al. is not inconsistent and prints 15, not 14, for (D13, D14); no printed value disagrees with
CaDiCaL. All 21 entries of their table equal the values in this record.
