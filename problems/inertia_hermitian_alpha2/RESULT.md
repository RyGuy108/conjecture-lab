# Result: Least order of a graph with independence number 2 whose inertia bound is attained by no Hermitian weight matrix

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**The least order is 15 or 16. Which of the two is not decided.** Nothing here is claimed as new: the literature search is incomplete (STATEMENT.md lists what was not searched), and a
review by another account found no error (Review below). Definitions are in STATEMENT.md: a weight matrix of G is a complex Hermitian matrix with zero diagonal that is zero at every non-edge, nn is the number of eigenvalues >= 0, and
G attains the inertia bound if some weight matrix has nn = alpha(G).

1. **Up to 14 vertices (checked in CI, exact).** Every graph with independence number 2 on at most 14 vertices has a weight matrix with exactly 2 eigenvalues >= 0. `result.json` holds, for each of the 1948
   graphs on 2 to 14 vertices with independence number 2 in which every edge is needed, a matrix Z with 2 columns and a weight matrix W over the Gaussian integers with Z Z* - W positive definite. `verify.py`
   generates the lists of graphs itself and tests every matrix with integers. The step from these graphs to all graphs, and from "Z Z* - W positive definite" to "2 eigenvalues >= 0", is Lemmas 1 to 3 of
   PROOF.md.
2. **16 vertices (written proof, not checked by a program).** The complement of the Clebsch graph has independence number 2, and every weight matrix of it has at least 3 eigenvalues >= 0
   (PROOF.md, Theorem 2 and Corollary 1). The proof is the one of Theorem 4.1 of Chen and Zhang, arXiv:2611.27000v1, which gives ">= 2" for this graph, with one term kept that their Lemma 2.2 drops; the
   term is positive when the second adjacency eigenvalue is positive, and the inequality becomes strict. Their two lemmas are proved again in PROOF.md so that nothing rests on the preprint.
3. **So** the least order of a graph with independence number 2 that attains the inertia bound with no Hermitian weight matrix is at least 15 (by 1) and at most 16 (by 2).
4. **15 vertices (computed off CI, exact, not in `verify.py`).** There are 5036 graphs on 15 vertices with independence number 2 in which every edge is needed. `offci_order15.py` found an exact matrix as
   in 1 for 5035 of them (`order15.json.gz`). The one left is the complement of the Clebsch graph minus a vertex, G_15. By Lemma 2 of PROOF.md, a graph on 15 vertices with independence number 2 that does
   not attain the bound must contain G_15 as a spanning subgraph, and then G_15 does not attain it either. So: **the least order is 15 if G_15 has no weight matrix with 2 eigenvalues >= 0, and 16 if it has one.**
5. **Proposition 3 of PROOF.md:** if G_15 attains the bound, it does so with a weight matrix W such that W and its block on the 5 vertices not adjacent to the deleted vertex (in
   the complement of the Clebsch graph) are nonsingular; then the block of W^{-1} on the other 10 vertices is negative semidefinite, and the block of W on the 5 vertices has exactly 2 positive eigenvalues.

### Not established

- Whether G_15, the complement of the Clebsch graph minus a vertex, attains the bound. The numerical search finds no matrix for it (best least eigenvalue of Y about -0.005 to -0.007 over the starts tried, against at least
  0.25 for each of the other 5035 graphs in a first run in the scratch directory). That is evidence only; it proves nothing. The target of the task, "G_15 does not attain the bound", is **not proved**.
- Anything for graphs with independence number 3 or more, or for more than 15 vertices other than the Clebsch graph.
- That the result of 1 was not known. Not searched: Google Scholar, MathSciNet, zbMATH, Zenodo's own search. Not opened: Sinkovic (arXiv:1609.02826), Kwan and Wigderson (arXiv:2312.04925), and the
  references of the House of Graphs page.

### What is proved, what is computed

| Statement | Kind | Checked by |
|---|---|---|
| Lists of graphs for 2 to 14 vertices are complete | computation, two generators | `verify.py` in CI (own generator, compared with the record and the published numbers), `search.py`, Lemma 3 |
| Each recorded W is a weight matrix with Z Z* - W positive definite | exact computation | `verify.py` in CI; `check_lemmas.py` recomputes nn = 2 from the characteristic polynomial for 73 of them |
| Lemmas 1, 2, 3 | written proof, reviewed | `check_lemmas.py` on small cases |
| Lemmas 4, 5, Theorem 2, Corollary 1 (16 vertices) | written proof, reviewed | `check_lemmas.py`: the inequalities in floating point on 21 random weight matrices; the facts about the Clebsch graph exactly; Theorem 2 itself by no program |
| 15 vertices: 5035 of 5036 graphs have a matrix | exact computation, off CI | `offci_order15.py check` (integer code of `verify.py`) |
| Proposition 3 | written proof, reviewed | the inertia formula on random matrices only |
| G_15 does not attain the bound | **not proved** | numerical search only |

## How it was checked

All commands from the repo root. Python 3.13.18 under `uv` 0.14.0 with numpy 2.5.5 for `search.py`, `check_lemmas.py` and the tests; `verify.py` needs only the standard library (run with Python 3.14.7 and
3.13.18). Machine: Apple silicon, one core. Dates: 2026-12-26.

| Command | Result | Time |
|---|---|---|
| `uv run python problems/inertia_hermitian_alpha2/search.py` | wrote `result.json`: 1948 graphs, each with an exact matrix | 480 s of processor time (26 minutes of wall time beside another job) |
| `python3 problems/inertia_hermitian_alpha2/verify.py` | accepted; prints the two `CLAIM:` lines | 13 s |
| `python3 problems/inertia_hermitian_alpha2/verify.py <control>` for the 2 good and 22 bad controls | good accepted, bad rejected, each for the defect in its name | under 1 s each |
| `uv run python problems/inertia_hermitian_alpha2/check_lemmas.py` | 36862 cases, 0 failures | 11 s |
| `CONJECTURE_LAB_NO_CHECKER=1 uv run pytest -q problems/inertia_hermitian_alpha2` | 38 passed | 56 s |
| `uv run python problems/inertia_hermitian_alpha2/offci_order15.py search` | 5036 graphs generated; wrote `order15.json.gz` (1.8 MB): 5035 graphs with an exact matrix, 1 without | 1637 s |
| `uv run python problems/inertia_hermitian_alpha2/offci_order15.py check` (integers only; tried on damaged files in the Review) | accepted: 5036 graphs generated again, 5035 exact matrices pass, the one graph without is the complement of the Clebsch graph minus a vertex | 77 s |

`verify.py` imports nothing from `search.py` and shares no code with it but the test for positive definiteness, which is the same function in both (Review): it has its own graph6 reader, its own generator of the graphs (a vertex of least degree is added last; `search.py` tries every neighbourhood), its own
isomorphism test (colour refinement and backtracking; `search.py` uses a canonical form), and tests positive definiteness by the leading principal minors of the real matrix of twice the order.
`max_order` is read from the input, so that the controls can be small (9 vertices); `claims.toml` binds the claim to `max_order = 14` in `result.json`, and the printed `CLAIM:` lines name the input's value.

The matrices were found in floating point (`search.py`: ascent on a smooth lower bound of the least eigenvalue of Y over unit rows of Z and the free entries of Y), then rounded; only the exact test counts.

## Review

### Review by account A, 2026-12-27 (PROOF.md, every section; verify.py; the matrices)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). Author: account D on `claude-fable-5-2`, so this is a review by a different model for correctness. It is not a novelty review: the literature
search was not repeated, and nothing here is called new.

Commit read: dd5a1e58 (PR 225). `reviewed_commit`: 028fa1570d607ee14573d0d5ece4c84b693f4e24, which adds this section, the reviewer's programs, the two corrections below and the sentences about review. No receipt: the status stays `partial`.

**Verdict: the proofs hold. No error and no gap found.** So the least order is 15 or 16, and the graph on 15 vertices stays open. Every step was worked through again by hand.

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Inertia bound, Lemma 1 | hold | nn(W) = 2 from the eigenvalues of all 1948 + 5035 matrices (floats) |
| Lemma 2, Lemma 3 | hold | the lists of maximal triangle-free graphs on 2 to 15 vertices with every set S tried: 1, 1, 2, 3, 4, 6, 10, 16, 31, 61, 147, 392, 1274, 5036 |
| Theorem 1 | holds | each recorded graph is the complement of one on the list, each once; all 1948 certificates, exactly |
| Lemma 4 | holds, with the compactness step | the normalisation reached by iteration for 180 random weight matrices (floats) |
| Lemma 5 | holds | both comparisons before they are added, (2) and (1), for the same 180 (floats) |
| Theorem 2 | holds | nn(W) above the bound in all 180, for the Clebsch graph, C_5, the Petersen graph, 5 K_2, the Paley graph on 13 vertices and the 4-cube (floats; a test, not a proof) |
| Corollaries 1 and 2 | hold | the facts about the Clebsch graph, exactly |
| Proposition 3 | holds | |P| = 10, Q is a clique, det A(G_15) = -49152, det A(K_5) = 4, exactly |
| 15 vertices, all but one graph | | all 5035 certificates, exactly; the one graph without is the complement of the Clebsch graph minus a vertex |

**The points the author asked to look at.**

- *The compactness step of Lemma 4.* Φ is continuous on the diagonal matrices with positive entries and product 1, and Φ(S) >= ε Σ s_i^2. So on {Φ <= Φ(I)} the entries are bounded above; as their product is 1, each is bounded below by a positive number; the set
  is closed, contains I, and stays away from the boundary. Hence it is compact, and a minimum on it is a minimum everywhere. ε is fixed before the minimum is taken, as it must be.
- *Theorem 2.* The strict inequality is right. It needs b = λ_2 > 0, every δ_i > 0 and a unit vector u, and then b Σ δ_i |u_i|^2 > 0. δ_i = ε d_i^2 > 0 holds because W has zero diagonal and ε > 0. Chen and Zhang have the same matrix inequality in the proof of their
  Lemma 2.2 (pages 6 and 7, opened for this review) and drop the term bΔ there, so ">=" is what their statement gives.
- *Independence of verify.py from search.py.* The graph reader, the generator, the isomorphism test and the building of Y are different code. **The test for positive definiteness is not:** `positive_definite` is the same function in both files, up to
  names. It is right (fraction-free elimination, all pivots positive). The reviewer's program eliminates in the n x n matrix over the Gaussian integers instead of the real matrix of order 2n, and accepts the same 6983 matrices.

**Corrected** (claims.toml, two notes on earlier work; no claim changed). They said that Chen and Zhang ask for graphs with independence number 2 that do not attain the bound "and give none below 16 vertices", and that they ask whether the complement of the Clebsch
graph attains it. Question 1.3 asks for which classes the bound is attained, Section 4.2.1 is about large orders, and the graph is not mentioned in the 16 of 18 pages read (all but 9 and 10).

**The reviewer's programs:** `docs/review-a/inertia_hermitian_check.py` with `inertia_hermitian_mtf.cpp` (nothing imported from `problems/`; 8 seconds, or under 5 minutes with `--order15`; exit 0 both times).

**Near misses** (not in the repository). verify.py: 13 altered copies of the record cut to 10 vertices, all rejected: a weight changed by 4000, a graph missing with the count kept or lowered, a graph twice, a zero row of Z, `least_order` 12 or an upper value 15,
`max_order` 11 without the graphs, an entry below the diagonal, `true` for 1, the Clebsch graph changed, an edge of a graph changed, a weight on a non-edge. `offci_order15.py check`, which had not been tried on a damaged file: a graph missing, a graph twice, a float, the
open graph left out and another graph in its place are rejected. A weight raised by 40 is accepted, and rightly: that matrix still has 2 eigenvalues >= 0 (with 60 it has 3, and it is rejected).

**The folder's own checks at the commit read:** verify.py exit 0; check_lemmas.py exit 0, 36,862 cases, 0 failures; `offci_order15.py check` accepted the unchanged file.

**Small remark** (nothing applied): section 3, last sentence: "some other vertex" should be "some other vertex outside S", which is what both programs test; a vertex of S has no neighbour in S.

**Not checked:** novelty and the literature; the dead ends for 15 vertices, whose programs were not kept; that the search finds no matrix for G_15 or G_16. search.py was read, not run.

## Dead ends

All of the following concern G_15 (15 vertices). They were float computations in a scratch directory outside the repository; the programs were not kept here. The task description says that two easy
certificates for order 15 had failed before; those were not available, so it is not known whether they are among these.

- **Lemma 5 of PROOF.md with a matrix F on G_15's complement.** For a real symmetric F supported on the edges of the Clebsch graph minus a vertex and on the diagonal, with aI + cJ <= F <= bI + rJ, the
  proof of Theorem 2 gives nn >= 15c/(b - a) (strictly, under a sign condition). With F invariant under the automorphisms of the graph (two edge weights and two diagonal values), the best value found was
  **1.874 < 2**. Reason: the graph is not regular, and the all-ones vector is not an eigenvector of a useful F.
- **The same with a weighted normalisation.** Lemma 4 can be done with (B_+)_ii proportional to given positive numbers 1/e_i in place of 1/2; the bound becomes c times the sum of the 1/e_i, or, in
  eigenvalue form, (λ_1 - λ_n)/(max(λ_2, largest diagonal entry) - λ_n) for a weighted matrix with a positive top eigenvector. With the symmetry of the graph the best value found was **1.904** (1.915 in the
  eigenvalue form). Without symmetry, hill climbing gave values up to 1.998, which approach 2 only as the weights concentrate on a single edge; no value above 2 was found.
- **Complex Hermitian F.** With the entries of the top eigenvector kept at least 0.12 in absolute value, the best value was 1.83.
- **A dual criterion.** nn(G) >= 3 if for every n x 2 matrix Z there is a nonzero positive semidefinite M, supported on the non-edges of G and the diagonal, with M Z = 0 (then tr(MW) = 0 contradicts
  Z Z* - W > 0). Taking M of a fixed form D* M_0 D gives back the bound n/ξ by the orthogonal rank ξ, and that cannot exceed 2 for a graph with independence number 2 (rough argument, not written out: a matrix
  supported on a triangle-free graph has a cube of trace 0, which forces rank at least n/2). No other way to choose M for every Z was found.
- **Deleting vertices.** Theorem 2 needs a regular graph; for G_15 as an induced subgraph of the complement of the Clebsch graph, inequality (2) of PROOF.md only gives 15/2 <= 2ρ < 8.
- **The numerical search as a test.** For the Clebsch graph (16 vertices) it finds no positive value either, as Corollary 1 predicts. For the 14-vertex graph obtained by deleting two adjacent vertices of
  the Clebsch graph it finds 0.26; deleting two non-adjacent vertices was not tried separately (the result for 14 vertices covers every such graph).
- **Not tried:** a semidefinite program for the dual criterion (no solver is installed here); an exact argument from Proposition 3.
