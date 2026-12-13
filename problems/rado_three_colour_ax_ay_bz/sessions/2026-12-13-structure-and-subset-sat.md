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

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
