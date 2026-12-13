# Session: structured-scan (2026-12-13)

Problem: [A067599: a fixed point of the prime-factorization encoding](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there n >= 2 with a(n) = n of the form n = m·P^e (P the largest prime of n,
  m = n/P^e) with m <= M (M = 10^6 in verify, larger in search.py), where for e = 1 we require
  P < 10^24 (L <= 24 digits) and for e >= 2 no limit on P?
- **Hypotheses:** a(n) as in STATEMENT.md (exponent 1 written); n ranges over all integers >= 2;
  every n has a unique decomposition n = m·P^e with m = 1 or all primes of m below P.
- **Why it matters:** a hit settles OeisA67599.conjecture; no hit gives "no fixed point n <= 3M"
  (beyond Hasler's 3·10^6 once M > 10^6) plus the structured range.
- **First experiment:** search.py with M = 10^6, L <= 24, e from 2 up to the size bound.
- **Falsified if:** a recorded candidate fails the exact re-check, or verify.py disagrees with
  search.py on the scanned range.
- **Stop when:** a witness is found and re-checked, or the scan reaches M = 10^7 in search.py,
  or 60 minutes pass.
- **Changed since earlier attempts:** first attempt.

## Outcome

No witness. `search.py 10000000 400 --write` and `verify.py` agree: no fixed point n = m·P^e with
m <= 10^7 (e >= 2 any P; e = 1 with len(P) <= 400), hence none with n <= 3·10^7. The e = 1 case is
squeezed by the window 10·a(m) < m - 10 <= 100·a(m) + 1 (fewer than 5620 m <= 10^7); only m = 2401 gives
integral candidates (L = 136, 335), both composite. A first draft capped e = 1 at L <= 24 for
primality proofs; it was lifted because ruling a candidate out needs only a compositeness proof.

## Next question

Do the window values m (10·a(m) < m - 10 <= 100·a(m) + 1) up to 10^12 admit an e = 1 candidate
with a probable-prime P? They can be enumerated directly (they need large exponents), without a
sieve over all m.
