# Session: covering-sieve (2026-12-13)

Problem: [No square in OEIS A113257 beyond a(1) = 1, finite range](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Does some finite set of prime-power moduli m (2^t, odd primes q, maybe q^2) cover every n >= 2, i.e. for every residue class of n modulo the common period, a(n) mod m is a non-square mod m for some m? If not, what is the least n0 >= 2 surviving all of them, giving 'a(n) not a square for 2 <= n < n0'?
- **Hypotheses:** a(n) = sum_{k=1}^n (n+1-k)^(2k^2) (k = n-i+1, same as OeisA113257.a). Lemma to check: for m = p^t, with lambda the exponent of (Z/m)^*, e the period of k -> 2k^2 mod lambda, K least with 2K^2 >= t and P = lcm(m, e): a(n+P) = a(n) + C(n mod m) (mod m) for n >= K-1, so a(n) mod m is periodic in n.
- **Why it matters:** An empty intersection proves conjecture2 has no square (n > 1). A nonempty one bounds what congruences can do and still gives a certified range far past 100000.
- **First experiment:** Python: periods and kill fractions for m = 8, 16, ..., 3, 5, ..., 199 (residue tables cross-checked against direct a(n) mod m for n < 3000); C sieve for the least survivor.
- **Falsified if:** Survivor density stays near prod(1 - kill_m) with no structural zero, i.e. surviving classes exist for every finite set tried.
- **Stop when:** Covering found, or a verified range [2, N] with N >> 10^5 from a sieve verify.py can re-check in minutes; ~60 minutes.
- **Changed since earlier attempts:** First covering attempt; previous session only did per-n certificates (O(N^2) in N).

## Outcome

No covering. Period lemma checked (tables equal the plain sum); survivors after each modulus follow
the independence model (RESULT.md), and moduli up to 67 leave n0 = 1391135. Sieve with 64, 729, 25, 49
and primes 11..131 leaves no n in [2, 10^10]: C 11 s, verify.py 38 s. Claim now 2 <= n <= 10^10
(status `partial`). C alone (unverified): none in (10^10, 10^11] with primes to 199. Commands in RESULT.md.

## Next question

Can verify.py's sieve be made sublinear (e.g. CRT over survivor classes once density < 10^-6) to certify
10^12 in minutes, or is a structural reason for the near-independence of the tables provable?
