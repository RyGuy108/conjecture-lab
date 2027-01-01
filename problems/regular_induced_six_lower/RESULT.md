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
