# Result: Smallest claw-free subcubic graphs with no (1,1,3,3,4)-packing colouring

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

By a written proof without outside review (PROOF.md), with its finite parts recomputed in CI: every connected claw-free subcubic
graph on at most 36 vertices without a (1,1,3,3,4)-packing colouring is T(K_4), on 12 vertices, or one of four graphs on 36 vertices. So the least order asked for in Section 6 of
arXiv:2610.33803 is 36. The upper bound 36, by the graph T(R_3), is that paper's (Theorem 1.2); what is added is that orders 13 to 35 give nothing, and the list at order 36.

The four graphs (graph6 in `result.json`, in this order). Each consists of 12 disjoint triangles joined by links, so each is the triangle expansion of a graph or multigraph on 12 vertices.

| graph | edges | bridges | description |
| --- | --- | --- | --- |
| 1 | 53 | 1 | not cubic: two vertices of degree 2, in different triangles; the second graph without one of a pair of links that join the same two triangles |
| 2 | 54 | 1 | cubic; expansion of a multigraph with one double edge |
| 3 | 54 | 0 | cubic; expansion of a simple cubic graph |
| 4 | 54 | 0 | cubic; T(R_3), R_3 the ring of three diamonds (Romaniello) |

Not claimed: anything about order 37 or more, about gated transversals in general, or that this is new. The searches (STATEMENT.md, novelty.toml) have gaps: OEIS, House of Graphs, Zenodo,
Google Scholar, MathSciNet and zbMATH were not searched. For the level `candidate` those are missing.

## How it was checked

Commands are run from the repo root, except where a folder is named.

- **In CI, `uv run python problems/gated_transversals_cubic/verify.py`** (9 s, plain Python, integers and fractions only). Recomputes the exchange tables, the 12 irreducible words, the small rings, the completeness of the
  list of 3075 connected cubic multigraphs (2 to 12 vertices) by a mass formula, 38,467 recorded forest colourings, the 69 colourings of T(K_4) with path vertices put in, and by exhaustive search that T(K_4) and the four graphs have no colouring.
  It prints only the two bounds that follow without the written proof as CLAIM lines (least order <= 36, at least 4 graphs). 1 good and 18 bad controls; 12 tests (`uv run pytest problems/gated_transversals_cubic`, 9 s).
- **By hand only:** the lemmas listed in PROOF.md, Section 5.
- **How the data were made:** `multigraphs.txt`: for n in 2 4 6 8 10 12, `nauty-geng -cq -D3 n | nauty-multig -q -T -l3` (nauty 2.8.8), re-run on 2026-12-24 with the identical file as result. `colourings.txt.gz` and `result.json`: `search.py`.
  `enumerate.cpp` is an earlier separate program for the same instances, used while the proof was found.
- **Off CI, second route without the exchanges: `direct.cpp`** (PROOF.md, Section 5). It builds every connected claw-free subcubic graph of minimum degree at least 2 other than K_4, and looks for a colouring straight from the definition.
  **Completed to order 32** (2026-12-24, g++ 13.3.0, one 2.1 GHz core shared with other jobs, 50 minutes; order 32 in 64 slices): the only graph without a colouring is T(K_4). Orders 33 to 36 were not completed by this program.
  Graphs built (with repeats): 307 at order 12, 46,236 at order 20, 738,780 at order 24, 12,678,014 at order 28, 53,235,198 at order 30, 109,338,122 at order 31, 224,862,578 at order 32; 438,289,283 in all from order 13 to 32. The runs: `./direct n n r m < skeletons`, output kept outside the repo.
  Test of the generator: with LOW = 0 the graphs of order 3 to 16, made canonical with nauty-labelg, number 1, 2, 3, 6, 8, 13, 21, 35, 58, 107, 182, 338, 615, 1146; `nauty-geng -c -d2 -D3`
  filtered for claws gives the same numbers, with one more at order 4 (K_4, which is left out on purpose).
- **Off CI, third route: `grow.cpp`** (needs the nauty library). Adds one vertex at a time, so it uses no structure at all; any minimum degree. Written by another agent of the same account. `./grow 22` (74 s) finds only T(K_4); that agent's own longer run had reached order 25 (3,025,152 graphs) with the same answer when this was written.
  Its numbers of graphs with minimum degree at least 2 agree with the generator of `direct.cpp` for every order from 3 to 21 (28,942 at order 21), apart from K_4.
- **Off CI, from the definition by SAT: `crosscheck.py`** (python-sat 1.9.dev27, CaDiCaL 1.5.3; no certificates kept). `all`: the 1530 connected claw-free subcubic graphs on 1 to 13 vertices, any minimum degree: only T(K_4) has no colouring (5 s).
  `random 30000 1`: 30,000 random such graphs on 13 to 36 vertices, about 1,250 for each order: all have a colouring (38 s; graphs may repeat).
  `listed`: the four graphs have none; every graph made from one of them by deleting a vertex or an edge has one, except that graph 2 without either of two particular links has none (1 s).

## Review

None by a person or another model. PROOF.md, Sections 1 to 4, was read line by line by another agent of the same account (same model family), which wrote its own programs for the tables, the multigraph list, the instances and the
five graphs without a colouring: no error found, four changes of wording, all made here. That does not count as a review.

## Dead ends

- Shortening further by the same comparison fails: p, t or D for the empty word, D for t, t for p, tt for t and t for D are not exchanges in the sense of Lemma 2 (`test_domination_can_fail`).
- The direct route is too slow for order 36: the number of graphs built a little more than doubles with each order (about 4 * 10^9 at order 36).
- Nothing was tried on the other question of the source's Section 6 (gated independent odd-cycle transversals in cyclically 4-edge-connected cubic graphs).
