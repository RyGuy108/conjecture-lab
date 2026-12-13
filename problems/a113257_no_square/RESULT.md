# Result: No square in OEIS A113257 beyond a(1) = 1, finite range

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

a(n) = sum_{i=1}^n (i^2)^((n-i+1)^2) is not a perfect square for any 2 <= n <= 100000, so for
formal-conjectures `OeisA113257.conjecture2` the least n > 1 with a(n) square, if any, exceeds
100000. Every n has a one-modulus certificate in `result.json`: a(n) mod 4 in {2, 3} (50000 n) or
a(n) a quadratic non-residue mod an odd prime q <= 67. New range (previous best: an unreviewed
c5-k4 audit, n <= 2500, re-checked here, not assumed). The question itself stays open.

## How it was checked

- `python3 problems/a113257_no_square/search.py 2 100000 problems/a113257_no_square/result.json`:
  C helper `a113257_cert.c` (gcc 13.3, -O2) sums over i with exponents reduced mod q-1; tries
  m = 4, then odd primes 3..1999 in order; 81 s, no uncertified n. Moduli used: 4 (50000),
  3 (16666), 5 (13330), 7 (8567), 11 (5195), 13 (2927), ..., largest 67.
- `python3 problems/a113257_no_square/verify.py` (CPython 3.13, 3 s): recomputes a(n) mod m by a
  different route (grouping k = n-i+1 by k mod q(q-1), Fermat; k mod 4 for m = 4; the lemma is in
  the docstring), cross-checks the plain i-sum for n <= 3000, checks m is 4 or an odd prime, the
  recorded r matches, r is a non-square (residues {2,3} mod 4; Euler's criterion mod q), and the
  certificates cover [2, 100000] exactly.
- Controls: 2 good (n = 2..300, 1900..1930), 9 bad near misses (wrong residue, square residue,
  zero residue, modulus 15, modulus 8, range with n = 1, truncated lists, over-claimed range,
  float).
- `python3 -m pytest -q problems/a113257_no_square` (PYTHONPATH=src): exact a(1..9) match OEIS
  data; i-sum, grouped and exact agree for n < 40 over 8 moduli; C helper agrees with Python on
  n <= 400.

## Review

None yet.

## Dead ends

- Searched n = 2..100000 only. Search is O(N^2) (81 s at 10^5); 10^6 would need the grouped
  method in the search too (fast, but then search and verify share one idea).
- A full proof by congruences looks out of reach: a(n) mod q is periodic in n with period
  q^2(q-1) (same lemma), but the residue classes left by q = 3, 5, 7 already form a positive
  fraction of a period, and no covering was attempted. Not a claim.
- Not attempted: `conjecture1` (next prime after a(2) = 5). Compositeness for survivors needs a
  Fermat test on 10^4 to 10^5-bit numbers; CPython pow took 8 s at 17k bits and 59 s at 34k bits
  (n = 60, 80), too slow for an exact verify past n ~ 80 (c5-k4 reports no prime to n = 95).
- Formal note: if no square exists, `sInf ∅ = 0` and the formal answer becomes a(0) = 0.
