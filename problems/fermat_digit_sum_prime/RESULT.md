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
| 33 | 2,585,827,973 | 11,636,361,248 | 2 (= 2^5 · 79 · 89 · 51719) |

n <= 30 is re-checked by `verify.py` on `result.json` (the status claim). n = 31, 32 are in
`terms_31_32.json`; verify.py on that file takes ~11 min, over the checker's 600 s limit, so it
was run once by hand (OK, 646 s) and is not part of the claim. a(n) for n <= 27 reproduces OEIS.

a(33) (2026-12-13) is in `terms_33.json`, also outside the claim and not checked by verify.py:
it was computed by `chunked.py` with two gmpy2-based methods that agree, plus exact invariants
(below). a(28..33) are new data beyond the OEIS b-file (n <= 27); nothing was submitted to OEIS.
So no prime a(n) is known for 12 <= n <= 33 (verify-backed for n <= 30).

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

### a(33) without the full decimal string (2026-12-13)

GMP's mpz_get_str and CPython's str build the whole 2.6e9-digit string (about 10 GB), so
`chunked.py` cuts F_33 into decimal blocks from the bottom (repeated division by one block-size
power of ten, so only one big division is live at a time) and splits each block recursively; only
leaves of a few thousand digits are written as text. Two methods with different arithmetic:

- **A**: blocks of 2^27 digits peeled by gmpy2 `divmod(x, 10^(2^27))`, then `divmod` by
  10^(2^j) down to leaves of 2^16 digits, converted by GMP (`gmpy2.digits`), counted with numpy.
- **B**: blocks of 6144 · 2^15 digits; every split x = q·10^k + r is computed as
  (q, t) = divmod(x >> k, 5^k), r = t·2^k + (x mod 2^k) (division by an odd power of 5, different
  block and leaf boundaries); leaves of 6144 digits converted by CPython's own int -> str
  (longobject.c, not GMP), counted with `bytes.count`.

Each method reports the digit count, the histogram of digits 0..9, the digit sums over the 12
position classes mod 12, and the first and last 40 digits, and checks exactly:
sum(class[c] · 10^c) ≡ F_n (mod 10^12 − 1) (catches misplaced or corrupted leaves; implies
a(n) ≡ F_n mod 9), last 40 digits = F_n mod 10^40, and digit count and first 40 digits against
MPFR (correctly rounded log10 2 at 512 bits, with a margin check). A and B agree on all of these
for n = 33. Validation against recorded values: n = 0..22 (pytest, tools venv), n = 20, 24..30
(logged runs, all invariants OK), n = 31 and 32 (below; both match terms_31_32.json).

| n | method | a(n) | time | peak RSS (VmHWM) |
| --- | --- | --- | --- | --- |
| 31 | A | 2,909,138,567 | 314 s | 913 MiB |
| 31 | B | 2,909,138,567 | 332 s | 941 MiB |
| 32 | A | 5,818,129,073 | 779 s | 1793 MiB |
| 32 | B | 5,818,129,073 | 778 s | 1865 MiB |
| 33 | A | 11,636,361,248 | 1522 s | 3595 MiB |
| 33 | B | 11,636,361,248 | 1698 s | 3712 MiB |

Commands (tools venv: Python 3.13, gmpy2 2.3.2, GMP 6.3.0; one core; `ulimit -v 5242880`):
`OMP_NUM_THREADS=1 python problems/fermat_digit_sum_prime/chunked.py 33 A OUT.jsonl` and the same
with `B`; outputs copied into `terms_33.json` (run times rounded to whole seconds; the runs used
a copy of `chunked.py` that differs from the committed file only in its docstring). a(33) = 11,636,361,248 is even (factor 2; full
factorization 2^5 · 79 · 89 · 51719 by sympy), so not prime. `test_problem.py` re-checks the
record's cheap invariants with stdlib integers (A = B, class sums vs F_33 mod 10^12 − 1, mod 9,
last 40 digits, factor).

Trust note for a(33): both methods use GMP for the big divisions (different divisors and split
points); method B's leaves use CPython's conversion. The class-sum check ties every leaf's digits
and position to F_33 modulo a 40-bit modulus, independently of both. This is strong computational
evidence, not a verify.py check.

Trust note: both engines are exact, but the large-n check relies on two independent decimal
conversions agreeing (GMP and CPython) plus cheap consistency checks, not on a round trip for
n > 22 (CPython str -> int is ~9x slower per doubling; ~50 s at n = 26).

## Review

None yet.

## Dead ends

- No prime a(n) for 12 <= n <= 32 (searched). n = 33 (2.6e9 digits) not attempted: ~15 min and
  several GB in GMP on a shared machine.
- 2026-12-13: n = 33 done by `chunked.py` (above) in 3.6 to 3.7 GB, so the "not attempted"
  note above is superseded; a(33) is composite (even).
- a(34) not attempted: F_34 is 2.15 GB in binary. Peak memory of method A was 913, 1793, 3595 MiB
  at n = 31, 32, 33 (2.0x per n), giving about 7.2 GB at n = 34, over the 5 GB budget of this run.
  Any variant that divides F_34 with GMP holds F_34, GMP's normalized copy of the numerator and a
  quotient of nearly the same size, about 6.3 GB, so a smaller block size does not help. It needs
  a machine with about 8 GB free (about 1 hour per method at ~2.2x time per n).
- Parity: 17 of the 22 values a(12..33) are even (a(33) even too); earlier note: 16 of the 21 values a(12..32) are even (odd only at n = 21, 24, 28, 31, 32); a(n) ≡ 2 (mod 3)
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
