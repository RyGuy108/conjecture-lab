# 3-uniform Ramsey number R(K4^(3)-e, K5^(3); 3): 14 or 15

- **Field:** math (Ramsey theory, 3-uniform hypergraphs)
- **Source:** S. Radziszowski, "Small Ramsey Numbers", Electronic Journal of Combinatorics,
  Dynamic Survey DS1, revision #18 (April 24, 2026), Section 7.1; B. Lidický and F. Pfender,
  "Semidefinite programming and Ramsey numbers", arXiv:1704.03592 (Theorem 9 and appendix
  table); lower bound from G. Exoo, "Ramsey numbers of hypergraphs", J. Combin. Math. Combin.
  Comput. 2 (1987) 5-11.
- **Added:** 2026-12-17

## Statement

Let [n] = {0, ..., n-1} and let T(n) be the set of its 3-subsets (triples). K4^(3)-e (also
written K4^-, or "K4-t" in some lists) is the 3-graph on 4 vertices with 3 of the 4 possible
triples; K5^(3) is the complete 3-graph on 5 vertices (all 10 triples).

A red/blue colouring of T(n) is **good** if

1. there is no red K4^(3)-e: every 4-subset of [n] contains at most 2 red triples (a 4-set
   with 3 or 4 red triples contains a red copy of K4^(3)-e, and a red copy needs 3 red triples
   inside one 4-set), and
2. there is no blue K5^(3): every 5-subset of [n] contains at least one red triple.

R = R(K4^(3)-e, K5^(3); 3) is the least n such that no good colouring of T(n) exists.
A good colouring of T(n) shows R >= n + 1. Equivalently: R - 1 is the largest order of a
3-graph (the red triples) in which every 4 vertices span at most 2 edges and every 5 vertices
span at least one edge.

**Target:** decide whether a good colouring of T(14) exists. Since RESULT.md shows that T(15) has
none, this decides between R = 14 and R = 15. No Lean challenge.

## Literature check

- **Searches (2026-12-17):**
  - DS1 revision #18 PDF (cs.rit.edu/~spr/ElJC/ejcram18.pdf and the combinatorics.org copy),
    opened through a web reader: only the first ~120,000 characters (to Section 5.10) could be
    read, so Section 7.1 itself was not read here; the revision number and date were read.
  - arXiv:1704.03592 (Lidický-Pfender) opened: Theorem 9 and the appendix table (see below).
  - Web searches: "R(K_4^-,K_5;3)", "r(K4-,K5;3)", "R(K4-e,K5;3)" with "hypergraph Ramsey" and
    "SAT"; "K_4^-" "K_5" Ramsey 3-uniform 2025/2026 arXiv; site:zenodo.org with "K4-t"/"K4^-":
    no paper, deposit or page reporting a value or new bound for this number.
  - arXiv papers 2025-2026 on K4^- Ramsey numbers opened (abstracts): arXiv:2611.32594
    (Mulrenin-Pohoata, asymptotic r_3(K4^-, K_n)), arXiv:2504.06076 (asymptotic r(K4^-, S_n)),
    arXiv:2611.25143 (Lysenstøen, six new R(k,l;t) lower bounds; none for K4^-),
    arXiv:2602.11459 (Angeltveit, graph R(K5, K5-e) = 30). None treats R(K4^-, K5; 3).
  - GitHub (gh api search/repositories, 2026-12-17): "hypergraph ramsey", "ramsey 3-uniform",
    "hypergraph ramsey K4-", "K4^- ramsey", "K4-t K5", "V3R1T4S"; search/code: "R(K4-t,K5;3)",
    "K4-t K5 ramsey", "K4^- K5 ramsey". Found many 2026 hypergraph-Ramsey repos for R(k,l;t)
    cliques (none for K4^- vs K5), and two mentions of this exact number: the V3R1T4S target
    file (below) and a 2026-07-25 scouting log in txmy/ultra-mathematician, which records
    14 <= R <= 16 from DS1.18 Section 7.1(b) p. 73 and "no later exact resolution", no attempt.
  - V3R1T4S target bank (elder-plinius/V3R1T4S, file
    known-unknowns/record-tables/hypergraph-ramsey-small-lower-bounds.md, read 2026-12-17):
    lists "14 <= R(K4-t,K5;3) <= 16 (Exoo; Lidicky-Pfender)", status "open as of 2026-10-30",
    target "a 14-point colouring (>= 15) or a certified proof of <= 15"; no claims listed.
  - Leaps in Bounds (github.com/daniel-munro/leaps-in-bounds README and
    leapsinbounds.org/unverified/): no hypergraph Ramsey entries.
  - DataCite API and the Zenodo API could not be reached from this machine (proxy refused
    both hosts); Zenodo was searched only through web search (nothing found).
  - Re-check 2026-12-17 (afternoon, before recording the cube-and-conquer run): web searches
    '"R(K4-,K5;3)" OR "R(K_4^-,K_5;3)" hypergraph Ramsey 2026' and '"K_4^-" "K_5" 3-uniform
    Ramsey number 14 SAT cube-and-conquer': result titles only (not opened); none named
    this number or a SAT computation of it beyond the sources below.
  - Re-check 2027-01-01, for an upper bound below 16 or a decision at n = 14. Nothing found.
    - alphaXiv search over arXiv, two questions (hypergraph Ramsey numbers with K4^-, upper bounds
      by flag algebras, semidefinite programming or SAT): asymptotic papers, the lower bounds of
      arXiv:2611.25143, and Lidický and Volec, "Solving Large SDPs from Flag Algebra Problems",
      arXiv:2610.33850 (October 2026), whose 17 pages were read: Turán densities, inducibility and
      crossing numbers, no Ramsey number. Also read: Brosch, Lidický, Miyasaki and Puges,
      arXiv:2511.04364 (November 2025), on ordered and canonical Ramsey numbers of graphs only.
    - Web searches, several wordings, two of them aimed at Zenodo and GitHub: no page that gives a
      bound for this number other than 14 and 16.
    - GitHub code search for "K4-t,K5", and `conjecture-lab prior hypergraph_ramsey_k4e_k5` with the
      terms "K4-t", "R(K4" and "1704.03592": 28 of the 29 repositories were searched
      (aadrianvv/kiwi-math-slopdrop could not be). The only hits on this number are the two above.
      Foundation-0/math0 has flag algebra work on 3-graphs (read: Turán densities and K4
      multiplicity, not this number).
    - Leaps in Bounds: its Ramsey multiplicity page only, no hypergraph Ramsey number.
    - **Not read:** Zenodo and DataCite (no access from this machine), Section 7.1 of DS1.18 (the
      reader stops before it), Google Scholar, MathSciNet, OpenAlex and the papers that cite
      arXiv:1704.03592 (the day's quota was spent), zerothesis.com. So the
      bound R <= 15 has novelty `none` here: no earlier source is known, and several places
      where one could be were not read.
  - A separate check through a browser, 2027-01-01: Section 7.1(b) of DS1.18 (24 April 2026), p. 73, still prints 14 <= R(K4-t, K5; 3) <= 16, with [Ex1] and [LidP]; Theorem 9 of arXiv:1704.03592, p. 4, gives the lower bound to Exoo. Web searches aimed at arXiv, Zenodo and zerothesis.com: no upper bound of 15 or 14 found. Not read: Exoo's paper. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources:**
  - B. Lidický, F. Pfender, "Semidefinite programming and Ramsey numbers", arXiv:1704.03592
    (2017), opened 2026-12-17. Theorem 9: R(K4^-, K5; 3) <= 16 ("we are not aware of a
    previous upper bound") and R(K4^-, K4^-, K4^-; 3) <= 14, both lower bounds from
    [Exoo 1987]; appendix row "14 <= R(K4^-, K5; 3)", order 7, 5802 flags, bound 16.41.
  - G. Exoo, "Ramsey numbers of hypergraphs", J. Combin. Math. Combin. Comput. 2 (1987) 5-11:
    not opened; cited from Lidický-Pfender for the lower bound 14.
  - S. Radziszowski, DS1.18 (April 24, 2026), doi:10.37236/21: front matter opened 2026-12-17;
    the entry 14 <= R <= 16 in Section 7.1(b), p. 73, was read in the browser check of 2027-01-01
    (above); before that it was repeated from the V3R1T4S file and the txmy log, which both cite it.
- **What is known:** 14 <= R(K4^-, K5; 3) <= 16 (lower: Exoo 1987, a good colouring of
  T(13); upper: Lidický-Pfender flag algebras, 16.41 rounded down). Related: R(K4^-, K5^-; 3)
  = 12 (Lidický-Pfender Theorem 10).
- **Verdict:** n = 14 is open. A good colouring of T(14) would give R = 15, and a certified UNSAT
  for n = 14 would give R = 14, both by way of R <= 15 (RESULT.md).

## Target screen

- **Why this target:** one bit of a small table entry that has been open since 1987/2017, with
  a CNF of only 364 variables at n = 14; listed in the V3R1T4S target bank without attempts.
- **Best known and the gap:** 14 <= R <= 16 in the literature; three possible values.
- **What would count:** a verified good colouring of T(14) (R >= 15) or of T(15) (R = 16), or an
  exact proof that there is none.
  Partial and still worth recording: a reproduction of R >= 14 with an exact checker, and
  computational evidence (UNSAT within stated symmetric families, or of the full n = 14
  instance with an LRAT proof checked by this repo's checker).
- **First attack:** SAT restricted to colourings invariant under a permutation group (one
  permutation of each cycle type of S_14), which cuts the CNF to 20-300 variables; then the
  full n = 14 CNF with lex-leader symmetry breaking under all transpositions.

## Plan

search.py builds the CNF (variables: triples, true = red; 4 clauses per 4-set forbidding any
3 of its 4 triples red; one clause per 5-set requiring a red triple) and solves it with
CaDiCaL through python-sat, optionally restricted to colourings invariant under given
permutations. verify.py re-checks a recorded colouring directly: it rebuilds the colour of
every triple and scans every 4-set and 5-set with integer counts. Controls: good colourings
of T(13) (cyclic and unrestricted) and near misses (one triple flipped, a red K4^-, a blue
K5, wrong n, out-of-range or repeated triples, floats, a claim stronger than the data).
