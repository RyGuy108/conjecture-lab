# Result: Distance to the normal matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): there is a constant c > 0 with dist(A)^2 <= (1 - c) dep(A)^2 for every n and every complex n x n matrix A. The known gain was 1/n, somewhat more for n = 3, 5, 6, 7 (Barrlund 1998), and about 1.27/n for large n. The proof is self-contained up to textbook facts.
- **The size of c:** it was not worked out. The proof gives a very small number, at most 1/81000, so for small and medium n the known 1/n is better.
- **The best constant is at most 3/8** (Proposition 2): by a matrix of order 5, the cyclic one with the entries 1, 1, 1, 1, 4. The reduction is a written proof. **By program, in CI, with whole numbers:** the inequality that it leads to.
- **For n = 2** dist(A)^2 = dep(A)^2/2 for every A (Proposition 2, written proof).

Every claim is at novelty level `none`: papers of Gabriel, Dazord and Friedland on the same problem were not opened, and the usual review databases were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, one core, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The certificate for 3/8, in whole numbers | `uv run python problems/normal_matrix_distance/verify.py` | under 1 s |
| The steps of the proofs on examples, floating point | `uv run python problems/normal_matrix_distance/check_lemmas.py` | 13 s |
| 14 wrong variants, all noticed | `... check_lemmas.py --self-test` | 10 s |
| Writes result.json again | `uv run python problems/normal_matrix_distance/search.py` | 1 s |
| Controls: 3 good, 30 bad | `uv run conjecture-lab check` | |

No program checks Theorem 1 itself. The proof was written by account A and reread line by line on the same model; the repairs of that reading are part of the text.

## Review

None yet by a different model.

## Dead ends and open points

- The best constant c is open. Local searches found matrices whose best known normal approximation has the gain 0.3957 (n = 3), 0.3689 (n = 4), 0.3472 (n = 5), 0.3495 (n = 6), 0.3375 (n = 7), which suggests that c is below 0.338. A proof of such a bound needs a lower bound for the distance, and only the 3/8 above has one. The certificate of verify.py cannot give much less for this matrix: a search found a unitary matrix with the
  gain 0.3625.
- An explicit c could be read off from sections 1 to 5 of PROOF.md, since K_0, K_1 and C_p are explicit there. It was not done.
- A short argument by compactness fails. If dist(A)^2/dep(A)^2 were close to 1, first-order conditions would hold only against rotations that are bounded in operator norm, and these do not determine T in the Frobenius norm. This is why the proof goes scale by scale.
- Rotations of two coordinates at a time give only a gain of order 1/n when T is spread out.
