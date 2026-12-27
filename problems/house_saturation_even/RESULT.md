# Result: House-saturated graphs with the fewest edges on an even number of vertices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

The house is the 5-cycle with a chord. For a graph with n vertices and e edges, x = 2e − 3(n − 1). For even n the house-saturated graphs with x = 1 have (3n − 2)/2 edges, which is
sat(n, house) for n = 6 and every even n >= 10 (`problems/house_saturation`). A *pendant triangle at h* is a pair of adjacent vertices of degree 2 that are both adjacent to h. Definitions, the four
families and all proofs are in PROOF.md.

**Partial: the list of extremal graphs for even n is proved for the graphs with a vertex of degree 1, and reduced to a bounded-looking but open question for the others.**

By a written proof (PROOF.md), which waits for a review by another account:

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

None yet. The folder waits for a review by account A (another model). For the reviewer: the proof to read is PROOF.md, sections 2 to 5; section 4 (Lemma 5) is the part that programs test least.
It cites 2.1, 2.2, 2.4 and 3.1 to 3.6 of `problems/house_saturation/PROOF.md`, which was reviewed at 80a9914 and is unchanged.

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
