# Choice number of K_{9,n}: the 7-choosability threshold t_2(7)

- **Field:** graph theory (list colouring)
- **Source:** J. Allagan, B. Bobga Jr., K. Pereyra, F. F. Ngwane, S. Gao, "Beyond the First Two
  Choice-Number Thresholds of Complete Bipartite Graphs", arXiv:2612.00371 (30 Nov 2026),
  Conjecture 8.1 at l = 7, and Table 5.
- **Added:** 2026-12-18

## Statement

A graph is k-choosable if for every assignment of k-element lists of colours to its vertices
there is a proper colouring with each vertex coloured from its list. For l >= 1, k >= 0 let
t_k(l) be the least n such that K_{l+k,n} is not l-choosable (arXiv:2612.00371, Sec. 1).

**Target:** determine t_2(7), the least n with K_{9,n} not 7-choosable. Equivalently,
ch(K_{9,n}) >= 8 if and only if n >= t_2(7). Conjecture 8.1 of arXiv:2612.00371 (canonical
optimality) says t_2(l) = U_2(l) = N(l,2) + l(l-2)^(l-2) for every l >= 6; at l = 7 this is
t_2(7) = 341796 + 21875 = 363671.

## Literature check

- **Searches:**
  - 2026-12-18, alphaXiv discover_papers, keywords "choice number", "complete bipartite",
    "K_{9,n}", "canonical optimality" (question: has anyone determined t_2(7) or proved
    Conjecture 8.1 of arXiv:2612.00371 at l = 6 or 7?): only arXiv:2612.00371 itself.
  - 2026-12-18, web search `"choice number" "K_{9,n}" OR "t_2(7)" choosability complete
    bipartite 363671`: arXiv:2612.00371 and older papers on other parameters (math/0409134,
    1403.3370, 2005.12915, 0802.2157); nothing on t_2(7).
  - The sibling problem choice_threshold_k8n (searches of 2026-12-17, including the paper's code
    archive github.com/aallagan/choice-number-thresholds) found no value for K_{8,n} or K_{9,n};
    the archive's l = 7 run is the restricted graph-core search of Remark 4.6 (minimum 383131).
  - Not searched: zbMATH, MathSciNet, Google Scholar. The paper is under three weeks old.
- **Sources:**
  - arXiv:2612.00371v1, opened 2026-12-18 (alphaXiv full text): Lemma 2.1 (covering criterion),
    Theorem 2.2 (cov >= l^l W), Theorem 3.2 (cov of the canonical family B_2 is U_2(l)),
    Theorem 7.3 (for every l >= 3 an extremal family has one non-trivial component, of deficit
    2; Table 3 row l = 7 gives the finite comparisons), Lemma 7.4 and Theorem 7.6 (types C, T, S
    for every l >= 3; in type S with l >= 5, cov = l^l W of the component by Theorem 4.2),
    eq. (18) (type C weight), eq. (25) (type T weight), Theorem 7.13 (the same three-type
    computation at l = 5), Remark 4.6, Conjecture 8.1, Table 5 (t_2(7) <= 363671).
  - Lab problem choice_threshold_k8n (PR #72): the same computation at l = 6, t_2(6) = 21038
    (status partial, review pending).
- **What is known:** t_2(7) <= 363671 (canonical family, arXiv:2612.00371 Thm 3.2 and Table 5);
  t_2(7) > 7^7 / 4 (ineq. (11)); the paper's restricted l = 7 graph-core search gives 383131.
- **Verdict:** open before this problem (Conjecture 8.1 at l = 7). This problem adds the
  matching lower bound t_2(7) >= 363671, so t_2(7) = 363671, using the paper's structure
  theorems as published and cited.

### Literature recheck 2026-12-19

T. Correia, Zenodo doi:10.5281/zenodo.25259903 (v1.0, 15 Dec 2026; v2.0
doi:10.5281/zenodo.25260769), proves Conjecture 8.1 of arXiv:2612.00371 for every l >= 6 and
gives t_2(7) = 363671. It predates this problem (added 2026-12-18), so the value here is an
independent reproduction, not new. Unrefereed; its PDF was not read here.

### Literature check 2026-12-20 (extremal families)

- alphaXiv discover_papers, keywords "choice number", "complete bipartite", "extremal list
  assignments", "canonical optimality" (question: has anyone classified the families attaining
  t_2(l) at l = 6 or 7, Problem 8.4 of arXiv:2612.00371?): only arXiv:2612.00371 and unrelated
  list-colouring papers.
- Web search `Correia "third choice-number threshold" extremal families classification t_2(7)
  363671`: arXiv:2612.00371 and unrelated papers.
- Zenodo record 10.5281/zenodo.25260769 (Correia v2.0), record page read 2026-12-20: its abstract
  says it "includes a classification of left families that addresses the corresponding part of
  Problem 8.4". The PDF was not read (a second fetch was rate-limited), so whether it already
  lists the three extremal families at l = 7 is not known here. The count in RESULT.md is at
  least an independent check and may be a reproduction.

### Literature recheck 2026-12-22 (review by account D)

Correia's paper was read in its public LaTeX source (github.com/Toolbloxindex/solved-problems,
`research/abpng-list-dp-bipartite-coloring/paper.tex`, commit 5d2cfbc of 2026-12-16; the Zenodo
page of v2.0, doi:10.5281/zenodo.25260769, shows 16 Dec 2026, and its PDF download was refused
from the reviewer's network). Theorem A: t_2(n) = n^n - 2(n-1)^n + (n-2)^n + n(n-2)^(n-2) for
every n >= 6. Theorem B: for n >= 6 exactly three left families attain it, up to isomorphism: n
disjoint blocks with two disjoint transversals, and the same with the representative of one
block replaced by a fresh colour in one or in both transversals. These are the three families
found here, so the classification is a reproduction as well. Correia's proof was not checked.

## Target screen

- **Why this target:** the next case of a fresh, named conjecture, and the next threshold of
  ch(K_{9,n}); the l = 6 case went through with the same three-type computation.
- **Best known and the gap:** 7^7/4 < t_2(7) <= 363671.
- **What would count:** t_2(7) = 363671 (the lower bound), or a family with cov < 363671
  (a counterexample to Conjecture 8.1). Partial: any type of Thm 7.6 settled at l = 7.
- **First attack:** the l = 6 pipeline at l = 7: weight-bound sweeps over types C, T, S and
  integer dual certificates for the type C configurations the weight bound does not exclude,
  with the certificate LP reduced by the colour-class symmetry of each family.

## Plan

search.py enumerates the three types, applies cov >= 7^7 W, and solves a symmetry-reduced
covering LP for the type C survivors to get integer weights per colour-class signature
(certificates.json.gz); it also builds the canonical family and an explicit completion of
363671 lists (result.json). verify.py re-checks with its own code: every minimal hitting set
of the canonical family against the 363671 large-side lists, the three sweeps, and every
certificate's loads on all 7-sets and its bound. No Lean.
