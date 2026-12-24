# Result: Prime digit sums of Fermat numbers beyond n = 11 (OEIS A108301)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

No prime a(n) for 12 <= n <= 30, where a(n) is the decimal digit sum of 2^(2^n)+1
(formal-conjectures `OeisA108301.conjecture`, `FormalConjectures/OEIS/108301.lean`, stays open).
Values beyond the OEIS b-file (n <= 27), published first elsewhere (STATEMENT.md, recheck
2026-12-19), each with a factor:

| n | digits of F_n | a(n) | factor |
| --- | --- | --- | --- |
| 28 | 80,807,125 | 363,621,635 | 5 |
| 29 | 161,614,249 | 727,264,094 | 2 |
| 30 | 323,228,497 | 1,454,462,846 | 2 |
| 31 | 646,456,994 | 2,909,138,567 | 29 |
| 32 | 1,292,913,987 | 5,818,129,073 | 31 |
| 33 | 2,585,827,973 | 11,636,361,248 | 2 (= 2^5 · 79 · 89 · 51719) |
| 34 | 5,171,655,946 | 23,272,411,850 | 2 (= 2 · 5^2 · 465448237) |
| 35 | 10,343,311,892 | 46,544,510,552 | 2 (= 2^3 · 181 · 32143999) |

n <= 30 is re-checked by `verify.py` on `result.json` (the status claim). n = 31, 32 are in
`terms_31_32.json`; verify.py on that file takes ~11 min, over the checker's 600 s limit, so it
was run once by hand (OK, 646 s) and is not part of the claim. a(n) for n <= 27 reproduces OEIS.

a(33) (2026-12-13) is in `terms_33.json`, also outside the claim and not checked by verify.py:
it was computed by `chunked.py` with two gmpy2-based methods that agree, plus exact invariants
(below). a(28..33) are beyond the OEIS b-file (n <= 27) and not new (STATEMENT.md, recheck 2026-12-19);
nothing was submitted to OEIS.
So no prime a(n) is known for 12 <= n <= 33 (verify-backed for n <= 30).

a(34) (2026-12-13, later session) is in `terms_34.json`, also outside the claim and not checked
by verify.py: `chunked.py` in split mode (below), which never builds F_34, with two methods that
agree and pass the same exact invariants, peak 3.8 GB (3822 MiB). a(34) = 23,272,411,850 is even, so not
prime: no prime a(n) is known for 12 <= n <= 34.

a(35) (2026-12-13, a35-three-part session) is in `terms_35.json`: 46,544,510,552, even, so not
prime. Like a(33) and a(34) it was computed by two `chunked.py` methods (A and B of the
three-part split below, with different cut points, chunk sizes, blocks and leaf conversions) that
agree on every recorded statistic and each pass every exact invariant; not checked by verify.py
(which covers n <= 30 only). (Method B finished after the session; until then the value was recorded
as method A only.) So no prime a(n) is known for 12 <= n <= 35 (verify-backed for n <= 30).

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

### a(34) without building F_34 (2026-12-13, split mode)

Dividing F_34 itself (2.15 GB in binary) holds F_34, GMP's normalized copy and a same-size
quotient at once (about 7 GB). `chunked.py N {A,B} OUT split SPOOL_DIR` never builds F_n or any
power of two: with E = 2^n and a split point of k digits,
F_n = H · 10^k + L, L = 2^k · (2^(E-k) mod 5^k) + 1, H = floor(2^(E-k) / 5^k)
(because 10^k = 2^k · 5^k). Both come from one long division of the implicit power 2^(E-k) by
d = 5^k: the remainder starts at 2^a0 < d and each step is (q, R) = divmod(R · 2^s, d), so only
d, R and one s-bit quotient chunk are live; the chunks (the bits of H) go to a disk file. Then L
(exactly k digits, leading zeros included) is processed by method A or B's block machinery, freed,
and H is reloaded from the file and processed at offset k. At n = 34, d is 0.74 GB, L and H about
1.1 GB each (the size of F_33).

| method | block | split k (digits) | chunk s (bits) | leaves |
| --- | --- | --- | --- | --- |
| A | 2^(n-7) digits | 19 blocks = 2,550,136,832 | 2^(n-5) | GMP, 2^16 digits |
| B | 6144 · 2^(n-19) digits | 13 blocks = 2,617,245,696 | 3 · 2^(n-7) | CPython str, 6144 digits |

At n = 28..31 the peak is in the long division (GMP's FFT scratch for the chunk-by-divisor
product grows with the chunk size); at n = 34 the division peaked at 3774 MiB (A) and 3462 MiB
(B), and processing L and H at 3774 and 3822 MiB. Validation of the same code against the recorded values, all invariants OK
(times are wall clock on a shared VM, load 4 to 7 on 4 cores during n = 28..31):

| n | A: s, peak | B (s = 3·2^(n-7)): s, peak |
| --- | --- | --- |
| 28 | 34 s, 106 MiB | 65 s, 86 MiB |
| 29 | 92 s, 181 MiB | 145 s, 152 MiB |
| 30 | 266 s, 290 MiB | 270 s, 274 MiB |
| 31 | 625 s, 496 MiB | 546 s, 496 MiB |
| 34 | 4631 s, 3774 MiB | 4820 s, 3822 MiB |

a(34): both runs give 5,171,655,946 digits, a(34) = 23,272,411,850, the same digit histogram,
position-class sums mod 12, first 40 digits 9274364370190091687754290625551970100706 and last 40
digits 6553925059309647891176171506266397474817, and both pass every invariant. The long division
took 1034 s (A, 17 chunks) and 1175 s (B, 22 chunks). Commands (tools venv, `ulimit -v 6291456`,
one thread): `python problems/fermat_digit_sum_prime/chunked.py 34 A OUT.jsonl split SPOOL` and
the same with `B` (the A run used a copy of `chunked.py` that differed from the committed file
only in method B's chunk size and the docstring; the B run used the committed code); `test_problem.py` re-checks the record's cheap invariants with stdlib integers
(A = B, class sums vs F_34 mod 10^12 − 1, mod 9, last 40 digits, digit count against integer
bounds on log10 2, factor) and runs the split mode on n = 23..25 against `result.json`.

Trust note for a(34): as for a(33), both methods use GMP for the big divisions, here also for the
shared kind of top split (long division by 5^k, with different k and chunk sizes); method B's
leaves use CPython's conversion. The class-sum check ties every digit and its position to F_34
modulo 10^12 − 1, independently of both. Strong computational evidence, not a verify.py check.

### a(35): three-part split (2026-12-13, a35-three-part session)

F_35 has 10,343,311,892 digits (4 GiB in binary). The two-part split would hold pieces of half
of F_35 (about 7.6 GB). `chunked.py N {A,B} OUT split3 WORK_DIR` (`method_split3`) cuts F_n in
three, F_n = H · 10^k2 + M · 10^k1 + L, with two long divisions and no live number above about
a third of F_n:

1. long division of the implicit power 2^(E-k1) by 5^k1 (as in the two-part split): the
   remainder gives L = 2^k1 · (2^(E-k1) mod 5^k1) + 1, the quotient Q1 = floor(F_n / 10^k1)
   is spooled to disk;
2. L (exactly k1 digits) is processed at offset 0;
3. Q1 = H · 10^(k2-k1) + M by method B's split rule (y = Q1 >> (k2-k1), (H, t) = divmod(y,
   5^(k2-k1)), M = t · 2^(k2-k1) + (Q1 mod 2^(k2-k1))), where y is read from the spool file
   top-down in s-bit chunks (`stream_split_spool`, a long division whose remainder stays below
   the divisor) and H is spooled;
4. M (exactly k2-k1 digits) is processed at offset k1, then H at offset k2.

Each stage checkpoints to WORK_DIR (spool files, the next piece, the pickled digit statistics),
so an interrupted run resumes after its last finished stage (tested in pytest).

| method | block | cuts k1, k2 (blocks) | chunk s (bits) | leaves |
| --- | --- | --- | --- | --- |
| A | 2^(n-7) digits | 13, 26 (of 38.5) | 2^(n-6) | GMP, 2^16 digits |
| B | 6144 · 2^(n-19) digits | 9, 17 (of 25.7) | 3 · 2^(n-8) | CPython str, 6144 digits |

Validation against result.json / terms_31_32.json, all invariants OK (wall clock on the shared
VM at load 6 to 10 on 4 cores; peak = VmHWM, the largest of the stages; `ulimit -v 6800000`):

| n | A: time, peak | B: time, peak |
| --- | --- | --- |
| 28 | 65 s, 81 MiB | 68 s, 65 MiB |
| 29 | 126 s, 131 MiB | 156 s, 124 MiB |
| 30 | 380 s, 241 MiB | 340 s, 229 MiB |
| 31 | 692 s, 477 MiB | not run (time) |

The A rows (n = 28..31) ran with an earlier version of `stream_split_spool` that formed
(R << s) + c while R was still live (one extra remainder-sized copy; at n = 31 the second
division peaked at 477 MiB against 335 MiB for the first). The committed version divides R << s
first and adds the chunk c afterwards (one possible correction); B's rows n = 29, 30, the
pytest cases (n = 21..24 and a resume test, both methods) and the n = 35 run use it.

At n = 35, method A (`chunked.py 35 A OUT split3 WORK`, `ulimit -v 6800000`, one thread):

| stage | time | peak RSS | peak virtual |
| --- | --- | --- | --- |
| div1 (43 chunks of 2^29 bits, divisor 5^k1 ≈ 1 GB) | 3412 s | 4692 MiB | 5942 MiB |
| low (L, 13 blocks) | 1901 s | 5168 MiB | 5942 MiB |
| div2 (37 chunks, streamed) | 1321 s | 5445 MiB | 6464 MiB |
| mid (M, 13 blocks) | 1826 s | 5445 MiB | 6464 MiB |
| high (H, 12.5 blocks) | 1757 s | 5445 MiB | 6464 MiB |
| total | 10226 s | 5445 MiB | 6464 MiB |

Method B at n = 35 (`chunked.py 35 B OUT split3 WORK`, one thread; cuts k1 = 3,623,878,656 and
k2 = 6,845,104,128 digits against A's 3,489,660,928 and 6,979,321,856):

| stage | time | peak RSS | peak virtual |
| --- | --- | --- | --- |
| div1 (56 chunks of 3 · 2^27 bits) | 3279 s | 4640 MiB | 5560 MiB |
| low (L, 9 blocks) | 2070 s | 5595 MiB | 5708 MiB |
| div2 (48 chunks, streamed) | 1456 s | 5595 MiB | 5729 MiB |
| mid (M, 8 blocks) | 1610 s | 5595 MiB | 5729 MiB |
| high (H, 8.7 blocks) | 1872 s | 5693 MiB | 5814 MiB |
| total | 10296 s | 5693 MiB | 5814 MiB |

B was first started at 12:09 UTC; the machine rebooted at 14:42 and B was started again at
14:42:48 on the same work directory, finishing at 17:34. Its five stage times sum to 10,286.5 s
of the restarted process's 10,296.1 s, so the restarted process ran every stage itself and
resumed none from the first attempt (why the first attempt left nothing to resume was not
determined). The launch line of the restarted run (`ulimit -v`, environment) is not in its log;
its peak virtual size, 5814 MiB, is below the 6640 MiB used as the limit for A. The B run used
the committed `chunked.py` (unchanged since before the first B start).

Result: 10,343,311,892 digits (also equal to floor(2^35 · log10 2) + 1 from integer bounds on
log10 2), a(35) = 46,544,510,552 = 2^3 · 181 · 32143999 (sympy), first 40 digits
8601383447105145605191925143424168089516, last 40 digits 2210552397171350848831200380341354233857;
digit histogram and position-class sums in `terms_35.json`. Every invariant holds (class sums vs
F_35 mod 10^12 − 1, a(35) mod 9, last 40 digits vs F_35 mod 10^40, digit count and first 40
digits vs MPFR). Method B gives the same digit count, a(35), digit histogram, 12 position-class
sums and first and last 40 digits, with 1,703,936 CPython-converted leaves of 6144 digits against
A's 159,744 GMP leaves of 2^16 digits, and passes the same invariants. The A run used the committed `chunked.py` except two later edits that do not
touch method A's path at n = 35 as run: `load_spool` now skips the leading zero bytes of the top
spool (the second division's first ~15 quotient chunks are zero) and reads bytes straight into
an mpz, and method B's engine sets the int -> str digit limit itself (an order dependence in
pytest).

Trust note for a(35): as for a(33) and a(34), two methods agree (until method B finished, this
note said one method only). Both methods use GMP for the two big long divisions (by powers of 5, with
different exponents and chunk sizes); the pieces are processed with different blocks and leaf
conversions (GMP vs CPython). The class-sum check ties every digit and its position to F_35
modulo 10^12 − 1, independently of both. Strong computational evidence, not a verify.py check.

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
- 2026-12-13 (a34-split session): a(34) done in 3.8 GB by the split mode above, so the
  "a(34) not attempted" note is superseded. Dead end within it: method B's first chunk size
  s = 3 · 2^(n-6) bits peaked at 353 and 758 MiB at n = 30, 31 (1.5x the chunk gives 1.5x the
  peak: GMP's product scratch is sized by divisor plus chunk), extrapolating above 6 GB at n = 34;
  halving the chunk brought it to 274 and 496 MiB (the a(34) run used the halved chunk). Smaller
  chunks cost time: each step's cost is set by the divisor size, so total time grows like 1/s.
- 2026-12-13 (a35-three-part session): the two-part split at n = 35 was not tried (it would
  hold pieces of half of F_35, about 7.6 GB extrapolated from 3.8 GB at n = 34); the three-part
  split above stayed at 5.4 GB resident but 6.3 GiB virtual, close to the 6.5 GiB `ulimit -v` (6800000 KB):
  the second division also holds Q1 mod 2^(k2-k1) (0.44 GB) for its whole length. Its first
  version of the streamed step formed (R << s) + c while R was live (one extra remainder copy;
  at n = 31 the second division peaked at 477 MiB against 335 MiB for the first); fixed before the n = 35 run. Time, not memory, is now the limit: 2h50m
  per method at n = 35, so the second method did not fit in a 4.5-hour session.
- 2026-12-13 (after the a35-three-part session): method B at n = 35 was then run on its own
  (10296 s) and agrees with A, so the "second method did not fit" note above is superseded.
- Parity: a(35) is even too (19 of the 24 values a(12..35); a(35) now by two methods). Earlier note: a(35) single-method at first. Earlier: 18 of the 23 values a(12..34) are even (a(34) even too); before that 17 of the 22 values a(12..33) are even (a(33) even too); earlier note: 16 of the 21 values a(12..32) are even (odd only at n = 21, 24, 28, 31, 32); a(n) ≡ 2 (mod 3)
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
