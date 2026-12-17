# Result: Largest C4-free subgraph of the 8-cube: ex(Q_8, C_4) in {682, 683}

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Update 2026-12-17:** arXiv:2611.27284 v2 (1 Dec 2026) claims a computer-assisted proof that
ex(Q_8, C_4) = 682 (see STATEMENT.md, Literature check). If it holds, no 683-edge example
exists, which agrees with every search below finding none. Not checked here; no further work
planned on 683 unless that proof turns out to have a gap.

Open; no 683-edge example found. Recorded, as a reproduction of known values with an exact
check: C4-free subgraphs of Q_n with 9, 24, 56, 132, 304 edges for n = 3..7 (the exact values
of arXiv:2611.27284, Table 1) and with 682 edges for n = 8 (the best known lower bound,
arXiv:2611.27284 Theorem 1.2; arXiv:2603.29127). Data: `result.json`. The 682-edge witness is
an odd-square set (every square of Q_8 keeps 1 or 3 of its edges) and is maximal (adding any
missing edge creates a 4-cycle); its stabilizer in Aut(Q_8) is trivial (`extra/stab.c`, all 8! x 2^8 maps). Unlike the published
682 (a fully frustrated ground state from statistical physics), it was found by a plain local
search in about 0.1 s, so 682 is easy to reach; 683 was not reached in any search below.

## How it was checked

- `uv run python problems/q8_c4_free_extremal/search.py` (gcc 13.3.0, Python 3.13.18; about
  1 s) compiles `c4free_ls.c` and, for n = 3..8 with seed 1, stops at the first edge set of
  the target size; it writes `result.json`. c4free_ls.c works on the complement: a set R of
  edges meeting every square, with NuMVC-style square weights (remove the least-loss edge of
  R, add the best edge of a random unmet square, raise the weights of unmet squares, scale
  the weights down when their mean passes 50).
- `uv run python problems/q8_c4_free_extremal/verify.py` (well under 1 s): independent of
  search.py, integers only. For each entry it checks that every pair is an edge of Q_n
  (two distinct vertices below 2^n differing in one bit), no edge repeats in either
  orientation, the count equals `size`, and no square of Q_n has all four edges (every
  4-cycle of Q_n is a square; test_problem.py also checks the square test against a
  brute-force 4-cycle search on random subgraphs of Q_2..Q_5).
- Controls (`controls/verify/`): good: the n = 3 and n = 6 entries, the 682-edge set moved by
  an automorphism of Q_8 with edges reversed and shuffled, the empty subgraph of Q_2. Bad:
  the 682-edge set plus one edge (683 edges with one 4-cycle), a non-cube edge [0, 3], a
  duplicate edge in reversed orientation, sizes stated as 681 and 683, a vertex 511 (it
  differs from 255 in one bit but is out of range), a self-loop, n = 8.0, a vertex false
  (bool) and a vertex 0.0 (float), no entries, all of Q_4, a valid entry followed by a bad
  one.
- `uv run pytest problems/q8_c4_free_extremal`: verify.py accepts the record; the sizes are
  9, 24, 56, 132, 304, 682; the record equals a fresh search (skipped without gcc); the
  square test agrees with brute force; the 682-edge set is maximal and odd-square.
- Lean: none; the Lean build is not available on the machine used.

## Searches for 683 edges (no example found; evidence only)

All runs on one core of a shared machine (often at about half a core), 2026-12-14; scripts
in `extra/`, logs under /home/claude/runs/r5-q8-c4/ on that machine (not committed).

1. **Unrestricted weighted local search** (`c4free_ls.c`, target |R| = 341, i.e. 683 edges):
   10 seeds (1..10) x 120 s wall each (about 160M to 215M steps per seed). Every seed reaches |R| = 342 (682 edges) within about 400,000 steps; at
   |R| = 341 the fewest unmet squares ever reached is 1 (a 683-edge set with exactly one
   4-cycle), never 0. This matches Minamoto's annealing at 681 edges (one violation at best,
   arXiv:2603.29127 v2).
2. **G-invariant 0-1 programs** (`extra/sym_ilp.py`, `extra/sym_driver.py`; HiGHS through
   highspy, one thread): for a subgroup G of Aut(Q_8) given by generators (x -> P(x) XOR t),
   one 0/1 variable per edge orbit, one row per square orbit (the orbit must be met), and
   sum of orbit sizes <= 341. Results in `extra/sym_structured.jsonl` and
   `extra/sym_random.jsonl`:
   - 23 structured groups (coordinate permutations of orders 3 to 180 such as Z_7, F_21,
     GL(3, 2) on 7 coordinates, AGL(1, 8), Z_15, with or without translations; two entries,
     "Z7 + t=e7" and "Z7 x <t=e7>", are the same group): 9 have only even orbit sizes, so no
     G-invariant set has 683 edges; 9 programs infeasible (90 s limit); 5 timed out: three
     Z_7 groups whose orbits have sizes 1 (two orbits) and 7, where 341 is not a sum of
     orbit sizes (so no G-invariant set has exactly 683 edges, and more than 683 would
     contradict ex <= 683), and Z_5 on coordinates 0..4 and Z_3 on coordinates 0..2 (left
     open by HiGHS; see item 3).
   - 40 random groups (1 or 2 random generators, kept when some orbit size is odd and there
     are 16 to 260 orbits; 60 s limit): 30 infeasible, 10 timed out (6 of them Z_7-type,
     where 341 is not a sum of orbit sizes; 4 open: orbit sizes {1, 2, 3, 6} three times
     and {1, 5} once).
   "Infeasible" is HiGHS's answer without a certificate: computational evidence that no
   G-invariant 683-edge example exists for that G. Each G is only a place to look; none of
   this says anything about non-invariant edge sets.
3. **G-invariant SAT** (`extra/sym_sat.py`, CaDiCaL 1.9.5 through python-sat 1.9.dev25,
   totalizers for the weighted cardinality) on the two structured groups HiGHS left open,
   no answer for either (Z_5 on coordinates 0..4: killed after about 9 min CPU because the
   solver's interrupt did not fire; Z_3 on coordinates 0..2: no answer within a 600 s wall
   timeout); `extra/sym_sat.jsonl`. A sanity run with the bound raised to 360 found a
   360-edge invariant hitting set for Z_5 in 14 s, checked by direct evaluation.
4. **Large-neighbourhood search with exact subproblems** (`extra/lns.py`, HiGHS): start
   from a 682-edge set of item 1, free the edges touching a random region (a 4-dimensional
   subcube, or radius-1 balls around two or three nearby vertices: about 60 to 130 edges),
   keep R fixed elsewhere, solve the region exactly with small random tie-breaking weights,
   and accept when |R| does not grow (a walk on the 682 plateau). Two starts (the 682-edge
   sets of seeds 1 and 2), 360 s each: 29,466 and 33,121 exact subproblems, 2,065 and 1,194
   plateau moves, never below |R| = 342 (a chain meant for two more starts stopped early).

## Review

None yet.

## Dead ends

- Unrestricted local search on the hitting-set form (item 1): stalls at one unmet square
  for |R| = 341. The search falls into odd-square sets, which have at most 682 edges
  (arXiv:2603.29127), so a 683 example would have to leave that family; longer runs of the
  same search are unlikely to help without a new move or objective (for example, one that
  rewards squares keeping 0 or 2 edges).
- Exact large-neighbourhood search on the 682 plateau (item 4): about 62,600 exact
  subproblems on regions of 60 to 130 edges from two starts, no 341-edge cover. Small
  regions around a 682-edge odd-square set do not hold an improvement.
- Symmetric programs (items 2 and 3): no 683-edge invariant set for any group listed, within
  the limits given. Groups whose orbit sizes are all even, and Z_7-type groups with orbit
  sizes {1, 1, 7, ...}, cannot carry a 683-edge invariant set at all.
- The published 682-edge lists (github.com/minamominamoto/c4free-hypercube,
  github.com/zhelizhou/hypercube-c4) could not be opened here, so no search started from them;
  the witness here was found independently.
