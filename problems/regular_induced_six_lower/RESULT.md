# Result: Graphs with no regular induced subgraph on six vertices: lower bounds for N_6 and N_{>=6}

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No new bound. The lower bounds stay N_6 >= 28 and N_{>=6} >= 21. What this problem adds is
a record of candidate classes that contain no graph of R_6(28) or R_{>=6}(21):

1. **Reproduction.** The 8 order-27 graphs in McKay's sample `regsub_eq6.27some.g6`
   (`known_r6_27.g6`) are in R_6(27). Their complements, also in R_6(27), are the other 8 of
   Dyson-McKay's 16. Checked by verify.py over all C(27,6) 6-sets.
2. **Proved by independently checked certificates** (CaDiCaL 1.7.3 LRAT proofs, accepted by
   drat-trim's `lrat-check`, an established checker, on the CNF verify.py builds; also by
   verify.py's own checker; see `drat_trim_lrat_check.log`):
   - No graph in R_6(28) contains C_5[C_5] as an induced subgraph
     (`proofs/c5c5_plus3_n28.lrat.gz`).
   - No graph in R_6(28) contains C_5[C_5] minus a vertex as an induced subgraph. C_5[C_5]
     is vertex-transitive, so one base covers every vertex
     (`proofs/c5c5_minus1_plus4_n28.lrat.gz`).
   - None of the 16 known order-27 witnesses extends to R_6(28) by one vertex
     (`proofs/known27_*_plus1.lrat.gz`, the 8 sample graphs; complements by symmetry). This
     also follows from the first item, since every witness contains C_5[C_5] induced (as
     Dyson and McKay state). It reproduces their statement that the witnesses do not extend.
3. **CaDiCaL UNSAT without a checked certificate (computational evidence only):**
   - No graph in R_6(28) contains C_5[C_5] minus 2 vertices (all 4 orbits of vertex pairs
     under D_5 wr D_5) or minus 3 vertices (all 8 orbits of triples) as an induced
     subgraph. So every 22-, 23-, 24- and 25-vertex induced subgraph of C_5[C_5] is excluded
     from R_6(28), the last two with certificates.
   - For each of the 8 sample witnesses G and each vertex v, no graph in R_6(28) contains
     G - v as an induced subgraph (216 instances; with complements, all 16 witnesses).
   - No graph in R_6(28) contains, as an induced subgraph, any Cayley graph of Z_25 or
     Z_5 x Z_5 that lies in R_6(25) (28 connection sets).
4. **Cayley graphs (exhaustive enumeration, cayley.c):** no Cayley graph of any group of
   order 26 (Z_26, D_13), 27 (all 5 groups) or 28 (all 4 groups: Z_28, Z_14 x Z_2, D_14,
   Dic_7) lies in R_6. Order 21 (Z_21, Z_7 : Z_3) has none in R_6, so none in R_{>=6}.
   Calibration: among the groups screened (cyclic groups of orders 16 to 28, plus every group
   of orders 21 and 25 to 28), Cayley graphs in R_6 occur only at order 17 (Z_17: 6
   connection sets) and order 25 (Z_25: 4; Z_5 x Z_5: 24, mask 125 being C_5[C_5]).

## How it was checked

All runs on 2026-12-21, 4 shared cores, gcc, Python 3.13, CaDiCaL 1.7.3 (`/usr/bin/cadical`).

- `python3 problems/regular_induced_six_lower/verify.py`: re-checks the 8 witnesses and
  rebuilds each refutation's CNF with its own code, then checks the LRAT proof by unit
  propagation over the given hints. A clause is written only for an assignment that makes some
  6-set regular, so each clause holds in every graph of R_6(28) containing the base. The empty
  clause therefore proves the base is excluded, whatever the clause order. About 17 s.
- drat-trim check (2026-12-21): for each of the 10 refutations in `result.json`, verify.py's own
  `build_cnf` clause list was written as DIMACS in that order (the order the proofs' clause ids
  refer to), the proof gunzipped, and `nice -n 10 timeout 3600 lrat-check X.cnf X.lrat` run with
  drat-trim's `lrat-check` (github.com/marijnheule/drat-trim, commit 2e3b2dc, built by its
  Makefile; an established checker): `c VERIFIED` for all 10, 0.17 s for C_5[C_5] + 3, 0.54 s for
  C_5[C_5] - v + 4, about 0.02 s each for the witness extensions. CNF and proof SHA-256 values
  are in `drat_trim_lrat_check.log`. cake_lpr was not run.
- Cayley screen: `python3 problems/regular_induced_six_lower/search.py cayley ORDER 6`
  for ORDER 16..28 (order 28: 14.6 s, D_14 has 2^21 connection sets; all orders together
  under a minute). The groups are built in search.py (GROUPS) and tested for closure in
  test_problem.py. Only 6-sets through vertex 0 are tested, which is enough because Cayley
  graphs are vertex-transitive.
- C_5[C_5] + 3: `search.py c5c5cnf 3 X.cnf` (78 variables, 172,000 clauses), then
  `cadical -q --lrat=true --binary=false X.cnf X.lrat` (UNSAT, 1.0 s; 571 KB proof).
  Control: `c5c5cnf 2` is SAT in 0.04 s.
- C_5[C_5] - v + 4: `G=$(search.py c5c5minus)`, `search.py basecnf "$G" 28 X.cnf` (102
  variables, 397,244 clauses), UNSAT in 5.1 s, 3.7 MB proof. Control: the same base with 3
  free vertices (order 27) is SAT.
- C_5[C_5] minus a pair: `search.py c5c5minus 0 1` (and `0 2`, `0 5`, `0 10`), `basecnf`
  with order 28 (125 variables, about 767,000 clauses), UNSAT in 25, 30, 29, 30 s.
- C_5[C_5] minus a triple: orbits (0,1,2), (0,1,3), (0,1,5), (0,1,10), (0,2,5), (0,2,10),
  (0,5,10), (0,5,15) (computed by union-find under generators of D_5 wr D_5), 147 variables,
  about 1.31 million clauses, UNSAT in 98, 99, 126, 149, 150, 132, 216, 179 s.
- Witness deletions: `search.py sweep 1` (216 instances, all UNSAT, 8.5 min);
  `search.py sweep 0` (8 one-vertex extensions, all UNSAT, 4 s).
- Cayley bases: `search.py cayleybase 25 3` (28 instances, all UNSAT, 2 min 10 s).

## Review

Not reviewed.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The constructions were checked again by
separately written code, `docs/review-d/second_checks.py`. It checks N_6 >= 28 only: all 296,010
six-sets of each of the eight graphs. It also refuses a damaged copy of each. The three statements
that rest on LRAT proofs were not checked again. This is not a review of the statement or of the
literature check.

### Audit note by account D, 2027-01-01: why the formula says what the claim says

Account A's audit of 2027-01-01 found that no other model had read why the formula behind this folder's solver claims says the same as the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4B). Correctness only; novelty is not judged, and this is not a review of the statement or of the literature check. No file of the folder other than this one is changed. **Result: the formula is sound, and it is the one in the log of the proof check.**

- *Read and derived by the reviewer* (`build_cnf` in verify.py). The base graph is on the vertices 0 to m - 1 and one variable stands for each pair with an end among the free vertices m to n - 1. For every 6-set with a free vertex and every assignment of its free pairs under which the 6-set induces a regular graph, one clause forbids that assignment. So every graph on n vertices with the base induced on 0 to m - 1 and no regular induced subgraph on 6 vertices satisfies every clause; the 6-sets inside the base give no clause, which only leaves clauses out. The table of patterns is reused for 6-sets with the same number of free vertices and the same base pairs; this is right because the free vertices are the largest ones, so the places of the free pairs are the same. No symmetry clause and no auxiliary variable. "One deleted vertex of C_5[C_5] covers all" uses that C_5[C_5] is vertex-transitive (translations in both coordinates).
- *Computed by the reviewer* (`solver_formulas_fable_own.py`, part 3, own graph6 reader): each of the eight recorded graphs of order 27 has no regular 6-set; with its first 23 vertices as the base the formula is true at the graph, and false at every tested graph with one pair changed that has a regular 6-set (five or more for each graph).
- *By the helper, whose program the reviewer ran again* (exit code 0): a separate builder gives for all ten refutations the CNF hashes of drat_trim_lrat_check.log; on 43 small bases and every assignment the formula holds exactly when no 6-set with a free vertex is regular; the 25 translations are automorphisms and the stored base on 24 vertices is C_5[C_5] without one vertex.
- *Points for the author.* (1) These ten proofs are not in proofs/manifest.json, so cake_lpr does not cover them; verify.py replays them itself by unit propagation, and the established checker is the drat-trim log, made outside CI. (2) Three arguments in this file were read by the helper only and no claim uses them: the orbits of pairs and triples under D_5 wr D_5, "only 6-sets through vertex 0" in the screen of Cayley graphs, and "every witness contains C_5[C_5]" quoted from Dyson and McKay.
- *Not checked:* the drat-trim run; `check_lrat` in verify.py was read by the helper, not by the reviewer.

### Audit note by account D, 2027-01-01: the orbit arguments and the screen of Cayley graphs

Auditor: account D on `claude-fable-5-2`, one session, no helper. Checkout at commit `799ec61fb84a0d8a460238688778737b5f25c25d` (`git rev-parse HEAD` when the work began); `git status` shows no change in this folder, so the folder is as at that commit. During the audit the checkout was moved, not by me, to `21cbd8160afa1ba4f96b078c95da919aff938193`; `git diff` between the two commits is empty for this folder, so it is the same at both. Correctness only. Nothing in the folder is changed. **Result: no orbit argument loses a case, and the screen is complete for what RESULT.md says. One claim uses an orbit argument (vertex-transitivity of C_5[C_5]); it holds.**

**What the texts need from the item.**
- Claim `no_c5c5_minus_vertex_in_r6_28` needs: the recorded base on 24 vertices is C_5[C_5] without a vertex, and all 25 graphs C_5[C_5] - v are isomorphic.
- Outcome 3 of this file (not in claims.toml) needs: every pair and every triple of vertices of C_5[C_5] can be moved by an automorphism to one of the 4 and 8 listed sets; a statement for a base also holds for its complement.
- Outcome 4 (not in claims.toml) needs: the list of groups is complete for the orders it names; every inverse-closed connection set without the identity is tried; a Cayley graph with a regular 6-set has one through vertex 0.

**Read line by line:** cayley.c (53 lines); search.py, lines 1 to 160 (groups, `class_table`, `cayley_screen`, graph6) and `c5c5`, `sweep_known`, `main`; RESULT.md; claims.toml; result.json (as a record); test_problem.py; the session note of 2026-12-21. Not read again: `write_cnf`, `build_cnf` and `check_lrat` (subject of the earlier note).

**Re-derived.**
1. *Vertex-transitivity.* In C_5[C_5] on the vertices 5a + b, adjacency depends only on a - a' and b - b' (mod 5). So the 25 translations are automorphisms and act transitively. Any C_5[C_5] - v is therefore isomorphic to C_5[C_5] - 24, which is the recorded base.
2. *Orbits lose nothing.* If s is an automorphism of C and D a set of vertices, C - D and C - s(D) are isomorphic. So one representative for each orbit of any group of automorphisms is enough. Too few orbits could only come from a map that is not an automorphism, or from a listed set standing for an orbit it is not in.
3. *Complements.* A 6-set is regular in G iff it is regular in the complement of G. So if no graph of R_6(28) contains H induced, none contains the complement of H.
4. *Vertex 0 is enough.* With g_i ~ g_j iff g_i^-1 g_j in S, left multiplication by any x keeps adjacency, and x = g_0 g_i^-1 sends g_i to g_0. A regular 6-set is moved to a regular 6-set through vertex 0. cayley.c builds exactly this graph: `cls[i][j]` is the class of g_i^-1 g_j, symmetric because a class holds g and g^-1.
5. *All connection sets.* S must be a union of classes {g, g^-1}, g not the identity; cayley.c runs `mask` over all 2^k unions. k <= 21, so `1ULL << k` and the 64-bit masks are safe; n <= 28 < 64. `has6` runs over all 5-subsets of 1..n-1 in increasing order. `is_reg` compares the degrees inside the set. `mask >> cls[i][j] & 1` parses as `(mask >> cls[i][j]) & 1`, and the diagonal (-1) is skipped.
6. *The four groups of order 28.* The Sylow 7-subgroup is normal (the number of them divides 4 and is 1 mod 7). A group of order 4 acts on Z_7 through a map into Aut(Z_7) = Z_6 with image of order 1 or 2. Z_4: Z_28 or Dic_7. Z_2 x Z_2: Z_14 x Z_2 or D_14 (the non-trivial maps differ by an automorphism of Z_2 x Z_2). That the numbers of groups of orders 21, 25, 26, 27 are 2, 2, 2, 5 is standard (orders pq with p | q - 1, p^2, p^3) and was not derived here.

**Computed** (`regular_induced_six_lower_audit_fable_own.py` with `regular_induced_six_lower_audit_fable_own.c`, `uv run --no-sync python`, 98 s, exit 0; log beside them).
- *C_5[C_5].* Built from the definition of the lexicographic product; equal to `search.c5c5()` and `verify.lex_c5c5()`; the recorded base of `proofs/c5c5_minus1_plus4_n28.lrat.gz` is exactly C_5[C_5] - 24; for each v a translation that is an automorphism sends v to 24.
- *Orbits.* Four generators of D_5 wr D_5 (outer rotation and reflection, rotation and reflection of block 0) are automorphisms. Union-find gives 1 orbit of vertices, 4 orbits of pairs (sizes 25, 25, 125, 125) and 8 orbits of triples (25, 25, 250, 250, 250, 250, 625, 625). The 4 and 8 sets of RESULT.md lie one in each orbit. Without using any automorphism: each of the 300 and 2,300 graphs C_5[C_5] - D is isomorphic (networkx VF2) to the graph of a listed set, the class sizes equal the orbit sizes, and the listed graphs are pairwise non-isomorphic, so 4 and 8 are also the numbers of isomorphism types. Planted: with the last listed set left out, 125 pairs and 625 triples are covered by nothing; a transposition (0 5) added as a generator is refused by the automorphism test (it would merge the 4 orbits of pairs into 1).
- *The 8 recorded graphs.* Each contains exactly one induced C_5[C_5], on the vertices 1 to 25 (all 351 subsets of 25 vertices tested; the structural test agrees with VF2 on 200 relabellings, their 2-switches and 300 circulants). The 8 graphs and their 8 complements are pairwise non-isomorphic (edge counts 173 to 178). The bases of refutations 3 to 10 are these 8 graphs.
- *Groups.* All 23 groups of `search.GROUPS` satisfy every group axiom (associativity on every triple) and have the stated order. Each has the same invariants (abelian, order of the centre, numbers of elements of each order) as a group I built in another way (affine maps x -> ux + c for D_13, D_14, Z_7:Z_3, Z_9:Z_3; unitriangular matrices mod 3; a subgroup of GL_2(29) for Dic_7), and the groups of one order differ pairwise. For these orders the invariants fix the group.
- *The screen.* My program takes multiplication tables of my groups, finds the classes itself and tests every 6-set (`full`), or only those through vertex 0 (`v0`). The folder's cayley.c was compiled unchanged into my folder and fed the folder's tables. For all 23 groups (2,757,120 connection sets) the three counts agree: 6 for Z_17, 4 for Z_25, 24 for Z_5 x Z_5, 0 for every other group, so 0 for orders 21, 26, 27, 28 (D_14: 2,097,152 sets, 11 s mine, 8 s cayley.c). The numbers of classes equal (n - 1 + number of involutions)/2. The passing graphs of the two programs are isomorphic, and have no regular 6-set by `verify.check_r6` and by my own Python loop. Planted: testing only the 6-sets through vertices 0, 1, 2, 3 lets 138 sets pass for Z_17 (right: 6), 452 for Z_20 (right: 0), 1,562 for Z_25 (right: 4); with vertex 0 joined to every vertex (not vertex-transitive) the test through vertex 0 lets 179 pass for Z_17 where the full test lets 6 pass, so the reduction is not harmless in general and my comparison can see it fail.
- `regular_induced_six_lower_order25_classes.py` (1 s): all 28 Cayley graphs of order 25 in R_6 (4 of Z_25, 24 of Z_5 x Z_5) are isomorphic to C_5[C_5].

**Not checked.** Any LRAT proof or solver answer. The 216 deletions of a vertex from a witness and the runs on pairs and triples (only the lists of cases were checked, not the formulas or the answers). That the 8 graphs and their complements are the 16 graphs of Dyson and McKay. Mode `g` of cayley.c beyond reading it and three runs (no statement uses it).

**Points.**
1. No error found.
2. The union-find that gave "4 orbits of pairs, 8 orbits of triples" is not in the folder; RESULT.md only reports it. It is reproduced by my program.
3. `class_table` asserts associativity only when the first and the third factor are among the first six elements, and test_problem.py tests only closure and order. A wrong multiplication rule could pass both. The rules are right (every triple checked here).
4. Outcome 4 says "mask 125 being C_5[C_5]". In fact all 28 passing connection sets of order 25 give C_5[C_5]. So the third bullet of Outcome 3 ("any Cayley graph of Z_25 or Z_5 x Z_5 that lies in R_6(25) (28 connection sets)", uncertified) is the first certified statement of Outcome 2, 28 times, and adds no new base. The session's "next question" about "a different order-25 member" cannot be answered from Cayley graphs.
5. "This also follows from the first item, since every witness contains C_5[C_5] induced": true for the 8 recorded graphs by my test, not only by citation.
6. None of the 6 graphs of Z_17 in R_6 is in R_{>=6} (mode `g`: 0 pass). Nothing in the folder says otherwise.
7. cayley.c and `search.py cayley` print only the first three passing masks per group; the counts above are the full lists.

**What the claims rest on.**
- `no_c5c5_minus_vertex_in_r6_28`: the step "one deleted vertex covers all" rests on (a) an argument I re-derived and (b) a program I wrote and ran. The rest of that claim (formula, proof) is as in the earlier note.
- `n6_lower`, `no_c5c5_in_r6_28`, `recorded_witnesses_do_not_extend`: use no orbit argument and no Cayley screen.
- No claim in claims.toml rests on the orbits of pairs and triples or on the Cayley screen; claims.toml says so. As statements of RESULT.md: the lists of cases (4 pairs, 8 triples, the groups, the connection sets, vertex 0) rest on (a) and (b); the Cayley counts now rest on two programs that agree; the UNSAT answers for pairs, triples and deletions rest on (c), solver runs without a certificate that I did not repeat.

*How this audit was run.* A separate session on `claude-fable-5-2`, which reported that id itself, worked alone from the files and wrote the note above; it changed nothing in the repository. The session of account D that kept the branch only pasted the note and copied the auditor's main program here: `docs/review-d/regular_induced_six_lower_audit_fable_own.c`, `docs/review-d/regular_induced_six_lower_audit_fable_own.py`. Other programs and logs that the note names stayed in the auditor's output folder and are not in the repository.

## Dead ends

- Simulated annealing from random graphs (`regsa.c`, cost = regular 6-sets, random edge
  flips) does not reach R_6 even at order 24: best 24 regular 6-sets at n = 24 (2 restarts,
  400,000 flips, 104 s) and 7 at n = 26 (189 s). Order 25 has Cayley members, so the search
  is too weak for order 28; it was not run there.
- R_{>=6}: the same annealer, with cost = regular sets of 6 to 8 vertices and an exhaustive
  check of every size at cost 0, finds a member of R_{>=6}(19) in 82 s (stored as a good
  control). It stalls at cost 3 for n = 20 (300,000 flips, 182 s) and cost 2 for n = 21
  (500,000 flips, 371 s, best 2, final 5). Dyson-McKay's collection of 4.9 x 10^7 order-20
  graphs does not extend either.
- Every candidate class listed in the Outcome is a dead end for R_6(28). By complementation
  each statement also holds for the complement of the base: for example, no graph in R_6(28)
  contains the complement of C_5[C_5] induced.
- Not tried: one-vertex extensions of the order-20 graphs of R_{>=6} (the 10^6-graph sample
  and the Zenodo files could not be downloaded here: the hosts are refused by this machine's
  proxy); Cayley graphs of groups of order 24 other than Z_24; SAT for R_{>=6}(21) from scratch.
