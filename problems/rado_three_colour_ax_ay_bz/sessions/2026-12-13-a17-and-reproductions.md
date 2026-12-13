# Session: a17-and-reproductions (2026-12-13)

Problem: [Three-colour Rado numbers of ax + ay = bz at a = 15, b = 26, 28, 29](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** (1) does S(a, b) = {a² | i or b | i or (a | i and i/a ≡ 1 mod b)} give an
  unsatisfiable restricted instance at n = a³b, with a checked LRAT proof, for the known
  pairs of Table 2 with a = 13 and a = 15 (b ≤ 25), and (2) for every admissible pair with
  a = 17 (b = 18, …, 33), and does the lower-bound rule give colourings of {1, …, 17³b − 1}?
- **Hypotheses:** as in Conjecture 1.2: a odd, gcd(a, b) = 1, a < b ≤ 2a − 1; colourings of all
  of {1, …, n}; x, y, z not necessarily distinct.
- **Why it matters:** (1) checks the method against published values (reproduction); (2)
  would extend the evidence for Conjecture 1.2 to a = 17, where nothing is computed in any
  source found. It does not change this problem's claim, which is about a = 15.
- **First experiment:** `search.py upper` on (13, 14), (13, 25), (15, 16), …, (15, 23), then on
  (17, 18), …, (17, 33); `search.py lower` on the same pairs.
- **Falsified if:** CNF(S) is satisfiable at some pair (the subset is too thin there, which says
  nothing about R3 itself), or a lower-bound colouring has a monochromatic solution.
- **Stop when:** all pairs are done, or about 60 minutes pass.
- **Changed since earlier attempts:** session 1 ran S(a, b) only at a ≤ 13 (without proofs) and
  at the three a = 15 targets.

## Outcome

- **Every pair worked.** S(a, b) refuted all 33 pairs run, each with an LRAT proof accepted
  by `check_lrat.py` (`subset_upper_more.json`):
  - a = 13, b = 14, …, 25 (0.9 to 1.1 million clauses, 5 to 57 s);
  - a = 15, b = 16, 17, 19, 22, 23 (1.8 to 2.3 million clauses, 18 to 80 s);
  - a = 17, b = 18, …, 33 (3.3 to 4.3 million clauses, 29 to 171 s, proofs up to 188 MB).
  The lower-bound rule gave a valid colouring of {1, …, a³b − 1} for each of these pairs
  (`lower_bounds.json`, re-checked by verify.py). So R3(a, b) = a³b for all of them, with the
  upper bounds as computational evidence: a reproduction of Table 2 at a = 13 and a = 15
  (b ≤ 25), and values not found in any source at a = 17.
- Commands: `search.py lower` and `search.py upper ... --record` on the pairs above (one core,
  about 35 minutes in all, under 2 GB); `verify.py subset_upper_more.json` re-derives the CNFs.

## Next question

Why does S(a, b) work? Its three parts are the multiples of a² (a copy of the instance on
{1, …, ab}), the multiples of b (a copy of the instance on {1, …, a³}) and one class
a(1 + bj); the first two alone were 3-colourable at (7, 9) (session 1). A hand proof of
unsatisfiability for general odd a along these lines would prove the upper bound of
Conjecture 1.2. Short of that: a = 19 (n up to 253,783) and an independent LRAT checker
(drat-trim or cake_lpr) to turn the upper bounds into checked proofs.
