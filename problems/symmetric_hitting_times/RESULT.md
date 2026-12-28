# Result: Graphs with symmetric hitting times that are not regular

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **By program, in CI, from the definition of the hitting times:** a graph with 24 vertices of degrees 7 and 8 has symmetric hitting times. So a reversible graph need not be regular, and the answer to Problem 2.1 of the source is no. The same check covers a graph with 112 vertices of degrees 31 and 32 and diameter two, one with 72 vertices, and a graph with 20 vertices that is
  regular but not walk-regular.
- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 3): an infinite family of such graphs; the two degrees can differ by any given positive integer. Theorem 1 gives a condition with one equation for each vertex, and Theorem 2 a general construction.

Every claim is at novelty level `none`: a thesis on this subject was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| The hitting times of the four graphs as recorded (graph6 strings), with whole numbers | `uv run python problems/symmetric_hitting_times/verify.py` | under 1 s |
| The steps of the proofs on small graphs; no graph with at most 7 vertices that is reversible and not regular | `uv run python problems/symmetric_hitting_times/check_lemmas.py` | 3 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

Once, not in CI and with floating-point numbers: no connected graph with at most 11 vertices is reversible and not regular (1,006,700,565 graphs with 11 vertices from geng; the condition of Theorem 1 was always missed by more than 0.06). So the least order is between 12 and 24. The programs are not in this folder. The proof was written by account A and read once more line by line on
the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** Theorem 1 asks for at least two vertices; there are short proofs that the equations for H(.,v) have one solution and of the eigenvalues in section 3, two reasons in section 2, and section 5 says what verify.py checks. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `4cbe89483fa5e5c1cfa4c6b9cc04020ccf8c405e`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Section 1: the equations for H(.,v) have one solution, by the maximum principle along a path to v in the connected graph; by hand. Section 3: the three parts of F_i are orthogonal and invariant under the symmetric matrices L and L', hence under L^+, which is the inverse of L on a part where L is invertible; by hand. An automorphism keeps r, so the sum over the edges at a further vertex is the same for all of them. Section 4: the eigenvalues of L_X from L_X = ab I - J - L_c; by hand, and by program for 2 <= a <= 4 and 1 <= b <= 4 with exact arithmetic. Theorem 1 now asks for at least two vertices, which the formula with m needs. Section 5: test_problem.py compares the whole record that search.py writes with result.json, and search.py builds the graphs with 24, 72 and 112 vertices from their descriptions and takes the graph with 20 vertices from its string, as the text now says. Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper session on the same model. The author is account A on another model. The lead reviewer re-derived sections 1 to 3 by hand, opened the source, built two of the recorded graphs from the words of PROOF.md with a program of their own, read `verify.py`, and re-ran the helper's program and its records. The helper re-derived the same sections separately, wrote the larger program and the wrong records, and opened the two arXiv papers. This is a review of correctness, not of novelty.

Commit read: c7e24db171211bab2da4464c59aad835b60888ee, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found in Theorems 1 to 3 or in formulas (1) and (2). The points below are standard facts used without a word, and wording.

| Statement | By hand (lead reviewer and helper, separately) | By the reviewers' programs, exact |
| --- | --- | --- |
| Formula (1) | L applied to the right side is d - 2m e_v, and both sides are 0 at u = v | 1,630 graphs: all connected graphs with at most 5 labelled vertices, all with 6 vertices up to renumbering, 12 named ones, 60 random ones with 7 to 13 vertices |
| Theorem 1: H(u,v) - H(v,u) = 2(g(v) - g(u)); the (u,u) entry of L L^+; the sum of r at u is 2 - 2/n - (Lz)(u); (Lg)(u) | each step | the same graphs, 174 of them reversible; both directions |
| (2), also for a set E' of edges | trace of L' L^+ | the same graphs, three sets of edges each |
| Theorem 2: n, m, the degrees; L and L' on the three parts of F_i; the 2 x 2 matrix and its determinant q t_i; the traces; the sums over E' and over the other edges; 1 + (q-1)T/N for a further vertex; the copy vertices by the total 2n - 2 | each step | 208 cases with 16 vertex-transitive X, p <= 3, q <= 5, at most 44 vertices, and the solutions of (*) with q - 1 and q + 1 beside them: reversible exactly when (*) holds |
| Theorem 3: T = 1 + (a-1)/(b(a+1)), k + 2p = (a+1)b, the two fractions, q - 1 = (a-1)(a^2-2a-4)/2, the identity, q and b whole numbers, the degrees q and q + a - 3 | each step; both sides of the identity are a^6 - 5a^5 + 3a^4 + 9a^3 - 8 | the arithmetic for a = 4, ..., 400; the graph for a = 4 (72 vertices) and a = 5 (700 vertices, all 244,650 pairs) from the definition; for a = 6 only 10 columns of H |
| Section 5, the graphs of result.json | the graph with 24 vertices and the one with 72 vertices built from the text by the lead reviewer: degrees, diameter, symmetric times, and the same graph as the recorded graph6 string | all four graphs: connected, the recorded degrees and diameters, H symmetric for all pairs and equal to the recorded table; the graphs with 24, 72 and 112 vertices are the ones the text describes |

Errors and gaps. None of them changes a theorem.

1. Section 1, below (1): "The numbers H(.,v) are determined by H(v,v) = 0 and d(u)H(u,v) = d(u) + sum of H(w,v)". That these equations have only one solution is used and not shown in PROOF.md. The reason (the difference of two solutions is 0 at v and has the mean value property elsewhere) stands only in the docstring of `verify.py`.
2. Section 2, "the third part contributes t_i * q/(q t_i) = 1 to the trace of L' L^+": this uses that L^+ maps each of the three parts into itself and is the inverse of L on a part where L is invertible. And "So for a further vertex the sum of r over its edges is 1 + (q-1)T/N" uses that r(u,v) does not change under an automorphism. Both are true and neither is said.
3. Section 3: "L_X has the eigenvalues 0 once, (a-1)b with multiplicity a(b-1) and ab with multiplicity a - 1" comes without a proof or a source. It is right (the complement of X is a copies of the complete graph on b vertices; the helper's program confirms it by exact ranks for seven pairs a, b). That X is vertex-transitive and connected, which Theorem 2 needs, is not said either; it is plain.
4. Theorem 1 and "All graphs are finite, simple and connected": for the graph with one vertex m = 0, and 2 - d(u)/m has no meaning. The theorem needs at least two vertices.
5. Section 5, "All are checked in CI by verify.py": `verify.py` checks the four graph6 strings. That these strings are the graphs described in words is checked by nothing in the folder. The reviewers checked it for the graphs with 24, 72 and 112 vertices. The graph with 20 vertices has no description in words.
6. STATEMENT.md, Target: "Is every reversible graph walk-regular?" In the source the second question is conditional: "If yes, is it even walk-regular?" Palacios and Markowsky ask both questions (p. 8, seen by the helper).
7. The paper of S. Tamura was opened by neither reviewer (the helper did not find it). So "The direction from left to right is Theorem 2 of S. Tamura" and "S. Tamura (p. 80)" in section 4 were not compared with it. The proof does not use it.

Not a defect: condition (*) of Theorem 2 has solutions outside the family of Theorem 3, for example X complete multipartite with 8 parts of 3 vertices, p = 3, q = 20 (T = 34/27, by hand; reversible from the definition, and not for q = 19 or 21, by the helper's program).

`verify.py`: read line by line by the lead reviewer. For each graph it checks the graph6 string, the degrees, the diameter, that two vertices differ in a number of closed walks of some length up to 8, and with whole numbers that the recorded symmetric table solves the defining equations for every ordered pair; with the uniqueness of item 1 this is sound. It does not require that a graph is not regular (the printed CLAIM line carries the degrees), so a record with only the regular graph is accepted with another CLAIM line.

The source: arXiv:1211.5689v1 opened by the lead reviewer and by the helper. Problem 2.1 and the definition of a reversible graph are quoted word for word; the definitions of hitting time and of walk-regular agree. The source does not say finite, simple or connected. arXiv:2007.07348v2 was opened by the helper only. Not opened: Tamura; Chang and Xu; Sun's thesis.

| What | Command | Result |
| --- | --- | --- |
| The helper's program (whole numbers and fractions, nothing from this folder) | `uv run python docs/review-d/symmetric_hitting_times_fable_check.py` | 2,467,430 checks, 0 failures, 28 s (run by the helper and again by the lead reviewer) |
| Two graphs built from the text (lead reviewer) | `uv run python docs/review-d/symmetric_hitting_times_fable_graphs.py` | 0 failures, 11 s; with one edge of the 24-vertex graph moved the times are not symmetric |
| A wrong variant of the helper's program: m in place of 2m in (1) | (helper) | 552 mismatches on the graph with 24 vertices |
| `verify.py` on 27 wrong records of the helper (run again by the lead reviewer): one edge of the 24-vertex graph moved with the times kept; K_{3,4}, the Petersen graph and a cubic graph with true or averaged times; floats; a cut file, table, list of times and graph; a missing key; one time plus 1; two letters exchanged; times doubled; a negative denominator; wrong degrees; diameter plus 1; times as text; a padding bit set; 11 graphs; an empty list | `uv run python problems/symmetric_hitting_times/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy, on the 24-vertex graph renumbered with its table, and on three shorter true records | the same | exit 0 each |

Only read: `check_lemmas.py` and `search.py`. Not checked: the floating-point run for graphs with at most 11 vertices named above (its programs are not in this folder; the helper confirmed exactly that no graph with at most 7 vertices is reversible and not regular); Theorem 3 from the definition for a >= 7, which rests on the hand proof and the arithmetic of (*); Tamura's paper.

## Dead ends

- The least order of a reversible graph that is not regular is not known. Among the graphs with 12 to 23 vertices only some with a cyclic automorphism were searched, and none was found.
- Joins of two regular graphs gave no example of diameter two in the cases tried.
