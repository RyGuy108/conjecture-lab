# Small Turán numbers of complete 4-graphs: T(16,7,4) (Sidorenko 2021 table)

- **Field:** math
- **Source:** A. Sidorenko, "On Turán numbers of the complete 4-graphs", arXiv:2009.12955 (v2, Feb 2021; Discrete Math. 344 (2021) 112544), Section 6 table
- **Added:** 2026-12-17

## Statement

For integers 1 <= r <= k <= n, the Turán number T(n,k,r) is the least number of r-subsets
(blocks) of an n-set V such that every k-subset of V contains at least one block.
Equivalently (Sidorenko's definition), the least number of edges of an n-vertex r-graph H
with independence number alpha(H) < k. Taking complements, T(n,k,r) is the covering number
C(n, n-r, n-k): the least number of (n-r)-subsets covering every (n-k)-subset.

The target is T(16,7,4), for which Sidorenko's table gives 99 <= T(16,7,4) <= 108. An upper
bound T(n,k,r) <= b is proved by an explicit family of b blocks.

## Literature check

- **Searches (2026-12-17):**
  - WebSearch "Turán numbers T(n,7,4) upper bound 4-graphs table "T(16,7,4)"" (extended):
    Sidorenko's paper (arXiv, ScienceDirect, ACM DL, Pith Review), arXiv:2602.07484
    (triangular pyramid, graphs), arXiv:2606.24877 (posets). Nothing newer on T(16,7,4).
  - WebSearch "Sidorenko "On Turán numbers of the complete 4-graphs" cited by new upper
    bounds Turán systems 2024 2025 2026": arXiv:2501.15457 and its journal version
    (Liu, Pikhurko, "A note on the minimum size of Turán systems", Electron. J. Combin. 33(1)
    (2026) P1.4; opened: asymptotics only, no small values), arXiv:2205.02006 (abstract:
    densities only), arXiv:2608.23967 ((r+1,r)-systems), arXiv:2606.22828 (tight cycles).
  - WebSearch "Markström Turán numbers small hypergraphs computational tables T(n,k,4)": only
    Sidorenko's paper and unrelated pages.
  - WebSearch "La Jolla Covering Repository tables C(v,k,t) range of t covered": the LJCR
    page and its Zenodo datasets (records 10779737 and 19735294, v1.2 of 2026-04-24) cover
    t <= 8 only, so C(16,12,9) = T(16,7,4) is outside them. arXiv:2610.31696 (exact covering
    numbers) has no v = 16 entry.
  - Wikipedia "Turán number" (fetched copy of 2026-12-07): table of T(n,7,4) with 99-108 at
    n = 16.
  - OEIS: oeis.org is blocked from this machine; a web search restricted to oeis.org found no
    sequence for T(n,7,4).
  - GitHub REST code and repository search, queries "turan system 16 7 4", "turan number
    T(16,7,4)", "covering design 16 12 9", "turan 4-graph small numbers": nothing relevant
    (only unrelated repositories and other projects' notes on different Turán problems).
  - 2026-12-18 (for n >= 17): WebSearch "Turán number T(17,7,4) OR "T(n,7,4)" table 4-uniform
    upper bound n=17 18 19 20" (extended): Wikipedia, Sidorenko's paper, unrelated papers.
    Wikipedia "Turán number" (stored copy of 2026-12-07): its T(n,7,4) table stops at n = 16.
    alphaXiv search "Turán number, T(n,7,4), Turán system, covering design": Liu-Pikhurko
    (arXiv:2501.15457), arXiv:2608.23967 ((r+1,r)-systems), nothing with small T(n,7,4).
    Markström's covering-design archive (abel.math.umu.se/~klasm/Data/hypergraphs/coveringdesign.html,
    stored copy): lists (n,k,t) covering designs on at most 20 points, none of the (n, n-4, n-7)
    shape; it points to a separate Turán hypergraph page that was not found or opened.
    C(n, n-4, n-7) has t = n-7 >= 10 for n >= 17, outside the La Jolla tables.
- **Sources (opened 2026-12-17):**
  - A. Sidorenko, arXiv:2009.12955v2 (PDF through a fetch tool): Section 6 "T(n,7,4)" has a
    table T(n,7,4) = 2, 5, 10, 17, 26 for n = 8..12 (ref [9]), 38-39, 54-56, 74-80 for
    n = 13, 14, 15 (ref [4], Gordon's covering tables) and 99-108 for n = 16 ("H2 from
    Example 4.3"). The journal version (Discrete Math. 344 (2021) 112544) was opened but its
    Section 6 table was not in the readable part, so the arXiv v2 table is the one relied on.
  - Liu and Pikhurko, EJC 33(1) P1.4 (2026): no small values.
- **What is known:** 99 <= T(16,7,4) <= 108 (Sidorenko). The smaller entries above.
- **Verdict:** the upper bound 108 looks unimproved as far as these searches go. This problem
  adds T(16,7,4) <= 107 (RESULT.md), and reproduces the table's upper bounds for n = 8..15.
  For n = 17..20 no published value was found; RESULT.md records first explicit upper bounds
  (140, 180, 228, 285), against lower bounds 130, 168, 213, 267 from the KNS inequality.

### Literature recheck 2026-12-19

Z. L. Perkinson posted T(13,7,4) = 39 (Zenodo doi:10.5281/zenodo.24642574, 28 Nov 2026) and
T(14,7,4) = 56 (doi:10.5281/zenodo.24758323, 2 Dec 2026, PDF read), both unrefereed; by
averaging, the second gives T(15,7,4) >= 77 and T(16,7,4) >= 103, so the open range at n = 16
is now 103..107, and the KNS lower bounds for n = 17..20 become 135, 174, 221, 277. No upper
bound below 108 for n = 16 and no value for n >= 17 found (La Jolla frozen since March 2026;
Leaps in Bounds covers k <= 8 only). Sidorenko's arXiv:2009.12955 is still v2 (Feb 2021).

## Target screen

- **Why this target:** a finite case in a maintained table (Sidorenko's, copied by Wikipedia)
  that sits outside the La Jolla covering tables because t = 9.
- **Best known and the gap:** 99 <= T(16,7,4) <= 108.
- **What would count:** any family of at most 107 blocks; each further block saved is a new
  bound. A matching lower bound is out of reach here.
- **First attack:** weighted local search over 4-subsets (search.c), then integer programs
  over families invariant under small permutation groups.

## Plan

search.c finds families; verify.py re-checks a recorded family by going through every
7-subset of [16] and looking for one of its 35 4-subsets among the blocks. Lean is not used.
