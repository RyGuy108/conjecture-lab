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
  For n = 17..20 no published value was found; RESULT.md records upper bounds (140, 180, 228, 285),
  against lower bounds 130, 168, 213, 267 from the KNS inequality. (Not the first explicit ones:
  constructions of 1995 and 2021 give weaker bounds, see the checks of 2026-12-22 and 2026-12-23.)

### Literature recheck 2026-12-19

Z. L. Perkinson posted T(13,7,4) = 39 (Zenodo doi:10.5281/zenodo.24642574, 28 Nov 2026) and
T(14,7,4) = 56 (doi:10.5281/zenodo.24758323, 2 Dec 2026, PDF read), both unrefereed; by
averaging, the second gives T(15,7,4) >= 77 and T(16,7,4) >= 103, so the open range at n = 16
is now 103..107, and the KNS lower bounds for n = 17..20 become 135, 174, 221, 277. No upper
bound below 108 for n = 16 and no value for n >= 17 found (La Jolla frozen since March 2026;
Leaps in Bounds covers k <= 8 only). Sidorenko's arXiv:2009.12955 is still v2 (Feb 2021).

### Literature check 2026-12-21 (k = 5 and k = 6 entries)

- **Sources opened:** Sidorenko arXiv:2009.12955 (PDF through a fetch tool, and the ar5iv HTML):
  T(n,5,4) table, exact up to n = 16 (Markström), 627..644 at n = 17 and 807..828 at n = 18;
  T(n,6,4) table, exact up to n = 12, 74..79 at n = 13 (Gordon's tables), 104..115, 142..161,
  190..220 at n = 14, 15, 16, the last three from the Section 5.3 construction (two copies of
  Z_2^2 + Z_2, 16 vertices, delete one or two vertices for n = 15, 14). The table stops at
  n = 16. Wikipedia "Turán number" (stored copy of 2026-12-07) shows the same T(n,6,4) and
  T(n,7,4) tables.
- **Searches (2026-12-21):** WebSearch `"T(16,6,4)" OR "T(15,6,4)" OR "T(17,6,4)" Turán number
  4-graph upper bound` (extended): Sidorenko's paper, Wikipedia, unrelated Turán papers.
  WebSearch `Turán system T(n,6,4) small values covering design C(17,13,11) OR "C(16,12,10)" OR
  "C(15,11,9)" 2026` (extended): general covering-design papers (arXiv:1205.4994,
  arXiv:1306.5636, Gordon-Stinson handbook chapter), nothing with these parameters.
  DataCite API (api.datacite.org/dois, sorted by creation date) queries "Turán number 4-graph",
  "Perkinson Turán", `"Turán system" OR "Turan number T(" OR "covering design"` and
  `"complete 4-graph" OR "T(16,7,4)" OR "T(16,6,4)" OR "T(17,5,4)"`: Perkinson's T(13,7,4) = 39
  records (already known), many recent Zenodo covering-design records with t <= 8 (Faust,
  VerifyHash, Yuan, 19-21 Dec 2026; none with k = v - 4 and t >= 9), Eriksson
  doi:10.5281/zenodo.24841250 (4 Dec 2026, lower bounds for T(n,5,4) with n >= 44, flag
  algebras), Pullagurla doi:10.5281/zenodo.24832679 and Mérola Corrêa doi:10.5281/zenodo.23605788
  (densities only). No upper bound below the table for any T(n,5,4), T(n,6,4) or T(n,7,4), and
  no value of T(n,6,4) for n >= 17. GitHub repository search ("turan number 4-graph", "turan
  system covering", "sidorenko turan"): nothing.
- **Not reachable from this machine on 2026-12-21:** ljcr.dmgordon.org, zenodo.org, arxiv.org
  (direct), oeis.org, leapsinbounds.org (proxy refused). La Jolla covers t <= 8, so
  C(n, n-4, n-6) = T(n,6,4) is outside it for n >= 15 and C(n, n-4, n-5) = T(n,5,4) for n >= 14.
- **Verdict:** the k = 6 table entries 161 and 220 and the k = 5 entries 644 and 828 look
  unimproved; T(n,6,4) for n = 17..20 has no published value found. (RESULT.md's bounds there are below
  what the published general constructions give, see the checks of 2026-12-22 and 2026-12-23.)

- **Added in the review of 2026-12-22 (account D):** V. Linek, "The spectrum of equitable,
  4-chromatic Steiner quadruple systems", J. Combin. Des. 15 (2007) 369-392,
  doi:10.1002/jcd.20130 (read 2026-12-22, Section 4 and Lemma 4.2). Lemma 4.2: the SQS(20) got by
  evenly doubling an SQS(10) has independence number < 7, that is, every 7 points contain a block.
  So it is a 285-block witness for T(20,7,4) <= 285, and deleting 1, 2, 3 points, or 4 points
  that are not a block, leaves 228, 180, 140, 107 blocks with the same property. All five k = 7
  upper bounds of this problem therefore follow in one step from a 2007 lemma. The earlier
  searches missed it because they looked for Turan numbers and coverings, not for independence
  numbers of Steiner quadruple systems. No source found states these numbers as Turan bounds
  (Sidorenko's 2021 table has 108 at n = 16).
- **Verdict (2026-12-22):** the k = 7 values are corollaries of a known object; what this
  problem adds is noticing the consequence, the searched 107-block family (a different witness)
  and the k = 6 bounds.

### Literature check 2026-12-23 (Sidorenko's 1995 survey read in full)

A. Sidorenko, "What we know and what we do not know about Turán numbers", Graphs Combin. 11 (1995)
179-199, doi:10.1007/BF01929486 (received 15 July 1994). Copy supplied by Ryan and kept outside this
repository.

- **T(16,7,4) <= 108 is in it.** Construction 9 (p. 195) splits the n points into eight groups, for every
  n, and cites no other source; the text after it lists T(11,7,4) <= 17, T(12,7,4) <= 26 (printed as
  T(12,8,4), a misprint), T(13,7,4) <= 40, T(14,7,4) <= 58, T(15,7,4) <= 81, **T(16,7,4) <= 108**, and
  t(7,4) <= 3/32. So 108 is at least as old as this survey, not from the 2021 paper. No earlier source is
  named in it, and we know of none.
- **n = 17 to 20, k = 7:** no value is printed. The construction, applied with groups as equal as possible,
  gives 150, 200, 260, 328 (computed and checked here, docs/review-d/literature_2026_12_23.py). That is
  weaker than 140, 180, 228, 285 here, and than 146, 192, 247, 312
  from the 2021 paper's Example 4.3. The one-step inequalities (5) (p. 180) and (7) (p. 181) give no more.
- **n = 17 to 20, k = 6:** no value is printed. Inequality (37), Construction 8 (p. 194), gives 325, 420,
  540, 685 with the best group sizes (computed in the same script), weaker than 298, 388, 493, 634 here.
- **Effect:** a published general construction gives explicit bounds for every n, so the phrase "first
  explicit bounds" is withdrawn. No claimed value changes.

Still not searched: MathSciNet and zbMATH. No independent novelty review has passed.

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
