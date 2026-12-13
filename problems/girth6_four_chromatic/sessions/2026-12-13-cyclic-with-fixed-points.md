# Session: cyclic-with-fixed-points (2026-12-13)

Problem: [Smallest 4-chromatic graph of girth 6](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does some girth->=6 graph on 63 vertices with a cyclic automorphism that has fixed points (not semiregular) have no proper 3-colouring? Types sampled: Z_7 with 8 orbits of 7 and 7 fixed points; Z_3 with 20 orbits of 3 and 3 fixed points; Z_9 with 6 orbits of 9 and 9 fixed points; Z_5 with 12 orbits of 5 and 3 fixed points. Also more volume on the semiregular (Z_7, 9) and (Z_3, 21) with per-class degree caps.
- **Hypotheses:** As in the first session. A fixed point p joined to one vertex of an orbit is joined to the whole orbit; its degree cap is separate (fcap). Random sampling only, not exhaustive.
- **Why it matters:** A witness gives n_6(4) <= 63. The source paper only searched semiregular actions, so these families are outside what it covered. A null result rules out nothing.
- **First experiment:** sampler 7 8 5 SAMPLES SEED 20000 5 0 0 none 7 FCAP for fcap in {7, 14}, piped through sat_filter.py; then the other three types.
- **Falsified if:** No resisting instance is ever unsatisfiable, and the hard-instance rate is no higher than in the semiregular families.
- **Stop when:** A witness with checked certificate, or about 30 minutes of single-core sampling.
- **Changed since earlier attempts:** New family (non-semiregular actions). Two other changes to the first session's route were tried briefly and dropped (see Outcome): a density-increasing walk on maximal sets and a walk that keeps colouring-hard states; both found no witness on the (Z_11, 6) positive control where plain sampling finds dozens.

## Outcome

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
