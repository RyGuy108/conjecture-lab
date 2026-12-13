# Session: structure-and-subset-sat (2026-12-13)

Problem: [Three-colour Rado numbers of ax + ay = bz at a = 15, b = 26, 28, 29](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** for a = 15 and b ∈ {26, 28, 29}: (1) is there an explicit 3-colouring of
  {1, …, a³b − 1} with no monochromatic solution of ax + ay = bz, and (2) is there a subset S
  of {1, …, a³b} whose restricted instance (all solutions with x, y, z ∈ S) is unsatisfiable,
  with an LRAT proof that an independent checker accepts?
- **Hypotheses:** a, b coprime, a odd, a < b ≤ 2a − 1; colourings of all of {1, …, n};
  x, y, z not necessarily distinct (x = y allowed, z may equal x or y when the equation allows).
- **Why it matters:** (1) and (2) together give R3(15, b) = 15³b, three values missing from
  Table 2 of arXiv:2505.12085; (2) alone is the upper bound.
- **First experiment:** at small known pairs (a, b) = (5, 7), (5, 9), (7, 9), (7, 13) build the
  full instance at n = a³b, confirm UNSAT there and SAT at a³b − 1 (Table 2's values), read the
  structure of a satisfying colouring (by a-adic valuation and size), and extract the integers
  used by an unsatisfiable core.
- **Falsified if:** no rule fits the small satisfying colourings, or the cores have no
  structure that a subset of size well below a³b can capture (as with the a²-sized cores in
  `rado_three_colour_b11` before the residue class was found).
- **Stop when:** a structured subset refutes a = 15, b = 26, 28, 29 with checked LRAT proofs,
  or about 75 minutes pass without a subset that works on a = 11, 13.
- **Changed since earlier attempts:** first attempt on this equation; the method is the
  restricted-subset SAT of `rado_three_colour_b11` (subset_sat.py on branch fm/b-rado-a34).

## Outcome

- **Small cases reproduce the conjecture on the full instance:** SAT at a³b − 1 and UNSAT at
  a³b for (a, b) = (5, 7), (5, 9), (7, 9), (7, 13) (CaDiCaL 1.9.5, full CNF, at most 7 s).
- **Lower bound, explicit rule:** a satisfying colouring at (5, 7) had every multiple of a
  that is not a multiple of a² in one colour and the rest of the integers prime to a coloured
  by a period-ab pattern. That led to the rule in `search.py` (colour 2 on v_a = 1; colour by
  whether 2(i mod ab) < ab on v_a = 0; a SAT-found 2-colouring d of {1, …, ab − 1} on
  i/a² for v_a ≥ 2). It has no monochromatic solution on {1, …, a³b − 1} for (15, 26),
  (15, 28), (15, 29), and for every small pair tested ((3, 4) … (9, 17), (13, 25), (15, 16)).
  `uv run python problems/rado_three_colour_ax_ay_bz/search.py lower 15 26 15 28 15 29`;
  re-checked by verify.py with a different method (pair counts by squaring a big integer).
- **Upper bound, subset:** iterated assumption cores at (5, 7) and (7, 9) used mostly
  multiples of b and of a. S = {a | i or b | i} refuted every known pair tried up to (11, 21),
  but would give about 2·10⁷ clauses at a = 15. Thinning the multiples of a to i/a ≡ ±r (mod b)
  worked for every r at (7, 9) and (9, 13); keeping only i/a ≡ 1 (mod b) (plus all multiples of
  a² and of b) still worked at (7, 9), (9, 13), (11, 12), (11, 21), (13, 14), (13, 25).
  Restricting the multiples of b by residue instead failed (SAT) at (7, 9) and (9, 13).
- **The three targets:** with S(a, b) = {a² | i or b | i or (a | i and i/a ≡ 1 mod b)},
  CNF(S) is unsatisfiable at (15, 26), (15, 28), (15, 29): about 4,000 integers and 2.3 million
  clauses each, 17 to 42 s, LRAT proofs of 6 to 22 MB accepted by this folder's
  `check_lrat.py`. `uv run python problems/rado_three_colour_ax_ay_bz/search.py upper 15 26 15 28 15 29 --out DIR`.
  With the lower bounds: R3(15, b) = 15³b for b = 26, 28, 29, as Conjecture 1.2 predicts,
  with the upper bounds as computational evidence (only our own LRAT checker was run; drat-trim
  is not installed on this machine).

## Next question

Does the same subset S(a, b) refute every admissible pair at a = 17 (b = 18, …, 33,
n up to 162,129), and does it reproduce the known values of Table 2 at a = 13 and a = 15?
