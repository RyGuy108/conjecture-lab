# Session: c4-j4-structured (2026-12-13)

Problem: [Small Folkman numbers for arrowing K2 and K3](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** is there a C4-free graph on at most 62 vertices with G →v (3,3) (giving Fv(3,3;C4) ≤ 62, below the 63 of arXiv:2605.16542), or a J4-free graph on at most 44 vertices with G →v (3,3), among structured families: circulant and polycirculant (Z_m acting on b blocks, n = b·m) triple systems, and one-vertex-deleted-plus-repair modifications of the paper's 63-vertex graph G8?
- **Hypotheses:** definitions as in arXiv:2605.16542: H-free means no subgraph (not necessarily induced) isomorphic to H; G →v (3,3) means every 2-colouring of V(G) has a monochromatic triangle. Reduction used by the search (not by verify.py): only triangles matter, so G may be replaced by the 3-uniform hypergraph of its triangles; G is C4-free iff every pair of vertices has at most one common neighbour, which forces each edge into at most one triangle.
- **Why it matters:** a witness on n ≤ 62 vertices is a new upper bound for Fv(3,3;C4) (and, via Observation 11/12 of the paper, Fe(3,3;W5) ≤ n+1); a witness on n ≤ 44 tightens Fv(3,3;J4). A recorded negative search narrows where a smaller witness can be.
- **First experiment:** rebuild G8 (F_8^2 minus 0, adjacent iff det = 1), confirm C4-free and G8 →v (3,3) with a SAT solver and with the independent exhaustive check; then all circulant triple systems on Z_n with girth ≥ 5 (one full orbit {0,a,b}, plus the short orbit {0,n/3,2n/3} when 3 | n), n = 48..62.
- **Falsified if:** every structured C4-free candidate on ≤ 62 vertices (and J4-free on ≤ 44) has a 2-colouring with no monochromatic triangle.
- **Stop when:** a witness is found and verified, or about 90 minutes of search have run without one.
- **Changed since earlier attempts:** first attempt in this repo. The paper already checked every vertex-transitive graph up to order 47 for J4 (which covers C4-free ones) and polycirculants with at most 4 equal blocks and α < 11; this session goes to orders 48 to 62 for C4, to unequal block structures, and to repairs of G8.

## Outcome

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
