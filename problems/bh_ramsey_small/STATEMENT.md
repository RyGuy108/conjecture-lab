# Small B_h-Ramsey numbers BR_3(k) and BR_4(k)

- **Field:** math (additive combinatorics)
- **Source:** the B_h-Ramsey numbers are defined in Espinosa-García, Montejano, Roldán-Pensado,
  Suárez, "Sidon-Ramsey and B_h-Ramsey numbers", arXiv:2111.08076 (Bol. Soc. Mat. Mex. 30:104, 2024)
- **Added:** 2026-12-17

## Statement

A set S of positive integers is a **B_h set** if all multisets of h elements of S (repetition
allowed) have distinct sums. B_2 sets are Sidon sets. For h >= 2 and k >= 1, the
**B_h-Ramsey number** BR_h(k) is the least n such that {1, ..., n} cannot be partitioned into k
B_h sets (empty parts allowed). It is finite because a B_h set in {1..n} has O(n^(1/h)) elements.
Restriction keeps the B_h property, so [1, n] fails to split for every n >= BR_h(k).

The targets are exact values of BR_3(k) and BR_4(k) for small k, and lower bounds
BR_h(k) > m (an explicit partition of [1, m] into k B_h sets) for larger k.
BR_2(k) = SR(k), the Sidon-Ramsey numbers, serve as a known-value control.

## Literature check

- **Searches (2026-12-17):**
  - Web search: "B_h-Ramsey", "B_3-Ramsey", "partition into B_3 sets", "Sidon-Ramsey values",
    "Sidon-Ramsey numbers B_h": only the sources below, no B_h values for h >= 3.
  - GitHub code search: "B_h-Ramsey" (0 hits), "Sidon-Ramsey" (22 hits; Sidon only, none with
    B_h values: mraggi/sidon-ramsey-verification, beatarxiv/beatarxiv, RyanFDing/math-bounds-2026,
    google-deepmind/formal-papers-2021 formalizes 2111.08076 without values), "B_3" Sidon Ramsey (85 hits, catalogs only).
  - Repo search on github.com/yspennstate (Shmalo's SR(9) repo): no B_h repo in the first 40 of the listing.
  - OEIS (for 3, 7, 10, 17, 21 and 3, 5, 10, 13, 18) and DataCite/Zenodo: **not reachable** from the
    session's network (HTTP 403 at the proxy). Still owed before any "new" claim is final.
- **Sources (opened 2026-12-17 unless noted):**
  - J. Espinosa-García, A. Montejano, E. Roldán-Pensado, J. D. Suárez, "Sidon-Ramsey and B_h-Ramsey
    numbers", arXiv:2111.08076 (2021); Bol. Soc. Mat. Mex. 30:104 (2024). Defines BR_h(k); asymptotics only.
  - J. Espinosa-García, D. Pellicer, arXiv:2309.08553 (2023): SR(1..7) = 3, 8, 15, 25, 36, 51, 66.
    Read via its abstract and a subagent's summary.
  - E. Roldán-Pensado, M. Raggi, Garibay, "Bounds for Sidon-Ramsey and van der Waerden numbers",
    arXiv:2611.41715 (Nov 2026, rev. Dec 2026): SR(k) bounds for 8 <= k <= 20 (82 <= SR(8) <= 86). No h >= 3.
  - Y. Shmalo, github.com/yspennstate/nine-sidon-sets-do-not-partition-1-108, Zenodo
    10.5281/zenodo.25183403 (14 Dec 2026): SR(9) <= 108. Sidon only.
- **What is known:** for h >= 3 only asymptotic bounds; no numerical value of BR_h(k) for h >= 3
  was found in any of the places searched. For h = 2, SR(1..7) are known exactly (2309.08553).
- **Verdict:** open as far as these searches reach (OEIS not checked). This problem adds a table
  of small values (no earlier source found, searches of 2026-12-17 to 2026-12-23), reproduces SR(1..4) as a control, and gives lower bounds for larger k.

### Recheck by account D (reviewer), 2026-12-22

- **Searches (2026-12-22 unless noted):**
  - OEIS (reachable; 403,089 sequences that day), sequence search: `3,7,10,17,21` (7 results, none
    about B_h sets or partitions of integers; the nearest lookalike is a threshold sequence for an
    edge-colouring game, 1, 3, 7, 10, 17, 21, 31, ...), `3,5,10,13,18` (2 results, unrelated),
    `3,7,10,17,21,28` (none), `3,5,10,13,18,25` (none), the values minus one `2,6,9,16,20`
    (A043548 only, unrelated) and `2,4,9,12,17` (none), `3,8,15,25,36,51,66` (none),
    `2,7,14,24,35,50,65` (none); text search "Sidon-Ramsey" (none), "partition B_3 sets Ramsey" (none).
  - arXiv full-text and semantic search through alphaXiv: "B_h-Ramsey numbers", "Sidon-Ramsey
    numbers", "partition of integers into B_3 sets": arXiv:2111.08076, arXiv:2611.41715 and five
    2026 papers on B_h sets (2612.20231, 2608.07416, 2606.30767, 2609.12480, 2609.09249), none on
    values of BR_h(k) by title and abstract.
  - OpenAlex, `"B_h-Ramsey" OR "Bh-Ramsey" OR "Sidon-Ramsey"`: 10 works, all on h = 2 or
    asymptotics. Works citing the journal version of arXiv:2111.08076: 5, none with values for h >= 3 by title.
  - DataCite, same query: 8 records (the arXiv and Zenodo items already listed).
  - zbMATH Open (searched 2026-12-23): "B_h-Ramsey" (3 documents; the result page showed two
    titles, the extended abstract "Sidon-Ramsey & B_h-Ramsey numbers" in the Discrete Mathematics
    Days 2022 proceedings, Zbl 1569.05235, and the proceedings volume; the third is a journal
    article whose title the page did not show), "Sidon-Ramsey" (6 documents; four titles shown,
    the two above, arXiv:2611.41715 and a paper on Sidon partitions in cyclic groups, Zbl 1576.11028).
  - GitHub: repository search "B_h-Ramsey" and "Bh Ramsey Sidon" (nothing relevant); code search
    "B_h-Ramsey" and "BR_3 Sidon" (this repository's own files only).
  - Web search: `"B_h-Ramsey" OR "Bh-Ramsey" numbers exact values BR_3 BR_4 partition into B_3 sets`
    (0 results); research-paper search for the same phrase (1 unrelated survey).
  - Public result lists: leapsinbounds.org and zerothesis.com were opened; neither has a
    B_h-Ramsey or Sidon-Ramsey entry.
  - Not searched: MathSciNet and Google Scholar (no access from this session).
- **Sources opened 2026-12-22:**
  - arXiv:2111.08076v2, full text. Definitions, quoted: "A subset S of an additive group G is
    called a B_h-set if all sums of the form a_1 + ... + a_h, where a_1, ..., a_h ∈ A, are
    distinct"; "a B_h k-partition of X is a partition of X into k parts, all of which are
    B_h-sets. Let BR_h(k) be the B_h-Ramsey number, defined as the minimum n such that there is no
    B_h k-partition of [1, n]. We shall note that BR_2(k) = SR(k)." Its Theorem 2 is asymptotic
    (k^{h/(h-1)} - O(k^{1+c/(h-1)}) <= BR_h(k) <= C_h k^{h/(h-1)}); the paper has no numerical value for h >= 3.
  - arXiv:2309.08553v1, full text. Its Table 2 lists SR(1) = 3, SR(2) = 8, SR(3) = 15, SR(4) = 25,
    SR(5) = 36 as previously known, credited there to Liang, Li, Xiu, Xu (2013) and Xu, Liang, Luo
    (2018); its own theorems are SR(6) = 51, SR(7) = 66 and SR(8) <= 86. No B_h for h >= 3. So the
    control values SR(1..4) used here are older than this paper; it is the place they were read.
  - arXiv:2611.41715v2, abstract page and PDF: Sidon only; it cites arXiv:2111.08076 for asymptotics.
- **Not opened:** the journal version of arXiv:2111.08076 (Bol. Soc. Mat. Mex. 30:104, 2024) and
  its extended abstract (Discrete Mathematics Days 2022, pp. 123-127); Liang, Li, Xiu, Xu,
  J. Comput. Theor. Nanosci. 10 (2013) and Xu, Liang, Luo (2018, book), the sources of SR(1..5);
  the Zenodo record 10.5281/zenodo.25168536 (weighted window bounds for Sidon-Ramsey numbers; the
  page returned HTTP 403, only its abstract in OpenAlex was seen, which is about h = 2).
- **Definition check:** the statement above is the paper's definition with "k parts" read as
  "at most k non-empty parts". The other reading (exactly k non-empty parts) would make [1, n]
  unsplittable for every n < k, which contradicts the paper's own values (SR(2) = 8); for n >= k
  the two readings agree, because a subset of a B_h set is B_h, so a part can be split.
- **Verdict (unchanged in substance):** no numerical value of BR_h(k) for h >= 3 was found in any
  place searched, OEIS now included. That is "none found", not "first": two indexes were not
  searched and the sources above were not opened.

## Target screen

- **Why this target:** small exact values of a quantity defined in the literature with no table
  for h >= 3; each value is a finite, exactly checkable statement. Obscure variant, stated as such.
- **Best known and the gap:** nothing numerical for h >= 3; trivially BR_h(k) <= k * (max size of a
  B_h set in [1, n]) + 1 type counting bounds only.
- **What would count:** exact BR_3(k), BR_4(k) for k <= 5 with an exhaustive re-check in verify.py;
  k = 6 with two independent searches or a checked SAT certificate; lower bounds for larger k.
- **First attack:** DFS with forward checking and empty-class symmetry breaking (C), cross-checked by
  SAT (CaDiCaL, LRAT checked by drat-trim) and a plain Python exhaustive search in verify.py.

## Plan

Search: colour 1, 2, ..., n in order (or most-constrained first), putting each number into a
non-empty class or the first empty class (classes are unlabelled), pruning when a class stops
being B_h. Encoding for SAT: x(i, c) per number and class, at-least-one class per number, full
value-precedence symmetry breaking (class c is used only after class c-1), and for every pair of
distinct equal-sum m-multisets (2 <= m <= h) with disjoint supports, a clause forbidding the
whole support in one class (supports containing a smaller support dropped as subsumed).
verify.py re-checks each witness partition by enumerating h-multiset sums, and re-derives
"[1, v] does not split" by its own exhaustive search for every entry marked exact.
