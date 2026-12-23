# Session: off-diagonal-table (2026-12-23)

Problem: [Ordered Ramsey numbers of the orderings of K4 minus an edge](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** what is R_ord(H1, H2) for each pair of different orderings H1, H2 of K_4 minus
  an edge, with certificates?
- **Hypotheses:** none beyond STATEMENT.md; no symmetry breaking in the off-diagonal CNFs.
- **Why it matters:** completes a certified version of Overman et al.'s Table 1 (21 entries).
- **First experiment:** the direct CNF for the nine pairs up to reflection, N = 12 upward,
  600 s per CNF.
- **Falsified if:** a pair has a colouring at the value printed by Overman et al., or none
  just below it.
- **Stop when:** all nine pairs have a colouring at R - 1 and an LRAT-checked refutation at R.
- **Changed since earlier attempts:** the 2026-12-21 screen used 60 to 120 s per CNF and was
  stopped early; here slow pairs go straight to 64-cube splits.

## Outcome

- Screen: (D12, D13), (D12, D14), (D13, D23) refuted at 14 and (D12, D23) at 13 in one CNF each
  (under 3 minutes); (D12, D24) at 14, (D12, D34) at 13, (D13, D14) at 15, (D13, D24) at 15 and
  (D14, D23) at 14 timed out at 600 s and were split into 64 cubes each (`search.py cubes H1 H2
  N DIR`), all 320 cubes UNSAT (6,928 s of solver time in total, longest cube 264 s).
- Colourings at R - 1 for all 15 pairs (`search.py record`), checked by verify.py.
- 324 proofs (32.2 GB), all accepted by lrat_check.c; check_lrat.py accepted the four single
  proofs and 26 of the (D12, D24) cubes and was not run on the other 294 cubes.
- Re-reading Overman et al.'s Table 1 for the comparison showed that the earlier record had
  misread it; read correctly, all 21 of its entries agree with the values certified here
  (RESULT.md, Correction).

## Next question

none for this problem; a second-model review of the certificates is what remains.
