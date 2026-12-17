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

Pipeline reproduced Ahmed-Schaal: good colourings of [1,76] and [1,106], UNSAT at 77 and 107
with LRAT proofs accepted by lrat_check.c. New (values rest on SAT + this repo's LRAT checker,
so computational evidence; lower bounds are checked colourings): S(4;3,3,3,6) = 137,
S(4;3,3,3,7) = 175, S(4;3,3,4,4) = 101, S(4;3,4,4,4) = 135; S(4;3,3,4,5) >= 143 (no
checked upper bound). Commands and times in RESULT.md. Two things changed mid-session: unit clauses
broke the LRAT clause ids (fixed, tested), and the palindromic restriction (--pal) plus an
auxiliary k-fold-sum encoding (--aux) were added to find long colourings fast; --pal misses
colourings ((3,4,4,4) at 131..134), so pal-only bounds may be below the truth.

## Next question

Is S(4;3,3,4,5) = 143 (refute n = 143 with --aux 5 and LRAT; see RESULT.md for the runs that
did not finish)? Does (3,3,3,u) keep growing like 45, 77, 107, 137, 175 (steps 32, 30, 30,
38), and is there a 4-colour analogue of the Song-Mao formula for t_0 >= 4?
