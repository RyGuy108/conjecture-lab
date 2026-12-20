# Session: tabu-search (2026-12-20)

Problem: [Turán numbers ex(n, C6) for n = 38..41: beat the known lower bounds](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does a tabu search at a fixed edge count (edge-swap moves, exact 6-cycle
  counts) find a C6-free graph with 99 / 102 / 106 / 109 edges on 38 / 39 / 40 / 41 vertices,
  started from scratch or from graphs matching the known bounds?
- **Hypotheses:** simple graphs; C6 as a subgraph (not induced); targets are the Afzaly-McKay
  lower bounds plus one (table re-read 2026-12-20, unchanged: 98, 101, 105, 108).
- **Why it matters:** a hit is a new lower bound; a miss with this different move set adds to
  the evidence that the listed bounds are the true values.
- **First experiment:** check c6_tabu.c reaches the exact values ex(20) = 48, ex(30) = 76,
  ex(37) = 95 from random starts in 2 minutes each; then run n = 38 from scratch.
- **Falsified if:** the controls are not reached (search too weak), or a reported graph fails
  verify.py.
- **Stop when:** a hit, or about 2.5 hours of wall time on one core.
- **Changed since earlier attempts:** the 2026-12-18 session used annealing on E - 1.5 C and
  vertex re-insertion; this one keeps E fixed and minimizes the 6-cycle count by tabu search
  over edge swaps (delete an edge in a 6-cycle, add the non-edge closing fewest 6-cycles in
  G - e), which can cross C6-containing plateaus that annealing on E avoids.

## Outcome

No hit. Controls passed (ex(20) = 48 reached from random starts). At the targets, 10 minutes
each on one core: n = 38/E = 99, n = 39/E = 102, n = 40/E = 106 stalled at 2 six-cycles, n = 41/E = 109 at 4.
Commands: `gcc -O2 -o c6_tabu c6_tabu.c`, then `./c6_tabu 39 102 1 600 start39.txt 10 1000`
(and likewise for 38, 40, 41). Recorded in RESULT.md under Dead ends.

## Next question

Does an exact SAT neighbourhood search (free all pairs at 3 or 4 vertices, lazy 6-cycle cuts)
from the 2-six-cycle graphs close the gap at n = 39 or 40?
