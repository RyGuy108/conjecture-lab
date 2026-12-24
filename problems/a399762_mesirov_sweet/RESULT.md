# Result: A399762 and A398229: Mesirov-Sweet continuant counts over GF(2), terms for n = 23

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Terms for n = 23, no earlier source found (searches of 2026-12-18): **A399762(23) = 10758** (min N(g), attained by 2 polynomials, the first
being g = x^23 + x^16 + x^8 + x) and **A398229(23) = 22663994150072096** (sum N(g)^2). Two
programs that fill the histogram of N(g) differently agree on min, sum of squares and total
(388962975744 = 2^23 Fibonacci(24)), and both reproduce the published terms n = 1..20
(program A also n = 21, 22). OEIS pages re-read on 2026-12-18: both stop at n = 22. Not
submitted to OEIS (that needs Ryan's yes). These are OEIS extensions of moderate interest:
the Mesirov–Sweet conjecture itself (min N(g) >= 1) is already checked far beyond n = 23
(n <= 27 per the OEIS comment; through degree 33 by a preprint of the same author, as
reported in this round's notes but not located, see STATEMENT.md). If that preprint tabulates
min N(g), A399762(23) may already be known.

n = 24 was computed by program A only (unconfirmed, not in result.json): min N(g) = 17790,
sum N(g)^2 = 118668676316360320, total 1258710630400 = 2^24 Fibonacci(25) (see Dead ends).

## How it was checked

- `uv run python problems/a399762_mesirov_sweet/verify.py` (exit 0, about 6 s): shape,
  positive ints, agreement of the two programs, total = 2^n Fibonacci(n+1) for every n
  (an exact identity: it checks that every sequence was counted once), min * 2^n <= total
  and total^2 <= 2^n sumsq, n = 1..22 equal to OEIS, two programs for each new term, and
  n = 1..11 recounted by a third method (Euclidean algorithm on every pair (g, p), Python
  ints as GF(2) polynomials). Controls: 1 good, 9 bad. A wrong n = 23 value on which both
  programs agree cannot be caught by verify.py, except through the total.
- `search.py --run 20 --save` (1 min 26 s): both programs for n = 1..20, all equal to OEIS
  (data/runs_small.txt).
- Helper runs (2026-12-18, copied to data/): program A for n = 21, 22, 23 (255 s, 720 s,
  about 39 min wall under load; data/helper_res_ms3_n21_23.txt) and program B for n = 23
  (3530 s; data/helper_orig_n23.txt).
- Spot check of the minimum: `single_g_euclid.c` (Euclid over all p < g) gives N(g) = 10758
  for g = x^23 + 0x10102, 6978 for x^22 + 0x218f9a and 4372 for x^21 + 0x391ac, the first
  minimizers reported by program A (run 2026-12-18, 0.16 s for n = 23:
  `gcc -O2 -o /tmp/ng problems/a399762_mesirov_sweet/single_g_euclid.c && /tmp/ng 23 10102`).
  This checks the value at the minimizer, not that it is the minimum.
- `search.py --record` rebuilds result.json from data/.

## Review

None yet.

## Dead ends

- n = 24, 2026-12-18: both programs were started on one core each. Program B (plain
  recursion, one random histogram increment per sequence, 1.26 * 10^12 sequences) was
  stopped after 41 CPU minutes; from its n = 23 time (3530 s) and a factor of about 3.3
  to 4 per step it needs 3 to 4 hours, over this round's budget. Program A finished in
  4462 s wall (data/run_a_n24_single_program.txt): min = 17790 (attained by 1 g,
  g = x^24 + 0x7d02fa), sumsq = 118668676316360320, total = 1258710630400, which equals
  2^24 Fibonacci(25). `single_g_euclid.c` confirms N(x^24 + 0x7d02fa) = 17790 (0.3 s), but
  that does not confirm it is the minimum, and the sum of squares has no second check. These
  n = 24 values are single-program evidence only and are not recorded as terms; a run of
  program B (or another independent program) at n = 24 would confirm them.
