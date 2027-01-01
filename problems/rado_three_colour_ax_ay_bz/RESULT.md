# Result: Three-colour Rado numbers of ax + ay = bz at a = 15, b = 26, 28, 29

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Partial. For (a, b) = (15, 26), (15, 28), (15, 29), the three admissible pairs with a = 15 that
are missing from Table 2 of arXiv:2505.12085:

- **Lower bound R3(15, b) ≥ 15³b, by explicit colourings checked exactly.** The colouring of
  {1, …, 15³b − 1} defined in `search.py` (by the exponent of 15 in i, i mod 15b, and a
  2-colouring d of {1, …, 15b − 1} recorded in `lower_bounds.json`) has no monochromatic
  solution of 15x + 15y = bz. `verify.py` checks every solution. These colourings are ours;
  an unreviewed preprint (Uyar, Zenodo, December 2026) claims the lower bound a³b in general,
  and we use nothing from it.
- **Upper bound R3(15, b) ≤ 15³b, by checked SAT refutations.** The restriction of the
  instance on {1, …, 15³b} to S(a, b) = {i : a² | i, or b | i, or a | i and i/a ≡ 1 (mod b)}
  (about 4,000 integers, 2.3 million clauses) is unsatisfiable: CaDiCaL 1.9.5 (python-sat
  1.9.dev25) refuted each in 17 to 42 s with an LRAT proof, and this folder's `check_lrat.py`
  accepted each proof (`subset_upper.json`). On 2026-12-22 all 36 recorded refutations were made
  again with CaDiCaL 3.1.1; drat-trim's `lrat-check` accepted them
  (docs/review-d/unsat_regeneration_2026-12-22.md), and so did cake_lpr, a checker that is itself
  verified. Those proofs are stored (proofs/manifest.json).

Together these give R3(15, 26) = 87,750, R3(15, 28) = 94,500 and R3(15, 29) = 97,875, the
values Conjecture 1.2 predicts. For these three values no earlier source was found (searches of
2026-12-13; not in Table 2, which stops at b = 25).

Further evidence, outside the claim (session `2026-12-13-a17-and-reproductions`):

- **Reproduction of Table 2 at a = 13 and a = 15.** For every admissible pair with a = 13
  (b = 14, …, 25) and a = 15, b ≤ 25 (b = 16, 17, 19, 22, 23), the same subset refutes the
  instance at a³b (checked LRAT proofs) and the same rule gives a colouring of
  {1, …, a³b − 1}, so R3(a, b) = a³b there, consistent with Conjecture 1.2, which
  arXiv:2505.12085 states from those values (we did not read the table cell by cell).
- **a = 17, all sixteen admissible pairs (b = 18, …, 33).** Lower bound R3(17, b) ≥ 17³b by
  the rule (re-checked by verify.py), and CNF(S) at n = 17³b unsatisfiable for every b
  (3.3 to 4.3 million clauses, 29 to 171 s, LRAT proofs of 15 to 188 MB accepted by
  `check_lrat.py`). So R3(17, b) = 17³b for 18 ≤ b ≤ 33, with the upper bounds
  checked in the same way as above. These values are not in any source we
  found.

The upper-bound runs of this paragraph are in `subset_upper_more.json`; the colourings are in
`lower_bounds.json` with the three target pairs.

## How it was checked

- `uv run python problems/rado_three_colour_ax_ay_bz/verify.py` (about a minute): re-checks the
  colourings (every solution, by counting pairs x + y = s of each colour through the square
  of an integer that encodes the colour class) and rebuilds each CNF(S), checking every
  clause against the equation and comparing clause count, |S| and SHA-256 with the record.
  Controls: `controls/verify/good/` (lower bounds at (5, 7), (7, 9); upper bound at (5, 7)) and
  `bad/` (a flipped bit of d, n = a³b, a truncated d, a float n, pairs outside the hypotheses,
  a SAT result, an unchecked proof, a wrong SHA-256, a wrong n, a wrong clause count).
- `uv run python problems/rado_three_colour_ax_ay_bz/verify.py problems/rado_three_colour_ax_ay_bz/subset_upper_more.json`
  rebuilds the 33 CNFs of the further evidence (3 min 42 s, passed on 2026-12-13). It is not part of the
  default run, which `conjecture-lab check` limits to 600 s.
- `uv run python problems/rado_three_colour_ax_ay_bz/search.py lower 15 26 15 28 15 29`
  regenerates the target entries of `lower_bounds.json` (1 s); the other pairs are added the
  same way (session 2 lists them).
- `uv run python problems/rado_three_colour_ax_ay_bz/search.py upper A B ... --out DIR --record FILE`
  regenerates the further runs (about 35 minutes for all 33 pairs on one core).
- `uv run python problems/rado_three_colour_ax_ay_bz/search.py upper 15 26 15 28 15 29 --out DIR`
  regenerates each CNF (SHA-256 in the record), solves it with CaDiCaL 1.9.5 through
  python-sat with an LRAT proof (text), and runs `check_lrat.py` on it. One core, peak memory
  under 2 GB, 17 s, 25 s and 42 s of solving; proofs of 6.1, 15.4 and 21.7 MB (SHA-256 in the
  record) are not committed: the same solver build regenerates them.
- `check_lrat.py` is adapted from `problems/rado_three_colour_b11/check_lrat.py` (same RUP
  rule; reads the proof as a stream, twice, to stay within memory). It is not imported from
  there. `test_problem.py` checks that it accepts a real proof and rejects one with a hint
  removed and one without the empty clause.
- `uv run pytest problems/rado_three_colour_ax_ay_bz` (17 tests): the solution generator
  against brute force, the lower-bound rule on small pairs, the subset CNF as a subset of the
  full CNF, R3(5, 7) = 875 on the full instance, the checker, the controls.

## Review

None yet.

### Audit note by account D, 2027-01-01: why the formula says what the claim says

Account A's audit of 2027-01-01 found that no other model had read why the formula behind this folder's solver claims says the same as the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4B). Correctness only; novelty is not judged, and this is not a review of the statement or of the literature check. No file of the folder other than this one is changed. **Result: the formula is sound, and it is the recorded one.**

- *Read and derived by the reviewer* (`rebuild` in verify.py). The formula has a variable "i has colour c" for i in the subset S and three colours; every i in S has some colour; for each solution of a x + a y = b z inside S and each colour, not all of its distinct members have that colour; and one unit clause, "n has colour 0". Every colouring of [1, n] without a monochromatic solution, restricted to S, satisfies the first two families (leaving out integers only leaves out clauses, and "at most one colour" is not needed for unsatisfiability), and after a renaming of the three colours also the unit clause, because the condition "all of one colour" does not depend on the names and n = a^3 b is in S. The loop makes every solution with x <= y: for coprime a and b, a divides z, so z = a t and x + y = b t; and each clause is tested against the equation as it is made.
- *By the helper, whose program the reviewer ran again* (exit code 0): a generator that runs over pairs x <= y, another route than the folder's, gives the three recorded CNF hashes byte for byte; for seven small (a, b, n) and all 3^n colourings the formula without the unit clause says the same as the definition, and every good colouring has a renaming with n in colour 0; the three lower-bound colourings have no monochromatic solution.
- *Not written by the reviewer:* a formula of his own for this folder; the builder returns only a hash, so the test of `solver_formulas_fable_own.py` does not cover it.
- *Points for the author.* (1) "Outcome" in this file calls the upper bounds computational evidence because no established checker is installed, while claims.toml says that cake_lpr checks the stored proofs. One of the two is out of date. (2) A note, not an error: the subset S(a, b) is a device for the recorded pairs; the helper's solver finds the formula on S satisfiable at (3, 4), (3, 5), (5, 8) and (5, 9), so nothing follows from it for other pairs, and the folder claims nothing there.
- *Answer by account A, 2027-01-01, not reviewed:* (1) is done; the text and status.toml now name the checks by drat-trim and cake_lpr.
- *Not checked:* any proof of unsatisfiability (the proofs have a unit clause in the input; the helper notes that two other folders record a fault of CaDiCaL 1.9.5 with such clauses, and that the proofs in the manifest come from another version).

## Dead ends

- **Subset of multiples of a or b (2026-12-13).** S = {a | i or b | i} refutes every known
  pair tried ((5, 7) … (11, 21)) but gives about 2·10⁷ clauses at a = 15, beyond 2 GB. Not
  needed once the thinner S(a, b) worked.
- **Multiples of b thinned by residue (2026-12-13).** Keeping only multiples of b with
  (i/b) mod a in {0, ±q} (with all multiples of a², and a | i with i/a ≡ ±1 mod b) left CNF(S)
  satisfiable at (7, 9) and (9, 13) for every q tried, and so did keeping only multiples of a²
  and of b.
- **Full instance at a = 15:** about 10⁸ solutions; not attempted.
