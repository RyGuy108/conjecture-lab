# Session: tabu-sat-bounds (2026-12-21)

Problem: [Small r-identifying codes in the binary hypercube Q_n](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** For which cells `2 <= r <= 5`, `7 <= n <= 12` can we construct an explicit r-identifying code in F_2^n strictly smaller than the EJC 2010 table (and below current bests `M_4(9) <= 13`, `M_5(11) <= 16`) that is not achievable by a linear code (ruling out Ranto DCC 2011)? In particular, can we resolve the cost-1/cost-2 near misses `M_4(7) <= 13`, `M_5(8) <= 20`, `M_2(8) <= 20`, `M_2(9) <= 31`, `M_4(11) <= 19`, and push `M_3(10) <= 24`, `M_3(11) <= 35`, `M_4(10) <= 15`, `M_5(10) <= 15`, `M_2(10) <= 56`, `M_2(11) <= 99`, and `n = 12` (`M_5(12) <= 21`, `M_4(12) <= 32`, `M_3(12) <= 66`)?
- **Hypotheses:** Codes are subsets `C ⊆ F_2^n` of size `K`; every `x ∈ F_2^n` must satisfy `I_r(C; x) = B_r(x) ∩ C ≠ ∅`, and `I_r(C; x) ≠ I_r(C; y)` for all distinct `x, y ∈ F_2^n`. Every claimed code is checked independently by `verify.py` using exact integer arithmetic over all `2^n` vertices.
- **Why it matters:** The previous session's basic simulated annealer (`search.c`) only improved two cells (`M_4(9) <= 13`, `M_5(11) <= 16`) while stalling at cost 1 or 2 on five other cells and weakening sharply at `r = 2` and `n >= 10`. Stronger algorithms (conflict-directed tabu search + LNS, SAT/SAT-LNS, and symmetric/antipodal ansatze) should either crack several open table cells or give strong evidence on tight cells like `M_4(7) = 13`.
- **First experiment:** Build a fast C solver `tabu.c` (`clang -O3`) with `O(|B_r|)` incremental open-addressing hash-table updates, exact conflict-vertex tracking (maintaining the set of uncovered/colliding vertices so candidate moves focus on resolving active conflicts), tabu tenure, 1-word and 2-word moves, and adaptive LNS/perturbation; benchmark on known tight targets (`M_4(9) = 13`, `M_5(11) = 16`), then attack the near-miss cells (`M_4(11) = 19`, `M_5(8) = 20`, `M_2(8) = 20`, `M_2(9) = 31`, `M_4(7) = 13`) and larger cells (`n = 10, 11, 12`). In parallel/follow-up, run PySAT (`cadical300`/`kissat404`) and SAT-LNS (fixing a subset of a cost-1/cost-2 code and solving the remaining words) on tight small cells (`M_4(7) = 13`, `M_5(8) = 20`, `M_2(8) = 20`) and test antipodal (`C = ~C`) / symmetric searches.
- **Falsified if:** Neither conflict-directed tabu/LNS, symmetric search, nor SAT/SAT-LNS reaches cost 0 in any new cell below the 2010 table (or below `M_4(9) <= 13`, `M_5(11) <= 16`).
- **Stop when:** All priority near-miss cells, `n = 10..12` targets, and SAT/symmetry experiments have been thoroughly explored within ~40 minutes of 1-2 core compute, leaving time to verify all new codes, add controls/tests, and update `RESULT.md` and `result.json`.
- **Changed since earlier attempts:** Replaces uniform random-move simulated annealing (`search.c`) with (1) conflict-directed incremental tabu search + 2-word swaps + LNS (`tabu.c`), (2) antipodal/symmetric search spaces, and (3) exact SAT / SAT-LNS (`cadical300`/`kissat404`) on tight cells.

## Outcome

- Literature recheck (2026-12-21) verified the `n = 12` cells of Charon–Cohen–Hudry–Lobstein (EJC 2010 / `newIdentifyingNcube.html`): `M_2(12) <= 177`, `M_3(12) <= 67`, `M_4(12) <= 33`, `M_5(12) <= 22`, and confirmed no newer tables for `r >= 2` beyond Ranto (DCC 2011, linear codes only, abstract read).
- **New nonlinear upper bounds (verified by `verify.py`, irreducible, cannot be in Ranto 2011):**
  - `M_2(11) <= 96` (4 below EJC 2010's 100), union of 6 cosets of a 4-dim subspace (`coset.c`, `k = 4, t = 6`).
  - `M_2(12) <= 176` (1 below EJC 2010's 177), union of 11 cosets of a 4-dim subspace (`coset.c`, `k = 4, t = 11`).
- **Linear codes below EJC 2010 (likely reproductions of Ranto 2011, not claimed new):**
  - `M_3(12) <= 64` (table 67; `[12,6]` linear code, also `D_3(13) <= 64`) and `M_4(12) <= 32` (table 33; `[12,5]` linear code).
- **Near-miss dead ends:** `hybrid.c`, `pt.c`, `tabu.c`, and `coset.c` did not reach cost 0 on `M_4(7)=13` (cost 1), `M_2(8)=20` (cost 1), `M_5(8)=20` (cost 1), `M_2(9)=31` (cost 1), `M_4(11)=19` (cost 2), `M_3(10)=24` (cost 4), `M_2(10)=56` (coset cost 8), or `M_2(12)=168` (coset cost 16).
- All 10 codes in `result.json`, 3 good controls, 23 bad controls, and 32 pytest tests pass (`uv run python problems/hypercube_identifying_codes/verify.py` and `uv run pytest -q problems/hypercube_identifying_codes`).

## Next question

Can longer `coset.c` runs (fixing the large-`t` bookkeeping bug) or coset-union + SAT-LNS drop `M_2(10) <= 56` (`k=3, t=7`, already cost 8 in 10 s) and `M_2(12) <= 168` (`k=3, t=21`, already cost 16 in 12 s), or settle `M_4(7) = 13` / `M_5(8) = 20` via exact SAT?
