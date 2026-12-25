# Small r-identifying codes in the binary hypercube Q_n

- **Field:** combinatorics (coding theory)
- **Source:** I. Charon, G. Cohen, O. Hudry, A. Lobstein, "New identifying codes in the binary
  Hamming space", Eur. J. Combin. 31 (2010) 491-501, doi:10.1016/j.ejc.2009.03.032, Tables 2-5
- **Added:** 2026-12-21

## Statement

Let F^n = {0,1}^n with the Hamming distance d, and for an integer r >= 0 and x in F^n let
B_r(x) = {y in F^n : d(x, y) <= r}. A code C is a nonempty subset of F^n (a set: no repeated
words). C is *r-identifying* if the sets I_r(C; x) = B_r(x) ∩ C, for x in F^n, are all
nonempty and pairwise distinct (x ≠ y implies I_r(C; x) ≠ I_r(C; y)). Such codes exist exactly
when r < n (B_r(x) = F^n for r >= n). M_r(n) is the least size of an r-identifying code in F^n.

The targets are the cells 2 <= r <= 5, r + 1 <= n <= 11, and (added in the second session)
r = 1, 8 <= n <= 10. An upper bound M_r(n) <= K is proved
by an explicit r-identifying code of K words, checked by going through all 2^n words. Words
are written as integers 0 <= w < 2^n (bit i of w is coordinate i; coordinate order does not
matter, since permuting coordinates preserves identification).

Related: an r-discriminating code in F^n is a set of even-weight words whose r-balls cover and
separate the odd-weight words; Charon, Cohen, Hudry, Lobstein (arXiv:cs/0703066, Cor. 3)
show D_{2p+1}(n+1) = M_{2p+1}(n), so every bound for odd r here is also a bound for D_r(n+1).

## Literature check

- **Searches (2026-12-21):**
  - alphaXiv discover_papers, keywords "identifying codes", "binary Hamming space",
    "hypercube", "r-identifying" (historical ranking): arXiv:2402.08264 (Hudry, Junnila,
    Lobstein survey, 2024), arXiv:2612.16099 (local identifying codes in the 8-cube, a different
    notion), arXiv:2603.19031 (linear/group identifying codes in Hamming graphs, r = 1), and
    unrelated grid and quadrangle papers. Nothing newer on M_r(n) for r >= 2.
  - OpenAlex search_works "identifying codes binary Hamming space upper bounds": the papers of
    Exoo-Laihonen-Ranto (IEEE IT 2007), Exoo-Junnila-Laihonen-Ranto (AAM 2009),
    Charon-Cohen-Hudry-Lobstein (EJC 2010, and arXiv:cs/0703066), Ranto (DCC 2011),
    Dhanalakshmi-Durairajan (DMAA 2019, IJPAM 2019). OpenAlex list of works citing the EJC 2010
    paper (31 works, newest first): nothing after 2010 with new r-identifying codes in F^n for
    n <= 11 except possibly Ranto (DCC 2011, see below); the 2019-2026 citers are about Lee
    spaces, local or linear codes for r = 1, location-domination, or surveys.
  - TinyFish web searches: "Junnila thesis identifying codes binary Hamming spaces Turku table
    upper bounds M_r(n)"; "\"New identifying codes in the binary Hamming space\" ... pdf";
    "newIdentifyingNcube charon identifying codes n-cube"; Ranto's DCC 2011 paper and thesis;
    "OEIS minimum size identifying code hypercube sequence 3, 4, 7, 10, 19, 32" (no OEIS
    sequence for M_r(n), r >= 2, found; oeis.org itself not opened).
  - DataCite API, queries `"identifying code" hypercube`, `"identifying codes" "Hamming space"`,
    `identifying codes binary radius`, `"r-identifying"`: 2026 Zenodo records on *local*
    identifying codes (M^L(6), M^L(7), the 8-cube) and on locating-dominating codes in
    hypercubes, all radius 1; nothing on r-identifying codes with r >= 2.
  - GitHub (read-only `gh search repos "identifying code hypercube"`, `"identifying codes
    hamming"`, `gh search code "r-identifying code"`): no repository with codes or tables for
    M_r(n); only a scraped-abstract dataset holding Ranto's DCC 2011 abstract.
  - D. Jean's maintained bibliography of identifying and locating-dominating codes
    (dragazo.github.io/bibdom/main.pdf, version dated 2026-08-31, opened): its binary-Hamming
    entries after 2010 are Ranto (DCC 2011), Dhanalakshmi-Durairajan (2019), Laihonen
    (t-revealing codes, 2019), Junnila-Laihonen-Lehtilä (location-domination, 2019, 2022) and
    the 2024 survey; none is a newer table of M_r(n).
  - Not reachable: Lobstein's old bibliography (lri.fr, unreachable), HAL copy of the 2020
    chapter "Locating-Domination and Identification" (HAL served a bot check; not worked),
    ScienceDirect PDFs (blocked), World Scientific page of the DMAA 2019 paper (blocked).
  - Additional verification searches (2026-12-21, Keenable `search_web_pages`/`fetch_page_content`
    and web search):
    - Queries: `"On binary linear r-identifying codes" Ranto 2011 pdf OR preprint OR table`;
      `r-identifying codes binary Hamming space hypercube upper bounds table M_r(n) 2010..2026`;
      `Charon Cohen Hudry Lobstein newIdentifyingNcube Table 5 Table 6 r=6 n=12`;
      `"leapsinbounds.org" OR "zerothesis.com" "identifying codes" hypercube`;
      `site:clawrxiv.io "identifying codes" hypercube`.
    - Confirmed from ScienceDirect snippet of Exoo-Junnila-Laihonen-Ranto (EJC 31, 2010,
      813-827, doi:10.1016/j.ejc.2009.03.032 / S0195669809001851) that it covers lower bounds
      and explicitly refers to Charon et al. (EJC 2010) for upper-bound tables.
    - Confirmed via DBLP, ORCID, and UTU portal that Ranto (DCC 60, 2011, 81-89) has no open
      full-text preprint online; TUCS Dissertations 86 (2007) only treats linear r = 1 codes.
    - Fetched `perso.telecom-paristech.fr/hudry/newIdentifyingNcube.html` and verified all n <= 14
      codeword counts for 2 <= r <= 5 (including n = 12: M_2(12) <= 177, M_3(12) <= 67,
      M_4(12) <= 33, M_5(12) <= 22; no r = 6 table is given in EJC 2010 or on that page).
    - Checked Lobstein-Hudry-Charon 2020 Springer chapter (`10.1007/978-3-030-51117-3_8`,
      abstract/refs cite EJC 2010 and Ranto 2011), Springer 2026 (`10.1007/s10623-026-01932-9`,
      group identifying codes for r = 1), arXiv:2302.13351v3 (2024, local 1-identifying codes;
      Table 1 still cites EJC 2010), clawRxiv 2603.00076 (2026, boundary non-monotonicity at
      n <= 5 only), and leapsinbounds.org / zerothesis.com (no binary hypercube M_r(n), r >= 2
      records found).
  - **Round 6 recheck (2026-12-21, second session):**
    - Springer page of Ranto, DCC 60 (2011) (tinyfish fetch): abstract and reference list only
      (paywalled); alphaXiv has no copy; api.semanticscholar.org is not reachable from this
      environment; the Turku coding-theory group's publication list
      (math.utu.fi/projects/fundim/ct/pub.html) lists the paper without a preprint link. **Full
      text still not read.**
    - HAL copy of the 2020 chapter (hal.science/hal-02916929v1/document): served an Anubis bot
      check again; not worked.
    - Exoo-Junnila-Laihonen-Ranto, EJC 31 (2010) 813-827 (ScienceDirect open archive, opened in
      a browser): its sections are lower bounds for (r, <= 1)- and (r, <= l)-identifying codes,
      and constructions only for (r, <= 2)-codes; its one table (Table 1) is of lower bounds for
      r = 2, 3. No upper bound on M_r(n) for l = 1.
    - Exoo-Laihonen-Ranto, DAM 156 (2008) 2250-2263 (ScienceDirect, abstract): a new lower bound
      for r >= 2, M_1(6) = 19 by computer, asymptotics and direct sums for (r, <= l)-codes; no
      small upper bounds for r >= 2 per the abstract.
    - Exoo-Junnila-Laihonen-Ranto, AAM 42 (2009) 277-289 (ScienceDirect, abstract): product
      bounds such as M_{1+r}(n+m) <= 4 M_1(m) M_r(n), M_1(n+1) <= (2 + eps_n) M_1(n), and
      constructions of "the best known 1-identifying codes of certain lengths".
    - Charon-Cohen-Hudry-Lobstein, EJC 31 (2010), **Table 1 (r = 1)**, re-read on
      ScienceDirect in a browser, with the 112-word code printed in its Section 3.1.
    - Hudry-Junnila-Lobstein survey (arXiv:2402.08264v3, Section 3.3, read with alphaXiv): "For
      n >= 8, the smallest cardinalities of 1-IdCs remain unknown: the best known lower bounds
      follow by Theorem 3.6 and the best constructions have been given in [EJC 2010]"; for
      r >= 2 "the best known constructions are mainly due to [EJC 2010], although progress has
      also been made in [AAM 2009] and [DAM 2008]". It cites no newer table; for
      (r, <= l)-codes it names Dhanalakshmi-Durairajan (2019) for "incremental improvements".
    - Dhanalakshmi-Durairajan, Indian J. Pure Appl. Math. 50 (2019) 531-547, **full text**
      (insa.nic.in PDF): improves only M_5(23) (to 5230) and (2, <= l)-codes for l >= 6 at
      n >= 20; nothing for n <= 12.
    - Shinde-Mane, arXiv:2603.19031 (2026, read with alphaXiv): quotes Ranto 2011 only as
      "further investigations into binary r-identifying codes"; no values.
    - OpenAlex search_works "identifying codes binary hypercube upper bound construction",
      2011 onward: Dhanalakshmi-Durairajan (DMAA 2019), Herva-Laihonen-Lehtila (local codes,
      2024), an open-packing paper (2026); nothing new on M_r(n).
- **Sources (opened 2026-12-21 unless stated):**
  - I. Charon, G. Cohen, O. Hudry, A. Lobstein, "New identifying codes in the binary Hamming
    space", Eur. J. Combin. 31 (2010) 491-501, doi:10.1016/j.ejc.2009.03.032. Full HTML text
    with Tables 1-5 read on sciencedirect.com (open archive). **This is the newest table read.**
  - The same authors' code page, perso.telecom-paristech.fr/hudry/newIdentifyingNcube.html
    ("Last modified Nov 26 2009"), listing the best code of each table cell; codewords of ten
    cells were read and are used as known-good controls here.
  - I. Charon, G. Cohen, O. Hudry, A. Lobstein, "Discriminating and identifying codes in the
    binary Hamming space", arXiv:cs/0703066v1 (2007), Tables 2-5 (earlier, weaker table).
  - O. Hudry, V. Junnila, A. Lobstein, "On Iiro Honkala's contributions to identifying codes",
    Fund. Inform. 191 (2024) 165-196, arXiv:2402.08264v3, Section 3.3: the best constructions
    for r >= 2 are "mainly due to" the EJC 2010 paper, with progress in Exoo-Junnila-Laihonen-
    Ranto (AAM 2009) and Exoo-Laihonen-Ranto (DAM 2008); no newer small values.
  - V. Junnila, "On identifying and locating-dominating codes", PhD thesis, Univ. Turku, TUCS
    Dissertations (2011), Table 2.1 (lower bounds for r = 2, 3) and Section 2.6; for upper
    bounds it refers to the EJC 2010 paper. Its new constructions (e.g. M_4(n) <= 38 M_3(n-7))
    only matter for long codes.
  - G. Exoo, V. Junnila, T. Laihonen, S. Ranto, "Upper bounds for binary identifying codes",
    Adv. Appl. Math. 42 (2009) 277-289, doi:10.1016/j.aam.2008.06.004: abstract and reference
    list only (ScienceDirect page); its results are product bounds such as
    M_{1+r}(n+m) <= 4 M_1(m) M_r(n) and r = 1 constructions, which do not reach n <= 11 for
    r >= 2 below the EJC 2010 values.
  - S. Ranto, "On binary linear r-identifying codes", Des. Codes Cryptogr. 60 (2011) 81-89,
    doi:10.1007/s10623-010-9418-4: read in full on 2026-12-23 (abstract only before that); see the
    recheck of that date below.
  - S. Ranto, PhD thesis (TUCS Dissertations 86, 2007), Table 3.1 (r = 1, 2) and Chapter 6
    (linear 1-identifying codes only); superseded by the EJC 2010 tables.
  - R. Dhanalakshmi, C. Durairajan, "Constructions of r-identifying codes and (r, <= l)-
    identifying codes", Indian J. Pure Appl. Math. 50 (2019) 531-547: abstract (improves
    M_5(23) only). "r-Identifying codes in binary Hamming space, q-ary Lee space and incomplete
    hypercube", Discrete Math. Algorithms Appl. 11 (2019) 1950027: abstract only (OpenAlex);
    monotonicity, Lee spaces and incomplete hypercubes, no binary tables mentioned.
  - Not opened: Exoo-Laihonen-Ranto, DAM 156 (2008) 2250-2263 and IEEE IT 53 (2007) (r = 1, 2;
    the EJC 2010 Table 2 already lists their r = 2 values as "previous"); Exoo-Junnila-
    Laihonen-Ranto, EJC 31 (2010) 813-827 (lower bounds and (r, <= 2)-codes per its abstract).
- **What is known:** EJC 2010 Table 1 (r = 1; lower bound from Karpovsky-Chakrabarty-Levitin
  Th. 3 / Blass-Honkala-Litsyn, upper bound new in 2010 unless marked; previous bound in
  brackets): M_1(8) in [56, 61] (62), M_1(9) in [101, 112] (114), M_1(10) in [183, 208] (214),
  M_1(11) in [337, 352] (no new value; 352 from Exoo-Laihonen-Ranto, IEEE IT 2007),
  M_1(12) in [623, 684] (696). The 2024 survey still names these 2010 codes as the best known.
  EJC 2010 Tables 2-5 (upper bounds; lower bounds in parentheses):

  | n | r = 2 | r = 3 | r = 4 | r = 5 |
  |---|---|---|---|---|
  | 6 | 8 (exact) | 7 (exact) | 18 (exact) | 63 (exact, M_{n-1}(n) = 2^n - 1) |
  | 7 | 14 (exact) | 8 (exact) | 14 (13) | 32 (31) |
  | 8 | 21 (17) | 13 (10) | 13 (9) | 21 (19) |
  | 9 | 32 (26; 27 in Junnila 2011) | 17 (13) | 14 (10) | 17 (12) |
  | 10 | 57 (41; 43 in Junnila 2011) | 25 (18) | 16 (12) | 16 (11) |
  | 11 | 100 (67; 71 in Junnila 2011) | 36 (25) | 20 (15) | 17 (12) |

  For r = 5 the entries at n = 7..10 and r = 4 at n = 7, 8 come from the symmetry
  M_max{r,n-r-1}(n) <= M_min{r,n-r-1}(n) <= M_max{r,n-r-1}(n) + 1 (EJC 2010, eq. (1)).
- **Verdict:** open (upper and lower bounds differ in every cell with n >= 8). The 2010 table
  is the newest one read for codes in general; Ranto (DCC 2011) improves some of its cells with
  linear codes (recheck of 2026-12-23 below), none of them one of the four cells claimed here.
  This problem adds explicit codes for every cell (reproductions of the table where not
  better) and, where a code beats both the 2010 table and every linear code, an improved bound.
  The second-session recheck (2026-12-21) found no newer table for r = 1 or r >= 2 in the
  sources it could open; the 2024 survey still cites the 2010 codes as the best known.

### Literature recheck 2026-12-23 (Ranto 2011 read in full)

Copy supplied by Ryan and kept outside this repository. Table 1 (p. 87) lists the least dimension
k_r[n] of a linear r-identifying code of length n, so 2^k words; a star marks an improvement on the
2010 table. Table 2 (pp. 88-89) prints parity-check matrices.

| cell here | Ranto, linear code | in one step from it | this problem |
|---|---|---|---|
| M_2(11) | k = 7: 128 words | 127 without one word | 96 |
| M_2(12) | k = 8: 256 words | 255 | 176 |
| M_4(9) | k = 4: 16 words | 15 (checked) | 13 |
| M_5(11) | k = 5: 32 words | 31 (checked) | 16 |

- **None of the four bounds is matched or beaten**, by the table, by removing a word, or by Theorem 7
  (k_r[n] = k_{n-r-1}[n]), Theorem 10 (length and dimension + 1), Theorem 11 (length 2n + 1), Theorem 12
  and Theorem 15 (products and sums for r = 2).
- **Already in Table 1:** M_3(9) <= 16, M_5(9) <= 16, M_3(12) <= 64 and M_4(12) <= 32 (all starred), and
  linear [10,4] codes for r = 4 and r = 5. They are reproductions here, no longer "likely" ones.
- **Also already there:** that no linear [11,4] code is 5-identifying (marked as an exhaustive
  search), no [9,3] code is 4-identifying (Theorem 8), and no [11,6] or [12,7] code is 2-identifying (the
  lower bound of Theorem 5).
- **Theorem 16 (p. 89)** states M_3(15) <= 254, M_4(14) <= 63, M_5(9) <= 15, M_5(10) <= 15 and
  M_5(15) <= 62, got by removing a word from a linear code. (The page prints "M_5(9) <= 150 (17)", a
  misprint: 17 is the old value.) So 16 for M_5(9) and M_5(10) is above a published statement. **The two
  values 15 could not be reproduced:** no code is printed for them, and an exhaustive search over all
  linear [9,4] and [10,4] codes (150 and 175 are 5-identifying) finds none that stays 5-identifying
  without one word (docs/review-d/literature_2026_12_23.c). They are quoted here as stated, not checked.
- The codes of Table 2 for n = 9 to 12 were rebuilt and are identifying. The row r = 3, n = 12 prints
  seven columns for dimension 6; the code works when the last one is left out
  (docs/review-d/literature_2026_12_23.py).

Still not read: Dhanalakshmi-Durairajan (DMAA 2019) and the 2020 survey chapter of Lobstein, Hudry and
Charon. MathSciNet was not searched. No independent novelty review has passed.

### Lengthening check 2026-12-23: does M_5(11) <= 16 follow from M_5(10) <= 15?

The owner asked whether M_5(11) <= 16 follows in one step from Ranto's stated M_5(10) <= 15 (Theorem
16) by a published lengthening result. **It does not, by any result read.** Every rule found that
goes from length 10 to length 11 at least doubles the code, so a 15-word code gives 30 or more words.

- Charon, Cohen, Hudry, Lobstein, arXiv:cs/0703066v1 (2007), read in full on 2026-12-23 (alphaXiv).
  Theorem 5 (constructions C1 and C2) lengthens an (r, n) code C to an (r, n + p) code
  (C + F^p) u (Y + ...), which has at least 2^p |C| words; Theorem 6 does the same while also raising
  the radius. Remark 2: C + F^p alone works once p >= r + 1. Their open problem asks whether even
  M_r(n + r) <= 2^r M_r(n) holds. Corollary 3, D_{2p+1}(n + 1) = M_{2p+1}(n), turns M_5(10) <= 15
  into D_5(11) <= 15 for discriminating codes; it says nothing about M_5(11), which equals D_5(12).
  Inequality (3) compares radii r and n - r - 1 at one length; at n = 11 the radius 5 is its own
  mirror.
- V. Junnila, PhD thesis (TUCS Dissertations 137, 2011), Sections 2.1 and 2.3 to 2.6, read on
  2026-12-23 (alphaXiv). Theorem 2.3.3 (the product bounds of Exoo, Junnila, Laihonen and Ranto,
  AAM 42 (2009)) bounds M_{r+t}(n + m) with t >= 1 by a t-identifying code of length m, which needs
  m >= t + 1 >= 2, so it cannot add one coordinate. Theorem 2.5.1, M_1(n + 1) <= (2 + 1/(n + 1)) M_1(n),
  is for r = 1 only. Theorems 2.6.1 and 2.6.5 are direct sums and also multiply.
- Hudry, Junnila, Lobstein, arXiv:2402.08264v3 (2024), Section 3.4, read on 2026-12-23: whether
  M_r(n) <= M_r(n + 1) holds for r >= 2 and large n is open, with "no progress"; even
  M_1(n + 1) <= 2 M_1(n) is open. Monotonicity would in any case bound M_5(11) from below, not above.

So the 16-word code is not a one-step consequence of the stated 15-word codes in these sources; the
smallest size a rule read gives from M_5(10) <= 15 is 30. Not opened for this question:
Exoo-Laihonen-Ranto (IEEE IT 53 (2007), DAM 156 (2008)) and the AAM 2009 paper itself (abstract only;
its bounds were read in Junnila's thesis). ScienceDirect now shows a bot check, which was not worked
around. MathSciNet was not searched.

## Target screen

- **Why this target:** finite cases in a published table (Tables 2-5 of EJC 2010) that has not
  been updated for small n in the papers read; an obscure but well-defined set of cells.
- **Best known and the gap:** the table above; e.g. 10 <= M_4(9) <= 14, 12 <= M_5(11) <= 17.
- **What would count:** an explicit r-identifying code smaller than the 2010 entry in any cell,
  not matched by a linear code (Ranto 2011); reproductions of the
  table values are recorded as reproductions. Lower bounds are out of scope.
- **First attack:** simulated annealing over K-subsets with an incremental cost (number of
  uncovered words plus colliding pairs of identifying sets, tracked by hashing each I_r(C; x)),
  started from random codes; plus an exhaustive search over linear codes of dimension k for
  n <= 12 to see which cells linear codes reach.

## Plan

`search.c` (annealing) and `linear.c` (exhaustive over generator matrices up to column
multiset) write codes; `search.py` drives them and writes `result.json`. `verify.py` re-checks
each recorded code by computing I_r(C; x) for every x in F^n as a frozenset and checking
nonemptiness and pairwise distinctness, with integers only, and checks the recorded comparison
with the 2010 table. Lean is not used.
