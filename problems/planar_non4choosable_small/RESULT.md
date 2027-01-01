# Result: Smallest planar graph that is not 4-choosable (beat Mirzakhani's 63)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No graph below 63 vertices was found; the record 27 <= N <= 63 stands. Four things are
recorded:

1. **Reproduction of N <= 63.** `result.json` holds a planar graph with 63 vertices and 183 edges (a
   sphere triangulation) and a 4-list assignment without a list colouring, with an independent
   checker. Apex 0 has list {1,2,3,4}; for each apex colour c the 17-vertex block
   `scenario_blocks[c]` has no list colouring once the apex's neighbours lose c. It is built from
   four copies of Mirzakhani's block, but **it is not her graph**. Compared on 2026-12-23 with the
   figure on page 4 of a preprint scan of her paper (`docs/review-d/planar_mirzakhani_page4.py`):
   - Same: 63 vertices, 183 edges, an apex of degree 42 with four blocks round it, consecutive blocks
     sharing one edge. Each of her blocks, with its lists, equals each of ours up to renaming colours
     (her apex list is 2345).
   - Different: the graphs are not isomorphic, even without the lists. In her figure two blocks share
     the far side of a side square; in our record they share an edge at a corner of the inner square.
     Degrees: hers has 40 vertices of degree 4, 6 of degree 6, 16 of degree 8 and the apex; ours has
     46, 3, 10, then 3 of degree 14 and the apex.
   - Her graph with her lists, typed in from the figure, is the control
     `controls/verify/good/mirzakhani_1996_page4.json`, and verify.py accepts it. `result.json` was not
     changed. Until 2026-12-23 this item was called an exact reproduction of her graph; that was wrong.

   Mirzakhani (p. 5) credits Roya Beheshti for the step from 81 to 69 vertices, and Beheshti,
   M. Mahdian and M. R. Salavatipour, who independently reduced the number to 63.
2. **Negative result in one family (computational, exhaustive).** In Mirzakhani's apex scheme
   (four forcing disks round the apex, consecutive disks sharing at most one edge of the apex's
   link, n >= 1 + sum of disk sizes - 6), beating 63 needs a forcing disk ("gadget") with at
   most 16 vertices. No gadget with at most 16 vertices exists among polygon dissections with
   one hub (a vertex joined to every corner) in each face of size >= 4, boundary lists = the
   4-colour palette minus one colour, hub lists = the whole palette: all 2,143 such disks up to
   symmetry (boundary sizes 4 to 15) were rejected. The same search at 17 vertices finds exactly
   one gadget, Mirzakhani's block (boundary 12-cycle, a central hub in a square, four side hubs).
3. **Negative result for all near-triangulated disks (computational, exhaustive; 2026-12-20).**
   No forcing disk with at most 16 vertices exists among disks whose boundary is a cycle (every
   boundary vertex adjacent to the apex) and whose inner faces are all triangles, in the same
   palette model (boundary lists = palette minus one colour, interior lists = the whole palette),
   with no restriction on how interior vertices are joined. This contains the family of item 2.
   Every such disk Q is G - z for a sphere triangulation G = Q + z; a smallest gadget has no
   boundary vertex of degree <= 2 and no interior vertex of degree <= 3 in Q (that vertex can be
   coloured last and deleted, leaving a smaller near-triangulated disk), so G has minimum degree
   >= 4 apart from z. A boundary of length 3 never works: Q has a 4-colouring (four colour
   theorem), it gives the boundary triangle three distinct colours, and some permutation of the palette (Hall's theorem, lists of
   size 3 on 3 vertices) moves all three off their forbidden colours. So it suffices to test every
   vertex of every triangulation with minimum degree 4 on at most 17 vertices (plantri -m4):
   6 to 15 vertices: 1 + 1 + 2 + 5 + 12 + 34 + 130 + 525 + 2,472 + 12,400 graphs; 16 vertices:
   65,619 graphs (1,049,904 disks); 17 vertices: 357,504 graphs (6,077,568 disks). None is a gadget.
   Positive controls: the same program finds Mirzakhani's block when given it, with its
   forbidding pattern up to symmetry, and finds the same block (checked isomorphic) among
   plantri's 18-vertex triangulations when only apexes of degree 12 are tested (that run was
   stopped after 10 of its 30 parts, once the block was found).

4. **Negative result for any lists (computational, exhaustive; 2026-12-23, reviewed the same day, see Review).**
   Dropping the palette model: no near-triangulated forcing disk with at most 16 vertices exists
   for any list assignment (apex precoloured, every other vertex a 4-list of arbitrary colours).
   Any forcing disk whose boundary is the apex's link can be completed to a near-triangulated one
   by adding edges inside its faces, which only removes colourings, so inside the apex scheme of
   item 2 every forcing disk has at least 17 vertices and the scheme cannot give fewer than
   1 + 4*17 - 6 = 63 vertices. Method, for every pair (G, z) of item 3's
   reduction (every vertex of every plantri -m4 triangulation on 6 to 17 vertices: 7,357,033
   pairs) and also every degree-3 apex (boundary length 3; every plantri triangulation on 5 to 17
   vertices whose other degrees are >= 4: 4,471,026 pairs; the palette argument for length 3 does
   not apply to general lists):
   - `ns_disk.c` looks for a Combinatorial Nullstellensatz certificate: a nonzero coefficient of
     a monomial with exponent 0 at z and <= 3 elsewhere in the graph polynomial of G, which proves
     G colourable from every list assignment with |L(z)| = 1 and |L(v)| = 4 (Alon). Coefficients
     are computed from the proper 4-colourings of Q with the Karasev-Petrov / Lason formula, modulo
     the prime 2^61 - 1 (a nonzero residue proves a nonzero coefficient). All but 19 pairs got a
     certificate (table: `gadget_search/ns_summary.txt`).
   - The 19 uncertified pairs (`gadget_search/ns_uncertified.txt`: 4 pairs with 15-vertex disks,
     all one disk up to isomorphism, and 15 pairs with 16-vertex disks, 10 distinct disks up to
     isomorphism; 11 distinct disks in all) were each decided exactly by `hubsat.py`: colour the high-degree
     vertices D first; every other vertex has list size equal to its degree and Q - D is a union of
     triangles (plus single vertices), so by the degree-choosability theorem (Erdos-Rubin-Taylor,
     Borodin) a triangle stays uncolourable only if its three reduced lists are one 2-set;
     `tri_lemma.py` checks that each triangle shape that occurs then blocks at most one pattern on
     its hubs; a SAT model (python-sat, CaDiCaL) of hub lists over as many colours as hub list
     places, with one clause per hub colouring, is unsatisfiable for all 19. Not proof-logged.
   Controls: Mirzakhani's block gets no certificate at its apex (as it must, being a gadget), and
   hubsat.py finds a bad list assignment for it; ns_disk.c agrees with an exact polynomial
   expansion (`ns_brute.py`) on every triangulation with 5 to 9 vertices; the plantri counts match
   the published ones. The 2026-12-23 searches found no earlier source. Account D redid every
   pair with separate code (see Review).

The block (local labels, `search.py`): boundary 12-cycle 0..11, central hub 12 joined to
0, 3, 6, 9; side hubs 13..16 in the quadrilaterals (0,1,2,3), (3,4,5,6), (6,7,8,9), (9,10,11,0).
With palette {a,b,c,d} indexed 0..3, boundary vertex i forbids colour f(i) for
f = 0 2 3 1 3 0 2 0 1 3 1 2. This forbidding pattern is the only one up to permuting the
palette (all 24 solutions found by `gadget_search/gadget2all.c`).

## How it was checked

- `uv run python problems/planar_non4choosable_small/verify.py` (exit 0, under 1 s). It checks
  that every list has 4 distinct integers; that the faces form a triangulation of the sphere
  (each directed edge in exactly one face and its reverse in another, the faces round every
  vertex form one cycle, V - E + F = 2), so the graph is planar; and, for each apex colour c,
  that the block has no proper list colouring with c removed from the apex's neighbours, by
  exhaustive backtracking. It shares no code with search.py.
- Controls in `controls/verify/`: the recorded graph and a relabelled copy (good); a list
  changed, a 3-list, a non-integer colour, a face missing, a face flipped, a block truncated, a
  block containing the apex, a scenario missing (bad, all rejected).
- `uv run python problems/planar_non4choosable_small/search.py` rebuilds result.json byte for
  byte.
- Family search: `cd gadget_search && sh run_family1.sh` (dissect.py enumerates the disks up
  to dihedral symmetry, dropping disks with a boundary vertex of degree 2, which can always be
  coloured last; gadget.c enumerates the boundary colourings of each disk that extend to the
  hubs and searches for a forbidding pattern f hit by all of them, with palette symmetry
  breaking and a counting bound). Counts by boundary size m, all rejected: m = 4: 1, 5: 1,
  6: 2, 7: 3, 8: 8, 9: 18, 10: 57, 11: 173, 12: 603, 13: 1004, 14: 272, 15: 1, 16: 0
  (2,143 in all; about 2 CPU-hours, most of it m = 13 and 14). `sh run_family1.sh 17` finds
  Mirzakhani's block at m = 12, a positive control.

- Any-list search (session `sessions/2026-12-23-any-lists-nullstellensatz.md`):
  `cd gadget_search && PLANTRI=/path/to/plantri sh run_ns.sh 17` (about 3.5 core-hours; plantri
  provenance and checksums in `gadget_search/PLANTRI.md`), then `python3 tri_lemma.py`.
  `uv run pytest problems/planar_non4choosable_small` runs the controls.
- Full disk search (session `sessions/2026-12-20-plantri-full-disks.md`):
  `cd gadget_search && PLANTRI=/path/to/plantri sh run_plantri.sh 17` (plantri 4.5, built with
  `gcc -O3 -o plantri plantri.c` from the public mirror github.com/mishun/plantri, commit
  09745ae; its counts 233, 1249 and 7595 for 10 to 12 vertices match the published ones).
  `tri_gadget.c` enumerates all proper 4-colourings of Q (one per palette orbit), then searches
  the forbidding pattern f lazily: it solves the hitting-set problem on a few colouring orbits,
  tests the f it finds against every colouring (f misses a palette image of a colouring exactly
  when some permutation sends each colour class off the colours f gives it), adds the orbit of a
  missed colouring and repeats. Two exact hitting-set routines are in the file: `dfs()` (vertex by
  vertex with a counting bound; used for N <= 16 and for 58 of the 60 parts at N = 17) and
  `dpll()` (clause-driven with unit propagation, the default; used for parts 13 and 27 at N = 17,
  where dfs() stalled on disks with 14 boundary vertices). Both give the same answers on N <= 16
  (N = 16 was run with each: 65,619 graphs, no gadget) and on the controls. Run time: about 8 core-minutes up to N = 16, about 1.5 core-hours for
  N = 17 (60 parts, `plantri -m4 17 r/60`). `test_problem.py::test_tri_gadget_controls` runs the positive
  control (Mirzakhani's block plus apex, written by `faces2planarcode.py`) and a negative one
  (octahedron) without plantri.

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed:
`78ab5cb43e4c464701bc0bb4132a22dbff047638`. Author: account B (Claude Opus). The argument was
re-derived by the reviewer and every computation of item 4 was redone with separate code.

**Verdict: HOLDS WITH CORRECTIONS** for item 4 (any lists) and item 1 (the 63-vertex graph).
Items 2 and 3 (the palette model) are special cases of item 4 and were not rechecked separately;
the two statements about 17 vertices in item 2 (only Mirzakhani's block in that family, its
pattern unique) were not rechecked. The corrections are to wording only: what exactly is proved,
and what "the scheme cannot go below 63" assumes. Status stays `partial`.

**What is proved, stated without "forcing disk".** Theorem: *every planar graph on at most 17
vertices has a proper colouring from any lists in which one chosen vertex z has at least one
colour and every other vertex at least four.* It is sharp: Mirzakhani's 17-vertex block plus the
apex has 18 vertices and fails. Consequence for the apex scheme: if G is planar, z has list
{1,2,3,4}, and for each colour c some set B_c of vertices cannot be coloured once z has colour c,
then each B_c has at least 17 vertices; if in addition the four sets share at most 6 vertices in
all (in Mirzakhani's graph consecutive blocks share an edge), G has at least 1 + 4*17 - 6 = 63
vertices. That overlap condition is an assumption of the scheme, not something proved; nothing
here limits constructions whose blocks overlap more, or that are not built round one vertex.

**Reduction, re-derived.** Induction on the number N of vertices, for N <= 17. A planar graph
with at least 3 vertices is a spanning subgraph of a triangulation of the sphere, and adding
edges only removes colourings, so let T be a triangulation. If some vertex v other than z has
degree at most 3, colour T - v (planar, so inside a triangulation on N - 1 vertices, done by
induction) and give v one of its four colours not used on its at most three neighbours. So every
vertex other than z has degree at least 4, and z has degree at least 3 (T is a simple
triangulation on at least 4 vertices). Hence it is enough to treat (a) every vertex z of every
triangulation with minimum degree at least 4 on 6 to 17 vertices, and (b) every z of degree 3 in
a triangulation on 5 to 17 vertices in which every other vertex has degree at least 4. These are
exactly the "m4" and "deg3" runs. The record's argument (smallest forcing disk) is this one; the
boundary-of-length-3 case is covered by (b), as it says.

**Why a nonzero residue certifies a pair.** For Q = T - z let P = prod over edges (x_u - x_v).
Alon's Combinatorial Nullstellensatz: if the coefficient of prod x_v^{e_v} in P is nonzero, with
sum e_v = deg P, then Q can be coloured from any lists with |L(v)| > e_v. With e_v <= 2 on the
neighbours of z (they may lose z's colour) and e_v <= 3 elsewhere this gives the colouring
needed. In a triangulation |E(Q)| = 3n - 3 - m (n = N - 1, m = deg z) and the caps add up to
3n - m, so e is the cap vector lowered by 3 in all: three kinds, and ns_disk.c tries all of
them. The coefficient is computed by the interpolation formula (coefficient = sum over the grid
of P(a) / prod of differences), which is Lagrange interpolation one variable at a time and holds
over every field when deg P <= sum e_v; here there is equality, which needs T to be a
triangulation. The integer coefficient reduces to the coefficient of P mod p, so a nonzero
residue mod p = 2^61 - 1 proves it nonzero. A zero residue proves nothing, which is why the 19
other pairs need a separate argument. I read ns_disk.c line by line against this: the weights,
the three kinds, the modular arithmetic and the use of all 24 colour permutations (valid because
Q contains a triangle, so every colouring uses at least 3 colours) are right. It does not check
that its input is a triangulation; plantri's output is.

**The 19 pairs.** Each disk has 3 or 4 hubs (vertices with more neighbours than colours), every
other vertex has exactly as many neighbours as colours, and the rest of the disk is four
triangles. I re-derived the two facts hubsat.py uses. (1) A triangle whose three lists have at
least 2 colours each has no colouring only if they are one and the same 2-set. (2) For hub sets
({x}, {y}, {x,y}): if (p, q) is blocked then L(a) = S + p, L(b) = S + q, L(c) = S + p + q with
p, q distinct and outside S; a second blocked pair (p', q') with p' != p would need p' in S and
then q' = p', which is excluded; so p' = p, S' = S and q' = q. For hub sets ({x,y}, {x,w},
{y,w}): the three values are distinct and outside S, so S is the intersection of the three
lists and each value is determined. So each triangle blocks at most one pattern, and hubsat.py's
model (hub lists, one pattern per triangle, one clause per hub colouring) is satisfiable
whenever a bad list assignment exists; its symmetry-breaking clauses hold after renaming colours
in order of first appearance. So UNSAT proves the disk colourable from every list assignment.

**Plantri input.** The record used plantri 4.5 from an unofficial mirror. I could not reach
McKay's site either (the host is refused from here), and used plantri 5.8 (March 2026) from the
SageMath mirror at mirrors.mit.edu, whose SHA-256
`e78a944116fec9f2c9f5e484206276cc2b0043bae803e9815f4b2683614629b8` equals the checksum recorded
in SageMath's own repository (build/pkgs/plantri/checksums.ini). Its counts for 5 to 17
vertices equal the tables in plantri-guide.txt shipped with it (all triangulations: 1, 2, 5,
14, 50, 233, 1249, 7595, 49566, 339722, 2406841, 17490241, 129664753; minimum degree 4: 1, 1,
2, 5, 12, 34, 130, 525, 2472, 12400, 65619, 357504). That plantri is complete is taken from its
authors; the counts are the only check on it here.

**Separate code and what it found** (`docs/review-d/planar_ns_check.c`,
`docs/review-d/planar_non4choosable_check.py`).
- Full rerun of both runs with my own C program, which checks from the rotation system that
  every graph is a simple triangulation of the sphere, works with the polynomial of Q on the grid
  {0,1,2} / {0,1,2,3} (a different set of colourings from ns_disk.c) and modulo 2^31 - 1: 438,705
  + 149,960,272 graphs, 7,357,033 + 4,471,026 = 11,828,059 pairs, every row of
  `gadget_search/ns_summary.txt` reproduced (graphs, pairs, pairs certified by lowering one
  vertex by 3, pairs left over), and the same 19 pairs left over, the same lines apart from the
  graph numbers (11 disks up to isomorphism). Run twice, about 50 minutes on 4 to 5 cores each.
- My C program against an exact expansion of the polynomial in Python on all 237 pairs with at
  most 10 vertices: the number of nonzero coefficients of each of the three kinds agrees pair
  by pair.
- The 19 pairs by exhaustive search, no SAT solver: every system of hub lists up to renaming
  colours, every proper hub colouring, and a search over which triangle blocks it. All 19 are
  colourable from every list assignment. The lemma is also checked by brute force over lists.
- The 19 pairs again by SAT with my own encoding (no symmetry breaking), CaDiCaL 3.1.1 with
  LRAT proofs, each proof accepted by cake_lpr (`s VERIFIED UNSAT`, 19 of 19; proofs 10 to 442
  MB, not kept; the CNFs are rebuilt by `planar_non4choosable_check.py cnf`). This answers the
  record's "not proof-logged" for the statement, with my CNFs rather than hubsat.py's.
- `hubsat.py` and `tri_lemma.py` re-run: 19 of 19 colourable, exit 0.
- Item 1: `verify.py` exit 0; controls 2 accepted, 8 rejected. My own check of result.json
  (triangulation from the triangles alone; for each apex colour the block has no colouring)
  agrees.

**Near misses of mine.** Mirzakhani's block plus apex gets no certificate from my C program (all
three kinds of coefficient vanish, as they must), my exhaustive search finds a bad list
assignment for the block, plain backtracking confirms it has no colouring, and each of its 56
single-colour changes makes the block colourable. With one colour fewer at one hub, all 72
variants of the 19 disks become bad, each confirmed by backtracking. K_{2,4} with 2-lists is
found bad and K_{2,3} good. My CNF for Mirzakhani's block is satisfiable. Planar code with one
direction of an edge removed, an edge removed, or two neighbours swapped in a rotation is
refused by my C program, as is minimum-degree-3 input in m4 mode. In result.json, replacing one
colour of any one non-apex list (62 of 62) is rejected.

**Prior art, 2026-12-23.** alphaXiv search (non-4-choosable planar graph, Mirzakhani,
precoloured vertex, Combinatorial Nullstellensatz, near-triangulation); web searches "planar
graph not 4-choosable smallest precolored vertex lists of size 4 Mirzakhani gadget 17 vertices",
"near-triangulation outer cycle lists size 3 inner lists size 4 not colorable smallest", and
"Mirzakhani 63 vertices non-4-choosable planar graph smaller / improved / lower bound" (since
June 2026); GitHub repository and code search. Nothing on precoloured-vertex bounds or on a
graph below 63. Opened: Martin, arXiv:1709.07540v3 (the construction: apex with list {1,2,3,4},
a 42-gon, blocks on 12 consecutive vertices overlapping in two). Not read at that time: Mirzakhani's
1996 paper (read later the same day, see the note below) and the full text of Kirchweger, Peitl, Seka, Szeider, "Graph Choosability
via SAT: Beyond the Nullstellensatz", AAAI 2026 (the publisher's page refuses automated access;
abstract only: a 27-vertex planar graph that is 4-choosable but not provably so by the
Nullstellensatz). So "new" here means only that these searches found no earlier source.

**Not checked.** Items 2 and 3 on their own, and the 17-vertex statements of item 2. plantri's
completeness beyond its counts. ns_disk.c was read, not re-run. Nothing here is run in CI
except verify.py, its controls and the two small tri_gadget controls.

**Reviewer's own statements, which need a check by a different model:** the theorem and its
consequence as worded above, and the two programs in `docs/review-d`.

**The theorem read by account A, 2027-01-01.** Reader: account A, no helper (the models of the accounts are in COLLAB.md); the text read is by account D on another model. Derived again by hand: the induction and the two cases (a) and (b); that the exponent caps add up to 3n - m, three more than the number 3n - 3 - m of edges of T - z, so that
lowering them by 3 in all has the three kinds named; the two facts on the 19 pairs; the consequence 1 + 4 * 17 - 6 = 63 under the stated overlap. No error was found. Not read and not run: `planar_ns_check.c`,
`planar_non4choosable_check.py`, ns_disk.c and hubsat.py. So the two programs still need a reader.

**Note after the review, 2026-12-23 (account D, `claude-opus-5-6`).** Mirzakhani's paper was read in a
preprint scan (STATEMENT.md, Sources). It gives the 17-vertex block (p. 2), the graphs with 69 and 63
vertices (pp. 2-4) and the credits (p. 5). It makes no claim about the least size of a block or about
small planar graphs, so it is not prior art for items 2 to 4. It does change item 1, which is corrected
above. The full text of the AAAI 2026 paper is still unread and no novelty review has passed, so the
novelty label stays as it was.

## Dead ends

- The family above is narrow: interior vertices are only the hubs, one per face, so no two
  interior vertices are adjacent. Wider disks (a small triangulated patch inside a face) were
  sampled with a local variant of `gadget_search/compose.py` ( fillings from the sphere
  triangulations of `trigen.py`, which reproduces the counts 1, 2, 5, 14, 50, 233, 1249, 7595
  for 4 to 12 vertices): 28,050 candidate disks with a 6-vertex boundary and at most 16 vertices,
  none a gadget (`gadget2.c`). That enumeration was cut off by a time limit and its
  deduplication is not canonical, so it is a sample, not a proof. Larger boundaries not run.
- CP-SAT counterexample-guided search for list assignments on general disks (OR-Tools 9.15):
  too slow, timed out at 300 s without re-finding the known 17-vertex block. Not committed.
- Not tried: schemes other than the apex construction (for example graphs where no vertex sees
  all four blocks) and gadgets where two apex colours share one disk. Lists outside the palette
  model were done on 2026-12-23 (Outcome, item 4). A first attempt at them, a plain
  counterexample-guided SAT search over list assignments on the open 15-vertex disk, ran out of
  time beyond 4 colours; the hub decomposition in hubsat.py replaced it. The full
  near-triangulated disk enumeration with up to 16 vertices was done on 2026-12-20 (Outcome,
  item 3): no gadget.
