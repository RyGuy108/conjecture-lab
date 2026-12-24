# Shortest k-subset superstrings (P_k^n-covers): open entries of the Weissenfels-Iurlano-Raidl table

- **Field:** math
- **Source:** A. Weissenfels, E. Iurlano, G. R. Raidl, "Superstrings of Uniform-Cardinality Set
  Systems via the Generalized Traveling Salesperson Problem", accepted for EUROCAST 2026, preprint
  version of June 10, 2026, https://www.ac.tuwien.ac.at/files/pub/weissenfels_iurlano_raidl_26.pdf
  (Table 1 and Proposition 1).
- **Added:** 2026-12-17

## Statement

Let [n] = {0, ..., n-1} and 1 <= k <= n. A string s = s_1 ... s_L over [n] is a **P_k^n-cover**
if for every k-subset A of [n] there is a position p with {s_p, ..., s_{p+k-1}} = A. Since
|A| = k, such a window has k distinct symbols. Let m(n,k) be the least L for which a P_k^n-cover
of length L exists.

Task: for the pairs (n,k) that Table 1 of the source leaves open (incumbent above the lower
bound), find covers as short as possible, and where a cover meets a valid lower bound, record
m(n,k) exactly. No Lean challenge.

Two lower bounds are used:

- **Trivial bound:** L >= C(n,k) + k - 1, since a cover has L - k + 1 windows and each window
  covers at most one k-subset. Equality holds exactly when the cover is a universal cycle (every
  window a distinct k-subset, read cyclically) cut open and extended by its first k - 1 symbols.
- **beta (Proposition 1 of the source):**
  beta(n,k) = k + (n-k) * ceil(C(n,k)/n) + sum_{i=1..k} ceil(C(n,k)/n - i/k).
  Our own derivation, written out in RESULT.md, re-proves it by counting window incidences of
  each letter (the first window of a shortest cover is injective; the letter in position i <= k
  lies in at most i windows, every other occurrence in at most k; each letter lies in
  C(n-1,k-1) = k C(n,k)/n subsets, each needing its own window).

## Literature check

- **Searches (2026-12-17):**
  - Web: "Weissenfels Iurlano Raidl superstrings uniform-cardinality set systems generalized
    traveling salesperson" (found the preprint and a second copy weissenfels-26.pdf with the same
    title, date and table; no journal version found); "... EUROCAST 2026 Lecture Notes in Computer
    Science journal version k-subsets" (nothing newer); "universal cycles 5-subsets explicit Jackson
    computer search k-subsets ucycle" (Dębski-Lonc 2016, Jackson 1993, Rudoy arXiv:1209.4662,
    Campbell-Janik-Jones-Sawada arXiv:2603.11954, near-universal cycles arXiv:0809.3725; none lists
    explicit cycles for k = 4 or 5 at these n); '"k-subset" superstring shortest cover consecutive
    distinct symbols 2026' (only the WIR preprint is on topic; arXiv:2602.19408 opened, it is about
    k-mer spectrum-preserving string sets, unrelated); "Lonc superstrings k-subsets shortest string"
    (nothing new).
  - Zenodo/DataCite: "zenodo universal cycle k-subsets superstring P_k^n cover dataset" (no
    deposit found).
  - GitHub: `gh search repos "universal cycle subsets"`, `"k-subset ucycle"`, `"superstring
    subsets GTSP"`: only Christoph-TU/k-subset-ucycles (Julia, packings/coverings after Lonc et al.,
    Lonc-Pszczoła, Dębski-Lonc; README opened 2026-12-17: no table of lengths, no explicit cycles
    for k = 4, 5, 6, no link to WIR). Code search also found facebookresearch/atlas-lean roadmap
    pages stating the Chung-Diaconis-Graham conjecture (no data).
  - Leaps in Bounds registry (github.com/daniel-munro/leaps-in-bounds, page opened 2026-12-17):
    families include superpermutations but nothing on universal cycles, subset superstrings or
    k-subsets.
  - debruijnsequence.org/db/subset (Sawada's site, opened 2026-12-17): standard-representation
    ucycles "known to exist for k = 3 and k = 4", code `standard34.c`; no k = 5 or 6 cycles, no
    superstring lengths.
  - OEIS: not reachable from this machine (proxy refuses oeis.org); not searched.
  - V3R1T4S target bank: not searched (no access route found from here).
- **Sources (all opened 2026-12-17 unless stated):**
  - Weissenfels, Iurlano, Raidl (above): definition, Lemma 1 (a shortest cover has injective
    length-k prefix and suffix), Proposition 1 (beta), Theorem 2 (beta >= max(C(n,k)+k-1,
    n ceil(C(n,k)/n))), Table 1 (GLNS incumbents and beta), Conjecture 1. Read through a web
    fetch of the PDF; the PDF itself could not be downloaded here.
  - M. Dębski, Z. Lonc, "Universal cycle packings and coverings for k-subsets of an n-set",
    Graphs Combin. 32(6) (2016) 2323-2337, doi:10.1007/s00373-016-1727-6 (introduction): k = 3 by
    Jackson (1993); k = 4 (n = 2 mod 8, n >= 10) and k = 5 (5 does not divide n, n >= 8) by
    Jackson, unpublished and computer-aided; Rudoy later proved the k = 4 case by induction; k = 6
    open when gcd(n,6) > 1; k >= 7 open. Read in full on 2026-12-23: "open" there is about the
    conjecture for large n, not about single pairs (recheck of that date below).
  - B. W. Jackson, "Universal cycles of k-subsets and k-permutations", Discrete Math. 117 (1993)
    141-150 (read in full 2026-12-23, recheck of that date below).
  - G. Hurlbert, "On universal cycles for k-subsets of an n-set", SIAM J. Discrete Math. 7 (1994)
    598-604 (read in full 2026-12-23, recheck of that date below): p. 604 reports eight cycles that
    Jackson found by computer, among them (10,6), (11,6), (10,7) and (11,8); none is printed.
  - S. Glock, F. Joos, D. Kühn, D. Osthus, "Euler tours in hypergraphs", Combinatorica 40 (2020)
    679-690 (repeating WIR's citation): ucycles exist for fixed k and all large n with
    n | C(n,k); no explicit n_0.
  - Christoph-TU/k-subset-ucycles (GitHub, README read 2026-12-17).
- **What is known:** Table 1 of WIR gives m(n,k) exactly for (8,3)=58, (8,4)=74, (9,3)=90,
  (10,3)=122, (11,3)=167, (12,3)=228 and leaves open (incumbent / beta): (8,5) 65/60, (8,6) 38/34,
  (9,4) 136/129, (9,5) 144/130, (9,6) 102/91, (10,4) 229/213, (10,5) 294/260, (10,6) 256/215,
  (11,4) 359/333, (11,5) 535/466, (12,4) 549/504, (12,5) 930/796, (13,3) 296/288 (the text notes
  288 from Jackson's ucycle), (13,4) 790/718, (13,5) 1498/1291. Ucycles exist (hence
  m = C(n,k) + k - 1) whenever the existence results above apply, but we found no published
  explicit cycles for k = 5 or for k = 4 at these n, and no published value for the entries with
  no ucycle ((8,6), (9,6), (10,5), (12,4): there n does not divide C(n,k)).
- **Verdict:** partly settled. Entries where a ucycle exists are settled in principle by
  existence theorems (some unpublished) but have no recorded witness and the table lists them as
  open; explicit checked covers of length C(n,k)+k-1 close them (a correction of the table plus
  witnesses, not new mathematics). The no-ucycle entries are genuinely open; any cover shorter
  than the table's incumbent improves that table, and one of length beta settles the entry.
  Updated 2026-12-23 (last recheck below): for every pair with a universal cycle here except (12,6),
  existence was proved or reported before; nothing here is called new.

### Literature recheck 2026-12-19

Missed source: C. Weissenfels, master's thesis, TU Wien, Aug 2026
(ac.tuwien.ac.at/files/pub/weissenfels_26.pdf). Its Table 4 proves m(8,5) = 60 and m(8,6) = 37
by exhaustive search (strings given), so those are not new here; it gives a cover of length 93
for (9,6), beating our 98; and its Table 7 has 265 for (10,5) and 509 for (12,4), so our 264
and 508 improve the thesis by one each, not the WIR table's 294 and 549. Every other entry we
claim (Table 7: 131, 134, 217, 225, 342, 484, 821, 295, 733, 1336) is still beaten by our exact
covers. The thesis's printed strings were re-checked to cover every subset. Not read:
Tabatabai's 2018 TU Graz thesis and Lonc-Traczyk-Truszczynski 1983 (not read; exact values as
reported by Weissenfels, Iurlano and Raidl 2026, p. 11). verify.py still compares
against WIR Table 1.

Also (second recheck the same day): the Weissenfels-Iurlano-Raidl paper (p. 11) says that the optimum is
C(n,3)+2 for 3 not dividing n and C(n,4)+3 for odd n != 7. So (13,3), (9,4), (11,4), (13,4) are
known values; the six others claimed here are not covered by it. (Updated 2026-12-23: the paper
reports these values from Lonc, Traczyk and Truszczynski 1983 (p. 11, Remark 3), which is not read.
The four values are also theorems of Jackson 1993, read in full, and are credited to him below.)

### Literature recheck 2026-12-21 (existence of universal cycles; entries beyond the WIR table)

Searches (2026-12-21): web (tinyfish search) for Hurlbert's 1994 abstract; "Rudoy inductive
approach universal cycles k-subsets"; "Lanius universal cycles k-subsets Wellesley";
'"universal cycles" k-subsets "k = n-3" OR "(n-3)-subsets"'; '"universal cycle" "7-subsets" OR
"8-subsets" OR "6-subsets"'; alphaXiv discover_papers "universal cycles k-subsets" (found
arXiv:2603.11954, 2603.11934, 2610.26579; none uses the standard window representation for new
existence results); DataCite (via a fetch of api.datacite.org, queries '"universal cycle"
subsets' and '"universal cycles" k-subsets': only the thesis and arXiv items below, plus
Zenodo 10.5281/zenodo.24806705 and 24797020, which by title are about other objects); GitHub
`gh search repos "universal cycle"` (only Christoph-TU/k-subset-ucycles is on topic; seen
2026-12-17). Lanius's thesis page (repository.wellesley.edu/object/ir332) is behind a bot check
and was not read; Leaps in Bounds and zerothesis are not reachable from here.

Sources opened 2026-12-21:
- Y. Rudoy, "An inductive approach to constructing universal cycles on the k-subsets of [n]",
  Electron. J. Combin. 20(2) (2013) #P18, arXiv:1209.4662v2 (introduction and main theorem
  read): Jackson (1993) proved ucycles exist for k = 3, all n >= 8 with 3 not dividing n, and
  for k = 4, all odd n >= 9; Hurlbert (1994, Theorem 1.2 there): k in {3, 4, 6} and n
  "sufficiently large" and coprime to k; Jackson claims unpublished results finishing k = 4 and
  k = 5. Rudoy's main theorem: if ucycles exist for the 4-subsets of [18] and of [26], they exist
  for every n >= 18 with n = 2 mod 8 (so the n = 2 mod 8 case of k = 4 is, in print, conditional).
- B. Jackson, B. Stevens, G. Hurlbert, "Research problems on Gray codes and universal cycles",
  Discrete Math. 309 (2009) 5341-5348, Problem 476 (read from glennhurlbert.github.io): the CDG
  conjecture is known for k <= 5 and for k = 6 with gcd(n,6) = 1; Jackson's unpublished
  computer constructions cover k = 4, n = 2 mod 8, n >= 10, and k = 5, gcd(n,5) = 1, n >= 8;
  Stevens et al. (2002): no ucycle for k = n - 2, n > 3.
- C. Campbell, L. Janik-Jones, J. Sawada, arXiv:2603.11954 (Mar 2026): efficient ucycles for
  k-subsets in a *difference* representation, not the standard one used here; it repeats that
  standard-representation ucycles are known for k = 3, 4, 6 [Jac93, Hur94] and for large n by
  Glock-Joos-Kühn-Osthus (2020), and cites Lanius 2012 (honors thesis, not read).
- Hurlbert 1994, SIAM abstract page (epubs.siam.org): "Ucycles for k = 3, 4, 6 and large n
  relatively prime to k are exhibited". The explicit threshold for k = 6 was not read.
- A. Weissenfels, master's thesis, TU Wien (Aug 2026), doi:10.34726/hss.2026.138060, Table 7
  (beam-search lengths for all n = 8..16, k = 3..n-2) and Table 4 (IDDFS lower bounds), read
  through a text extraction of ac.tuwien.ac.at/files/pub/weissenfels_26.pdf; Section 3 cites only
  Jackson 1993 and Hurlbert 1994 for existence. Table 7 values used here: (10,7) 133 (bound
  126), (11,6) 485 (467), (11,7) 357 (336), (11,8) 185 (172), (12,6) 972 (929), (12,7) 842
  (798), (13,6) 1780 (1721), (13,7) 1819 (1722), (13,8) 1381 (1294), (13,9) 794 (723), (14,11)
  427 (374), (16,13) 702 (572); n = 16, k = 7..11 did not finish.

What this means for the claimed entries: (13,3) is covered by Jackson 1993 (published) and
(9,4), (11,4), (13,4) by Jackson 1993 as well; (10,4) and
the k = 5 entries by Jackson's unpublished computer work only; (10,6) by Jackson's computer cycle
credited in Hurlbert 1994. For the new entries: (11,6) has gcd(11,6) = 1, so Hurlbert 1994 may
cover its existence if his "sufficiently large" reaches n = 11 (not checked); (10,7) and (11,8)
have k >= 7 and k = n - 3, and we found no published existence result or explicit cycle for them
(Glock et al. 2020 give existence only for n large, with no explicit bound). Note k = n - 1 is
trivial (the cycle 0 1 ... n-1), so "k >= 7" is meant for k <= n - 3.

### Literature recheck 2026-12-21 (second pass: Rudoy k=4 base cases and open thesis Table 7 cases)

Searches (2026-12-21, web search):
- `"universal cycles" "18, 4" OR "26, 4" OR "Rudoy" "k-subsets"` -> returned Y. Rudoy, EJC 20(2) (2013) #P18 (arXiv:1209.4662), confirming his theorem is conditional on explicit ucycles for 4-subsets of [18] and [26].
- `"universal cycle" "4-subsets" "18" OR "26" "Rudoy" OR "Hurlbert" OR "Jackson"`, `"Universal cycles" "4-subsets" "18" "26" -Rudoy`, `"An inductive approach to constructing Universal Cycles" OR "1209.4662" cited OR "18" "26"` -> no later published paper found exhibiting explicit (18,4) or (26,4) universal cycles to close Rudoy's base cases.
- `"universal cycles" "k-subsets" "11, 7" OR "14, 11" OR "16, 13" OR "Weissenfels" OR "Glock"`, `"universal cycle" "k-subsets" "14, 11" OR "16, 13" OR "12, 7" OR "13, 7" OR "13, 8" OR "13, 9"`, `"universal cycle" "k-subsets" "n = 11" OR "n = 12" OR "n = 13" OR "n = 14" OR "n = 16" "7-subsets" OR "8-subsets" OR "9-subsets" OR "11-subsets" OR "13-subsets"` -> no published explicit universal cycles found for any of (11,7), (12,7), (13,6), (13,7), (13,8), (13,9), (14,11), (16,13) beyond asymptotic existence (Glock et al. 2020) and Hurlbert (1994) for k=6, gcd(n,6)=1, n sufficiently large.
- `"weissenfels_26.pdf" OR "10.34726/hss.2026.138060" "Table 7" OR "(14, 5)" OR "(14, 6)" OR "(14, 8)" OR "(15, 7)"` -> confirmed Weissenfels (TU Wien thesis, Aug 2026, doi:10.34726/hss.2026.138060) is the latest published benchmark table for P_k^n-covers.
- `"Hurlbert" "On universal cycles for k-subsets" "k = 6" "sufficiently large" OR "n >="` -> confirmed Hurlbert (1994) proves k=3,4,6 for sufficiently large n coprime to k; exact threshold for k=6 not available in abstract/summaries.

Verdict unchanged: (18,4) and (26,4) remain unpublished base cases of Rudoy's 2013 inductive theorem (Jackson claimed unpublished computer constructions for k=4, n=2 mod 8); (11,7), (12,7), (13,7), (13,8), (13,9), (14,11), (16,13), (14,6), (14,8), (15,7) have no published explicit ucycles or explicit-n existence results; (13,6) has gcd(13,6)=1 so Hurlbert 1994 may cover existence if his threshold reaches 13.

### Literature recheck 2026-12-23 (four papers read in full)

Copies supplied by Ryan and kept outside this repository. Pages are the printed ones.

- **Jackson 1993** (Discrete Math. 117, 141-150). Theorem 2.3 (p. 146): universal cycles for the
  3-subsets, all n >= 8 with 3 not dividing n; so (13,3). Theorem 2.6 (p. 149): 4-subsets, all odd
  n >= 9; so (9,4), (11,4), (13,4). Figure 4 (p. 145) prints an (8,3) cycle. k = 4 with n = 2 mod 8
  and k = 5 are left open (pp. 142, 149). Nothing on k >= 6.
- **Hurlbert 1994** (SIAM J. Discrete Math. 7, 598-604). Theorem 4 (p. 599): k = 3, 4, 6, n coprime
  to k and n >= n0(k); Lemma 8 (p. 602) gives n0(3) = 8, n0(4) = 9, n0(6) = 17, so the theorem
  reaches neither (11,6) nor (13,6). The last sentence before the references (p. 604) says that
  Jackson "has recently found by computer Ucycles" for (10,4), (8,5), (9,5), (10,6), (11,6), (10,7),
  (11,7) and (11,8) (personal communication, May 1993). No cycle is printed. **So existence, and with
  it the values m(10,7) = 126, m(11,8) = 172 and m(11,6) = 467, was reported in 1994**, and also
  m(11,7) = 336, for which this repository has no cycle. Neither (12,6) nor (18,4) is mentioned.
  Page 599 says that the counting condition fails whenever n is a multiple of k. That is not so for
  (12,6): C(11,5) = 462 = 6 * 77, and our recorded cycle is an example.
- **Lanius 2012** (M. Lanius, "Universal cycles for k-subsets of an n-set", honors thesis, Wellesley
  College; printed page = PDF page - 5). Theorem 2.88 (p. 48) turns a Steiner system S(k, k+1, n) with
  a suitable ordering into a universal cycle. Cycles are printed for (8,3) (pp. 6, 10), (9,2) (p. 49),
  (10,3) (p. 50) and **(11,4) (p. 51)**. The (8,3), (9,2) and (11,4) cycles were typed in and checked
  here (docs/review-d/literature_2026_12_23.py): every subset once. So a printed (11,4) cycle is older than ours. Lemma 2.14 (p. 16) excludes
  her method for (12,6), since 3 does not divide C(8,2). Nothing on (10,7), (11,8), (12,6), (18,4) or
  (11,6).
- **Dębski and Lonc 2016** (Graphs Combin. 32, 2323-2337).
  - On the 1983 paper of Lonc, Traczyk and Truszczyński (p. 2325): it considered, "in connection with
    database file organization", shortest non-cyclic sequences in which every k-subset of an n-set is a
    block of k consecutive terms, and one of its results, translated to cyclic coverings, is
    c(n,k) = C(n,k) + O(n^floor(k/2)) for fixed k. Page
    2336 adds that a method similar to the 1983 one gives c(n,n-2) <= 2 C(n,n-2) - n. No single pair
    (n,k) and no exact value is attributed to it.
  - On Jackson and Hurlbert (p. 2324): Jackson 1993 proved the Chung-Diaconis-Graham conjecture for
    k = 3 and constructed cycles for k = 4 and all odd n >= 9; Hurlbert 1994 has k = 3, 4, 6 for n
    large and coprime to k; Jackson's unpublished work, as reported by Jackson, Stevens and Hurlbert
    2009, settles k = 4 (n = 2 mod 8, n >= 10) and k = 5 (5 not dividing n, n >= 8) "with some aid of
    a computer". The eight pairs of Hurlbert's p. 604 are not mentioned.
  - Listed as open (p. 2324): the conjecture "for k >= 7, and for k = 6 when n and k are not
    relatively prime". These are families, and the conjecture is about large n. **No single pair is
    listed as open**, so the paper is no evidence that (10,7), (11,8) or (12,6) was unknown, and
    Hurlbert's p. 604 already has (10,6), (10,7) and (11,8). Of our pairs it covers (10,4), (18,4) and
    k = 5 by Jackson's unpublished work. It says nothing about (10,7), (11,8), (12,6) or m(11,6).
  - It says that Rudoy proved the case k = 4, n = 2 mod 8. Rudoy's theorem (read 2026-12-21) needs
    cycles for (18,4) and (26,4) first and starts at n = 18.
  - The packing of Curtis, Hines, Hurlbert and Moyer (2009), as described on p. 2326, contains
    exactly the "awesome" k-subsets. Counted here (same script): for (9,4) and (11,4) every subset is awesome, so
    the packing is already a universal cycle. Inequality (3) (p. 2327) comes from a string of length
    C(n,k) + (k-1)(s+1), with s the number of other subsets; for (10,5), s = 2 and it gives 264, the
    length of our string. For all other recorded pairs it is longer than ours (615 for (12,4)).

**Still not read:** Z. Lonc, T. Traczyk, M. Truszczyński, "Optimal f-graphs for the family of all
k-subsets of an n-set", Data Base File Organization, 1983, pp. 247-270 (not read; exact values as reported
by Weissenfels, Iurlano and Raidl 2026, p. 11, Remark 3: C(n,3) + 2 when 3 does not divide n, with no range
of n stated, and C(n,4) + 3 for odd n != 7). Dębski and Lonc 2016 (p. 2325) report only an asymptotic length
from it. The four pairs of the note of 2026-12-19 are also covered by Jackson 1993, which was read, and are
credited to Jackson. Also not read:
Lipski 1978, Chung-Diaconis-Graham 1992, Stevens et al. 2002, Jackson's unpublished work. MathSciNet,
zbMATH and Google Scholar were not searched. While the 1983 paper is unread, nothing here is called new.

**Effect on the claims:** no earlier source remains found only for the universal cycle for (12,6), with
m(12,6) = 929, and for a printed (18,4) cycle. (10,7), (11,8) and m(11,6) = 467 leave that list: they
were reported in 1994, and what this repository adds is a printed, checked cycle for each.

## Target screen

- **Why this target:** a 2026 table with explicit open entries, small finite instances, exact
  and fast verification; an obscure variant of the universal-cycle problem.
- **Best known and the gap:** Table 1 above (GLNS heuristic incumbents vs beta).
- **What would count:** for each open entry, a checked cover of length L, stated as "equals
  beta" (settled) or "improves the incumbent from X to L". For no-ucycle entries, a cover at
  beta settles them; otherwise improved upper bounds. A SAT "no cover of length beta" would be
  computational evidence only unless a checked certificate is produced.
- **First attack:** search for universal cycles with a cyclic symmetry (cycle = B g(B) g^2(B)
  ..., g a permutation acting freely on k-subsets), which shrinks the search to a block of length
  C(n,k)/ord(g) and makes randomized DFS fast. For no-ucycle entries, SAT on the linear string
  with the first window fixed to 0..k-1, and local search for the larger ones.

## Plan

`search.py` builds covers (a C helper for the DFS) and writes `result.json` holding, for each
(n,k), the cover string and its claimed length. `verify.py` is independent: it reads
`result.json`, checks the symbol range, the length, and that each of the C(n,k) subsets is the
set of some window, by enumerating windows and collecting distinct k-sets; it recomputes
C(n,k) + k - 1 and beta with integer arithmetic only and checks each claimed relation to them.
