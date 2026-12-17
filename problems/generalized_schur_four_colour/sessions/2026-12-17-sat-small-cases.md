# Session: sat-small-cases (2026-12-17)

Problem: [Four-colour off-diagonal generalized Schur numbers S(4; t0, t1, t2, t3)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** For which n do good 4-colourings of [1, n] exist for t = (3,3,3,6), (3,3,3,7), (3,3,4,4), (3,3,4,5), (3,4,4,4), and at which n does SAT refute them with a checked LRAT proof?
- **Hypotheses:** Definitions as in STATEMENT.md (least-n convention, repeats allowed). The encoding (one clause per solution multiset, at-least/at-most-one colour, value precedence inside groups of equal t) is equisatisfiable with the problem; the pipeline reproduces S(4;3,3,3,4) = 77 and S(4;3,3,3,5) = 107.
- **Why it matters:** The off-diagonal 4-colour table is empty beyond Ahmed-Schaal's two values; the general lower bound (83 for (3,3,3,6)) is far from the truth.
- **First experiment:** Reproduce 77 and 107 (SAT at 76 and 106, UNSAT with LRAT at 77 and 107), then ladder n upward for (3,3,3,6) from 125 in steps of 5 with a 15-minute cap per run.
- **Falsified if:** The pipeline disagrees with 77 or 107, or a recorded colouring fails verify.py.
- **Stop when:** A checked table for the five cases, or about 2 hours, or every refutation attempt times out (then lower bounds only).
- **Changed since earlier attempts:** First attempt.

## Outcome

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
