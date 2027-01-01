# Result: OEIS A083753: smallest palindrome with exactly n divisors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

31 values of A083753 past the OEIS data, which stops at n = 45; no earlier published source was found
for them (searches of 2026-12-21; Zenodo and figshare not searched, the gfis/OEIS-mat table of small
values only partly read). Every composite n in 46..100 is settled
except the odd n 49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99. Lower bounds for these
(round 8):

| n | no palindrome below | how |
| --- | --- | --- |
| 51, 55, 57, 65, 69, 77, 85, 87, 93, 95, 99 | 10^40 | every palindromic square below 10^40 listed (palsq.c to 32 digits, palsq2.c 33..40), roots factored |
| same | 10^45 | conditional: the OEIS A002779 b-file's squares (through 45 digits), roots factored; holds if that b-file is complete |
| 49, 91 | 10^96 | every palindromic 6th power below 10^96 listed (palpow.c): only 1 |

So each of these a(n) is 0 or > 10^40 (C search; > 10^45 if the A002779 b-file is complete),
and a(49), a(91) are 0 or > 10^96 (C search). For 49 and 91 every shape of P is a 6th power
(exponents 48 or 6,6; 90 or 12,6), so zero there would follow from the open conjecture that no
palindrome > 1 is a 5th or higher power. Prime n (zero under the same conjecture) are not
claimed.

| n | a(n) | factorisation | minimality in verify.py |
| --- | --- | --- | --- |
| 46 | 464830767038464 | 2^22 * 110824291 | shape |
| 48 | 27972 | 2^2 * 3^3 * 7 * 37 | shape |
| 50 | 6739779376 | 2^4 * 11^4 * 28771 | shape |
| 52 | 420737024 | 2^12 * 59 * 1741 | shape |
| 54 | 657756 | 2^2 * 3^2 * 11^2 * 151 | shape |
| 56 | 63936 | 2^6 * 3^3 * 37 | shape |
| 58 | 4815463645184 | 2^28 * 17939 | shape |
| 60 | 882288 | 2^4 * 3^2 * 11 * 557 | shape |
| 62 | 8400713609063170048 | 2^30 * 7823774227 | shape |
| 63 | 69696 | 2^6 * 3^2 * 11^2 | squares |
| 64 | 63336 | 2^3 * 3 * 7 * 13 * 29 | shape |
| 66 | 616303616 | 2^10 * 59 * 101^2 | shape |
| 68 | 40349794304 | 2^16 * 17 * 36217 | shape |
| 70 | 67989398976 | 2^6 * 3^4 * 13115239 | shape |
| 72 | 48384 | 2^8 * 3^3 * 7 | shape |
| 74 | 63533612623632621633536 | 2^36 * 924535745051 | shape |
| 75 | 12321224243244944234242212321 | 3^4 * 37^4 * 9009090991^2 (= 111001010100111^2) | c_squares (C only) |
| 76 | 4490907090944 | 2^18 * 997 * 17183 | shape |
| 78 | 405504 | 2^12 * 3^2 * 11 | shape |
| 80 | 272272 | 2^4 * 7 * 11 * 13 * 17 | shape |
| 81 | 4008004 | 2^2 * 7^2 * 11^2 * 13^2 | squares |
| 82 | 211417683915979519386714112 | 2^40 * 192283263382687 | shape |
| 84 | 234432 | 2^6 * 3^2 * 11 * 37 | shape |
| 86 | 61020126646252925264662102016 | 2^42 * 13874370471570029 | shape |
| 88 | 40111104 | 2^10 * 3 * 11 * 1187 | shape |
| 90 | 44100144 | 2^4 * 3^2 * 11^2 * 2531 | shape |
| 92 | 2114151514112 | 2^22 * 11 * 45823 | shape |
| 94 | 2382157605121755571215067512832 | 2^46 * 33852495635098813 | shape |
| 96 | 219912 | 2^3 * 3 * 7^2 * 11 * 17 | shape |
| 98 | 48789998784 | 2^6 * 3^6 * 1045739 | shape |
| 100 | 861161168 | 2^4 * 7 * 19^4 * 59 | shape |

21 of these (all below 10^12) were found by the earlier screen; not in that screen: a(46),
a(58), a(62), a(74), a(75), a(76), a(82), a(86), a(92), a(94).

How minimality is backed, per method (verify.py, Python integers only):

- **shape** (28 even n): from n alone, verify.py lists pairs (t, B) such that every P with
  tau(P) = n and P < a(n) is divisible by p^t for a prime p <= B. Lemma: the exponents of P
  plus one multiply to n; for an exponent multiset and a threshold t, the least prime with
  exponent >= t satisfies p^(sum of exponents >= t) <= P. It then lists every palindrome below
  a(n) divisible by such a p^t and factors each. For n = 2p or 4p (p prime) this is p^(p-1)
  with p in {2, 3} (or {2, 3, 5} for n = 46): e.g. n = 94 needs 2^46 or 3^46, and there are
  exactly 35 palindromes below a(94) divisible by either, none with 94 divisors. The listing
  is a prefix/residue scan (the first j digits fix the last j, hence k mod 10^j/gcd for
  P = k*q^t), a different algorithm from the C meet-in-the-middle search; both find the same
  129 palindromes below 10^31 divisible by 2^46.
- **squares** (63, 81): tau(P) odd iff P is a square; every x with x^2 < a(n) is checked.
- **c_squares** (75): rests on palsq.c, which lists all palindromic squares below 10^32
  (485 of them); a(75) is the only one with 75 divisors. Not re-checked in Python (the root
  range is 10^14). palsq.c's prefix method agrees with a plain root scan for 14..17 digits,
  and palsq2.c (a different method) reproduces its 485 squares exactly.
- **bounds** (open odd n, `bounds` in result.json): verify.py checks each bound's n (odd,
  composite, not a term), that "c_squares" bounds do not exceed the recorded scans (all
  lengths 1..40 have a finished `count` line), and, with its own factorisation, that no
  recorded palindromic square (1..40 digits) and no b-file square (39..45 digits) has a
  bounded divisor count; the b-file's 39..40-digit terms must equal palsq2.c's list. For
  "c_sixth_powers" it checks from n alone that every exponent pattern is a 6th power.
  Completeness of the C lists is not re-checked in Python (about 10^10 search nodes).

Odd n left open: every palindrome with an odd number of divisors is a square. Round 8 listed
every palindromic square with 33..40 digits (palsq2.c; 596 squares: 153, 1, 98, 3, 209, 0,
132, 0 per length) and factored each root: none has 49, 51, 55, 57, 65, 69, 77, 85, 87, 91,
93, 95 or 99 divisors (nor 21, 33, 35, 39). Cross-check with OEIS A002779's b-file (read
2026-12-21): its cumulative positions at 32..38 digits (486, 639, 640, 738, 741, 950, 950,
index 1 being 0) equal ours, and its 132 terms with 39 digits and none with 40 equal
palsq2.c's list exactly. Its 990 terms with 39..45 digits (transcribed in
`data/a002779_b951_1940.txt`) have roots that factor to no open divisor count either; their
divisor counts are 3^a 5^b 7^c 11^d with tau in {3, 9, 15, ..., 164025} (75 once). If that
b-file is complete through 45 digits, the bound is 10^45.

For n = 49 and 91, palpow.c (k = 6) lists every palindromic 6th power with 1..96 digits: only
1 (C only). This is a check of the k = 6 case of Simmons's conjecture below 10^96; we found no
stated search bound for 6th powers to compare with (D. Wasserman's 10^48 in A090315 is for
numbers with a prime divisor count whose reversal has the same count, not for 6th powers).

Side note: no palindromic square below 10^40 (C) or in the b-file to 45 digits has 21, 33,
35 or 39 divisors, so the OEIS remark "if positive, a(21), a(33), a(35), a(39) >= 10^31"
extends to 10^40 (not part of the claim).

Reproduction of OEIS: the exhaustive C scan of all palindromes with <= 14 digits gives every
listed value a(1..45) below 10^14 and no palindrome below 10^14 for the zero entries.

## How it was checked

- `python3 problems/a083753_palindrome_divisors/search.py run` (gcc 13.3 -O2, run on a shared
  4-core machine under nice): `paltau` 1..14 digits (about 2 minutes; 1..12 digits 12 s),
  `palmod` runs in RUNS (80 s), `palsq` 1..32 digits (about 3 minutes). Raw outputs in
  `data/`. Then `python3 problems/a083753_palindrome_divisors/search.py collect` writes
  `result.json` and asserts that every prime q with q^e below each structured value is covered
  and that no candidate was left unfactored.
- Round 8: `palsq2 33 40` (gcc 13.3 -O2; 1514 s wall, about 20 CPU minutes, under nice on a
  shared, overloaded 4-core machine) -> `data/palsq2_L33_40.txt`; `palpow 6 1 96` (244 s) ->
  `data/palpow_k6_L1_96.txt`; `search.py collect` adds the 28 bounds to `result.json` (terms
  unchanged).
- `python3 problems/a083753_palindrome_divisors/verify.py` (CPython 3.13, 80 s): all 31 terms
  and 28 bounds.
- Controls: good `small_mixed`, `forced_92_76_58`, `c_squares_75`; bad: non-minimal values
  for 46, 48 (shape and scan), 63 and 81 (squares), wrong tau, non-palindrome, squares for
  even n, scan above 10^9, c_exhaustive above its bound, c_squares for even n or above its
  bound, n out of range, duplicate n, unknown method, extra or missing key, empty terms, wrong
  sequence, a float, truncated JSON.
- `PYTHONPATH=src python3 -m pytest -q problems/a083753_palindrome_divisors`: tau and factor
  against brute force; OEIS a(1..45) reproduced (Python below 10^7, C data below 10^14);
  prefix/residue listing against brute force; the shape lemma on every palindrome below 10^6;
  palmod and palsq against Python for <= 9 digits; recorded result and controls.
- Round 8 tests (pytest): palsq2 against a plain root scan (1..14 digits) and palsq's record
  (15..24 digits); palsq2's exact test above 2^128 on sparse roots; palpow against a root scan
  for k = 3..6 (to 4k digits); recorded cumulative counts against the A002779 b-file
  positions. During the session: palsq2 reproduced palsq's 485 squares (1..32 digits) exactly;
  palsq2's quick and exact tests agreed with Python on 9001 roots of 15..22 digits (1133
  palindromic squares of 29..43 digits, near misses, random); palpow found every palindromic
  cube to 45 digits and 4th power to 60 digits among roots with digits 0..2 (62 and 15), and
  its two versions agree there (55 cubes to 42 digits, 15 4th powers to 60).
- Tests of the C programs during the session: palmod meet-in-the-middle against a plain scan
  of every palindrome (17, 18 digits; q = 2, 3, 5, 7), against multiples k*q^e and the prefix
  scan (13..18 digits); palsq prefix method against the root scan (14..17 digits).
- Factoring: C uses Miller-Rabin with bases 2..37 (deterministic below 3.3e24) and Pollard
  rho on 64-bit cofactors; candidates whose cofactor stayed above 2^64 are flagged
  "unresolved" (none in the ranges used; they start at 33 digits for 2^40).

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/a083753_palindrome_divisors_check.py`. A number with n
divisors is a multiple of q^(l-1) for a prime q, l the largest prime factor of n; it lists every
smaller palindrome of that kind and counts its divisors with sympy (22 s). It covers the 12 claims
in claims.toml. The other 19 values, and the statements about the 13 odd n left, were not checked
again; a(75) was checked as an upper bound only. This is not a review of the statement or of the
literature check.

### Audit note by account D, 2027-01-01: the argument inside verify.py

Account A's audit of 2027-01-01 found that no other model had read the short argument in verify.py that turns its finite computation into the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4C), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: the claimed terms hold; one recorded bound is not tied to the data.**

- *By the helper (read in its report):* derived again: the lemma on shapes (for an exponent pattern and a threshold t the least prime with exponent >= t satisfies p^t | P with p bounded by a root of P, and any threshold is sound), the listing of the palindromes divisible by a prime power, "tau odd exactly for squares", and that every pattern for n = 49 and 91 is a sixth power. Computed with its own program: all 1,099,998 palindromes below 10^11 factored, and the first palindrome for each number of divisors equals the record for all 21 terms below 10^11; for the 9 terms above 10^11 no smaller palindrome with tau = n, by a lemma of its own; all 31 recorded terms are palindromes with tau = n.
- **`c_sixth_powers_below` is not tied to the data file.** A record with this bound raised to 10^500 is accepted (exit code 0, run again by the reviewer), unlike `c_squares_below`. The recorded value 10^96 is supported by the 96 count lines of the data file (checked by the helper), and these bounds are not in claims.toml, so no claim is affected.
- *Answer by account A, 2027-01-01, not reviewed:* verify.py now refuses a `c_sixth_powers_below` above 10^k, where k is the number of lengths with a count line in the data file; one bad control (10^97) is new.
- *Gap, as claims.toml already says:* the minimality of a(75) and the 28 bounds rest on the C programs, which were not opened in this audit.
- *Not checked:* the C programs; squares between 10^16 and 10^40; the definition against the OEIS page.

### Audit note by account D, 2027-01-01: completeness of palsq.c, palsq2.c, palpow.c and palmod.c

Auditor: account D on `claude-fable-5-2`, alone, no helper. Checkout at commit `799ec61fb84a0d8a460238688778737b5f25c25d` when the audit began; during it the checkout moved to `47f4a4cc3ffdd064802d8d10ef2b71cacac00cf3`. `git diff` shows the four C programs, search.py, STATEMENT.md, claims.toml, the data files and the entry in `status.toml` the same at both commits; in between, commit `5046d00b` changed RESULT.md, six lines of verify.py (the bound for 6th powers is now tied to the data file; read) and one bad control. `git status` shows the folder unchanged from the second commit. Correctness only; novelty is not judged. No file of the folder is changed. Machine: Apple silicon (arm64), Apple clang 21, not the gcc 13.3 of the record. **Result: the recorded lists are complete; no error in a claim. One program is not portable as written (point 1).**

**What the claims need.** Each program must find every object in its range: palsq.c every palindromic square with 1..32 digits; palsq2.c every one with 33..40 digits; palpow.c (k = 6) every palindromic 6th power with 1..96 digits; palmod.c every palindrome of a given length divisible by q^e.

**Which claims rest on which program** (traced through search.py `collect` and verify.py):

- palsq.c: that a(75) is the least (term with `min = c_squares`; verify.py checks only "n odd, a below the bound"). Also the divisor counts of the smaller squares, which only palsq.c computes. With palsq2.c: the 13 bounds "no palindrome below 10^40" for n = 49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99.
- palsq2.c: those 13 bounds, for 33..40 digits.
- palsq.c, palsq2.c and the OEIS A002779 b-file: the 13 conditional bounds 10^45 (the b-file alone for 41..45 digits).
- palpow.c: the 2 bounds 10^96 for n = 49, 91.
- palmod.c: no claim. verify.py reads none of its output. The 9 values it found first (46, 58, 62, 74, 76, 82, 86, 92, 94) are proved least by verify.py's own listing. Only the "Ranges searched" lines of RESULT.md rest on it.

These are the statements of `status.toml` on a(75), 10^40, 10^45 and 10^96; claims.toml claims none of them (a(75) only as an upper bound).

**Read line by line:** palsq.c, palsq2.c, palpow.c, palmod.c, search.py; the docstring and the bounds part of verify.py; STATEMENT.md, RESULT.md, claims.toml.

**Re-derived.**

- palsq.c. Below 14 digits every root is tried. From 14 digits: a 7-digit prefix A fixes the last 7 digits, so x^2 = rev(A) mod 10^7; the table holds every root mod 10^7; x runs over that class in the exact root interval of the prefix (integer square roots, corrected after the floating guess). The first digit of a palindromic square is its last, one of 1, 4, 5, 6, 9. All products fit 128 bits below 10^32.
- palsq2.c. Digit j of x^2 from the recurrence v = C + 2rd + d^2 10^j (all below 10^17 for depth at most 15). The root interval of a prefix is computed in double; the error of sqrt and of one product is below 10^-15 relative and the margin is 10^-13 relative plus 4, so the computed interval contains the true one. A class with no member in it is dropped, every member of a small class is tested exactly. The quick test compares the last 15 digits (exact) with the first 15 (long double); with a 64-bit significand the error of the first 15 digits is below 3 * 10^-4 (taking powl as right to one unit in the last place), and the program passes a candidate on whenever the value is within 0.01 of an integer, so a true palindrome is never refused.
- palpow.c. Digit j of (r + d 10^j)^K is digit j of r^K plus K r^(K-1) d, mod 10, for j >= 1 (binomial; 2j >= j + 1). Intervals, margins and the quick test in long double: errors below 10^-16 relative with a 64-bit significand, against margins 10^-15 and 10^-14. The final test multiplies out x^K exactly.
- palmod.c. Prefix scan (q prime to 10): P = kM, k = rev(A) M^-1 mod 10^j, inside the interval of the prefix A. Meet in the middle: each palindrome is one outer part and one inner part; the pruning of the outer digits is sound because 10^(j+1) divides every later weight when 2(j + 1) <= L; keys cut to 64 bits only add false matches, and P mod M is tested exactly. tau128 is right (a cofactor below 9973^2 after the trial division is 1 or prime).

**Computed** (own programs, delivered with this note: `a083753_palindrome_divisors_audit_fable_own.c` and `.py`; the C program decides everything by exact integer comparison of x^K with A * 10^e, a floating guess only says where the stepping starts):

- Own exact search, squares with 2..40 digits: 1,078 palindromic squares, the same roots as `data/palsq_L1_32.txt` and `data/palsq2_L33_40.txt`, length by length (33..40: 153, 1, 98, 3, 209, 0, 132, 0). 3,511,851,450 nodes; 735 s (2..38), 632 s (39), 829 s (40). One digit: 1, 4, 9 by trying every root. Squares to 13 digits by trying every root below 3.2 * 10^6: 55, equal to both.
- Own exact search, 6th powers with 2..96 digits: none (70,070,860 nodes, 106 s). It does meet the near misses (10^k + 1)^6, k = 10..15, whose outer 18 digits mirror. Every x < 10^6 tried: only 1. So the record of palpow.c (one hit, x = 1) is confirmed.
- Divisor counts of all 1,081 recorded squares with sympy: equal to palsq.c's on its 485 lines. Two squares have 75 divisors, a(75) and a 33-digit one; none below a(75). None has one of the 13 open counts, nor 21, 33, 35, 39.
- The folder's programs compiled here. palsq (arm64) 1..26 digits and its root scan 14..16: equal to the own list. palsq2 built for x86_64 (80-bit long double, run under emulation) 1..31 digits: 484 squares, equal. palpow x86_64, k = 3..9, to 39, 52, 55, 66, 63, 64, 63 digits: equal to trying every root (to 18, 24, 25, 36, 35, 40, 45 digits) and to the own exact lists for k = 3..6; arm64 also for cubes to 45 digits (61 with 2 or more digits) and 4th powers to 60 (14).
- k = 6 has nothing to find, so a test on palindromes could not fail there. Relaxed objects (first 3 digits mirror the last 3): 157 sixth powers with 13..31 digits by trying every x. The own program and a copy of palpow.c with only the final test relaxed find exactly these.
- palmod: 64 runs (16 moduli, its 4 modes, 1..11 digits, targets 2..60) equal to a plain listing of all 1,099,998 palindromes with their divisor counts. The 10 recorded files reproduced byte for byte (45 s). Longer lengths against a plain scan of multiples: equal (for example 7^8, 14 digits: 2; 11^6, 13 digits: 15; 3^15, 15 digits: 12).
- Wrong variants, all caught: own program with a digit dropped (misses 1 of 260) and with the exact fix-up removed (235); palsq2.c with digit 9 dropped (16), the d^2 term dropped (260), the interval shrunk (63); palsq.c with leading digit 6 dropped (3), the interval end off by one (1); palmod.c with three faults; palpow.c's recurrence without its second term (113 of 157).

Commands, from the checkout: `uv run --no-sync python <file>.py STEP <checkout>` with STEP = brute, own, tau, clip, palsq, palsq2, palpow, near, palmod, plant; the long runs are `own_sq3 2 2 38`, `2 39 39`, `2 40 40` (cc -O3 -DNL=3) and `own_pw 6 2 96` (-DNL=6).

**Points.**

1. **palsq2.c and palpow.c need a long double with a 64-bit significand; nothing says so.** Built for arm64, where long double is a double, the unchanged palsq2.c misses 200000000000000002^2 (35 digits): 97 squares instead of 98. The program's own self-test mode (`palsq2 -`) shows where: on arm64 the quick test refuses this root (`200000000000000002 0 1`), built for x86_64 it passes it (`1 1`); with a 53-bit significand the first 15 digits carry an error of several hundredths against the tolerance 0.01. palpow.c showed no miss on arm64 in the ranges above, but its margins are not proved there. RESULT.md gives the compiler, not the machine. The recorded lists are complete (own search), so the recorded run was not affected. A rerun of `search.py run` on such a machine would write a short list; only the b-file positions test in test_problem.py would notice, and only to 38 digits.
2. *A step that is not written (palsq2.c).* The ends xmin_f, xmax_f are called loose, but they are assigned to double variables. Above 2^53 this puts the clipped end inside the admissible roots: 18 roots at 36 digits, 60 at 38, 1,447 at 39 (upper end). Nothing is lost: the slack of 10^-12 relative that the program adds to the class bounds covers a rounding of 1.2 * 10^-16 relative whenever (end - r) >= 1.2 * 10^-4 * end, and that holds from 34 digits on, since r < 10^16 and the ends exceed 3 * 10^16; at 33 digits and below the rounding is at most 2, inside the offsets -2 and +2. The file gives that slack another purpose (the rounding of the division). Every root within 2,048 plus two double steps of each end was also tested directly for 30..44 digits: the only palindromic squares there are (10^k + 1)^2, which are in the record.
3. *palmod.c holds at most 64 targets* (`tg[64]`, `best[64]`, no check). With 127 targets its output is wrong. search.py passes 55.
4. Small: the comment in palsq2.c "below 2*10^15" should be about 1.1 * 10^16 (still fits 64 bits). For 38 digits the product k*M of the prefix scan in palmod.c can pass 2^128; the record uses at most 32.

**Not checked.** The A002779 b-file and anything between 41 and 45 digits. The machine of the recorded run. palsq2.c built for x86_64 beyond 31 digits (emulation is slow; the recorded list to 40 digits was compared with the own search instead). paltau.c. The own runs for 37..40 digits used the source before its test mode was added; 2..36 digits and the 6th powers were run again with the final source, same output.

**What the claims rest on now.** That a(75) is least, the 13 bounds 10^40 and the 2 bounds 10^96: (b) programs I read and tested, and in addition my own exact search gives the same lists over the whole range. The 13 bounds 10^45: (c) for 41..45 digits, the completeness of the b-file, which is not in the folder and was not checked. No claim rests on palmod.c.

*How this audit was run.* A separate session on `claude-fable-5-2`, which reported that id itself, worked alone from the files and wrote the note above; it changed nothing in the repository. The session of account D that kept the branch only pasted the note and copied the auditor's main program here: `docs/review-d/a083753_palindrome_divisors_audit_fable_own.c`, `docs/review-d/a083753_palindrome_divisors_audit_fable_own.py`. Other programs and logs that the note names stayed in the auditor's output folder and are not in the repository.

## Dead ends

- Plain multiples scan of k*3^46 at 31 digits (1.1e9 multiples) was too slow in C (stopped
  after about 9 minutes); replaced by the prefix scan, which needs about 2 * sqrt(10^L / M)
  steps.
- Not attempted: odd n beyond 10^32 (palsq.c's 10^7 residue table makes 34 digits cost about
  10^10 steps); palindromic squares with a prescribed shape (e.g. p^2 q^16 for n = 51) are
  heuristically far rarer than squares in general, so these values, if nonzero, are probably
  far beyond reach.
- Round 8: palsq.c replaced for long squares by palsq2.c (depth-first on the root's low
  digits, prefix interval pruning, about 10^(L/4) nodes; 41 digits would take about 30 more
  CPU minutes, so the run stopped at 40). A first palsq2 version used a leaf rule that the
  +-1 widening could never meet, so it expanded to depth L/2 (51 s at 32 digits instead of
  4 s); fixed by pruning on the unwidened integer range.
- Not run (next): a shape-targeted square search. Every open odd n other than 49 forces
  p^a | root for a prime p (a = 8 for 51, 85; 9 for 57, 95; 11 for 69; 14 for 87; 15 for 93;
  6 for 65; 5 for 55, 77, 99). Restricting the root's low digits (p = 2, 5) or its residue
  mod p^a at the leaves (other p) cuts the work by about sum_p p^(-a/2) (2 and 5: 2^-a, 5^-a),
  i.e. about 60x for a = 8 and 3000x for a = 15, which would reach roughly 47 and 54 digits.
- Ranges searched (round 8): all palindromic squares 33..40 digits; all palindromic 6th
  powers to 96 digits; palindromic cubes to 45 and 4th powers to 60 digits (tests only).
- Ranges searched: all palindromes <= 14 digits; all palindromic squares <= 32 digits;
  palindromes of 15..L digits divisible by q^e for (q, e, L) = (2, 22, 17), (3, 22, 17),
  (5, 22, 17), (2, 30, 26), (3, 30, 19), (3, 36, 23), (2, 40, 32), (3, 40, 27), (3, 42, 29),
  (3, 46, 31).
