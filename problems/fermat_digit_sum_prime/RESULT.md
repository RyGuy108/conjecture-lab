# Result: Prime digit sums of Fermat numbers beyond n = 11 (OEIS A108301)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

No prime a(n) for 12 <= n <= 30, where a(n) is the decimal digit sum of 2^(2^n)+1
(formal-conjectures `OeisA108301.conjecture`, `FormalConjectures/OEIS/108301.lean`, stays open).
New values beyond the OEIS b-file (n <= 27), each with a factor:

| n | digits of F_n | a(n) | factor |
| --- | --- | --- | --- |
| 28 | 80,807,125 | 363,621,635 | 5 |
| 29 | 161,614,249 | 727,264,094 | 2 |
| 30 | 323,228,497 | 1,454,462,846 | 2 |
| 31 | 646,456,994 | 2,909,138,567 | 29 |
| 32 | 1,292,913,987 | 5,818,129,073 | 31 |

n <= 30 is re-checked by `verify.py` on `result.json` (the status claim). n = 31, 32 are in
`terms_31_32.json`; verify.py on that file takes ~11 min, over the checker's 600 s limit, so it
was run once by hand (OK, 646 s) and is not part of the claim. a(n) for n <= 27 reproduces OEIS.

## How it was checked

- `python3 problems/fermat_digit_sum_prime/search.py 0 32 OUT.json` (GMP 6 `mpz_get_str` via
  `fermat_digitsum.c`, gcc 13, system libgmp.so.10; ~11 min total, n = 32 alone 371 s).
- `python3 problems/fermat_digit_sum_prime/verify.py` (default `result.json`, n = 0..30, claim
  [12, 30]): recomputes every expansion with CPython 3.13 `str(int)`, a different conversion
  algorithm, checks digit count, last 30 digits against F_n mod 10^30, digit sum mod 9, a full
  string -> int round trip for n <= 22, and each recorded factor (or trial division for primes).
  OK in 198 s.
- `python3 problems/fermat_digit_sum_prime/verify.py problems/fermat_digit_sum_prime/terms_31_32.json`:
  see the run note below.
- A separate CPython-only pass (n = 25..31, before the record) gave the same values.
- Controls: `controls/verify/good/` (n = 0..13) and 9 near misses in `bad/` (wrong sum, wrong
  digit count, float, bad factor, composite marked prime, range containing n = 11, gap, bad witness).

Trust note: both engines are exact, but the large-n check relies on two independent decimal
conversions agreeing (GMP and CPython) plus cheap consistency checks, not on a round trip for
n > 22 (CPython str -> int is ~9x slower per doubling; ~50 s at n = 26).

## Review

None yet.

## Dead ends

- No prime a(n) for 12 <= n <= 32 (searched). n = 33 (2.6e9 digits) not attempted: ~15 min and
  several GB in GMP on a shared machine.
- Parity: 16 of the 21 values a(12..32) are even (odd only at n = 21, 24, 28, 31, 32); a(n) ≡ 2 (mod 3)
  always (F_n ≡ 2 mod 3). No reason for the even bias was found; it is noted, not explained.

## Candidates screened in formal-conjectures (2026-12-12, clone `fcc65ae9`)

Mined `@[category research open]` statements (OEIS/ folder, 235 files) for existence questions a
finite search can settle with an exactly checkable witness:

1. **A108301 `OeisA108301.conjecture`** (chosen): `∃ n > 11, (a n).Prime`; a(n) < 10^10 so a hit
   is provable by trial division. OEIS data to n = 27; unreviewed c5-k4 audit to n = 25. Open.
2. A113257 `conjecture1/2` (next prime / next square of Σ (i^2)^((n-i+1)^2)): OEIS b-file to
   n = 30, no search bound stated; a quick Miller-Rabin probe found no probable prime for
   3 <= n <= 40 (not recorded). A hit would be a PRP only (thousands of digits).
3. A116150 `conjecture` (next prime after a(431)): b-file to n = 1000 by H. P. Dale; hits would
   be large PRPs, no proof.
4. A113271 `conjecture1`: the docstring already records an OEIS-comment error (a(5) = 135457,
   not 543); a(n) has ~2^(n-1) bits, so few feasible n.
5. A113258 (nontrivial perfect power after a(4) = 125): values grow like factorial towers.

No misformalization found in the five Lean statements read (definitions match OEIS).
