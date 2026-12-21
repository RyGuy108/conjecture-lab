# Session: tabu-orbits-and-prior-art (2026-12-21)

Problem: [Small r-identifying codes in the binary hypercube Q_n](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** (a) do Ranto (DCC 2011), Exoo-Junnila-Laihonen-Ranto (AAM 2009, DAM 2008), Exoo-Laihonen-Ranto and Junnila-Laihonen (2010-2025) already give M_4(9) <= 13, M_5(11) <= 16 or other cells below the EJC 2010 table, and what are the current best M_1(n), n = 8..12? (b) Is there an r-identifying code one below the newest table read in M_4(11) (19), M_5(8) (20), M_2(8) (20), M_4(7) (13) or M_1(n), n = 8..10?
- **Hypotheses:** codes are subsets of F^n; I_r(C;x) = B_r(x) ∩ C must be nonempty and pairwise distinct over all x in F^n; for the orbit search, codes are unions of orbits of a chosen subgroup G of Aut(Q_n) (translations by a subspace, cyclic coordinate shifts, or both), which restricts the search but not the verification.
- **Why it matters:** a published code at or below our sizes withdraws the "new" label; a code one below the table in another cell is a further improvement.
- **First experiment:** read the Ranto DCC 2011 full text (Springer, alphaXiv, author pages) and Exoo-Junnila-Laihonen-Ranto; then tabu search (search2.c, incremental collision counts) at M_5(8) = 20 and M_4(11) = 19, unrestricted and on orbits of translation subgroups of order 2 and 4 and of cyclic shifts.
- **Falsified if:** a source gives the same or better bounds (route (a)), or tabu and orbit annealing never reach cost 0 at table - 1 within the time budget (route (b)).
- **Stop when:** about 50 minutes of total compute, or every target cell tried in each of the three modes.
- **Changed since earlier attempts:** round 5 used plain simulated annealing on unrestricted codes and read only abstracts of Ranto 2011; this session adds tabu search with incremental collision counting, orbit-restricted search under subgroups of Aut(Q_n), the r = 1 cells, and a fresh attempt at the full texts.

## Outcome

- Prior art (route a): no source read gives M_4(9) <= 13, M_5(11) <= 16 or any value below the
  EJC 2010 tables for n <= 12. Read this time: EJC 2010 Table 1 (r = 1) and its printed 112-word
  code, Exoo-Junnila-Laihonen-Ranto EJC 2010 (lower bounds and (r, <= 2)-codes only), the
  abstracts of DAM 2008 and AAM 2009, Dhanalakshmi-Durairajan IJPAM 2019 in full, and the 2024
  survey's Section 3.3 (still cites the 2010 codes as the best). Ranto DCC 2011 is still
  paywalled (abstract only) and the HAL chapter still sits behind a bot check; Ranto's codes
  are linear, so they cannot give either new bound. The claims stand, with that caveat.
- Search (route b): `search2.c` (orbit annealing and tabu) found nothing one below the table in
  M_2(8), M_5(8), M_4(7), M_4(11), M_1(8), M_1(9), M_1(10) (RESULT.md, Dead ends, Round 6).
  Unrestricted annealing reached cost 1 in all 40 seeds at M_2(8) = 20 and all 22 seeds at
  M_4(7) = 13; symmetric codes froze at high cost; tabu was weaker than annealing on a control.
- Added: r = 1 values to verify.py's table, the published r = 1 codes as good controls and three
  r = 1 bad controls, `search.py orbit`, and tests for `search2.c`. About 45 minutes of compute.

## Next question

Is M_4(7) = 13 or 14? An exact search for a 13-word code of length 7 whose 2-ball traces are
distinct with exactly one empty (with the S_7 symmetry and the uncovered word fixed at 0) would
settle the first open exact value in Table 4.
