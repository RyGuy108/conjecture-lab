# Session: four-colour-cells (2026-12-21)

Problem: [Chromatic Gallai-Ramsey numbers for cliques (Budden-Poudel)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** what are G4_12(m, …, m) for m = 3, 4, 5, 6, G4_13(q, q, q, q) for small q,
  and which further four-colour cells can be settled with witnesses and refutations?
- **Hypotheses:** Gallai 4-colourings of K_n; sets and argument order as in STATEMENT.md;
  symmetry breaking only by a colour-0 unit on edge 01 when the cell is invariant under
  enough colour permutations (checked in verify.py).
- **Why it matters:** these are the other two families named in arXiv:2612.23738; the
  screen left G4_12(5, …, 5) between 13 and 26.
- **First experiment:** blow-up constructions from the Gallai structure (2-coloured base,
  2-coloured blocks); a Gallai-partition case analysis for G4_12(5^6) ≤ 16 + 1 from
  G3(5, 5, 5) = 9; SAT with LRAT at n = 17 as an independent check.
- **Falsified if:** the K16 blow-up has a 2-coloured K5 or a monochromatic triangle, or the
  n = 17 CNF is SAT.
- **Stop when:** the diagonals are settled or each remaining case runs past a 20-minute solve.
- **Changed since earlier attempts:** the screen used no symmetry breaking or constructions
  and timed out above n = 12.

## Outcome

- G4_12(5^6) = 17: K16 blow-up (`search.py blowup16`) checked by verify.py; upper bound from
  gr^2_4(K5) = 17 (Li-Broersma-Wang, cited) and the hand argument in RESULT.md (uses
  gr^2_3(K5) = 9). The plain CNF at n = 17 was not refuted in about 7 min (proof > 1 GB),
  so it was stopped (dead end).
- dp.py (Gallai-partition programme) gave all 276 G4_12 cells with arguments in {3..6} and all
  70 G4_13 cells in {3..7}, plus the G4_13 diagonal to q = 11, with witnesses; it reproduces
  every SAT value, gr_4(K3) = 26 and gr^2_4(K5) = 17.
- With the vertex-0 sorting clauses (`sort0`), every dp value ≤ 15 was refuted with checked
  LRAT (326 runs, 639 s solver, ≤ 57 s each; G4_13(8^4) = 12 in 57 s). 14 G4_12 cells (values
  16, 17, 21) and G4_13(9^4), (10^4) have witnesses only.

## Next question

Refute the dp values 16, 17, 21 for G4_12 and G4_13(9^4) = 17, (10^4) = 19 with stronger symmetry breaking (Gallai-partition-guided cube and conquer), or give hand proofs from the structure theorem.
