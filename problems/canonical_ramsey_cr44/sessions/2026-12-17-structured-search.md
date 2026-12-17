# Session: structured-search (2026-12-17)

Problem: [Unordered canonical Ramsey number CR(4,4): lower bound](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an edge-colouring of K_n with n >= 37 with no orderable K_4 and no rainbow K_4 inside one of these families: (a) one-vertex extensions of the 36-vertex blow-up of the 1-factorization of K_6; (b) weighted blow-ups (an outer colouring on m vertices whose vertices are replaced by parts of size 1 to 6, each part of size >= 3 carrying a CR(3,4) witness and cross edges coloured by the outer colour); (c) Cayley colourings of groups of order 37 to 45, the colour of xy depending only on the class {x^-1 y, y^-1 x}?
- **Hypotheses:** Colourings use any number of colours. Orderable and rainbow K_4 exactly as in STATEMENT.md. Every family is a restriction, so "unsatisfiable" in a family rules out only that family.
- **Why it matters:** One verified colouring of K_37 shows CR(4,4) >= 38, new against Table 4 of arXiv:2511.04364 and the blow-up corollary CR(4,4) >= 37.
- **First experiment:** Build and check the 36-vertex blow-up with the C checker; then a colour-blind SAT model (variables "edges e, f get the same colour", with transitivity) for family (c) on Z_37, then (b) with five or fewer heavy parts, then (a).
- **Falsified if:** Each family is unsatisfiable (SAT solver says UNSAT, recorded as computational evidence, not proof) or the solver times out at the chosen size.
- **Stop when:** A verified colouring on 37 or more vertices, or about 90 minutes.
- **Changed since earlier attempts:** First session on this problem. The scout's unstructured annealing at n = 37 stalled at about 156 bad 4-sets; this session uses structured families and SAT instead.

## Outcome

The 36-vertex blow-up GK_6[GK_6] verifies (C checker and verify.py: 0 bad 4-sets), giving
CR(4,4) >= 37 as a corollary of the known blow-up; recorded in result.json
(`uv run python problems/canonical_ramsey_cr44/search.py`, then `verify.py`). No colouring of K_37
was found. Family (a): GK_6[GK_6] has no one-vertex extension, and removing k <= 6 vertices
(one representative per pattern) never allows k + 1 new ones (`search.py extend`). Family (b),
widened during the session to a colour-blind module model in which colours may repeat anywhere:
UNSAT for every n = 37 partition tried (`search.py modules`). Family (c): Cayley colourings of Z_37
UNSAT (and of Z_n for n = 24..37 tested). Added mid-session, as a widening of (c): colourings
preserved up to colour permutation by a group (`group_sat.py`), UNSAT at n = 37 for cyclic groups
of cycle types 37, 36+1, 18+18+1, 24+12+1 and for five groups on the 6 x 6 grid plus a fixed vertex.
Every 30- and 36-vertex witness the solvers produced had the class profile of GK_6[GK_6] (or of it
minus a transversal). All UNSAT answers are uncertified; details and run times in RESULT.md.

## Next question

Is GK_6[GK_6] the unique colouring of K_36 with no orderable and no rainbow K_4 (which would
suggest CR(4,4) = 37), for example by an exhaustive vertex-by-vertex enumeration up to isomorphism
as in Section 3.4 of arXiv:2511.04364, or by a flag-algebra upper bound below 45?
