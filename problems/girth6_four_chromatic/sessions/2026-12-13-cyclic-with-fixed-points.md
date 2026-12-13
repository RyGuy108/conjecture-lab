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

No witness. 15 million samples over four non-semiregular cyclic types at n = 63 (Z_7 with
7 fixed points, fixed-point caps 14 and 21; Z_3 with 3; Z_9 with 9; Z_5 with 3) and 5.5
million more semiregular samples with per-class caps (3 million on (Z_7, 9), 2.5 million on
(Z_3, 21)); 139,945 DSATUR-hard graphs in the fixed-point families and 14,223 in the
per-class runs, all 3-colourable by CaDiCaL. Counts in RESULT.md and
search_log.json. The fixed-point families give many more DSATUR-hard graphs per sample than
the semiregular ones but no 4-chromatic one. Hypothesis "fixed points help" not supported.

Reproduce a chunk: `gcc -O2 -o sampler problems/girth6_four_chromatic/sampler.c;
./sampler 7 8 5 500000 5001 20000 5 0 0 none 7 14 | python
problems/girth6_four_chromatic/sat_filter.py out.jsonl` (seeds 5001 upward cycle over
"7 8 5 5 none 7 14", "7 8 5 5 none 7 21", "3 20 5 5 none 3 9", "9 6 5 5 none 9 18",
"5 12 5 5 none 3 10", "7 9 6 5 perclass 0 0", "3 21 6 5 perclass 0 0").

## Next question

Is the (Z_7, 9) orbit space at n = 63 small enough for an exhaustive orbit-level SAT search
with lazy girth clauses and co-certificate learning to finish on one core?
