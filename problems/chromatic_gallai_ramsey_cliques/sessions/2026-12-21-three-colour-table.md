# Session: three-colour-table (2026-12-21)

Problem: [Chromatic Gallai-Ramsey numbers for cliques (Budden-Poudel)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** what is G3(i, j, k) = gr^3_{1,2}(K3, K3, K3, K_i, K_j, K_k) for every
  2 ≤ i ≤ j ≤ k ≤ 6, with a witness colouring of K_{G3−1} and an LRAT-logged refutation at G3?
- **Hypotheses:** Gallai 3-colourings of K_n (not necessarily onto); an {a, b}-coloured K_m
  uses only colours a and b (monochromatic counts); colours 0, 1, 2 = red, blue, green; sets
  {0,1}, {0,2}, {1,2} carry i, j, k.
- **Why it matters:** with symmetry and saturation (STATEMENT.md facts 1 and 3) it gives the
  whole three-colour clique table that arXiv:2612.23738 names as a next step.
- **First experiment:** `search.py table3`: for each sorted cell, increase n from 2 until the
  plain CNF is UNSAT; record the last SAT model and an LRAT refutation at the threshold.
- **Falsified if:** a cell's threshold disagrees with the screen's table, or exceeds
  min(11, gr^3_2(K_i, K_j, K_k)) where arXiv:2610.41971/2611.40188 give that value (which
  would point to an encoding bug), or verify.py rejects a witness.
- **Stop when:** all 35 cells have witnesses and checked proofs, or 20 minutes of compute.
- **Changed since earlier attempts:** first attempt in the repo (the screening script gr.py
  found the same 3..6 table without proofs or witnesses).

## Outcome

- `python3 search.py table3 --out DIR` (45 s): all 35 cells settled, each with a witness at
  value − 1 (none needed for value 2) and an LRAT refutation at the value accepted by
  check_lrat.py (solver ≤ 6 s, proofs ≤ 26 MB). Values as in RESULT.md; they match the screen.
- Falsifier not triggered: every cell is ≤ min(11, g(i, j, k)) where arXiv:2610.41971 and
  arXiv:2611.40188 give g; strict at (3,5,5), (3,5,6), (4,6,6). Brute force over all colourings
  agrees on (2,3,3), (3,3,4), (3,4,4), (3,3,5); dp.py agrees on all 35.
- Side result: the (5,5,6) witness gives g(5,5,6) ≥ 11, so g(5,5,6) = 11 with
  g(5,5,7) = 11 (arXiv:2611.40188); not checked whether this is stated elsewhere.

## Next question

Is there a short Gallai-partition proof of each G3 value (as arXiv:2612.23738 gives for stars), so that the table no longer rests on our own LRAT checker?
