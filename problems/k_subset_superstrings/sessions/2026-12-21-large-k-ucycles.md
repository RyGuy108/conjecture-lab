# Session: large-k-ucycles (2026-12-21)

Problem: [Shortest k-subset superstrings (P_k^n-covers): open entries of the Weissenfels-Iurlano-Raidl table](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** For which (n,k) with n | C(n,k), n <= 18, beyond the WIR table (thesis Table 7 entries with k >= 6 or k = n - 3, and Rudoy's (18,4), (26,4)) can a g-invariant universal cycle be found, giving m(n,k) = C(n,k)+k-1?
- **Hypotheses:** Same definitions as STATEMENT.md; only the trivial bound C(n,k)+k-1 is used for optimality; search restricted to cycles B g(B) ... g^{t-1}(B) for g acting freely on k-subsets.
- **Why it matters:** Each cycle settles an entry of the thesis's Table 7 exactly; for k >= 7, or k = 6 with gcd(n,6) > 1, no published existence result covers these n.
- **First experiment:** Port ucycle_dfs.c to colex-rank indexing (n <= 31) and run (10,7), (11,8), (11,7), (11,6), (12,7), (12,6) with the n-cycle or (n-1)-cycle. (The (10,7) and (11,8) n-cycle runs were made just before this contract was written.)
- **Falsified if:** No cycle within minutes for the small blocks (m < 50), suggesting the symmetric classes are empty for large k.
- **Stop when:** About 45 minutes of one shared core.
- **Changed since earlier attempts:** New entries; new program (rank indexing, n up to 31); also tried several cycle types per entry instead of only the n- or (n-1)-cycle.

## Outcome

Ucycles found for (10,7) (g = 5+5), (11,6) (g = 7+1+1+1+1), (11,8) (11-cycle), (12,6) (11-cycle + fixed point): exact m = 126, 467, 172, 929 (thesis Table 7: 133, 485, 185, 972). Commands in RESULT.md (Round 2026-12-21); all re-run and reproduced. Nothing found for (11,7), (12,7), (13,6..9), (14,11), (16,13), (18,4) in 40-130 s each (Dead ends). The n-cycle class failed for (10,7) and (11,6) while a smaller-order g worked, so trying several cycle types matters.

## Next question

Can a better method (e.g. joining short g-invariant cycles, or annealing on the block) find ucycles for the 4-subsets of [18] and [26], which with Rudoy's theorem would give k = 4, n = 2 mod 8, n >= 18 unconditionally in print?
