# Session: second-checker-and-larger-a (2026-12-13)

Problem: [Three-colour Rado number of ax + 11y = 11z](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** (1) do the CaDiCaL LRAT proofs of CNF(S(a)), 17 <= a <= 50, pass a second
  LRAT checker written independently of check_lrat.py (in C, different structure)? (2) is
  CNF(S(a)) still unsatisfiable for a = 51, 52, ... (a not a multiple of 11), with proofs
  accepted by both checkers, using a streaming C generator for the CNF?
- **Hypotheses:** a coprime to 11, a >= 17; S(a) = {1} u {x <= N(a): x = 1 (mod a) or 11 | x};
  CNF(S) is the sub-instance defined in subset_sat.py (a subset of the full instance's
  clauses, so UNSAT of CNF(S) gives R3(a) <= N(a)). Both checkers are ours, so results stay
  computational evidence (AGENTS.md: drat-trim or cake_lpr would be needed for proof).
- **Why it matters:** two independently written checkers make a checker bug much less
  likely to hide a wrong refutation; values a >= 51 extend the evidence for Conjecture 1.1
  of arXiv:2505.12085 at b = 11.
- **First experiment:** write lrat_check.c, test it on good and corrupted proofs (dropped
  hint, dropped literal, renumbered hint, early empty clause, clause not implied), then run
  it on regenerated proofs for every recorded a and compare SHA-256 with subset_upper.json.
  Then gen_subset.c, byte-compared with subset_sat.py for several a <= 50, then solve
  a = 51, 52, ... under a 3 GB address-space limit.
- **Falsified if:** a recorded proof is rejected by the C checker (then find which checker
  is wrong); a C-generated CNF differs from the Python one; CNF(S(a)) is satisfiable for
  some a >= 51 (S(a) would then not be enough, which says nothing about R3(a) itself).
- **Stop when:** every recorded proof is checked by both checkers and a reaches the memory
  limit (3 GB) or about 2 hours of total work.
- **Changed since earlier attempts:** the earlier session had one checker (check_lrat.py)
  and Python CNF generation that needed about 5 GB at a = 50.

## Outcome

- **Second checker:** `lrat_check.c` (C, written here, structurally unlike check_lrat.py;
  RUP with hint order, RAT per the LRAT format, deletions, strictly increasing ids). Tests in
  `test_problem.py` (good and bad small proofs, RAT cases, a CaDiCaL pigeonhole proof and
  corrupted copies); 20 corrupted copies of the a = 34 proof (dropped hint, dropped literal,
  renumbered hint, early empty clause, non-implied clause) rejected by both checkers.
  CaDiCaL 1.9.5 emitted no RAT steps.
- **All recorded proofs double-checked:** for 17 <= a <= 49 (a != 22, 33, 44) the regenerated
  proofs have the recorded SHA-256 and both checkers accept them; a = 50 needed `arena=0`
  under 3 GB, giving a different proof, accepted by both (`lrat_second_check.json`).
- **C generator:** `gen_subset.c` reproduces the recorded CNF bytes (SHA-256) for all 31
  recorded a.
- **a = 51, 52:** UNSAT with proofs accepted by both checkers (computational evidence,
  `subset_upper.json`). a = 53 ran out of the 3 GB address space in the solver.
- **a = 44** is a multiple of 11, outside the hypotheses; it was never a gap.
- Commands: RESULT.md, "How it was checked".

## Next question

Can the solver's memory be cut enough for a >= 53 (most clauses are the about 1.5 a^4
clauses inside the class 1 (mod a); a smaller S' with multiples of 11 only up to
11(a^2 + a + 23) is also UNSAT at a = 17, 23, 34 but saves only about 20%), or, better,
can drat-trim be run on the recorded proofs on a machine where it is available?
