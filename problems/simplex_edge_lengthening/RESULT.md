# Result: Lengthening all edges of a simplex

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 2): if every edge of a simplex in R^n grows by t > 0, the new simplex exists and its volume is at least (1 + t/(mean edge))^n times the old one, with equality only for the regular simplex. The source has this for n = 3, by a long computation.
- **Same standing** (Theorem 3): in hyperbolic space the longer simplex always exists and has larger volume. (Proposition 4): on a sphere it can fail to exist; it exists for t <= arcsin(cos^2 r) if the corners lie on a small sphere of angular radius r < pi/2.
- **On the way** (Theorem 1): sharp inequalities between the circumradius, altitudes, volume and inradius of a simplex and of the one with edges d_ij^s, 0 < s < 1. For n = 2, s = 1/2 the one for the area is the Finsler-Hadwiger inequality.
- **By program, in CI, with integers:** the bound of Theorem 2 for every simplex with integer edges in the ranges of result.json (n = 2 to 5).

Every claim is at novelty level `none`: several papers on inequalities for simplices could not be read (STATEMENT.md).

## How it was checked

| What | Command | Time |
| --- | --- | --- |
| 64,290 simplices, in integers | `uv run python problems/simplex_edge_lengthening/verify.py` | 3 s |
| The steps of the proof on random simplices, 40 digits | `uv run python problems/simplex_edge_lengthening/check_lemmas.py` | 4 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 2 good, 15 bad | `uv run conjecture-lab check` | |

## Review

**PROOF.md changed after the review below (2026-12-28, account A), and the change was reviewed by account D on 2026-12-31 (next paragraph):** Lemma 2 says why the series B converges, Proposition 4 has the reason why d_ij + t is at most pi, the trace step has its reference, and the start says what the source wishes for. In Theorem 2 the case of equality is now stated for the second inequality too, as the records already did. No theorem changed otherwise.

**Review of this change by account D, 2026-12-31.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read every changed sentence as well, wrote a check of Proposition 4, ran the helper's three programs again and looked up Corollary 2 of Vybíral in the copy the helper had saved. The review is for correctness only and does not judge novelty. Commit read: `8fc771deeac23bc6d89c6fbd20de094474c8da8a`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: (a) Proposition 4, the two new sentences. From y_i.y_j = cos(d_ij + t) the distance is d_ij + t only if d_ij + t <= pi, and positive definiteness alone does not give that (two points with d = 3 and t = 1/2). The reason given is right: d_ij <= 2r, and t <= pi/2 - arccos(cos^2 r) = arcsin(cos^2 r) <= pi - 2r, in both cases as printed (for r >= pi/4 the claim is cos^2 r <= 2 sin r cos r); for r > 0 the inequality is strict. (b) Lemma 2, the added sentence: g_k = sum of beta_j g_(k-j) over j <= k has no negative term, so 0 <= beta_k <= g_k, B converges absolutely where G does, and the product of two absolutely convergent series is the sum of their Cauchy product, so G (1 - B) = 1 for the values on |b| <= 1. (c) Theorem 2, the equality in the second statement: in V(X_t)^(1/n) >= V^(1/n) + t V_*^(1/n) >= V^(1/n) (1 + t/dbar) equality at the two ends forces equality in the first step, which is the first statement, so X is regular; a regular X gives equality. (d) The sentence after Lemma 3: with K_ij = w_i.w_j and S = sum l_i w_i w_i^T, tr S = sum l_i and tr S^2 = sum l_i l_j K_ij^2, and tr S^2 >= (tr S)^2/m for every real l, so the trace step is the inequality of Vybíral's Corollary 2 (arXiv:1909.11726v2, p. 2: M symmetric positive semidefinite with ones on the diagonal, then M o M - (1/n) E_n is positive semidefinite). (e) "For t = 1, which gives every t by scaling", and the new words for H^n and z_i in section 2, which agree with the rest of the section. Computed again: d_ij + t <= pi on a grid of r and random configurations (the reviewer's `proof_wording_2_fable_checks.py`, part 3, floating point); by the helper, with rational numbers, the second statement of Theorem 2 and its case of equality on 3,254 simplices with integer edges for n = 2 to 5, the coefficients of Lemma 2 for k <= 90 and six values of s, and Vybíral's inequality and the trace identity on 3,594 matrices (`simplex_edge_lengthening_fable_change.py`, `..._fable_series.py`), and Proposition 4 with 40 digits (`..._fable_sphere.py`, which uses mpmath and numpy). Points, none an error. (1) A small gap in text that was not changed and that the new sentence relies on: the proof of Theorem 2 gives no reason for "equality only for X regular" in the first statement. It is one line: equality forces (n! V(X^(1/2)))^(2/n) = u u_*, which is equality in Theorem 1 (c) with s = 1/2. (2) Wording: "with another proof there" says too much. Vybíral writes M = A A^T and bounds the sum of the squares of all entries of A^T diag(c) A by the squares of its diagonal entries and then by Cauchy-Schwarz; Lemma 3 does the same with the eigenvalues in place of the diagonal entries (seen by the helper in his Theorems 3 and 4; the reviewer looked up only the statement of Corollary 2). (3) Wording: "For d_ij <= 2r, since ..." can be read as "for those d_ij that are at most 2r"; it means "because". After the new sentence of Lemma 2 the words "by monotone convergence" in the next line are no longer needed. (4) By the Crossref record of the DOI, seen by the helper, the paper of Schwartz is Geom. Dedicata 174 (2015) 121-144, online on 5 September 2014; PROOF.md has "(2014)". The PDF of arXiv:1407.4104v5 is headed "Lenghtenings of Tetrahedra", and the title in the text is that of the arXiv listing. Not checked: the unchanged text, apart from the proof of Theorem 2. Not opened: the journal versions of the two papers, I. Rivin (arXiv:math/0308239), Wirth and Dreiding (2013).

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every lemma, theorem, corollary and the proposition by hand, read the source (arXiv:1407.4104v5) in full, read `verify.py` line by line, wrote a program of his own and fed `verify.py` 17 records of his own. The helper re-derived the proof separately, wrote a second program and made 34 records; the reviewer ran that program and those records again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: b30f3bcb13659ad8358ae934a26d5ac8990b0535, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No false statement was found in Lemmas 1 to 4, Theorems 1 to 3, Corollaries 1 and 2, footnote (S) or Proposition 4. Two short steps are not written out (points 1 and 2 below), and each is filled there. The remark on the limit after Theorem 3 is a sketch without a proof; it is not counted and nothing else uses it.

| Statement | By hand | By program, nothing taken from this folder (R: the reviewer's, H: the helper's) |
| --- | --- | --- |
| Lemma 1 (circumradius as a maximum) | yes, for weights of any sign | H: exact, 72 simplices with n = 1 to 6, 54 of them with the circumcentre outside |
| Lemma 2: a_k > 0 and their sum; g_j and the ratio g_(j+1)/g_j; Kaluza's argument; B(1) < 1; the root of G; the only zero of kappa in [-1, 1] | yes; one step missing, point 2 | R: fractions and 50 digits, s = 1/2, 1/3, 9/10, 1/50, 2/7 with 60 terms. H: exact to order 48 for nine values of s |
| Lemma 3: the first term from B - J/m >= 0; K positive semidefinite with K_ii = 1; the trace step tr(S^2) >= (tr S)^2/m with weights of both signs; the equality case | yes: S is symmetric whatever the signs of the l_i, so Cauchy-Schwarz for its eigenvalues needs no sign; K_ii = kappa(1) = 1 | R: m = 2 to 7, weights of both signs. H: 72 matrices, s in {1/2, 1/3, 2/3, 1/4, 3/4}, with the bound lowered by 1/1000 noticed |
| Theorem 1 (a), with B = J/m + ((m-1)/m) C | yes | R and H: n = 2 to 6 (H: 247 simplices, exact for s = p/q with q <= 5) |
| Theorem 1 (b), the inversion and (X^s)* congruent to (X*)^s; the equality case | yes | R and H, the same simplices |
| Theorem 1 (c), induction over the facet; (d), Hölder | yes | R and H, the same simplices |
| Corollary 1 | yes, read as: X^p exists and is nondegenerate | H: the cases where X^2 exists |
| Corollary 2 (Korchmáros), the derivative 2/(n+1) | yes | R and H: n = 2 to 6 |
| Footnote (S) | yes | H: X^s exists in every case |
| Theorem 2: G is linear in D; three positive definite Gram matrices; Minkowski's inequality with three terms; (c) with s = 1/2; the step to (1 + t/dbar)^n by Corollary 2 and the two means | yes | R: n = 2 to 6, nearly flat simplices, t from 0.001 to 50. H: exact for rational edges, bounds for 48 others; its recount of the 64,290 simplices of result.json agrees |
| Theorem 2, equality only for the regular simplex | yes, for both inequalities; see point 3 | on examples only |
| Lemma 4 and Theorem 3 (a): P >= 0, M = -e^t C + Q, one negative eigenvalue, the sheet | yes | R: n = 2 to 5. H: exact inertia, 33 sets of points, some dependent or equal |
| Theorem 3 (b): two forms diagonalised together, q_0 < 1, the Jacobian | yes | R and H in floating point with many digits (evidence only): the Jacobian against the definition, areas for n = 2 |
| Proposition 4 | yes, with point 1 | R: m = 3 to 6. H: 396 cases, one within 10^-7 of the bound |
| The remark on the limit | not a proof, as the job and PROOF.md say | not checked |

Errors and gaps:

1. Proposition 4, end of the proof: "So M is positive definite. QED". For d(y_i, y_j) = d_ij + t one also needs d_ij + t <= pi, because cos(d_ij + t) is the cosine of a distance only then. It holds: d_ij <= 2r, and arcsin(cos^2 r) <= pi - 2r (for r <= pi/4 the right side is at least pi/2; for r >= pi/4 it says cos^2 r <= sin 2r, that is tan r >= 1/2). The word "distinct" in the statement is not needed.
2. Lemma 2: "For 0 <= b < 1, B(b) = 1 - 1/G(b)". The numbers beta_j are defined by a recurrence, and the sentence uses that the series B converges for 0 <= b < 1 and that G (1 - B) = 1 holds there as functions. Not said. It follows from the recurrence: g_k = sum of beta_j g_(k-j) >= beta_k, so the series B converges absolutely wherever G does, also at b = 1.
3. Theorem 2 says "equality only for X regular" after the first inequality only. RESULT.md, STATEMENT.md (Target 1) and the claim `sharp_factor` say it for (1 + t/dbar)^n. This is true and takes one line that is not written: equality there forces equality in the first inequality.
4. PROOF.md, start: "On p. 6 he asks for a conceptual proof and for hyperbolic and spherical versions", and STATEMENT.md, Target 1: "it wishes for a conceptual proof, since its own method is unlikely to work in higher dimensions". The sentence of the source, which STATEMENT.md quotes correctly, wishes for a conceptual proof of its Theorem 1.4, where only some of the edges grow. PROOF.md says itself that Theorem 1.4 is not treated. The same words are in `claim` in status.toml.
5. Lemma 3, last line, and the list "Used from the literature": "The trace step ... is the idea of Vybiral's proof". No reference is given. The reviewer opened J. Vybíral, "A variant of Schur's product theorem and its applications", arXiv:1909.11726v2: the inequality that the trace step proves, sum of l_i l_j K_ij^2 >= (sum l_i)^2/m for K positive semidefinite with ones on the diagonal, is its Corollary 2. Its proof there (Theorems 3 and 4, with M = AA* and row sums) is not a trace argument, and "for K = B" is not clear, since the step is used for K = (kappa(b_ij)).
6. The source: the title on arXiv is "Unit Lengthenings of Tetrahedra"; "Lengthening a tetrahedron" is the title in the journal. Its Theorem 1.1 is stated for lengthening by one unit; the form with t follows by scaling, which the folder does not say. The appendix of the source proves its Theorem 1.2 by the same decomposition of (d + t)^2 as the existence part of Theorem 2 here; PROOF.md credits Theorem 1.2 for existence.
7. Small: section 2 writes x_0 both for a point and for a coordinate; the docstring of `verify.py` speaks of Cayley-Menger determinants, and the code uses the leading minors of the Gram matrix, which is equivalent.

`verify.py`: read line by line. For each entry [n, L, t, count] it goes through all arrays of whole edges from 1 to L, keeps those whose Gram matrix at x_0 has positive leading minors (fraction-free elimination, whole numbers only), checks that the longer simplex exists and the inequality of Theorem 2 in a form with whole numbers, that equality holds only when all edges are equal, and the count. It also checks the types, the order of the entries and a size limit. Sound. It checks Theorem 2 on these simplices only; Theorems 1 and 3 and Proposition 4 are not in it, and RESULT.md does not claim more.

The source was read by the reviewer in full (arXiv:1407.4104v5): Theorems 1.1 and 1.2 and both sentences of p. 6 are as STATEMENT.md gives them. The helper opened the paper of Wirth and Dreiding (Elem. Math. 68 (2013) 56-64) and found the conjecture on p. 64; the reviewer did not open it. Not opened by either: Oppenheim 1974, Ji Chen 1989, Korchmáros 1974, Kaluza's paper, Rivin's paper, the journal version of the source, and the papers of Yang and Zhang, S. Yang and Leng that STATEMENT.md lists. None of them is used in a proof: Kaluza's theorem and Schoenberg's criterion are proved in PROOF.md, and Minkowski's and Schur's theorems are standard.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program, with two groups of wrong variants that must fail | `uv run python docs/review-d/simplex_edge_lengthening_fable_steps.py` | 7,311 checks, 0 failures, 5 s; both groups noticed |
| The helper's program, with 20 wrong variants that must fail | `uv run python docs/review-d/simplex_edge_lengthening_fable_check.py` | 29,892 checks, 0 failures, 23 s; all 20 noticed |
| `verify.py` on 14 wrong records of the reviewer: a count one too large and one too small; the count of n = 3 for n = 4; a float step; a count as text; n = 1; entries out of order; an entry twice; no entry; a record cut short; step 0; edges to 8 with the count for 7; all triples counted as triangles; an entry as an object; a nested count | `uv run python problems/simplex_edge_lengthening/verify.py <record>` | exit 1 each |
| `verify.py` on 3 true records of the reviewer: an unchanged copy, its first two entries, and the single entry [2, 3, 2, 15], whose count was found by hand | the same | exit 0 each |
| `verify.py` on the helper's 34 records | the same | 30 wrong ones exit 1, 4 true ones exit 0 |

Read in part: `check_lemmas.py` (the helper ran it: exit 0). Not read: `search.py`, `test_problem.py`, the controls. Not checked: Theorem 3 (b) by program is in floating point, and no hyperbolic volume was computed for n >= 3, so (b) rests on the hand derivation; the equality cases rest on the hand derivation and on examples; the remark on the limit; whether the spherical volume grows, which PROOF.md leaves open.

## Dead ends

- Not settled: whether the volume grows on a sphere; a sharp factor in hyperbolic space; the source's Theorem 1.4 (only some edges grow) in higher dimensions.
