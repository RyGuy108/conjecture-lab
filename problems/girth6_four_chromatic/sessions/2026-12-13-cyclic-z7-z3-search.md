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

No witness. 38 million random maximal edge-orbit sets on (Z_7, 9) and (Z_3, 21) at n = 63
(degree caps 5, 6 and uniform 4..6, 20 million and 18 million samples; counts in RESULT.md
and search_log.json); 83,870 resisted DSATUR within 20,000 nodes and CaDiCaL 3-coloured
every one (colourings checked edge by edge). (Z_3, 21) is almost never hard (40 hard graphs
in 18 million), so it looks a poor family; (Z_7, 9) is hard far more often but no graph was
4-chromatic. Pipeline validated on the paper's positive control (Z_11, 6) at n = 66: 33 to
49 witnesses per 200,000 samples; three proved with LRAT, verify.py accepts them, one is
recorded in result.json as a method check (not a new bound).

Reproduce one chunk: `python problems/girth6_four_chromatic/search.py sample 7 9 6 1000000
1002 20000 6` (seeds 1001 to 1038 cycle over the configurations "7 9 5 5", "7 9 6 6",
"7 9 6 4", "3 21 5 5", "3 21 6 6", "3 21 6 4" as S R CAP MINCAP). The run used an earlier
build of sampler.c; the committed sampler.c gives byte-identical output for these
arguments (checked on 30,000 samples).

Also tried briefly and dropped (RESULT.md, Dead ends): a density walk and a hardness walk
on maximal sets, and delete-and-augment from 66-vertex witnesses.

## Next question

Do the exhaustive SAT-modulo-orbits searches (one variable per edge orbit, lazy short-cycle
clauses, co-certificate learning, as in the source paper) settle (Z_7, 9) at n = 63, where
the orbit count (279 orbits) looks small enough?
