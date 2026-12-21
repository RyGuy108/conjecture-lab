# Session: rudoy-and-open-ucycles (2026-12-21)

Problem: [Shortest k-subset superstrings (P_k^n-covers): open entries of the Weissenfels-Iurlano-Raidl table](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Using SAT (CaDiCaL 3.0.0 / Kissat 4.0.4 on g-invariant blocks) and improved C local search / cycle-patching / LNS, for which open cases can we find explicit universal cycles (hence exact m(n,k) = C(n,k)+k-1) or improved covers:
  (A) Rudoy's k=4 base cases (18,4) and (26,4) (which together with Rudoy EJC 2013 imply ucycles for all n >= 18, n = 2 mod 8);
  (B) Open Weissenfels thesis Table 7 ucycle entries with n | C(n,k) and n <= 16: (11,7), (12,7), (13,6), (13,7), (13,8), (13,9), (14,11), (16,13), and (14,5), (14,6), (14,8), (15,7);
  (C) No-ucycle entries (9,6) below 93, (10,5) below 264, (12,4) below 508.
- **Hypotheses:** Same definitions as STATEMENT.md; optimality of ucycle covers relies only on the trivial bound L >= C(n,k) + k - 1 (which equals beta whenever n | C(n,k)); all results independently verified by `verify.py` with integer arithmetic only.
- **Why it matters:** Explicit ucycles for (18,4) and (26,4) settle the conditional base cases of Rudoy (2013) in print; explicit ucycles for k >= 7 or k = n - 3 (e.g. (11,7), (12,7), (13,6..9), (14,11), (16,13)) settle open entries of Weissenfels's thesis Table 7 where no published ucycle exists; shorter covers for (9,6), (10,5), (12,4) tighten open upper bounds.
- **First experiment:** Enumerate all freely-acting cycle types g (plus dihedral/product symmetries if helpful) for the target (n,k) pairs, and run a compact SAT encoding (`cadical300` / `kissat404`) on g-invariant blocks for the small-block open cases ((14,11) m=26, (11,7) m=30, (16,13) m=35, (13,9) m=55, (12,7) m=66, (13,8) m=99, (18,4) m=180) alongside a fast C local-search / simulated-annealing / cycle-patching solver for larger blocks ((18,4), (26,4), (13,6), (13,7), etc.).
- **Falsified if:** SAT proves small-block symmetric classes UNSAT (which rules out those specific g-invariant classes, pointing us to other cycle types g or non-symmetric/smaller-order g) or if both SAT and improved local search stall on (18,4)/(26,4) and large blocks without progress.
- **Stop when:** All promising open cases are settled or clearly stall within the session budget (~45-60 min on 1-2 cores), leaving the final quarter for exact verification, controls, tests, and documentation.
- **Changed since earlier attempts:** Previous round used only randomized DFS (`ucycle_dfs2.c`) which stalled at block lengths > 100 and on high-k blocks like (11,7), (14,11), (16,13); here we use CDCL SAT (`cadical300`/`kissat404`) on g-invariant blocks with exact-one orbit coverage + sliding-window distinctness + symmetry breaking, plus upgraded C local search (with orbit-conflict minimization, swap/reversal/relocation/2-opt/LNS moves) and exhaustive enumeration of freely-acting permutations g.

## Outcome

- **Solved Rudoy's first `k = 4` base case `(18, 4)`:** `euler_orient.c` (tabu search on the quotient `(k-1)`-tuple graph `Q = D(n, k) / <g>` + Hierholzer's algorithm) found an explicit `<g>`-invariant universal cycle for `(18, 4)` of length `C(18, 4) = 3060` (linear cover length `3063 = C(18, 4) + 3`, exact minimum `m(18, 4) = 3063`) with `g = (0..16)^15 (17)` and block length `m = 180` in `959,505` iterations (<5 s):
  `./euler_orient 18 4 1 2000000 5 5 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 0 17`.
- Added `(18, 4)` to `blocks.json`, rebuilt `result.json` via `uv run python problems/k_subset_superstrings/search.py`, added good control `controls/verify/good/ucycle_18_4.json` and bad controls `ucycle_18_4_swapped.json` and `ucycle_18_4_bad_symbol.json`. Verified with `uv run python problems/k_subset_superstrings/verify.py` (all 20 entries pass) and `uv run pytest -q problems/k_subset_superstrings` (23 passed in 0.34 s).
- **Dead ends:** `(26, 4)` (`25+1` and `23+1+1+1`) reached `imb = 2` repeatedly in `euler_orient.c` without hitting `imb = 0`; `euler_sat.py` and SAT-LNS timed out at `free = 130`. `(15, 4)` hit `imb = 0` repeatedly without connectivity + coprime monodromy; `(14, 5)` reached `imb = 4`.

## Next question

Can a cycle-patching / min-cost-flow or longer SAT-LNS / ILP (HiGHS) formulation on `Q = D(26, 4) / <g>` close `imb = 2 -> 0` for `(26, 4)` and complete Rudoy's `k = 4` theorem unconditionally?
