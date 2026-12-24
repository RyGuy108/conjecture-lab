# Multicolour Ramsey number R(C4, C4, K4, K4), lower bound

- **Field:** math (graph Ramsey theory)
- **Source:** S. P. Radziszowski, "Small Ramsey Numbers", Electronic Journal of Combinatorics
  Dynamic Survey DS1, revision #18 (24 April 2026), which lists 87 <= R(C4, C4, K4, K4) <= 177.
- **Added:** 2026-12-18

## Statement

R(C4, C4, K4, K4) is the least n such that every colouring of the edges of the complete graph
K_n with four colours 0, 1, 2, 3 contains a 4-cycle (as a subgraph, not necessarily induced)
all of whose edges have colour 0, or one all of whose edges have colour 1, or a K4 all of whose
edges have colour 2, or one in colour 3.

Target question: improve the lower bound 87. A colouring of K_N with no 4-cycle in colours 0
and 1 and no K4 in colours 2 and 3 proves R(C4, C4, K4, K4) >= N + 1. verify.py re-checks such
a colouring exactly and prints the implied bound.

## Literature check

- **Searches (2026-12-17 and 2026-12-18):**
  - Radziszowski's survey, revision #18 (full text read 2026-12-17): section on cycles versus
    complete graphs gives 52 <= R(C4, K4, K4) <= 66 and 87 <= R(C4, C4, K4, K4) <= 177, both
    lower bounds from [XSR1], upper bounds from [BoRa].
  - Web search (2026-12-18, "Ramsey number R(C4,C4,K4,K4) lower bound"): only the two sources
    below, Dybizbanski-Dzido (EJC 2011), the R(C4, book) paper arXiv:2506.10477 and
    Wesley arXiv:2509.03784; none gives a new bound for this number.
  - Leaps in Bounds (repository at its 2026-12-17 commit): classical R(s,t), R_k(3), book
    Ramsey and Zarankiewicz numbers only; no mixed C4/K4 entries.
  - zerothesis.com and ramseygraphs.org (2026-12-18): classical numbers only.
  - Wesley, arXiv:2509.03784 (2025): SAT bounds for several C4 multicolour numbers; does not
    mention R(C4, K4, K4) or R(C4, C4, K4, K4).
  - Zenodo / DataCite web search: nothing on this number.
  - Not done: a Google Scholar "cited by" pass over [XSR1].
- **Sources:**
  - [XSR1] X. Xu, Z. Shao, S. P. Radziszowski, "Bounds on some Ramsey numbers involving
    quadrilateral", Ars Combinatoria 90 (2009); RIT repository record read 2026-12-18. The 87
    comes from a Paley(17) x C5 blow-up on 85 vertices plus one added vertex (as described by
    the survey and the paper's abstract page).
  - [BoRa] L. Boza, S. P. Radziszowski, "Some upper bounds on Ramsey numbers involving C4",
    arXiv:2311.13582 (DMGT 45(3), 2025): upper bound 177. Abstract read 2026-12-18.
- **What is known:** 88 <= R(C4, C4, K4, K4) <= 173 (Boza, Zenodo preprint, Nov 2026; recheck below); the
  survey (rev. 18, April 2026) has 87 <= R <= 177. The survey
  and Xu et al.'s 2018 book both point out that the gap is wide.
- **Verdict:** open. This problem gives R >= 97; no earlier source for any bound above 88 was found
  (searches to 2026-12-24, below).

### Literature recheck 2026-12-19

L. Boza, "Multicolor Ramsey Numbers Involving C4: Improved Bounds and an Equality", Zenodo
doi:10.5281/zenodo.23961944 (v1.0, 4 Nov 2026; certificates doi:10.5281/zenodo.23959832), gives
an explicit 4-colouring of K87 built from Paley(17), so R(C4,C4,K4,K4) >= 88, and a new upper
bound 173. Our K89 colouring (>= 90) is two above it. Missed in the first checks
because it is on Zenodo only and postdates survey revision 18.

### Searches of 2026-12-24

Two agents searched blind, from the statement alone, and a third read with a browser the sites that
refuse plain fetches. novelty.toml has the queries source by source. In short:

- Read in the original: DS1 rev. 18, section 6.3.3(a) (87..177); Xu, Shao, Radziszowski 2009 in full (Theorem 2
  adds one vertex to the 85-vertex product: 87); Boza 2026 in full (Section 6: 16 recoloured edges and two
  added vertices: 88; Corollary 5.3: <= 173); Boza, Radziszowski arXiv:2311.13582; Wesley arXiv:2509.03784
  (R(K3,K4,C4,C4) >= 49, nothing on this number); Xu, Xie, Exoo, Radziszowski, EJC 11 (2004) R35 (Theorem 6
  adds one vertex to each of several blocks, for cliques only: the closest ancestor of the construction used here).
- Product theorems with the best known pieces give at most 86 (constructions in novelty.toml).
- **Bounds up to 92 are routine.** One of the blind agents left the edges between the first 2 or 3 vertices of the
  blocks free, as Boza does, and CaDiCaL found valid colourings on 88, 89, 90 and 91 vertices in 1 s to 79 s;
  92 vertices was open after 540 s.
- Could not be read: Google Scholar and zbMATH (human checks), OEIS search (blocked), the 2002 manuscript [XuX2] that
  DS1 6.2(s) cites, the book of Xu, Liang and Luo (2018). MathSciNet was not tried.

## Target screen

- **Why this target:** a listed cell of the standard survey with a wide gap whose lower bound
  is a 2009 product construction plus one vertex; nobody appears to have run a modern local
  search on it.
- **Best known and the gap:** 87 <= R <= 177.
- **What would count:** any explicit colouring of K_N, N >= 87 (R >= 88 and up), exactly
  checked; a structural description of the colouring would make it a cleaner result.
- **First attack:** simulated annealing on all edge colours, started from the 85-vertex
  blow-up and grown one vertex at a time.

## Plan

search.py drives gsa.c (simulated annealing on the number of forbidden copies through each
edge, bit masks for neighbourhoods). verify.py re-checks a recorded colouring by a different
method: pairwise common neighbourhoods for C4, edges inside common neighbourhoods for K4.
