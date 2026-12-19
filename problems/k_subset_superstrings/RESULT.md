# Result: Shortest k-subset superstrings (P_k^n-covers): open entries of the Weissenfels-Iurlano-Raidl table

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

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

**What is new and what is not.** For k = 3, 4, 5 the existence of these universal cycles is
known or claimed in the literature, as summarised by Dębski and Lonc (2016): Jackson (1993) for
k = 3; Hurlbert for k = 4 with gcd(n,4) = 1 and n large; Jackson's unpublished, computer-aided
constructions for k = 4, n = 2 mod 8, n >= 10, and for k = 5, 5 not dividing n, n >= 8
(debruijnsequence.org also lists k = 4 as known; the text of WIR itself notes 288 for (13,3)). So for these ten entries this
is a correction of the WIR table with explicit, checked witnesses (we found no published explicit
cycles for k = 5 or for k = 4 at these n), not new mathematics. **(10,6) is different:** Dębski
and Lonc (2016) list k = 6 with gcd(n,6) > 1 as open, Hurlbert's k = 6 result needs gcd(n,6) = 1,
and Glock-Joos-Kühn-Osthus (2020) give existence only for n large with no explicit bound. We found
no published universal cycle for the 6-subsets of a 10-set; as far as our search goes, this
explicit cycle is new.

**Correction (literature recheck, 2026-12-17): (10,6) existence was already known.** Hurlbert,
"On universal cycles for k-subsets of an n-set", SIAM J. Discrete Math. 7 (1994) 598-604, credits
Jackson with finding a universal cycle for (n, k) = (10, 6) by computer, though the cycle itself
is not printed (read from Ryan's library copy by his Chrome agent; reading as reported). So the
(10,6) cycle here is an independent explicit construction of a known existence result, not a new
existence result; it is the first printed (10,6) cycle we found, and m(10,6) = 215 still follows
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
  float length, a truncated cover, a cycle that does not match its cover).
- `uv run python problems/k_subset_superstrings/search.py` rebuilds result.json exactly from
  blocks.json (and re-checks each expanded cycle with its own code).
- `uv run pytest problems/k_subset_superstrings` (16 tests, including a brute-force cross-check of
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

None yet.

## Dead ends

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
