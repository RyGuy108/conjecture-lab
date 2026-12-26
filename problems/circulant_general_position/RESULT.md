# Result: General position sets of the circulant digraphs Circ(n, {1, ..., d})

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

n > d >= 1 and n = qd + r with 1 <= r <= d. Definitions are in STATEMENT.md, proofs in PROOF.md.

1. **The conjecture of arXiv:2604.15909, Section 3.1, by a written proof:** gp(Circ(n, {1, ..., d})) = max(r, floor(d/r) + 1) for all n and d. The lower bound and the case r = 1 are the source's.
2. **All sets in general position** (Theorem 1). Take the gaps between neighbouring elements around the circle and their residues mod d in {1, ..., d}. The set is in general position if and only if the residues sum to r, or sum to r + d with every one at least r.
3. **Their number** (Theorem 3): s a_s = n [C(r−1, s−1) C(q+s−1, s−1) + C(d+r−sr+s−1, s−1) C(q+s−2, s−1)] for the number a_s of sets with s >= 2 vertices.
4. **The maximal ones** (Theorem 4): their sizes are r and every s with (r+d)/(2r−1) <= s <= (r+d)/r if r >= 2, and d + 1 only if r = 1.
5. **Not unimodal in general.** Computed from the formula in 3: the numbers a_s are unimodal for every d < n <= 54, and not for (n, d) = (55, 44).

What is not established: a review of the proof by a person or a different model, and a Lean proof.

**On novelty.** Every claim has level `none`. No earlier proof was found, but several sources were not read (STATEMENT.md). The proof is one page, so someone may well have it.

## How it was checked

Python 3.13 on a shared cloud machine, 2026-12-26.

| What | Command | Time | Where |
| --- | --- | --- | --- |
| Items 1, 3 and 4 for all d < n <= 22 (231 pairs), from the definition | `uv run python problems/circulant_general_position/verify.py` | 3 s | CI |
| Controls: 2 good, 14 bad | `uv run conjecture-lab check` | | CI |
| Each numbered statement of PROOF.md from the definitions: all sets for n <= 11, distances for n <= 22, about 9,600 random or near-miss sets for n <= 60; item 5 | `python3 problems/circulant_general_position/check_lemmas.py` | 3 s | CI (through pytest) |
| Ten wrong variants of the statements, all noticed | `python3 problems/circulant_general_position/check_lemmas.py --self-test` | 10 s | CI (through pytest) |
| The record, by another way of counting | `uv run python problems/circulant_general_position/search.py` | 25 s | off-CI; n <= 14 in CI |

- search.py uses the distance formula ceil(g/d) and builds the sets level by level. verify.py uses breadth-first search in the digraph and a depth-first count. Both were written by one author.
- Before this folder, two other programs of the same account (not kept here) gave the same general position number for d <= 12, n <= 34 (330 pairs), and the same counts and maximal sizes for n <= 19.

## Review

None yet by a person or a different model. A second agent of the same model family read PROOF.md line by line on 2026-12-26, found no error, and confirmed Theorems 1 to 4 for n <= 18 with a program of its own (not kept); three wordings were made clearer after that. Check first: the induction in the proof of Theorem 1 (that a run of at most s − 1 gaps has the residue sum it should), and Lemma 3.

## Dead ends

None. Next, not started:

- a Lean proof of Theorem 2, which needs only integer arithmetic;
- for which (n, d) the numbers a_s are unimodal;
- circulant digraphs with other connection sets, and mutual visibility in this family. Theorem 1 uses that all arcs 1, ..., d are present;
- the source's other open family, Kautz digraphs. A repository of 16 December 2026 (Dingmao-wx/kautz-general-position) has word length 3 and bounds for longer words.
