# Result: Total-collapse primes: complete lists beyond 10^6

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Complete lists, every excluded prime with a certificate (not reviewed):

| OEIS | map, target | complete to | terms p <= bound |
| --- | --- | --- | --- |
| A401667 | (u^3 - 7u)/6, {-1, 0, 1} | 10^8 | 5, 7, 13, 19, 31, 47, 59, 73, 151, 331, 401, 1943069, 83584483 |
| A400024 | V_8(x)^2, {1} | 10^8 | 3, 5, 13, 17, 23, 47, 71, 89, 193, 313, 863, 1103, 1777, 107183, 84814153 |
| A400025 | V_9(x)^2, {0} | 10^8 | 2, 11, 73, 1297, 6733, 7393, 658871, 1295447 |
| A402158 | (z + 2) P(z) + z, {-2} | 5 * 10^7 | 3, 7, 17, 233, 1373, 1531, 5861, 27427, 52937, 125287 |

No new terms: each list is exactly the OEIS data up to the bound (read 2026-12-21). What is new
is completeness on (10^6, bound]: the entries say "completeness of the list above 10^6 is not
established" (A402158: "a bounded-step orbit scan up to 5*10^8 found no further terms"). The
data are `result.json` with `codes_<oeis>.xz` (one code per prime 5 <= p <= bound).

## How it was checked

**Search** (`tc.c`, gcc 13.3 `-O2 -march=native`, one process under `nice -n 10`; wall times on
a shared 4-core machine):

```sh
gcc -O2 -march=native -o /tmp/tcw/tc problems/total_collapse_primes/tc.c -lm
tc 1 5 100000000 codes1.bin > out1.txt   # A401667, 484 s
tc 2 5 100000000 codes2.bin > out2.txt   # A400024, 998 s
tc 3 5 100000000 codes3.bin > out3.txt   # A400025, 555 s
tc 7 5 50000000  codes7.bin > out7.txt   # A402158, 635 s
python3 problems/total_collapse_primes/search.py --assemble DIR   # writes result.json + codes
```

`search.py HI` runs the same pipeline in one go (one bound for every family).

For each prime p the scan first tests a lemma (code 1); otherwise it walks the orbits of
x = 2, 3, ... with Brent's cycle detection, stopping when a walk enters A or meets a
distinguished point (low 5 bits zero, Montgomery form) already known to reach A. The first start
whose walk closes a cycle avoiding A is the certificate (code = x, or 255 with x in `escapes`).
After 4000 good walks or a step budget the whole functional graph is traversed (term, or an
escape start). Scan statistics:

| OEIS | primes | lemma | orbit codes 2..254 | escapes | full traversals | walk steps |
| --- | --- | --- | --- | --- | --- | --- |
| A401667 | 5761453 | 3600649 | 2160725 | 66 | 28 | 2.67 * 10^10 |
| A400024 | 5761453 | 1440496 | 4320858 | 85 | 30 | 3.18 * 10^10 |
| A400025 | 5761453 | 2880979 | 2880436 | 31 | 17 | 1.92 * 10^10 |
| A402158 | 3001132 | 1714874 | 1286211 | 38 | 16 | 1.18 * 10^10 |

The lemmas (each proof is elementary; verify.py checks an explicit witness, not the proof):

- A401667, 13 a square, p > 13: r^2 = 13 gives K(r) = r(13 - 7)/6 = r, and r is not in A
  (r = 0 needs p | 13, r = +-1 needs p | 12).
- A401667, 19 and -5 squares, p > 19: with a^2 = 19, s^2 = -5, u = (a + s)/2 solves
  u^2 - au + 6 = 0, a factor of u^4 - 7u^2 + 36, which divides 6^4 (K(K(u)) - u) (OEIS
  A401667); so K(K(u)) = u, and u is not in A (u = 0 needs 6 = 0, u = +-1 needs 49 = 19).
- A400024, p == 7 (mod 12): write x = y + 1/y with y in GF(p)* or y^(p+1) = 1; then
  V_8(x) = y^8 + y^-8. V_8(x) = 1 forces ord(y) = 48 and V_8(x) = -1 forces ord(y) in
  {3, 6, 12, 24}; as 12 divides neither p - 1 nor p + 1, only ord 3 (x = -1) and ord 6 (x = 1)
  occur. So the preimages of 1 under T are +-1, and -1 has none (T(x) = -1 needs -1 to be a
  square, but p == 3 mod 4). The basin of 1 is {1, -1}.
- A400025, 3 a non-residue: T(x) = 0 iff V_9(x) = 0 iff V_3(x) is a root of V_3, which is 0
  only; and V_3(x) = 0 iff x = 0. The basin of 0 is {0}.
- A402158, p > 11 and P has a root in GF(p) (tested in the search by deg gcd(P, x^p - x) > 0,
  not by the class-field criterion of the OEIS entry): T(z) - z = (z + 2) P(z), so a root is a
  fixed point, and it is not -2 because P(-2) = -11.

**Verification** (`verify.py`, pure Python, exact integers, imports nothing from this folder):

```sh
python3 problems/total_collapse_primes/verify.py                # 21 s
python3 problems/total_collapse_primes/verify.py --all-lemmas --families=A401667,A400024,A400025  # 25 s
python3 problems/total_collapse_primes/verify.py --terms        # every term in full (not run)
```

It re-sieves the primes to each bound and checks that the codes cover them one for one, that
code 0 sits exactly at the claimed terms and 255 at the escapes; recomputes the whole functional
graph for every prime <= 5000; re-checks every certificate for p <= 10^5, every escape, and 300
seeded random certificates per family above 10^5 plus the largest prime (orbit codes: Brent from
the start gives a periodic point whose whole cycle is walked and must avoid A; lemma codes: an
explicit periodic point from Tonelli-Shanks square roots, or root counts deg gcd(g, x^p - x));
and traverses every term <= 2 * 10^6 in full. The two larger terms (83584483, 84814153) were
traversed in full only by tc (and, per the OEIS entries, by Zhuk); `--terms` would repeat that in
Python (minutes each) and was not run. `--all-lemmas` (run, 25 s) re-tests the lemma condition at
every code-1 prime of A401667, A400024 and A400025, where the condition is proved to exclude p
(above), so those 7.9 * 10^6 exclusions are re-checked in full; for A402158 it would need a
root count per prime (about an hour) and was not run. Controls: `controls/verify/good/` (all
four families to 20000, codes inline) and nine near misses in `controls/verify/bad/` (a term
dropped, an orbit certificate entering A, lemma codes where no lemma applies for A400024 and
A402158, a non-term claimed, truncated codes, hi raised past the codes, a wrong escape start, a
float), all rejected.

**Scope.** Every prime is certified by the C scan. Re-checked independently in Python: all
coverage and code positions, every certificate below 10^5, every escape, all lemma exclusions of
the first three families, and 300 random orbit or lemma certificates per family above 10^5. The
remaining orbit certificates above 10^5 (about 1.06 * 10^7 over the four families) rest on the
C scan; re-checking all of them in Python would take about 10^11 interpreted steps (not done).

`test_problem.py` checks the lemmas against full traversal for p < 4000, the scan's codes
against full traversal for p <= 3000 and all its certificates for p <= 30000, the OEIS prefix
below 10^6, the recorded result and the controls.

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

**Verdict: HOLDS WITH CORRECTIONS.** The four lists are complete to their bounds as far as two
separate programs and the lemmas show. The correction: the claim understated how much of that rests
on runs outside CI.

Re-derived (reviewer).
- Reduction: with a target set A closed under f, every x reaches A iff every periodic point lies in
  A. So one orbit that closes a cycle outside A excludes p.
- A401667, 13 a square: r^2 = 13 gives K(r) = r, and r is not 0 or +-1 for p > 13.
- A401667, 19 and -5 squares: u = (a + s)/2 with a^2 = 19, s^2 = -5 satisfies u^2 - au + 6 = 0,
  hence u^4 - 7u^2 + 36 = 0, K(u) = -6/u and K(-6/u) = u; u = +-1 would need 49 = 19.
- A400024, p = 7 mod 12: with x = y + 1/y, V_8(x) = y^8 + y^-8; V_8 = 1 forces order 48, V_8 = -1
  forces order 3, 6, 12 or 24; 12 divides neither p - 1 nor p + 1, so only x = +-1; T = -1 is
  impossible because -1 is not a square. The basin of 1 is {1, -1}.
- A400025, 3 not a square: V_3(w) = w(w^2 - 3) vanishes only at 0, so only 0 maps to 0.
- A402158: a root r of P is a fixed point of T, and P(-2) = -11, so r is not -2 for p other than 11.
- Certificate kinds: every prime has exactly one code (term, lemma, orbit start, escape); no
  "unknown" outcome exists in `tc.c`.

Runs.
- Helper: `verify.py` exit 0 (25 s); controls 1 good accepted, 9 bad rejected; pytest 5 passed;
  `verify.py --all-lemmas` for all four families exit 0 (830 s); `verify.py --terms` exit 0 (139 s);
  `tc` re-run for all four families with codes, escapes and terms identical to the record. This file
  says above that `--all-lemmas` for A402158 and `--terms` were not run; they have been now, off-CI.
- Helper, separate code: `docs/review-d/total_collapse_primes_check.py` and `.c` (plain remainder
  arithmetic, no code from `tc.c`). Every prime below 2*10^5 decided from the definition for all
  four families: the terms are the listed ones. Every recorded code re-checked over the whole range:
  A402158 (3,001,132 primes), A401667 (5,761,453 primes) and A400025 (5,761,453 primes): 0 failures,
  every term traversed in full, every orbit and escape certificate walked around its cycle; lemma
  codes by an explicit periodic point (A402158, A401667) or by the lemma condition at every such
  prime and an explicit cycle at every 16th (A400025). A400024: 5,761,453 primes, 0 failures, checked the same way as A400025.
- Reviewer, own program: every prime below 8000 decided from the definition for all four families:
  the terms equal the OEIS data, and no prime that meets a lemma condition is a term (617, 252, 508
  and 574 primes). The two large terms in full, by squaring the map 27 times so that every x is
  sent to a periodic point: p = 83584483 (A401667) and p = 84814153 (A400024), 0 points outside the
  target; control p = 83584499: 83,584,462 points outside.

Near misses (reviewer): the term 401 left out; a false term 1009 added; the bound of A400025 raised
by 1000 with the same codes: exit 1 each. A true copy: exit 0. Helper's findings, which stand: the
default `verify.py` **accepts** a false orbit certificate above 10^5 (p = 50000617, A400025) and a
record in which the term 83584483 is replaced by the non-term 83584499. It samples 300 of about 5.7
million primes per family above 10^5, and the sample is seeded by the codes file itself.

What rested on the C scan alone in the record as written: 10,627,981 orbit certificates above
10^5; 1,709,237 lemma codes of A402158 above 10^5 (the claim named only the orbit certificates); the
full traversal of 83584483 and 84814153.

Prior art (helper; OEIS entries read 2026-12-23): the four entries still say "completeness of the
list above 10^6 is not established". The author's repository (Nondual-Observer/
total-collapse-primes-oeis, 2026-12-15) gives the exact bound 10^6 for these four cards and 10^8 for
four other cards with the same code. Nothing found that settles (10^6, bound] for these four.
Not opened by anyone here: the Zenodo PDF (10.5281/zenodo.23856837), Vasiga-Shallit 2004, OEIS
history pages. Not searched: MathSciNet, zbMATH, Google Scholar. The lead reviewer did not re-open
these pages; this paragraph is first pass.

Claim changed: it now says what CI checks, what was run once outside CI, and what rested on the C
scan alone; "re-checks all lemma exclusions" became "re-tests the lemma condition".

Least sure: the 10.6 million orbit certificates above 10^5 are checked by two C programs (the
search and the helper's), both by Claude models, each run once here; CI protects about 600 of them.

What could become `proved`: the statement is finite, and every part now has a check by code other
than the search. Missing: a verify script in the repository that covers every certificate (a compiled
checker driven by `verify.py`, after review by a different model), or a lower bound that Python can
check in full; then a frozen statement and a receipt. Needs a review by a different model: both
programs in `docs/review-d/`, the reworded claim.

## Dead ends

- A402659 (V_5(x)^2 -> {0, 1}) and A400026 (V_7(x)^2 -> {0, 1}), also incomplete above 10^6
  per OEIS: the orbit method is about 50 times slower there (7.6 * 10^3 walk steps per prime
  below 10^5 against about 150 for the families above; orbits fall into very long cycles), so
  they were not scanned past 10^5 (terms below 10^5 matched OEIS). A certificate of a different
  kind (e.g. short-period points from gcds with dynatomic factors) would be needed.
- A402936 (x^2 (x - 2)^2, all orbits reach fixed points) and A402935 (cycle through 4), also
  incomplete above 10^6: A402936 checked to 10^5 only (terms matched OEIS); not taken further
  for lack of budget. A402935 not attempted.
- First timing runs: plain 64-bit `%` arithmetic was about 1.5 times slower than Montgomery
  form; single-lane latency bounds the walk at about 16 to 22 ns per step.
