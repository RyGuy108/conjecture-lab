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
- **Upper bound R3(15, b) ≤ 15³b, as computational evidence.** The restriction of the
  instance on {1, …, 15³b} to S(a, b) = {i : a² | i, or b | i, or a | i and i/a ≡ 1 (mod b)}
  (about 4,000 integers, 2.3 million clauses) is unsatisfiable: CaDiCaL 1.9.5 (python-sat
  1.9.dev25) refuted each in 17 to 42 s with an LRAT proof, and this folder's `check_lrat.py`
  accepted each proof (`subset_upper.json`). No established checker (drat-trim, cake_lpr) is
  installed on this machine, so the upper bounds are computational evidence, not proof.

Together these give R3(15, 26) = 87,750, R3(15, 28) = 94,500 and R3(15, 29) = 97,875, the
values Conjecture 1.2 predicts. As far as the Literature check shows, these three values are
new (not in Table 2, which stops at b = 25, nor in any other source found); the upper bound
rests on our own LRAT checker.

Further evidence, outside the claim (session `2026-12-13-a17-and-reproductions`):

- **Reproduction of Table 2 at a = 13 and a = 15.** For every admissible pair with a = 13
  (b = 14, …, 25) and a = 15, b ≤ 25 (b = 16, 17, 19, 22, 23), the same subset refutes the
  instance at a³b (checked LRAT proofs) and the same rule gives a colouring of
  {1, …, a³b − 1}, so R3(a, b) = a³b there, consistent with Conjecture 1.2, which
  arXiv:2505.12085 states from those values (we did not read the table cell by cell).
- **a = 17, all sixteen admissible pairs (b = 18, …, 33).** Lower bound R3(17, b) ≥ 17³b by
  the rule (re-checked by verify.py), and CNF(S) at n = 17³b unsatisfiable for every b
  (3.3 to 4.3 million clauses, 29 to 171 s, LRAT proofs of 15 to 188 MB accepted by
  `check_lrat.py`). So R3(17, b) = 17³b for 18 ≤ b ≤ 33, with the upper bounds as
  computational evidence in the same sense as above. These values are not in any source we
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

## Dead ends

- **Subset of multiples of a or b (2026-12-13).** S = {a | i or b | i} refutes every known
  pair tried ((5, 7) … (11, 21)) but gives about 2·10⁷ clauses at a = 15, beyond 2 GB. Not
  needed once the thinner S(a, b) worked.
- **Multiples of b thinned by residue (2026-12-13).** Keeping only multiples of b with
  (i/b) mod a in {0, ±q} (with all multiples of a², and a | i with i/a ≡ ±1 mod b) left CNF(S)
  satisfiable at (7, 9) and (9, 13) for every q tried, and so did keeping only multiples of a²
  and of b.
- **Full instance at a = 15:** about 10⁸ solutions; not attempted.
