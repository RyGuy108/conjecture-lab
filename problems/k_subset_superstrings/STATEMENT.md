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
    open when gcd(n,6) > 1; k >= 7 open.
  - B. W. Jackson, "Universal cycles of k-subsets and k-permutations", Discrete Math. 117 (1993)
    141-150 (repeating the citation in WIR and Dębski-Lonc; not opened).
  - G. Hurlbert, "On universal cycles for k-subsets of an n-set", SIAM J. Discrete Math. 7 (1994)
    598-604 (read 2026-12-17 by Ryan's Chrome agent from a library copy; reading as reported):
    credits Jackson with a computer-found universal cycle for (n, k) = (10, 6); the cycle is not
    printed. So existence for (10,6) predates Dębski–Lonc's "open" listing.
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
  than the table's incumbent is a new upper bound, and one of length beta settles the entry.

### Literature recheck 2026-12-19

Missed source: C. Weissenfels, master's thesis, TU Wien, Aug 2026
(ac.tuwien.ac.at/files/pub/weissenfels_26.pdf). Its Table 4 proves m(8,5) = 60 and m(8,6) = 37
by exhaustive search (strings given), so those are not new here; it gives a cover of length 93
for (9,6), beating our 98; and its Table 7 has 265 for (10,5) and 509 for (12,4), so our 264
and 508 improve the thesis by one each, not the WIR table's 294 and 549. Every other entry we
claim (Table 7: 131, 134, 217, 225, 342, 484, 821, 295, 733, 1336) is still beaten by our exact
covers. The thesis's printed strings were re-checked to cover every subset. Not read:
Tabatabai's 2018 TU Graz thesis and Lonc-Traczyk-Truszczynski 1981. verify.py still compares
against WIR Table 1.

Also (second recheck the same day): the Weissenfels-Iurlano-Raidl paper (p. 11) attributes to
Lonc, Traczyk and Truszczynski (1983, Data base file organization, pp. 247-270) the optimum
C(n,3)+2 for 3 not dividing n and C(n,4)+3 for odd n != 7. So (13,3), (9,4), (11,4), (13,4) are
known values; the six others claimed here are not covered by it.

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
