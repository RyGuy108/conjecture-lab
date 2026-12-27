# Result: Smallest claw-free subcubic graphs with no (1,1,3,3,4)-packing colouring

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

By a written proof (PROOF.md), reviewed for correctness by account D on another model (Review below), with its finite parts recomputed in CI: every connected claw-free subcubic
graph on at most 36 vertices without a (1,1,3,3,4)-packing colouring is T(K_4), on 12 vertices, or one of four graphs on 36 vertices. So the least order asked for in Section 6 of
arXiv:2610.33803 is 36. The upper bound 36, by the graph T(R_3), is that paper's (Theorem 1.2); what is added is that orders 13 to 35 give nothing, and the list at order 36.

The four graphs (graph6 in `result.json`, in this order). Each consists of 12 disjoint triangles joined by links. Graphs 2, 3 and 4 are triangle expansions T(H) of cubic multigraphs H on 12 vertices; graph 1 is graph 2 without one link (in the terms of PROOF.md: H on 10 vertices with one loop, whose word is tt).

| graph | edges | bridges | description |
| --- | --- | --- | --- |
| 1 | 53 | 1 | not cubic: two vertices of degree 2, in different triangles; the second graph without one of a pair of links that join the same two triangles |
| 2 | 54 | 1 | cubic; expansion of a multigraph with one double edge |
| 3 | 54 | 0 | cubic; expansion of a simple cubic graph |
| 4 | 54 | 0 | cubic; T(R_3), R_3 the ring of three diamonds (Zhang, Zenodo, 15 Oct 2026; Romaniello) |

Not claimed: anything about order 37 or more, about gated transversals in general, or that this is new. The searches (STATEMENT.md, novelty.toml) have gaps: OEIS was not searched,
House of Graphs, Zenodo, Google Scholar, MathSciNet and zbMATH only by Ryan's browser agent, who also read Zhang's manuscript.
That manuscript has the graph T(R_3) first and says that it claims no smallest counterexample. For the level `candidate` the gaps would have to be closed.

## How it was checked

Commands are run from the repo root, except where a folder is named.

- **In CI, `uv run python problems/gated_transversals_cubic/verify.py`** (9 s, plain Python, integers and fractions only). Recomputes the exchange tables, the 12 irreducible words, the small rings, the completeness of the
  list of 3075 connected cubic multigraphs (2 to 12 vertices) by a mass formula, the 38,467 instances (38,462 recorded forest colourings, and the five instances without one: T(K_4) and the four graphs), the 69 colourings of T(K_4) with path vertices put in, and by exhaustive search that T(K_4) and the four graphs have no colouring.
  It prints only the two bounds that follow without the written proof as CLAIM lines (least order <= 36, at least 4 graphs). 1 good and 19 bad controls; 13 tests (`uv run pytest problems/gated_transversals_cubic`, about 1 minute with the lemma check).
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

### Review by account D, 2026-12-25 (a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the author is account B on a Claude Opus model, so this is another model. A helper of the reviewer on the same model did the first pass and wrote the programs; the reviewer then
read PROOF.md in full and ran every check named below again. Commit reviewed: f4f14abc537b1f1513107c464b8a283f301a6dd7.

**Verdict: no error found in PROOF.md. The least order 36 and the count 4 hold on every check made**, given the hand proofs
named in PROOF.md, Section 5. None of this is presented as a discovery; no literature search was made in this review.

What was done.

- PROOF.md, Sections 0 to 5, was reworked by hand twice (helper, then reviewer): Lemmas 1 to 10, the reduction and the end of
  the proof. No false step and no missing step. Romaniello, arXiv:2610.33803v1, was opened: its definitions, Theorems 1.2,
  4.2, 4.3 and 5.1 and the question of its Section 6 are as STATEMENT.md says, with one citation corrected (below).
- A program of the reviewer's own, `docs/review-d/gated_transversals_cubic_fable_check.py`, written before the folder's
  programs were read and importing nothing from them. Its results, each run twice (helper and reviewer):
  - Lemma 9 in full: its own list of 3,075 connected cubic multigraphs (2, 5, 17, 71, 388, 2592; the mass formula holds for
    n = 2 to 12; `multigraphs.txt` equals it), 38,467 orbit instances, a forest colouring found by its own search for 38,462
    of them; the other five have no colouring at all and are T(K_4) and the four graphs of `result.json` (101 s).
  - The five graphs: two different exhaustive searches find no colouring; 53, 54, 54, 54 edges, three cubic, pairwise not
    isomorphic (34 s).
  - Every connected claw-free subcubic graph on 1 to 18 vertices, of any minimum degree, by direct generation with no lemma
    used: 41,207 graphs, only T(K_4) has no colouring (158 s); and on 1 to 21 vertices: 332,204 graphs, only T(K_4)
    (1,724 s).
  - Romaniello's Theorem 4.2 against the search on all 112 simple cubic graphs up to 12 vertices: only K_4 and two graphs
    on 12 vertices have no gated independent odd-cycle transversal, and those two give graphs 3 and 4.
  - The hand lemmas on small cases (92 statements, 838,246 cases, 0 failures by default; 47 wrong versions all noticed).
- A lemma check was added to the folder, `check_lemmas.py` (97 statements, 540,927 cases, 0 failures, 44 s; its self-test
  notices 47 of 47 wrong statements), run by `test_problem.py`; `lemma_check` now names it. Its header says what each
  statement is tested on and what it leaves to `verify.py` (Lemma 8 for n = 12, Lemma 9 in full, the four graphs).
- The folder's checks, run again: `verify.py` exit 0 (10 s); the good control accepted and all bad controls rejected;
  pytest 13 passed with the new test. Of 22 near misses of the reviewer's own, 18 were rejected and 4 accepted: a float
  36.0 or 3.6e1 for `searched_up_to`, a key given twice (the last one wins), and unknown extra keys. The statements
  printed for these four are true. After correction 8 below the two floats are refused as well.

Corrections made in this review (none changes the result).

1. RESULT.md and the claim said "38,467 forest colourings"; there are 38,462, and five instances without one.
2. The claim said the off-CI program found no other graph up to 32 vertices; it covers minimum degree at least 2, and a
   vertex of degree at most 1 goes by the first step of Lemma 6. `claims.toml` said "Lemmas 2 to 7" where PROOF.md says 2 to 10.
3. PROOF.md, Lemma 6: ppp does not give a ring either (it is a triangle).
4. PROOF.md, Section 5: the list "by hand only" now names the equivalence of Section 0, the last step of Lemma 5 and the
   end of the proof as well.
5. RESULT.md: graph 1 is not a triangle expansion of a cubic multigraph on 12 vertices; it is graph 2 without one link.
6. The claim's list of places not searched now names Google Scholar, as RESULT.md and STATEMENT.md do.
7. PROOF.md, Section 0: Theorem 4.3 of the source is about the rings R_k only; T(K_4) is its Theorem 5.1 through 4.2.
8. `verify.py` now refuses a float for `searched_up_to` (new bad control `range_float.json`). Left for the author: it
   still takes the last of two equal keys and ignores unknown keys.

Not checked: `direct.cpp` (orders 22 to 32), `grow.cpp` and `enumerate.cpp` were not compiled or run, and nauty is not
installed here, so the off-CI statement about orders up to 32 is the author's; `crosscheck.py` and `search.py` were not
run and the data files were not made again; Lemmas 2 and 3 were tested only with graphs K on at most 4 vertices and a
sample of string colourings, and Lemmas 6 and 7 structurally up to order 14, so for the orders above the direct
generation the general statements rest on the reading; Mortada, El Zein and Al Hajjar, arXiv:2608.02566 (opened by the
helper, two pages not returned), Oum 2011, Gutierrez and Ugarte and the other sources were not read; the literature
search and novelty.toml.

### Before this review

None by another model. PROOF.md, Sections 1 to 4, was read line by line by another agent of the same account (same model family), which wrote its own programs for the tables, the multigraph list, the instances and the
five graphs without a colouring: no error found, four changes of wording, all made here. That does not count as a review.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, f4f14abc537b1f1513107c464b8a283f301a6dd7, PROOF.md has changed in two places only: a remark on who had read the proof was deleted (`git diff f4f14abc537b 80a991488363 -- problems/gated_transversals_cubic/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- Shortening further by the same comparison fails: p, t or D for the empty word, D for t, t for p, tt for t and t for D are not exchanges in the sense of Lemma 2 (`test_domination_can_fail`).
- The direct route is too slow for order 36: the number of graphs built a little more than doubles with each order (about 4 * 10^9 at order 36).
- Nothing was tried on the other question of the source's Section 6 (gated independent odd-cycle transversals in cyclically 4-edge-connected cubic graphs).
