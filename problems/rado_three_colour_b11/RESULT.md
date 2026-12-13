# Result: Three-colour Rado number of ax + 11y = 11z

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Partial. Recorded so far:

- **Lower bound** R3(a) ≥ N(a) = a³ + a² + 23a + 1: Theorem 1.3 of arXiv:2505.12085 (proved
  for every a in the domain); its colourings are re-checked here at a = 17, 18, 19
  (`lower_bounds.json`, `verify.py`).
- **Upper bound for 17 ≤ a ≤ 32 (a ≠ 22), SAT with checked proofs:** every 3-colouring of
  {1, …, N(a)} has a monochromatic solution. CaDiCaL 1.7.3 found each instance unsatisfiable,
  and `lrat-check` from drat-trim (commit 2e3b2dc) verified every LRAT proof; so did
  `check_lrat.py`, a small checker written here (`sat_upper.json`). With the lower bound this
  gives R3(a) = N(a) for those a. For a ≤ 30 this reproduces Table 1 of arXiv:2505.12085;
  R3(31) = 31466 and R3(32) = 34529 are not in any source we checked. The general claim
  (every a ≥ 17) stays open.
- **R3(a) = N(a) for 34 ≤ a ≤ 50 (a ≠ 44), SAT on a subset, proofs checked by check_lrat.py
  only (2026-12-13):** for S(a) = {1} ∪ {x ≤ N(a) : x ≡ 1 (mod a) or 11 | x}, the clauses of the
  full instance that mention only integers of S(a) (CNF(S), defined in `subset_sat.py`) are
  unsatisfiable. CNF(S) is a subset of the full CNF, so every 3-colouring of {1, …, N(a)} has
  a monochromatic solution, R3(a) ≤ N(a), and with Theorem 1.3, R3(a) = N(a). At a = 34,
  S has 4,853 integers (of 41,243) and CNF(S) 2,810,202 clauses; CaDiCaL 1.9.5 refutes it in
  6 s with a 3.6 MB LRAT proof. At a = 50, 14,035 integers and 13,952,261 clauses (`subset_upper.json`).
  The LRAT proofs were checked by `check_lrat.py`, this repo's own checker; drat-trim and
  cake_lpr are not installed on the machine used, so by this repo's rule these values are
  **computational evidence** until an established checker re-checks the proofs (they regenerate
  deterministically; command below). `verify_subset.py` independently rebuilds each CNF(S),
  checks that every clause is a clause of the full instance (each solution multiplied out), and
  matches its SHA-256 and size to the record. The same S(a) also gives refutations, checked the
  same way, for every 17 ≤ a ≤ 32, a ≠ 22, agreeing with the drat-trim-checked full instances.
  As far as the sources in STATEMENT.md show, R3(a) for 31 ≤ a ≤ 50 is not published anywhere.
- **Forcing sets:** the refutations use 711 integers at a = 17 and 2,124 at a = 28, growing
  roughly like a², and polynomial pools for a ≡ 6 (mod 11) were 3-colourable (Dead ends).
  Details in `sessions/2026-12-12-sat-reproduce-and-forcing-sets.md`.

## How it was checked

- `uv run python problems/rado_three_colour_b11/verify.py` re-checks the three colourings.
- `python3 problems/rado_three_colour_b11/sat_upper.py 17 18 …` regenerates each CNF (SHA-256
  in `sat_upper.json`), runs CaDiCaL 1.7.3 (Ubuntu 24.04 package) with an LRAT proof and
  re-checks it with `check_lrat.py` and, with `LRAT_CHECK=<drat-trim>/lrat-check`, with
  drat-trim's checker (github.com/marijnheule/drat-trim, commit
  2e3b2dc0ecf938addbd779d42877b6ed69d9a985, built with its Makefile). Solver times are in the record (3 s to 264 s on one core;
  the machine had 15 GB RAM). At a = 34 CaDiCaL ran out of memory (about 80 million clauses), so
  a ≥ 34 needs a smaller encoding or more memory (the subset encoding below, 2026-12-13). Proofs are not committed; the same solver version regenerates them.
  `pytest` checks the encoding against brute force on small cases and the checker on good and
  bad proofs; CI does not run the solver.

- `uv run python problems/rado_three_colour_b11/subset_sat.py 34 35 … --out DIR` writes
  CNF(S(a)) to DIR, solves it with CaDiCaL 1.9.5 through python-sat 1.9.dev25 (the `lrat` and
  `binary = 0` options are set before the proof tracer is attached, so the proof is text LRAT),
  checks the proof with `check_lrat.py`, and records the SHA-256 and sizes in
  `subset_upper.json`. Each a takes 10 s to 3 min on one core and under 5 GB (CNF generation in
  Python dominates; a = 49, 50 needed the streaming writer). The proofs are 3.6 MB to 17 MB
  and are not committed; re-running the command reproduces the same files byte for byte
  (checked at a = 17 and a = 34). To re-check one with drat-trim:
  `lrat-check DIR/a34/subset_a34.cnf DIR/a34/subset_a34.lrat` (not run here).
- `uv run python problems/rado_three_colour_b11/verify_subset.py` rebuilds every recorded
  CNF(S) with its own code and compares it with the record (controls in
  `controls/verify_subset/`). It does not re-run the solver or the proof check.
- Checks of the checker on real proofs (2026-12-13): twelve corrupted copies of the a = 34
  proof (a hint dropped, a literal dropped, a hint renumbered, an early empty clause) were all
  rejected by `check_lrat.py`. A test (`test_solver_lrat_proof_is_checked`) does the same on a
  small pigeonhole proof from the same solver path.

## Review

None yet.

## Dead ends

- **Finite polynomial forcing set, a ≡ 6 (mod 11), 2026-12-12.** `forcing_pool.py` grew pools
  of degree ≤ 3 polynomials (11·p ∈ ℤ[a], integer-valued on the class, 1 ≤ p ≤ N(a) checked
  numerically for a = 17, 28, …, 446 plus leading terms) from the Theorem 1.3 breakpoints and
  (αa + β)/11 seeds, closed under y → y ± a·x/11. Pools of 7,827, 77,651 and 24,858 polynomials
  were all 3-colourable on their identity hypergraphs. Not ruled out in general, but the
  a²-sized refutation cores point the same way: a proof likely needs steps along whole
  progressions y + a·k·j, not a fixed finite set.
- **Lazy clause generation on all of {1, …, N}, 2026-12-13.** Solve with only the colour
  clauses, add the clauses of solutions that the candidate colouring makes monochromatic,
  repeat (`subset_sat.py`, first version, not kept). At a = 17 it needed 385,013 of the 917,581
  solutions (all 5,594 integers) before the clauses became unsatisfiable; with phases forced to
  the Theorem 1.3 colouring it slowed to minutes per round. Replaced by the structured subset.
- **Smaller structured subsets at a = 17 (2026-12-13):** the residue class 1 (mod 17) alone
  (330 integers) and the class with only the multiples of 11 up to 11a² + 11a (618 integers)
  are 3-colourable; with every multiple of 11, the classes r ≠ 1 (mod 17) are 3-colourable and
  r = 1, the class of N, is not. The core extracted from CNF(S(34)) by one assumption-based
  core step has 1,828 integers; iterating at a = 17 shrank a core of the full instance to 328
  integers (146 multiples of 11, 174 integers ≡ 6 (mod 17)), so the core is not unique.
