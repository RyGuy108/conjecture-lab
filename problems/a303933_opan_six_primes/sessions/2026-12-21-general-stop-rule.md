# Session: general-stop-rule (2026-12-21)

Problem: [OEIS A303933: odd primitive abundant numbers with 6 distinct prime factors](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a sound stop rule for the exponent loop of every prefix prime (not only the last one), so that the enumerator needs no exponent cap, and does it reproduce a(5) = 3913172 uncapped? Then: can batched prime counting (one sorted sieve sweep plus a faster pi(x)) finish the six-prime classes, and how far does an uncapped a(6) get?
- **Hypotheses:** Odd N, omega(N) = k, N primitive abundant as in STATEMENT.md (h(N) > 2 and h(N/p) < 2 for every prime p | N); no result on odd perfect numbers is used (an exact h = 2 aborts the run). Stop rule: for a prefix P and its last prime q, completions with exponent e >= E of q force h(R) in (2/h(P q^inf), 2/h(P q^(E-1))) and h(R/t) < 2/h(P q^E); an exact recursive existence test that returns 'none' proves the loop can stop.
- **Why it matters:** Without it every count rests on an exponent cap; with it a(3), a(4), a(5) become proved reproductions and an a(6) count would be a full count, comparable with Liddy's unverified 59687996404445.
- **First experiment:** opan2.c with the general rule: k = 3, 4 against 8, 576, then k = 5 against 3913172 with no cap (hard safety cap 2000, which must never be reached); compare capped counts with and without the rule.
- **Falsified if:** Any capped count that differs with the rule on and off, a k <= 5 count that differs from the published values, or a loop that reaches the hard safety cap.
- **Stop when:** About 60 CPU minutes of compute in total, one heavy process at a time.
- **Changed since earlier attempts:** Round 5 had a stop rule only for the last prefix prime and capped all other exponents; this session generalises the window argument into a recursive existence test with exact GMP arithmetic.

## Outcome

The general stop rule works and is proved (RESULT.md, Lemmas 1-2): `./opan2 5 0 0 30` gives
a(5) = 3913172 with no exponent cap, caphit = 0 and no unsure stop test (5.4 s); a(3) = 8 and
a(4) = 576 likewise, and verify.py re-derives those two uncapped in Python. Capped counts
agree with the rule on and off. Six primes: `E1MIN=1 E1MAX=9 PROGRESS=1 ./opan2 6 0 0 32 B6.txt`
(1402 CPU s) plus `./pisweep B6.txt 32` (216 CPU s) give exact counts for each exponent e = 1..9
of 3, total 57331229367038 = new lower bound for a(6) (Liddy's 59687996404445 is neither
confirmed nor contradicted). pisweep (sorted endpoints, Meissel with a P2 leaf, sieved short
gaps) agrees with known pi(10^k) up to 10^14 and with round 5's interval counts. Not reached:
e >= 10 (about 200-300 CPU s per e) and a stop for the prime 3 itself at k = 6 (the test
gives up for e >= 43 because it would need primes beyond 2^62).

## Next question

Extend exist() to multi-precision primes (so the prime-3 loop provably ends for k = 6, giving
an explicit bound on v_3(N)), then run the slices e = 10 .. (that bound) with pisweep, about
two to three CPU hours: does the total equal 59687996404445?
