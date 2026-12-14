# Session: local-search-k7 (2026-12-14)

Problem: [q-ary covering codes K_q(n,R) for 6 <= q <= 21](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a code C in Z_7^7 with |C| <= 342 and covering radius 3 (so
  K_7(7,3) <= 342, below Kéri's 343)? Secondary cells, same engine, if time allows:
  K_6(7,2) <= 1295 (Kéri 1296), K_7(7,2) <= 2400 (Kéri 2401), K_7(8,5) <= 48 (Kéri 49).
- **Hypotheses:** none beyond the definitions: K_q(n,R) is the least |C|, C a subset of
  Z_q^n, with every word of Z_q^n within Hamming distance R of C. The incumbents are
  Kéri's 2011 table as parsed in Mapika/coldcase cov/bounds.json (commit 56a8cce, Aug 24
  2026), unchanged by arXiv:2608.19872 for these four cells.
- **Why it matters:** each of these upper bounds is inherited bookkeeping (Kéri keys c, f,
  e: K_7(7,3) <= K_7(6,2), K_6(7,2) <= K_6(3,1)K_6(4,1), K_7(7,2) <= 7K_7(6,2),
  K_7(8,5) <= K_7(7,4)); no code search on them is recorded in Kéri's keys, in
  arXiv:2608.19872, or in the coldcase sweep log (cov_sweep_state.json has no q = 6, 7
  entries). Redundancy M|B_R|/q^n is 3.5, 2.6, 2.3 and 4.6, where arXiv:2608.19872's
  engine improved several cells of similar redundancy (K_7(8,4): 343 -> 316).
- **First experiment:** a focused local search in C (pick an uncovered word u; candidate
  moves shift one coordinate of a codeword at distance R+1 from u onto u; exact
  incremental gain/loss counts; tabu on the moved codeword; random noise), started from
  a random code at M = 343 for K_7(7,3); on a cover, drop the codeword with fewest
  privately covered words and continue at M - 1. Every reported code is re-checked by
  verify.py (independent exact enumeration).
- **Falsified if:** the search cannot even reach M = 343 from random starts within
  ~10 min (then the engine is too weak for this cell), or it plateaus at M = 343 with a
  persistent residue of uncovered words at M = 342 over ~30 min of runs.
- **Stop when:** a verified code below the incumbent, or ~60 min of one-core search over
  the four cells without one.
- **Changed since earlier attempts:** first attempt in this repo; coldcase's recorded
  attempts did not cover these cells.

## Outcome

No code below an incumbent. K_7(7,3): from the extended linear [6,3]_7 code (343 words),
the search at M = 342 bottomed out at 29 uncovered words in 480 s and 30 in 180 s; from
random codes it does not reach 343 (1,499 uncovered at M = 360 after 300 s). Orbit-mode
codes (unions of translates of the repetition code) did worse. K_7(8,5) at M = 48: best
156 uncovered in 300 s from the linear [8,2]_7 code. K_6(7,2) at M = 1300 from random:
5,215 uncovered after 90 s, stopped. What is recorded instead: explicit linear codes
reproducing K_7(7,3) <= 343 and K_7(8,5) <= 49, checked by verify.py
(`uv run python problems/qary_covering_codes/verify.py`). Details in RESULT.md, Dead ends.

## Next question

With a faster engine (word-level counters plus a weighted objective on persistently
uncovered words, or several cores), does K_7(7,3) fall from the 29-uncovered state at
M = 342, and does K_6(7,2) <= 1295 fall from a direct-sum seed of 18 x 72 codewords?
