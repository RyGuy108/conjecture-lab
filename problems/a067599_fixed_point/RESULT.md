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

## Dead ends

- e = 1 with m <= 10^7 and P <= 400 digits: nothing (only the two composite candidates above).
- e >= 2 with m <= 10^7: no solution with P prime. One whole number P > maxprime(m) that is not prime solves the
  equation, P = 9 for m = 32, e = 2: 32 * 81 = 2592 = 25 * 100 + 9 * 10 + 2 (found by account D; e2_pairs in result.json counts
  the (m, e) pairs examined).
- J. Davis's 13532385396179, a fixed point of the Conway encoding A080670, is not one here.
