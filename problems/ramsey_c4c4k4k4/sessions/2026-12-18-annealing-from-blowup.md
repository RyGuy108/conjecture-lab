# Session: annealing-from-blowup (2026-12-18)

Problem: [Multicolour Ramsey number R(C4, C4, K4, K4), lower bound](../STATEMENT.md). One bounded
session, about 30 to 60 minutes. Keep the last quarter for checking results and writing the
outcome and next question below.

## Contract

- **Question:** Can local search beat the 2009 lower bound 87 for R(C4, C4, K4, K4)?
- **Hypotheses:** The 85-vertex Paley(17) blow-up plus one vertex is not locally maximal;
  annealing over all edge colours can absorb more vertices.
- **Why it matters:** A wide, old gap (87 to 177) in the standard survey.
- **First experiment:** Grow the blow-up one vertex at a time with gsa.c.
- **Falsified if:** No colouring of K_87 after an hour of search.
- **Stop when:** One failed hour at the next n.
- **Changed since earlier attempts:** First attempt in this repo.

## Outcome

Grew 85 -> 88 in minutes, then a fresh 88 -> 89, so R >= 90, checked by verify.py. n = 90
reached 2 violations after about 13 CPU minutes.

## Next question

Do many independent chains reach n = 90, and is there a cleaner structural description of the
repair of the blow-up?
