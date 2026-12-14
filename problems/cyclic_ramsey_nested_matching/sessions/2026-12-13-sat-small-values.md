# Session: sat-small-values (2026-12-13)

Problem: [Small cyclic Ramsey numbers of nested matchings](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** for the (k, l) that Table 28 of arXiv:2604.16188 leaves open with kl <= 24
  ((5,4), (7,3), (8,3), (6,4), (4,6), (3,8)), is there a 2-colouring of K_N^cyc, N = kl (or
  larger), with no red cyclic NM_2k and no blue K_l (value > kl)? If not, is N = kl UNSAT
  (value = kl)? Second: the Conjecture 4.32 upper bound for the smallest open (k, l).
- **Hypotheses:** R_cyc as in STATEMENT.md; red NM_2k means some 2k vertices and some rotation
  of their cyclic order x_1 < ... < x_k < y_k < ... < y_1 with all {x_i, y_i} red; blue K_l
  means l vertices with all pairs blue. Lower bound: one explicit colouring of K_(R-1).
  Upper bound: every colouring of K_R fails, shown by UNSAT of a CNF with one clause per
  copy, plus symmetry breaking that is sound for the dihedral group of the N-gon.
- **Why it matters:** gives the first small data after the disproof of 4.36 and the smallest
  counterexample if one is this small; reproductions of known entries are controls only.
- **First experiment:** controls: R_cyc(NM_6, K_3) = 9 and R_cyc(NM_4, K_4) = 8 (colouring
  plus LRAT-checked UNSAT), then circulant search and CaDiCaL on N = 20 for (5,4), N = 21
  for (7,3).
- **Falsified if:** a control does not reproduce (encoding bug), or a value differs from the
  table where the table is exact.
- **Stop when:** about 2 hours of compute in total, or an UNSAT needs a proof too large to
  check on this machine (then record computational evidence only).
- **Changed since earlier attempts:** first attempt here; arXiv:2604.16188 used Kissat with
  no symmetry breaking and (per the companion paper) short time limits.

## Outcome

Controls reproduced first: R_cyc(NM_6, K_3) = 9, R_cyc(NM_4, K_4) = 8, R_cyc(NM_6, MP_4) = 10,
R_cyc(NM_8, MP_4) = 11, R_cyc(NM_8, K_4) = 16 (SAT at R - 1, UNSAT at R, as in Tables 20 and
28 of arXiv:2604.16188; the first three recorded with LRAT proofs). The lex-leader clauses
were checked by counting models: on six small instances, models with them = D_n-orbits of
models without them.

Results (all in result.json, re-checked by verify.py; commands in RESULT.md):
- (5, 4): circulant colouring of K_19, UNSAT at 20 (59 s with lex clauses, 110 s without)
  -> R_cyc(NM_10, K_4) = 20 = kl.
- (7, 3): colouring of K_20, UNSAT at 21 (96 s; 265 s without) -> 21 = kl.
- (4, 6): circulant colouring of K_23, UNSAT at 24 (559 s, 247 MB proof) -> 24 = kl.
- (3, 8): circulant colouring of K_23, UNSAT at 24 (84 s) -> 24 = kl.
- 4.32 upper bound: MP, (6, 5) UNSAT at 22 (30 s) and (8, 4) UNSAT at 23 (61 s); with the
  Prop. 3.9 colourings of K_21 and K_22 these give 22 and 23, the conjectured values.
- Circulant lower bounds >= kl for (8, 3), (6, 4), (4, 7), (4, 8), (8, 4), (6, 5); for even k
  the pattern {jl - 1, jl : j <= k/2} on kl - 1 vertices works for all even k <= 10, l <= 10
  (scratch check).
- (8, 3) at N = 24: no answer in 1200 s; a second run of 2700 s also gave no answer.
- (6, 4) at N = 24: CNF too large for the 2 GB budget.
No counterexample to Conjecture 4.36 with kl <= 24 except possibly (8, 3) and (6, 4).

## Next question

Is R_cyc(NM_16, K_3) = 24 and R_cyc(NM_12, K_4) = 24, i.e. does a non-circulant colouring of
K_24 beat kl there (cube-and-conquer, or a stronger symmetry reduction, with more memory)?
