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
- **Verdict:** open as far as these searches reach (OEIS not checked). This problem adds a first
  table of small values, reproduces SR(1..4) as a control, and gives lower bounds for larger k.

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
