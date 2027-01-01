# Result: Three-colour Rado number of ax + 11y = 11z

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Partial. Recorded so far:

- **Possible prior art (noted 2026-12-13, unreviewed, not checked here):** a December 2026
  preprint by GitHub user arihantlodha-cmd (repository `rado-azb-conjecture`, Zenodo
  doi:10.5281/zenodo.25131076) claims a proof of Conjecture 1.1 of arXiv:2505.12085 for every
  b ≥ 3, which includes this problem's formula for every a (Lean-checked LRAT upper bounds for
  4 ≤ a ≤ 64, a paper proof for a ≥ 65). Only its README was read, by another account-B agent;
  it was not opened for this record. If it holds, the values below for a ≤ 64 are
  reproductions, not new. Details in STATEMENT.md (Literature check).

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
- **What rests on what.** The upper bounds R3(a) ≤ N(a) for 17 ≤ a ≤ 52 (a ≠ 22, 33, 44) are shown here, and so are the
  lower bounds for a = 17, 18, 19. For a ≥ 20 the lower bound, and with it the exact value, is Theorem 1.3 of
  arXiv:2505.12085, which we cite and did not check. `claims.toml` therefore claims exact values only for a = 17, 18, 19.
- **R3(a) ≤ N(a) for 34 ≤ a ≤ 50 (a ≠ 44), SAT on a subset of the integers, with checked proofs:** for S(a) = {1} ∪ {x ≤ N(a) : x ≡ 1 (mod a) or 11 | x}, the clauses of the
  full instance that mention only integers of S(a) (CNF(S), defined in `subset_sat.py`) are
  unsatisfiable. CNF(S) is a subset of the full CNF, so every 3-colouring of {1, …, N(a)} has
  a monochromatic solution, R3(a) ≤ N(a), and with Theorem 1.3, R3(a) = N(a). At a = 34,
  S has 4,853 integers (of 41,243) and CNF(S) 2,810,202 clauses; CaDiCaL 1.9.5 refutes it in
  6 s with a 3.6 MB LRAT proof. At a = 50, 14,035 integers and 13,952,261 clauses (`subset_upper.json`).
  The LRAT proofs of 2026-12-13 were checked by `check_lrat.py` and `lrat_check.c`, both written in this repo. On
  2026-12-22 the proofs of all 33 subset instances (a = 17 to 52) were made again with CaDiCaL 3.1.1: drat-trim's
  `lrat-check` accepted them (docs/review-d/unsat_regeneration_2026-12-22.md), and so did cake_lpr, a checker that is
  itself verified. They are stored (proofs/manifest.json), as are those of the full instances a = 17 to 24. `verify_subset.py` independently rebuilds each CNF(S),
  checks that every clause is a clause of the full instance (each solution multiplied out), and
  matches its SHA-256 and size to the record. The same S(a) also gives refutations, checked the
  same way, for every 17 ≤ a ≤ 32, a ≠ 22, agreeing with the drat-trim-checked full instances.
  As far as the sources in STATEMENT.md show, R3(a) for 31 ≤ a ≤ 50 is not published anywhere.
  a = 44 (like 22 and 33) is not a gap: it is a multiple of 11, outside the conjecture's
  hypotheses (gcd(a, 11) = 1), so it was never run, and S(a) would not even apply (the
  generators assume x = 11k, which needs gcd(a, 11) = 1).
- **Second LRAT checker (2026-12-13, later session):** `lrat_check.c` is a second checker,
  written in C independently of `check_lrat.py` (streams the proof, flat clause arena indexed
  by id, assignment array with a trail; checks hint order, unit-ness of every hint, strictly
  increasing ids, deletions of active clauses only, and RAT steps per the LRAT format, though
  CaDiCaL emitted no RAT step in any proof here). Every recorded proof for 17 ≤ a ≤ 49
  (a ≠ 22, 33, 44) was regenerated with the C generator `gen_subset.c` and the same solver
  path; each regenerated proof has the SHA-256 recorded in `subset_upper.json`, and both
  checkers accepted all of them (`lrat_second_check.json`). At a = 50 the default solver run
  needs more than the 3 GB address space this session allowed (std::bad_alloc); with
  CaDiCaL's `arena=0` option it fits (2.2 GB) and gives a different proof (SHA-256 in
  `lrat_second_check.json`), accepted by both checkers. For the later checks by
  drat-trim and cake_lpr see the point above.
- **a = 51, 52 (2026-12-13, later session), same method:** CNF(S(a)) written by
  `gen_subset.c` is UNSAT by CaDiCaL 1.9.5 (python-sat, option `arena=0`), and both checkers
  accept the LRAT proofs: a = 51, 14,835 integers, 15,169,297 clauses, 149 s, 19.2 MB proof,
  2.4 GB; a = 52, 15,664 integers, 16,467,065 clauses, 179 s, 19.9 MB proof, 2.6 GB
  (`subset_upper.json`, `lrat_second_check.json`). a = 53 (17,850,490 clauses) ran out of the
  3 GB address space (std::bad_alloc) and was not decided; 54 was not tried. a = 51, 52 are
  in `subset_upper.json`, so `verify_subset.py` covers them: the whole record took 3 min 22 s
  of CPU (5 min 41 s wall on the shared, loaded machine), under the 600 s limit but with
  less margin than before; adding a ≥ 53 here would need a faster rebuild or a separate
  record and verify script.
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
- `gen_subset.c` writes CNF(S(a)) with memory linear in N(a); its output has the SHA-256,
  clause count and size recorded in `subset_upper.json` (written by the Python generator) for
  all 31 recorded a, 17 ≤ a ≤ 50, and `test_c_generator_matches_python` compares the bytes
  with `subset_sat.write_cnf` at a = 17, 19 and (residue 3) 18. Commands (from the repo root,
  binaries built with `gcc -O2`):
  `uv run python problems/rado_three_colour_b11/subset_sat.py 34 --out DIR --gen ./gen_subset
  --checker2 ./lrat_check --second-record problems/rado_three_colour_b11/lrat_second_check.json
  --no-record` regenerates and double-checks a recorded a; for new a drop `--no-record` and add
  `--option arena=0` (CaDiCaL option, recorded in the `solver` field). Each run was under
  `ulimit -v 3000000` on one core. Memory (max RSS, default options): 0.6 GB at a = 34,
  1.1 GB at a = 41, 2.2 GB at a = 47, 2.6 GB at a = 49; a = 50 failed at 3 GB.
- `lrat_check.c` tests (`test_problem.py`): small good proofs (RUP, deletion, one RAT group,
  a RAT step on a fresh variable with a tautological resolvent) are accepted; fourteen bad
  ones (no conflict, last hint unit, no empty clause, deleted hint, repeated id,
  complementary literals, trailing text, unknown hint, hints out of order, wrong header
  count, missing / conflict-free / wrong / repeated RAT group) are rejected; a CaDiCaL
  pigeonhole proof is accepted and three corrupted copies rejected. On the a = 34 proof, 20
  corrupted copies (4 each: hint dropped, literal dropped, hint renumbered, an early step
  claiming the empty clause, one literal's sign flipped so the clause is not implied) were
  rejected by both checkers (script and log: `~/runs/rado-ext/corrupt.py`,
  `corrupt34.log` on the machine used; not committed).
- Checks of the checker on real proofs (2026-12-13): twelve corrupted copies of the a = 34
  proof (a hint dropped, a literal dropped, a hint renumbered, an early empty clause) were all
  rejected by `check_lrat.py`. A test (`test_solver_lrat_proof_is_checked`) does the same on a
  small pigeonhole proof from the same solver path.

## Review

None yet.

### Audit note by account D, 2027-01-01: why the formula says what the claim says

Account A's audit of 2027-01-01 found that no other model had read why the formula behind this folder's solver claims says the same as the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4B). Correctness only; novelty is not judged, and this is not a review of the statement or of the literature check. No file of the folder other than this one is changed. **Result: the formula is sound, and it is the recorded one.**

- *Read and derived by the reviewer* (`rebuild` in verify_subset.py). S(a) is 1 together with every x <= N(a) that is 1 modulo a or a multiple of 11. The families are as in rado_three_colour_ax_ay_bz: every member of S has some colour; for each solution of a x + 11 y = 11 z inside S and each colour, not all of its distinct members have it; and the unit clause "1 has colour 0". For a prime to 11 every solution has x = 11 k and z = y + a k, which is how the loop makes them, and each clause is tested against the equation as it is made. A colouring of [1, N(a)] without a monochromatic solution satisfies the first two families on S, and after a renaming of the colours also the unit clause.
- *By the helper, whose program the reviewer ran again:* a separate generator gives all 33 recorded hashes of subset_upper.json byte for byte (a = 17 to 52 without 22, 33, 44), and the full formula at a = 17 and 18; for eight small cases and all 3^n colourings the formula says the same as the definition; the three lower-bound colourings (a = 17, 18, 19) have no monochromatic solution.
- *Not written by the reviewer:* a formula of his own for this folder (the builder returns only a hash).
- *Points for the author.* (1) "Outcome" calls a = 34 to 52 computational evidence until an established checker checks the proofs; proofs/manifest.json now lists cake_lpr for all 33. Out of date. (2) "Outcome" states R3(a) = N(a) for 20 <= a <= 52 "with Theorem 1.3" of arXiv:2505.12085, while claims.toml claims exact values only for a = 17, 18, 19 and says that no lower bound for a >= 20 is claimed. The two should say the same.
- *Answer by account A, 2027-01-01, not reviewed:* both are done. The text now says what is shown here (the upper bounds, and the lower bounds for a = 17, 18, 19) and what is cited (the lower bound for a >= 20), as claims.toml does.
- *Not checked:* any proof of unsatisfiability; Theorem 1.3 of the source.

## Dead ends

- **Python CNF generation and the default solver run past a = 49 under 3 GB (2026-12-13,
  later session).** The CNF is no longer the problem (`gen_subset.c` needs a few MB); the
  solver is: CaDiCaL through python-sat holds about 190 bytes per clause (RSS), so a = 50
  (13.95 million clauses) hit std::bad_alloc at a 3 GB address-space limit with default
  options. `arena=0` brought a = 50 to 2.2 GB. Beyond that, a smaller S would be needed.
- **A smaller subset, multiples of 11 only up to 11(a² + a + 23) (2026-12-13, later
  session).** S'(a) = {1} ∪ {x ≡ 1 (mod a)} ∪ {11k : k ≤ a² + a + 23} (every x of a solution
  has this form) is also unsatisfiable at a = 17, 23, 34 (CaDiCaL 1.9.5, no proof kept), but
  saves little: 2,272,586 clauses at a = 34 against 2,810,202 for S(a), because the clauses
  inside the class 1 (mod a), about 1.5 a⁴, dominate, and the solver was slower (26 s
  against 8 s). Not pursued; the core at a = 34 also used 110 multiples of 11 above that
  bound (75 of them ≡ 1 (mod a)).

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
