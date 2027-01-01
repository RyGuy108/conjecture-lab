# Result: Finite neighbourhood realizations of posets

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): every finite poset, seen as a digraph, has a finite neighbourhood realization. Digraphs of height 1 are posets, so the answer to Zelinka's problem of 1991 is yes. A poset with n points gets a realization with 4^n vertices.
- **One step further it fails:** a digraph of height 2 with 6 points and 9 arcs has no realization at all.
- **By program, in CI:** realizations of all 15 connected posets with at most 4 points, and the digraph with none. For 14 of the 15 a finite realization already follows from Zelinka's papers of 1986 to 1991 (STATEMENT.md).

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| 15 posets with their realizations, and the digraph without one | `uv run python problems/neighbourhood_realization_posets/verify.py` | under 1 s |
| The steps of both proofs on small cases | `uv run python problems/neighbourhood_realization_posets/check_lemmas.py` | 2 s |
| Eight wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 26 bad | `uv run conjecture-lab check` | |

The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-31, account A), and the change was reviewed by account D on 2027-01-01 (next paragraph):** a realization has at least one vertex; the proof of Theorem 2 names the map to which (ii) is applied; one heading in the proof of Theorem 1 says what is shown. No theorem changed.

**Review of this change by account D, 2027-01-01.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read and derived every changed sentence before the helper's report came in, and ran the helper's program again. The review is for correctness only and does not judge novelty. Commit read: `3b85d45f3714c25f71243502832b0ab281d99333`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: "with at least one vertex" is needed, since the digraph without vertices would satisfy the definition for every H, and it is used in Theorem 1 ("some fixed vertex") and Theorem 2 ("Take a vertex v"); STATEMENT.md has the words too. In Theorem 1, "Different vertices": y[p, u] is not y, and different pairs (p, u) give different vertices. In Theorem 2 the map from D to H that is now named is well defined, since each of the four vertices lies in N+(y) and has one role there, it is one to one, and it keeps arcs and non-arcs in both directions; (ii) is stated for exactly such maps and applies to it. By the helper's program (`docs/review-d/neighbourhood_realization_posets_fable_change3.py`): "Different vertices" on 325 small cases; of the 360 one-to-one maps that (ii) speaks of, 2 keep arcs and non-arcs, and both send k to k. Limit: the step "the map keeps arcs and non-arcs" rests on the derivation by hand, since the program there is close to a restatement of the definition. No source was opened for this change.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived Theorem 1, the Remark, the Corollary and Theorem 2 by hand, read the source, read `verify.py` line by line, wrote a program of his own and fed `verify.py` four records of his own. The helper re-derived the proof separately, wrote a second program and made 49 records; the reviewer ran that program and four of those records again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: a9a6459235c3e8b9cf739ffac5a6c43bc35587de, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No step of Theorem 1, the Remark, the Corollary or Theorem 2 fails, and no case is missing. The points below are a convention that is not stated, one sentence of STATEMENT.md that says more than Theorem 2, and remarks on the wording and on the self-test.

| Statement | By hand | By program, nothing taken from this folder (R: the reviewer's, H: the helper's) |
| --- | --- | --- |
| Theorem 1: G_p*, and that N+(u) lies in G_p and induces H_p for every vertex u of G_p* | yes | H: 21 parts from the definition |
| Theorem 1: y[p,u] is not y, and different (p, u) give different vertices | yes | R: all 50 transitive digraphs with at most 4 points and arcs from smaller to larger numbers, one-point parts; three cases with a part of two points. H: all 243 labelled posets with at most 4 points, the 63 with 5 and the 318 with 6 points up to isomorphism, three with 7 points, and 170 cases with other parts |
| Theorem 1: the arcs that must be there, for p < q and for p = q | yes | R, H: the same cases; N+(y) is compared with P[H_p] from the definition, with an isomorphism test of the program's own (H: 1,577,162 out-neighbourhoods) |
| Theorem 1: no other arcs (coordinate q if r is not q, coordinate p if r = q) | yes | the same |
| Remark: no two opposite arcs | yes | R: the 50 cases with one-point parts. H: 66 cases whose parts have no opposite arcs |
| Corollary: a triangle realizes one point; 4^n vertices; height 1 is transitive; a component is a realization | yes | R: 4^n vertices for n <= 4. H: n <= 6, 104 digraphs of height 1, 15 components |
| Theorem 2: the six pairs without an arc | yes | R, H |
| Theorem 2 (i) | yes | R, H: all 20 triples |
| Theorem 2 (ii): the induced paths with four points of the graph of pairs without an arc, and that every embedding of D sends k to k | yes | R, H: all 360 one-to-one maps; two keep arcs and non-arcs, and both send k to k |
| Theorem 2, the last two paragraphs | yes | no search over digraphs G; this rests on the hand derivation |
| result.json | - | R, H: the 15 recorded digraphs realize their posets, from the definition; the digraph recorded as having no realization is H of Theorem 2 |

Errors and gaps:

1. PROOF.md, the conventions before section 1, and STATEMENT.md: it is not said that a realization has at least one vertex. The digraph without vertices realizes every H by the definition as printed, so "has no realization, finite or infinite" in Theorem 2 is true only with this convention. Theorem 1 uses it too ("some fixed vertex of G_p"), and Theorem 2 ("Take a vertex v"). The source does not say it either. No statement is false under the usual reading.
2. STATEMENT.md, Verdict: "and that it is no for height 2". Theorem 2 gives one digraph of height 2 without a realization, and many digraphs of height 2 have one (every poset of height 2, by Theorem 1). RESULT.md says it correctly ("a digraph of height 2 ... has no realization at all").
3. Theorem 1, the heading "No loops, no double arcs": the paragraph shows that y[p,u] is not y and that different pairs (p, u) give different vertices, so N+(y) has as many vertices as P[H_p] has points. That is what is needed; a set of arcs has no double arcs by itself.
4. Theorem 2, "By (ii), x has the role k also in N+(y)": the map to which (ii) is applied is not named. It is the inclusion of the four vertices of N+(v) in the roles k, k', a, b into N+(y), read as a map from D into H through the two isomorphisms. It is one-to-one and keeps arcs and non-arcs, because both copies are induced subgraphs of G. The step holds.
5. `check_lemmas.py --self-test`, Theorem 2: both wrong variants ("arc k -> c left out", "arc j -> b left out") are noticed by the list of pairs without an arc, before the checks of (i) and (ii) run. So the self-test does not show that those two checks can fail. The programs of this review do: (i) fails for H without the arc k' -> b, and (ii) fails for H with all arcs turned.
6. `check_lemmas.py` imports the builder of `search.py`, so its check of Theorem 1 tests the author's code for the construction. Both programs of this review build the digraph from the text and agree with it.
7. A remark, no error: the vertex * is needed. Without setting the coordinates below p to *, the construction fails for 7 of the 10 transitive digraphs with at most 3 points whose arcs go from smaller to larger numbers, and with the coordinates above p in their place for 2 of them (the reviewer's program).

`verify.py`: read line by line. For each recorded poset it checks that it is a connected transitive acyclic digraph, that all with the given number of points are there up to isomorphism, and from the definition that the out-neighbours of every vertex of the recorded digraph induce it. For the digraph without a realization it does not use (i) and (ii). Its argument is the one in its first lines: for an arc j -> k, a vertex v, y in the role of j and x in the role of k, the out-neighbours of j must go into H by a map e that keeps arcs and non-arcs, and then N+(k) and N+(e(k)) must both fit into the copy N+(x) of H so that exactly the common vertices meet; it tries all maps and finds that for some arc no choice works. The reviewer re-derived that this is a necessary condition for a realization. Sound for the two lines it prints. It does not check Theorem 1 beyond the 15 posets, nor that the recorded digraphs are those of Theorem 1, nor the absence of opposite arcs.

Sources. The reviewer read the source, B. Zelinka, Arch. Math. (Brno) 27 (1991) 133-135, in the scan at dml.cz: the definition of a neighbourhood realization, Theorem 1 (an infinite realization), Theorem 2 and the Problem on p. 134 are as STATEMENT.md gives them. Of Zelinka's paper of 1987 the reviewer read the statements of Theorems 1 to 3 in the helper's copy; Theorems 2 and 3 are the two cases named in PROOF.md. The helper also opened Zelinka's papers of 1986 and 1988 and Alsardary's note of 1994, definitions and statements only. **Not opened by the reviewer:** those three. Not checked: that every realization in the paper of 1988 is finite, and the count "14 of the 15" in RESULT.md, which only the helper counted.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program, with four wrong variants that must fail | `uv run python docs/review-d/neighbourhood_realization_posets_fable_own.py` | 15 checks, 0 failures, 1 s |
| The helper's program, with 30 wrong variants that must fail | `uv run python docs/review-d/neighbourhood_realization_posets_fable_check.py` | 85 checks, 0 failures, 30 s |
| `verify.py` on 4 wrong records of the reviewer: one out-neighbour changed; the realizations of two posets exchanged; the digraph without a realization with the arc j -> c added, which makes it a poset; the same digraph without the arc k' -> c | `uv run python problems/neighbourhood_realization_posets/verify.py <record>` | exit 1 each |
| `verify.py` on the helper's 49 records | the same | 37 wrong ones exit 1; 9 true ones exit 0; 3 changed digraphs "without a realization", of which it is not known whether they have one, exit 1 |

Read in part: `check_lemmas.py` (its imports and its self-test). Not read: `search.py`, `test_problem.py`, the controls. Not checked: Theorem 1 by program for posets with more than 7 points or for parts with more than 3 points; Theorem 2 by a search over digraphs, which is not possible; the proofs in Zelinka's other papers.

## Dead ends

None worth recording.

## Open

Which acyclic digraphs of height 2 have a realization is open here. The test in verify.py excludes none with fewer than 6 points.
