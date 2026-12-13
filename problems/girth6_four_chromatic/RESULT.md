# Result: Smallest 4-chromatic graph of girth 6

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Nothing new is established; the status stays `open` and the best known bounds stay
29 ≤ n_6(4) ≤ 64 (Rampone, arXiv:2608.23652). No girth-6 4-chromatic graph on 63 vertices
was found in the families searched on 2026-12-13 (Dead ends below). This is "no example
found in a random sample", not a proof that these families contain none.

`result.json` records a **method check, not a new bound**: a girth-6, 4-chromatic graph on
66 vertices with a semiregular Z_11 action (6 orbits, 5-regular, 165 edges), found by this
repo's sampler in the source paper's positive-control type (Z_11, 6). 66 is the 2019 bound
of Exoo and Goedgebeur, already improved to 64. `verify.py` re-checks it from the data:
girth ≥ 6 by breadth-first search from every vertex, the Z_11 automorphism, and
non-3-colourability from a CaDiCaL LRAT proof checked step by step by verify.py's own LRAT
checker (`controls/verify/proofs/z11_n66.lrat.gz`, 2,657 proof lines).

## How it was checked

- `uv run python problems/girth6_four_chromatic/verify.py` (recorded result) and the same
  with each file of `controls/verify/good/` (accepted) and `controls/verify/bad/`
  (rejected): a removed edge (the proof no longer refutes the CNF), a duplicated edge, a
  vertex out of range, a float `n`, a wrong orbit size, a hash mismatch, the proof without
  its final empty-clause line, a one-line "empty clause" with a non-unit hint, one whose
  hints never conflict, and the good graph plus one edge closing a 5-cycle **with a genuine
  LRAT proof for that graph** (only the girth check can reject it).
- `uv run pytest problems/girth6_four_chromatic`: the girth check against networkx on
  cycles, Petersen, Heawood, dodecahedron, Tutte, K_{3,3}, McGee and 20 random cubic
  graphs; LRAT round trips (search.solve_with_lrat, then verify.check_lrat) on K_4, the
  5-wheel and the Grötzsch graph, each also with a corrupted hint that must be rejected;
  graphs printed by the sampler have girth ≥ 6.
- The LRAT checker in verify.py is ours (RUP steps only), not an established verified
  checker such as cake_lpr; the non-3-colourability of the recorded graph rests on it.
- Tools: CaDiCaL 1.9.5 through python-sat (1.9.dev27 in the tools venv, 1.9.dev25 in the uv
  env), gcc 13.3 for sampler.c. No Lean build (none on this machine; this problem has no
  Lean module).

### Search pipeline (search side, not trusted)

`sampler.c` (driven by `search.py sample`) draws one random maximal set of edge orbits per
sample under a degree cap, keeping girth ≥ 6 by a radius-4 test at each orbit's
representative edge; takes the 3-core; drops it if it fails the Liu–Postle edge bound for
4-critical graphs of girth ≥ 5 (3e ≥ 5k + 2 on the core's k vertices, as cited by the
source paper); tries DSATUR backtracking with randomized restarts (20,000 nodes in all);
and passes every graph not coloured to `sat_filter.py`, which decides it with CaDiCaL and
checks any colouring it returns edge by edge. An unsatisfiable graph is re-solved with an
LRAT proof by `search.py prove` and recorded for verify.py. `search.py tally LOGS` sums the
campaign logs into `search_log.json`.

Positive control: on (Z_11, 6) at n = 66 the same pipeline found 33 non-3-colourable graphs
in 200,000 samples with cap 4..6 (about 20 s) and 49 in 200,000 with cap 5; three were
proved with LRAT and verify.py accepts them (one is `result.json`).

## Review

None. No claim is made and the status is `open`.

## Dead ends

All runs 2026-12-13, single core. "DSATUR-hard" = not coloured within the node budget, then
decided by CaDiCaL. Per-configuration counts and edge histograms: `search_log.json`.

<<TALLY>>

- **Density walk on maximal sets** (sampler walk mode: drop 1–2 orbits, refill, keep the
  move unless the edge count falls). On (Z_7, 9) it reaches 154 edges almost always
  (against 335 per million plain samples) but those graphs colour more easily (mean 88
  DSATUR nodes against about 170). On the (Z_11, 6) control: 3,315 states, 3,145 at the
  maximum 165 edges, none even DSATUR-hard, against 33–49 witnesses per 200,000 plain
  samples. Dense maximal girth-6 orbit sets seem to drift toward easily coloured
  structure. Dropped.
- **Hardness walk** (keep a move if the DSATUR effort stays ≥ 80 % of the current state's):
  on the control, 2,413 DSATUR-hard states in 20 chains of 2,000 steps, all 3-colourable
  (no witness). It climbs toward graphs that are hard for DSATUR, not 4-chromatic ones.
  Dropped.
- **Per-class degree caps** (each orbit class its own cap in 4..5, like G64's classes of
  degree 4 and 5): on the control, 1 witness per 200,000 samples against 49 with a uniform
  cap 5.
- **Delete-and-augment from 66-vertex witnesses** (`augment.py`: delete 3 vertices, then
  decide by counterexample-guided SAT whether girth-preserving edges can be added to make
  the graph non-3-colourable): on three (Z_11, 6) witnesses and 205 deletion sets (5 inside
  a radius-2 ball, 100 random, 100 along paths), 204 deletion sets left no addable edge at all and one left a single
  addable edge, which does not make the graph non-3-colourable; none can be extended. The
  source paper reports the same outcome for deleting up to two vertices of G64.
- Novelty: the source paper's random campaign covered buckets r × s with 54 ≤ rs ≤ 65 (the
  fetched summary does not list them), so random sampling of (Z_7, 9) and (Z_3, 21) may
  overlap it; its "not attempted" refers to the exhaustive method. The fixed-point
  families of the second session lie outside its semiregular search.
