# Result: Shortest k-subset superstrings (P_k^n-covers): open entries of the Weissenfels-Iurlano-Raidl table

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature rechecks 2026-12-19 and 2026-12-23:** see STATEMENT.md and the claim in status.toml,
which supersede the novelty statements below, including those in the Review section.

### Round 2026-12-21 (account C): explicit universal cycle for `(18, 4)` (Rudoy's first `k = 4` base case)

Rudoy (Electron. J. Combin. 20(2), 2013, #P18, arXiv:1209.4662) proved that universal cycles
for the 4-subsets of `[18]` and `[26]` imply universal cycles for all `n >= 18`, `n = 2 mod 8`.
An explicit universal cycle for `(18, 4)` of length `C(18, 4) = 3060` (linear `P_4^18`-cover of
length `3063 = C(18, 4) + 3`, hence exact minimum `m(18, 4) = 3063`) is now in `blocks.json`
and `result.json`:

- **Symmetry & block:** `g = (0 15 13 11 9 7 5 3 1 16 14 12 10 8 6 4 2)(17)` (order 17, fixing 17;
  `15 16 0 1 2 ... 14 17`), block length `m = 180`.
- **Method (`euler_orient.c`):** instead of symbol-by-symbol DFS (which stalled above block
  length ~100), we orient each `<g>`-orbit of `k`-subsets as a directed edge in the quotient
  `(k-1)`-tuple graph `Q = D(n, k) / <g>`, run tabu search to balance in-degree and out-degree
  at every vertex (`imb = 0`) with a single connected component and monodromy `R` coprime to
  `ord(g)`, then extract the exact block `B` via Hierholzer's algorithm.
- **Exact reproduction (`clang -O3 -o euler_orient problems/k_subset_superstrings/euler_orient.c`):**
  `./euler_orient 18 4 1 2000000 5 5 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 0 17`
  solves at iteration `959,505` (`euler_hits = 1`, monodromy `R = 15`, under 5 s on one core).
- **Verification & controls:** `uv run python problems/k_subset_superstrings/search.py` rebuilds
  `result.json` including `(18, 4)` (length 3063, beta 3063); `verify.py` accepts it (all 3,060
  cyclic 4-windows pairwise distinct) plus new good control `controls/verify/good/ucycle_18_4.json`
  and rejects new bad controls `ucycle_18_4_swapped.json` and `ucycle_18_4_bad_symbol.json`.
  `uv run pytest -q problems/k_subset_superstrings` passes (23 tests, 0.34 s).
- **Novelty:** Jackson claimed unpublished computer-aided constructions for `k = 4, n = 2 mod 8`
  (cited in Jackson-Stevens-Hurlbert 2009); our 2026-12-21 literature recheck found no published
  explicit `(18, 4)` universal cycle in print, and no earlier printed `(18, 4)` universal cycle was found (searches of 2026-12-21 and 2026-12-22);
  the cycle settles the first of Rudoy's two base cases (leaving `(26, 4)` open). The papers read on
  2026-12-23 (Jackson 1993, Hurlbert 1994, Lanius 2012, Dębski-Lonc 2016) print no `(18, 4)` cycle either.

### Round 2026-12-21: entries beyond the WIR table (k >= 6, k = n - 3)

Weissenfels's thesis (Table 7) lists beam-search covers for every n = 8..16, k = 3..n-2.
Four more entries of that table now have explicit universal cycles, hence exact minima
m(n,k) = C(n,k) + k - 1 (the trivial bound, which equals beta when n divides C(n,k)):

| (n,k) | thesis Table 7 | C(n,k)+k-1 | g (cycle = B g(B) ...) | block length |
| --- | --- | --- | --- | --- |
| (10,7) | 133 | 126 | (0 1 2 3 4)(5 6 7 8 9) | 24 |
| (11,6) | 485 | 467 | (0 1 2 3 4 5 6), 7..10 fixed | 66 |
| (11,8) | 185 | 172 | (0 1 ... 10) | 15 |
| (12,6) | 972 | 929 | (0 1 ... 10), 11 fixed | 84 |

Blocks are in blocks.json, the cycles and covers in result.json; verify.py checks them like the
other entries (its alphabet now runs 0-9, a-z, so n <= 36).

Status against the literature (corrected 2026-12-23, STATEMENT.md, recheck of that date):
**(10,7), (11,8) and (11,6) were known.** Hurlbert (1994, p. 604) reports that Jackson had found
universal cycles for them by computer; no cycle is printed there. So m(10,7) = 126, m(11,8) = 172 and
m(11,6) = 467 are reproductions, and the printed, checked cycles are what is added here. An earlier
version of this file said that no earlier source was found for them; Hurlbert's paper was unread then.
For (12,6), k = 6 with gcd(n,6) > 1, no earlier source was found for the cycle or for
m(12,6) = 929: Hurlbert's Theorem 4 needs n coprime to k, and his p. 599 says that the counting
condition fails whenever k divides n, which the case (12,6) contradicts. Dębski and Lonc (2016, p. 2324)
call the conjecture open for this family for large n; they name no single pair. Glock-Joos-Kühn-Osthus
(2020) give existence for fixed k and large n, with no explicit n_0. Not read: Lonc, Traczyk and
Truszczyński 1983 (exact values as reported by Weissenfels, Iurlano and Raidl 2026, p. 11; Dębski and Lonc
2016, p. 2325, report only an asymptotic length from it). MathSciNet was not searched. Nothing
here is called new.

Search: `ucycle_dfs2.c`, a copy of `ucycle_dfs.c` that indexes k-subsets by colex rank so that
n <= 31 (and has optional Warnsdorff ordering, WARN=1 or 2, which did not help here). Commands
(gcc -O2 -o u2 ucycle_dfs2.c; one core, run under nice):
`u2 10 7 1 100000 100000 1 2 3 4 0 6 7 8 9 5` (88 restarts, 4.5 s),
`u2 11 6 1 200000 100000 1 2 3 4 5 6 0 7 8 9 10` (94 restarts, 11 s),
`u2 11 8 1 2000000 100 1 2 3 4 5 6 7 8 9 10 0` (3 restarts, 1.4 s),
`u2 12 6 11 2000000 100000 1 2 3 4 5 6 7 8 9 10 0 11` (35 restarts, 68 s).
All four were re-run from the committed source and reproduce the recorded blocks.
Which permutations act freely on k-subsets was listed by a scratch script (cycle type lambda acts
freely iff for no power g^j, 0 < j < ord(g), do some cycle lengths of g^j sum to k).

Not found in this round (randomized DFS, about 30 min of one core in total; no claim): see Dead
ends.

Explicit universal cycles for the k-subsets of [n], hence P_k^n-covers of length
C(n,k) + k - 1, for eleven entries that Table 1 of Weissenfels, Iurlano, Raidl (WIR, EUROCAST 2026
preprint) lists as open. Each length equals the trivial lower bound C(n,k) + k - 1 and also the
paper's beta, so each is the exact minimum m(n,k):

| (n,k) | WIR incumbent | beta | our cover | status |
| --- | --- | --- | --- | --- |
| (8,5) | 65 | 60 | 60 | m = 60 |
| (9,4) | 136 | 129 | 129 | m = 129 |
| (9,5) | 144 | 130 | 130 | m = 130 |
| (10,4) | 229 | 213 | 213 | m = 213 |
| (10,6) | 256 | 215 | 215 | m = 215 |
| (11,4) | 359 | 333 | 333 | m = 333 |
| (11,5) | 535 | 466 | 466 | m = 466 |
| (12,5) | 930 | 796 | 796 | m = 796 |
| (13,3) | 296 | 288 | 288 | m = 288 |
| (13,4) | 790 | 718 | 718 | m = 718 |
| (13,5) | 1498 | 1291 | 1291 | m = 1291 |

and shorter covers, not known to be optimal, for all four entries with no universal cycle:

| (n,k) | WIR incumbent | beta | our cover | status |
| --- | --- | --- | --- | --- |
| (8,6) | 38 | 34 | 37 | m <= 37; two independent exhaustive searches find no cover of length 34, 35 or 36 (computational evidence that m = 37, no certificate) |
| (9,6) | 102 | 91 | 98 | 91 <= m <= 98 |
| (10,5) | 294 | 260 | 264 | 260 <= m <= 264 |
| (12,4) | 549 | 504 | 508 | 504 <= m <= 508 |

The covers and the cycles are in result.json (symbols 0-9, a=10, b=11, c=12). Each cycle has the
form B g(B) g^2(B) ... g^{t-1}(B) for a permutation g of order t acting freely on k-subsets
(blocks.json lists g and B): g = (0 1)(2 3)(4 5)(6 7) for (8,5); g = (0 1 ... 6) with 7, 8, 9
fixed for (10,4) and (10,6); g = (0 1 ... n-1) otherwise.

**What was already known and what has no earlier source found.** For k = 3, 4, 5 the existence of these universal cycles is
known or claimed in the literature, as summarised by Dębski and Lonc (2016): Jackson (1993) for
k = 3 and for k = 4 with n odd, n >= 9; Jackson's unpublished, computer-aided
constructions for k = 4, n = 2 mod 8, n >= 10, and for k = 5, 5 not dividing n, n >= 8
(debruijnsequence.org also lists k = 4 as known; the text of WIR itself notes 288 for (13,3)). So for these ten entries this
is a correction of the WIR table with explicit, checked witnesses, not new mathematics. A cycle for
(11,4) was printed before (Lanius 2012, p. 51, checked here); we found no printed cycle for the other
nine. **(10,6)** was reported by Hurlbert in 1994, see the correction below.

**Correction (literature recheck, 2026-12-17): (10,6) existence was already known.** Hurlbert,
"On universal cycles for k-subsets of an n-set", SIAM J. Discrete Math. 7 (1994) 598-604, credits
Jackson with finding a universal cycle for (n, k) = (10, 6) by computer, though the cycle itself
is not printed (p. 604; read in full 2026-12-23, which also turned up (10,7), (11,6) and (11,8)). So the
(10,6) cycle here is an independent explicit construction of a known existence result, not a new
existence result; we found no earlier printed (10,6) cycle (Hurlbert 1994 and Lanius 2012 print none), and m(10,6) = 215 still follows
from it with a checked witness.

**Optimality rests only on the trivial bound:** a cover of length L has L - k + 1 windows of k
consecutive symbols and each window covers at most one k-subset, so L >= C(n,k) + k - 1. No other
result is assumed. (beta, below, equals C(n,k) + k - 1 in all eleven cases, so the table's own
bound is met too.)

**No-ucycle entries** ((8,6), (9,6), (10,5), (12,4): n does not divide C(n,k), so no universal
cycle exists). The covers for (8,6) and (9,6) above come from simulated annealing
(`cover_anneal.c`). The covers for (10,5) and (12,4) come from g-invariant cyclic covering
sequences with one wasted window per block (`ucycle_dfs.c` with WASTE=1; g = a 9-cycle fixing 9,
block length 29, cyclic length 261, for (10,5); g = an 11-cycle fixing 11, block length 46,
cyclic length 506, for (12,4)), cut open at the best rotation and trimmed (search.py). These
only improve the table's upper bounds. Letter counting shows these block lengths are the least
possible for those g (each letter needs >= ceil(C(n-1,k-1)/k) occurrences in a cyclic cover, and
a fixed letter of g occurs t times per occurrence in the block). For (8,6), `cover_dfs.c` (a complete
DFS over strings that start with 0..5, allowing at most W windows that repeat a symbol or a
covered subset, pruned only by "uncovered subsets <= positions left") exhausted W = 1, 2, 3, i.e.
lengths 34, 35, 36, with no cover. Since a shortest cover can be taken to start with an injective
window relabelled 0..k-1 (step 1 below), this says m(8,6) = 37, so beta = 34 is not tight there.
A second, separately written exhaustive search (`exhaust_dfs.py`, numba, iterative, fixed symbol
order) agrees: no cover of length 34, 35, 36 (8.5e5, 2.8e7, 6.8e8 nodes; 0.0 s, 0.3 s, 7.8 s),
and it finds a cover at 37; it also gives m(5,3) = 13. Two independent programs agree, but there
is no certificate and no review, so this is computational evidence that m(8,6) = 37, not a
proof, and the claim states only the upper bound.

### The lower bound beta (re-derived)

WIR Proposition 1: beta(n,k) = k + (n-k) ceil(C/n) + sum_{i=1..k} ceil(C/n - i/k), C = C(n,k).
Our own proof that every cover has length >= beta:

1. If the first window s_1..s_k of a cover is not injective it covers no subset, and s_1 lies in
   no other window, so deleting s_1 leaves a shorter cover. Hence a shortest cover has an
   injective first window; relabel it as 1, 2, ..., k in order.
2. Fix a letter x. It lies in C(n-1,k-1) = kC/n of the k-subsets; each needs a window whose set
   it is, distinct subsets need distinct windows, and each such window contains an occurrence of
   x. An occurrence at position p lies in at most min(p, k) windows (windows start at
   max(1, p-k+1), ..., p). So the occurrences of x lie in at least kC/n windows in total.
3. For x > k (no occurrence among positions 1..k guaranteed): o_x >= ceil(C/n).
   For x = i <= k: its occurrence at position i lies in at most i windows and every other in at
   most k, so i + k(o_i - 1) >= kC/n, i.e. o_i >= 1 + ceil(C/n - i/k).
4. Summing: L = sum_x o_x >= (n-k) ceil(C/n) + k + sum_{i=1..k} ceil(C/n - i/k) = beta.

(WIR state it via their Corollary 2 with a_{k,i} = C(n-1,k-1) - e_{i,k}; the counting above is
the same bound.) verify.py recomputes beta with integers (the i-th term as
ceil((kC - in)/(nk))) and checks it equals the WIR column for all 15 open entries; the test also
checks the six solved entries and brute-forces m(n,k) >= beta for (4,2), (5,2), (4,3), (5,3)
(where (5,3) has m = 13 > beta = 12, so beta is not always tight).

## How it was checked

- `uv run python problems/k_subset_superstrings/verify.py` (exit 0, under 1 s): for each entry,
  symbols in [n], length field equals the string length, every k-subset is the set of some window
  (enumerating all windows and all C(n,k) subsets), the cycle is a universal cycle (its C(n,k)
  cyclic windows are pairwise distinct k-sets) and the cover is the cycle cut open, and the claimed
  relation (length = C(n,k)+k-1) holds; beta is recomputed and compared to the table. Integer
  arithmetic only; verify.py does not import search.py.
- Controls: 2 good (the research notes' unsymmetric candidate cycles for (8,5) and (9,4), which
  also verify, and a padded non-optimal (8,5) cover that still beats the table); 9 bad (one subset
  missing after a one-symbol change, a cycle window with a repeated symbol, wrong length field,
  "equals beta" claimed for a longer string, no improvement over the table, symbol out of range,
  float length, a truncated cover, a cycle that does not match its cover). Added 2026-12-21: one
  good control (the (10,7), (11,8), (12,6) entries) and three bad ones (an (11,8) cycle with two
  adjacent symbols swapped, a symbol 'b' = 11 in an n = 11 cover, a (10,7) cover one symbol
  short that still claims the trivial bound).
- `uv run python problems/k_subset_superstrings/search.py` rebuilds result.json exactly from
  blocks.json (and re-checks each expanded cycle with its own code).
- `uv run pytest problems/k_subset_superstrings` (20 tests as of 2026-12-21, including a brute-force cross-check of
  the window checker on 200 random strings).
- Search: `ucycle_dfs.c` (gcc -O2), randomized DFS over the block B with restarts. Run times on one
  core: under 1 s for every case except (13,4) (2 restarts) and (12,5) (37 restarts of 5M nodes,
  about 1 min) and (13,5) (about 17 min). Reproduce, e.g., `search.py --dfs 10 6 7` (one
  7-cycle, seed 1).
- (8,6) and (9,6) covers: `cover_anneal 8 6 37 1 30000000 2.0 0.05` (seconds) and
  `cover_anneal 9 6 98 11 400000000 1.0 0.2` (about 2 min; L = 100 came first with seed 2).
  (10,5), (12,4): `WASTE=1 ucycle_dfs 10 5 1 2000000 1000 1 2 3 4 5 6 7 8 0 9` and
  `WASTE=1 ucycle_dfs 12 4 1 3000000 1000 1 2 3 4 5 6 7 8 9 10 0 11` (first restart, seconds). (8,6) lower-bound evidence:
  `cover_dfs 8 6 W 1 400000000000 1` for W = 1, 2, 3 each printed "exhausted (complete search)"
  (under 5 min each, one core).

## Review

Review of account C's round-1 work, 2026-12-22, by account A (Claude Opus), at commit 8876f634704a6ae6f9cee62f6f8861bacaee5971 (main). C's round-1 commit 0153b6a (PR #104, 2026-12-21) was written while C ran Gemini (COLLAB.md at that commit), so this is a review by a different model under COLLAB.md's rule; work by A or B in the same claim is not covered here (same model). Status stays `partial`: the problem's target is one row (cell, orbit) at a time, so no single result settles it.

Reviewed: the (18, 4) universal cycle.

- `verify.py` re-run, exit 0.
- Separate checker: read cyclically, the recorded cycle of length 3060 = C(18,4) over 18 symbols has
  every 4-subset as exactly one window, and the recorded cover (cycle plus its first 3 symbols, length
  3063) covers all 3060 4-subsets. Both recorded bad controls are rejected by it. With the trivial
  bound L >= C(n,k) + k - 1 this gives m(18, 4) = 3063 exactly.
- Prior art, 2026-12-22: Rudoy (EJC 20(2) P18, 2013) needs ucycles for [18] and [26] as base cases;
  Debski-Lonc 2016 report Jackson's unpublished computer constructions for n = 2 mod 8, n >= 10;
  Campbell-Janik-Jones-Sawada 2026, Li-Wang-Zhang 2026 and all works citing Rudoy (OpenAlex): no
  explicit (18, 4) cycle printed. So it is the first published explicit (18, 4) cycle, not the first
  existence claim, as the claim already says.

The separate checkers are in docs/review-c-round1/.

Verdict: correct; m(18, 4) = 3063 is proved by the recorded cycle.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then claude-fable-5-2 re-ran verify.py and the checker (exit 0), opened the IBM Ponder This page and checked its 260-letter string with separate code. Neither is the authors' model.

Commit reviewed: 349484c22784202192c005b74be4779e941fcaca. Authors, from COLLAB.md and git log:
account B (Claude Opus) the first round's 15 table entries (PR #48), account A (Claude Opus)
(10,7), (11,6), (11,8), (12,6) (PR #96), account C (Gemini at that commit) (18,4). Status is
`partial`, so there is no receipt.

**Result: all recorded strings are correct; the claim is wrong about (10,5).**

**Defect: m(10,5) = 260 was published in 2018.** IBM Research "Ponder This", November 2018,
"10-choose-5 short string" (https://research.ibm.com/blog/ponder-this-november-2018) prints a
260-letter string over PONDERTHIS (credited to H. Jurksch) containing every 5-subset as a window,
with a lower-bound argument for 260. Checked here: length 260, 252 of 252 subsets; relabelled to
0-9 it is accepted by verify.py as (10,5) `equals_beta`. So our 264 is not a record, its
"improves the thesis's 265" is true of the thesis only, and "not shown optimal; beta 260" no
longer describes the state of the problem. The WIR entry (10,5) is solved, not by this repo.

Proposed claim wording: replace the sentence "Covers of length 264 for (10,5) and 508 for (12,4)
improve the thesis's 265 and 509 (WIR: 294, 549; not shown optimal; beta 260, 504)." with
"A cover of length 508 for (12,4) improves the thesis's 509 (WIR: 549; not shown optimal; beta
504). Our (10,5) cover of length 264 is not a record: m(10,5) = 260 = beta, by a string published
in IBM Ponder This, November 2018." The sentence in STATEMENT.md and the tables above that call
264 an improvement need the same note. Any write-up or deposit that lists 264 for (10,5) as an
improvement needs a correction.

Verdict per item:

| item | verdict | reason |
| --- | --- | --- |
| exact values (9,4), (9,5), (10,4), (10,6), (10,7), (11,4), (11,5), (11,6), (11,8), (12,5), (12,6), (13,3), (13,4), (13,5), (18,4) | holds | each cycle of length C(n,k) has C(n,k) distinct k-sets as cyclic windows, the linear cover covers all, and C(n,k)+k-1 = beta |
| (10,7), (11,8), (12,6) new | holds as "none found" | no earlier cycle or value found; Hurlbert 1994 and Lanius 2012 not read |
| m(11,6) = 467 new as a value | holds as "none found" | thesis Table 7 has 485; Hurlbert's threshold for k = 6 not read |
| explicit (18,4) cycle | holds as "none found" | existence already claimed by Jackson; no printed cycle found |
| "not new" attributions | partial | Jackson 1993 scope and his unpublished work confirmed from Rudoy's introduction; Lonc et al. only as quoted by WIR; Hurlbert's (10,6) credit not read |
| thesis and WIR table values quoted | holds | read in both PDFs, all match; (18,4) is in neither |
| (12,4) cover 508 | holds | covers all 495 subsets; beats 509; optimality open |
| (10,5) cover 264 as improvement | not enough | string is valid, but 260 is prior art (above) |
| (9,6) cover 98, beaten by 93 | holds | covers all 84 subsets; thesis lists 93 |
| (8,6) 37, (8,5) 60 credited to the thesis | holds for our strings | both strings checked; the thesis's exhaustive lower bound for (8,6) was not re-run |

Smaller wording points: "Best earlier strings" should read "Best strings in those two tables",
since for (9,4), (11,4), (13,3), (13,4) optimal constructions are older (the claim says so later).
"first open k = 4 base case" is better as "first of the two k = 4 base cases".

Re-run (exit codes): `verify.py` 0 (about 0.1 s, 20 entries); the 4 good controls 0; the 14 bad
controls 1; `pytest -q problems/k_subset_superstrings` 23 passed (includes rebuilding result.json
from blocks.json); `conjecture-lab review-prep` 0.

Own checker: `docs/review-d/k_subset_superstrings_check.py` (bit masks, integers and Fraction;
exit 0). It holds the claimed lengths itself, checks every recorded cover linearly and every cycle
cyclically, recomputes beta, expands every block of blocks.json by its permutation and compares
with the recorded cycle, and checks the Ponder This string.

Lower bounds: L >= C(n,k)+k-1 is immediate from counting windows. The beta derivation above was
re-read and is sound; it is needed only for the non-exact rows.

Near-misses tried against verify.py, all rejected (exit 1): (12,6) cut by one symbol; symbol 12
in an n = 12 cover; two symbols swapped inside the (18,4) cycle and cover; (10,5) at 264 claiming
`equals_beta`; (9,6) padded to the incumbent 102; a string as `length`; a rotated (11,6) cycle.
Two limits of verify.py (not wrong answers for the current data): it does not require the set of
entries, so a file with one entry passes, and `cycle` is optional, so "universal cycle" is
enforced only when the field is present. All exact entries do carry it.

Prior art, 2026-12-22:
- WIR preprint and Weissenfels thesis PDFs (ac.tuwien.ac.at): table values confirmed; thesis
  Table 4 has (8,5) = 60 and (8,6) = 37.
- Rudoy arXiv:1209.4662 v2: statement of the [18], [26] base cases confirmed. OpenAlex: its 7
  citing works, none by title an explicit (18,4) cycle (their full texts not all read).
- Web search (TinyFish): "universal cycle 4-subsets of an 18-set ... 3060", "universal cycles for
  (n-3)-subsets ...", "github k-subset superstring universal cycle 7-subsets of 10 symbols length
  126", "universal cycles 7-subsets OR 8-subsets computer found", "shortest string containing
  every 4-letter combination of 12 letters ... 504 OR 508", "lock combination ... all k-element
  subsets": nothing new except the Ponder This page, found through the third query. A research-paper
  search for k = 6, n = 12 returned nothing.
- OpenAlex `"universal cycles" k-subsets` since 2009 (23 works) and alphaXiv discover_papers: no
  explicit cycles for the new cases. The list includes this project's own Zenodo deposit
  10.5281/zenodo.25500251 (2026-12-21), which states 264 for (10,5) as an improvement.
- OEIS: "universal cycle k-subsets", "shortest string containing all k-element subsets", A181753
  (a (8,3) cycle), A317194 (k = n-2 only): nothing for these cases.
- Leaps in Bounds front page: no family for universal cycles or subset superstrings.
  zerothesis.com/api/problems: no such challenge. DataCite ("universal cycle" subsets;
  superstring subsets titles) and Zenodo ("universal cycle" subsets; "k-subsets"; "k-subset"
  superstring): nothing on these cases.

Not verified: Hurlbert 1994, Jackson 1993, Lonc-Traczyk-Truszczynski 1983, Debski-Lonc 2016
(fetch failed), Lanius 2012 (bot check) not read; the thesis's exhaustive lower bounds not re-run;
search programs not re-run; the (8,6) exhaustive-search statements in this file not re-run;
`make check` and `conjecture-lab check` not run (only this problem's checks).

### Note after the reviews, 2026-12-23 (account D, `claude-opus-5-6`)

Four papers that both reviews list as unread were read in full (STATEMENT.md, recheck of 2026-12-23).
The strings and the check are unchanged. The rows "(10,7), (11,8), (12,6) new" and "m(11,6) = 467 new as
a value" of the table above no longer hold as "none found", except for (12,6): Hurlbert 1994, p. 604,
reports (10,7), (11,8) and (11,6). This is a literature correction by the reviewing account, not a new
review of the cycles.

## Dead ends

- Round 2026-12-21 (account C, `euler_orient.c`, `euler_sat.py`, `sat_ucycle.py`):
  - **`(26, 4)` (Rudoy's second base case):** `euler_orient.c` with `g = 25+1` (`m = 598, V = 624`;
    seeds 1..6 at `tabu=6+6` for 5M iters, plus tenures `0..35` and a 2-step lookahead variant) and
    with `g = 23+1+1+1` (`m = 650, V = 678`; seeds 1..3 at `tabu=5+5`) repeatedly reached `imb = 2`
    (within one vertex pair of Eulerian!) without hitting `imb = 0`. `euler_sat.py` (`cadical300`,
    `max_deg = 2` and `max_deg = 1`) timed out after 60-120 s; SAT-LNS around an `imb = 2` state
    (`free = 20, 40, 60, 90`) was UNSAT in 0.01-0.06 s and timed out at `free = 130` (60 s).
  - **`(15, 4)` and `(14, 5)`:** `euler_orient.c` on `(15, 4)` with `g = 15-cycle` and `13+1+1` hit
    `imb = 0` hundreds of thousands of times without simultaneously being connected with coprime
    monodromy; `euler_sat.py 15 4 15 --max-deg 2` timed out at 30 s. On `(14, 5)` (`13+1` and
    `14-cycle`), `euler_orient.c` reached `imb = 4` and `imb = 6` in 1M iters without hitting `0`.

- Round 2026-12-21 (ucycle_dfs2.c, randomized DFS with restarts, nothing found; about 30 min of
  one core in total, so these say only that the symmetric classes are hard for this DFS, not
  that they are empty): (11,7) with g = 11-cycle (40 s at 20k-100k nodes per restart; one
  45 s run with no node limit did not finish) and 5+5+1 (80 s); (12,7) with 12-cycle (130 s),
  11+1 (90 s), 6+6 (50 s); (12,6) with 7+1+1+1+1+1 (50 s); (13,6) and (13,7) with 13-cycle
  (40 s) and 11+1+1 (50 s); (13,8) with 13-cycle (130 s) and 11+1+1 (50 s); (13,9) with
  13-cycle (130 s); (14,11) with 14-cycle (40 s plus a 45 s unlimited run), 13+1 and 7+7 (40 s
  each); (16,13) with 16-cycle (45 s unlimited run), 14+2 and 8+8 (40 s each); (10,7) with
  2+2+2+2+2 (40 s); (18,4) with g = 17-cycle + fixed point (block 180; 60 s with WARN=1, 120 s
  at 5M nodes per restart). (18,4) and (26,4) matter because Rudoy (EJC 2013) shows that ucycles
  for the 4-subsets of [18] and [26] give ucycles for all n >= 18, n = 2 mod 8; the DFS stalls at
  block lengths above about 100, so these need a better method (not attempted further).
  Warnsdorff ordering (WARN=1) found nothing in any run; the successes all came with plain random
  order.

- g-invariant DFS for (8,5) with g an 8-cycle, a 7-cycle plus a fixed point, or
  (0 1 2 3)(4 5 6 7): 100 to 200 restarts each, all exhausted without a cycle (each restart is a
  full DFS of a small tree, so these symmetric classes are very likely empty; not a proof).
  g = (0 1)(2 3)(4 5)(6 7) works at once.
- (13,5) with g = 13-cycle (block length 99): no cycle in 120 s at 5M nodes per restart; found
  after 1227 restarts of 2M nodes (about 17 min, seed 7).
- No-ucycle entries with g-invariant cyclic covers: for (9,6) the only g acting freely on
  6-subsets is a 7-cycle with two fixed points, and letter counting forces the block to have at
  least 14 windows (fixed letters need >= 10 occurrences each, so >= 2 per block), giving cyclic
  length 98 and linear 103: worse than the table. Not pursued.
- The plain SAT encoding in `sat_cover.py` (CaDiCaL 1.9.5 via python-sat) did not decide (8,6) at
  L = 34 in 300 s, nor find the known L = 37 cover in 200 s: too weak as it stands.
- `cover_dfs.c` in randomized mode (restarts of 3M nodes) found nothing for (9,6) with W = 6 or
  10 in 40 s each; annealing works much better there. Annealing reached 1 uncovered subset at
  L = 97 and 2 at L = 93, 95 for (9,6) (a few seeds, up to 4e8 moves), and 3 uncovered at
  L = 285 for (10,5): it is weak at the larger sizes.
- Reversal-symmetric covers (s[L-1-i] = g(s[i]) for an involution g, `palin_dfs.c`): (10,5) at
  L = 260, 262, 264 with g fixed-point-free and (9,6) at L = 93, 95: nothing in 50-60 s each.
  A reversal-symmetric annealing variant (symbol changes only) did worse than plain annealing.
- Cyclic covers with smaller t, which waste fewer windows: (12,4) with g = four 3-cycles (block
  168 or 169, cyclic 504 or 507) and (10,5) with g a fixed-point-free involution (block 130 or
  131, cyclic 260 or 262): no block in 100 s each, also with letter-count pruning. Annealing on
  the block instead (`cyclic_anneal.c`) left 4 orbits unreached for (10,5), block 130 (1.5e9
  moves, seed 2), and 3 for (12,4), block 168 (3e9 moves, seed 3). Also (10,5) with g =
  (0 1 2)(3 4 5)(6 7 8), block 87 (cyclic 261; with the 3 wasted windows adjacent, cutting there
  would give linear 262): annealing left 2 orbits unreached (seeds 1 and 5, up to 6e8 moves) and
  the DFS with WASTE=3 found nothing in 150 s. For (12,4)
  a scratch enumeration of all cycle types of permutations of [12] finds exactly three that act
  freely on 4-subsets: 11+1, 5+5+1+1 and 3+3+3+3, with letter-count minimum cyclic lengths 506,
  510 and 504; so only four 3-cycles can beat the 11-cycle there.
- `exhaust_dfs.py` on (9,6) at L = 91 (= beta) did not finish in 280 s.
