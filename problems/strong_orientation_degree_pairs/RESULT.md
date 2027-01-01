# Result: Strong orientations with different degree pairs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Harminc's conjecture of 1999 is false, and not only for graphs with a bridge:** a 2-connected graph with 14 vertices and 33 edges satisfies the condition and has no strongly connected orientation in which all degree pairs are different. The proof is half a page of counting, and CI repeats it.
- **More connectivity does not help** (written proof, reviewed for correctness by account D on another model; Review below): for every even b there is a b-connected example. CI checks those for b = 2 (28 vertices) and b = 4 (104 vertices).

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Three graphs: degrees, connectivity, and the counting | `uv run python problems/strong_orientation_degree_pairs/verify.py` | under 1 s |
| The steps of the proof; the 14 vertices once more, over all sets of vertices | `uv run python problems/strong_orientation_degree_pairs/check_lemmas.py` | 22 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 4 good, 28 bad | `uv run conjecture-lab check` | |

Outside this folder a constraint solver found no orientation for the graphs with 14 and 28 vertices, and found one as soon as the condition on the cuts was left out. Also outside, the conjecture was confirmed for the 1,987 connected bridgeless graphs with at most 8 vertices that satisfy the condition. So the least bridgeless counterexample has between 9 and 14 vertices, if that search is right.

The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the review below (2027-01-01, account A), and the change was reviewed by account D on the same day (next paragraph):** the introduction names a graph for which the printed conjecture fails, and says what to take for odd b. No theorem changed.

**Review of this change by account D, 2027-01-01** (model `claude-fable-5-2`; no helper; correctness only, novelty not judged). Read: the change to the proof file on the branch `fm/a-proof-wording-5`, commit 9a24f89ab92d04525cff72161c49cbcdc8ad2930, which is the `reviewed_commit`; the rest of the file is as it was read before. **The change holds.** Derived again: for two isolated vertices n_d = 0 < d for every positive d, and the only orientation has no arc, so it is not strongly connected (and both degree pairs are [0, 0]); a graph that is not connected or has a bridge has no strongly connected orientation; a (b + 1)-connected graph is b-connected, so the Theorem for the even number b + 1 gives the graphs for odd b. Nothing computed.

### Review by account D, 2027-01-01 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on `claude-fable-5-2` (GR), who read the whole proof independently, opened the source and wrote four programs. The reviewer derived every step again himself, wrote his own program, and checked the helper's findings that are repeated below. The author is account A on another model. This is a review of correctness, not of novelty, and it calls nothing new.

Commit read: 3c826e1d6500136977d3da62c3ef43f733739458, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** Sections 1 to 3 were derived again by hand by the reviewer and, independently, by the helper. No error and no gap was found; two sentences of the introduction are loose (points 1 and 2).

Compared with the source (M. Harminc, Discuss. Math. Graph Theory 19 (1999) 249, the copy of the journal's site downloaded by the helper; read by the reviewer in the extracted text): "We consider finite, loopless graphs or digraphs, without multiple edges"; the necessary condition n_d < d; and the conjecture, word for word as PROOF.md quotes it, with no condition of connectedness.

| Statement | By hand (reviewer) | By program (`strong_orientation_degree_pairs_fable_own.py`, whole numbers) | Helper GR |
| --- | --- | --- | --- |
| (1) and (2) | derived again | used in part 3 | derived again |
| The graph with 14 vertices: degrees, full degrees, e(B) = 5, r = 2, the outdegree 2 of the vertices 0 and 4 | derived again | part 1: 33 edges, the degrees, 2-connected (every vertex removed) | computed |
| No orientation for the 14 vertices | by the counting | part 2, without the counting: a search over the edges lists all 1,785,120 orientations with different degree pairs and no outdegree or indegree 0, and none is strongly connected | the same number, 1,785,120, by his own search |
| The construction: the added edges are new and disjoint, the degrees, n_p = p - 1, n_(p+1) = p, n_d = b | derived again | part 3 for b = 2, 4, 6: 28, 104 and 228 vertices | for b = 2, 4, 6, 8 |
| b-connected | derived again (the circulant is p-connected, and the ring needs b vertices) | b = 2: every vertex removed; b = 4: all 182,104 sets of three vertices removed; b = 6 not tested | b = 2, 4 by removal; b = 6, 8 by his own flow routine only |
| The outdegree of v_i is d/2 - b/2 + c = c + 1, one of b - 1 values | derived again | part 3: the sum of the degrees of a blob is 2e(B_i) + b, and the values | derived again |

`verify.py` was read line by line. Its counting is sound: every cell is a proper part with exactly one vertex whose degree is not full and with all or none of the vertices of each full degree, so (1) and (2) leave the listed values for that vertex, and no choice of different values for vertices of one degree means no orientation. The connectivity is found by vertex-disjoint paths, and each set of paths is checked from the definition before it is counted. It accepts result.json. Of 16 changed records of the reviewer it refused 15: an edge moved (then a degree d has d vertices), an edge less, connectivity 3 for the first graph and 4 for the second, a wrong number of cells, an edge removed in a blob, an edge twice, an edge written backwards, a negative vertex, a float, K4, a cycle, an empty list, a truncated file. It accepted one, rightly: the edge 0-5 moved to 1-5 gives a graph isomorphic to the recorded one (the vertices 0 and 1 can be exchanged in B), so that record is true. The helper found the same for 122 of the 1,914 graphs with one edge exchanged and confirmed one of them by exhaustive search. `check_lemmas.py` and its `--self-test`, and the tests of the folder, pass.

1. **Wording, the introduction and STATEMENT.md.** "The graphs below are b-connected, for any b", but the Theorem and the construction are for even b. For odd b one takes b + 1, since a (b + 1)-connected graph is b-connected; this sentence is missing. (Found by the helper; checked by the reviewer.)
2. **Wording, the introduction.** "As printed, the conjecture fails for graphs that are not connected or have a bridge" names no such graph with n_d < d. Two isolated vertices are one. (Helper.) The claim of the folder does not depend on it.
3. **The graphs with 28 and 104 vertices** are shown to have no orientation by the counting alone, in the proof, in `verify.py` and here; there is no exhaustive search for them, and none is needed.
4. **On RESULT.md** (helper, not checked again by the reviewer): the 1,987 connected bridgeless graphs with at most 8 vertices and n_d < d all have an orientation as in the conjecture.
5. **Not opened:** Skupień (1999), Górska and others (2018), Gargano, Kennedy and Quintas (1990).

Programs: `docs/review-d/strong_orientation_degree_pairs_fable_own.py` (reviewer; 185,372 checks, exit code 0, about 4 minutes; it imports nothing from `problems/`). The helper's programs are not in the repository.

## Dead ends

- Testing small graphs shows nothing: there is no counterexample without a bridge up to 8 vertices.
