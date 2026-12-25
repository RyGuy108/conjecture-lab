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
- **Verdict:** settled here: t_3(4) = 91 (2026-12-24), reviewed for correctness by account D on 2026-12-24 (RESULT.md). The upper bound is an
  evaluation of a published method. No earlier source for the value or for a lower bound above 36 was found.

### Searches of 2026-12-24

Two helpers searched blind, from the statement alone, and a third read with a browser what refuses plain
fetches. novelty.toml has the queries source by source. In short:

- arXiv:2612.00371 (v1 is still the only version; full text read). What it already contains:
  - the reduction to coverings of minimal hitting sets (Lemma 2.1) and weight bounds for them (Theorem 2.2);
  - **the upper bound 91 in one step**: Theorem 4.2 (isolated lists) with Lemma 4.3 (edge covers), applied to
    K_{3,3} with a doubled perfect matching and one isolated list, gives 4 * 16 + 27 = 91. The paper evaluates the
    recipe only for k = 2, and its public program graph_core_search.py is fixed to k = 2;
  - the method of the lower bound (Section 5: enumerate the incidence patterns, reduce by symmetry, certify by weights),
    carried out there for (k, l) = (2,3), (2,4) and (3,3) only. Problem 8.4 asks for more such classifications.
  It prints neither 36 nor 122 for t_3(4); both follow from it. For n < 1451 it asserts only ch(K_{7,n}) <= 5.
- Its code archive (github.com/aallagan/choice-number-thresholds, README and search programs read) has no run for (3,4).
  The same author's newer repositories (joins-and-hitting-sets and others) treat other graphs.
- Hsu, Zenodo 25119666: his Theorem 3 gives 192 here. Correia, Zenodo 25260769, Calin 25126731, Allagan, Lee, Calin, Gao 25587288:
  k = 2 only. Castro Puertas, hexagonmath 2612.06139 (n(4) = 40, unreviewed): gives only t_3(4) >= 33.
- He, Zenodo 25181389 ("A sharp gap for weighted minimal vertex covers"): **not read**; Zenodo removed the record as spam on 18 Dec 2026.
- Not read: Google Scholar and zbMATH (human checks), OEIS search and erdosproblems.com/629 (blocked), Hoffman and Johnson
  1993 and 1998 (print). MathSciNet was not tried.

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
