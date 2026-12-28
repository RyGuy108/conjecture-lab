# Result: Log-concavity of the h\*-polynomials of the r-stable second hypersimplices (Braun-Solus)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

P(n, r) is the convex hull of the points e_i + e_j with i, j at circular distance at least r mod n, for r >= 1 and n >= 2r + 1. Definitions are in STATEMENT.md, proofs in PROOF.md.

Theorems A and B are not new: github.com/octopus-sios/math-killer proved them on 28 November 2026 (STATEMENT.md, What is known).

1. **A formula for all n and r** (Theorem A): h\*_i is the number of sets of 2i elements of Z_n with at most i elements in each window of r + 1 consecutive elements. So h\*_i = C(n, 2i) for i > r.
2. **Conjecture 4.16 of arXiv:1408.4713, by a written proof and in a stronger form** (Theorem B): h\*_{i−1} h\*_{i+1} <= (h\*_i)^2, and there are no internal zeros, for all n and r. So h\* is unimodal.
3. **Conjecture 4.17, by a written proof, also in the stronger form** (Theorem C): the independence polynomials I(G_{n,r,l}; x) are log-concave without internal zeros for all n, r, l. It follows from the same statement for lattice paths between two walls, counted by their corners that point away from a fixed path (Theorem D).
4. **Two misprinted formulas in the source** (Corollary 4.15, r = 3): see STATEMENT.md, What is known. The corollary's conclusion holds.

Known before: r = 1, n = 2r + 2, n = 2r + 3, and r = 2, 3 for odd n (STATEMENT.md). The inequality used for Theorem B is a published theorem (Klartag–Lehec; Gozlan–Roberto–Samson–Tetali), proved again in PROOF.md, and its use for counts of this kind is in a preprint of November 2026 by S. Schubr that could be read only as an abstract.

What is not established: a review of novelty, and a Lean proof here. A different model reviewed the proof for correctness (Review, below).

**On novelty.** Every claim has level `none`. Theorems A and B were proved first in github.com/octopus-sios/math-killer. No earlier proof of Conjecture 4.17 was found, but several sources were not read (STATEMENT.md).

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

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** section 3 has a proof that P has dimension n - 1, which Theorem A uses. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `a034afda02eda3aa2f41bd29e5189158a5944464`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Section 3, the dimension of P: derived by hand. For n = 2r + 1 the graph joins i with i + r and i - r, and r is prime to n, so it is one cycle of odd length; for n >= 2r + 2 the distances r and r + 1 both occur, so i and i + 1 are joined through i + r + 1. A walk with an even number of steps from i to j gives e_i - e_j as the alternating sum of its edge vectors, and with one e_i + e_j all unit vectors follow. As the points lie in the hyperplane with coordinate sum 2, which does not contain 0, P has dimension n - 1. By program, with exact arithmetic: the points span R^n for r <= 5 and 2r + 1 <= n <= 2r + 7 (35 cases), and they do not for n = 2r with 2 <= r <= 5, so the bound n >= 2r + 1 is needed. Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account D, 2026-12-26 (PROOF.md, verify.py, result.json; correctness, not novelty)

Model: `claude-fable-5-2`, no helper. Author: account A on Claude Opus, so this is a review by a different model for correctness. It is not a
novelty review: the literature record was not checked, and nothing here is called new.

Commit read: 6f1d63b7af609d415c426692da104832c9b08fe8; the folder was last changed in a4ae6e07597613bc44cd0122f798d106c3e37fc9 (git tree
c092e148c1027e439312d55d17afededeb77d3e1; PROOF.md SHA-256 482c0dd5..., verify.py 4f1232d9..., result.json e0a1182b...). `reviewed_commit`:
6a91d951407c4c39b5b4b62b71b4622a7514dec5, which adds this section, the sentences about review in the Outcome above, in claims.toml and in status.toml, and
the reviewer's program. No receipt: the status stays `partial`.

**Verdict: Lemmas 1 to 6 and Theorems A, B, C and D hold. No error and no gap found in the argument.** One fact that Theorem A uses is stated in
STATEMENT.md and not proved in PROOF.md (the dimension; see "For the author").

| Statement | By hand | By the reviewer's program, from the definitions |
| --- | --- | --- |
| Lemma 1 | holds, both directions | the points of Z^n in mP, found from the convex hull (each point with a certificate that it is inside or outside), are exactly those with x ≥ 0, sum 2m and at most m in each window of r; their number is the number of chains, m ≤ 4; n ≤ 9 |
| Lemma 2 | holds: the median is a path without away corner, the uniqueness argument with the interval J, and the walls | for 400 random pairs of walls with a centre (a, b ≤ 5) and every two points A ≤ B between them: exactly one path without away corner strictly between, it is med(lo, D, hi), and it stays between the walls |
| Lemma 3 | holds: necessity (φ(c) is never the next corner, by parity), sufficiency and uniqueness, and the closed path without away corners | open setting: the sets of away corners of all paths are exactly the sets whose images under φ are pairwise comparable by <<, and no two paths have the same set; closed setting: exactly one closed path without away corners, and the images are ordered by <<, for all 36 pairs (n, r) with n ≤ 13 |
| Lemma 4 | holds | L(m) from the lattice points against the sum over all closed paths, n ≤ 9 |
| Lemma 5 | holds | φ is a bijection onto the points with r + 1 ≤ d ≤ n − r − 1, over 2n times, n ≤ 13; D(τ + n) = n − D(τ) |
| Theorem A and its Corollary | holds, given dim P = n − 1 | (1 − t)^n Σ L(m) t^m against the sets of the theorem: every coefficient for n ≤ 7, those up to t^5 for n = 8, 9 (16 pairs; n = 10 up to t^6 with `--more`); the closed paths with i away corners go one to one onto the sets with 2i elements, n ≤ 13; h\*_1 and h\*_i = C(n, 2i) for i > r, n ≤ 16; the dimension is n − 1 for n ≤ 9 |
| Lemma 6 | holds: the induction on N, the pairing in increasing order, Jensen, inequality (1), and that the sets where a or b is constant have at most two elements, of which exactly one of x, y is constant | the inequality on 3,000 random pairs of functions on {0, 1, 2, 3} and {0, 1, 2, 3}²; the pairing, Φ(α) + Φ(β) ≤ Φ(f) + Φ(g) and (1) on 3,000 random examples (floating point) |
| Theorem B | holds: each condition is x_b − x_a ≤ c(i) with c affine in i, so both rounded midpoints of K_(i+1) and K_(i−1) are in K_i; no internal zeros by removing y_1 and y_(1+i) | K_i is the set of the vectors of the sets (all integer vectors tried for n ≤ 6); both midpoints of every pair lie in K_i, n ≤ 10; log-concave without internal zeros for every r and n ≤ 16 (19 with `--more`) |
| Theorem D | holds: φ is injective, the description of T, and the count by the vectors (X, Y) | T as described, the number of vectors (X, Y) equals c_i, and c is log-concave without internal zeros, for the 400 random settings |
| Theorem C (section 6) | holds. Against the source (arXiv:1408.4713v3, the pages listed below): the region and its labels (Remark 3.11, with the exchanged coordinates as PROOF.md says), λ⋆, the minimal new face (the point labelled l and the corners that point away from λ⋆), Definitions 4.1 and 4.2, G_(n,r,l) as an induced subgraph of G_(n,r), the proof of Proposition 4.5 for n = 2r + 2, and Conjectures 4.16 and 4.17 are as PROOF.md and STATEMENT.md say | for all 25 pairs with 2r + 3 ≤ n ≤ 13 (36 pairs, n ≤ 15, with `--more`) and every l: the region is the set of paths between its walls, each face is the set of away corners, the independent sets of the graph are the faces, the graph is induced from the one for l = n, and the polynomial is log-concave without internal zeros |

**Against the source's own numbers.** With h\* taken from the sets of Theorem A, h\*(P(n, r)) − h\*(P(n, r + 1)) is x times the sum over l of the
polynomials of my regions, for the same pairs; that is Proposition 4.6 of the source. The numbers of vertices of G_(13,5,l) are those of its
Example 4.3, the five polynomials I(G_(9,2,l); x) those of the table in its Example 4.7, the four h\*-polynomials printed there ((7, 1), (9, 2),
(9, 3), (11, 3)) are the ones from Theorem A, and for n = 2r + 2 Theorem A gives (1 + x)^(r+1), its Proposition 4.5. The formulas that STATEMENT.md
gives for r = 3 hold for 7 ≤ n ≤ 16.

**The reviewer's program** (`docs/review-d/r_stable_second_hypersimplex_fable_check.py`; nothing imported from `problems/`, no recorded data read).
It does not use the inequalities of mP to count: a point is in mP if it is a nonnegative combination of the e_i + e_j, which the program finds
by a flow, and outside if some set A of coordinates has a larger sum than its neighbours; one of the two is shown for every point.

```sh
uv run python docs/review-d/r_stable_second_hypersimplex_fable_check.py              # exit 0, 26 seconds
uv run python docs/review-d/r_stable_second_hypersimplex_fable_check.py --more       # exit 0, 3 minutes
uv run python docs/review-d/r_stable_second_hypersimplex_fable_check.py --self-test  # 12 wrong statements, each noticed
```

**The folder's checks, run again:** `verify.py` exit 0 (2 s, the claim for n ≤ 13), `check_lemmas.py` exit 0, pytest of the folder exit 0, the 2 good
controls accepted and the 13 bad ones rejected. verify.py was read in full: it counts the points by the inequalities (which my program confirms
for n ≤ 9), compares the record with both counts, and tests the two inequalities of Theorem B; integers only.

**Near misses of my own for verify.py:** 37 changed copies of result.json. 34 are rejected: among them one coefficient more or less by 1, by 2^64
or by 10^30; the rows of (7, 1) and (7, 2) exchanged; the binomial coefficients C(10, 2i) for (10, 2); the values 43 and 58 for (9, 3); a
trailing zero, a missing last coefficient, [1, 0] and [] for (11, 5); a float, a string or `true` for an integer; a missing, repeated, extra or
exchanged row; `n_max` 14, 13.0 or 12 with all rows. 3 are accepted, and none is a wrong record: `n_max` 12 with its rows (the claim is printed
for 12), the reversed row of (12, 5), which is the same row, and a repeated key whose last value is the right one.

**For the author** (no error; I changed nothing in the proof):

- Theorem A, "that is, h\*_i(P(n, r)) = h_i": this uses that P has dimension n − 1. STATEMENT.md says so; PROOF.md does not prove it. It holds: for
  n = 2r + 1 the allowed pairs form one cycle of odd length n, and for n ≥ 2r + 2 the steps r and r + 1 are both allowed, which joins i to i + 1
  by two steps and gives a closed walk of 2r + 1 steps, so the vectors e_i + e_j span R^n. A sentence in PROOF.md would close this.
- One of my own test cases did not work and is worth knowing: at the times 0, ..., n − 1 the centre for even n is s, s + 1, s, ..., so a check
  over one period cannot tell it from the path that never changes side. The g-invariance D(τ + n) = n − D(τ) has to be tested by itself, as
  PROOF.md states it.

**What I did not check.** Novelty, and the literature record. Of the source I read arXiv:1408.4713v3, pages 1 to 3, 7, 9 to 11, 14 to 26, 28, 31
and 33; not the proof of its shelling theorem (PROOF.md does not use it), not page 32 with Corollary 4.15, so I did not see the two formulas
that STATEMENT.md calls misprinted, and not the published version. The papers of Klartag and Lehec and of Gozlan, Roberto, Samson and Tetali were
not opened: Lemma 6 was checked through its proof in PROOF.md, and that it is their theorem is taken from the author. For n = 2r + 2 the graphs
were not built; there I only read the source's proof of Proposition 4.5 and checked h\* = (1 + x)^(r+1). From lattice points Theorem A is checked
to n = 9 (10 with `--more`), and for n ≥ 8 only up to the coefficient of t^5 (t^6); beyond that it rests on the proof. Lemma 6 was tested in
floating point and in dimensions 1 and 2. search.py was not read; check_lemmas.py and test_problem.py were run, not read. No Lean.

**Before this review:** a second agent of the same model family read PROOF.md line by line on 2026-12-26 and found no wrong step. It asked for four small additions (what a closed path is, one case in Lemma 3, that φ is injective in Theorem D, and why the graphs of section 6 are the source's), which were made after its reading. It confirmed Theorem A for n <= 8 in full and parts of n = 9, 10, Theorem B for 101 pairs, and Theorem C for all 255 graphs with 5 <= n <= 13, n >= 2r + 3 with programs of its own (not kept). It also built the source's shelling order for n <= 12 and found the minimal new faces that section 6 states.

Check first: the uniqueness part of Lemma 2, both directions of Lemma 3, and the description of the source's regions and graphs in section 6.

## Dead ends

- **Real roots.** h\* has roots that are not real for (n, r) = (21, 2) (8 real roots, degree 10) and (19, 3) (7 real roots, degree 9), by exact root counts. So Newton's inequalities do not give log-concavity.

Next, not started:

- the r-stable hypersimplices for k >= 3. The source has no shelling there. For r = 1 unimodality is known (arXiv:2612.39016) and log-concavity is not known for k >= 4 as far as we read;
- whether a set of 2i elements as in Theorem A has a natural meaning for k >= 3;
- a Lean proof of Theorem B from Theorem A, which is short apart from Lemma 6.
