# Result: Pairs of points joined by monotone sequences

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): both conjectures of Nakamigawa and Watanabe (2004) hold. A set of n points in the plane has at least t(n, k) pairs that are the ends of a monotone sequence of k + 1 points, and this is best possible; and for n = mk + 1 some point is in at least m - k + 1 such pairs, all with partners on the same side.
- **A stronger statement behind it** (Theorem 1): at most k points are enough so that every right end of a k-linked pair is k-linked to one of them.
- **By program, in CI:** the least number of pairs, and the statement on k points, for all sets of at most 7 points and k <= 3.

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Least numbers of linked pairs for 2 to 7 points and k <= 3, by listing all permutations | `uv run python problems/monotone_linked_pairs/verify.py` | under 1 s |
| Lemma A on random patterns with a + b <= 3; the greedy choice, the sets R_t and the corollaries on all sets of up to 6 points and 1,500 larger ones | `uv run python problems/monotone_linked_pairs/check_lemmas.py` | 5 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 18 bad | `uv run conjecture-lab check` | |

Outside this folder a separate program tested all permutations of up to 8 points with k <= 3 and about 300,000 random sets with k <= 5: no exception. The proof was written by account A and read twice line by line on the same model.

## Review

None yet by a different model.

## Dead ends

- Taking the k points greedily on one side only does not work: the leftmost point with k - 1 points for rising sequences can miss right ends of falling ones. The proof needs the mixed sets R_t.
