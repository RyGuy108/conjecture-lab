# Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors

- **Field:** math (combinatorial design theory)
- **Source:** A. E. Brouwer, "Small mixed fractional factorial designs of strength 3",
  https://aeb.win.tue.nl/codes/oa/3oa-2.html (2003); E. Murray and M. M. Nguyen,
  "Enumeration of strength 3 mixed orthogonal arrays", preprint (2006), Table 4,
  https://talus.maths.usyd.edu.au/u/pubs/publist/preprints/2008/murray-14.pdf
- **Added:** 2026-12-17

## Statement

An orthogonal array OA(N; s_1 · s_2 ··· s_k; 3) is an N × k array whose column c has entries
in {0, ..., s_c − 1} such that for every set of three columns, every one of the
s_i s_j s_l combinations of levels occurs in exactly N / (s_i s_j s_l) rows. Write
g · 2^a for one g-level factor and a two-level factors.

For each of the following families, let a_max be the largest a for which an array exists:

| Family | best known a (before this record) | upper bound |
|---|---|---|
| OA(80; 5 · 2^a; 3) | 10 (Pang, Wang, Lin and Liu 2021) | 15 |
| OA(96; 3 · 2^a; 3) | 16 (Murray–Nguyen 2006; Brouwer's page) | 31 |
| OA(72; 3 · 2^a; 3) | 12 (Murray–Nguyen 2006) | 23 |
| OA(96; 6 · 4 · 2^a; 3) | 8 | 12 |
| OA(96; 4 · 3 · 2^a; 3) | 9 | 21 |
| OA(96; 4 · 4 · 3 · 2^a; 3) | 7 | 18 |
| OA(96; 6 · 4 · 4 · 2^a; 3) | 6 | 9 |

**Target (one row at a time):** an explicit array with more two-level factors than the
best known value in the row, or a proof that the best known value is a_max. The upper bounds
are Murray–Nguyen's; for the g · 2^a rows they are the Rao bound for the two-level part of
one block of N / g runs, which must be an OA(N / g; 2^a; 2).

## Literature check

- **Searches (2026-12-17):**
  - Brouwer's strength-3 pages 3oa.html, 3oa-1.html, 3oa-2.html (stored copy of
    2026-12-04, read through a fetch tool): rows `80 5 2a ?`, `96 3 2a ?`, `72 3 2a ?`, and
    "There exists an example with a = 16, b = 1" for 96 runs, 3 · 2^a. Pages dated 2003.
  - Murray–Nguyen preprint Tables 4 and 5 (opened): 80: 5 · 2^a, a ≤ 9 found by
    backtrack, upper bound 15, "a = 10 ?"; 96: 3 · 2^a, a ≤ 16 by juxtaposition, upper
    bound 31, "a = 17 ?"; 72: 3 · 2^a, a ≤ 12, upper 23, "a = 13 ?".
  - Eendebak and Schoen's complete-enumeration pages, https://www.pietereendebak.nl/oapage/
    (opened): no 80-run 5 · 2^a or 72-run 3 · 2^a series; 96-run 3 · 2^a counted only to
    a = 4. They settle the nearby row OA(80; 5 · 4 · 2^a; 3) (maximum a = 6) and, by our
    reading of the series' indexing, OA(72; 3^2 · 2^a; 3) (maximum a = 12).
  - WebSearch "mixed orthogonal arrays" strength 3 "OA(80" / "OA(96" and related terms;
    "Niu Chen Gao Pang strength 3 mixed orthogonal arrays": found Pang, Wang, Lin and Liu
    2021 (below), Chen–Niu–Shi arXiv:2312.12234, the review arXiv:2505.15032, and
    Niu–Chen–Gao–Pang, Discrete Math. 348 (2025) 114264 (abstract only).
  - Kuhfeld's SAS catalogue ts723b (strength 2 only), Sloane's OA library (mixed arrays
    strength 2 only), DoE.base documentation.
  - GitHub repository and code search ("mixed orthogonal array strength 3", "orthogonal
    array strength 3", "OA(80", "OA(96", 2026) and web search for Zenodo records: nothing on
    these families.
- **Sources:**
  - A. E. Brouwer, tables cited above (read 2026-12-17 through a fetch tool).
  - E. Murray, M. M. Nguyen, "Enumeration of strength 3 mixed orthogonal arrays",
    University of Sydney preprint, 2006 (opened 2026-12-17).
  - S. Pang, J. Wang, D. K. J. Lin, M.-Q. Liu, "Construction of mixed orthogonal arrays with
    high strength", Ann. Statist. 49(5) (2021) 2870–2884; author copy at
    https://www.stat.purdue.edu/~dkjlin/documents/publications/2021/ (file "Finial
    version.pdf"; opened 2026-12-17 through a fetch tool): Tables 1–2 list
    OA(80, 2^10 5^1, 3) as new (built from OA(40, 2^6 5^1, 3) by their Theorem 3.2) and a
    family OA(16p; 2^10 p^1; 3); no 96-run array with a single 3-level factor.
  - M. M. Nguyen, "Some new constructions of strength 3 mixed orthogonal arrays", J. Statist.
    Plann. Inference 138 (2008) 220–233, doi:10.1016/j.jspi.2007.05.010 (abstract and
    introduction only; the arrays it names are 96: 6·4²·2⁵, 80: 5·4·2⁶, 96: 4²·2²⁰).
  - G. Chen, X. Niu, C. Shi, "New results on large sets of orthogonal arrays and orthogonal
    arrays", arXiv:2312.12234 (opened): LOA(80, 5^1 2^9, 3).
  - C. D. Lin, J. Stufken, "Orthogonal arrays: a review", arXiv:2505.15032 (opened): nothing
    on these rows.
  - A. E. Brouwer, A. M. Cohen, M. V. M. Nguyen, "Orthogonal arrays of strength 3 and small
    run sizes", J. Statist. Plann. Inference 136 (2006): N ≤ 64 only (preprint opened).
- **What is known:** the best values in the table above. 80: 5 · 2^10 is due to Pang et al.
  (2021); the 2003 and 2006 tables still show 9. Simple constructions (stacking g strength-3
  blocks, juxtaposition, foldover) stop exactly at the best known 96- and 72-run values.
  Not checked: the full text of Nguyen 2008 and the Hedayat–Sloane–Stufken book tables.
  Table 2 of Niu–Chen–Gao–Pang 2025 was read on 2026-12-17 from a library copy: its smallest run
  size is 144, so it has no 80-run array, and its Theorem 3.12 cannot give 80 runs with a 5-level
  factor. Round 2 (2026-12-17, read by Ryan's Chrome agent through UT Libraries; readings as
  reported, PDFs not seen here):
  - Zhang–Pang–Chen, Discrete Math. 345 (2022) 113041, Table 2: an 80-run array with seven
    two-level factors and one 10-level factor (reducible to 5 levels, so 5^1 2^7); no 5^1 2^a
    array with more two-level factors.
  - Designs, Codes and Cryptography (2023), doi:10.1007/s10623-023-01217-5; Comm. Statist.
    Theory Methods (2023), doi:10.1080/03610926.2023.2242982; Stat (2024),
    doi:10.1002/sta4.70011: no matching 80-run array.
  - "Construction of asymmetric orthogonal arrays with repeated rows" (2026),
    doi:10.1007/s10473-026-0424-7, Table 6: ROA^2(80, 8, 5^1 2^7, 3), seven two-level factors.
  - Pang et al. 2021 Supplement Table S4: still unread (the download was blocked).
- **Verdict:** open rows. A result is new only if it beats the value in the table above and
  survives a re-check of the unread sources; reproductions are recorded as such.
- **Re-check before the status change to partial (2026-12-17, for OA(80; 5 · 2^11; 3)):**
  - Pang, Wang, Lin and Liu 2021 again (author copy, through a fetch tool): Table 2 is headed
    "Selective newly constructed OAs of strength t ≥ 5, tight OAs and OAs with the largest
    possible numbers of factors", and its right-hand column lists the family
    OA(2^(n+3) p; 2^(2+2^(n+2)) p; 3), which for n = 1, p = 5 is OA(80; 2^10 5; 3). The text
    states no bound, search or proof behind "largest possible" for this family (it defines
    only the Rao bound, for tight arrays), and Supplement Table S4 was not read. The array in
    result.json has 11 two-level factors, so 10 is not the maximum for p = 5.
  - Brouwer's 3oa-2.html (row `80 5 2a ?`) and Murray–Nguyen Table 4 (upper bound 15,
    "a = 10 ?") again: open, no nonexistence claim.
  - Eendebak's series pages (oapackage/series.html and oapage): the only strength-3 80-run
    mixed series is 5 · 4 · 2^a; no 5 · 2^a series.
  - Chen–Niu–Shi arXiv:2312.12234 Table 3: LOA(80; 5^1 2^9; 3) only.
  - Niu–Chen–Gao–Pang, Discrete Math. 348 (2025) 114264: first only the abstract, headings and
    keywords (ScienceDirect page); the full text was read later the same day from a library
    copy. Table 2 ("New OAs with small runs") has run sizes 144 to 968 and no 80; Theorem 3.12
    cannot give 80 runs with a 5-level factor; the Table 1 families give no 80-run array either.
    Zhang–Pang–Chen, Discrete Math. 2022 (augmented difference schemes): not readable.
  - WebSearch for "OA(80" with "2^11", "2^11 5^1", "5^1 2^11" and strength 3; the review
    arXiv:2505.15032; arXiv:2603.18568; Sartono–Goos–Schoen's catalogue (80 runs: 5 · 4 · 2^a
    only); GitHub and Zenodo searches: no array with a ≥ 11 and no proof that a ≤ 10.
  - Verdict: new as far as these sources show. The 2025 and 2022 Discrete Mathematics tables
    and four more 2023–2026 papers were read later (see "What is known"): none has more than
    seven two-level factors with a 5-level factor at 80 runs, below Pang et al.'s 10. Still
    unread: Pang et al.'s supplement Table S4 and the Hedayat–Sloane–Stufken book tables.

### Literature recheck 2026-12-19

Pang et al.'s supplement (Tables S1 and S4) was read in the second recheck: it lists OA(80;
2^10 5^1; 3) and marks it "LP", defined as having the largest possible number of factors. No
proof is given, and the explicit OA(80; 5^1 2^11; 3) here shows the label does not hold for
this row. Chen-Niu-Shi (arXiv:2312.12234) reach 9 two-level factors. No 80-run array with 11 or
more two-level factors found elsewhere.

### Literature recheck 2026-12-21 (before claiming OA(80; 5 · 2^12; 3))

- OpenAlex: the 22 works since 2025 citing Pang, Wang, Lin and Liu 2021 (W3213989527), listed
  2026-12-21. Read for 80-, 72- or 96-run strength-3 arrays: arXiv:2608.07125 (Niu, Chen, Tian,
  Lei, nested OAs; only strength-3 example is OA(16; 4 · 2^3; 3)); the review
  par.nsf.gov/servlets/purl/10630840 (Lin and Stufken; strength-3 catalogue only for N <= 64).
  Titles only (no 80-run mixed strength-3 tables expected from the title/abstract): Discrete
  Math. 2026 doi:10.1016/j.disc.2026.115424 and Des. Codes Cryptogr. 2026
  doi:10.1007/s10623-026-01882-2 (repeated rows), arXiv:2607.02027 (grouped OAs), Stat. Probab.
  Lett. 2026 doi:10.1016/j.spl.2026.111062. Not read: arXiv:2612.25934 (Niu, Lei, Tian, "New
  results on nested orthogonal arrays", December 2026): the fetch service's rate limit for
  arxiv.org stopped two tries.
- DataCite, query "mixed orthogonal arrays" sorted by creation (21 records, newest
  2026-12-15) and "orthogonal array" AND "strength 3" (1 record): nothing on strength-3 mixed
  arrays at 72, 80 or 96 runs (the 2026 Zenodo records are strength 2).
- WebSearch: "OA(80" with "2^12"/"5^1" and strength 3; "80 runs" strength three five-level
  "twelve"; Zenodo mixed strength 3 80 runs 2026; "OA(96" ... "3^1" 17 factors; "OA(72" 3-level
  strength 3: no array beating 10 (80), 16 (96) or 12 (72), and no proof that 10 is maximal.
- GitHub (gh search repos/code, "mixed orthogonal array strength 3", "OA(80" "strength 3",
  "orthogonal array 80 runs"): only this repository.
- Verdict (superseded 2026-12-22: it follows in one step by doubling a published 40-run array, RESULT.md
  Review): OA(80; 5 · 2^12; 3) new as far as these sources show (beats the published 10 and
  this repo's 11 of 2026-12-17). Pang et al.'s "LP" label for 10 was already contradicted by
  the 11.

### Literature recheck 2026-12-21 (session regular-sat-a13)

- OpenAlex: works since 2026 citing Pang, Wang, Lin and Liu 2021 (W3213989527), newest first:
  the same 11 works as in the recheck above (newest Stat. Probab. Lett. doi:10.1016/j.spl.2026.111062
  and arXiv:2612.25934); no new one. OpenAlex keyword search "orthogonal arrays" strength 3
  "regular" blocks nonexistence 80 runs five-level, since 2024: no results.
- DataCite: the API (api.datacite.org) was not reachable from this session (proxy refused);
  the morning's DataCite search is the latest.
- Nothing found that proves a bound below 15 for OA(80; 5 · 2^a; 3), in general or for
  regular blocks, or that gives an array with 13 two-level factors. arXiv:2612.25934 (nested
  OAs) is still unread.

### Literature recheck 2026-12-21 (arXiv:2612.25934, 96/72/80 runs, and OA(96; 3 · 2^18; 3))

- **arXiv:2612.25934v1** (X. Niu, J. Lei, Z. Tian, "New results on nested orthogonal arrays",
  submitted 2026-12-16; full HTML read 2026-12-21 via Keenable): constructs infinite families
  of nested orthogonal arrays via difference schemes, resolvable OAs, and direct products.
  Table 1 uses known small OAs (including OA(40; 5^1 2^6; 3), OA(48; 3^1 2^9; 3), and
  OA(72; 3^2 2^12; 3)) as constituents for NOAs of run sizes 192–576; none of
  OA(80; 5^1 2^a; 3), OA(96; 3^1 2^a; 3), or OA(72; 3^1 2^a; 3) appear.
- **Brouwer's tables and Brouwer–Cohen–Nguyen (2006)** (read 2026-12-21 via Keenable):
  `3oa-1.html`, `3oa-2.html`, and `https://aeb.win.tue.nl/preprints/oa3.pdf` (A. E. Brouwer,
  A. M. Cohen, M. V. M. Nguyen, JSPI 136 (2006) 3268–3280) settle N ≤ 64, giving the explicit
  appendix matrix Construction `(X_3)` for `OA(48; 3 · 2^9; 3)` (Section 4.2.3: "There are
  precisely 3 such designs") and `OA(40; 5 · 2^6; 3)` (`a <= 6`). M. V. M. Nguyen's PhD thesis
  (TU Eindhoven, 2005, `pure.tue.nl/ws/files/2120259/200512795.pdf`, Appendix A.1, read
  2026-12-21) lists all three non-isomorphic `OA(48; 3 · 2^9; 3)` arrays (`48.1.9.1`,
  `48.1.9.2`, `48.1.9.3`). For N = 96, Brouwer's `3oa-1.html` and Murray–Nguyen (2006) still
  list only `a = 16` (`"a = 17 ?"`).
- **Chen & Lei (2017)** (G. Z. Chen, J. G. Lei, "Constructions of mixed orthogonal arrays of
  strength three", *Sci. Sin. Math.* 47(4) (2017) 545–564; PDF fetched 2026-12-21): constructs
  strength-3 MOAs from strength-3 difference matrices and Hadamard matrices; no array for
  `OA(96; 3 · 2^a; 3)`, `OA(80; 5 · 2^a; 3)`, or `OA(72; 3 · 2^a; 3)`.
- **Canberra 2017 thesis** ("Enumeration of Strength Three Orthogonal Arrays and Their
  Application in Engineering Parameter Design", `researchsystem.canberra.edu.au/.../33689472`,
  Tables 4.1–4.2, read 2026-12-21): confirms `OA(40; 5 · 2^6; 3)` is unique (1 class, `a = 7`
  has 0), `OA(72; 3 · 2^12; 3)` has ≥ 1 and `a = 13` has ≥ 0 (running), `OA(80; 5 · 2^a; 3)`
  only reached `a = 3`, and N = 96 was not attempted.
- **Doubling literature & 96-run rows recheck (2026-12-21):**
  - Murray–Nguyen (2006/2008) Table 4 (re-read verbatim via Keenable): `96: 3·2^a` has `a <= 16`
    (upper 31, `"a = 17 ?"`), `96: 4·3·2^a` has `a <= 9` (upper 21, `"a = 10 ?"`),
    `96: 6·4·2^a` has `a <= 8` (upper 12, `"a = 9 ?"`), `96: 4^2·3·2^a` has `a <= 7` (upper 18,
    `"a = 8 ?"`), `96: 6·4^2·2^a` has `a <= 6` (upper 9, `"a = 7 ?"`).
  - Nguyen (2008, *J. Statist. Plann. Inference* 138, 220–233; read excerpts via Keenable):
    highlights `OA(96; 6·4^2·2^5; 3)`, `OA(80; 5·4·2^6; 3)`, and `OA(96; 4^2·2^20; 3)`.
  - Eendebak–Schoen `oapage` and `oapackage/series.html` (re-read 2026-12-21): no 96-run
    series for `6·4·2^a`, `4·3·2^a`, `4^2·3·2^a`, or `6·4^2·2^a`; `96: 3·2^a` only counted to
    `a = 4`.
  - IEICE Trans. Fundamentals E101.A(8) (2018) `doi:10.1587/transfun.e101.a.1267` (read via
    Keenable): constructs `OA(96; 6·4·2^6; 3)` (below Murray–Nguyen's 8).
  - Searched Google and Keenable for `"OA(96"` with `"2^17"`/`"2^18"`/`"3^1"`, `"4" "3" "2^10..12"`,
    `"6" "4" "2^9..10"`, `"4^2" "3" "2^8"`, `"OA(72"` with `"2^13"`/`"3^1"`, `"OA(80"` with
    `"2^13"`, Hedayat–Sloane–Stufken (1999), Chen & Cheng (2006) (*Ann. Statist.* 34, 546–558,
    pure two-level doubling `[X, X; X, -X]`), Xu & Cheng (2008) (*Ann. Statist.* 36, 445–457),
    and 2025–2026 preprints (`arXiv:2603.18568`, `arXiv:2607.02027`, `arXiv:2608.07125`,
    `arXiv:2610.22775`, `arXiv:2612.20554`, `arXiv:2612.25934`). No published construction
    beating 16 (`96: 3·2^a`), 9 (`96: 4·3·2^a`), 8 (`96: 6·4·2^a`), 7 (`96: 4^2·3·2^a`),
    10 (`80: 5·2^a`), or 12 (`72: 3·2^a`) was found. Note that mixed doubling
    `[G, X, X; G, X, 1-X]` applied to `OA(48; 3·2^9; 3)` gives `OA(96; 3·2^18; 3)` (and
    applied to `OA(40; 5·2^6; 3)` gives an independent `OA(80; 5·2^12; 3)`), and column
    merging on `OA(96; 3·2^18; 3)` yields `OA(96; 4·3·2^11; 3)`, `OA(96; 6·4·2^10; 3)`, and
    `OA(96; 4·4·3·2^8; 3)`.
- **Verdict (superseded 2026-12-22:** all four follow by doubling and column merging from the published
  `OA(48; 3 · 2^9; 3)`, RESULT.md Review**):** `OA(96; 3 · 2^18; 3)`, `OA(96; 4 · 3 · 2^11; 3)`, `OA(96; 6 · 4 · 2^10; 3)`, and
  `OA(96; 4 · 4 · 3 · 2^8; 3)` are all new as far as these sources show, beating Murray–Nguyen
  (2006) Table 4 on four of its five open 96-run rows.

## Target screen

- **Why this target:** small finite existence questions in a classical table, with a trivial
  exact check, and no AI-agent activity found in 2026 (unlike codetables.de, covering
  designs or constant-weight codes).
- **Best known and the gap:** see the table (before this record): 80: 5 · 2^a had 11..15 open
  (now 13..15, see RESULT.md), 96: 3 · 2^a had 17..31 open (now 19..31), 96: 4 · 3 · 2^a had
  10..21 open (now 12..21), 96: 6 · 4 · 2^a had 9..12 open (now 11..12), 96: 4 · 4 · 3 · 2^a
  had 8..18 open (now 9..18), 96: 6 · 4 · 4 · 2^a has 7..9 open, 72: 3 · 2^a has 13..23 open.
- **What would count:** an explicit array beating a row, or a proof that a row's best known
  value is maximal. Partial: an exact reproduction of a best known value by a new method,
  and nonexistence within a stated restricted class (for example arrays whose blocks are
  regular designs), recorded as exactly that.
- **First attack:** split the array by the g-level factor into g blocks of N / g runs. Each
  block's two-level part is an OA(N / g; 2^a; 2); the union must be an OA(N; 2^a; 3), i.e.
  for every triple of two-level columns the ±1 triple products must sum to 0 over all rows.
  When N / g = 2^m, take every block to be a regular design (columns are signed nonzero
  vectors of F_2^m); a triple then contributes ±2^m in a block exactly when its three
  vectors sum to 0, and the condition becomes a small SAT problem (search.py).

## Plan

search.py encodes the regular-block problem in SAT (PySAT, CaDiCaL), records the block data
in blocks.json and expands it to explicit arrays in result.json. verify.py re-checks every
recorded array by brute-force counting of all level combinations over every triple of
columns (no shared code with the search, integers only), and that its number of two-level
factors beats the recorded best known value (or equals it, for reproductions).
