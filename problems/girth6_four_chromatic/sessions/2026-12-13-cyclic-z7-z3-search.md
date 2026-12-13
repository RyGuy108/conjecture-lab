# Session: cyclic-z7-z3-search (2026-12-13)

Problem: [Smallest 4-chromatic graph of girth 6](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does some graph on 63 vertices with a semiregular cyclic automorphism of type (Z_7, 9 orbits) or (Z_3, 21 orbits), girth >= 6, have chromatic number >= 4? Found by randomized greedy sampling of maximal edge-orbit sets (girth >= 6, per-vertex degree cap), screened by exact 3-colouring backtracking, with any survivor decided by CaDiCaL and, if unsatisfiable, an LRAT certificate checked by our own checker.
- **Hypotheses:** Graphs are finite and simple; girth >= 6 means no cycle of length 3, 4 or 5; 4-chromatic means no proper 3-colouring. The group acts as v = (i, x) -> (i, x + 1 mod s) with r orbits of size s (r*s = 63). Only these two types are sampled; the sample is random, not exhaustive.
- **Why it matters:** A witness would give n_6(4) <= 63, improving the upper bound 64 (Rampone, arXiv:2608.23652), who left exactly these two types unattempted. A null result is only 'no example found among N samples' and rules out nothing.
- **First experiment:** Compile sampler.c; on (Z_7, 9) with degree cap 5, sample 10^5 maximal graphs, record edge-count distribution, 3-colouring backtrack node counts, and how many resist a node limit.
- **Falsified if:** All sampled graphs are 3-coloured quickly by backtracking (no hard instances at all), suggesting random maximal sets from these types are far from 4-chromatic; or the paper's controls cannot be reproduced by this sampler.
- **Stop when:** A witness with checked certificate, or about 90 minutes of single-core sampling across both types and a few degree caps.
- **Changed since earlier attempts:** First attempt in this repo. The source paper sampled other factorizations (25 million candidates for 54 <= n <= 63) but not these two types.

## Outcome

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
