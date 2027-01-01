# Result: Compact sets on the line whose gaps all have rational equilibrium measure

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): both questions of Problem 9 have the answer no. There is a set with gap positions 1/3, 1/9, 1/27, ..., and also a Cantor set whose gap positions are all rational numbers in (0, 1), which is neither the Julia set of a sequence of polynomials nor an intersection of a decreasing sequence F_n^(-1)[-1, 1].
- **Same standing** (Theorem 2): the sets that are such an intersection are exactly those with a chain of denominators N_n = d_1 ... d_n that contains all gap positions and with gap heights that are mirrored at the points j/N_n.
- **By program, in CI:** the last step of Theorem 1 for degrees up to 2000, and an example of four intervals with gap positions 1/4, 1/2, 3/4 without a centre of symmetry.

Not settled: which sets on the line are polynomial generalized Julia sets. Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine shared with other work, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The two finite facts | `uv run python problems/rational_gap_measures/verify.py` | under 1 s |
| Lemmas 1 to 5 and the mirror rule for a composition of three polynomials, on finite unions of intervals | `uv run python problems/rational_gap_measures/check_lemmas.py` | 22 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 3 good, 25 bad | `uv run conjecture-lab check` | |

check_lemmas.py uses floating point numbers, so it gives evidence, not proof. Before the folder was made, another program had found sets with two and three given gaps and had confirmed the mirror rule for a composition of degree 6. The proof was written by account A and read line by line once more, on the same model, when it was moved here.

## Changes against the first draft

- The first draft built the polynomials of Theorem 2 from the theorem that critical values can be prescribed (MacLane 1947, Davis 1957), without having opened the two papers. An open statement with proof is Theorem 1 of Eremenko and Yuditskii, arXiv:1109.1464v1, which was read. The proof here no longer needs the theorem: Lemma 5 gets the polynomial by folding the comb domain. PROOF.md, Remark 3, says so.
- The first draft cited the uniqueness of the comb map as standard; Lemma 1 now proves it. It also gave no argument that the image L = r(K) of a regular set is regular; Lemma 4 now does.
- The first draft assumed for Theorem 2 that K has the smallest interval [-1, 1]. This is not needed. The Cantor set in Theorem 1 (b) was added.

## Review

None yet by a different model.

## Dead ends

- A set with nested denominators can still fail the condition on the heights, for example with all dyadic positions and different heights. So no condition on the positions alone describes the sets of Theorem 2 when there are infinitely many gaps.
