# Result: No square in OEIS A113257 beyond a(1) = 1, finite range

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

a(n) = sum_{i=1}^n (i^2)^((n-i+1)^2) is not a perfect square for any 2 <= n <= 10^10, so for
formal-conjectures `OeisA113257.conjecture2` the least n > 1 with a(n) square, if any, exceeds 10^10.
Two certificates in `result.json`: per-n moduli for 2 <= n <= 100000 (first session), and a periodic
sieve over 32 prime powers (64, 729, 25, 49 and the primes 11..131) for 2 <= n <= 10^10. No earlier source was found for a range past that of an
unreviewed c5-k4 audit, n <= 2500 (searches of 2026-12-13). The question itself stays open.

No covering found, and none looks likely (session `covering-sieve`): a(n) mod m for m = p^t is periodic
in n (lemma below), but the classes the moduli leave behave like independent events. Survivor counts
in [2, 10^10] after each modulus match the product of (1 - kill fraction) to 3 to 4 digits while counts
are large (e.g. 704732508 -> 310082293 at m = 25, ratio 0.4400 vs 0.4400; 139220674 -> 75938055 at
m = 11, 0.5455 vs 0.5455). Kill fractions: 2^t -> 5/6 (0.8125 at 64, 0.8330 at 4096), 3^t -> 5/8,
odd prime q -> about (q-1)/(2q) (observed 0.4545 at 11, 0.4962 at 131). So survivor density after primes up to Q is about
0.07 * 2^-(pi(Q)-3), positive for every finite set; explicit survivors: with moduli up to 67 the least
is n0 = 1391135 (then 5219914, 7787121; 7281 survivors in [2, 10^10]).

Period lemma (m = p^t): lam = exponent of (Z/m)^*, e = least period of k -> 2k^2 mod lam, K = least
k >= 1 with 2k^2 >= t, P = lcm(m, e). With k = n+1-i, a(n) = sum_{k=1}^n (n+1-k)^(2k^2), and for
k >= K the term depends only on (n+1-k) mod m and k mod e, so a(n+P) = a(n) + C(n mod m) (mod m) for
n >= max(K-1, 1). Hence period T = P * m / gcd(m, C(0..m-1)): T = 9, 50, 147, 605, 1014 for
q = 3, 5, 7, 11, 13 (q * lcm(q, e) in general; q^2(q-1) is only an upper bound), T = 2^(t+1) for 2^t.

## How it was checked

Sieve (session `covering-sieve`):

- `python3 problems/a113257_no_square/search.py sieve 2 10000000000 problems/a113257_no_square/result.json 64 729 25 49 11 13 17 19 23 29 31 37 41 43 47 53 59 61 67 71 73 79 83 89 97 101 103 107 109 113 127 131`
  (after the per-n command below, which rewrites the file): C helper `a113257_sieve.c` (gcc 13.3,
  -O2), 11 s, no survivor; the last n is killed only at m = 131.
- `python3 problems/a113257_no_square/verify.py` (CPython 3.13, 38 s, < 1 GB): rebuilds every table
  from the definition by the lemma (brute-force lam, e, squares; prefix sums), cross-checks it against
  the plain i-sum for n <= 60, then checks [2, 10^10] in blocks of 34992000 n with big-integer bitsets.
- New controls: good `sieve_2_1391134` (moduli up to 67); bad: range reaching the survivor 1391135,
  modulus 19 dropped (survivor 255034), composite modulus 15, modulus 1, gap after the per-n range,
  range starting at 1, float, extra key. Tests: tables equal the plain sum for n < 400; C and Python
  sieves agree on n0 = 1391135.
- Unverified evidence (C only, 96 s): no survivor in [10^10 + 1, 10^11] with moduli 64, 729, 25, 49 and
  primes 11..199; the last one needs 167. verify.py in CPython would take about 6 minutes at 10^11.

Per-n certificates (first session):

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

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/a113257_no_square_check.c`. It proves every n with 2 <= n <=
10^10 with odd primes only (3 to 151 were needed), a different list of moduli from the recorded one,
and reads no record. Its tables agree with term-by-term sums for n <= 400, and a planted square is
reported (22 s). This is not a review of the statement or of the literature check.

### Audit note by account D, 2027-01-01: the argument inside verify.py

Account A's audit of 2027-01-01 found that no other model had read the short argument in verify.py that turns its finite computation into the claim. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4C), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: no error found.**

- *By the helper (read in its report):* derived again: the term (n + 1 - k)^(2k^2) modulo an odd prime q depends on (n + 1 - k) mod q and k mod q(q - 1); Euler's criterion; the period lemma (for large k the summand has period P in k, so a(n + P) - a(n) depends only on n mod m, and T = P m/gcd(m, C) is a period), also tested term by term over four periods for 64, 729, 25 and 49; the classes of non-squares modulo a prime power. Computed by another route: the 99,999 certificates for 2 <= n <= 100,000 agree with its own tables, and a sieve of its own over [2, 10^10] leaves no n with all 32 moduli, 7,281 with the moduli up to 67, the least of them 1,391,135, and needs 131 as the largest modulus, all as this file says. Of 22 wrong records verify.py refused 21; the one accepted has a key twice and prints the true claim.
- *Point for the author.* The comparison of a table with the plain sum covers only n <= 60, much less than one period for most moduli, so the tables rest on the period lemma, which is right.
- *Not checked by the reviewer himself:* anything in this folder beyond reading the helper's report; the C helpers and the run to 10^11; the definition against the OEIS page.

## Dead ends

- Per-n search (first session) covered n = 2..100000 only; it is O(N^2) (81 s at 10^5); 10^6 would need the grouped
  method in the search too (fast, but then search and verify share one idea).
- Covering congruences (session `covering-sieve`): tried moduli 2^t (t <= 13), 3^t (t <= 8), 5^t,
  7^t, 11^2, 13^2, 17^2, 19^2 and primes up to 199. No covering: survivors follow the independence
  model (Outcome), and explicit survivors exist for moduli up to 67 (n0 = 1391135). A covering would
  need a structural conspiracy among the tables that none of the data shows. Not a proof that none
  exists. Higher powers help little (25 kills 0.56 vs 0.40 for 5, but T grows by a factor 5).
- Range 10^10 is set by verify.py's speed (linear in N, about 38 s per 10^10), not by the sieve.
- Not attempted: `conjecture1` (next prime after a(2) = 5). Compositeness for survivors needs a
  Fermat test on 10^4 to 10^5-bit numbers; CPython pow took 8 s at 17k bits and 59 s at 34k bits
  (n = 60, 80), too slow for an exact verify past n ~ 80 (c5-k4 reports no prime to n = 95).
- Formal note: if no square exists, `sInf ∅ = 0` and the formal answer becomes a(0) = 0.
