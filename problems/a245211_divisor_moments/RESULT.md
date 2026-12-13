# Result: Fixed points of sums of d*tau(d) over proper divisors (A245211, A245212), finite check

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Notation: F(n) = sum_{d|n} d tau(d), T = tau(n). Q1 is A245211(n) = n, i.e. F(n) = n(T+1); Q2 is
A245212(n) = sigma(n); Q3 is A245212(n) = 0 (STATEMENT.md).

1. **Sieve.** For 1 <= n <= 10^10 the only Q1 solution is n = 21, the only Q2 solutions are the
   powers of 2, and Q3 has no solution. verify.py redoes n <= 10^6 from the definitions and
   matches the C checksum there; the C range 10^6 < n <= 10^10 is not recomputed (evidence).
   Prior ranges: 10^4 (OEIS b-files) and 10^7 (OEIS comment for Q3), so the ranges are new.
2. **Lemma 1 (proof below).** If F(n) = n(T+1) and n != 21, then omega(n) >= 2, n is odd,
   3 does not divide n, and every prime power p^e || n has p > e*tau(n/p^e) (so p > T/2).
3. **Lemma 2 (proof below).** If n = p^a q^b with p < q is a Q1 solution, then b <= a, and if
   b = 1 then n = 21. So any other two-prime solution has a >= b >= 2 and p >= 7.
4. **Exact enumeration (verified).** 21 is the only Q1 solution with tau(n) <= 31, and the only
   one with omega(n) = 2 and tau(n) <= 1000. search.py's tree also gives omega(n) = 2 with
   tau(n) <= 3000 (259 s, not re-run by verify.py).

Every claimed item except the C range above 10^6 and the omega = 2 range 1000 < tau <= 3000
is re-checked by verify.py.

## Proofs

Write h(p,e) = F(p^e)/((e+1)p^e) = sum_{i=0}^{e} (1 - i/(e+1)) p^{-i}. Then
(i) h(p,e) >= 1 + e/((e+1)p), with equality iff e = 1, and
(ii) h(p,e) < 1 + (e/(e+1)) sum_{i>=1} p^{-i} = 1 + e/((e+1)(p-1)) < p/(p-1),
since every coefficient (e+1-i)/(e+1) with i >= 1 is at most e/(e+1). F is multiplicative, so
Q1 is prod_{p^e||n} h(p,e) = 1 + 1/T.

**Lemma 1.** n = 1 gives a(1) = 0. If n = p^e, then F(p^e) = n(T+1) is 0 mod p, but
F(p^e) = 1 mod p. So omega(n) >= 2, every h factor is > 1, and h(p,e) < 1 + 1/T for each
p^e || n. By (i), e/((e+1)p) < 1/T, i.e. p > eT/(e+1) = e*tau(n/p^e) >= 2. Hence 2 does not divide n.
If 3 | n then e*tau(n/3^e) < 3 forces e = 1 and tau(n/3) = 2, so n = 3q with q > 3 prime, and
F(n) = 7(2q+1) = 15q gives q = 7.

**Lemma 2.** Let n = p^a q^b, p < q, T = (a+1)(b+1). Since F(n) = n(T+1) and p does not divide
F(p^a), q^b | F(p^a) and p^a | F(q^b); put u = F(p^a)/q^b, v = F(q^b)/p^a, so uv = T+1.
(b <= a.) If b >= a+1, then p^{a+1} < q^b <= F(p^a) = (a+1)p^a h(p,a) < (a+1)p^{a+1}/(p-1) by (ii),
so p <= a+1; but Lemma 1 gives p > a(b+1) >= a(a+2) >= a+2.
(b = 1.) Then 2q+1 = v p^a and uv = 2a+3. From 2F(p^a) = 2uq = u(v p^a - 1) = (2a+3)p^a - u and
2F(p^a) = 2(a+1)p^a + 2F(p^{a-1}): u = p^a - 2F(p^{a-1}), a divisor of 2a+3, and p > 2a.
 a = 1: u = p - 2 | 5 gives p = 3 (q = 7, n = 21) or p = 7 (q = 3 < p, excluded).
 a = 2: p^2 - 4p - 2 in {1, 7} has no integer root (discriminants 28, 52).
 a >= 3: u = p^{a-1}(p - 2a) - 2F(p^{a-2}) and 2F(p^{a-2}) < 2(a-1)p^{a-1}/(p-1) <= (a-1)p^{a-1}/a
 (as p - 1 >= 2a), so u > p^{a-1}/a >= (2a+1)^{a-1}/a >= (2a+1)^2/a > 2a+3. Contradiction.

**Tree (claim 4).** For each T and each ordered exponent tuple (e_1..e_k), k >= 2, prod(e_i+1) = T,
primes are chosen in increasing order with residual target c (start 1 + 1/T). For a prime p_j
before the last: h(p_j,e_j) < c is needed, and since later primes q satisfy q - 1 >= p_j, (ii)
gives the cutoff h(p_j,e_j) * prod_{later r} (1 + e_r/((e_r+1)p_j)) > c; both sides decrease in p_j,
so the loop stops at the first failure, and it starts at floor(e_j/((e_j+1)(c-1))) by (i). The
last prime must satisfy h(p,e) = c, which by (i) and (ii) puts p in [x, x+1), x = e/((e+1)(c-1)):
one candidate, tested exactly. Primality is Miller-Rabin; a 'composite' verdict is a proof, so
no prime is ever skipped. verify.py re-implements this independently (its own exponent-pattern
generator, explicit-sum F, integer cross-multiplication).

## How it was checked

- `python3 problems/a245211_divisor_moments/verify.py` (36 s): direct divisor sieve n <= 10^6 and
  checksum; tree for tau <= 31; omega = 2 for tau <= 1000; Lemma 2 finite cases; format and
  contiguity of the recorded C runs. Controls: 1 good (small parameters), 8 bad (wrong checksum,
  missing 21 in sieve or tree, spurious tree solution, fake Q3 hit, float N, missing key, gap
  in C runs).
- `python3 problems/a245211_divisor_moments/search.py sieve 1 1000000000` (35 s) and
  `... sieve 1000000001 10000000000` (5 min 21 s), gcc -O2, one core: output in result.json
  `c_sieve_runs` (no Q1 hit except 21, no Q2 hit that is not a power of 2, no Q3 hit).
- `search.py tree 4 31` (2.6 s, 19 integer closures, all but 21 with a composite factor, e.g.
  5*31*77); `search.py omega2 3000` (259 s, only 21).
- Python 3.13, gcc (system), no other dependencies.

## Research value

Modest. The new ranges (10^10 for all three questions, against 10^4 and 10^7) are routine but
real. Lemma 1 is the useful structural fact: a Q1 solution other than 21 is odd, prime to 3, and
has every prime factor larger than tau(n)/2, the analogue of the "large primes" constraints in
odd-perfect-number work; it reduces each value of tau(n) to a finite exact search, and Lemma 2
settles the two-prime case when the larger prime is squarefree in n. The full two-prime case and
the general conjecture stay open; the tree grows doubly exponentially with omega(n), so it does
not by itself give a lower bound on a counterexample beyond the sieve.

## Review

None yet.

## Dead ends

- Exact tree for tau(n) = 32 (five-prime squarefree and (3,1,1,1)-type patterns) did not finish in
  about 9 minutes with the bounds above; the cost is the second-to-last prime when the residual
  c - 1 is tiny. For two exponent-1 primes left, (2Mp - D)(2Mq - D) = DN (c = N/D, M = N - D)
  turns that loop into a divisor enumeration of DN; not implemented.
- A weaker upper cutoff ((p+1)/p per remaining prime instead of 1 + e/((e+1)p)) made tau = 24 five
  times slower (13 s against 2.6 s).
- Inequalities alone do not close omega(n) = 2 with a >= b >= 2: with t = p - a(b+1),
  s = q - b(a+1), one gets ab(T+1) <= ts < ab(T+1) + t + s - 1 and t < s, which allows t = 1,
  s ~ ab(T+1); an exact argument is needed there.
- No lemma attempted for Q2 or Q3: their targets (2 - sigma(n)/(n tau(n)) and 2) do not force
  large primes, so the tree approach does not bound them.
- Ranges searched: sieve 1..10^10 (all three); tree tau <= 31; omega = 2, tau <= 3000.
