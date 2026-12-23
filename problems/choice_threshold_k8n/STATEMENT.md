# Choice number of K_{8,n}: the 6-choosability threshold t_2(6)

- **Field:** graph theory (list colouring)
- **Source:** J. Allagan, B. Bobga Jr., K. Pereyra, F. F. Ngwane, S. Gao, "Beyond the First Two
  Choice-Number Thresholds of Complete Bipartite Graphs", arXiv:2612.00371 (30 Nov 2026),
  Conjecture 8.1 at l = 6, and Table 5.
- **Added:** 2026-12-17

## Statement

A graph is k-choosable if for every assignment of k-element lists of colours to its vertices
there is a proper colouring with each vertex coloured from its list. For l >= 1, k >= 0 let
t_k(l) be the least n such that K_{l+k,n} is not l-choosable (arXiv:2612.00371, Sec. 1).

**Target:** determine t_2(6), the least n with K_{8,n} not 6-choosable. Equivalently,
ch(K_{8,n}) >= 7 if and only if n >= t_2(6). Conjecture 8.1 of arXiv:2612.00371 (canonical
optimality) says t_2(l) = U_2(l) = N(l,2) + l(l-2)^(l-2) for every l >= 6; at l = 6 this is
t_2(6) = 19502 + 1536 = 21038.

## Literature check

- **Searches:**
  - 2026-12-17, alphaXiv discover_papers "choice number, complete bipartite, K_{8,n}" and
    "choosability, K_{8,n}, choice number thresholds, list coloring complete bipartite"
    (question: has anyone determined t_2(6) or proved t_2(l) = U_2(l)?): found
    arXiv:2612.00371 (above), arXiv:2611.28340, arXiv:2602.00442, arXiv:2612.26483 and others on
    other parameters; nothing on t_2(6).
  - 2026-12-17, alphaXiv read of the paper's code archive github.com/aallagan/choice-number-thresholds
    (Zenodo doi:10.5281/zenodo.24640259): README, file list and logs. Its l = 6 runs are the
    restricted core searches of Remark 4.6 ("best cov 21972 (1122945 admissible core vectors)",
    "best cov 21840 over 1872751 admissible cores") and the finite comparisons of Table 3; no
    type C or type T sweep at l = 6 and no claim that t_2(6) is known.
  - Earlier searches for the sibling problem choice_threshold_k7n (2026-12-17, WebSearch and the
    survey arXiv:2606.31702) found no value for K_{8,n} either.
  - Not searched: zbMATH, MathSciNet, Google Scholar. The paper is two and a half weeks old.
- **Sources:**
  - arXiv:2612.00371v1, opened 2026-12-17 (alphaXiv full text): Lemma 2.1 (covering criterion),
    Theorem 2.2 (cov >= l^l W), Theorem 3.2 (cov of the canonical family B_2 is U_2(l)),
    Theorem 7.3 (an extremal family has one non-trivial component, of deficit 2; Table 3 gives the
    l = 6 comparisons), Theorem 7.6 and Lemma 7.4 (types C, T, S; in type S with l >= 5,
    cov = l^l W of the component by Theorem 4.2), eq. (18) (type C weight), eq. (25) (type T
    weight), Theorem 7.13 (the same three-type computation at l = 5, giving t_2(5) = 1451),
    Conjecture 8.1, Table 5 (t_2(6) <= 21038).
  - N. K. Vasudevan, K. Somasundaram, N. Narayanan, "List-Coloring and Chromatic-Choosability -
    A Dynamic Survey", arXiv:2606.31702, opened 2026-12-17 for the sibling problem: K_{8,q} open.
- **What is known:** t_2(6) <= 21038 (canonical family, arXiv:2612.00371 Thm 3.2 and Table 5);
  t_2(6) > 6^6 / 4 (ineq. (11)); the paper's restricted l = 6 searches all give more than 21038.
- **Verdict:** open before this problem (stated as Conjecture 8.1 at l = 6). This problem adds
  the matching lower bound t_2(6) >= 21038, so t_2(6) = 21038, using the paper's structure
  theorems as published and cited.

### Literature recheck 2026-12-19

T. Correia, "The third choice-number threshold and DP-coloring of complete bipartite graphs",
Zenodo doi:10.5281/zenodo.25259903 (v1.0, 15 Dec 2026; v2.0 doi:10.5281/zenodo.25260769),
proves Conjecture 8.1 of arXiv:2612.00371 for every l >= 6, gives t_2(6) = 21038 and t_2(7) =
363671, and classifies three extremal families at l = 6. It predates this problem (added
2026-12-17), so the value here is an independent reproduction, not new. The record is
unrefereed and AI-assisted; its PDF was not read here (Zenodo records, the author's page and
GitHub README were). arXiv:2612.00371 still has only v1.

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

- **Why this target:** the first open case of a fresh, named conjecture, and the next threshold
  of ch(K_{8,n}); the paper's own l = 5 proof (Thm 7.13) is a finite three-type computation that
  scales to l = 6.
- **Best known and the gap:** 6^6/4 < t_2(6) <= 21038.
- **What would count:** t_2(6) = 21038 (the lower bound), or a family with cov < 21038
  (a counterexample to Conjecture 8.1). Partial: any type of Thm 7.6 settled at l = 6.
- **First attack:** redo Theorem 7.13 at l = 6: weight-bound sweeps over types C, T, S and
  integer dual certificates for the type C configurations the weight bound does not exclude.

## Plan

search.py enumerates the three types, applies cov >= 6^6 W, and solves the covering LP for the
type C survivors to get integer dual weights (certificates.json.gz); it also builds the
canonical family and an optimal completion of 21038 lists (result.json). verify.py re-checks
with its own code: all 6^8 colourings of the small side against the 21038 large-side lists, the
three sweeps (with the weight identities checked against direct minimal-hitting-set counts on a
sample), and every certificate's capacity and bound. No Lean.
