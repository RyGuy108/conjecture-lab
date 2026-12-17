# Session: ucycles-and-covers (2026-12-17)

Problem: [Shortest k-subset superstrings (P_k^n-covers): open entries of the Weissenfels-Iurlano-Raidl table](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** For which open entries of WIR Table 1 can we find explicit P_k^n-covers of length C(n,k)+k-1 (from universal cycles) or, for (8,6), (9,6), (10,5), (12,4), of length beta or shorter than the table's incumbent?
- **Hypotheses:** Symbols [n] = {0..n-1}; a cover needs, for every k-subset A, a window of k consecutive positions whose symbol set is A. The trivial bound C(n,k)+k-1 and beta (re-derived in RESULT.md) are the only lower bounds used. Ucycles are searched in the restricted class invariant under a permutation g acting freely on k-subsets.
- **Why it matters:** A cover meeting a lower bound fixes m(n,k); a cover below the incumbent improves the table. Ucycle witnesses also give explicit k = 4, 5, 6 universal cycles, which we did not find published.
- **First experiment:** Check the notes' (8,5) and (9,4) candidate cycles with an independent checker; then run a randomized DFS for g-invariant ucycles (g a single n-cycle or (n-1)-cycle, or 7-cycle plus fixed points for (10,4), (10,6)) on (9,5), (10,4), (11,4), (11,5), (13,3), (13,4), (12,5), (10,6).
- **Falsified if:** The DFS finds no symmetric ucycle within minutes for cases where existence is known (k = 4, 5), which would mean the symmetric class is too thin.
- **Stop when:** All eight ucycle cases done, or about 75 minutes; then SAT/local search on the no-ucycle cases until about 2 hours in.
- **Changed since earlier attempts:** First attempt in this repo. The research notes' plain Warnsdorff DFS on the full string stalled on (10,4), (11,4), (9,5), (10,6); the change is the symmetry reduction to a block of length C(n,k)/ord(g).

## Outcome

The symmetry reduction worked at once. Universal cycles (g-invariant, see blocks.json) for all
eleven ucycle entries: (8,5), (9,4), (9,5), (10,4), (10,6), (11,4), (11,5), (12,5), (13,3),
(13,4) in under a minute each, (13,5) in about 17 minutes; each gives a cover of length
C(n,k)+k-1 = beta. The notes' two candidate cycles for (8,5) and (9,4) also verify (kept as good
controls). beta re-derived by letter-incidence counting (RESULT.md) and recomputed in verify.py;
it matches all 15 open table entries. For no-ucycle entries: annealing found (8,6) at 37 and
(9,6) at 98 (table 38, 102); g-invariant cyclic covers with one wasted window per block gave (10,5) at 264 and (12,4) at 508 (table 294, 549); two separately written exhaustive searches (cover_dfs.c and
exhaust_dfs.py) both rule out (8,6) covers of length 34-36 (evidence only, no certificate), so
m(8,6) = 37 is very likely. Further attempts on (9,6) at L = 97 (annealing, 10 seeds), (10,5)
with a fixed-point-free involution (block 130, cyclic 260) and (12,4) with four 3-cycles (block
168, cyclic 504) did not succeed in the time left; see RESULT.md, Dead ends. Rebuild with `uv run python problems/k_subset_superstrings/search.py`;
check with `uv run python problems/k_subset_superstrings/verify.py`.

## Next question

Can annealing or a Z_t-symmetric cyclic cover with a few wasted windows bring (10,5) and
(12,4) below 294 and 549 (beta 260, 504), and can a certificate (an LRAT-checked SAT proof with
a stronger encoding) confirm m(8,6) = 37?
