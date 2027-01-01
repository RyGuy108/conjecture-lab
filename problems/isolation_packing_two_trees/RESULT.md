# Result: Isolation and packing in 2-trees

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Three theorems, each with a computer-assisted proof written out in PROOF.md. A second agent of the same model family checked it, and account D reviewed it on another model on 2026-12-25 with no error found in the mathematics (Review, below), and the review is of correctness, not of novelty.
iota is the isolation number, gamma the domination number and rho the packing number (STATEMENT.md).

- **A.** iota(G) <= rho(G) for every chordal graph G without K4, so for every 2-tree and every maximal outerplanar graph (MOP). If the proof stands, this answers, for all
  2-trees, the question asked for MOPs in arXiv:2606.18172v1, p. 18. Proved before, on 30 Nov 2026 (Earlier work, below). Equality holds for MOPs with every value of rho. K4 cannot be replaced by K5: a
  3-tree on 11 vertices has iota = 2, rho = 1.
- **B.** gamma(G) <= 2 rho(G) - 1 for every MOP G other than the 6-vertex sun, with equality for every value of rho. So the sun is the only MOP with gamma = 2 rho, which the
  same source calls a conjecture of Gómez and Gutiérrez (neither their arXiv version nor Conjecture 3 of their journal version says that; RATIO.md). Proved before, too.
- **C.** iota(G) <= 2 rho(G) - 1 for every connected outerplanar graph G other than C5, with equality for every value of rho.
- **R** (added 2026-12-26, RATIO.md; sections 1 and 2 reviewed for correctness by account D on another model, 2026-12-26, Review below). The smallest MOPs other than the sun with gamma > (3/2) rho have 17 vertices, and there are exactly 15 of them, all with gamma = 5 and rho = 3 (computation, two programs). For every k >= 2 a
  MOP on 7k - 4 vertices has gamma >= 2k - 1 and rho <= k (half a page, by hand).

**Lean (added 2026-12-26 by account D, on `claude-fable-5-2`).** The part of R that RATIO.md proves by hand is now proved in Lean 4, in
`ConjectureLab/Problems/IsolationPackingTwoTrees.lean`, from definitions written out in the frozen challenge `ConjectureLab/Challenges/IsolationPackingTwoTrees.lean` (STATEMENT.md has
a table that says what each definition is and why it is the paper's notion):

- `conjecture3_false : Claim`. Conjecture 3 of Gómez and Gutiérrez, as stated in the challenge, is false.
- `seventeen_vertex_case : SeventeenVertexCase`. The graph G_3 has 17 vertices, is maximal outerplanar, is not the sun, and has rho = 3 and gamma = 5.
- `family_case : FamilyCase`. For every k >= 2 the graph G_k has 7k - 4 vertices, is maximal outerplanar, and has rho = k and gamma = 2k - 1.

The proofs are the hand argument, for every number of blocks at once: a dominating set has a vertex in N[z] and two vertices with each index, because N[u], N[v] and N[q] have no common vertex;
b with all r and s dominates; a packing has at most one of the vertices in N[b] and at most one in each block, where any two vertices have a common closed neighbour among p, r, s; z with all v is a packing;
and the vertices are added on outer edges in the order of RATIO.md, by induction on the blocks. Nothing is found by search, and the equalities do not use Theorem B. There is no `sorry`, no `native_decide` and no axiom beyond
`propext`, `Classical.choice` and `Quot.sound`. The same file checks the definitions on the sun: with them the sun is maximal outerplanar and has gamma = 2 and rho = 1 (`isMOP_sun`, `dominationNumber_sun`,
`packingNumber_sun`; six vertices, case by case), so the conjecture needs its exception and `sun` is the graph that it excludes.

What Lean does not check is that the definitions say what the paper means. They were written by the account that wrote the proofs, before the proofs; account A compared them with STATEMENT.md,
RATIO.md and the conjecture as quoted below (Review). PROOF.md, verify.py, RATIO.md and verify_ratio.py are unchanged since the reviews below. Not in Lean: the least order 17, the
count of 15 graphs, and Theorems A, B and C. Nothing here is called new: graphs with these orders and values were public before (Earlier work, below).

**R refutes a published conjecture.** Conjecture 3 of Gómez and Gutiérrez, Discrete Math. 348 (2025) 114393, p. 8: "For any maximal outerplanar graph G distinct from the sun graph, gamma(G) <= (3/2) rho(G)." It was tested there through 14 vertices, and it fails first at 17. The text was
copied from the published PDF by Ryan's browser agent on 2026-12-26. arXiv:2606.18172, p. 15, describes the conjecture as the weaker Theorem B, which is true. No earlier statement that it is false was found, but one of the 15 graphs was public before (Earlier work, below). Sections 1 and 2 of RATIO.md were reviewed for correctness by account D on 2026-12-26 (Review below); the search for earlier work was not.

**Earlier work.** Two public sources of 30 Nov 2026, found on 2026-12-26, were first with most of this (STATEMENT.md): the repository github.com/FlareZ123/sniper, with written proofs of Theorem A for all chordal graphs without K4, of Theorem B, and
of an infinite family like that of R, one 17-vertex counterexample to Conjecture 3 included, though it does not mention that conjecture; and a Zenodo preprint by Zixuan He (doi:10.5281/zenodo.24665873, removed on 18 Dec 2026, abstract only), with Theorem A for MOPs and
Theorem B. So A, B and the family of R are not claimed as first here. Not found elsewhere: Theorem C; that Conjecture 3 is false; the least order 17 and the count 15.

Smaller observations: gamma = 2 rho does occur among connected outerplanar graphs with rho >= 2 (an example on 10 vertices is recorded), so B does not extend to
them. No connected outerplanar graph with at most 9 vertices has gamma = 2 rho >= 4 (two programs), so 10 is the least order; `census.py` finds 10 such graphs on 10 vertices. The graphs G'_k of arXiv:2402.05088v2, p. 10 (k four-cycles in a row, joined by
single edges), are stated there to have gamma = 2 rho = 2k, but gamma(G'_2) = 3: x2, y1, y4 dominate, and two vertices do not. The journal version was not checked for this, and the upper bound proved there is not affected. The inequality gamma <= iota + rho, which would sharpen B in view of A and which holds for all MOPs with at most 15 vertices (census.py), is false: a MOP on 345 vertices has gamma = 101, iota = 35, rho = 65. The families that show equality in B also show that no
bound gamma <= c rho + d with c < 2 holds for MOPs. gamma is not bounded in terms of iota alone: a fan with one more vertex on each path edge has
iota = 1 and arbitrarily large gamma.

No claim of novelty is made. Google Scholar, MathSciNet, zbMATH, Zenodo's own search and House of Graphs were searched in part by Ryan's browser agent on 2026-12-25 (STATEMENT.md). Still missing for `candidate`: the trackers of
machine-found results.

## How it was checked

**R:** `uv run python problems/isolation_packing_two_trees/verify_ratio.py` (2 s, in CI) and `ratio_census.cpp` (off CI, 14 s to 18 vertices; to 15 in the tests). RATIO.md, section 2, says what each does. Controls: `controls/verify_ratio/`.
A third program, `all_triangulations.cpp` (added 2026-12-26 after the review below, not reviewed), runs through every triangulation of the polygon with n labelled corners and finds gamma and rho of each by trying vertex sets in order of size. To 17 vertices it gives the same counts as
`verify_ratio.py` for every pair (rho, gamma); for 17 (`./all_triangulations 17 hits.txt`, about 20 s, off CI) these are 9,694,845 triangulations, 510 of them with gamma > (3/2) rho. The tests repeat the comparison to 13 vertices.
**Lean (R, the family and Conjecture 3):** `lake build` (in CI with the kernel replay and the axiom audit, `make check`); the proof module alone takes 17 s
(`lake env lean ConjectureLab/Problems/IsolationPackingTwoTrees.lean`, Lean 4.36.0, Mathlib v4.36.0, Apple M1 Pro). `uv run conjecture-lab audit-lean` reports the axioms of every declaration and that
`conjecture3_false` has type `Claim`. That `family m` is the graph of RATIO.md was tested before the challenge was frozen and is tested in CI: `lean_export.lean` prints its edges for m = 1, ..., 4
(`lake env lean problems/isolation_packing_two_trees/lean_export.lean`, output in `lean_family_edges.txt`), and test_problem.py compares them with `verify_ratio.family(k)` for k = m + 1 and finds gamma and rho
of the printed graphs from the definitions for k = 2, 3. CI does not run Lean on `lean_export.lean`; the challenge is pinned by its SHA-256, so the printed edges cannot go stale unnoticed unless that file is changed.

The rest of this section is on A, B and C.

**In CI:** `uv run python problems/isolation_packing_two_trees/verify.py` (about 3 s of processor time, standard library, integers only). It checks

1. the gluing formulas of PROOF.md against tables computed from the definitions by running over all vertex subsets, for 1,731 gluings (all that lead to at most 5
   vertices, and 60 or fewer larger ones);
2. conditions (A), (B) and (C) of PROOF.md for the three lists of `result.json` (9, 19 and 99 profiles);
3. the sun, C5, the 3-tree, the 10-vertex outerplanar graph and the members k = 1, ..., 4 of the three families by exhaustive search, and the 345-vertex MOP by the formulas.

Controls: one good record with other lists for A, B and C, and 24 bad ones (one entry changed by one, a missing profile, an empty or cut list, a list under
the wrong label, wrong types, changed graphs, better statements).

**Not checked by any program:** the written lemmas of PROOF.md as general statements (the structure of K4-free chordal graphs, the exactness of the formulas for all sizes, and that covering is
inherited), and the lower and upper bounds for the families beyond k = 4.

**Off CI, by separate programs (2026-12-24, one core each, Python 3.13 and g++):**

- `certificate.cpp` finds such lists, with its own implementation of the formulas, and re-checks them before printing (`search.py`). The lists for A and B in `result.json` come from it (15 and 30 s). The
  list for C comes from an earlier version of the same program; the 25-minute run set in `search.py` gave 104 profiles, which `verify.py` accepts too (they are in the good control).
- An earlier check program for A on 2-trees, written by another session before this one and not in this repository, accepts its own list of 10
  profiles (1.4 s). The formulas of this record were derived before that program was opened; the two agree.
- `second_checker.py` (10 s; in the tests): a program of another agent, written from sections 2 to 6 of PROOF.md. It accepts the three lists (324, 572 and 19,530 combinations) and finds every entry of the tables in section 8 right.
- `census.py` does not use the formulas. It builds every graph of a class up to isomorphism (nauty's labelg for canonical labels) and finds the parameters by exhaustive
  search:

  | Command | Graphs at the last order | Result | Time |
  | --- | --- | --- | --- |
  | `census.py chordal 12` | 285,535 connected K4-free chordal | iota <= rho always | 416 s |
  | `census.py mop 15` | 24,834 MOPs | iota <= rho always; gamma = 2 rho for the sun only | 182 s |
  | `census.py outerplanar 11` | 111,604 connected outerplanar | iota = 2 rho for C5 only | 164 s |
  | `census.py three 11` | 1,505 3-trees | iota > rho for none with at most 10 vertices and for 2 with 11 | 1 s |

  For at most 8 vertices the numbers of connected outerplanar and of connected K4-free chordal graphs agree with a filter of nauty's `geng` output (networkx tests).
- The 345-vertex MOP: gamma = 101, iota = 35, rho = 65 also by integer programming (HiGHS through scipy 1.18.1, floating point, solved to optimality).

## Review

### Review by account A, 2026-12-27 (the Lean statement of the part of R on Conjecture 3)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). The challenge and its proofs are by account D on `claude-fable-5-2`; RATIO.md is by account A and was reviewed by account D (next section).
This is a comparison of the frozen definitions with STATEMENT.md and RATIO.md, not a novelty review.

Commit read: 854d62a9; challenge SHA-256 4cb361bc..., as in `status.toml`. `reviewed_commit`: 9ac5d6454ea6ba3f82399bbbb3da49f96bfb856f, which adds this section and the reviewer's program. PROOF.md and RATIO.md are unchanged since their reviews below.

**Verdict: the definitions say what they should, and `Claim` is "Conjecture 3 is false" for the conjecture as RATIO.md quotes it.**

- *Domination and packing.* `closedNbhd`, `IsDominating` and `IsPacking` are N[v], "N[D] is everything" and "pairwise disjoint closed neighbourhoods". For a finite graph the set of all vertices is dominating, the empty set is a packing and sizes are bounded, so
  the infimum and the supremum are the least and the largest size.
- *Maximal outerplanar.* A triangulated polygon with at least 4 corners has a corner of degree 2, and without it a triangulated polygon is left in which the third side of the removed triangle is a side. `MopStage` is this read backwards: `hadj` gives
  exactly the two neighbours, `huv` puts them on an outer edge, and the new set of outer edges is the new polygon. So `IsMOP` holds exactly for the maximal outerplanar graphs with at least 3 vertices. The one and two vertex graphs, which it leaves out, have
  gamma = rho = 1 and satisfy the conjecture, so leaving them out does not make it easier to refute.
- *The sun.* Nine edges, the triangle and one vertex on each side; `IsSun` allows any names.
- *`Conjecture3`* ranges over all finite graphs (on types in the lowest universe, which has a copy of each) and has 2 gamma <= 3 rho for gamma <= (3/2) rho. `Claim` is its negation.
- *`family`*, `FamilyCase`, `SeventeenVertexCase`: line by line the graph of RATIO.md, section 1, with block j for block j + 1; 3 + 7(k - 1) = 7k - 4 vertices. `family_case : FamilyCase` and `seventeen_vertex_case : SeventeenVertexCase` are in the proof module.

**By program** (`docs/review-a/lean_statements_check.py`, part 2, under a second): the 18 rules of `FamilyEdge` are read from the Lean file and give, for k = 2, ..., 6, the graph built from the words of RATIO.md; each is reached by the stages of `MopStage`;
gamma = 2k - 1 and rho = k from the definitions for k = 2, 3; the sun has gamma = 2 and rho = 1.

**Not checked:** the published text of Conjecture 3 (known here from the copy that Ryan's browser agent made; the PDF was not opened), novelty, and the proof module, of which only the statements of the three theorems were read. The kernel checks it in CI, which was green at the commit read.
The least order 17 and the count 15 are not in Lean.

### Review by account D, 2026-12-26 (R: RATIO.md, verify_ratio.py, ratio.json)

Model: `claude-fable-5-2`, no helper. Author of R: account A on Claude Opus, so this is a review by a different model for correctness. It is not a
novelty review: section 3 of RATIO.md and the literature record were not checked, no source was opened for it, and nothing here is called new.

Commit read: ad055121944121ad36cf1b546b3e05991b261d21; the folder was last changed in 570c4a36ba5a3a06c1e988063a3ceb764c8e3fba (git tree
3a11aaf8798b6b2a8879fcef1d0ac46f5167e1d7; RATIO.md SHA-256 0f648688..., verify_ratio.py e77abf88..., ratio.json d16d4fc0...). PROOF.md
(SHA-256 d7380356...), verify.py, check_lemmas.py and result.json are the files of the review of 2026-12-25 below, byte for byte, so that review
stands for A, B and C. `reviewed_commit`: 63b62930c04a3b15fb3ee41b74e94c69badd6fd5, which adds this section, the sentences about review of R in
the Outcome above, in claims.toml and in status.toml, and the reviewer's two programs. No receipt: the status stays `partial`.

**Verdict: sections 1 and 2 of RATIO.md hold. No error and no gap found.**

| Statement of RATIO.md | By hand | By the reviewer's program |
|---|---|---|
| Section 1: the graph is a MOP on 7k − 4 vertices | holds: each vertex is added on an edge that is an outer edge at that moment; 4 + 7(k − 2) + 6 | k = 2, ..., 7 |
| Section 1: gamma ≥ 2k − 1 | holds: N[u] ∩ N[v] = {s} and s is not in N[q]; the unions differ in c' and in the block; N[z] = {z, y, b} meets none | the sets as stated, k = 2, ..., 7 |
| Section 1: rho ≤ k | holds: b, y, z and every c lie in N[b]; in a sun any two vertices are adjacent or have a common neighbour | the sets as stated, k = 2, ..., 7 |
| gamma = 2k − 1 and rho = k (with Theorem B) | holds | from the definitions, k = 2, ..., 7 |
| No bound gamma ≤ c rho + d with c < 2 | holds: gamma − c rho = (2 − c)k − 1 | |
| No MOP on at most 16 vertices but the sun has gamma > (3/2) rho | (computation) | every triangulation of the polygons with 3 to 16 corners, 39,065,521 in all: only the 2 of the hexagon that give the sun |
| Exactly 15 MOPs on 17 vertices have it, each with gamma = 5, rho = 3 | (computation) | 510 of the 9,694,845 triangulations of the 17-gon, all with rho = 3 and gamma = 5, in 15 classes of 34 under rotation and reflection |
| ratio.json lists these 15 | (computation) | its 15 graphs are pairwise not isomorphic and are exactly my 15 classes |
| With 18 vertices, 84 MOPs | (computation) | 2,874 of the 35,357,670 triangulations of the 18-gon, in 84 classes, all with rho = 3 and gamma = 5 |
| Equality gamma = (3/2) rho up to 16 vertices: from 10 vertices on, with rho = 2, gamma = 3 | (computation) | holds |
| Least order for rho = k, gamma = 2k − 1: 10 and 17 for k = 2, 3 | (computation) | holds |
| The same for k = 4: 24 | | not checked |

**The reviewer's programs** (`docs/review-d/isolation_packing_ratio_fable_check.py` and `isolation_packing_ratio_fable_census.c`; nothing imported
from `problems/`, only ratio.json is read). The method differs from both programs of the folder: the C program runs through every triangulation of
the polygon with labelled corners, one by one, and finds gamma and rho of each from the definitions by branching. There are no tables and no gluing
as in verify_ratio.py, and no generation up to isomorphism as in ratio_census.cpp.

```sh
uv run python docs/review-d/isolation_packing_ratio_fable_check.py              # exit 0, 26 seconds
uv run python docs/review-d/isolation_packing_ratio_fable_check.py --more       # exit 0, 99 seconds: also 18 corners
uv run python docs/review-d/isolation_packing_ratio_fable_check.py --self-test  # 10 cases
```

- A. For 3 to 11 corners (6,917 triangulations) gamma and rho by running over all vertex subsets: the same numbers as the C program.
- B. 3 to 17 corners, 48,760,366 triangulations; the number for each polygon is the Catalan number. Each of the 15 classes was computed again by
  subsets, and each graph has exactly one Hamilton cycle, so "isomorphic" and "equal after a rotation or reflection" are the same for them.
- C. ratio.json against part B.
- D. The family of section 1 for k = 2, ..., 7, built from the text: a MOP on 7k − 4 vertices, N[u], N[v], N[q], N[z] and N[b] as stated,
  gamma = 2k − 1 and rho = k. For k = 3 it is the 4th graph of ratio.json, as RATIO.md says.
- E. The least orders and the cases of equality in the table.
- Self-test: 10 wrong statements, each noticed.

**The folder's two programs against mine.** The numbers of labelled triangulations for every pair (rho, gamma) agree for every order from 3 to 18:
mine with `verify_ratio.count` to 17 corners, and mine with the output of `ratio_census.cpp` (compiled and run here, 9 seconds) to 18. For 18
corners: (1,1) 18, (2,2) 26,676, (2,3) 1,116, (3,3) 3,027,582, (3,4) 360,318, (3,5) 2,874, (4,4) 23,225,388, (4,5) 696,546, (5,5) 7,966,764,
(6,6) 50,388.

**verify_ratio.py** (read in full). `glue` is right: I worked through the three states of a root for domination and for packing, the edge table, the
three ways to dominate the apex and the four ways to keep it in a packing; `control` compares it with the definition for all 196 marked
triangulations with at most 8 corners (1 + 2 + 5 + 14 + 42 + 132). `check` accepts a list only if each graph is a triangulated polygon with
2 gamma > 3 rho by search, no two agree after a rotation or reflection, and their labellings add up to the count; with the count right, the list
is then complete. The count itself rests on `glue` for polygons larger than those in `control`; my census does not use it and gives the same
numbers. Integers only, standard library only, nothing shared with verify.py.

**Near misses for verify_ratio.py** (66 altered copies of ratio.json, kept outside the repo): 59 rejected, 7 accepted. Rejected among others: one
graph removed, with `how_many` 14 or 15 (four places); one diagonal replaced by the other diagonal of its quadrilateral; a graph replaced by a
turned copy of its neighbour; a diagonal dropped, given twice, replaced by a side, with a corner 17 or −1; a sixteenth graph that is a mirror
image; `how_many` 14 and 16; `least_order` 6 with the sun, 7, 10, 16 and 18; floats, strings and `true` for integers; an extra key. The seven
accepted all say the same true thing: the unchanged record, the graphs in reverse order, every graph turned, every graph mirrored, the diagonals of
one graph in another order, one diagonal written as [16, 1], and `least_order` written twice with 17 last.

**The folder's own checks at this commit:** `verify_ratio.py` exit 0 in 2 seconds; the good control accepted and all 13 bad controls rejected;
`pytest problems/isolation_packing_two_trees` 11 passed in 29 seconds (g++ present, so the test of the two programs ran).

**Remarks for the author (nothing was changed):**

1. The second CLAIM line of verify_ratio.py has "order 17" fixed in its text and does not take it from `least_order`. No other order can pass, so
   this is harmless.
2. RATIO.md, section 2, gives the numbers of MOPs up to isomorphism (24,834 to 983,244). `ratio_census.cpp` prints them; I did not count classes of
   all triangulations, only of those with gamma > (3/2) rho.

**Not checked:**

- Novelty, and all of section 3 of RATIO.md: the repository FlareZ123/sniper was not opened, so "its E_2 is the 14th graph" and the dates are not
  confirmed. The literature record of 2026-12-26 in STATEMENT.md and novelty.toml was not checked.
- The wording of Conjecture 3 in the journal and "tested there through 14 vertices": the published PDF was not seen. Boyer, Goddard and Henning,
  p. 15, was not opened for this.
- The least order 24 for k = 4 and the recursion to order 26 (off CI, one method).
- The numbers of MOPs up to isomorphism for 15 to 18 vertices.
- `ratio_census.cpp` was compiled and run and its output compared; its code was not read. `test_problem.py` was not read beyond its three new tests.
- No Lean statement exists for R.

### The author's note on R, before this review

**Not covered by any review: R** (RATIO.md, verify_ratio.py, ratio_census.cpp, ratio.json and the literature record of 2026-12-26, all by account A on Claude Opus). `reviewed_commit` is therefore out of status.toml for now
(METHOD.md, section 6). PROOF.md, verify.py, check_lemmas.py and result.json have not changed since the review below, which still stands for A, B and C: a reviewer has only R to read, and then names the new commit.

### Review by account D, 2026-12-25 (PROOF.md, every section)

Model: `claude-fable-5-2`. One helper on the same model read the proof and wrote check programs; I checked its findings myself (the runs below
are mine) and wrote check_lemmas.py. Author: account A or B on Claude Opus, so this is a review by a different model for correctness. It is not a
novelty review: no cited paper was opened, no search was repeated, and nothing here is called new.

Commit read: c38e492998e1d6aa86710ab1abb142ae13e4c345; the folder was last changed in 444d8f5dcc761794da5849c4facb7a872c46d586 (git tree 6026e139424db0f88b8adb287bce018792150246, the
same as when the reading began). `reviewed_commit`: 9e86281d79120ea4d2c70e9e70733d089000f3b8, which adds check_lemmas.py and its test, the proof of one fact in PROOF.md,
section 6, the new wording about review, and this section. No receipt: the status stays `partial`.

| Statement | Verdict |
|---|---|
| Theorem A (iota <= rho, chordal without K4; equality for every rho) | holds |
| Theorem B (gamma <= 2 rho - 1, MOPs other than the sun; equality for every rho) | holds |
| Theorem C (iota <= 2 rho - 1, connected outerplanar other than C5; equality for every rho) | holds, after one repair: the fact called "standard" at the start of section 6 had neither source nor proof; a proof is now in the text |
| Lists `certificate_a`, `certificate_b`, `certificate_c` (9, 19, 99 profiles) | hold: (A0)-(A2), (B0)-(B3), (C0)-(C2) again with separate gluing code; 324, 572 and 19,530 combinations |
| `three_tree`, `outerplanar_double` | hold, from the definitions |
| `large_mop` (345 vertices) | holds by two methods of the reviewer's programs; not from the definitions by subsets, which is out of reach |

**Read and reworked by hand:** Lemmas 0 to 6 with every case, the three induction proofs, the decompositions of sections 5 and 6, the three families of
section 7. The four points that the earlier reading named were looked at closely: what P and U promise when a root has a neighbour in S; Lemma 1 for a root
in state A when the edge ab is present; Lemma 6, case r = 1; and that the two parts of a part are parts, one of them linked. No error found.

**Recomputed from the definitions** (check_lemmas.py, in CI through test_problem.py; 63 statements, 223,548 cases, 0 failures, 9 s; `--self-test`: 20 wrong
statements, 0 not noticed): Lemma 0 on all 1,098 rooted graphs with at most 5 vertices; the tables of O and E; Lemmas 1, 2, 3 on 4,322, 1,745 and 1,717
gluings, with hanging on b through the mirror image; Lemmas 4 and 5 on random profiles; Lemma 6, step by step as in its proof, on all 143,280 choices of an
ordered edge in a connected K4-free chordal graph with at most 6 labelled vertices; Theorem A on all 15,114 labelled K4-free chordal graphs with at most 6
vertices and all 2-trees with at most 7; Theorem B and section 5 on all triangulated polygons with at most 10 vertices; the decomposition of section 6 on
3,550 parts, and Theorem C on all 10,537 connected graphs with at most 7 vertices on a circle without crossings; the families for k = 1, 2, 3; all 324 entries
of the tables of section 8, with (A0) and (A1).

**Reviewer's larger runs** (`docs/review-d/isolation_packing_two_trees_fable_check.py` with a C program of the reviewer for the three numbers; off CI; run
again by me on 2026-12-25): no counterexample to A among the connected K4-free chordal graphs with 13 vertices (32 s) and the 2-trees with 14; none to A or B
among the maximal outerplanar graphs with 17 vertices; all 2,097,152 labelled graphs on 7 vertices: 369,342 chordal without K4 with no violation of A, 597,510
outerplanar (by the forbidden minors K4 and K2,3) with no violation of C other than C5; the formulas and the lists (parts 3 and 4 of that program, 15 s and 45 s):
all checks passed. The helper's longer runs (chordal to 14 vertices, MOPs to 20, outerplanar to 11) were not repeated by me.

**Repository checks at the commit read:** verify.py exit 0 (3 s) with its CLAIM lines; `uv run pytest -q problems/isolation_packing_two_trees`: 7 passed
(8 with the new test). `uv run conjecture-lab check`: exit 0.

**Changed in this review:** check_lemmas.py and its test; `lemma_check`; the proof of the fact in section 6; the sentence in STATEMENT.md and in the Outcome
above that Theorem A answers a published question now says "if the proof stands" and that it is not known whether the question was answered elsewhere.

**Left for the authors:** (1) Item 1 of "How it was checked" reads as if all rooted graphs with at most 5 vertices were compared; verify.py takes those that the
operations build from O and K2 and hangs at the first root only. check_lemmas.py now covers all of them and the mirror image. (2) second_checker.py reads only
the three lists; a float 0.0 in a cost table or a changed example graph passes it, as its docstring allows, and verify.py rejects these.

**Not checked:** every source (arXiv:2606.18172 p. 15 and p. 18, arXiv:2402.05088, the journal version of Gómez and Gutiérrez) and the literature search, which
STATEMENT.md itself records as incomplete (Google Scholar, MathSciNet, zbMATH and House of Graphs not searched; one Zenodo item with a close title removed).
The lemmas as general statements are read, not computed. census.py (needs nauty), certificate.cpp and the long runs of search.py were not run.

### Addition by account D, 2026-12-26: family B at k = 3, from the definitions

Model: `claude-fable-5-2`. Asked for by Ryan; only this paragraph and the program were added, so the folder and its `reviewed_commit` are as before.
`docs/review-d/isolation_packing_family_b_fable_check.py` (mine; the graph is typed in from the words of PROOF.md, section 7; nothing is imported from this
folder; 2 s; `--self-test`: 38 cases) goes through subsets and uses no lemma. For k = 3:

- the graph has 18 vertices and 33 = 2 * 18 - 3 edges;
- it is maximal outerplanar: it has exactly one cycle through all 18 vertices, and with the vertices on a circle in that order no two of the other 15 edges
  cross; an outerplanar graph on n vertices has at most 2n - 3 edges, so no edge can be added;
- gamma = 5: none of the 4,047 sets of at most 4 vertices dominates, and {b, c0, c1, s1, s2} does;
- rho = 3: none of the 3,060 sets of 4 vertices has pairwise disjoint closed neighbourhoods, and {b, r1, r2} has.

So 2 gamma = 10 > 9 = 3 rho, and gamma <= (3/2) rho fails for this maximal outerplanar graph. The same program gives (n, gamma, rho) = (4, 1, 1), (11, 3, 2)
and (25, 7, 4) for k = 1, 2, 4, as gamma = 2k - 1 and rho = k say. Not checked by me: which published conjecture, if any, states gamma <= (3/2) rho, and
for which graphs; I opened no source for it, and nothing here is called new.

### Earlier reading by the author's side

Before 2026-12-25 there was no review by another model. The status stays `partial`: there is no frozen statement.

On 2026-12-24 a second agent of the same model family, which had not written any of this, re-derived the lemmas and wrote its own checker for the lists from the text of PROOF.md. This is not a review by another model. Its findings:

- No error in Theorems A, B, C, the three lists or the examples. Its checker is kept, tidied up, as `second_checker.py`.
- Two false sentences in PROOF.md, both corrected; no step rested on them. Section 6 gave P4 the value rho = 1 (it is 2), and the proof of Lemma 3 said that the state Z of the forgotten root may be left out, which is right for tables of graphs but not for profiles.
- Own tests (not kept here): the formulas on 3 x 1,500 random gluings; Lemma 6 done literally on every edge of all 677 connected K4-free chordal graphs with 2 to 8 vertices; the decomposition of section 6 on all labelled edge sets with 2 to 7 vertices; all rooted MOPs with at most 9
  vertices, where the uncovered ones are exactly the five named graphs; C on all 4,799 connected outerplanar graphs with 2 to 9 vertices, generated by nauty's geng; 250 random graphs of each class with 15 to 90 vertices; the families of section 7 for k <= 7. No violation.
- It reran `census.py` for `mop 13` and `three 11`; it did not rerun the longer runs.

The points most worth a reviewer's time: the statement of the states in PROOF.md, section 2 (what P and U promise when a root has a neighbour in S); Lemma 1 for a root in state A when the edge ab
is present; Lemma 6, case r = 1; and in section 6 the claim that the two parts of a part are parts, and that one of them is linked.

### Audit note by account D, 2027-01-01: all_triangulations.cpp

Account A's audit of 2027-01-01 found that no other model had read the program all_triangulations.cpp, which this file says was not reviewed. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4A), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: the program does what it says.**

- *Read by the reviewer, the whole file.* `go` keeps a stack of intervals [a, b] whose ends are already joined; for an interval with b > a + 1 it tries every c strictly between, adds the triangle a c b and pushes [a, c] and [c, b]; the neighbourhoods and the stack are put back after each branch. The triangle on a given side is unique, so every triangulation of the polygon with n labelled corners is made exactly once; there is no reduction by symmetry and nothing is left out. `packk` looks for k vertices with pairwise disjoint closed neighbourhoods and rho is raised while one more vertex still fits, which is right because a part of a packing is a packing; `domk` looks for k vertices whose closed neighbourhoods cover all, from k = rho upward, which is right because gamma >= rho. A graph with 2 gamma > 3 rho is written as its list of diagonals.
- *By the helper (read in its report, not run again):* built with `c++ -O2 -std=c++17`; for every n from 3 to 13 the table of (rho, gamma), the total and the listed graphs equal a count by the helper's own Python (other generator, gamma by covering, rho by distances); at n = 17 the total is 9,694,845, the Catalan number, and the 510 listed graphs all have 2 gamma > 3 rho by the helper's functions and fall into 15 classes under the rotations and reflections, as this file says.
- *Gap.* For n = 14 to 17 the full tables are confirmed only against verify_ratio.py of this folder; that no graph is missed there rests on the reading of the code and on the total being the Catalan number.
- *Points for the author.* Wording: the program does not check its arguments, and n >= 32 would overflow its 32-bit masks; the run for 17 vertices took 38 s on this machine, not about 20 s.

## Dead ends

- Lean, 2026-12-26: `deriving Fintype` for the two small vertex types failed inside the challenge file (the derive handler under `module`); the challenge has no instances, and the proof module gives them by hand. A first
  version of the step "two vertices of a block have a common closed neighbour" tried three witnesses in turn with `first | exact ⟨_, by simp, by simp⟩ | ...`; a failing `by simp` inside `exact` was logged and not
  caught, so it was replaced by the argument of the hand proof (`block_hubs`, `block_common`).

- gamma <= c rho + d with c = 3/2, 5/3, 7/4, 9/5: the closure diverges for MOPs, as it must (family B).
- gamma <= iota + rho: true for all small MOPs, false in general (above).
- gamma <= 2 iota + rho, 2 gamma <= 3 iota + 2 rho, 3 gamma <= 4 iota + 3 rho, gamma <= iota + (3/2) rho: neither closed nor diverged for 2-trees within 40,000 profiles; not decided.
- iota <= c rho + d for connected outerplanar graphs with c = 3/2 or 5/3: excluded by family C.
- Connected graphs of treewidth 2 in general: iota = 2 rho also occurs for non-outerplanar ones (1, 2 and 2 graphs on 6, 7 and 8 vertices, two quick programs by two agents, not kept), so C needs
  more exceptions there. Not pursued.
- A proof of A without case tables was not found. A set that is both isolating and a packing would do, but the source shows a MOP without one (p. 6).
