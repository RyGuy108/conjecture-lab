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
is re-checked by verify.py. The two lemmas are proved below; verify.py checks only the finite cases
of Lemma 2.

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

Small. A later prior-art search (2026-12-13) found stronger unrefereed work that covers most of
Lemmas 1 and 2: Z. Liu (Zenodo 10.5281/zenodo.22882458, Sept 2026) proves 21 is the only
solution among squarefree n with at most 64 prime factors and among n = p^a q; formal-conjectures
issue #8382 (Nov 2026) records that 21 is the only solution with a prime factor <= 199
(computer-assisted). Our lemmas are independent re-derivations, not new. What may still be new:
the plain range n <= 10^10 for all three questions (prior stated ranges 10^4 and 10^7), which is
routine. The general conjecture stays open.

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: 78ab5cb43e4c464701bc0bb4132a22dbff047638
(this folder is the same on main at c75a3d3). Written by another account; the author's model is not
recorded in this folder. No receipt: the status stays `partial`.

Who did what. A helper session of the same model re-ran the repository's checks, wrote the separate
checker in `docs/review-d/` and drafted findings. The lead reviewer re-derived every lemma below by
hand, ran short programs of their own (not in the repository), fed the verify script near misses of
their own, opened the sources marked "read by the reviewer", and decided the verdict. Runs are marked
"helper" or "reviewer".

**Verdict: HOLDS WITH CORRECTIONS.** Lemma 1, Lemma 2, the enumeration and the range hold. The
corrections are to the prior-art wording (the A245211 part is not new) and to the check of the recorded
C runs.

Re-derived (reviewer). With F(n) = sum of d tau(d) over d | n, F is multiplicative, a(n) = n iff
F(n) = n(T + 1), T = tau(n), iff the product of h(p, e) = F(p^e)/((e+1)p^e) over p^e || n is 1 + 1/T.
h(p, e) >= 1 + e/((e+1)p), with equality iff e = 1, and h(p, e) < 1 + (e/(e+1))/(p-1) < p/(p-1).
- Lemma 1. Prime powers: F(p^e) = 1 mod p but n(T+1) = 0 mod p. With two or more primes every factor
  is below 1 + 1/T, so p > eT/(e+1) = e tau(n/p^e); tau(n/p^e) >= 2 gives p > 2, and 3 | n forces
  n = 3q with 7(2q+1) = 15q, q = 7. Correct. The inequality holds for 21 as well.
- Lemma 2. p^a | F(q^b), q^b | F(p^a), uv = T + 1. b > a contradicts p > a(b+1). For b = 1:
  u = p^a - 2F(p^(a-1)) divides 2a + 3; a = 1 gives (3, 7), a = 2 has no integer root (discriminants 28
  and 52), a >= 3 gives u > p^(a-1)/a > 2a + 3. Correct.
- The enumeration tree: the last prime is forced (one candidate, tested exactly) and the earlier
  primes run over a finite initial segment because the upper product decreases to 1. Read, not
  re-implemented by the reviewer. A composite that passes Miller-Rabin only adds branches; the final
  list is filtered again.

Runs.
- Helper: `verify.py` exit 0; controls 1 good accepted, 8 bad rejected; pytest 6 passed; the
  repository's C sieve re-run with the recorded checksums.
- Helper, separate code: `docs/review-d/a245211_divisor_moments_check.py` exit 0 (OEIS data from the
  definition; n <= 10^6 by a smallest-prime-factor table; omega = 2, tau <= 1000 by divisibility:
  819,215 cases, one candidate {3, 7}; tau <= 31 by its own tree: 19 integer closures, 18 with a
  composite last factor, as this file says). `docs/review-d/a245211_divisor_moments_sieve.c` (strips
  primes from a cofactor, a different method): runs 1..10^9 and 10^9+1..10^10 give the hit lists and
  the checksums 4424203678850846755 and 186771226226546035 of `c_sieve_runs`.
- Reviewer, own program: n <= 300000 by plain divisor sums: a(n) = n only at 21; no n with
  b(n) = sigma(n) except powers of 2; no b(n) = 0. Lemma 1 as a contrapositive: 196,716 numbers with
  two or more primes and some p <= e tau(n/p^e), a(n) > n at every one. The two equations of Lemma 2
  (b = 1) for all primes p < 3000 and a <= 30: solutions (p, a, q) = (3, 1, 7) and (7, 1, 3) only.

Near misses (reviewer). On the reviewed commit `verify.py` **accepted** (exit 0) a record whose second
C run has checksum 0, and a record whose second C run lists a fixed point 5000000021. The helper found
the same with three other files. Cause: `c_sieve_runs` was checked for format and contiguity only.
Changed in this review: `verify.py` now fails when a recorded run lists any hit other than 21, with
two bad controls (`c_run_lists_fixed_point.json`, `c_run_lists_zero.json`). After the change: record
exit 0, 1 good accepted, 10 bad rejected, pytest 6 passed. The checksums of the C runs are still not
recomputed in CI (10^10 is out of reach there); a record with a wrong checksum and no hit passes.

Prior art (pages fetched by the reviewer on 2026-12-23 unless marked).
- GitHub umaia1234/agentic-conjectures, `problems/oeis-a245211/README.md`, first commit 2026-08-11:
  "All integers n <= 10^9 ... an exact computation over the finite range", and "any counterexample
  n != 21 is coprime to 2310". So the old claim's "prior ranges 10^4" was wrong for A245211.
- M. A. Sugui, Zenodo 10.5281/zenodo.24437886, v1.1.0, 2026-11-22 (metadata read by the reviewer; PDF
  and Lean text read by the helper, not built): Lean proof that 21 is the only fixed point with
  Omega(n) <= 6. Unrefereed.
- formal-conjectures issue #8382, opened 2026-11-27: "For every positive integer with a prime divisor
  at most 199, the fixed-point equation holds exactly at 21 ... 89,439 exponent patterns".
  Computer-assisted, not formal, programs not run here.
- GitHub blakestone-x/math, first commit 2026-11-27: 21 is the only fixed point with at most two (and,
  later text, three) distinct primes, all exponents; for A245212, "= sigma iff power of 2" for every n
  with odd part at most 10^8. README only; proofs not read.
- Z. Liu, Zenodo 10.5281/zenodo.22882458 (helper): p^a q and squarefree cases.
- If Sugui's and #8382's results are right, any other fixed point has at least 7 prime factors, all
  >= 211, so it exceeds 211^7 > 10^16. Both lemmas of this record are contained in these sources.
- For A245212 = 0 nothing beyond the OEIS comment (10^7) was found; for A245212 = sigma the full
  range 10^10 was not found elsewhere.
- Not searched: MathSciNet, zbMATH, Google Scholar.

Claim changed: the prior-range sentence, as above. STATEMENT.md's first "Verdict" sentence (a lemma
"would be new as far as these searches show") is superseded by its own later paragraph and by this.

Least sure: the tree enumeration (read and reproduced by the helper's tree, not rebuilt by the
reviewer), and the range 10^6 < n <= 10^10 (two sieves, both written by Claude models).

What could become `proved`: nothing as it stands (a bounded range and special cases of open
conjectures, no frozen statement). Lemma 2 or "tau(n) <= 31 implies n = 21" could be a problem of its
own with a Lean statement; missing: the challenge file and a Lean proof or certificate format.
Needs a review by a different model: the two programs in `docs/review-d/`, the `verify.py` change and
its two controls, the reworded claim.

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
