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
  a ≥ 34 needs a smaller encoding or more memory. Proofs are not committed; the same solver version regenerates them.
  `pytest` checks the encoding against brute force on small cases and the checker on good and
  bad proofs; CI does not run the solver.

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
