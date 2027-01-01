# Result: Neighbourhoods in line graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem A): the answer to Problem 1 is yes. For every n >= 7 there are connected graphs G and H with n vertices and the same neighbourhoods, where G is a line graph and H is not. There are none with at most 6 vertices, and one pair with 7.
- **Same standing** (Theorem B): the answer to Problem 2 is n >= 7. For these n there is a connected line graph with pairwise nonisomorphic neighbourhoods.
- **Same standing** (Theorem C): condition (C2) of Theorem 5 of the source cannot be weakened. For every graph in his set f there is a pair as in Problem 1 in which it is the only member of f that occurs. The graphs can be connected except for P_4, where G is never connected.
- **By program, in CI:** the statements for at most 7 vertices, by going through all graphs, and the 18 graphs that start the induction for Theorem B.

Every claim is at novelty level `none`: some older papers and three databases were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| All graphs with at most 7 vertices, and the 18 graphs | `uv run python problems/line_graph_neighbourhoods/verify.py` | 2 s |
| Every lemma and construction on small cases, from the definitions (list in PROOF.md, section 5) | `uv run python problems/line_graph_neighbourhoods/check_lemmas.py` | 6 s |
| Eight wrong variants, all noticed | `... check_lemmas.py --self-test` | 3 s |
| Controls: 2 good, 21 bad | `uv run conjecture-lab check` | |

verify.py and search.py share no code. The first makes its own list of graphs, shows by counting that none is missing, and tests line graphs from the definition; the second uses the list of graphs and the line graph algorithm of networkx. Before the folder was made, two other programs had gone through all graphs with at most 10 vertices in which every neighbourhood is some K_r ∪_t K_s, with the same result for at most 7 vertices, and the construction for Theorem B had been checked for n up to 3000 by degrees and triangles.

The proof was written by account A and read again line by line on the same model while it was put into this form, Theorem C with special care. That reading changed three things: Lemma 3 is now stated for k >= 2, since its proof does not hold for k = 1, where more degrees are equal (that case is not used), Theorem C (d) does not need Theorem 5 of the source, and the exceptional isomorphism in Lemma 1 plays no part.

## Review

**PROOF.md changed after the review below (2026-12-28, account A), and the change was reviewed by account D on 2026-12-31 (next paragraph):** Lemma 4 has the two reasons that were missing, the remark in section 2 has an example with its proof, and van Rooij and Wilf have a reference. No theorem changed.

**Review of this change by account D, 2026-12-31.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer went through the new example and the two reasons of Lemma 4 by hand before reading the helper's report, wrote a check of the example, and ran the helper's programs again. The review is for correctness only and does not judge novelty. Commit read: `02c46a17dbf7d8d27f621012fe93d7d8b2cfe68d`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand. The example in the remark of section 2: for the triangle xyz with two leaves at z and u = xy, the neighbours of u in U = L(R) are p = xz and p' = yz, which are adjacent, so N_U(u) = K_2; p, p', u and p, p', q are triangles of G, u and q have no common end, the new vertex g is adjacent to u and to neither p nor p', and q' is adjacent to p, p' and q; so Lemma 2 applies and G is not a line graph. Lemma 4 (i): the only new edge at a vertex of B_k is T h_0; a triangle through it would need a common neighbour of T and h_0, and h_0 has no neighbour in B_k but T; so the edges of B_k at T keep the degree of their other end and their number of triangles, and stay different; T is the only vertex of degree 2k + 3. Lemma 4 (ii): a leaf lies in no triangle, so taking z away changes no number of triangles in F; h_0 loses z and gains T; T h_0 lies in no triangle, because the neighbours of T are in B_k and those of h_0 in F; so the edges of F without z keep their types. By program, with integers: N_U(u) = K_2, the adjacencies named, and that G is not a line graph, decided by Krausz's criterion (a search for a split of the edges into complete subgraphs with every vertex in at most two), which does not use Lemma 2; with u at a leaf the same test finds that G is a line graph and H is not (the reviewer's `docs/review-d/proof_wording_2_fable_checks.py`, part 2). The helper's `docs/review-d/line_graph_neighbourhoods_fable_change.py` decides the same in three ways (Krausz, a search for a root, and `inverse_line_graph` of networkx), after testing its own test against a root search on all graphs with at most 5 vertices, and finds that u is an edge at a leaf in no root of U; its `line_graph_neighbourhoods_fable_lemma4.py` builds B_k and the graphs of Lemma 4 (i) for k = 3 to 9, m = 2 to 6, and 48 graphs for (ii), and finds the types different. One remark on wording: after Lemma 2, "which the source cites as [11]": [11] is an entry of the list of references of the source (p. 435); in its running text the helper found only "even triangles [10]" (p. 427). The data of the paper of van Rooij and Wilf agree with the record of doi:10.1007/BF01904834; the paper itself was not opened, as the text says.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every lemma, the induction and every construction by hand, read the source in its text (pp. 427 to 436), read `verify.py` line by line and fed it 11 records of his own. The helper re-derived the proof separately, wrote the program and made 34 records; the reviewer ran the program and the records again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: 50cb84b24ef9bd14cf91d78d7cc96035d7c3136b, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No error was found in Lemmas 1 to 4, the induction or Theorems A, B and C. The statements for at most 7 vertices rest on `verify.py`, as PROOF.md says; the helper's program found the same with its own list of graphs. The points below are wording and small steps that are not written out.

| Statement | By hand | By the helper's program, nothing taken from this folder; a line graph is found by a search for a root |
| --- | --- | --- |
| Lemma 1, the formula | yes: an edge uw meets an edge vw' exactly if w = w' | all 12,342 edges of the 1,245 graphs with 2 to 7 vertices |
| Lemma 1, the exception | yes: for s >= 2 a complete subgraph with vertices in both parts has two vertices, so s, then r, then t can be read off; for s = 1 the three graphs | all (r, s, t) with s <= 7 |
| Types and neighbourhoods (section 1) | yes: an edge of type ({2, 2}, 1) lies in a triangle uvw, and uw, vw then have the same type | the same 1,245 roots |
| Lemma 2 | each step: an edge outside a triangle of the root meets 0 or 2 of its edges | all graphs with at most 7 vertices: 709 have such triangles, and none of them is a line graph; without "not adjacent" it fails |
| Theorem A, the two graphs | every neighbourhood of H and of G written out; H by Lemma 2 with a neighbour of u and with e; G from the root with y', z, z', z'' | 609 choices of a root with at most 7 vertices and a leaf; paths for n = 7, ..., 30; G compared edge by edge with the line graph of the root of the text |
| Theorem A, at most 7 vertices | not by hand | the helper's own list of all graphs (1, 2, 4, 11, 34, 156, 1044 of them): no pair with at most 6 vertices, one with 7, which is the recorded one; the reviewer matched the recorded pair with section 2 by hand (u = 0, c = 4, a, b = 1, 2 in G; d = 4, u = 3 in H) |
| Lemma 3, with k = 2 | every degree; the only pairs of equal degrees are {r, q} and {y, l_2}, also for k = 2, where the degrees are 6, 5, 4, 3, 3, 2, 1, 2; the triangles on r x_i (k) and q x_i (k - 1) | k = 2, ..., 14, each sentence; the line graph itself for k <= 8; with q joined to w it fails |
| Lemma 4 (i) | every case m = 0, ..., 6: the degrees and the types of the new edges; the edges at T (item 4) | k = 3, ..., 10 and m = 0, ..., 6 |
| Lemma 4 (ii) | yes (item 4) | k = 3, ..., 9, 44 graphs F, every leaf, 441 cases; with largest degree k + 1 it fails |
| The induction and its bounds | b_3 = 21, b_4 = 31, b_(k+1) - b_k = 2k + 4, m <= 2k + 3; k = 3 only for n = 21, ..., 26, where m <= 5; the four cases of m: at most 11; 12 to 20, where k >= (m - 3)/2 is a whole number; 27 to 30, where k >= 12; and k >= k'(k' + 3)/2 >= 2k' + 3 | F(n) built for n <= 3000 by types and for n <= 220 on the line graph itself; the bounds for n <= 300,000; m = 12, ..., 20 and 27, ..., 30 with the least k |
| Theorem B, at most 6 vertices | not by hand | no line graph with 2 to 6 vertices has pairwise nonisomorphic neighbourhoods |
| Theorem C (a) | every neighbourhood in G and H for s >= 1, the root of G, 3s + 7 vertices | s = 1, ..., 9; with e and g at p_2 it fails |
| Theorem C (b): the core, the disconnected pair, the connected pair | every neighbourhood of the core; both lists type by type: one K_2, four K_1 ∪_1 K_s, three K_s ∪_1 K_s, two τ and 6(s - 2) K_s apart from the frame; 2s + 6 and 6s + 22 vertices counted from both roots | s = 2, ..., 8, connected for s = 3, ..., 8; "connected for s = 2" fails |
| Theorem C (c) | the same: six τ, six K_s ∪_2 K_s (C_4 in the disconnected pair) and 6(s - 3) or 2(s - 2) K_s; 2s + 8 and 6s + 18 vertices | s = 3, ..., 8; with five edges in the core it fails |
| Theorem C (d) | each step: (*); one of w, z is a leaf; Case 1 with 5 or 6 edges; Case 2 with 6 or 7 edges; the pair with 7 vertices has K_1 ∪ K_2 and K_2 ∪ K_2 | all 11,461 connected roots with at most 11 edges: exactly the four of the text have P_4 as their only neighbourhood from f, and none of them has a partner H |
| Theorem 5 (C2) of the source | quoted, not proved here | agrees on the 535 graphs with at most 7 vertices that it speaks about |

Errors and gaps. None of them changes a theorem.

1. STATEMENT.md, "What is known": "a graph with n >= 2 vertices and pairwise nonisomorphic neighbourhoods exists exactly for n >= 6 (Sedláček 1981 as quoted in the source; ...)". The source says only that Sedláček "has found for every n ≥ 6 a connected graph on n vertices with nonisomorphic neighbourhoods". "exactly" is not in the source; the reviewer did not open the second work named there. (The helper's list has none for n = 2 to 5.)
2. Section 1, after Lemma 2: "(This is the observation about odd triangles behind the theorem of van Rooij and Wilf.)" No reference is given. The source lists the paper as its [11]; it was not opened. Nothing rests on it.
3. Section 1, "by Lemma 1 it could fail only if R had an edge uv of type ({2, 2}, 1) and one of type ({1, 3}, 0)". The second part of Lemma 1 is for s >= 1. An edge of type ({1, 1}, 0) has the empty neighbourhood, which is not mentioned; it differs from all others.
4. Lemma 4 (i), "they stay different from each other and from those of the other edges": no reason is given for "from each other". It is that two edges at T differ in the degree of the other end or in the number of triangles, and neither changes, since h_0 has no neighbour in B_k but T. In (ii), "z lies in no triangle, so the edges of F without z keep their types" also needs that the new edge T h_0 closes no triangle, which holds because T has no other neighbour in F.
5. Section 0 and (a): "K_2 ∪ K_s for s >= 1". For s = 1 this is K_1 ∪ K_2, against the convention r <= s.
6. Section 2, Remark: "It is needed that u comes from an edge at a leaf of the root: it would not be enough that N_U(u) is complete." No proof or example is given. The helper's program finds roots in which N_U(u) is complete, u is not at a leaf and G is not a line graph.
7. claims.toml: "Problem 1, p. 434". The problem ends on p. 435, as STATEMENT.md says.

`verify.py`: read line by line. It makes its own list of all graphs with at most 7 vertices and proves by the count of labelled graphs that none is missing, finds line graphs by a search for a root, checks each recorded root (number of edges, connected, a vertex of degree 1, the bound on the degrees that the induction uses, pairwise nonisomorphic neighbourhoods of the line graph itself) and compares the recorded pairs with all pairs it finds. Sound. It does not look at Theorem C or at the lemmas, which RESULT.md does not say either. It refuses a true root in which one label is not used, as "not connected".

The source was read by the reviewer in its text, and the helper compared the signs of Problems 1 and 2 with the images of pp. 434 and 435: both problems, the set f and Theorem 5 (p. 430) are as STATEMENT.md gives them. The source's Lemma 1 has the condition deg(v) >= 2 and its family has "s ≥ 1"; PROOF.md treats the other cases itself. Not opened: Sedláček's papers, the paper of van Rooij and Wilf, and the works that STATEMENT.md lists as not read. None is used in the proof.

| What | Command | Result |
| --- | --- | --- |
| The helper's program, with nine wrong variants that must fail | `uv run python docs/review-d/line_graph_neighbourhoods_fable_check.py` | 75,820 checks, 0 failures, 19 s; all nine noticed |
| `verify.py` on 9 wrong records of the reviewer: the path with 7 edges as the root for n = 7; a root with a vertex far away; the pair with G and H exchanged; H replaced by G; no pair; a number as text; the roots for 27 and 28 exchanged; a root one edge short; the pair given twice, once renamed | `uv run python problems/line_graph_neighbourhoods/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy and on the pair with its vertices renamed | the same | exit 0 each |
| `verify.py` on the helper's 34 records | the same | 32 exit 1, among them the true root with an unused label; 2 true ones exit 0 |

Read in part: `check_lemmas.py`. Not read: `search.py`, `test_problem.py`, the controls. Not checked: the reviewer wrote no second program for this folder, so the program column is the helper's, run again by the reviewer; for n, k and s beyond the ranges above the statements rest on the hand derivation; the proof of Theorem 5 of the source.

## Dead ends

- No proof without a program was looked for in the cases with at most 7 vertices.
