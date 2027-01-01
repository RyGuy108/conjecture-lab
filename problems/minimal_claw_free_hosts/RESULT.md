# Result: Claw-free graphs inside minimal claw-free graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **The answer is no, by program and by a written proof:** a claw-free graph with 9 vertices and 20 edges is not an induced subgraph of any minimal claw-free graph, finite or infinite. This answers a question of Dankelmann, Swart, van den Berg, Goddard and Plummer (2008).
- **Nine is the least order:** every claw-free graph with at most 8 vertices is an induced subgraph of a minimal claw-free graph. This rests on Theorems B and C and on a list of 60 graphs that verify.py makes itself.
- **Written proof:** the answer is yes for all line graphs and for all graphs without three independent vertices.

The written proofs (PROOF.md) wait for a review by a different model. Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The graph with 9 vertices, the list of 60 graphs and their hosts | `uv run python problems/minimal_claw_free_hosts/verify.py` | 2 s |
| The steps of the proofs on small cases | `uv run python problems/minimal_claw_free_hosts/check_lemmas.py` | 1 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 29 bad | `uv run conjecture-lab check` | |

The proofs were written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the review below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** case 2b of Theorem A says which facts on x are used after the automorphism, the edge added in Theorem B has two new ends, and reduction (b) names the edge it needs, the induction and Lemma 1 of the source. No theorem changed.

**Review of this change by account D, 2027-01-01** (model `claude-fable-5-2`; no helper; correctness only, novelty not judged). Read: the change to the proof file on the branch `fm/a-proof-wording-5`, commit c4d97be9bf2c3587605c3f504bff916126a303f2, which is the `reviewed_commit`; the rest of the file is as it was read before. **The change holds.** Derived again from the list of neighbourhoods of F: the exchange of 4 with 5 and of 6 with 7 fixes 0, 1, 2, 3 and 8, so it keeps x ~ 3, that x is not in F and that x is adjacent to neither 0 nor 8; the rest of case 2b uses [6; 0, 1, x], [6; 0, 4, x] and [4; 2, 8, x] and the claw of x with 1, 2, 3, which need only these facts on x and x ~ 6. In Theorem B an edge on two new vertices keeps H inside H' as an induced subgraph. In reduction (b) the edge ub exists because an m.c.f. graph has no isolated vertex by the definition at the head of the file, and the induction on the number of vertices is sound because an induced subgraph of a claw-free graph is claw-free. Not checked: that the duplication of a vertex is Lemma 1 of the source in this form (the source was read by the helper of the earlier review, not again now).

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on `claude-fable-5-2` (GR), who read the whole proof independently, opened the source and wrote three programs. The reviewer derived every step again himself, wrote his own program, and checked the helper's findings that are repeated below. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 3c826e1d6500136977d3da62c3ef43f733739458, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** Section 1 and Theorems A, B and C were derived again by hand, every bracket of Theorem A and every case of Theorem B, by the reviewer and, independently, by the helper. Theorem D is a proof by program: the two reductions were derived again, and the list of the 60 graphs was made again by the helper with his own enumeration of all graphs with at most 8 vertices. No error and no gap was found; the points below are wording.

Compared with the source (Czech. Math. J. 58 (2008) 787-798, the copy of dml.cz downloaded by the helper; the passages were read by the reviewer in the extracted text): Definition 1 takes a claw-free graph "without isolated vertices" and asks that the removal of any edge gives a claw, with no condition of connectedness, as STATEMENT.md says; item 5 of the last section is quoted word for word; Lemma 1 there is the duplication of a vertex.

| Statement | By hand (reviewer) | By program (`minimal_claw_free_hosts_fable_own.py`, whole numbers; "m.c.f." from the literal definition) | Helper GR |
| --- | --- | --- | --- |
| (1) | derived again | at 4,053 edges of all claw-free graphs with at most 5 vertices | derived again, computed |
| F: the neighbourhoods, claw-free, the automorphism | checked by hand | part 1 | computed |
| Theorem A, cases 1, 2a, 2b | every bracket derived again, with the non-adjacencies it needs; in case 2b also the mirror image with x ~ 7 | part 2, without the proof: all 1,553 choices of w and x, inside or outside F, with all neighbourhoods in F; none gives a claw-free graph with (1) for the edge 08 | every bracket derived again; own program from the literal definition |
| Theorem B: H' has no triangle, no vertex joined to all others, the four cases | derived again, each x and w with all its conditions (different from p, q, x; not joined) | part 4: for all 52 labelled triangle-free graphs with at most 4 vertices the host is m.c.f. and has no three independent vertices, and the x and w named in the proof fit in every case | derived again; tested up to 5 vertices |
| Theorem C | derived again | part 4: L(R') is m.c.f. for 33 root graphs with at most 4 vertices | derived again; tested up to 5 vertices |
| Theorem D, reductions (a) and (b) | derived again; see points 3 and 4 | not tested | tested |
| Theorem D, the 60 graphs and their hosts | | part 5: the 7 hosts are m.c.f.; each of the 60 graphs is connected, claw-free, has three independent vertices and no adjacent twins, and its map is an induced embedding | his own enumeration of all graphs with at most 8 vertices (12,346 at order 8) leaves 0 graphs up to order 6, then 6 and 54, and they are the 60 recorded; run again by the reviewer (exit code 0) |

`verify.py` was read in full. `excluded` tries w and x as old or new vertices with every neighbourhood and is complete for the reason its text gives: a claw-free graph with F, w and x contains the claw-free induced subgraph on these at most 11 vertices. `leftovers` makes every claw-free graph with at most 8 vertices by adding one vertex after the other, and the line graphs are recognised by Krausz's partition into cliques. It accepts result.json and refused 15 wrong records of the reviewer: F without the edge 25, F with the edge 23 (in two forms, one with the edges out of order), another edge named, a host with one edge less, two images of a map exchanged, a map with a repeated image, one of the 60 graphs left out, one given twice, a line graph added, `largest` 9, a host that does not exist, a vertex as a string, a loop, a truncated file. `check_lemmas.py` and its `--self-test`, and the tests of the folder, pass.

1. **Wording, Theorem A, case 2b.** "By [w; 6, 7, x] and the automorphism we may assume x ~ 6: the assumptions w ~ 7 and w ~ 3 are kept, and x ~ 3 too." The assumption of the case, "w is not adjacent to 4", is not kept: the automorphism turns it into "w is not adjacent to 5". This does no harm, because the three brackets that follow use only facts on x (x ~ 6, x ~ 3, x not in F, x adjacent to neither 0 nor 8). The reviewer also ran the mirror image by hand: x ~ 7 gives x ~ 1 by [7; 0, 1, x], x ~ 5 by [7; 0, 5, x] and x ~ 2 by [5; 2, 8, x]. (Found by the helper and by the reviewer.)
2. **Wording, Theorem B.** "We may add to H an isolated vertex z, and an edge if H has none": the edge must have two new ends, since an edge between old vertices changes the given graph and an edge at z makes z not isolated. (Helper; the reviewer's program adds a new K2.)
3. **Wording, reduction (b).** "Take these for an edge ub of M" needs a neighbour b of u in M, which exists because M has no isolated vertex. The induction behind "so it is enough to look at connected claw-free graphs without two such vertices" is not written: G - v is claw-free with fewer vertices, and (a) and (b) are applied again. (Helper; checked by the reviewer.)
4. **A citation.** Reduction (b) is one direction of Lemma 1 of the source (p. 790, duplication of a vertex). PROOF.md proves it without naming it; the proof given is right.
5. **What the author's check covers.** `check_lemmas.py` tests Theorem C on line graphs of four graphs and never builds R'; for Theorem B it tests that the host is m.c.f., not the x and w named in the cases. Both are now tested by the reviewer's and the helper's programs.
6. **Not tested by the reviewer's own program:** that the 60 graphs are all that are left with at most 8 vertices (helper's enumeration and `verify.py` agree), and that none of the 60 is a line graph.
7. **Not opened:** the thesis of P. van den Berg (2007); arXiv:2606.24763; sections 3.2 to 4 of the source.

Programs: `docs/review-d/minimal_claw_free_hosts_fable_own.py` (reviewer; 73,373 checks, exit code 0, about a minute; it imports nothing from `problems/` and reads result.json as data). The helper's programs were run again by the reviewer where named above; they are not in the repository.

## Dead ends

None worth recording.
