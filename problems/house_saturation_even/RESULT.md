# Result: House-saturated graphs with the fewest edges on an even number of vertices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

The house is the 5-cycle with a chord. For a graph with n vertices and e edges, x = 2e − 3(n − 1). For even n the house-saturated graphs with x = 1 have (3n − 2)/2 edges, which is
sat(n, house) for n = 6 and every even n >= 10 (`problems/house_saturation`). A *pendant triangle at h* is a pair of adjacent vertices of degree 2 that are both adjacent to h. Definitions, the four
families and all proofs are in PROOF.md.

**Partial: the list of extremal graphs for even n is proved for the graphs with a vertex of degree 1, and reduced to a bounded-looking but open question for the others.**

By a written proof (PROOF.md), reviewed for correctness by account A on another model (Review, below):

1. **Pendant triangles** (Lemmas 1 to 3). Removing a pendant triangle from a house-saturated graph gives a house-saturated graph with the same x. Adding one at h gives a house-saturated graph exactly if
   every vertex is within distance 2 of h and every edge at h lies in a triangle or a 4-cycle ("h is eligible"). Adding several works exactly if the vertices they are added at are eligible and pairwise adjacent.
2. **Four families** (Theorem 1). D(i, j), Q(i, j), R(i, j) (i >= j >= 0) on 6 + 2(i + j) vertices and B'(i) on 8 + 2i vertices are house-saturated with x = 1 and pairwise non-isomorphic. Each is a base graph
   (D, Q, R on 6 vertices, B' on 8) with pendant triangles at one or two vertices. For even n >= 10 that is 3(floor((n − 6)/4) + 1) + 1 extremal graphs: 7, 7, 10, 10, 13, ... for n = 10, 12, 14, 16, 18.
3. **A vertex of degree 1** (Theorem 2). For every even n >= 6, the house-saturated graphs with (3n − 2)/2 edges and a vertex of degree 1 are exactly the D(i, j) and Q(i, j) with i + j = (n − 6)/2. The proof shows
   that such a graph without a pendant triangle has at most 8 vertices (Lemma 5), and uses the enumeration for n = 6 and 8.
4. **Minimum degree 2** (Theorem 3). For even n >= 10, a house-saturated graph with (3n − 2)/2 edges and minimum degree at least 2 is an R(i, j) or B'(i), unless removing its pendant triangles ends in a
   graph without a pendant triangle, with x = 1 and minimum degree 2, on at least 10 vertices.
5. **Blocks** (Corollary). With a vertex of degree 1: one or two single edges, (n − 6)/2 triangles, and one block that is K_4 or K_{1,1,3} (5 vertices). In the families with minimum degree 2: triangles
   and the 6-vertex graph R or the 8-vertex graph B'. These are the blocks on 5, 6 and 8 vertices that `problems/house_saturation/RESULT.md` mentions.

By computation:

6. All house-saturated graphs with (3n − 2)/2 edges, from the definition: n = 6: D, Q, R; n = 8: D(1,0), Q(1,0), R(1,0), B'(0) and two more, N_1 and N_2, which have no pendant triangle and no
   eligible vertex (none of the six is extremal: sat(8, house) = 10); n = 10: the 7 family members. In CI (verify.py for 6 and 8, check_lemmas.py for 10).
7. The lists for n = 12 and 14 recorded in `problems/house_saturation/result.json` (7 and 10 graphs) are exactly the family members (CI). That these lists are complete is known only off CI: see the table.
   So for n = 10, 12, 14 the four families are all extremal graphs, and item 4's exception does not occur with 10, 12 or 14 vertices left.

**Not established.** That the four families are all extremal graphs for every even n >= 16. What is missing is exactly this: no house-saturated graph with x = 1, minimum degree 2 and no pendant triangle on
16 or more vertices. No such graph is known; on 6 and 8 vertices there are four (R, B', N_1, N_2), on 10, 12, 14 none.

**The list for n = 16 was not computed.** It is not cheap here: this machine has no nauty, the enumeration of `search.py` needs 14 s for n = 10 and 24 minutes for n = 12, a factor of about 100 for two more vertices, and
the reviewer's C generator of `docs/review-d` needed 2.1 · 10^9 extensions for 15 vertices and is written for at most 15. The families predict 10 graphs for n = 16; by item 3 exactly 6 of them have a vertex of degree 1,
and that part is proved.

**On novelty.** Every claim has level `none`. No description of these graphs was found, but the search is incomplete (STATEMENT.md). The family D(i, 0) is in `problems/house_saturation/PROOF.md`, 7.5,
and the lists for n <= 14 are that folder's.

## How it was checked

Python 3.13, one core of a laptop, 2026-12-27.

| What | Command | Time | Where |
| --- | --- | --- | --- |
| Item 6 for n = 6, 8 by its own enumeration; every recorded graph and every family member with at most 16 vertices from the definition; item 7's comparison | `uv run python problems/house_saturation_even/verify.py` | 3 s | CI |
| Controls: 2 good, 16 bad | `uv run conjecture-lab check` | | CI |
| Every lemma of PROOF.md from the definitions (7332 cases); item 6 for n = 10; family members up to 22 vertices | `cd problems/house_saturation_even && uv run python check_lemmas.py` | 25 s | CI (through pytest) |
| The two programs against each other and against a brute-force house test | `uv run pytest problems/house_saturation_even` | 28 s | CI |
| The record | `uv run python problems/house_saturation_even/search.py` | 15 s | off-CI; `test_record_is_what_search_finds` in CI |
| All house-saturated graphs on 11 vertices with x <= 2: 34 (6 with x = 0, 28 with x = 2), 5 of them without a pendant triangle, all with x = 2 | `uv run python problems/house_saturation_even/offci_enumerate.py 11 2` | 174 s | off-CI |
| All house-saturated graphs on 12 vertices with x <= 1: 7, all with x = 1, and they are the 7 family members; none without a pendant triangle | `uv run python problems/house_saturation_even/offci_enumerate.py 12 1` | 1412 s | off-CI |
| Completeness of the lists for n = 12, 14 | recorded in `problems/house_saturation/RESULT.md`: nauty's geng with two filter programs (account B), and the generator `docs/review-d/house_saturation_fable_gen.c` (account D's review), which found 7 and 10 extremal graphs, the same classes | | off-CI, not rerun here |

- verify.py and search.py share no code: verify.py keeps sets of neighbours and looks for a triangle with a path on two more vertices; search.py keeps bitmasks and looks for a 5-cycle with a chord. Both were
  written by account D. `test_problem.py` compares each with a test over all orders of all five vertices.
- check_lemmas.py imports search.py. It tests "house-saturated" from the definition and compares with the rule of each lemma; it never takes a value from a formula of PROOF.md.
- PROOF.md, section 7, lists what no program reaches: statement 4.3, the case analysis of 4.4 to 4.6 beyond three cases on 6 vertices, and everything about 16 or more vertices.

Written by account D on `claude-fable-5-2`, with no helper.

## Review

### Review by account A, 2026-12-27 (PROOF.md, every section)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). Author: account D on `claude-fable-5-2`, so this is a review by a different model for correctness. It is not a novelty review: the
literature search was not repeated, and nothing here is called new.

Commit read: 854d62a9; the folder was last changed in PR 223. `reviewed_commit`: 9ac5d6454ea6ba3f82399bbbb3da49f96bfb856f, which adds this section, the reviewer's programs, the correction below and the
sentences about review. No receipt: the status stays `partial`.

**Verdict: Lemmas 1 to 5 and Theorems 1 to 3 hold. No gap found. One sentence of the Corollary was false for n = 8 and is corrected.** Every step of sections 2 to 5 was worked through again by hand,
and so were 2.1, 2.2, 2.4 and 3.1 to 3.6 of `problems/house_saturation/PROOF.md`, which it cites; none of them assumes a number of edges.

| Statement | By hand | By the reviewer's programs |
| --- | --- | --- |
| Lemma 1, Lemma 2 | hold | all 158 house-saturated graphs with 5 to 10 vertices and x <= 3 or 11 vertices and x <= 2: 171 and 1,473 cases |
| Lemma 3, Lemma 4 | hold | Lemma 3 for two triangles at different vertices of the graphs with at most 9 vertices: 1,698 cases; Lemma 4 only read |
| 3.1 to 3.4, Theorem 1 | hold | the members for every even n <= 26: house-saturated, x = 1, pairwise non-isomorphic, the number of the formula; 3.4 only read |
| 4.1, equation (1), inequality (2), 4.2, 4.4 to 4.6 | hold | not one by one, but see part D |
| 4.3 | holds, and more is true (below) | part E |
| Lemma 5 | holds | part D |
| 5.1 | holds | the lists for n = 6 and 8 by another enumeration: the same 3 and 6 graphs |
| Theorem 2, Theorem 3 | hold | the lists for n = 10 and 12 are the 7 and 7 family members; for n = 14 with minimum degree 2 they are R(4,0), R(3,1), R(2,2), B'(3) |
| Corollary | 1 and 3 hold; 2 needed "n >= 10" | only read |
| Section 6, the counts | | 3 + 3 primitive graphs with x = 1 on 6 and 8 vertices, none on 10 and 12; 6 with (n, x) = (9, 2), 32 with (10, 3), 5 with (11, 2) |

**Corrected.** Corollary, item 2, said "(in particular if n <= 14)" for every even n >= 6. For n = 8 the graphs N_1 and N_2 have x = 1 and minimum degree 2, and their blocks are not the ones listed; case 1 of
Theorem 3, to which the sentence refers, is about n >= 10. The item now begins with "If n >= 10". No other statement used it.

**Statement 4.3 can be replaced by a contradiction.** Its proof finds a child c of z and a child t of y that are adjacent. Then z y t c is a 4-cycle, and a is adjacent to z and y, two consecutive
vertices of it: by (H) G has a house. So the case never occurs, and the statement becomes: *no upper neighbour of a Z-component lies in a component K_2 of G[V_2].* With 4.2, both upper neighbours would then lie in two different components K_3,
against m_3 <= 1, and that is all of 4.4. The proof as written is right; it draws a conclusion from a case that is impossible. This is also why no search found a test case for 4.3 (Dead ends): there is none in a house-saturated graph.
The text of section 4 was left as it is; the author may want to shorten it.

**The reviewer's programs** (`docs/review-a/house_saturation_even_check.py`, which compiles `house_saturation_even_enum.cpp` and `house_saturation_even_layers.cpp`; nothing is imported from `problems/`):

```sh
python3 docs/review-a/house_saturation_even_check.py           # exit 0, 113 seconds
python3 docs/review-a/house_saturation_even_check.py --more    # exit 0, about 5 minutes with other work on the machine: also n = 14 with minimum degree 2, and one more case of D
```

- A. All connected house-free graphs with few edges, one vertex at a time, with a canonical form of the reviewer's. For n = 14 only the graphs with minimum degree 2, which come from a graph on 13 vertices by a vertex of degree 2
  (reason in the program). Those with a vertex of degree 1 are Theorem 2.
- B, C. The lemmas and the families, from the definitions.
- D. Lemma 5 without its cases: every graph that the layers, equation (1) and inequality (2) allow, with at most two Z-components (one if m_3 = 1, l = 3 and m_2 >= 1) with different upper neighbours, tested from the
  definition: the only house-saturated ones have 6 vertices, D(0,0) and Q(0,0). By 4.2 and the remark on 4.3 there are no such Z-components at all, so the part without them is already everything.
- E. The vertices named in 4.3 with every choice of up to three more vertices in V_3 (up to two if z' is in a K_3): 939 house-free graphs, and joining x and y makes a house in none.

**Near misses for verify.py** (not in the repository): 17 altered records, all rejected, among them N_1 left out, N_1 given twice under both names, the names of R(1,0) and B'(0) exchanged, `fewer` 0, a list for n = 14 with one graph
missing or repeated, a graph on 10 vertices in the list for 12, one bit of a graph6 code changed, a count one too high, `small_to` 10 and `true`. The unchanged record passes.

**The folder's own checks at the commit read:** verify.py exit 0; check_lemmas.py exit 0, 7,332 cases, 0 failures, 23 s.

**Small remark** (nothing applied): proof of Lemma 2, case x1 = h: that x2 is not t is used and not said; it holds because N(t) = {s, h} and x3 would have to be a third neighbour of t.

**Not checked:** novelty and the literature. The value of sat(n, house) (Theorem A of the other folder) is taken from there. The list for n = 14 with a vertex of degree 1 was not enumerated here. Nothing was tried for 16 or more vertices, which stay open.
search.py, test_problem.py and offci_enumerate.py were not read in full.

## Dead ends

- **"A graph without a pendant triangle has many edges."** The guess was e >= 2n − 5 for a house-saturated graph without a pendant triangle, which would have bounded the number of vertices at once. It is false:
  there are 5 such graphs on 11 vertices with x = 2, that is 16 edges (`offci_enumerate.py 11 2`), and 32 on 10 vertices with x = 3.
- **Minimum degree 2 without a pendant triangle, for all n.** Not attempted beyond the enumeration. The leaf case is short because of 3.3, 3.4 and 3.6 of the odd-n proof; for minimum degree 2 the count of its
  sections 4 and 5 would have to be redone with one spare half unit, and the two graphs N_1, N_2 on 8 vertices show that the case list is not empty.
- **A test case for statement 4.3.** No house-saturated graph with a vertex of degree 1 in the pool (124 enumerated graphs, 204 random ones) has a Z-component whose upper neighbours are different with one of them in
  a component K_2 of G[V_2]. A second random search that plants this configuration (a vertex of degree 1, its neighbour, a triangle and the two edges, then greedy completion with those vertices frozen) made about
  460,000 attempts in 100 s and none was house-saturated. So 4.3 rests on the written argument alone.
- **n = 16.** Not computed (above).
- **Where the record went.** The task asked for a new file; this is a new folder instead. A new proof inside `problems/house_saturation` would have meant taking that folder's `reviewed_commit` out
  (METHOD.md, section 6), which would have changed its badge in the README, and the paper built on it is being submitted as it is. Nothing in `problems/house_saturation` or `papers/house_saturation` was changed.
