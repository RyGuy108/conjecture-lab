# Result: Log-concavity of the h\*-polynomials of the r-stable second hypersimplices (Braun-Solus)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

P(n, r) is the convex hull of the points e_i + e_j with i, j at circular distance at least r mod n, for r >= 1 and n >= 2r + 1. Definitions are in STATEMENT.md, proofs in PROOF.md.

1. **A formula for all n and r** (Theorem A): h\*_i is the number of sets of 2i elements of Z_n with at most i elements in each window of r + 1 consecutive elements. So h\*_i = C(n, 2i) for i > r.
2. **Conjecture 4.16 of arXiv:1408.4713, by a written proof and in a stronger form** (Theorem B): h\*_{i−1} h\*_{i+1} <= (h\*_i)^2, and there are no internal zeros, for all n and r. So h\* is unimodal.
3. **Conjecture 4.17, by a written proof, also in the stronger form** (Theorem C): the independence polynomials I(G_{n,r,l}; x) are log-concave without internal zeros for all n, r, l. It follows from the same statement for lattice paths between two walls, counted by their corners that point away from a fixed path (Theorem D).
4. **Two misprinted formulas in the source** (Corollary 4.15, r = 3): see STATEMENT.md, What is known. The corollary's conclusion holds.

Known before: r = 1, n = 2r + 2, n = 2r + 3, and r = 2, 3 for odd n (STATEMENT.md). The inequality used for Theorem B is a published theorem (Klartag–Lehec; Gozlan–Roberto–Samson–Tetali), proved again in PROOF.md, and its use for counts of this kind is in a preprint of November 2026 by S. Schubr that could be read only as an abstract.

What is not established: a review of the proof by a person or a different model, and a Lean proof.

**On novelty.** Every claim has level `none`. No earlier proof was found, but several sources were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a shared cloud machine, 2026-12-26.

| What | Command | Time | Where |
| --- | --- | --- | --- |
| Theorems A and B for all 2r + 1 <= n <= 13 (36 pairs), from the lattice points in mP | `uv run python problems/r_stable_second_hypersimplex/verify.py` | 2 s | CI |
| Controls: 2 good, 13 bad | `uv run conjecture-lab check` | | CI |
| Each numbered statement of PROOF.md from the definitions, on small cases; the table of the source's Example 4.7 and its Proposition 4.6 for n <= 13 | `python3 problems/r_stable_second_hypersimplex/check_lemmas.py` | 4 s | CI (through pytest) |
| Eleven wrong variants of the statements, all noticed | `python3 problems/r_stable_second_hypersimplex/check_lemmas.py --self-test` | 1 s | CI (through pytest) |
| The record, by counting closed lattice paths | `uv run python problems/r_stable_second_hypersimplex/search.py` | 1 s | CI (through pytest) |
| Log-concavity for r = 1, 2 (n <= 40), r = 3 (n <= 30), r = 4 (n <= 22), r = 5 (n <= 18), using Theorem A | `uv run python problems/r_stable_second_hypersimplex/search.py --far` | 15 s | off-CI |

- The three ways to compute h\* share no code: lattice points in mP (verify.py), sets in Z_n (verify.py), lattice paths and corners (search.py). One author wrote them.
- The entropy argument in Lemma 6 is tested only through its conclusion, on random functions in dimensions 1 and 2 and on all pairs of subsets of {0, ..., 4}.

## Review

None yet by a person or a different model. A second agent of the same model family read PROOF.md line by line on 2026-12-26 and found no wrong step. It asked for four small additions (what a closed path is, one case in Lemma 3, that φ is injective in Theorem D, and why the graphs of section 6 are the source's), which were made after its reading. It confirmed Theorem A for n <= 8 in full and parts of n = 9, 10, Theorem B for 101 pairs, and Theorem C for all 255 graphs with 5 <= n <= 13, n >= 2r + 3 with programs of its own (not kept). It also built the source's shelling order for n <= 12 and found the minimal new faces that section 6 states.

Check first: the uniqueness part of Lemma 2, both directions of Lemma 3, and the description of the source's regions and graphs in section 6.

## Dead ends

- **Real roots.** h\* has roots that are not real for (n, r) = (21, 2) (8 real roots, degree 10) and (19, 3) (7 real roots, degree 9), by exact root counts. So Newton's inequalities do not give log-concavity.

Next, not started:

- the r-stable hypersimplices for k >= 3. The source has no shelling there. For r = 1 unimodality is known (arXiv:2612.39016) and log-concavity is not known for k >= 4 as far as we read;
- whether a set of 2i elements as in Theorem A has a natural meaning for k >= 3;
- a Lean proof of Theorem B from Theorem A, which is short apart from Lemma 6.
