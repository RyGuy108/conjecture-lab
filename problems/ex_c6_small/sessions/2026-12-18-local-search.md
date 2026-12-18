# Session: local-search (2026-12-18)

Problem: [Turán numbers ex(n, C6) for n = 38..41: beat the known lower bounds](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Written after the first exploratory runs (about 25 minutes of plain annealing) and before the
long runs recorded below.

- **Question:** Is there a C6-free graph with 99 / 102 / 106 / 109 edges on 38 / 39 / 40 / 41
  vertices among the graphs reached by (i) annealing with one-vertex extension and (ii)
  iterated optimal vertex re-insertion, started from scratch and from graphs matching the
  known bounds?
- **Hypotheses:** simple graphs; C6 as a subgraph (not induced); the target numbers are the
  Afzaly-McKay lower bounds plus one.
- **Why it matters:** a hit is a new lower bound; misses, with ranges and run times, record
  that these local searches only reach the known values.
- **First experiment:** check the programs reach the exact values ex(n, C6) for n <= 37
  (89 at 35, 95 at 37) from scratch; then reproduce 98, 101, 105, 108.
- **Falsified if:** the programs fail to reach the known exact values at n <= 37 (search too
  weak to say anything), or a graph they report fails verify.py.
- **Stop when:** a hit, or about two hours of wall time on 4 cores.
- **Changed since earlier attempts:** an earlier scout run (plain local search, not recorded in
  the lab) matched three of the four bounds; this session adds the exact one-vertex extension
  step and the vertex re-insertion search.

## Outcome

- The searches reach the known exact values for n <= 37 (controls pass).
- Reproduced the four best known lower bounds: C6-free graphs with 98, 101, 105, 108 edges on
  38..41 vertices (result.json, verify.py exit 0), plus 95 at n = 37.
- No graph with 99 / 102 / 106 / 109 edges found in about 5 CPU-hours (annealing with one-vertex
  extension, vertex re-insertion from the recorded graphs, cyclic-symmetric annealing with
  m = 2..20). Details and ranges in RESULT.md under Dead ends.

## Next question

Can an exact two-vertex extension of the extremal 38- and 39-vertex graphs, or a SAT search
over graphs built from K4 and K5 blocks, reach 102 edges on 39 vertices or 106 on 40?
