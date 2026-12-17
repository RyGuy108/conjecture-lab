# Ramsey number of the Petersen graph: lower bound R(P,P) >= 23?

- **Field:** math (graph Ramsey theory)
- **Source:** D. McCarthy, "On the Ramsey number of the Petersen graph", arXiv:2612.06228
  (4 Dec 2026), which proves R(P,P) >= 22 and gives no upper bound.
- **Added:** 2026-12-17

## Statement

Let P be the Petersen graph (10 vertices, 15 edges). R(P,P) is the least n such that every
red/blue colouring of the edges of the complete graph K_n contains a monochromatic copy of P
as a **subgraph** (not necessarily induced): ten distinct vertices v_0..v_9 such that every
pair v_a v_b with ab an edge of P has the same colour. Non-edges of P are unconstrained.

Target question: is R(P,P) >= 23, that is, is there a red/blue colouring of K_22 with no
monochromatic Petersen subgraph? More generally, any colouring of K_N with no monochromatic
Petersen subgraph proves R(P,P) >= N + 1.

What a record here shows: a colouring of K_N (given as the red adjacency matrix) such that
neither the red graph nor the blue graph (its complement) contains P as a subgraph. verify.py
re-checks this by exhaustive search and prints the implied lower bound N + 1.

## Literature check

- **Searches (2026-12-17):**
  - Web search "Ramsey number Petersen graph lower bound 2026": found arXiv:2611.09347 and
    arXiv:2612.06228 (and aggregator copies of them); nothing newer.
  - Web search for the exact next value ("R(P,P)" with 23 / "at least 23"): nothing beyond
    the two preprints.
  - Web search in Chinese (彼得森图 拉姆齐数 下界): nothing on R(P,P).
  - arXiv: abstract and HTML pages of 2611.09347 and 2612.06228 (each v1 only). The arXiv
    author listing page for McCarthy could not be read (fetch service rate limit); the
    export.arxiv.org API is not reachable from this machine.
  - DataCite (`query=Petersen AND Ramsey`, first 25 records): only the two arXiv DOIs and
    unrelated Zenodo deposits (edge Folkman numbers, by B. Jain). No Zenodo deposit on R(P,P).
  - GitHub search: repositories "petersen ramsey" (2 unrelated hits: an Erdos #561 star-forest
    repo and a personal site); code search `"Petersen graph" Ramsey`, `"Sachs graph" Petersen`
    and `"2612.06228"`. Hits relevant to R(P,P): carlostoledo1891/cert-machine (an independent
    two-program recheck of McCarthy's R(P) >= 22, recorded 2026-12-08, verdict CERTIFIED, no
    attempt at 23) and rainwangphy/aftd (Lean definitions of the Sachs graph and of Si's
    K_{9,9} join colouring, formalising the published results only).
  - Leaps in Bounds (daniel-munro/leaps-in-bounds): code search for Petersen and Ramsey; its
    Ramsey notes cover classical, book, multicolour-triangle and multiplicity Ramsey numbers,
    and its Petersen hits are cage/degree-diameter entries. No R(P,P) entry.
  - V3R1T4S (elder-plinius/V3R1T4S): code search "Petersen" gives 8 files (Petersen colouring,
    node Kayles, degree-diameter, cubic graphs); none is about R(P,P).
- **Sources (opened 2026-12-17):**
  - Y. Si, "A Structural Lower Bound for the Ramsey Number of the Petersen Graph",
    arXiv:2611.09347 (9 Nov 2026). Abstract read: a colouring of K_20 whose red graph is
    K_{9,9} join an independent 2-set, so R(P,P) >= 21; says the survey (Radziszowski, Small
    Ramsey Numbers, DS1.18, 2026) lists 19 (Harborth and Krause); K_{9,9} join K̄_3 fails.
  - D. McCarthy, "On the Ramsey number of the Petersen graph", arXiv:2612.06228 (4 Dec 2026).
    HTML read: the self-complementary Sachs graph S of order 21 (vertices 1..20 with i ~ j iff
    i + j = 0 or 1 mod 4, vertex 21 joined to the even vertices) has no Petersen subgraph, by a
    hand case analysis, so R(P) >= 22. Ramsey numbers are defined with (not necessarily
    induced) subgraphs. No upper bound and no 22-vertex discussion.
  - cert-machine record certs/petersen-ramsey.json (GitHub, raw file read 2026-12-17):
    recheck of McCarthy's corollary, embeddings(S) = embeddings(S̄) = 0.
  - Harborth and Krause (2006), R(P) >= 19: cited by both preprints; not opened here.
- **What is known:** 22 <= R(P,P) (McCarthy 2026, rechecked by cert-machine). Earlier: >= 21
  (Si 2026), >= 19 (Harborth-Krause 2006, per Si and McCarthy). No upper bound is stated in
  either preprint. In structural terms S is a blow-up of C_5 with parts K_5, I_5, I_5, K_5 and
  one single vertex.
- **Verdict:** open. R(P,P) >= 23 would be new. This problem first reproduces R(P,P) >= 22
  with an independent exact check, then searches 22-vertex colourings.

## Target screen

- **Why this target:** a named small Ramsey number whose lower bound moved twice in a month
  (19 -> 21 -> 22), both times by hand constructions, so a computer search may move it again.
- **Best known and the gap:** R(P,P) >= 22 from one 21-vertex colouring. Nothing is known for
  K_22 and no upper bound is stated.
- **What would count:** a colouring of K_22 (or larger) with no monochromatic Petersen subgraph
  (R(P,P) >= 23, new). Partial: an independent reproduction of R(P,P) >= 22, plus recorded
  negative screens (for example "no blow-up of a quotient graph on <= 7 parts with clique or
  independent parts has 22 vertices", "no one-vertex extension of S exists").
- **First attack:** screen all blow-ups of quotient graphs with at most 7 parts (parts are red
  cliques or red independent sets), where Petersen containment reduces to maps of the 10
  Petersen vertices into the quotient; then circulant colourings on 22-30 vertices; then SAT
  with lazily added Petersen-blocking clauses on K_22, seeded from S.

## Plan

search.py drives C helpers (in `c/`): an exact backtracking Petersen-subgraph search on
bitmask adjacency, the quotient screen, and the lazy SAT loop. verify.py is independent pure
Python with a different algorithm (enumerate 5-cycles as the outer rim, then match the inner
pentagram) and exact integers only. No Lean statement for now.
