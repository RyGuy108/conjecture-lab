# Session 2026-12-18: annealing from the Paley(17) blow-up

- **Question:** can local search beat the 2009 lower bound 87 for R(C4, C4, K4, K4)?
- **Hypotheses:** the 85-vertex blow-up plus one vertex is not locally maximal; annealing
  over all edge colours can absorb more vertices.
- **Why it matters:** a wide, old gap in the standard survey.
- **First experiment:** grow the blow-up one vertex at a time with gsa.c.
- **What would falsify it:** no colouring of K_87 after an hour of search.
- **When to stop:** one failed hour at the next n.

## Outcome

Grew 85 -> 88 in minutes, then a fresh 88 -> 89 (R >= 90). n = 90 reached 2 violations after
about 13 CPU minutes. Next question: many independent chains for n = 90, and a cleaner
structural description of the repair.
