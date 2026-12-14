# Session: dp-encoding-n24 (2026-12-14)

Problem: [Small cyclic Ramsey numbers of nested matchings](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** is every 2-colouring of K_24^cyc forced to have a red cyclic NM_16 or a blue
  K_3 ((k, l) = (8, 3)), and a red cyclic NM_12 or a blue K_4 ((6, 4))? I.e. is
  R_cyc(NM_2k, K_l) = 24 = kl there (lower bound >= 24 already recorded)?
- **Hypotheses:** definitions as in STATEMENT.md. Upper bound by UNSAT of a CNF that is
  satisfiable iff a good colouring of K_24^cyc exists, with an LRAT proof checked by the
  repo's two checkers. New here: the red-NM_2k constraint is encoded with interval-DP
  auxiliary variables F(a, L, t) = "the arc a, a+1, ..., a+L holds t pairwise nested red
  chords" (only the direction "structure present => F true"), instead of one clause per
  2k-subset; the dihedral lex-leader clauses of the first session are kept.
- **Why it matters:** these are the last two Table 28 cells with kl <= 24 that are not exact;
  a SAT answer would be the smallest known counterexample to Conjecture 4.36.
- **First experiment:** controls first: the dp CNF must give the recorded answers (SAT at
  kl - 1, UNSAT at kl) for (3, 3), (2, 4), (5, 4), (7, 3); then CaDiCaL on (8, 3) and (6, 4)
  at N = 24 with lex clauses; in parallel cheap SAT probes restricted to colourings invariant
  under rotation by 24/d (d | 24) in case a structured counterexample exists.
- **Falsified if:** a control disagrees with the recorded value (encoding bug), or a model at
  N = 24 that verify.py accepts (then 4.36 fails at (8, 3) or (6, 4)).
- **Stop when:** both cells are settled with checked proofs, or about 90 minutes of solver
  time per cell without an answer (then try a checked-complete cube split once, and record
  the outcome as a dead end if it also fails).
- **Changed since earlier attempts:** the 2026-12-13 session used the direct encoding (5.9M
  clauses for (8, 3), 16M for (6, 4), which did not fit in 2 GB); the dp encoding has a few
  thousand auxiliary variables and tens of thousands of clauses.

## Outcome

Both cells settled, and four more. Controls first: the dp CNF reproduced SAT at kl - 1 and
UNSAT at kl for (3, 3), (2, 4), (5, 4), (7, 3) (each under 1 s) and UNSAT at 24 for (4, 6) and
(3, 8); 600 random colourings agreed with verify.py's checks (scratch), and test_problem.py now
checks this against the literal definition.

- (8, 3), N = 24: UNSAT in 1 s without symmetry breaking (10472 clauses; the direct encoding
  had run 2700 s without an answer). (6, 4), N = 24: UNSAT in 12 s (17538 clauses; the direct
  CNF had 16M). LRAT proofs (11 MB, 93 MB) accepted by check_lrat.py and lrat_check.c. With
  the lower bounds already recorded: R_cyc(NM_16, K_3) = R_cyc(NM_12, K_4) = 24 = kl.
- Further cells at N = kl, all UNSAT with checked proofs: (9, 3) at 27 (84 s, no sb),
  (5, 5) at 25 (27 s, lex), (10, 3) at 30 (916 s, lex, 1.4 GB proof, lrat_check.c only),
  (7, 4) at 28 (585 s, lex, 1.4 GB proof, lrat_check.c only). Not settled: (4, 7) and (6, 5)
  (480 s with lex each).
- Goal 2 (second part of this session, same contract's time box): the residue colouring
  (red iff the clockwise difference is 0 or -1 mod l, on kl - 1 vertices) has no red cyclic
  NM_2k and no blue K_l for every k >= 1, l >= 2; a half-page proof is in RESULT.md (marked
  unreviewed); verify.py checks it exactly for k <= 10, 2 <= l <= 10. It contains the even-k
  circulant of the first session. arXiv:2611.08375 Prop. 3.9 is for MP_l, not K_l; neither
  paper states R_cyc(NM_2k, K_l) >= kl.
- Exploratory, no proofs kept: no circulant counterexample to 4.36 for l = 3 at N = 3k,
  k = 10..16, 20, 24, 28, 32; none invariant under rotation by 2 or 3 for even k = 10..20.

Commands: RESULT.md ("Interval-DP encoding"); logs in the run directory r5-cyclic-n24 (outside the repo).

## Next question

Is R_cyc(NM_8, K_7) = 28 and R_cyc(NM_12, K_5) = 30, i.e. do (4, 7) and (6, 5) also equal kl?
Both are UNSAT-or-SAT questions on about 1.2M and 0.15M clauses that the dp encoding with lex
clauses did not settle in 480 s; a checked-complete cube split, or an encoding of "no blue
K_l" with fewer clauses, is the next step. Separately: for l = 3, the smallest k with
R_cyc(NM_2k, K_3) > 3k (Theorem 4.1 of arXiv:2611.08375) is now known to be at least 11.
