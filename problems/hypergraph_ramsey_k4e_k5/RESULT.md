# Result: 3-uniform Ramsey number R(K4^(3)-e, K5^(3); 3): 14 or 15

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

14 <= R(K4^(3)-e, K5^(3); 3) <= 15. Nothing here is called new; what was and was not searched is in
STATEMENT.md.

- **Upper bound: R <= 15.** No good colouring of the triples of 15 points exists. The proof is a
  certificate in integers (`upper15_certificate.json`) that `verify_upper.py` checks exactly in
  about a minute (next section). The bound in the literature is 16 (Lidický and Pfender,
  arXiv:1704.03592).
- **Lower bound: R >= 14.** Reproduction of Exoo's 1987 bound, as cited by Lidický and Pfender: a
  good colouring of the triples of a 13-set (`result.json`: 78 red triples, invariant under
  x -> x + 1 and x -> 3x on Z_13), checked exactly by verify.py. Ours was found independently by
  SAT and may differ from Exoo's.
- **n = 14 is not decided.** If a good colouring of T(14) exists, the largest codegree of a pair
  (the number of red triples that contain it) is 3, 4 or 5: the cases 1, 2, 6 and 7 are refuted, and
  so is part of case 3. This is computational evidence: the LRAT proofs were accepted only by this
  repo's lrat_check.c and were not stored ("n = 14 by the largest codegree").
- Older evidence at n = 14, also without a decision: every colouring invariant under a permutation of
  cycle type t is impossible (CaDiCaL UNSAT, no certificate) for 126 of the 134 non-identity cycle
  types t of S_14 (the other 8 timed out); simulated annealing reaches 0 at n = 13 in about 2 s per
  restart, but at n = 14 never fewer than 6 violated 4-/5-sets; a first cube-and-conquer refuted
  157,701 cubes with LRAT proofs and 696,254 by unit propagation and left 5,429 open.

## The upper bound R <= 15

The method is that of flag algebras, but with exact counts on n points in place of limits, and with
inequalities that use that the counts are integers.

Let c be a good colouring of T(n), n >= 7. Take a good colouring sigma of the triples of s points
and a size m = s + x with 2m - s <= 7. A flag is a good colouring of m points whose first s points
carry sigma, up to renaming the other x points. Let theta be an ordered s-tuple of points of c that
carries sigma, and for a flag f let v(f) be the number of x-sets A disjoint from theta for which
(theta, A) carries f. Then v is a vector of integers with sum T = C(n - s, x).

1. For every integer matrix R, v'(R'R)v = |Rv|^2 >= 0.
2. For an integer vector a and an integer q, the number a.v is an integer, and no integer lies
   strictly between q and q + 1, so (a.v - q)(a.v - q - 1) >= 0. As 1.v = T, multiplying by 2T^2
   gives v'Kv >= 0 with K = 2T^2 aa' - (2q+1)T (a1' + 1a') + 2q(q+1) 11', an integer matrix.
3. So v'Yv >= 0 for Y = R'R + a sum of matrices K with multipliers >= 0, and the sum of v'Yv over all
   theta is >= 0. Now v'Yv is the sum of Y[f(A), f(B)] over the ordered pairs (A, B) of x-sets
   disjoint from theta. The t points of theta, A and B (t <= 2m - s <= 7) lie in exactly
   C(n - t, 7 - t) sets of 7 points. So the sum over theta is the sum of F(c on S) over the 7-sets S,
   where F(H) adds Y[f(A), f(B)] / C(n - t, 7 - t) over the triples (theta, A, B) inside H.
4. F(H) depends only on H up to isomorphism, and H is a good colouring of 7 points. There are 5,353 of
   them. If F, added up over several blocks (sigma, m, Y), is negative for each, then the sum in 3
   is both >= 0 and < 0. So c does not exist.

The certificate has 13 blocks: 10 with s = 5, m = 6 (all good colourings of 5 points), two with
s = 3, m = 5 and one with s = 1, m = 4, with 772 inequalities of kind 2. The checker lists
the 5,353 colourings itself, builds Y from R and the multipliers, and computes F for each colouring, all
in integers. It rejects a list of flags that misses one that occurs.

Checks of the argument and of the checker (`test_upper.py`):

- For each of the 13 blocks, with n = 13 in place of 15, the sum of F over the 1,716 7-sets of a real
  13-point colouring is equal, as an integer, to the sum of v'Yv over theta computed from the
  definition, and it is not negative.
- The colourings of 3, 4 and 5 points (2, 3 and 10) agree with a brute force over all colourings. The
  number on 7 points agrees with Lidický and Pfender, who report 5,802 flags of order 7: counting
  blow-ups, as they do, from our lists of 3 to 7 points gives exactly 5,802.
- The same matrices with n = 14 are rejected, as they must be if the program reads n.

The certificate comes from `upper_search.py` (floating point, an interior point method; not part of the
proof). With s = 5, 3 and 1 alone, and no inequalities of kind 2, the relaxation at n = 15 stays
feasible (t = 0.005 in its last solution), so the integrality is what gives the bound.

**The same method does not decide n = 14** (floating point, no certificate): with the blocks (5,6),
(3,5), (1,4), (4,5), (2,4), (0,3) and the assumption that every codegree is at most 5, which is no loss
once the cases 6 and 7 are refuted, the optimum is t = 0.0128, and about 0.0125 after adding integrality
cuts until they stopped helping.

## n = 14 by the largest codegree

`codegree_cubes.py` splits the question in another way than the cube-and-conquer runs below: by the largest
codegree k of a pair and the red triples inside the neighbourhood of that pair (argument in its
docstring). There are 18 cases, k = 1 to 7.

| Cases | State (`codegree_manifest.json`) |
| --- | --- |
| 1.0, 2.0, 3.1, 6.0 to 6.6, 7.0 | refuted: 37 leaves, each with an LRAT proof accepted by lrat_check.c |
| 3.0 | 24 leaves refuted, 77 open |
| 4.0, 4.1, 5.0, 5.1, 5.2, 5.3 | open |

- **Case 3.0 another way** (`link_cases.py`). If every codegree is at most 3, the link of a point is a
  triangle-free graph on 13 points of maximum degree 3. If some point lies in at least 18 red
  triples, its link is one of 1,606 graphs. 515 of them are refuted, each with an LRAT proof accepted
  by lrat_check.c (`link_manifest.json`; 121 million conflicts, at most 5.0 million for one graph,
  about 7.7 core-hours); the other 1,091 were not tried. Some point does lie in at least 18 red triples
  if the colouring has at least 80 of them. The relaxation above finds at most 82 infeasible in case 3,
  but only in floating point, with no certificate yet.
- **Cases 4 and 5** are the obstacle. An earlier run on 5.3 used about 45 million conflicts and closed
  about three quarters of its tree by measure. Fixing the link of a point of large degree, as for
  3.0, would need about 1.1 million graphs at one to two seconds each (maximum degree 4, at least 20
  edges), and the relaxation does not prove that such a point exists.
- **Time left.** The old plan ran at about 760 solver calls an hour here and had 258 depth-3 subtrees
  not started, of 400 to 3,000 calls each: one to eight weeks on 4 cores, not the "day or more" that
  this file said before. The new one is estimated at 100 to 200 core-hours or more for cases 4 and 5.
  Neither estimate is firm.
- Resume: `codegree_cubes.py run WORKDIR CHECKER SPLITTER` (commands in the docstring); the records
  behind the manifest are kept outside the repo.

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
  refuted (27, 27 and 358,592 conflicts) and 3 were undecided at 1,500,000. (Corrected
  2027-01-01: finishing this way would take weeks, see "n = 14 by the largest codegree".)
- Resume: `python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py run WORKDIR ./lrat_check
  --budget 1500000 --timeout 900 --retry-open --jobs 4 --max-depth 10 --first 12,44,52,48,32`,
  then `manifest WORKDIR OUT.json 10` and `check-manifest OUT.json`.

## How it was checked

- `uv run python problems/hypergraph_ramsey_k4e_k5/verify_upper.py`: the certificate for n = 15 and its
  controls. Good: a certificate for n = 40. Bad: the n = 40 matrices for n = 16, two blocks left out, a flag
  left out, repeated, not good or with another sigma, a float, a boolean, a short row, a negative
  multiplier, a fractional q, a block that needs 9 points, n = 6, no blocks, an extra key, a
  truncated file. Python 3 only, no packages.
- `python problems/hypergraph_ramsey_k4e_k5/upper_search.py 15 OUT.json` (numpy 2.5.3, gcc): makes
  such a certificate in 29 minutes on 4 cores. Threads change the last digits, so the file differs from run to run.
- `python problems/hypergraph_ramsey_k4e_k5/codegree_cubes.py check-manifest` (no solver): the 18 cases,
  the formula hashes and the trees are complete as listed.
- `uv run pytest problems/hypergraph_ramsey_k4e_k5/test_upper.py problems/hypergraph_ramsey_k4e_k5/test_codegree_cubes.py`:
  the checks above, and that the codegree cases lose no known 13-point colouring.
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

### Review by account D, 2027-01-01 (the upper bound R <= 15: the argument above, upper15_certificate.json and verify_upper.py)

Reviewer: account D on `claude-fable-5-2`, with no helper. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new. It covers the claim `r_le_15` only: not the lower bound, and nothing about 14 points, which is not decided.

Commit read: 8b29b687ea7bb4c68b476cf6b65779839137d606, which is the `reviewed_commit`. The folder has no PROOF.md; what was read is the section "The upper bound R <= 15" of this file, `upper15_certificate.json`, `verify_upper.py` and `test_upper.py` at that commit. None of them is changed by this review. No receipt: the status stays `partial`.

**Verdict: the argument holds, and a second checker written by the reviewer accepts the certificate.** No error and no gap was found.

*The argument, derived again by hand.*

| Step | What was derived |
| --- | --- |
| The vector v | For a good colouring c of n points and an ordered s-tuple theta that carries sigma, every x-set A away from theta gives a good colouring of m points that starts with sigma, so it is one of the flags: the entries of v are whole numbers with sum T = C(n - s, x). This is why a flag that occurs and is not listed must be refused. |
| Step 1 | v'(R'R)v = (Rv)'(Rv) >= 0. |
| Step 2 (integrality) | With u = a.v, v'Kv = 2T^2 u^2 - 2(2q + 1)T u (1.v) + 2q(q + 1)(1.v)^2 = 2T^2 (u - q)(u - q - 1), using 1.v = T. For whole numbers a and q, u is a whole number, and (u - q)(u - q - 1) is a product of two neighbouring whole numbers, so it is >= 0. The step needs a and q to be whole numbers and the multiplier to be >= 0; both checkers refuse a certificate without this. K depends on n through T. |
| Step 3 (the weight) | v'Yv is the sum of Y[f(A), f(B)] over the ordered pairs (A, B), with A = B and overlapping pairs included. Theta, A and B together have t points, s + x <= t <= s + 2x = 2m - s <= 7, and a set of t points lies in exactly C(n - t, 7 - t) sets of 7 points. So the sum of v'Yv over all theta is the sum over the 7-sets S of the sum, over the triples (theta, A, B) inside S, of Y[f(A), f(B)]/C(n - t, 7 - t). Theta that do not carry sigma add nothing on either side. |
| Step 4 | F(H) is defined by H alone and is the same for isomorphic H, and c restricted to a 7-set is good. So if the sum of F over the blocks is negative at every good colouring of 7 points, the sum of step 3 is < 0 and >= 0 at once. Multiplying F by the least common multiple of the numbers C(n - t, 7 - t) does not change its sign. |
| From 15 points to the statement | A good colouring of more than 15 points restricts to one of 15 points, so none exists for n >= 15, which is R <= 15 for the definition in STATEMENT.md (at most 2 red triples on every 4 points, a red triple on every 5). The certificate itself is for n = 15 only: with n = 16 in its place it is refused (692 values >= 0 in the reviewer's checker), and this is no objection. |

*verify_upper.py, read line by line.* `canonical` can only give two names to one class, never one name to two classes, because each name is the bit mask of a renaming of the colouring; and a class split in two would only be tested twice. `good_colourings` extends every class by one point in all ways and tests each result, and every good colouring of k + 1 points restricts to a good one of k points, so no class is missed. In `Block`, the sum over the symmetries of sigma is the sum over all ordered s-tuples that carry sigma, grouped by the set of their points: it is the same sum as in step 3. `value` adds the entries of Y with the weights of step 3, as whole numbers. The reviewer found no place where it computes something else than F.

*The second checker* (`docs/review-d/hypergraph_ramsey_k4e_k5_fable_second_checker.py`; it shares no code with verify_upper.py, imports nothing from `problems/`, and reads the certificate as data). It differs from verify_upper.py in these ways: the name of a class is the least bit mask over all k! renamings, so two colourings have one name exactly if they are isomorphic; the list of classes is controlled by a count (for k <= 6 the number of good colourings with named points, counted over all 2^C(k,3) colourings, equals the sum of k!/|Aut| over the classes, and for k = 7 the sum of 7!/|Aut| equals the sum over the classes C of 6 points of (6!/|Aut C|) times the number of good extensions of C); and F is computed from the definition, over every ordered s-tuple theta, with no use of the symmetries of sigma. Numpy is used for bit masks, indices and counts only; every product with an entry of Y is made with Python integers.

| What | Result |
| --- | --- |
| Classes of good colourings on 3, 4, 5, 6, 7 points | 2, 3, 10, 92, 5,353, the numbers of verify_upper.py; 23,882,728 good colourings of 7 named points, and the count above agrees |
| The certificate | 13 blocks with 5, 94, 47, 231, 173, 132, 94, 127, 94, 95, 72, 124, 164 flags and 772 inequalities of step 2 |
| F at n = 15 | negative at all 5,353 classes; the greatest value, times 45,045, is -72,809,296,560, the same number that verify_upper.py prints |
| The identity of step 3 on a real colouring | for the 13-point colouring of result.json, n = 13 and the blocks 0, 1, 2, 3: the sum over theta of v'Yv, from the vectors v, equals the sum of F over the 1,716 sets of 7 points (20,730,112; 326,388,808,824; 26,911,012,752; 647,809,909,656), and v'Kv = 2T^2 (a.v - q)(a.v - q - 1) for every inequality of these blocks. The blocks 4 to 12 were not run in this part. |
| n = 14 and n = 16 in place of 15 | refused: 2,276 and 692 values >= 0 |
| Run time | about 3 minutes |

*Wrong certificates of the reviewer.* verify_upper.py refused all 15: n = 14; n = 16; the inequalities of block 9 removed; all inequalities removed; a negative multiplier; a flag removed; a float in R; only the blocks with s = 5; block 12 left out; sigma of one block changed; R of block 5 halved; q + 1/2 as a string; a vector a that is too short; a flag that is not good; the file cut off. The second checker was given four of them and refused each: all inequalities removed (2,318 values >= 0), those of block 9 removed (1,437), block 12 left out (664), a flag removed in block 1 ("a flag that occurs is not listed"). So the inequalities of step 2 are needed, as this file says.

*Not checked.* The sentence that the count 5,802 of Lidický and Pfender is reproduced "counting blow-ups"; their paper was not opened by the reviewer, so "the bound in the literature is 16" was not compared with it either. `upper_search.py`, which found the certificate, was not read: the proof does not depend on it. The lower bound, `verify.py` and everything about 14 points are outside this review. `test_upper.py` was read and not run by itself (it runs in CI).

## Dead ends

- 2027-01-01, n = 14: cubes on the coloured types of 6 or 7 points (anchors) and on the codegrees of one
  point were not refuted within 100,000 to 2 million conflicts; solver options (stabilisation,
  chronological backtracking, probing, vivification) changed little; solving the 1,606 link graphs
  incrementally was about 25 times slower than from scratch.
- 2027-01-01, n = 14, the relaxation with all degrees at most 18, or at most 20, added: still feasible.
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
