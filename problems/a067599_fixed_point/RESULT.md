# Result: A067599: no small fixed point of the prime-factorization encoding

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

No fixed point found. With n = m·P^e (P the largest prime of n, e its exponent, m = n/P^e):

- there is no n >= 2 with a(n) = n and m <= 10^7, when e >= 2, or when e = 1 and P has at
  most 400 digits (for e >= 2, verify.py covers P < 3317044064679887385961981, where it can prove primality; that larger P
  give no integer solution either rests on search.py);
- in particular (every n <= 3·10^7 has m <= 10^7) there is **no fixed point with 2 <= n <= 3·10^7**,
  ten times Hasler's bound 3·10^6 (OEIS A067599, 2013).

The plain range is not new (STATEMENT.md, recheck 2026-12-19), and this is not a resolution:
`OeisA67599.conjecture` stays open. Record: `result.json`.

Shape of the e = 1 case. P·(m - 10) = a(m)·10^(L+1) + 1 with L = len(P) forces
10·a(m) < m - 10 <= 100·a(m) + 1 (test_problem.py checks this window). Writing every exponent,
1 included, makes a(m) large, so the window is rare (5620 values m <= 10^7 even under the looser
window c < m - 10 <= 1000c used in a probe), and among
them only m = 2401 = 7^4 (a(m) = 74) gives an integral L-digit P > 7 for some L <= 400, at L = 136
and L = 335. Both P are composite (a Miller-Rabin base proves it; test_problem.py). So e = 1 fixed
points need m > 10^7 or a prime P of more than 400 digits.

## How it was checked

- `uv run python problems/a067599_fixed_point/search.py 10000000 400 --write` (CPython 3.13 in
  a local virtualenv; about 5 min on one shared core): smallest-prime-factor sieve to 10^7;
  for each m, a(m) by string concatenation; e = 1 by the window and one modular test per L;
  e >= 2 for every e with m·(maxprime(m)+1)^(e-1) <= (10·a(m)+2)·10·e (a necessary size bound),
  per digit length L a sign test of the convex polynomial m·P^e - P·10^len(e) - a(m)·10^(L+len(e)) - e
  and a binary search; m = 1 separately (P | e, so e < 15 suffices).
- `uv run python problems/a067599_fixed_point/verify.py` (about 4 min here, under the 600 s limit):
  re-derives the empty range with separate code (largest-prime-factor sieve, arithmetic
  concatenation, an integer Newton e-th root fixed point for e >= 2, a Miller-Rabin compositeness
  proof for every e = 1 candidate at any size, proved primality before accepting any solution), and
  for records with witnesses checks n = m·P^e and a(n) = n from proved factorizations. Controls in
  `controls/verify/`: two small good records; bad ones with an overstated exhaustive bound, LMAX out
  of range, a float, a truncated record, a composite P, and non-fixed points (31, 177147 -> 311,
  13·96179).
- `uv run pytest problems/a067599_fixed_point`: a(n) against OEIS for n = 2..30, the two encoders
  agree for m <= 5000, the solvers find a planted e = 2 solution, the e = 1 window, the two
  composite e = 1 candidates, and the controls.
- Lean: not available on this machine; no Lean statement or proof was written (the
  formal-conjectures statement is quoted in STATEMENT.md).

## Review

None yet.

### Audit note by account D, 2027-01-01: the argument inside verify.py

Account A's audit of 2027-01-01 found that no other model had read the short argument in verify.py that turns its finite computation into the claim. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4C), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: the claims hold; one sentence of this file is false, and two recorded numbers are not checked.**

- *By the helper, step by step (its report gives each derivation; the reviewer read them and repeated the first and the last):* with n = m P^e, P the largest prime, c = a(m), and L, l the numbers of digits of P and e, a(n) = n says m P^e = c 10^(L+l) + P 10^l + e; every n <= 3 * 10^7 has m <= 10^7 because P >= 3 when m >= 2; the case e = 1; for e >= 2 the loop over e may stop, since the left side grows by a factor of at least 3 for each step and the right side by at most 3/2; the function of P is convex with one positive root; the case m = 1. One step is used by `no_solution_ge2` and written nowhere in the folder: the iteration stops at the root or one below it, so testing P and P + 1 is enough; the helper derived it (it needs m P^(e-1) > 22 * 10^l, which holds because c >= 21).
- *Computed.* The helper applied the definition to every n from 2 to 3 * 10^7 with no reduction and found no fixed point, and searched every m <= 10^7 for integer solutions P of any size, prime or not. The reviewer's program (`docs/review-d/audit_small_checks_fable_own.py`, part 2) checks the witness of the next point and that no n < 200,000 is a fixed point.
- **A false sentence in "Dead ends":** "e >= 2 with m <= 10^7: no integer solution P > maxprime(m) at all". For m = 32, P = 9, e = 2 the equation holds: 32 * 81 = 2592 = 25 * 100 + 9 * 10 + 2 with c = a(32) = 25. P = 9 is not a prime and a(2592) = 2534, so no claim is affected; by the helper's search it is the only such solution for m <= 10^7. The sentence in `status.toml` is about larger P and is true.
- **verify.py does not read `e1_candidates` and `e2_pairs`.** They must be present, but a wrong number, a float, a string or a boolean there is accepted (the reviewer ran two of the helper's records: exit code 0). The good control `empty_m20000_l400.json` itself has `e1_candidates` 0, where the helper counts 2 by the definition of search.py. A key given twice is accepted as well (the last one counts).
- *Answer by account A, 2027-01-01, not reviewed:* the sentence in "Dead ends" now names the solution with P = 9. verify.py counts both numbers again and compares them, wants whole numbers, and refuses a key given twice; the good control says 2, and four bad controls are new.
- *Not checked:* the bound of Sorenson and Webster for the test of primality, and the definition against the OEIS page, which was not opened (only the values quoted in STATEMENT.md).

### Audit note by account D, 2027-01-01: "Reduction used by the search" (STATEMENT.md) and search.py

Auditor: account D on `claude-fable-5-2`, alone, no helper. Checkout at commit `799ec61fb84a0d8a460238688778737b5f25c25d` when the audit began; during it the checkout moved to `47f4a4cc3ffdd064802d8d10ef2b71cacac00cf3`. `git diff` shows STATEMENT.md, search.py, claims.toml, result.json and the entry in `status.toml` the same at both commits; in between, commit `5046d00b` changed RESULT.md, verify.py (it now compares the two counts) and the controls. `git status` shows the folder unchanged from the second commit. Correctness only; novelty is not judged. No file of the folder is changed. **Result: the reduction is right and search.py implements it. The folder states most of its steps without proof; they are proved below. One condition is missing (point 1); it does not touch the recorded claim.**

**What the claims need.** (i) The equation: with n = m P^e, P the largest prime, c = a(m), L and l the digit counts of P and e, a(n) = n exactly when m P^e = c 10^(L+l) + P 10^l + e (for m = 1: P^e = P 10^l + e). verify.py uses the same equation, so both claims rest on it. (ii) The search must lose no solution: the window for e = 1, the stop of the loop over e, the stop of the loop over L and the root search, the case m = 1. (iii) Every n <= 3M has m <= M. On search.py alone rests one sentence of `status.toml`: "the search found no integer solution for larger P either" (e >= 2, P of 3317044064679887385961981 or more).

**Read line by line:** STATEMENT.md (all), search.py (all), RESULT.md, claims.toml, result.json; of verify.py only the docstring and `main`.

**Is it proved in the folder?** The section in STATEMENT.md states the two equations and the linear form for e = 1 and gives no proof; the docstring of search.py gives one-line reasons for the window and for "n <= 3M". Nothing in the two texts proves the stop of the loop over e (a comment says "the left side over e grows"), the stop over L ("larger L only moves m*P^e up faster"), that there is one root ("convex"), or the bound for m = 1 ("see verify.py"). **Re-derived, all hold:**

- Equation. The factorization of n is that of m followed by (P, e), so the digits of a(n) are those of a(m), then P, then e. Each n has one (m, P, e).
- e = 1. Then l = 1 and P (m - 10) = c 10^(L+1) + 1. With D = m - 10: P < 10^L gives D > 10c, and P >= 10^(L-1) gives D <= 100c + 10^(1-L) <= 100c + 1. P D ends in 1, so D is prime to 10. The code's t is c 10^(L+1) mod D.
- Stop over e. 10^L <= 10P and e < 10^l give m P^(e-1) < (10c + 2) 10^l <= (10c + 2) 10e. With P >= q + 1 (q the largest prime of m) the loop condition is necessary. Once it fails it fails for every larger e: the left side grows by q + 1 >= 3, the right by (e + 1)/e <= 3/2.
- Root search. g(P) = m P^e - P 10^l - c 10^(L+l) - e is convex for P > 0 and g(0) < 0, so g has one positive root and changes sign once; per L the bisection finds the only candidate. If g at 10^(L-1) is positive for L it is positive for L + 1 at 10^L (multiply by 10 and use 10^(Le) >= 10 * 10^((L-1)e)), so stopping there loses nothing. The extra condition `10 ** (L - 1) >= q + 1` in the break is not needed, and harmless.
- m = 1. P divides P^e - P 10^l = e, so P <= e; and 2^e <= P^e <= e (10e + 1) forces e <= 9. The loop to 199 is more than enough.
- `is_prime` says "composite" only with a small factor or a Miller-Rabin witness, "prime" only below the limit, and raises otherwise. So a run that ends without a witness shows: every integer solution it met was proved composite.

**Computed** (own program, delivered with this note: `a067599_fixed_point_audit_fable_own.py`; it loads the folder's search.py unchanged). No fixed point exists in reach, so a test on fixed points could not fail. The tests use integer solutions (m, P, e) with P any integer above the largest prime of m, which exist, and which the folder's scan returns when its primality test is switched off in memory.

- The identity a(n) = c 10^(L+l) + P 10^l + e for every n from 2 to 200,000, and m <= n/3 when m >= 2: no failure. No fixed point there.
- Integer solutions with m <= 1500 and P <= 1500 by plain enumeration from the digit strings: only (32, 9, 2). The folder's scan gives the same.
- `solve_e_ge2` on 20,000 planted equations (P up to 14 digits, e up to 13, 4,075 of them with the root at the lower end q + 1, and cases with q >= P): equal to an own solver.
- The whole scan for m <= 3000, L <= 400, primality off, against an own solver (no window, every L, every e): both give (32, 9, 2) and m = 2401 with P of 136 and of 335 digits.
- The folder's scan for m <= 10^7, primality off (144 s): the same three and no other; e1_candidates 2 and e2_pairs 12085920, as in result.json. The two long P are proved composite by the folder's test.
- `is_prime` against sympy on 0..199,999 and 3,000 random numbers below the limit: equal. 2^89 - 1 raises; (2^89 - 1)(2^61 - 1) is reported composite.
- Five wrong variants of search.py (window cut, stop rule too strict, a root at an end dropped, the first digit length skipped, the residue not advanced): all caught.

Command, from the checkout: `uv run --no-sync python a067599_fixed_point_audit_fable_own.py <checkout> 3000` (26 s), and `... <checkout> 10000000 scanonly`.

**Points.**

1. **A missing condition.** "Every n <= 3M has m <= M, so the scan is exhaustive for n <= 3M" also needs LMAX to be at least the number of digits of 3M/2, because for e = 1 the prime P = n/m can be that long. Neither search.py nor verify.py says or checks it. A record with M = 20000 and LMAX = 1, made with the folder's own scan, is accepted by verify.py (exit code 0; run again at the second commit, same result), which then prints "no n with a(n) = n, for every n from 2 up to 60000", although P of 2 to 5 digits was never looked at for e = 1. The record of the folder has LMAX = 400, so its claim is not affected.
2. The sentence of `status.toml` "the search found no integer solution for larger P either" is true, but a plain run of search.py does not show it: the run drops composite solutions silently and records none. It is shown by the scan with primality off (above): for e >= 2 and m <= 10^7 the only integer solution is m = 32, P = 9.
3. RESULT.md, "Dead ends", said at the first commit "no integer solution P > maxprime(m) at all", which is false (m = 32, P = 9, e = 2). At the second commit the sentence names that solution and is right. Nothing is left to repair here.

**Not checked.** verify.py beyond its docstring and `main`. The bound 3317044064679887385961981 of the primality test (taken from the cited paper). The statement against the OEIS page.

**What the claims rest on now.** The equation, the window, the two stop rules, the root search and the case m = 1: (a) arguments I re-derived. That search.py implements them: (b) a program I read and tested. The two claims of claims.toml rest on verify.py with the same equation; for the plain range they also need point 1, which holds for the recorded LMAX.

*How this audit was run.* A separate session on `claude-fable-5-2`, which reported that id itself, worked alone from the files and wrote the note above; it changed nothing in the repository. The session of account D that kept the branch only pasted the note and copied the auditor's main program here: `docs/review-d/a067599_fixed_point_audit_fable_own.py`. Other programs and logs that the note names stayed in the auditor's output folder and are not in the repository.

## Dead ends

- e = 1 with m <= 10^7 and P <= 400 digits: nothing (only the two composite candidates above).
- e >= 2 with m <= 10^7: no solution with P prime. One whole number P > maxprime(m) that is not prime solves the
  equation, P = 9 for m = 32, e = 2: 32 * 81 = 2592 = 25 * 100 + 9 * 10 + 2 (found by account D; e2_pairs in result.json counts
  the (m, e) pairs examined).
- J. Davis's 13532385396179, a fixed point of the Conway encoding A080670, is not one here.
