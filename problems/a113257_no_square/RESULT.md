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

### Audit note by account D, 2027-01-01: a113257_sieve.c and a113257_cert.c

Auditor: account D on `claude-fable-5-2`, alone, no helper. Checkout at commit `799ec61fb84a0d8a460238688778737b5f25c25d` when the audit began; during it the checkout moved to `47f4a4cc3ffdd064802d8d10ef2b71cacac00cf3`. `git diff` shows this folder the same at both commits, and `git status` shows it unchanged from the second. Correctness only; novelty is not judged. No file of the folder is changed. Machine: Apple silicon, Apple clang 21 (the record: gcc 13.3). **Result: both programs do what they say; no error found.**

**What the claim needs from them.** Nothing directly: the claim "not a square for 2 <= n <= 10^10" is checked by verify.py, which recomputes every residue and every table and uses no output of the C programs except the record they proposed (which moduli, and m, r for each n <= 100000). A wrong C program could only give a record that verify.py refuses. Resting on the C programs alone are statements of RESULT.md that are not claims: the run from 10^10 + 1 to 10^11 (marked "unverified evidence"), the kill fractions and survivor counts, the survivors of the moduli up to 67, and "the last n is killed only at m = 131". For those the programs must be right: a113257_sieve must list exactly the n of the range that no modulus excludes, with `kill[n mod T] = 1` exactly when a(n) mod m is a non-square mod m, for n >= nb; a113257_cert must print for each n the first modulus among 4, 3, 5, 7, ... for which a(n) is a non-square, with r = a(n) mod m.

**Read line by line:** a113257_sieve.c, a113257_cert.c, search.py; STATEMENT.md, RESULT.md, claims.toml.

**Re-derived.**

- With k = n - i + 1, a(n) = sum over k = 1..n of (n + 1 - k)^(2k^2). Modulo m = p^t: for a unit base the exponent counts mod lambda; for a base divisible by p the term is 0 once 2k^2 >= t. The program's exponent (2k^2 mod lambda) + X0, X0 a multiple of lambda and >= t, gives both. For k < K it uses 2k^2 itself.
- Period. The first n terms of a(n + P) equal those of a(n) mod m, because the bases agree mod m (P is a multiple of m) and the exponents are the same. The other P terms have k >= n + 1 >= K, so each depends on (n + 1 - k) mod m and k mod e only; they run over a full period of k, so their sum C depends on n mod m only. Hence a(n + jP) = a(n) + j C(n mod m) for n >= K - 1, and T = P m / gcd(m, all C) is a period. The table A[k] is a(k) mod m for k <= nb + P, computed from the sum itself; the fill of `mk` uses n = n0 + jP with n0 in [nb, nb + P). 0 counts as a square, rightly. The main loop requires LO >= nb, walks the residues left by the first two moduli and tests the others in order.
- a113257_cert.c. Mod 4 the term is 1 for odd i and 0 for even i, so a(n) = floor((n + 1)/2) mod 4, and 2, 3 are the non-squares. Mod an odd prime q a term with q | i is 0, otherwise (i^2)^E with E reduced mod q - 1 (Fermat), E = 0 giving 1, which is right since the true exponent is positive. Euler's criterion with r = 0 excluded.

**Computed** (own programs, delivered with this note: `a113257_no_square_audit_fable_own.c`, which includes the folder's sieve file unchanged and calls its `build()`, and `a113257_no_square_audit_fable_own.py`):

- Exact a(n) from the definition for n <= 70: the only square is a(1) = 1.
- Tables. For 55 moduli (the 32 of the record, the other primes to 199, and 3, 4, 5, 7, 8, 9, 27, 121, 169) own values of a(n) mod m for every n <= nb + 2T + 1500, computed without any period (partial sums for each residue of n mod m), against: the definition with full exponents for n <= 1500 (no difference); the folder's table at every n (no difference); a(n + T) = a(n) on the whole stretch (no failure). Largest stretch: n <= 7,842,499 for m = 199. 42 s.
- a113257_cert for n = 2..1500 against the definition (exact integers to n = 60, then full exponents mod m; squares mod m by listing them): no difference. For n = 1 it prints `1 0 0`, as it must.
- The 99,999 recorded pairs (m, r): equal to the program run here (37 s) and to own values (0.5 s). Moduli used: 4 (50000), 3 (16666), 5 (13330), 7 (8567), 11 (5195), 13 (2927), largest 67, as RESULT.md says.
- The sieve run again: [2, 10^10] with the 32 moduli: no survivor (14 s). With the moduli up to 67: 7,281 survivors, the first 1391135, 5219914, 7787121. Counts 704732508 -> 310082293 at 25 and 139220674 -> 75938055 at 11; one n reaches 131. All as RESULT.md says. Started at n = 1 it reports the survivor 1, as it must.
- Own sieve with own tables and the own period m * lcm(m, lambda): [2, 10^10]: no survivor, 7,281 after the moduli up to 67 with the same first three, and the deepest modulus needed is 131 (at n = 5203130248). 39 s.
- [10^10 + 1, 10^11] with 64, 729, 25, 49 and the primes 11..199: the folder's program no survivor (115 s); the own sieve no survivor, deepest modulus needed 167 (at n = 32438205978), as RESULT.md says (328 s).
- Wrong variants, all caught: the sieve file with K forced to 1, with T = P, with 0 taken as a non-square, with the exponent period too small (tables differ for 1, 8, 8 and 5 of 8 moduli); the certificate file with exponents reduced mod q, the count of odd i off by one, and 0 taken as a non-square (85, 150 and 84 of 399 lines differ).

Commands, from the checkout: `uv run --no-sync python a113257_no_square_audit_fable_own.py STEP <checkout>` with STEP = exact, cert, certfull, tables, variants, sieve, sieve11.

**Points.**

1. T is a period, not always the least: for m = 5 the values have period 25 where the program takes T = 50. Nothing rests on it.
2. The products in `pw` are 64-bit, so a modulus must stay below 2^32; the largest used is 729. Not an error.
3. The sieve needs at least two moduli (the wheel) and builds each table in time m * (nb + P), fine for the moduli used.

**Not checked.** verify.py (read in the note above this one, not again). The statement against the OEIS page. The timings of the record. The tables beyond two periods plus 1500.

**What the claims rest on now.** The claim for 2 <= n <= 10^10: on verify.py, not on these programs; in addition (a) I re-derived the period lemma and (b) my own sieve, with its own tables and a different period, gives the same answer. The statements of RESULT.md on survivors, kill fractions and the range to 10^11: (b) programs I read and tested, confirmed by my own sieve; the range to 10^11 stays evidence, since no verify script covers it.

*How this audit was run.* A separate session on `claude-fable-5-2`, which reported that id itself, worked alone from the files and wrote the note above; it changed nothing in the repository. The session of account D that kept the branch only pasted the note and copied the auditor's main program here: `docs/review-d/a113257_no_square_audit_fable_own.c`, `docs/review-d/a113257_no_square_audit_fable_own.py`. Other programs and logs that the note names stayed in the auditor's output folder and are not in the repository.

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
