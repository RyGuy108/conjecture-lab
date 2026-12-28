# Result: Graphs with exactly one k-factor

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): a graph with least degree k + 1 and exactly one k-factor exists for k = 3 and k = 5, and for no other k >= 3. This answers Problem 2.5 of Akbari, Ghodrati and Hosseinzadeh (2017) for every k.
- **The exact count behind it:** apart from k = 1, 2, 3, 5, a graph with exactly one k-factor that is not k-regular has at least k - floor(log2 k) vertices of degree k, and for every k >= 4 there is one with just so many.
- **By program, in CI:** the examples for k = 3 (72 vertices) and k = 5 (4,668 vertices), and graphs for k = 4, 6, 7, 8 with just k - floor(log2 k) vertices of degree k. The program checks that each has exactly one k-factor and counts these vertices; that no graph has fewer is the written proof.

The proof uses a theorem of Jackson and Whitty (1989), quoted from the source. Every claim is at novelty level `none`: four papers on the subject were not read, and Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Six graphs: the red edges are a k-factor, there is no other one, and the degrees | `uv run python problems/unique_k_factor_degrees/verify.py` | under 1 s |
| The theorem used, the lemmas and the bound on small and random graphs | `uv run python problems/unique_k_factor_degrees/check_lemmas.py` | 2 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 26 bad | `uv run conjecture-lab check` | |

Outside this folder an integer program found no second k-factor in the graphs for k = 3 and 5, and all graphs with at most 8 vertices for k = 4, and 10 for k = 6 and 7, agreed with the bound. The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** section 6 tells the graphs it describes (88 and 6,172 vertices) from the smaller recorded ones, which the old text confused, and names the hub of a merged piece; section 5 has a proof of the fact on degree sequences, and section 1 says that (1) holds for f-factors too. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `9369a3ed39461e5f4522063d5655b17e15b6344d`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Section 1: the argument for (1) uses only that two factors have the same red degree at every vertex, so it holds for f-factors; read against the argument. Section 5, the degree sequences: derived by hand. If deg u >= deg v + 2, then u has a neighbour w that is not v and not a neighbour of v, in both cases, u and v joined or not; putting vw in place of uw keeps the graph simple and changes the sum of the squares by 2(deg v - deg u + 1) < 0; so a graph with e edges and the least sum of squares has degrees with at most two neighbouring values, and these are determined by p and e. By program: for every such sequence with p <= 12 (349 sequences) the step of the proof, repeated from a random graph with e edges, ends at a graph with these degrees. Section 6: the pieces to be merged are now disjoint, the hub of the new piece is named, and there is no Q' for t = k; the numbers 88 and 6,172 for the graphs described and 72 and 4,668 for the recorded ones agree with remark 1 of the review below (88 by hand there; 6,172 by the helper's program there). They were not computed again. Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper session on the same model. The author is account A on another model. The lead reviewer re-derived sections 1 to 6 by hand, with all 21 steps of the list in section 6, opened the source, wrote a small program for the table of q and for (2), read how `search.py` builds the graphs of section 6, and re-ran the helper's program and its records. The helper re-derived the same sections separately, wrote the larger program and the wrong records, and opened the source. This is a review of correctness, not of novelty.

Commit read: eda3cb0d33a6cbc8a091a15b08db3ef3dc274679, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds, given the theorem of Jackson and Whitty, which is quoted and was not checked here. One sentence of section 6 about the recorded graphs is false (item 1 below); it is no step of an argument.**

| Statement | By hand (lead reviewer and helper, separately) | By the reviewers' programs, exact |
| --- | --- | --- |
| Section 1, (1) and (E) | each step | all 59,808 coloured graphs with 2 to 5 vertices and 24,112 random ones with 6 to 8, the f-factors counted one by one |
| Section 2, (JW) as it is used | only read: the statement agrees with Theorem 1.4 of the source | 6,890 two-edge-connected coloured graphs in which every vertex sees both colours: each has a second factor. This is a test, not a proof |
| Section 2, leaf blocks: B has more than one vertex, x' sees exactly one colour in B, types (R) and (B) | each step | 257 components with 515 leaf blocks, and G - D of the graphs of section 5 for k = 4, ..., 7 |
| Lemma B: the case red_H1(v) = 0, where v alone gives w(k-1); W1 >= 2w(k-1) from two disjoint leaf blocks; the sum for H is at least W1/q - k | each step | 90,763 pairs (H, x) for k = 6, ..., 9 |
| (i) for k >= 6: all vertices of G - D see both colours, W >= 2w(k-1), W <= k w(d) by convexity | each step | both bounds on G - D for the graphs of section 5 |
| The table of q for k = 6, ..., 15 | (program) | both parts of (2) with fractions for all ten values, by the lead reviewer and by the helper. For k = 3 and k = 5 no q on a grid of step 1/1000 satisfies (2) |
| (2) for k >= 16: 2^(3/4) <= q < 2; k q^(k-1-s) = 2 q^(k-1); 2 - q >= 1/(sk); 2435 against 1025; the factors 1.68 and 1.16 | each step | the middle inequality with whole numbers and (2) at q = (k/2)^(1/s) with 400 digits for k = 16, ..., 1000 (lead reviewer); rational enclosures of q for k = 16, ..., 400 (helper) |
| Lemma C and (i) for k = 4: the parity of T(H), T(H1) = T(H) + 4 - 2(4 - m), the three cases | each step | 26,211 pairs; the least T(H) found is 4 |
| Section 5: red degrees, the parity of m for even k (k - 1 and 1 or k - 3 are odd, the rest even), G not regular, the order of deletion and that each blue edge is a bridge when it is deleted | each step | the graphs built from the text for k = 4, ..., 24 and 31, 32, 33, 40; the k-factors counted from the definition for k = 4, ..., 7: exactly one |
| Section 6: the start piece, merging, the end, and the 3 + 18 steps | each step; each of the 21 steps lowers at most k different numbers by 1, leaves out the zeros, and uses only types made before | the pieces built from the text and compared with the definition of a piece |
| The Theorem on all small graphs | | (i) for k = 4 with 6 to 8 vertices, k = 6 with 8 and 9, k = 7 with 9 and 10, k = 8 with 10 and 11: no graph against it. The bound is not reached in this range, so this tests little |

Errors and gaps.

1. Section 6, last paragraph: "The graphs have 72 vertices for k = 3 and 4,668 for k = 5; verify.py checks them without use of this section." The graphs of result.json are not the graphs that section 6 describes. In section 6 the start piece has its own set Q of k + 1 vertices, and every merging with t < k adds one more set Q'. Built in this way with the smallest sets that are possible, the pieces of types 2, 11, 1 and {} for k = 3 have 6, 18, 25 and 44 vertices, so the graph has 88 (by hand, lead reviewer); for k = 5 it has 6,172 (helper's program). `search.py` (function `merged`) instead puts one set on each hub, which takes the k - 1 red edges of the start root and the left-over red edges of all later roots that use this hub; this gives 72 and 4,668. Both kinds of graphs have exactly one k-factor: the first by section 6, the second by `verify.py`, which uses only (E). Part (iii) of the Theorem is not touched. Section 7 ("the graphs of sections 5 ... and 6") and the status claim ("72 vertices", "4,668 vertices") repeat the numbers; for the recorded graphs they are right.
2. Section 6, "Merging": the definition of a piece asks for a hub, and the text does not say which vertex is the hub of the merged piece. The hub of the first piece will do, and so will that of the second. It is also not said that the two pieces are disjoint copies, and that Q' is empty when t = k.
3. Section 5: "A sequence of p numbers between 0 and p - 1 with at most two neighbouring values and an even sum is the degree sequence of a graph." No proof and no source. It is a known fact; the helper's program confirms all 11,290 cases with p <= 40.
4. Section 2 uses (1) for f-factors of subgraphs ("By (JW) it has a bridge"), while (1) is stated for the k-factor. The same argument gives it.
5. The answer to the question, "at least k + 2 is impossible for k >= 2 by Corollary 2.3 of the source": true and in the source, but not needed, because the graphs of section 6 have vertices of degree exactly k + 1.
6. STATEMENT.md, What is known: "examples with δ(G) = k + 1 for k = 1 and 2 (Figure 1)", and the same in `previous_best_source` of claims.toml. In the source, Figure 1(a) is "A graph with minimum degree 3 and a unique 1-factor", which is k + 2 for k = 1; only Figure 1(b) has least degree k + 1. The sentence of PROOF.md, "(For k = 1 and k = 2 see Figure 1 of the source.)", is about n_k = 0 and is right.
7. The source prints the reference as "J. Graph Theory 9 (1989), 577–580"; this folder has volume 13. The helper saw volume 13 in the Crossref record. "As quoted in the source" is therefore not exact for the volume. The paper of Jackson and Whitty itself was opened by neither reviewer.
8. RESULT.md, "By program, in CI: ... those with the fewest vertices of degree k for k = 4, 6, 7, 8": CI checks that these graphs have a unique k-factor and counts their vertices of degree k. That no graph has fewer rests on the proof.

`verify.py`: read line by line by the lead reviewer and by the helper. It checks the keys and types, each edge once, that the red edges form a k-factor, the number of vertices of degree k, and uniqueness by the deletions of (E) alone (bridges by a depth-first search); it does not count k-factors, and its argument does not need (JW). A record with its last entry dropped is accepted with a shorter CLAIM line.

The source (Akbari, Ghodrati and Hosseinzadeh) was opened by the lead reviewer and by the helper: Problem 2.5 is quoted word for word; Theorem 1.4 ("G 2-edge-connected, f: V(G) -> Z^+, unique f-factor, then some v has d_G(v) = f(v)") is (JW); Corollary 2.3 (i) and Corollary 1.5 are as STATEMENT.md says. Not opened: Jackson and Whitty; the four papers that STATEMENT.md lists as not read.

| What | Command | Result |
| --- | --- | --- |
| The helper's program (whole numbers and fractions; networkx for the list of graphs with 7 vertices, for bridges and for one matching test) | `uv run python docs/review-d/unique_k_factor_degrees_fable_check.py` | 362,368 checks, 0 failures, 73 s (run by the helper and again by the lead reviewer) |
| The table of q and (2) (lead reviewer) | `uv run python docs/review-d/unique_k_factor_degrees_fable_table.py` | 0 failures, 1 s |
| `verify.py` on 19 wrong records of the helper (run again by the lead reviewer): a wrong number of vertices of degree k; a cut list; floats; an edge out of range; a blue edge removed; a red edge made blue; a K_6 with 15 four-factors added, and alone; colours exchanged; a cut file; a wrong k; an isolated vertex; a truth value; a text; a blue edge that closes an alternating cycle; NaN; wrong order; a key twice | `uv run python problems/unique_k_factor_degrees/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy, and on the record without its last entry | the same | exit 0 each |

Only read: `check_lemmas.py`, `search.py` beyond the function `merged`. Not checked: the theorem of Jackson and Whitty; uniqueness for k = 5 (4,668 and 6,172 vertices) other than by (E); part (i) by program near its bound, other than on the graphs of section 5; the run for k = 6 with 10 vertices and the integer program named above.

## Dead ends

None worth recording.
