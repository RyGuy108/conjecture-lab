# m-bipartite Ramsey numbers BR_m(K_{s,s}, K_{t,t})

- **Field:** combinatorics
- **Source:** Z. Bi, G. Chartrand, P. Zhang, "Another view of bipartite Ramsey numbers",
  Discuss. Math. Graph Theory 38 (2018) 587-605, doi:10.7151/dmgt.2034; the K_{3,3} case from
  their "A new view of bipartite Ramsey numbers", J. Combin. Math. Combin. Comput. 108 (2019)
  193-203; later values by Y. Rowshan (arXiv:2201.12844, 2202.04921, 2202.09645, 2202.13167).
- **Added:** 2026-12-21

## Statement

For positive integers m, n, s, t, a *good* colouring of K_{m,n} for (s, t) is a colouring
of its m*n edges red and blue with no red K_{s,s} and no blue K_{t,t}. Here a copy of
K_{k,k} is a choice of k vertices on the m-side and k vertices on the n-side whose k^2 edges
all have the given colour (since both graphs are balanced, the side a copy sits on does not
matter). Say K_{m,n} is *forced* if it has no good colouring.

Forcing is monotone: if K_{m,n} is forced and m' >= m, n' >= n, then K_{m',n'} is forced
(a good colouring of K_{m',n'} restricts to one of K_{m,n}). It is also symmetric in m and n,
because the definition of a good colouring treats the two sides alike.

**Definition (convention used here).** BR_m(K_{s,s}, K_{t,t}) is the least n >= 1 such that
K_{m,n} is forced, or "does not exist" if there is none. Bi-Chartrand-Zhang additionally
require n >= m (their BR_s is the least t >= s); the two conventions agree whenever the value
is at least m, which holds for every value this problem claims (each is checked in
RESULT.md). Rowshan's papers use the least n without the n >= m condition.

By monotonicity, BR_m = n is equivalent to: K_{m,n} is forced and K_{m,n-1} is not; and
BR_m is non-increasing in m.

**Questions.** (1) Reproduce the published values listed below by SAT with checked proofs.
(2) Determine BR_m(K_{3,3}, K_{3,3}) for m = 9, ..., 16 (the range where the value is still
above the balanced number BR(K_{3,3}, K_{3,3}) = 17). (3) Extend BR_m(K_{2,2}, K_{5,5}) and
BR_m(K_{2,2}, K_{6,6}) to m >= 9 and compute small cases of BR_m(K_{3,3}, K_{4,4}).

No Lean challenge: the claims are finite computations, checked by verify scripts.

## Literature check

- **Searches (2026-12-21):** alphaXiv search "m-bipartite Ramsey number BR_m K_{3,3}"
  (found arXiv:2202.09645, 2202.13167, 2202.04921, nothing newer on these numbers); web search
  '"m-bipartite Ramsey number" BR_m(K_{3,3},K_{3,3})' (the four Rowshan papers, the DMGT
  pages); web search for Chartrand-Zhang "New directions in Ramsey theory" (found the DML
  pdf); OpenAlex keyword search '"bipartite Ramsey" s-bipartite OR m-bipartite' since 2018
  (30 results read: Bi-Olejniczak-Zhang 2018, 2019; Wan-Li-Deng 2019; Yang-Wu-Deng 2020;
  Rowshan 2022-2024; Google DeepMind's Lean formalization of arXiv:2202.13167); OpenAlex
  citations of doi:10.7151/dmgt.2034 (8 works) and of doi:10.7151/dmgt.2477 (2 works), none
  with K_{3,3} values for s >= 9; GitHub code search "bipartite Ramsey" "K_{3,3}" and
  "mBipartiteRamseyNumber" (only the DeepMind formalization and unrelated asymptotic notes);
  GitHub repo search "bipartite ramsey" (an ILP Zarankiewicz thesis project, Lean4Human
  asymptotic notes). Not reachable from here: zbMATH reviews and combinatorialpress.com
  PDFs (proxy refused), DataCite API (proxy refused), the Yang-Wu-Deng PDF (proxy refused).
  Leaps in Bounds and zerothesis.com not searched (no bipartite Ramsey section known; the
  bounds here are of a different kind).
- **Searches (2026-12-24), for BR_8(K_{3,3}, K_{4,4}) and the (K_{2,2}, K_{5,5}) row, m >= 9:**
  - Read in full: Harary-Harborth-Mengersen 1981; Irving 1978; Collins et al., arXiv:1604.01257; Tan,
    arXiv:2203.02283v2; Davies-Gill-Horsley, arXiv:2411.18842v1; Rowshan, arXiv:2202.09645v2. In part:
    DS1 revision 18 (bipartite Ramsey numbers "are not covered in this survey", Section 3.3).
    None states a value or bound for BR_8(K_{3,3}, K_{4,4}), or for the (K_{2,2}, K_{5,5}) row at m = 9..15.
  - A. Canli, github.com/arhancanli/quantavane-zarankiewicz-ramsey-cells (read 2026-12-24, "not yet peer
    reviewed"): z(8,n;4,4) <= 4n + 36. With at most 2 columns per red triple this gives
    BR_8(K_{3,3}, K_{4,4}) <= 56 (every column weight 3 max(0, 4-r) + C(r,3) is at least 4, total at most 220).
  - Queries: web search (`"bipartite Ramsey" exact values 2025 2026 "K_{3,3}" "K_{4,4}" m-bipartite OR
    s-bipartite`, and about ten more); alphaXiv on small bipartite Ramsey and Zarankiewicz numbers since
    2025-10; OpenAlex title/abstract "bipartite Ramsey" (152 works, titles read) and the works citing Irving
    1978 and Harary-Harborth-Mengersen 1981; DataCite "bipartite Ramsey" (27 records, list cut short);
    GitHub code and repositories (`"bipartite Ramsey" "K_{4,4}" "K_{3,3}"`, `"K_{8,57}"`, `"K_{10,21}"`,
    `"K_{13,17}"`, ...); home pages of Leaps in Bounds and zerothesis.com. No value found.
  - **Not read, each could hold these values:** H.-M. Nitzschke, "Verallgemeinerte bipartite Ramsey-Zahlen",
    dissertation, TU Braunschweig 1984 (zbMATH 4014762; found through OpenAlex and the Mathematics Genealogy
    Project; the first source to get); Goddard-Henning-Oellermann 2000 (abstract only); Hattingh-Henning
    1998; Beineke-Schwenk 1976; Longani 2003; Wang-Zhang 2026, doi:10.1007/s10255-026-0114-1.
    After the search below five of these six are still unread, Wang-Zhang but for its zbMATH review (extremal numbers, no Ramsey value named).
  - By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): the 12 works citing Bi, Chartrand and Zhang (2018)
    in Google Scholar; keyword searches there, in MathSciNet (MR3774134), Zenodo and GitHub. BR_m(K_{2,2}, K_{5,5}) for m >= 9 and
    BR_m(K_{3,3}, K_{4,4}) for m = 7, 8 not found. The zbMATH review of Nitzschke's dissertation speaks of hosts K_{p,p} only.
    It read Goddard-Henning-Oellermann 2000 in full: square hosts only, 16 <= b(2,5) <= 19 (Theorem 5, p. 90) and b(3,4) <= 29
    (Table 4, p. 91), no value for a rectangular host.
    Not searched (access refused): OEIS search.
- **Sources:**
  - Z. Bi, G. Chartrand, P. Zhang, DMGT 38 (2018) 587-605, doi:10.7151/dmgt.2034: abstract read
    2026-12-21 (geodesic.mathdoc.fr page); values via the survey below.
  - Z. Bi, G. Chartrand, P. Zhang, "A new view of bipartite Ramsey numbers", JCMCC 108 (2019)
    193-203: abstract read 2026-12-21 (combinatorialpress.com page); PDF not readable.
  - G. Chartrand, P. Zhang, "New directions in Ramsey theory", Discrete Math. Lett. 6 (2021)
    84-96, doi:10.47443/dml.2021.s110: opened 2026-12-21 (Section 6, Theorems 6.3-6.6 and
    references [6]-[9], [32]).
  - D. Olejniczak, "Variations in Ramsey Theory", PhD dissertation, Western Michigan
    University 2019: opened 2026-12-21 (Theorem 3.1.2 and the remark after it).
  - Y. Rowshan, M. Gholami, arXiv:2201.12844 (2022): read in full 2026-12-21.
  - Y. Rowshan, arXiv:2202.04921 (2022), DMGT 44 (2024) 893-911, doi:10.7151/dmgt.2477: read in
    full 2026-12-21.
  - Y. Rowshan, arXiv:2202.09645v2 (2023): read in full 2026-12-21.
  - Y. Rowshan, arXiv:2202.13167 (2022), Contrib. Math. (2022), doi:10.47443/cm.2022.011: read
    in full 2026-12-21.
  - C. Wan, S. Li, F. Deng, "The s-bipartite Ramsey numbers involving K_{2,3} and K_{3,3}",
    JCMCC 109 (2019) 275-285: abstract read 2026-12-21 (ILP with Gurobi; values of
    BR_s(K_{2,3}, K_{3,3}) for all s; no K_{3,3} vs K_{3,3}).
  - H. Yang, P. Wu, F. Deng, "More results on the s-bipartite Ramsey numbers" (in Chinese),
    J. Guangzhou Univ. (Nat. Sci.) 19(5) (2020) 1-4: only the metadata abstract read
    2026-12-21 (a new ILP model, "55 new exact values"); the paper itself could not be opened,
    so which graph pairs it covers is unknown.
  - Google DeepMind, Lean 4 formalization of arXiv:2202.13167 (formal-papers-2022): README
    lines seen via GitHub code search 2026-12-21 (formalizes the m <= 8 values above and
    proves BR_9(K_{2,2}, K_{6,6}) <= 43).
  - A. F. Collins, A. W. N. Riasanovsky, J. C. Wallace, S. Radziszowski, "Zarankiewicz numbers
    and bipartite Ramsey numbers", J. Algorithms Comput. 47 (2016) 63-78: not opened; cited by
    Rowshan for BR(K_{2,2}, K_{5,5}) = 17 and Zarankiewicz bounds.
- **What is known:** BR_m(K_{2,2}, K_{3,3}) = 15, 12, 12, 9, 9 for m = 4..8 and m for
  m >= 9 (Bi-Chartrand-Zhang 2018; Rowshan-Gholami). BR_m(K_{3,3}, K_{3,3}) = 41, 41, 29, 29
  for m = 5..8, does not exist for m <= 4 (Bi-Chartrand-Zhang 2019; more generally
  BR_{2r-1}(K_{r,r}) = BR_{2r}(K_{r,r}) = (2r-2) C(2r-1, r) + 1); for m >= 9 only
  17 <= BR_10(K_{3,3}, K_{3,3}) <= 23 is stated, with the conjecture BR_9 = BR_10
  (Olejniczak 2019, Theorem 3.1.2 and remark; JCMCC 108 abstract); the 2021 survey says only
  partial results are known for F = H = K_{3,3}. BR(K_{3,3}, K_{3,3}) = 17 (Beineke-Schwenk
  1976, via Olejniczak). BR_m(K_{2,2}, K_{4,4}) = 26, 22, 22, 16 for m = 5..8 and 14 for
  m = 9..13 (Rowshan, DMGT 2024). BR_m(K_{2,2}, K_{5,5}) = 40, 30, 30 for m = 6..8, does not
  exist for m <= 5 (Rowshan 2023); BR(K_{2,2}, K_{5,5}) = 17 (Collins et al., via Rowshan).
  BR_7(K_{2,2}, K_{6,6}) = 57, BR_8 = 45, does not exist for m <= 6 (Rowshan 2022);
  BR_9(K_{2,2}, K_{6,6}) <= 43 (DeepMind formalization).
- **Verdict:** partly settled. BR_m(K_{3,3}, K_{3,3}) for 9 <= m <= 16, BR_m(K_{2,2}, K_{5,5})
  for 9 <= m <= 16 and BR_m(K_{2,2}, K_{6,6}) for m >= 9 are open in every source read; the
  one unread source (Yang-Wu-Deng 2020) might contain some of them, so that paper is
  named as unchecked. The published rows are reproductions. Corrected on 2026-12-22: the
  K_{3,3} values for 9 <= m <= 16 were published by Harary, Harborth and Mengersen, Glasgow
  Math. J. 22 (1981), Theorem 6 (RESULT.md, Review), so they are not open.

## Target screen

- **Why this target:** a finite, obscure family with a stated open case (BR_10(K_{3,3}) between
  17 and 23, and the conjecture BR_9 = BR_10), small enough for SAT; the published K_{2,2}
  rows give controls for the encoding.
- **Best known and the gap:** 17 <= BR_10(K_{3,3}, K_{3,3}) <= 23; nothing stated for
  m = 9, 11..16. For K_{2,2} vs K_{5,5}, nothing for m >= 9 beyond 17 <= BR_m <= 30; for
  K_{2,2} vs K_{6,6}, only BR_9 <= 43.
- **What would count:** exact values BR_m(K_{3,3}, K_{3,3}) for m = 9..16, each with a
  recorded witness colouring (lower bound) and an UNSAT certificate (upper bound). Partial:
  any subset of those, or bounds; the same for the K_{2,2} rows.
- **First attack:** CaDiCaL on the direct CNF (one clause per copy) with double-lex symmetry
  breaking on the 0/1 matrix; the screen already shows K_{9,22} good and K_{9,23} forced in
  under a minute.

## Plan

- Encoding: 0/1 matrix x(a, b) (1 = red); clauses forbid each monochromatic copy, directly
  (one clause per pair of k-subsets) or, for large k, by counting: for each k-subset A of
  rows an auxiliary y(A, b) >= AND of the colour on A x {b}, and at most k-1 of the y(A, b)
  true (sequential counter). Double-lex symmetry breaking (rows and columns of the matrix
  each lexicographically non-decreasing), valid because the group S_m x S_n permuting rows
  and columns maps good colourings to good colourings and every orbit has a doubly
  lex-ordered member (Lubiw 1987; Flener et al. 2002).
- Lower bounds: result.json holds explicit colourings; verify.py checks every k x k
  submatrix directly.
- Upper bounds: unsat.json records the CNF hash and LRAT proof hash; verify_unsat.py rebuilds
  the CNF with its own code. The LRAT proofs are checked with drat-trim's lrat-check (an
  established checker; drat_trim_lrat_check.log) and with this repo's own lrat_check.c.
