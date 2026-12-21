# Result: OEIS A083753: smallest palindrome with exactly n divisors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

31 new values of A083753 (OEIS data stops at n = 45). Every composite n in 46..100 is settled
except the odd n 49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95, 99, for which no palindrome
below 10^32 has n divisors (C evidence only). Prime n (zero if no palindrome > 1 is a 5th or
higher power, an open conjecture) are not claimed.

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

21 of these (all below 10^12) were found by the earlier screen; new in this problem: a(46),
a(58), a(62), a(74), a(75), a(76), a(82), a(86), a(92), a(94).

How minimality is backed, per method (verify.py, Python integers only):

- **shape** (29 even n): from n alone, verify.py lists pairs (t, B) such that every P with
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
  range is 10^14). palsq.c's prefix method agrees with a plain root scan for 14..17 digits.

Odd n left open: every palindrome with an odd number of divisors is a square, and no
palindromic square below 10^32 has 49, 51, 55, 57, 65, 69, 77, 85, 87, 91, 93, 95 or 99
divisors (palsq.c). For 49 and 91 every shape is a 6th or higher power, so a(49) = a(91) = 0
would follow from the open k >= 5 power conjecture. Side note: the same scan has no
palindromic square below 10^32 with 21, 33, 35 or 39 divisors, so the OEIS remark "if
positive, a(21), a(33), a(35), a(39) >= 10^31" holds to 10^32 (C only; not part of the claim).

Reproduction of OEIS: the exhaustive C scan of all palindromes with <= 14 digits gives every
listed value a(1..45) below 10^14 and no palindrome below 10^14 for the zero entries.

## How it was checked

- `python3 problems/a083753_palindrome_divisors/search.py run` (gcc 13.3 -O2, run on a shared
  4-core machine under nice): `paltau` 1..14 digits (about 2 minutes; 1..12 digits 12 s),
  `palmod` runs in RUNS (80 s), `palsq` 1..32 digits (about 3 minutes). Raw outputs in
  `data/`. Then `python3 problems/a083753_palindrome_divisors/search.py collect` writes
  `result.json` and asserts that every prime q with q^e below each structured value is covered
  and that no candidate was left unfactored.
- `python3 problems/a083753_palindrome_divisors/verify.py` (CPython 3.13, 76 s): all 31 terms.
- Controls: good `small_mixed`, `forced_92_76_58`, `c_squares_75`; bad: non-minimal values
  for 46, 48 (shape and scan), 63 and 81 (squares), wrong tau, non-palindrome, squares for
  even n, scan above 10^9, c_exhaustive above its bound, c_squares for even n or above its
  bound, n out of range, duplicate n, unknown method, extra or missing key, empty terms, wrong
  sequence, a float, truncated JSON.
- `PYTHONPATH=src python3 -m pytest -q problems/a083753_palindrome_divisors`: tau and factor
  against brute force; OEIS a(1..45) reproduced (Python below 10^7, C data below 10^14);
  prefix/residue listing against brute force; the shape lemma on every palindrome below 10^6;
  palmod and palsq against Python for <= 9 digits; recorded result and controls.
- Tests of the C programs during the session: palmod meet-in-the-middle against a plain scan
  of every palindrome (17, 18 digits; q = 2, 3, 5, 7), against multiples k*q^e and the prefix
  scan (13..18 digits); palsq prefix method against the root scan (14..17 digits).
- Factoring: C uses Miller-Rabin with bases 2..37 (deterministic below 3.3e24) and Pollard
  rho on 64-bit cofactors; candidates whose cofactor stayed above 2^64 are flagged
  "unresolved" (none in the ranges used; they start at 33 digits for 2^40).

## Review

None yet.

## Dead ends

- Plain multiples scan of k*3^46 at 31 digits (1.1e9 multiples) was too slow in C (stopped
  after about 9 minutes); replaced by the prefix scan, which needs about 2 * sqrt(10^L / M)
  steps.
- Not attempted: odd n beyond 10^32 (palsq.c's 10^7 residue table makes 34 digits cost about
  10^10 steps); palindromic squares with a prescribed shape (e.g. p^2 q^16 for n = 51) are
  heuristically far rarer than squares in general, so these values, if nonzero, are probably
  far beyond reach.
- Ranges searched: all palindromes <= 14 digits; all palindromic squares <= 32 digits;
  palindromes of 15..L digits divisible by q^e for (q, e, L) = (2, 22, 17), (3, 22, 17),
  (5, 22, 17), (2, 30, 26), (3, 30, 19), (3, 36, 23), (2, 40, 32), (3, 40, 27), (3, 42, 29),
  (3, 46, 31).
