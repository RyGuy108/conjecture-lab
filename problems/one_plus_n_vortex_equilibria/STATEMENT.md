# The (1+N)-vortex problem with identical weak vortices has exactly three relative equilibria

- **Field:** math (mathematical physics: point vortices, relative equilibria)
- **Source:** A. M. Barry, G. R. Hall, C. E. Wayne, "Relative equilibria of the (1+N)-vortex problem", J. Nonlinear Sci. 22 (2012) 63-83, arXiv:1012.1002, sections 4.3 and 5.2. "We cannot answer this question conclusively at this time, but we have numerically observed only these three families for N <= 100."
- **Added:** 2026-12-24

## Statement

N >= 3 is an integer. z_j = e^(i theta_j), j = 1..N, are pairwise distinct points of the unit circle and S = z_1 + ... + z_N. The limit
potential of N identical weak vortices around one strong vortex is

    V(theta) = - sum_{i<j} [ cos(theta_i - theta_j) + (1/2) log(2 - 2 cos(theta_i - theta_j)) ].

Two configurations are in the same class if a rotation and a relabelling take one to the other. A critical point is
nondegenerate if the kernel of the Hessian of V is spanned by (1,...,1). The index is the number of negative
eigenvalues of the Hessian. Coinciding points (collisions) are excluded, as in the source.

**Statement 1 (Theorem 1 of PROOF.md).** For every N >= 3, V has exactly three classes of critical points. All are nondegenerate: the regular N-gon (index 2), a class A
(index 0, the global minimum) and a class B (index 1).

**Statement 2 (Theorem 1').** The same for V_kappa = - sum_{i<j} log|z_i - z_j| - (kappa/2)|S|^2 with any real kappa > (N-1)/N. V differs from V_1 by the constant N/2.

**Statement 3 (Corollary 2).** For N >= 3 let d be the smallest mutual distance in the three classes of Statement 1 and 0 < m < d. For all sufficiently small eps != 0, depending on N and m, the
planar (N+1)-vortex problem with circulations 1, eps, ..., eps has exactly three relative equilibria, up to rotation, translation, scaling and
relabelling of the weak vortices, whose weak vortices are at mutual distances >= m in the scaling with angular velocity 1 or -1.

**Statement 4 (Proposition 3).** For every N >= 3 and a > 0, - sum_{i<j} log|z_i - z_j| - a sum_j cos theta_j has exactly two critical points on unlabelled configurations of N distinct points, with
invertible Hessians of index 0 and 1.

**Finite range.** Statement 1 for each N from 3 to 100, by exact computation (`verify.py`).

There is no Lean challenge.

## Literature check

- **Searches (2026-12-24, by a scout and a second reader for this lab; notes kept outside the repository, summarised here):**
  - alphaXiv discover_papers, 11 queries by topic: exact count for the (1+N)-vortex problem; dominant vortex, coorbital, "exactly three", since 2024; log gas on the circle in a cosine field, para-orthogonal polynomials, electrostatics; Lipkin-Meshkov-Glick model, Bethe roots, Whittaker-Hill, Razavy; Majorana zeros in that model; log gas with Hamiltonian mean field, Morse index; zeros of Ince and Whittaker-Hill polynomials; finite-N saddles of the Gross-Witten-Wadia model; finite-N saddles of double-trace unitary matrix models; particles on a ring with logarithmic repulsion; symmetry in the 1+n coorbital problem. Nothing with the count.
  - WebSearch (extended), 10 queries: wording of papers that cite Barry, Hall and Wayne; the theses of Hoyer-Leitzel and of Barry (two wordings); logarithmic charges in a cosine field; "for all N" with a polynomial method; Stieltjes generating polynomial with (1+N)-vortex; a Zenodo 2026 wording; Gross-Witten-Wadia at finite N; Tsai's (1+3) count. Nothing with the count.
  - GitHub repository search (6 wordings) and code search ("(1+N)-vortex", "weak vortices" relative equilibria, 1508.07520, author names, LMG with vortex, log gas with Whittaker-Hill). The code query "1012.1002" timed out. Found vexpaer/justsomepaper (below). Also looked into: GENChase, Foundation-0/relative-equilibria, ivan-fr/planar-n-vortex-equilibria, HandsomeSteven666/coorbital-polygon-uniqueness (Newtonian), and issues and pull requests of OpenRSI-Foundation/physics-commons and lefttosolve2/open-math-agents. Nothing on this count.
- **Searches (2026-12-24, for this folder):**
  - alphaXiv discover_papers, "Exact number of relative equilibria of the (1+N)-vortex problem with identical infinitesimal vortices for every N, proof that there are exactly three" (recent first): 1012.1002, 1508.07520, 2609.15090 (four identical vortices), 1407.7151, 1208.4204, 1704.08647, 2103.06037, 2103.11975, 2611.19478 (generic finiteness), 1709.01242, 1301.6194, 2406.12144, 2004.08437, 2309.04320. Titles and abstracts: none gives this count.
  - alphaXiv discover_papers, "Exact classification of real critical points at finite N of logarithmically interacting particles on the circle in a cosine field (Gross-Witten-Wadia action), Morse index, polynomial eigenvalue problem": 1610.09948, 2308.06320 (opened in part: large N only) and ten more on the large-N matrix model. None classifies the critical points at finite N.
  - WebSearch (extended), '"(1+N)-vortex problem" identical weak vortices number of relative equilibria "exactly three" proof all N Barry Hall Wayne': the source, 2004.08437, papers on four vortices.
  - WebSearch (extended), "point vortices one strong N weak equal vortices ring relative equilibria count uniqueness Lipkin-Meshkov-Glick OR Sturm-Liouville OR Stieltjes polynomial critical points circle 2025 2026": surveys of Aref and others. Nothing with the count.
- **Searches of 2026-12-25 by Ryan's browser agent in his own browser** (its report, quoted and not checked again here): all 25 works that Google Scholar lists as citing the source and about 15 more results (four queries: the title, and
  three on Barry's thesis); MathSciNet MR2878652 with its 12 citations and three related reviews; zbMATH 1329.76047; Zenodo's own search, "1012.1002" and "1+N" AND "vortex" AND "relative equilibria"; GitHub code, "1012.1002"; arXiv,
  "(1+N)-vortex", two matches. No upper bound of three for all N, screened by title, abstract or review. New to this record: doi:10.1137/15M1036403 (2016) is the published version of arXiv:1508.07520, on dominant vortices with
  general weak circulations; Hoyer-Leitzel and Le, J. Dynam. Differential Equations 38 (2026) 323-354 (doi:10.1007/s10884-025-10410-0) is the final version of 2004.08437, on symmetric configurations for N = 4; the MathSciNet
  review of Tsai's paper (MR3638321) points out problems in some of its preliminary equations. It did not find the work of X. Wang, below.
- **Could not be read:** the journal version of the source (Springer; its citing works were screened as above), J. Dynam. Differential Equations 2025 (final version of 2004.08437), Tsai, "Numbers of relative equilibria in the planar four-vortex problem" (J. Nonlinear Sci. 2017; it holds the case (1+3)), OpenAlex, Semantic Scholar, Crossref, OpenCitations, DataCite, SIAM's cited-by pages, ADS. Barry's thesis "Vortex crystals in fluids" (2012) is not open access; only its abstract page was read ("at least three distinct families"). It is the most relevant unread document. Hoyer-Leitzel's thesis (2014): abstract page only.
- **Sources opened:**
  - Barry, Hall, Wayne, arXiv:1012.1002v1 (text extraction, in full, 2026-12-24).
  - Cors, Hall, Roberts, Phys. D 280-281 (2014) 44-47 (authors' preprint, in full, 2026-12-25).
  - X. Wang, "Non-existence of local maxima and opposite-sign linear instability in the (1+N)-vortex problem", December 2026, https://github.com/vexpaer/justsomepaper, folder papers/barry-hall-wayne-vortex-instability, in the repository history since 2026-12-04 (README and the statements of paper.tex, 2026-12-24).
  - Buividovich, Dunne, Valgushev, arXiv:1512.09021v2 (Phys. Rev. Lett. 116 (2016) 132001), in full, 2026-12-24.
  - Opened by the second reader, not again here: Barry, Hoyer-Leitzel, arXiv:1508.07520; Hoyer-Leitzel, Le, arXiv:2004.08437v3; Deng, Hampton, Wang, arXiv:2203.00163; 2608.19958; 2609.15090; 2610.04563; 2610.31036; 2611.19478; Alvarez, Martinez Alonso, Medina, arXiv:1610.09948; Simanek, arXiv:1501.05672; Dubickas, Pritsker, weighted Fekete points on the circle.
- **What is known:**
  - The source gives the count for N = 2 and N = 3 (N = 3 "by straightforward computations", section 4.2), that the N-gon is nondegenerate with two negative eigenvalues, and that there are at least three families if all critical points are nondegenerate (Corollary 1). For N >= 4 "exactly three" is numerical (N = 4 "numerically observed", N <= 100 by Newton's method), and so is "exactly one negative eigenvalue" for the third family. Its Theorem 2 links linear stability for small eps to minima and maxima of V.
  - 1508.07520 finds the N = 3 critical points for identical vortices again by the Hermite method. 2004.08437 (2024 version) treats N = 4 under an assumption of symmetry and still calls the results for identical vortices numerical.
  - Cors, Hall and Roberts (2014; Hall is an author of the source) prove that the regular N-gon is the only critical point with S = 0 (Corollary 3.4; for equal circulations also Aref 2011).
    On the (1+N)-vortex problem they say only that it "always has at least three central configurations".
  - Tsai (J. Nonlinear Sci. 2017; article page only) gives 8, 10, 12 or 14 relative equilibria for the (1+3)-vortex problem; 14 fits the identical case.
  - X. Wang proves trace(Hess V) > 0 for N >= 4, so V has no local maximum and no nondegenerate critical point continues to a linearly stable equilibrium for eps < 0. That consequence is his, not claimed here. No count and no index of the third family there; its README says "No claim of complete resolution of the original dynamics question."
  - 1512.09021 finds the saddles of the Gross-Witten-Wadia action (Statement 4 up to a constant) numerically at finite N, up to N = 400, with m negative modes for the saddle m. 1610.09948 characterises them for large N.
- **Verdict:** no proof of the count for N >= 4 was found, but the search is incomplete (list above). This folder adds a written proof for every N >= 3 (reviewed by another model on 2026-12-25, not by a person) and an exact check for N from 3 to 100. No claim of priority is made.

## Target screen

- **Why this target:** a question stated as open in the source, with a small exact answer. It is the identical-vortex case of a known family of problems.
- **Best known and the gap:** N = 3 proved, N >= 4 numerical up to N = 100 (source); at least three families under a nondegeneracy assumption. Open there: exactly three, nondegeneracy, the index of the third family.
- **What would count:** full: a proof for every N. Partial: an exact count for a finite range of N; either of the count, nondegeneracy or the index for every N.
- **First attack:** the polynomial with zeros at the vortices satisfies a second-order linear equation, so critical points become eigenvectors of a tridiagonal matrix with a condition that links the eigenvalue to |S|. Count zeros on the circle by Sturm-Liouville theory and solutions of the condition by a monotonicity argument along the matrix.

## Plan

- PROOF.md: the proof for every N.
- search.py finds, in each parity sector, every a > 0 at which a^2 is an eigenvalue, and the zeros of the eigenpolynomial, in multiple precision.
- verify.py builds the matrices from the differential operator, isolates all positive zeros of the determinant by Descartes' rule, decides for each whether the polynomial has all zeros on the circle, checks the original equations and the Hessian in integer interval arithmetic. A fourth class for some N <= 100, or a wrong index, would show up as an unlisted or refused zero.
