# Log-concavity of the h\*-polynomials of the r-stable second hypersimplices (Braun-Solus)

- **Field:** Ehrhart theory
- **Source:** B. Braun, L. Solus, "Shellability, Ehrhart theory, and r-stable hypersimplices", arXiv:1408.4713v3 (16 March 2016), p. 33: Conjecture 4.16 ("The h\*-polynomials of the r-stable second hypersimplices are unimodal") and Conjecture 4.17 ("The independence polynomials I(G_{n,r,l}; x) are unimodal", offered as a first step). Published as "r-Stable hypersimplices", J. Combin. Theory Ser. A (2018), doi:10.1016/j.jcta.2018.03.002; that version was not opened.
- **Added:** 2026-12-26

## Statement

n and r are integers with r >= 1 and n >= 2r + 1. The circular distance of i and j in Z_n is min(i − j mod n, j − i mod n). The **r-stable second hypersimplex** P(n, r) is the convex hull in R^n of the points e_i + e_j with circular distance of i and j at least r. It has dimension n − 1. For r = 1 it is the second hypersimplex; for n = 2r + 1 it is a simplex.

L(m) is the number of points of Z^n in mP(n, r). The **h\*-polynomial** of P(n, r) is h\*(x) = h\*_0 + h\*_1 x + ... with sum_{m >= 0} L(m) t^m = h\*(t) / (1 − t)^n.

A sequence is **unimodal** if it rises weakly and then falls weakly. It is **log-concave** if a_{i−1} a_{i+1} <= a_i^2 for all inner i. It has **no internal zeros** if the positions with a_i ≠ 0 are consecutive. The last two together imply the first for nonnegative numbers.

**Conjecture 4.16.** The coefficients of h\*(x) are unimodal for all n and r.

**Conjecture 4.17.** The coefficients of the independence polynomials I(G_{n,r,l}; x), 1 <= l <= n, are unimodal. The graphs come from the source's shelling of a triangulation: the vertices of G_{n,r,l} are certain points of a ladder-shaped region of lattice paths, and two are joined if they do not occur together in the minimal new face of a simplex. The definition is repeated in PROOF.md, section 6.

**What this folder shows** (PROOF.md, a written proof; account D reviewed it for correctness on another model, RESULT.md, Review). Theorem A and Conjecture 4.16 are not new, see What is known:

- Theorem A: h\*_i is the number of sets of 2i elements of Z_n with at most i elements in each window of r + 1 consecutive elements.
- Theorem B: the coefficients of h\*(x) are log-concave without internal zeros, for all n and r. This contains Conjecture 4.16.
- Theorem C: the same for I(G_{n,r,l}; x), for all n, r, l. This contains Conjecture 4.17.

**Finite range.** Theorems A and B for all 2r + 1 <= n <= 13 from lattice point counts (`verify.py`).

There is no Lean challenge.

## Literature check

- **Searches (2026-12-26):**
  - FlareZ123/sniper (GitHub), cloned at commit 45f5eec (19 December 2026, 2,290 problem folders) and searched as text, files up to 5 MB: "1408.4713", "1306.3247", "2612.39016", "stable hypersimplex/hypersimplices", "Braun ... Solus", "hypersimpl", "Solus". One hit on stable hypersimplices, in problems/polar-sep-gamma-positivity: gamma-positivity for the Gorenstein ones. For the second hypersimplex that is n = 2r + 2, where h\* = (1 + x)^(r+1) was known. Nothing on the conjectures.
  - GitHub code search: "stable hypersimplex" (1 file), "stable hypersimplices" (0), "stable second hypersimplex" (0), Braun Solus unimodal hypersimplex (7), 1408.4713 with "unimodal" (1), hypersimplices "log-concave" "h\*" (12), alcoved "log-concave" lattice (16). By path these are lists of papers or open problems, bibliographies, and work on the full hypersimplex; 10m-u/open-problems-catalog lists the source. The files themselves could not be opened from here. The search for "1408.4713" alone timed out. Repositories, issues and pull requests on stable hypersimplices: none on the conjecture.
  - OpenAlex: the works that cite the source (6), Sinn–Sjöberg (6) and the November preprint below (2), by title; full-text search for "stable hypersimplices" or alcoved polytopes with unimodal (50, the newest 40 by title), and for "stable hypersimplices" with unimodal or log-concave since 2018 (4). No solution.
  - alphaXiv, three queries on r-stable hypersimplices, unimodality for alcoved polytopes, and discrete Prékopa–Leindler inequalities for h\* or lattice counts. Web search, two queries. No solution.
  - A literature report by Ryan's browser agent of the same day (MathSciNet MR3780419, zbMATH, Google Scholar's four citing works, the thesis): no general proof.
  - **Second search of the same day**, by `conjecture-lab prior`: 26 repositories of other AI projects (`prior-repos.toml`), searched for the arXiv number, the DOI and "stable hypersimplex". One repository works on the source, and it has a proof of Conjecture 4.16 (What is known). The GitHub code searches above had missed it. Conjecture 4.17 is not in its proof.
- **Not read:** Zenodo and DataCite (the machine used cannot reach them), so in particular the full text of Schubr's preprint below; Leaps in Bounds, zerothesis.com, the trackers of machine-found results, the arXiv listings.
- **Sources opened (2026-12-26):**
  - The source, as extracted text; Sections 3 and 4 in full.
  - K. A. Adiprasito, M. Zhang, "Unimodality of the hypersimplex", arXiv:2612.39016v1 (23 December 2026), in full: all hypersimplices Δ_{k,n}, so r = 1 here. Nothing on r >= 2.
  - R. Sinn, H. Sjöberg, "Do alcoved lattice polytopes have unimodal h\*-vector?", arXiv:2104.15080v1, most pages: yes if there are interior lattice points and all facets have lattice distance 1 to them. P(n, r) has no interior lattice point.
  - N. Gozlan, C. Roberto, P.-M. Samson, P. Tetali, "Transport proofs of some discrete variants of the Prékopa–Leindler inequality", arXiv:1905.04038v1, Sections 1 and 2; published in Ann. Sc. Norm. Super. Pisa, doi:10.2422/2036-2145.201906_002. Theorem 3 there is Lemma 6 of PROOF.md in dimension 1. They credit it to B. Klartag and J. Lehec, "Poisson processes and a four-function theorem on the integer lattice", which was not opened.
  - S. Schubr, "Discrete Jensen inequalities for alcoved lattice counts, planar flows and transportation tables", Zenodo, doi:10.5281/zenodo.24430652 (21 November 2026), **abstract only**: log N(E a) >= E log N(a) for the numbers N(a) of lattice points of type-A alcoved polytopes, with all bounds on differences varying together. The step from Theorem A to Theorem B is a case of this. The abstract does not mention h\*-polynomials or hypersimplices.
  - From the lab's notes and the report above, not opened by this account: L. Solus, thesis, University of Kentucky 2015, Corollaries 3.4.2 to 3.4.4 and 4.3.2.
- **What is known:**
  - **Conjecture 4.16 for all n and r, proved first by the public repository github.com/octopus-sios/math-killer** (an AI project), `results/solus-circulant-symmetric-polytope-unimodality/PROOF.md`: commits e43129d and b7d1386 of 28 November 2026, four weeks before this folder. It has the statements of Theorems A and B: the same sets of 2i elements with at most i in each window of r + 1, and log-concavity without internal zeros by rounded midpoints (it cites Halikias, Klartag and Slomka, arXiv:1911.04392, Theorem 1.2). Its proof of the formula is another one, a transfer count for beads on a circle where PROOF.md uses the source's triangulation. The repository says that the theorem is also proved in Lean (commit b213064, 12 December 2026). Read on 2026-12-26: PROOF.md of that folder and the statement of its last Lean theorem; the Lean files were not run here. The searches made before this folder's proof had not found it.
  - r = 1: h\*_i = C(n, 2i) for i ≠ 1 and h\*_1 = C(n, 2) − n (Katzman, quoted in the source), unimodal; for all hypersimplices arXiv:2612.39016.
  - n = 2r + 2: h\* = (1 + x)^(r+1) (source, Proposition 4.5). n = 2r + 3: the Lucas polynomial (source, Theorem 4.8). Both have only real roots.
  - r = 2 and n odd (source, Corollary 4.14). r = 3 and n odd: the source's Corollary 4.15 states it without the computation. **Its printed formulas for h\*_2 and h\*_3 are wrong:** for n = 9 they give 43 and 58, while the source's own Example 4.7 has 27 and 30 (and so has verify.py). The right ones are C(n, 4) − n(3n − 16) and C(n, 6) − n(n − 5)(n − 6)/2, checked for 7 <= n <= 40. The statement that these h\*-vectors are unimodal is true.
  - Gorenstein cases by general theorems: n = kr + k for the k-th hypersimplex, so n = 2r + 2 here.
- **Verdict:** Theorem A and Conjecture 4.16 were proved first in math-killer, so here they are a second proof, not a new result. For Conjecture 4.17 (Theorem C) no earlier proof was found, but the search is incomplete, and no claim of priority is made.

## Target screen

- **Why this target:** two named conjectures of 2014 on an explicit two-parameter family; unimodality of h\*-vectors is a central question in Ehrhart theory, and it fails for general polytopes with the integer decomposition property (Ferroni, arXiv:2609.10513, quoted in arXiv:2612.39016).
- **Best known and the gap:** r = 1, n <= 2r + 3, and r = 2, 3 for odd n. Everything else was open, although h\* was computed and log-concave for r = 2 (n <= 54), r = 3 (n <= 30) and r = 4 (n <= 20).
- **What would count:** full: all n and r. Partial: one more value of r for all n.
- **First attack:** roots do not help, since h\* has roots that are not real for (n, r) = (21, 2) and (19, 3). Observed: h\*_i = C(n, 2i) for i > r. So look for a family of 2i-subsets of Z_n that h\*_i counts, and compare the sizes for i − 1, i, i + 1.

## Plan

- PROOF.md: the proofs for all parameters.
- search.py computes the h\*-vectors from closed lattice paths. verify.py computes them from lattice points in mP and from the sets of Theorem A.
- check_lemmas.py tests each numbered statement from the definitions, and has to notice eleven wrong variants.
