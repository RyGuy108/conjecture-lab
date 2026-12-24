# Result: A402762: ±1 polynomials with |f| >= 1 on the unit circle, term a(31)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

One term of OEIS A402762 with no earlier source found (searches of 2026-12-18): **a(31) = 120151336**. Two runs of the decision code (program A
with a 240-point grid and representatives e_0 = e_1 = +1; program B with a 211-point grid and
representatives e_0 = e_31 = +1) give the same value, with the 2 undecided polynomials of each
run decided exactly. Both programs reproduce every published term they were run on (A: all
of a(1..30); B: odd n <= 31). The two programs share their certification code, so they are
not independent in the way two separately written programs would be, and every decision other
than the border cases is made in double precision (next section). The OEIS page was re-read
on 2026-12-18: data a(0..30), keywords nonn,hard,more, no a(31). Not submitted to OEIS (that
needs Ryan's yes). This is an OEIS extension of moderate interest, not a theorem.

## Floating point

`program_b_e0en.c` (the helper's lw9.c; `program_a_e0e1.c` is the same code) uses double
precision for every decision except the border cases. Line numbers refer to
program_b_e0en.c.

- **Grid filter, rejects (line 91):** |f|^2 at 211 (A: 240) angles t_j = pi j/(M-1),
  updated incrementally along the Gray code and recomputed from scratch every 4096 steps
  (lines 138, 143); a polynomial is rejected if the minimum is below 1 - 1e-7.
- **Interval certification, rejects and accepts (lines 34-42, 125):** g(t) = |f|^2 - 1 and
  its first two derivatives are evaluated at interval midpoints by an angle-addition
  recurrence. g(m) < -1e-9 rejects. An interval is accepted when the Taylor lower bound
  g(m) - |g'(m)| h - L2 h^2/2 (or a quadratic model with an L3 h^3/6 remainder), minus a
  tolerance 1e-9 (1 + |g| + |g'| h), is positive. L2 = sum 2 k^2 |c_k| and
  L3 = sum 2 k^3 |c_k| are valid bounds on |g''| and |g'''|, but all of this is computed in
  double without directed rounding.
- **Zeros at t0 = pi p/q, q <= 12 (lines 98-118):** a float screen |g(t0)| <= 1e-3 picks
  candidates; whether g and its derivatives vanish at t0 is then decided exactly (integer
  reduction modulo a cyclotomic polynomial, `cyc_zero`). The sign of the first nonzero
  derivative D_J is taken in double (D_J < -1e-6 rejects; |D_J| <= 1e-6 goes to the border
  list), and the radius of the excluded neighbourhood (line 118) is computed in double.
  If no zero is found, g(t0) < -1e-9 in double rejects (line 103). The weights k^j c_k for
  the derivative test are formed in long double; for j = 12 and large k they can exceed
  2^64 and lose exactness (only reached if derivatives 1..11 all vanish at t0).
- **What the exact fallback covers:** only the polynomials that a program could neither
  reject nor certify (subdivision budget of 20000 or depth 34 exhausted, or |D_J| <= 1e-6,
  or no nonzero derivative up to order 12). These are printed as "B" lines and decided by
  `border_exact.py` (Yun squarefree decomposition and Sturm sequences over Fraction, exact).
  At n = 31 that is 2 polynomials per run (both satisfy the condition). The exact fallback
  does not revisit any float rejection or float certification: the other ~1.07 * 10^9
  decisions of each run rest on double precision with the margins above. The margins
  (1e-7, 1e-9, 1e-6) are several orders above the rounding error one expects for integer
  coefficients of size <= 32 and degree 31 (about 1e-11 or less), but no rigorous error
  bound is computed by the code.
- **Evidence for the float decisions:** both programs reproduce all published terms; the
  two runs at n = 31 use different grids and different orbit representatives (grid
  survivors 34321236 vs 36592878, rejections after the grid 3591664 vs 4830366) and give
  the same count; and `sample_check.py` re-decided 400 sampled n = 31 decisions of program B
  exactly (80 each: grid rejections, grid rejections with min |f|^2 in (0.99, 1), rejections
  after the grid, rejections at an exact zero at some pi p/q, certified acceptances) with 0
  disagreements (data/sample_check_n31.txt). Certified acceptances after a tangency
  exclusion did not occur in 20 million random draws, so that path was not sampled.
- verify.py itself uses no floating point; its exact recount covers only n <= 10.

## How it was checked

- `uv run python problems/a402762_unimodular_pm1/verify.py` (exit 0, about 14 s): shape,
  values divisible by 4, agreement of the programs on every n where both ran, a(1..30)
  equal to OEIS, two programs for each new term, and a(0..10) recounted by a third, exact
  method (all 2^(n+1) sign vectors, G(x) = |f|^2 - 1 as an integer polynomial in x = cos t,
  roots isolated with Sturm sequences over Fraction). The same recount gave a(11) = 416 and
  a(12) = 964 (run once, 100 s; not part of verify.py to keep it fast). Controls: 1 good,
  8 bad (among them a(30) = 81466132, program A's count before its 342 failing border
  cases were removed exactly). A wrong a(31) on which both programs agree cannot be caught
  by verify.py.
- `search.py --run 26 --save` (2 min 32 s): program A for n = 1..26 and program B for odd
  n <= 25, all equal to OEIS (data/runs_small.txt).
- Program B, n = 27 and 29 (70 s and 282 s; data/P27.log, data/P29.log): equal to OEIS.
- Helper runs (2026-12-18, copied to data/): program A for odd n = 5..31 (O*.log, L31.log)
  and even n = 24..30 (L*.log; a(28) and a(30) needed 59 and 342 border corrections), and
  program B for n = 31 (P31.log, 965 s). The B lines for n = 31 are data/L31.txt and
  data/P31.txt; `python3 problems/a402762_unimodular_pm1/border_exact.py data/L31.txt`
  re-decides them.
- `search.py --record` rebuilds result.json from data/ (and fails if a program's two runs
  of the same n differ).

## Review

None yet.

## Dead ends

- A fully exact count at n = 31 (exact rejection and certification of every polynomial)
  was not attempted: about 3.4 * 10^7 grid survivors at about 1 s each for the Python
  Sturm test is far over budget.
- Manyama's own programs (manman4/OEIS_04) bound their rounding errors more carefully but
  need PARI/GP or extra libraries and were not run.
