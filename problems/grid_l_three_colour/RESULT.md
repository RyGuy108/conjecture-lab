# Result: Three-colour L-problem: colour the n x n grid with no monochromatic L

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Open question not settled: no L-free 3-colouring of the 21 x 21 grid was found, so the known
bounds 21 <= R_3(L) <= 493 stand. Two checked side results:

1. **Reproduction (not new):** `result.json` is an L-free 3-colouring of the 20 x 20 grid found
   here from a random start by `lsw.c` (seed 11, smoothing period 20, about 1 s), re-checked by
   `verify.py`. It reproduces R_3(L) >= 21 (Canakci et al., arXiv:2312.01159). The transposed
   published grid of arXiv:2502.05162 (Figure 3) is a good control.
2. **Symmetric class (exact, small; no source found that states it, and it has not been through
   the novelty gate):** an L-free
   3-colouring symmetric under the anti-diagonal reflection (i, j) -> (n-1-j, n-1-i) exists for
   n <= 11 and for no n >= 12. `verify_sym.py` shows "none at n = 12" by exhaustive search
   (about 17 s) and "one exists at n = 11" (good control); the step to all n >= 12 is that the
   rows 1..n-1, columns 0..n-2 of a symmetric n x n colouring form a symmetric (n-1) x (n-1)
   colouring. This supersedes the screen's "UNSAT at n = 19, 20" for this class. The reflection
   is the only non-identity symmetry of the square that maps L's to L's, so the 21 x 21 search
   cannot be reduced by a grid symmetry (only by colour permutations).

Evidence (not proof) about n = 21, see "How it was checked": the local search that finds
20 x 20 colourings in seconds never got below 2 monochromatic L's at n = 21 in about 16
core-minutes, and its near misses are rigid under CaDiCaL repair.

## How it was checked

Commands from the repo root (gcc 13.3, Python 3, CaDiCaL 1.7.3 at /usr/bin/cadical; 4 shared
cores, runs under `nice -n 10`):

- `python3 problems/grid_l_three_colour/verify.py` -> OK, 20 x 20, R_3(L) >= 21. Controls in
  `controls/verify/` (good: the transposed published grid, n = 1; bad: the published grid
  untransposed, one cell changed, wrong `lower_bound`, a truncated grid, a colour 3, a float n,
  a monochromatic 2 x 2). The check is a plain loop over (i, j, t); a test compares it with an
  independent brute force over point triples on 300 random grids up to 6 x 6.
- `python3 problems/grid_l_three_colour/verify_sym.py` -> OK, n = 12: none (orbit-level DFS with
  forward checking, colour of the first branched orbit fixed). Controls in
  `controls/verify_sym/`. A test checks it against CaDiCaL on `encode.py n anti` for n = 6, 9, 11.
  CaDiCaL alone: symmetric SAT for n = 4, 6, 8, 9, 10, 11 and UNSAT for n = 12, 13, 14, 16..21,
  each in under 0.2 s.
- Search: `gcc -O3 -march=native -o lsw problems/grid_l_three_colour/lsw.c`, then
  `./lsw n maxflips seed [init|-] [sym] [smooth] [secs]` (or `search.py N SEED SECONDS`).
  `lsw.c` is a breakout/clause-weighting local search with tabu: moves are recolourings of cells
  in monochromatic L's, scored by weighted counts kept incrementally (O(n) per move); at a
  local minimum the weights of the current monochromatic L's go up by one, and after every
  `smooth` bumps every weight above 1 goes down by one.

Runs (2026-12-21):

| n | settings | runs | outcome |
|---|---|---|---|
| 16, 18, 19 | no smoothing | 1 each | found in < 0.3 s |
| 20 | no smoothing | 3 x 100 s | 1 of 3 found (20 s) |
| 20 | smoothing 20 | 6 + 10 seeds, <= 30 s each | 15 of 16 found, median about 2 s (0.4M-4M flips) |
| 21 | smoothing 20 | seeds 101, 102: 120 s each | best 2 monochromatic L's (55M flips each) |
| 21 | smoothing 20 / 60 | seeds 201 / 202: 240 s each | best 2 / best 3 (100M / 142M flips) |
| 21 | smoothing 20, start = a 20 x 20 solution padded randomly | seed 203, 240 s | best 2 |

`near_miss_21.json` is the seed-201 grid: exactly 2 monochromatic L's, at (i, j, t) =
(3, 6, 3) and (9, 10, 6).

## Review

None yet (status `partial`; no review receipt needed for this status).

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The constructions were checked again by
separately written code, `docs/review-d/second_checks.py`. It checks R_3(L) >= 21 only. It also
refuses a damaged copy of each. The two statements about anti-diagonal-symmetric colourings were not
checked again. This is not a review of the statement or of the literature check.

## Dead ends

- **Local search at n = 21:** best 2 monochromatic L's in every run (table above, about 16
  core-minutes in total); never 1 or 0. The screen's older tabu (recomputing every cell each
  move) reached 1 at n = 19, 20 but not 0.
- **CaDiCaL repair of near misses (`lns.py`):** fix all cells except the cells of the remaining
  monochromatic L's plus a random window around one of them, ask CaDiCaL for an L-free
  completion. For the seed-101 and seed-201 grids every neighbourhood tried was UNSAT: 90, 150,
  200, 260 free cells (seed 101, under 1 s each), 200, 300, 340 free cells (seed 201; 340 free
  of 441 still UNSAT in about 4 s each); 380 free cells did not finish in 40 s. The near misses
  are far from any L-free colouring.
- **Extending 20 x 20 colourings (`extend.py ./lsw 12 4 1000 20`):** 12 fresh L-free 20 x 20
  colourings, each placed at the 4 offsets in the 21 x 21 grid, with the new row and column
  and the 4 nearest rows and columns of the block freed (185 free cells): 0 of 48 completions
  (UNSAT or the 20 s limit; the whole batch took 86 s). Matches the "triangulation" dead end of
  arXiv:2502.05162.
- **Anti-diagonal-symmetric colourings:** none for n >= 12 (Outcome, item 2), so no help at 21.
- **Not tried yet:** cube-and-conquer on the full 21 x 21 formula (arXiv:2502.05162 ran
  ParKissat-RS for about a month without an answer), other weighting schemes (SAPS/PAWS
  variants with probabilistic smoothing), colourings with an imposed product or diagonal
  structure.

## Prior-art rechecks

2026-12-21, before recording: web search `3-coloring 21 x 21 grid no monochromatic L Ramsey
R_3(L) >= 22` (only the two source papers and Gasarch's REU write-ups); web search restricted
to zenodo.org, github.com, zerothesis.com (`monochromatic L grid colouring Gallai corner three
colours lower bound`): nothing on lower bounds; it listed a facebookresearch/atlas-lean pull
request titled "Prove the grid L-Ramsey property for three colors at size 1804" (a Lean proof
of an upper bound; the page itself could not be opened here, the fetch service was rate
limited). GitHub code search `monochromatic L`: nothing relevant. OpenAlex: no works citing
arXiv:2502.05162. The DataCite API is not reachable from this session (proxy 403), so DataCite
was not searched.
