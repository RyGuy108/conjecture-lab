# Result: 3-uniform Ramsey number R(K4^(3)-e, K5^(3); 3): 14, 15 or 16

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproduction, not new: R(K4^(3)-e, K5^(3); 3) >= 14 from a good colouring of the triples of
a 13-set (`result.json`: 78 red triples, invariant under x -> x + 1 and x -> 3x on Z_13),
checked exactly by verify.py. This is Exoo's 1987 bound as cited by Lidický and Pfender
(arXiv:1704.03592); our colouring was found independently by SAT and may differ from Exoo's.

No good colouring of the triples of a 14-set was found, so the open range stays 14 <= R <= 16.
Computational evidence (no certificates) that there is none, i.e. that R = 14:

- every colouring invariant under a permutation of cycle type t is impossible (CaDiCaL UNSAT)
  for 126 of the 134 non-identity cycle types t of S_14; the other 8 timed out (below);
- simulated annealing reaches cost 0 at n = 13 in about 2 s per restart, but at n = 14 its
  best over 79 restarts (20 million flips each) is 6 violated 4-/5-sets, never lower;
- a partial cube-and-conquer of the full symmetry-broken instance (next two sections, latest
  counts in "continued"): 157,701 cubes refuted, each with an LRAT proof accepted by this repo's
  lrat_check.c (not an established checker), and 696,254 by unit propagation; 5,429 cubes
  still open (5,107 untried, 322 undecided at the maximum depth), none SAT. The instance is not
  decided, and the run is paused (Dec 31).

## Cube-and-conquer at n = 14 (2026-12-17, partial)

Not decided. Computational evidence only, and only for part of the search space: no cube
gave a good colouring of T(14).

- Formula (`cube_conquer.py`, docstring): F14 + "{0,1,2,3} all blue" + lex-leader clauses for
  the 51 transpositions of Sym({0,1,2,3}) x Sym({4..13}), with the link triples {a,b,v}
  ({a,b} in {0,1,2,3}) first in the lex order (3,679 variables, 16,002 clauses plus 4 units).
  Soundness argument in the docstring: every good colouring of T(14) has an all-blue 4-set
  (every colouring of T(8) without a red K4^- has one: `cube_conquer.py lemma`, an LRAT
  proof of 139,293 bytes accepted by lrat_check.c), and the least member of its orbit under
  the group satisfies the lex-leader clauses. `test_cube_conquer.py` checks the encoding:
  at n = 14 (random colourings) the clauses with the triples fixed are satisfiable iff
  x <=_lex x o s for all 51 transpositions; at n = 7 and 8 the orbit minimum of sampled good
  colourings satisfies the formula (whole group); at n = 6 every orbit of good colourings
  with {0,1,2,3} blue (6,288 colourings) contains a model and every model is good.
- Cubes: the link patterns (6 bits, the triples {a,b,v}) of vertices 4, 5, 6, 7, 8 in turn;
  depths 1 and 2 always split, deeper cubes solved and split only if undecided; children
  refuted by unit propagation are dropped (each with a short LRAT proof written by the
  script and accepted by lrat_check.c; `check-manifest` redoes the propagation).
  `check-manifest` verifies exactly that the listed cubes plus the propagation-refuted ones
  cover every assignment of the split triples (every internal node has all 64 children
  accounted for), so the full instance is UNSAT iff every listed cube is.
- Solving: each cube from scratch in its own process, CaDiCaL 1.9.5 (python-sat
  1.9.dev27) with a text LRAT proof and a budget of 300,000 conflicts, 2 cores. An UNSAT
  cube's proof was checked by lrat_check.c (this folder, a verbatim copy of
  problems/rado_three_colour_b11/lrat_check.c), its SHA-256 and size recorded, and the
  proof deleted. Proofs are reproducible: CaDiCaL is deterministic under a conflict budget
  (`cube_conquer.py redo` re-derived two recorded proofs, the largest (84 MB, cube
  12-44-44-18-18) and a random one, with the same SHA-256; a test does the same for cube
  30-1-1).
- Result after about 1 h 55 min of wall time on 2 cores (`cube_manifest.json`, 577 KB):
  3,647 cubes refuted with LRAT proofs accepted by lrat_check.c (14.6 GB of proofs in all,
  57.4 million conflicts, about 3.6 CPU-hours of solving and checking), 31,520 cubes refuted
  by unit propagation, 678 cubes undecided within 300,000 conflicts at depth 5 (not split
  further in this run), 6,492 cubes not yet tried. None SAT. Of the 6 depth-1 cubes (link
  patterns of vertex 4 surviving propagation: 12, 30, 32, 44, 48, 52), only 30 is closed
  (all 45 of its depth-3 cubes refuted); 12 is refuted except for 495 undecided depth-5
  cubes; 44, 48, 32 and 52 are partly done.
- What would count as a decision: every listed cube refuted (and `check-manifest` passing).
  Even then the certificates are checked only by this repo's own checker, so the result
  would be computational evidence for R = 14, not a proof, until drat-trim or cake_lpr also
  checks the proofs.
- Reproduce: build the checker (`gcc -O2 -o lrat_check problems/hypergraph_ramsey_k4e_k5/lrat_check.c`),
  then `python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py run WORKDIR ./lrat_check
  --budget 300000 --jobs 2 --max-depth 5 --first 12,44,52,48,32` (tools venv; resumable),
  `... manifest WORKDIR OUT.json 5`, `... check-manifest OUT.json`. The tree depends only on
  the budget and max depth, not on the order or the stopping time.

## Cube-and-conquer at n = 14, continued (2026-12-17, partial; run still going)

Same formula, cube tree and checker as above; `cube_manifest.json` now holds the tree at max
depth 10 (every split vertex 4..13 available).

- Resumed from the first run's 4,907 records with `--max-depth 10`, so the 678 depth-5 cubes
  undecided at 300,000 conflicts were split further. In the hard part of the tree (root
  pattern 12, then 44) children turned out about as hard as their parents: at 300,000
  conflicts the queue grew almost as fast as it was solved (median closed split subtree
  about 850,000 conflicts in total, 12 children). From 18:45 UTC new cubes use a budget of
  1,500,000 conflicts (`--budget 1500000 --timeout 900`); each refuted leaf records its own
  budget, and the manifest and `check-manifest` take mixed budgets as they are.
- Fix in `cube_conquer.py run`: on resume, a cube recorded as undecided at the maximum
  depth was expanded anyway (an IndexError at depth 10, and `--retry-open` could never
  fire). Now only cubes below the maximum depth are expanded on resume. Three depth-10
  cubes undecided at 300,000 conflicts were then refuted at 1,500,000.
- Counts at the first checkpoint (20:26 UTC, `check-manifest`): 20,932 cubes refuted with LRAT proofs accepted
  by lrat_check.c (19,324 at budget 300,000, 1,608 at 1,500,000; 209 GB of proofs in all,
  checked and deleted; 803 million conflicts), 127,916 refuted by unit propagation, 2,551
  split nodes, 11,866 cubes open (all untried: 3,312 under root 44, 2,923 under 48, 2,875
  under 12, 2,316 under 32, 440 under 52). None SAT. Root 30 is closed; nothing else is.
- Counts at the second checkpoint (23:46 UTC, `check-manifest`): 27,785 cubes refuted with
  LRAT proofs accepted by lrat_check.c (19,324 at budget 300,000, 8,461 at 1,500,000; 422 GB
  of proofs in all, checked and deleted; 1,590 million conflicts), 138,903 refuted by unit
  propagation, 2,765 split nodes, 7,508 cubes open (all untried: 2,923 under root 48, 2,316
  under 32, 1,829 under 44, 440 under 52). None SAT. Roots 30 and 12 are closed, so every
  good colouring of T(14), if one exists, has vertex 4's link pattern in {32, 44, 48, 52}.
- Counts at the third checkpoint (Dec 18, 15:40 UTC, `check-manifest`): 47,435 cubes refuted
  with LRAT proofs accepted by lrat_check.c (19,324 at budget 300,000, 28,111 at 1,500,000;
  1,143 GB of proofs in all, checked and deleted; 4,276 million conflicts), 208,542 refuted
  by unit propagation, 4,153 split nodes, 5,663 cubes open (2,923 untried under root 48,
  2,316 under 32, 423 under 52, and one depth-10 cube under 52 undecided within 1,500,000
  conflicts, to be retried with a larger budget). None SAT. Roots 30, 12 and 44 are closed,
  so every good colouring of T(14), if one exists, has vertex 4's link pattern in
  {32, 48, 52}. Root 44 took about 6 million conflicts per depth-4 cube, root 12 about 4
  million; at that rate the remaining 5,662 cubes need several more days on 4 cores.
- Counts at the fourth checkpoint (Dec 21, 21:25 UTC, `check-manifest`): 90,928 cubes refuted
  with LRAT proofs accepted by lrat_check.c (19,324 at budget 300,000, 71,604 at 1,500,000;
  2,840 GB of proofs in all, checked and deleted; 10,628 million conflicts), 383,501 refuted
  by unit propagation, 7,617 split nodes, 5,443 cubes open: 2,923 untried under root 48,
  2,316 under 32, 184 under 52, and 20 depth-10 cubes under 52 undecided within 1,500,000
  conflicts, to be retried with a larger budget. None SAT. Root 52 is much harder than roots
  12 and 44: 25 of its 87 depth-3 cubes needed splitting, and 20 of those 25 subtrees are
  finished (the largest, 52-12-2 and 52-44-2, took about 11,600 and 11,800 solver calls each).
- Counts at the fifth checkpoint (Dec 22, 10:12 UTC, `check-manifest`): 102,620 cubes refuted
  with LRAT proofs accepted by lrat_check.c (19,324 at budget 300,000, 83,296 at 1,500,000;
  3,249 GB of proofs in all, checked and deleted; 12,187 million conflicts), 429,501 refuted
  by unit propagation, 8,530 split nodes, 5,270 cubes open: 2,930 untried under root 48,
  2,316 under 32, and 24 depth-10 cubes under 52 undecided within 1,500,000 conflicts. None
  SAT. Every other cube under root 52 is refuted, so root 52 is closed apart from those 24,
  which will be retried with a larger budget. Roots 30, 12 and 44 are fully closed.
- Counts at the sixth checkpoint (Dec 31, `check-manifest`; the run stopped on Dec 25 at 16:58
  UTC and is paused here): 157,701 cubes refuted with LRAT proofs accepted by lrat_check.c
  (19,324 at budget 300,000, 138,377 at 1,500,000; 5,897 GB of proofs in all, checked and
  deleted; 22,105 million conflicts), 696,254 refuted by unit propagation, 13,641 split nodes,
  5,429 cubes open: 2,791 untried under root 48, 2,316 under 32, and 322 depth-10 cubes
  undecided within 1,500,000 conflicts (298 under 48, 24 under 52). None SAT. Root 48 is about
  half done. To resume, rebuild work/ from the records behind this manifest (a copy is kept
  outside the repo) and rerun `cube_conquer.py run` with the same arguments.
- Difficulty ahead: of 6 untried depth-4 cubes sampled under roots 32, 48 and 52, 3 were
  refuted (27, 27 and 358,592 conflicts) and 3 were undecided at 1,500,000. Finishing looks
  like a day or more on 4 cores.
- Resume: `python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py run WORKDIR ./lrat_check
  --budget 1500000 --timeout 900 --retry-open --jobs 4 --max-depth 10 --first 12,44,52,48,32`,
  then `manifest WORKDIR OUT.json 10` and `check-manifest OUT.json`.

## How it was checked

- `uv run python problems/hypergraph_ramsey_k4e_k5/verify.py` (result.json) and on every
  control: brute force over all 4-sets (at most 2 red triples) and 5-sets (at least 1 red
  triple) with integer counts; no import from search.py. Good controls: the result, a
  Z_12-invariant n = 13 colouring (fixed point at 12, 78 red triples), an unrestricted n = 13
  colouring from plain SAT (79 red triples), a cyclic n = 13 colouring with 91 red triples
  (invariant under x -> x + 1 and x -> ax for a in {1, 3, 4, 9, 10, 12}), and an n = 8
  colouring. Bad controls: one blue triple made red (red K4^-), one red triple made blue (blue
  K5), an n = 14 annealing near miss (6 violations), the n = 13 colouring relabelled as n = 14,
  a claim one too strong, a good entry followed by a bad one, a duplicate triple, an unsorted
  triple, a vertex out of range, a short triple, a boolean vertex, a float n, an empty list, a
  truncated file, all triples blue.
- `python problems/hypergraph_ramsey_k4e_k5/search.py witness13 problems/hypergraph_ramsey_k4e_k5/result.json`
  (tools venv or `uv run`): CaDiCaL 1.9.5 via python-sat 1.9.dev27 on the orbit CNF of the
  group generated by x -> x + 1 and x -> 3x on Z_13 (10 orbit variables); under a second.
- `uv run pytest problems/hypergraph_ramsey_k4e_k5`: verify on result and controls, the search
  reproduces n = 13, R(K4^-, K4; 3) = 8 by SAT (n = 7 SAT, n = 8 UNSAT; used by the k4fix
  symmetry breaking), and at n = 6 the symmetry-breaking CNFs (modes all and k4fix) keep a
  member of every S_6-orbit of good colourings and nothing else (31,534 good colourings
  enumerated, orbits by union-find over transpositions).
- `uv run pytest problems/hypergraph_ramsey_k4e_k5/test_cube_conquer.py`: the symmetry
  breaking and cube cover of the cube-and-conquer run (section above), the R(K4^-, K4; 3) <= 8
  lemma with lrat_check.c (needs gcc), and one cube solved end to end.
- Cycle types at n = 14 (2026-12-17; first run with the scratch scripts in
  ~/runs/hyper-k4e-k5/scripts, same CNF as `search.py cycletypes 14 60`): for one
  permutation of each cycle type, the CNF of invariant colourings has 18 to 298 orbit
  variables. UNSAT in under 0.5 s each: all 134 types except these 8, which hit the 60 s
  limit: [3,3,3,3,1,1] (124 variables), [2^7] (182), [2^6,1^2] (188), [2^5,1^4] (194),
  [2^4,1^6] (204), [2^3,1^8] (222), [2^2,1^10] (252), [2,1^12] (298). Every group of order 6
  generated by the [3,3,3,3,1,1] permutation and an involution inverting it (six choices of
  the involution, 62 to 84 orbit variables) is UNSAT. UNSAT here is solver output without a
  certificate: evidence only, and only for those invariant families. Sanity check: the same
  code finds colourings at n = 13 for Z_13 and for Z_12 with a fixed point. Re-run from the
  repo with `python problems/hypergraph_ramsey_k4e_k5/search.py cycletypes 14 20` (tools venv,
  about 4 minutes): the same 126 UNSAT and the same 8 TIMEOUT.
- Simulated annealing (scratch script ~/runs/hyper-k4e-k5/scripts/anneal.py, not
  in the repo; numba, one core): cost = sum over 4-sets of max(red - 2, 0) + number of
  all-blue 5-sets. n = 13: 45 of 45 restarts reach 0. n = 14: best 6 (in about half of the
  restarts), never below, over 79 restarts; one best colouring is the bad control
  `controls/verify/bad/n14_anneal_near_miss.json` (5 bad 4-sets, one of them all red).

## Review

None yet (status open).

## Dead ends

- 2026-12-17, n = 14, invariant colourings: see "How it was checked". The 8 timed-out cycle
  types (a product of four 3-cycles with 2 fixed points, and the involutions) are the only
  single-permutation symmetries not yet ruled out for a 14-point colouring; the S_3
  extensions of the 3-cycle type are all UNSAT.
- 2026-12-17, n = 14, local search: annealing never below 6 violations (above).
- 2026-12-17, n = 14, full CNF (364 triple variables; 4,004 + 2,002 clauses before symmetry
  breaking), CaDiCaL 1.9.5 via python-sat, one core on a shared, overloaded machine (load 5 on
  4 cores): mode k4fix (`search.py full 14 k4fix`: {0,1,2,3} all blue, lex-leader under the
  transpositions of S_4 x S_10; 3,679 variables, 16,006 clauses) undecided after 50 minutes
  of wall time; mode all (lex-leader under all 91 transpositions; 6,279 variables, 23,842
  clauses) undecided after about 13 CPU minutes (then stopped to free the core). The
  scouting note had the plain CNF undecided after 20 minutes.
- 2026-12-17, n = 14, the [3,3,3,3,1,1]-invariant family (124 orbit variables) alone:
  undecided after 25 minutes.
- 2026-12-17, n = 14, cube-and-conquer on the k4fix CNF, incremental with assumptions
  (scratch script cubes_inc.py): cubes = link patterns of vertices 4 and 5 on the pairs of
  {0,1,2,3} (each nonempty and triangle-free, as every good colouring needs: 40 x 40 = 1,600
  cubes). 1,423 refuted within 20,000 conflicts each (216 s in all); of the other 177, only
  18 more within 80,000 conflicts (1,436 s); 159 cubes open when stopped. These hard cubes
  need deeper splitting (for example the pattern of vertex 6, or the patterns of the last
  vertices, which the lex-leader order makes the largest).
- 2026-12-17, n = 14, cube-and-conquer with checked LRAT per cube (section above): splitting
  on further link patterns helps slowly. With a 300,000-conflict budget, 33% of the tried
  depth-3 cubes (383 of 1,161), 28% of depth 4 (199 of 716) and 22% of depth 5 (678 of
  3,030) were undecided, and a split leaves about 18 children after unit propagation (6 to
  34), so the open part grows by a factor of about 4 to 5 per level; the full split at this rate would take CPU-days, not hours. Two
  measurements behind the choices made: putting the link triples first in the lex-leader
  order left 50 of 4,096 (vertex 4, vertex 5) cubes open after 20,000 conflicts
  (incremental), against 186 with the plain lexicographic order; and for one hard cube
  (32-32, with the plain lexicographic order) splitting on vertex 6 left 15 of 40 children undecided at
  150,000 conflicts, against 27 of 40 for vertex 13. Next: split the hard cubes on triples
  among the non-{0,1,2,3} vertices (e.g. {4,5,6}) instead of more link patterns, or try a
  larger budget on the 678 open depth-5 cubes before splitting them.
- LRAT proof logging for the full n = 14 run grew at about 6 MB/s (270 MB in the first
  40 s), so one long proof would not fit on this machine's disk; a certified answer needs
  cube-and-conquer with each cube's proof checked and deleted.
