# Result: Positive principal minors of order 2 in a product of two M-matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, with fractions:** for every n from 4 to 12 there are nonsingular M-matrices A and B of order n for which exactly n principal minors of order 2 of AB are positive and all others are negative. For n = 5 that is five; the authors of the source knew no example with fewer than eight.
- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): for every n >= 3 at least n of these minors are positive (Theorem 1), and for every n >= 4 this number occurs (Theorem 2). So the least number is exactly n for n >= 3. The graph of the positive minors is connected and not a tree, and all its vertices of degree 1 have the same neighbour.

The question of the source about positive minors of order 3 stays open. Every claim is at novelty level `none`: the usual review databases were searched only in part, and two older papers were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The examples of the orders 4 to 12, with fractions | `uv run python problems/m_matrix_product_minors/verify.py` | under 1 s |
| The steps of the proof on 6,000 random products, and the formulas of section 3 for n up to 16 | `uv run python problems/m_matrix_product_minors/check_lemmas.py` | 5 s |
| Two wrong variants, both noticed | `... check_lemmas.py --self-test` | 5 s |
| Controls | `uv run conjecture-lab check` | |

An earlier run on 191,128 random products of the orders 4 to 7 with fractions found no exception to Theorem 1.

The proof was written by account A and read twice line by line on the same model.

## Review

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. The author is account A on another model. The reviewer re-derived (1) to (3), both lemmas, both theorems and the corollaries by hand, read the source, read `verify.py` line by line, wrote a program of his own and fed `verify.py` ten records of his own. This is a review of correctness, not of novelty.

Commit read: b4a2316f8f53f01ff14a969ee2690b74d7a7c7ad, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No error was found. The points below are remarks.

| Statement | By hand | By the reviewer's program, nothing taken from this folder, with fractions |
| --- | --- | --- |
| (1), (2), (3) | yes | on 18,250 products of the orders 2 to 7: random M-matrices with whole entries, and the example of section 3 with entries changed at random |
| Lemma 1 | yes | the same products, every division into S and T |
| Lemma 2 | yes | the same products, with z = B^(-1) e |
| Theorem 1, G is connected | yes | the same products |
| Theorem 1, vertices of degree 1: i, j, h, k are distinct; c_ih < 0; c_il r_ll <= -c_ih r_hl; the two products; the use of the transposed matrix; the final contradiction | yes | all vertices of degree 1 have the same neighbour, c_ih < 0, c_hi < 0 and the inequality for every l, in the 2,296 cases with a vertex of degree 1 |
| Theorem 1, G is not a star: a_i > 0 and b_i > 0; the scaling; s_i < 1; c_ij + c_ji >= 2; the sum over pairs | yes | not a tree and at least n edges, in all cases with n >= 3; 5,377 cases have exactly n edges |
| Theorem 1, the count | yes | - |
| Theorem 2: A and B are M-matrices; c_00, c_0j, c_i0; C[L] = K^2 J + M; the entries of M | yes | n = 4, ..., 14: the inverses are >= 0 and M has the printed entries |
| Theorem 2: d for the three kinds of pairs; the bounds; the count n(n-3)/2 | yes | n = 4, ..., 14: exactly n minors are positive, they are the pairs (0, j) and (1, 2), and the other n(n-3)/2 are negative |
| Corollaries | yes | - |

Errors and gaps:

1. No error. Three facts on M-matrices are used as known in the first paragraph and in (2): the principal minors are positive, principal submatrices are M-matrices, and a matrix with entries <= 0 off the diagonal that is entrywise larger than an M-matrix is one. They are in the textbooks; the source uses the third in its Lemma 3.4 with a reference to Horn and Johnson, Topics in Matrix Analysis, Theorem 2.5.4 (a). The reviewer did not open that book.
2. A remark. (2) is Lemmas 3.3 and 3.4 of the source for sets of two indices, and (1) is in its Proposition 3.1. PROOF.md proves them again and does not need the source for them.
3. A remark. In "G is not a star" the argument uses only that no two vertices of L are joined, not that h is joined to all of them. So it shows more: for n >= 3, G without any one vertex still has an edge.
4. A remark on the scaling in that paragraph. After the rows and columns of C[L] are multiplied by r_i and t_i, there is no product of two M-matrices of order n any more, only C[L] = M + a b^T with M a product of two M-matrices of order n - 1. That is all that the rest of the paragraph uses: (1) and Lemma 2 for M, and c_ij c_ji >= c_ii c_jj with c_ij, c_ji > 0, which the scaling keeps.
5. A remark. For n = 5 the example has five positive minors, and the source says on p. 383 that its authors knew no product with fewer than eight. The reviewer's program confirms the five from the printed formulas, and Example 3.8 of the source, written with whole numbers, has nine (one of the reviewer's records).

`verify.py`: read line by line. For each recorded pair, of the orders 4, 5, ... in turn, it checks with fractions that both matrices have entries <= 0 off the diagonal and an inverse >= 0, computes AB, and asks that no principal minor of order 2 is zero and exactly n are positive. Sound for the claim it prints. It does not check Theorem 1.

Sources. The reviewer read the source, D. A. Grundy, C. R. Johnson, D. D. Olesky, P. van den Driessche, Electron. J. Linear Algebra 16 (2007) 380-388, in the journal's copy, in full: Theorem 3.5, the sentence on n = 5 after its proof, Proposition 3.1, "at least eight nests" for n = 4 and the sentence on p. 388 are as STATEMENT.md and PROOF.md give them. **Not opened:** the two papers of Johnson, Olesky and van den Driessche of 1984 and 1985 that STATEMENT.md names as not read, and the book of Horn and Johnson.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program, with three wrong variants that must fail | `uv run python docs/review-d/m_matrix_product_minors_fable_own.py` | 16 checks, 0 failures, 26 s |
| `verify.py` on 8 wrong records of the reviewer: a positive entry off the diagonal; two matrices with all six minors positive; Example 3.8 of the source as the pair of order 5; a record that starts with order 5; a float entry; two equal rows; one entry of the pair of order 5 changed; the factors of the pair of order 4 exchanged | `uv run python problems/m_matrix_product_minors/verify.py <record>` | exit 1 each |
| `verify.py` on 2 true records of the reviewer (the example of section 3 for n = 4, ..., 9 with B multiplied by 4; the recorded pair of order 4 alone) | the same | exit 0 each |

Not read: `check_lemmas.py`, `search.py`, `test_problem.py`, the controls. Not checked: Theorem 1 by program beyond order 7; Theorem 2 by program beyond n = 14, where it rests on the hand derivation of the bounds.

## Dead ends

- Random products seldom come near the least number: the smallest numbers seen were 4, 7, 10 and 13 for n = 4, 5, 6 and 7. This may be why the source had no example below eight for n = 5.
- The same method says nothing yet about principal minors of order 3.
