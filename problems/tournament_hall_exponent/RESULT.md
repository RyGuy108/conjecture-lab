# Result: The largest Hall exponent of the line digraph of a strong tournament

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): the answer to the question of Brualdi and Kiernan is yes. For every n >= 3 the line digraph of T*_n has the largest Hall exponent among the line digraphs of the strong tournaments of order n.
- **Same standing** (Theorems 2 and 3): the exact value, which for n >= 13 is 1 plus the least j with floor((n-j)^2/4) <= j(j-1)/2 + 2; and for n >= 11 all powers of the matrix from this exponent on have a non-zero permanent.
- **By program, in CI:** the statement for n = 3, ..., 7 for all tournaments, and the values for T*_n with n up to 20: 1, 3, 4, 4, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 9, 9, 9, 10.

Every claim is at novelty level `none`: the usual review databases were not searched and a thesis on the subject was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Hall exponents from the definition | `uv run python problems/tournament_hall_exponent/verify.py` | 1 s |
| The steps of the proof, for all vertex sets in 90 strong tournaments with 8 to 10 vertices; the formulas for n up to 400 | `uv run python problems/tournament_hall_exponent/check_lemmas.py` | 3 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

Before the folder was made, 9.3 million strong tournaments with 8 to 13 vertices were tried against inequality (3) of PROOF.md with no failure (a program outside this folder). The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** there is a reference for the theorem of Moon, the reason for the 9 after (4), and one for the set of rows in (2). No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `3991cd491753b5761bba1de91ef1f3baa549f1b7`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** (2): the ends of the arcs that end in W are all of W, because every vertex of a strong tournament with n >= 3 has an arc coming in; by hand. After (4): a square is 0 or 1 modulo 4, so floor((n-j)^2/4) <= C(j,2) + 2 gives (n-j)^2 <= 2j^2 - 2j + 9, and this is at most (3j/2)^2 for j >= 6; by hand, and by program for j < 400 (with 8 in place of 9 it would fail for j = 5 and n - j = 7). (a): the reference to Moon agrees with the OpenAlex record of the paper (Canad. Math. Bull. 9 (1966) 297-301, doi 10.4153/CMB-1966-038-7); the paper itself was not opened by the reviewer, so the number of the theorem was not compared. Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. The author is account A on another model. The reviewer re-derived every section by hand, opened the source, wrote a program that imports nothing from this folder, read `verify.py`, and fed it wrong records. This is a review of correctness, not of novelty.

Commit read: c7e24db171211bab2da4464c59aad835b60888ee, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found in Theorems 1 to 3. Two small steps are not spelled out (below).

| Statement | By hand | By the reviewer's program, whole numbers |
| --- | --- | --- |
| (1) and (2), with Hall's theorem and the largest set of rows for a given W | each step; (2) needs that every vertex has an arc coming in, which holds in a strong tournament | (2) against a perfect matching in the power of the adjacency matrix of the line digraph, 31 tournaments with 4 to 8 vertices, every j below n + 2 |
| (a) to (f) | each one; (a) with p = j - a <= n, (f) with a = b - 1 against p_(b-1) -> p_b | every set W of 136 tournaments with 7 to 11 vertices (131 random strong ones and T*_n) and of the 49 strong tournaments that differ from T*_8 or T*_9 in one arc |
| Lemma A, case 1: y_1 in New_1 and not in P; the three forms of Y; for Y of two elements the second vertex y in New_2, which is not p_0 because then p_(j-2) would lie in R_j, and not a p_a | each step; the counts j + 1, j + 1 and j + 2 of different elements | the same tournaments and sets, every j from 3 to n - 4: (i), (ii), (iii) with the number of leaving arcs |
| Lemma A, case 2: tau(p_a) = a - 1, Y = {p_(j-1)}, the vertex y for m >= 3, and for m = 2 the arcs p_(j-2) -> p_(j-1), z' -> p_(j-1), and one from z' out of S_j | each step; the three arcs are different and leave R_j | as above |
| Lemma A, case 3: w_(i-1) -> w_i, w_b -> w_a for b >= a + 2, p_i = w_i, R_j = {w_0, ..., w_(j-3), w_j} and its three leaving arcs | each step | as above |
| Lemma B: phi_m(j), psi_2(j), psi_1(j) from (1) | the algebra, and C(j+2,2) + 1 >= C(j+1,2) + 3, C(j,2) + 1 >= C(j-1,2) + 3 for j >= 3 | as above |
| Lemma C: the turned tournament T', R'_j disjoint from W, f_(T,j)(W) >= f_(T',j)(W'), and the case S'_(j-1) = V | each step | the size of W', that R'_j misses W, and the inequality, wherever S_(j-1) = V and R_j is not V |
| (3) | from Lemma B, Lemma C and R_j = V | as above |
| Section 4: the three sets R_j in T*_n by induction from R_3, their leaving arcs, In(W), f = psi_1, psi_2, phi_m; f < 0 for j = 0, 1, 2 | each step | n = 7, ..., 14, every j and m |
| Theorem 2: mu does not fall, j_0 <= n - 4, h = 1 + j_0; the small values | each step; psi_1, psi_2, phi_3 at j = n - 4 for n = 8 are 0, 1, 5 | the Hall exponent of LD(T*_n) from the definition for n = 3, ..., 26: 1, 3, 4, 4, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 9, 9, 9, 10, 10, 11, 11, 12, 12, 12, equal to 1 + j_0 for n >= 8 and to the record up to n = 20; the formulas for n up to 400 |
| The closed formula for n >= 13: the least value of phi_m(j), (4), j_1 >= 6, n <= 5j/2, psi_1 and psi_2 at j_1 | each step | j_0 = j_1 for n = 13, ..., 400; the least value of phi and where it is taken for every j from 3 to n - 6; for n = 8, ..., 12 the two numbers differ at n = 9 and n = 12, as the theorem allows |
| Section 5 and Theorem 3 | each step; the five numbers at j = n - 6 for n = 11 are 0, 0, 3, 4, 7 | mu(n-6) >= 0 for n = 11, ..., 400; h* <= h(LD(T*_n)) for 209 strong tournaments with 11 to 13 vertices, and h* = h for T*_n, n = 11, ..., 19; powers up to 2n + 4 only |
| Theorem 1 | from (3) and section 4 | h(LD(T)) <= h(LD(T*_n)) for 564 strong tournaments with 8 to 13 vertices: 313 random ones and all 251 that differ from T*_n in one arc |

Errors and gaps. None of them changes a theorem.

1. Section 4, proof of the closed formula: "(4) gives (n-j)^2 <= 2j^2 - 2j + 9". From floor(x/4) <= y one gets x <= 4y + 3, which would give 11 in place of 9. The 9 is right because a square leaves the remainder 0 or 1 on division by 4. This is not said.
2. Section 2, (a): "every vertex of a strong tournament lies on cycles of all the lengths 3, ..., n (Moon)". The theorem is named without a reference, in PROOF.md and in STATEMENT.md. The source uses the same fact in the proof of its Theorem 4.6 (Claim 2), also without a reference. The reviewer did not open a paper of Moon.
3. Section 1, (2): "For given W the largest set of rows consists of the In(W) arcs that end in W." For the direction from the matrix to the inequality this set of arcs must have exactly W as its set of ends, which holds because in a strong tournament every vertex has an arc coming in. Not said, and plain.

`verify.py`: read line by line. It computes the Hall exponent of LD(T*_n) for every recorded n from the definition, by a search for a choice of different arcs, and for n up to the recorded bound it goes through all tournaments, built vertex by vertex from one copy of each smaller one. It accepts an exponent only if no smaller power works. Sound.

The source (Brualdi and Kiernan, the copy at dml.cz) was opened and read by the reviewer: the Hall exponent and the strict Hall exponent h* (p. 462-463), the line digraph (p. 468), T*_n (p. 472, by its matrix; the same tournament as here), Theorems 4.6 and 4.7, and question 1 on p. 480, which STATEMENT.md quotes word for word. The exponents found here lie between the bounds of Theorems 4.6 and 4.7. Not opened: Kiernan's thesis.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program | `uv run python docs/review-d/tournament_hall_exponent_fable_check.py` | 6,944,651 checks, 0 failures, 81 s |
| Two wrong variants of it: 8 in place of 7 in psi_2; Lemma A (iii) without the case r = j - 1 | (not in the repository) | failures in both |
| `verify.py` on 14 wrong records of the reviewer: the exponent of T*_n one less for n = 7 and n = 20, one more for n = 6 and n = 13, those of n = 8 and n = 9 exchanged, a wrong exponent for n = 21, a float, a text, a truth value, order 3 missing, all tournaments up to 8, fewer orders than that bound, a cut file, a key given twice | `uv run python problems/tournament_hall_exponent/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy and on a record with the right exponent 10 for n = 21 added | the same | exit 0 each |

Only read: `check_lemmas.py` and `search.py`. Not checked: the run over 9.3 million tournaments named above, whose program is not in this folder; remark 1 of section 6 beyond the fact that 129 of the 564 tournaments tried have the same Hall exponent as T*_n.

## Dead ends

- Question 3 of the source, whether h* = h for the line digraphs of all tournaments, stays open. It held for all strong tournaments with up to 7 vertices and for 190,000 with 8 or 9.
- T*_n is not the only tournament with the largest exponent, so there is no short uniqueness statement.
