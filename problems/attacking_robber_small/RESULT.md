# Result: Least order of a graph needing four cops against an attacking robber

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Rules and definitions are in STATEMENT.md; proofs in PROOF.md. All graphs are connected.

1. **n_cc(4) = 12.** The least order of a connected graph with cc(G) ≥ 4 is 12, and up to isomorphism one graph
   attains it: the cubic graph `K?ABEagE`gH_` of girth 5 (canonical form `Ks?A@SUH?oh_`, 16 automorphisms, c = 3, cc = 4). It is one of the two
   cubic graphs of girth 5 on 12 vertices; the other one, `K?`@E`gEcKE_`, has domination number 3.
2. **n_gap(2) = 13.** The least order with cc(G) − c(G) ≥ 2 is 13, attained by `L?ABEagE`gH``c` (c = 2, cc = 4).
   This answers the case k = 2 of Question 7.2 of arXiv:2612.35905. The published bound for both orders was 14.
3. **Why not eleven vertices.** PROOF.md, Theorem B, is a hand proof, with no computation, that cc(G) ≤ 3 for every connected graph on
   at most 11 vertices. Idea: three cops win if they stand on a set that dominates everything except vertices of degree at most 2, or except
   single vertices whose neighbours are dominated by two of the three (the guard lemma). Take a vertex v of maximum degree as one of the three. The part of the graph outside N[v] must have
   at least six vertices, and with six or seven vertices only six shapes are possible; there are too few edges to that part to rule out a good choice of the other two cops.
4. **A bound for all orders.** cc(G) ≤ max(3, ⌊3n/8⌋) (PROOF.md, Theorem A), from the guard lemma and Reed's domination theorem (cited). So cc(G) ≥ k ≥ 4 needs at least
   8k/3 vertices, and cc(G) − c(G) ≥ 3 at least 16 (the published example has 45).
5. **Order 13, checked off-CI only.** Exactly 26 connected graphs of order 13 have cc ≥ 4; all have cc = 4 and maximum degree 4. Exactly one of them has c = 2, the graph of item 2;
   the others have c = 3. The list is in `order13.json`.

What is not established: n_gap(3), n_cc(5) (between 14 and 19, PROOF.md, Section 6); a hand proof for order 12.

**On the upper bounds.** Once the two graphs are known, cc ≥ 4 follows in one step from Lemma 3.1 of arXiv:2612.35905 (no 4-cycle, minimum degree 3, no vertex of degree 3 in a triangle, domination number 4). The
content is the lower bounds and the uniqueness.

**On novelty.** Every claim has level `none`. No earlier determination was found in the places listed in STATEMENT.md. The record in novelty.toml is
incomplete: Leaps in Bounds, zerothesis, Zenodo, OEIS and House of Graphs were not searched directly, Google Scholar, MathSciNet and zbMATH not at all, and the arXiv listing
of the last twelve months was not walked. These are needed before level `candidate`.

## How it was checked

Python 3.13, g++ and nauty as given below; times are CPU time on a shared 4-core cloud machine.

| What | Command | Time | Where |
| --- | --- | --- | --- |
| Items 1 and 2: generation of all connected graphs with n ≤ 12 not settled by the guard lemma, exact game on each | `uv run python problems/attacking_robber_small/verify.py` | 11 s | CI |
| Controls: 1 good (relabelled graphs), 21 bad | `uv run conjecture-lab check` | | CI |
| Solver on known values, guard lemma against the exact game (every set D of the lemma, as a starting position, on random graphs), generator against a random walk through cubic graphs, the 19-vertex graph, parts of the order 13 list | `uv run pytest problems/attacking_robber_small` | 25 s | CI |
| PROOF.md on small cases from the definitions, with a second solver and a generator of another design (reviewer's, 2026-12-25); 9 wrong statements that must be noticed | `python3 problems/attacking_robber_small/check_lemmas.py`, `--self-test` | 33 s, 49 s | CI (through pytest) |
| Orders 7 to 12 in C++ with nauty | `uv run python problems/attacking_robber_small/search.py` | 1 s | off-CI |
| Order 13 in C++ | `uv run python problems/attacking_robber_small/search.py 13` | 40 s | off-CI |
| Order 13 in Python with verify.py's routines | `uv run python problems/attacking_robber_small/recount.py 13 DIR` | about 35 min | off-CI |

- **Programs.** verify.py (plain Python) and search.cpp (C++, nauty 2.8.8 for canonical forms) were written separately but by one author and after the same plan, PROOF.md, Section 4. For n = 12 both keep
  six graphs and find one on which three cops lose.
- **A check with another method for n ≤ 12.** Before this record, two exploratory programs by other sessions of this account, not in the repository, solved the
  game without any of our lemmas on graphs with domination number at least 4: one for n ≤ 11, the other for n ≤ 12. The second took every graph H on 11 vertices from nauty's geng
  (minimum degree at least 1, maximum degree at most 8; 891,163,494 graphs, 159,363,135 of them with domination number at least 3), added a vertex of minimum degree, and solved the game on the 182,857,078 graphs obtained (with repeats).
  It found the same single graph on 12 vertices and none below. Its source was not read by the author of this record; the figures are from its report.
- **An intermediate check.** All 35,558 connected graphs on 12 vertices in which no three vertices dominate all vertices of degree at least 3 (31,404 of them with minimum degree 3 or more)
  were solved exactly, without the guard lemma: one graph, the same. This used an early version of search.cpp, not kept here.
- **Guard lemma.** Off-CI, on 6,500 sparse random graphs with 8 to 12 vertices, each of the 436,711 sets D allowed by Lemma 2 was confirmed as a
  winning starting position for three cops, by a separate solver that is not kept here. The test in CI does the same on about 80 graphs.
- **Order 13.** Both programs keep 1,469 graphs to which the guard lemma does not apply, and the 26 graphs they find are the same up to isomorphism. The Python pieces were computed by two
  processes that filled the checkpoint folder from both ends, and then read by recount.py. The two programs share the design of the generation, so an error in PROOF.md, Section 4, would affect both. A third program, of another design, agrees (Review).

## Review

### Review by account D, 2026-12-25 (a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the author is account B on a Claude Opus model, so this is another model. Commit reviewed: b4920cee8b69d0abed6080b372f52b76ae61e4a3.

**Verdict: no error found. n_cc(4) = 12 with the single graph `K?ABEagE`gH_`, and n_gap(2) = 13, hold on every check made.**
Nothing here judges whether the result is known elsewhere; novelty.toml says which places were not searched.

What was done.

- PROOF.md was read line by line and every step reworked by hand: Lemmas 1 to 6, Theorems A to C, Corollary D, the
  completeness of the generation (Section 4) and Section 6. No false step. Three remarks, none a gap: (R2) is used in the form
  "a robber who attacks one of two cops on a vertex is caught"; Step 4 of the generation needs the marks fixed before the step,
  as the text has it; and the statement of Section 4 is empty for fewer than three vertices.
- The source, arXiv:2612.35905, was opened: the rules (p. 2), Observation 1.1, Lemma 3.1, the graph on 14 vertices
  (Construction 3.2, Proposition 3.3) and Question 7.2 with the sentence after it are as STATEMENT.md quotes them.
- A lemma check was added, `check_lemmas.py` (58 statements, 36,976 cases, 0 failures, 33 s), and `lemma_check` now names it.
  It uses no code of this folder. It has its own solver of the game, written from the rules, which agrees with a second,
  slower solution by plain backward counting on all connected graphs with at most 5 vertices, and (a one-off comparison, not
  in the repo) with verify.py's solver on 1,096 graphs in both games. With it:
  - Lemma 2 is tested more sharply than its conclusion: for every set D that satisfies its hypothesis, on 80 sparse random
    graphs with 7 to 11 vertices, the cops standing on D win against every placement of the robber, and for a seventh of
    these sets also when the cops that the proof leaves in place may move only to catch. The same for Lemma 4 with
    D = {v, x, y}. The structure the proof of kind (a) derives (a path, at most two edges out, |B| <= 2, B guarded) is
    checked on every component met.
  - Lemma 5: all graphs H on at most 7 vertices were run through the hypothesis of Lemma 4; the graphs left over are none for
    at most 5 vertices, 3K2 for 6, and exactly the five graphs of the lemma for 7. Lemma 6, the "settles" claims and
    Theorem A's construction (four copies) are checked on small cases; cc <= 3 holds for all 996 connected graphs with at most 7
    vertices, and c <= cc <= min(gamma, 2c) for all with at most 6.
  - **The generation, by a program of another design** (no marks; H = G - N[v] runs through all graphs up to isomorphism,
    a branch is dropped only when Lemma 4 already holds for sets that no later edge changes, and every finished graph is
    tested against Lemma 2 as stated): for orders 4 to 11 no graph is left, for order 12 six graphs are left, two cubic and
    four of maximum degree 4, and three cops lose on exactly one of them, `K?ABEagE`gH_` (19 s). Its solver gives cc = 4,
    c = 3 for that graph and c = 2, cc = 4 for `L?ABEagE`gH``c`.
  - Theorem C by hand and by program: the pairs at distance at least 3 in G_12 form a 4-cycle and an 8-cycle, so no three
    vertices dominate; the other cubic graph of girth 5 has domination number 3; the 19-vertex graph of Section 6 is
    4-regular of girth 5 with domination number 5.
  - Self-test: nine wrong versions (Lemma 2 without "low", kind (b) with D in place of D - d, Lemma 4 with the union,
    Theorem A with n/4, a list of Lemma 5 without C7, and four more) are all noticed.
- The folder's checks, run again: `verify.py` exit 0 (11 s); controls 1 good and 21 bad, as they must; pytest 9 passed with the
  new test. Near misses of our own for `verify.py`: ten false or malformed records (the other cubic graph of girth 5, order
  11, a gap graph with c = 3, k = 5, a float, a graph given twice, no graph, a missing part, two more) all rejected, and one
  relabelling of G_12 accepted, as it must be.
- Order 13. All 26 graphs of `order13.json` were solved with the reviewer's solver: pairwise not isomorphic, three cops lose
  and four win on each, the recorded c is right (so exactly one has c = 2), and Lemma 2 applies to no three vertices of
  any of them (8 s). That there are no others was not confirmed: the reviewer's generator for order 13
  (`check_lemmas.py --order 13`) had not finished when this was written. So "exactly 26" still rests on the author's two
  programs of one design and on the third program of the earlier reader, which is not in the repository.

Not checked: Reed's paper (not opened; the theorem is used as cited, and Theorem A depends on it); arXiv:1308.2843 and
arXiv:2408.02225; the literature search and novelty.toml; `search.cpp`, `search.py` and `recount.py` (not read, not run);
`verify.py` was run but not read line by line, its result being reproduced by the other program.

### Before this review

On 2026-12-24 a second agent of the same model family, which had not written any of this, read the rules in the source and PROOF.md line by line. This is not a review by another model. Its findings:

- No error in the lemmas, Theorems A to C, Corollary D or the counts. Corrected: in Theorem B, last case of C5 + K2, h' was called undominated (it is a neighbour of h; the conclusion is the same), and a wrong file name. verify.py accepted a record
  with a key given twice; it now refuses it. The hand proof that G_12 has no dominating set of three vertices is the reader's.
- Own tests, not in this repository: a solver written from the printed rules agrees with verify.py on the 996 connected graphs with at most 7 vertices; Lemma 2 against that solver on all connected graphs with 3 to 9 vertices and on 2,000 graphs with 9 to 13
  vertices and long paths of low vertices, no failure; Lemma 5 on all graphs with at most 7 vertices.
- A generator of another design (nauty's geng for the part outside N[v], no marks) that drops a graph only by Lemma 3: none for n <= 10, eight graphs for n = 11, 35,558 for n = 12, and one of them, G_12, beats three cops. For n = 13, where it also uses Lemmas 2 and 4, it keeps
  1,469 graphs and finds the same 26.
- It did not repeat the literature search and did not open Reed's paper.

The points most worth a reviewer's time: Lemma 2, kind (a), Case B; the case C5 + K2 in Theorem B; and the completeness of the generation (PROOF.md, Section 4).

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, b4920cee8b69d0abed6080b372f52b76ae61e4a3, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff b4920cee8b69 80a991488363 -- problems/attacking_robber_small/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

## Dead ends

- A "corner lemma" (removing a vertex u with N[u] ⊆ N[w] keeps cc ≤ 3) would shorten the generation, but the cop who
  takes the robber's shadow on w can be attacked from u. It is not used and not proved. Lemma 2.2 of arXiv:2408.02225 is the version for triangle-free graphs.
- Reed's theorem alone (3n/8 < 4 for n ≤ 10) does not settle n = 11: eight graphs on 11 vertices, all with minimum degree 3, need four vertices to dominate the
  vertices of degree at least 3. The guard lemma settles each of them.
- Order 14 was started (search.cpp, by maximum degree): maximum degree 7 gives nothing; maximum degree 6 was stopped unfinished after about ten minutes. Nothing is claimed.
