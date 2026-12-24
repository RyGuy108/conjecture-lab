# Choice number of K_{7,n}: the 4-choosability threshold t_3(4)

- **Field:** graph theory (list colouring)
- **Source:** J. Allagan, B. Bobga Jr., K. Pereyra, F. F. Ngwane, S. Gao, "Beyond the First Two
  Choice-Number Thresholds of Complete Bipartite Graphs", arXiv:2612.00371 (30 Nov 2026),
  Figure 1(b) and Section 8.
- **Added:** 2026-12-17

## Statement

A graph is k-choosable if for every assignment of k-element lists of colours to its vertices
there is a proper colouring with each vertex coloured from its list. For l >= 1, k >= 0 let
t_k(l) be the least n such that K_{l+k,n} is not l-choosable (arXiv:2612.00371, Sec. 1).

**Target:** determine t_3(4), the least n with K_{7,n} not 4-choosable. Equivalently,
ch(K_{7,n}) >= 5 if and only if n >= t_3(4). It is the one threshold of ch(K_{7,n}) that is
not known: t_5(2) = 2, t_4(3) = 7, t_2(5) = 1451, t_1(6) = 31031, t_0(7) = 823543.

## Literature check

- **Searches:**
  - 2026-12-17, alphaXiv discover_papers "choice number, complete bipartite, K_{5,q},
    4-choosable": found arXiv:2612.00371 (above), arXiv:2611.28340, arXiv:2610.16258 (not on
    this threshold).
  - 2026-12-17, WebSearch `"K_{7,n}" OR "K7,n" 4-choosable threshold choice number complete
    bipartite t_3(4)`: arXiv:2612.00371, arXiv:2606.31702 (survey), arXiv:1407.3817 and
    others on multipartite graphs; nothing giving t_3(4).
  - 2026-12-17, WebSearch `Allagan Bobga "Sharp choice number thresholds for complete
    bipartite graphs" Axioms 2026`: an index page for that paper (Axioms 15 (2026) 252,
    doi:10.3390/axioms15040252), read through a fetch tool's summary only; the summary gives
    no value for K_{7,n} and 4-lists. The paper itself was not opened.
  - Not searched: zbMATH, MathSciNet, Google Scholar, DataCite, GitHub. The GitHub archive
    of arXiv:2612.00371 (aallagan/choice-number-thresholds, Zenodo
    doi:10.5281/zenodo.24640259) was not opened.
- **Sources:**
  - arXiv:2612.00371v1, opened 2026-12-17 (alphaXiv full text). Theorem 5.2: t_2(3) = 13,
    t_2(4) = 122, t_3(3) = 11; Theorem 7.13: t_2(5) = 1451; inequality (11):
    t_k(l) >= floor(l^l / 2^k) + 1; Lemma 2.1 (covering criterion). Figure 1(b) caption:
    "for n < 1451 only ch(K_{7,n}) <= 5 is asserted".
  - N. K. Vasudevan, K. Somasundaram, N. Narayanan, "List-Coloring and Chromatic-Choosability -
    A Dynamic Survey", arXiv:2606.31702 (Jun 2026), opened 2026-12-17, Section 6 and Table 1:
    lists K_{7,q} as open for 8 <= q <= 31031 (written before arXiv:2612.00371).
- **What is known:** ch(K_{7,n}) <= 5 for n < 1451 and ch(K_{7,n}) >= 4 for n >= 7.
  Lower bound t_3(4) >= ceil(256 / (8 (1 - 3/28))) = ceil(35.84) = 36 (the refined bound
  t_k(l) >= ceil(l^l / (2^k (1 - k/(l(l+k))))) at the end of the proof of Theorem 6.2 of
  arXiv:2612.00371; its ineq. (11) alone gives only floor(256/8) + 1 = 33, which this record
  quoted until the review of 2026-12-22). Upper bound
  t_3(4) <= t_2(4) = 122, since K_{7,n} contains K_{6,n}. The paper's canonical block family
  B_3 (4 disjoint blocks and 3 disjoint transversal centres) is not evaluated there for
  (k, l) = (3, 4); computed here it needs 104 lists.
- **Verdict:** open. This problem adds the upper bound t_3(4) <= 91 (no earlier source
  found: searches of 2026-12-17 and 2026-12-22).

## Target screen

- **Why this target:** the last missing step of ch(K_{7,n}), a finite covering problem on 7
  lists of size 4, small enough for exact computation on one machine.
- **Best known and the gap:** 36 <= t_3(4) <= 122 before this work.
- **What would count:** the exact value (needs a lower-bound proof, for example the
  incidence enumeration of arXiv:2612.00371 Sec. 5 at m = 7); partial: any better upper or
  lower bound, stated as a bound.
- **First attack:** local search over 7-list families plus exhaustive search over graph cores
  (multigraphs on the lists with private colours) with an exact set-cover integer program
  for the large side.

## Plan

search.py builds the 7 small-side lists, lists their inclusion-minimal hitting sets
(4^7 selections) and solves the set-cover program for the large side with HiGHS. verify.py
re-checks only the definition: every one of the 4^7 small-side colourings uses all colours of
some large-side list. The lower bound needs a different method (not started).
