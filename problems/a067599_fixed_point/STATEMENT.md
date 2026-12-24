# A067599: a fixed point of the prime-factorization encoding

- **Field:** math (elementary number theory, computation)
- **Source:** OEIS A067599, comment by F. T. Adams-Watters (Dec 18 2006): "a(31) = a(177147) = 311.
  Is there any solution to a(n) = n?"; formalized in google-deepmind/formal-conjectures (shallow
  clone at commit `e9d6584`, 2026-12-13), file `FormalConjectures/OEIS/67599.lean`, declaration
  `OeisA67599.conjecture`, `@[category research open, question, AMS 11]`.
- **Added:** 2026-12-13

## Statement

For n >= 2 write n = p_1^e_1 ... p_r^e_r with primes p_1 < ... < p_r and e_i >= 1. Let a(n) be the
integer whose decimal representation is the concatenation of the decimal representations of
p_1, e_1, p_2, e_2, ..., p_r, e_r (exponent 1 is written, e.g. a(2) = 21, a(6) = 2131,
a(24) = 2331). The formal-conjectures statement (quoted, Lean not built here):

```lean
def concatenateNats (a b : ℕ) : ℕ :=
  a * (10 ^ (Nat.digits 10 b).length) + b

def a (n : ℕ) : ℕ :=
  if n < 2 then 0
  else
    let factors : List ℕ := n.primeFactorsList.dedup
    let flat_list : List ℕ := factors.flatMap fun p ↦ [p, n.primeFactorsList.count p]
    flat_list.foldl concatenateNats 0

theorem conjecture : ∃ n : ℕ, 2 ≤ n ∧ a n = n
```

So the question is: **is there an n >= 2 with a(n) = n?** One such n (with its factorization
proved) settles it affirmatively. No finite search can settle it negatively; a search with no
hit gives only "no fixed point in <range>".

Matching check: `primeFactorsList` is sorted ascending, `dedup` keeps the first occurrence, so the
list is p_1 e_1 ... p_r e_r; `foldl concatenateNats 0` starts with 0·10^k + p_1 = p_1 and appends
each number's decimal digits. This is the OEIS definition. No misformalization found.

**Reduction used by the search.** Let P = p_r be the largest prime of n, e = e_r, m = n / P^e
(so m = 1 or every prime of m is < P), c = a(m) for m >= 2, L = number of digits of P and
l = number of digits of e. Then a(n) = n reads

- m = 1: P^e = P·10^l + e;
- m >= 2: m·P^e = c·10^(L+l) + P·10^l + e.

For e = 1 the second line is linear in P: P·(m - 10) = c·10^(L+1) + 1, so (m, L) determine P.
Every fixed point n has exactly one such (m, P, e).

## Literature check

- **Searches:**
  - 2026-12-13, WebFetch of https://oeis.org/A067599: the entry (comments of Adams-Watters 2006
    and M. F. Hasler, Oct 06 2013: "There is no fixed point below 3*10^6").
  - 2026-12-13, WebSearch `A067599 fixed point "a(n) = n" prime factorization concatenation
    exponents including 1` -> the OEIS entry, unrelated OEIS entries (A376294, A069359), the
    Wikipedia "Home prime" page; no fixed point or later search bound reported.
  - 2026-12-13, grep of the formal-conjectures clone for `67599` -> only the file above; its
    docstring adds nothing beyond the OEIS question.
  - Related but different: OEIS A080670 writes exponent 1 as nothing ("Conway's prime climb");
    there J. Davis's 13532385396179 = 13·53^2·3853·96179 is a fixed point. In the A067599
    encoding that number maps to 131532385319617 91 (with the trailing 1s), not to itself, so it
    is not a witness here (re-checked in test_problem.py). Known from general knowledge of the
    Conway problem; not cited as a source.
- **Sources (opened 2026-12-13):**
  - OEIS A067599, "Decimal encoding of the prime factorization of n", https://oeis.org/A067599.
  - formal-conjectures `FormalConjectures/OEIS/67599.lean` (local clone `e9d6584`).
- **What is known:** no n with 2 <= n < 3·10^6 has a(n) = n (Hasler 2013, OEIS comment). No
  proof of non-existence and no larger search found.
- **Verdict:** open. (The recheck of 2026-12-19 below found a larger published sweep.) A witness would settle the
  formal-conjectures statement (it would still need review before `proved` here).

### Literature recheck 2026-12-19

GitHub DicksonWu654/conjecture-attempts (commits of Nov 2026) reports a null search for A067599
fixed points by direct sweep over 2..10^8 and by constrained tuples over 10^8+1..10^19-1, so
our plain range 2..3*10^7 is not new. Also related: Y. Yu, Zenodo records 24700086 and 24708239
(30 Nov and 1 Dec 2026) on excluding 3-full and powerful fixed points. Not read in full here.

## Target screen

- **Why this target:** an obscure `research open` existence question with an exactly checkable
  witness (n, its factorization, and a primality proof of each prime), and a reduction that makes
  structured search cheap: for e = 1 a candidate is one modular test per (m, L).
- **Best known and the gap:** no fixed point below 3·10^6. Gap: everything above.
- **What would count:** full: a fixed point n, re-checked by verify.py (primes proved by
  deterministic Miller-Rabin below 3.3·10^24 or trial division). Partial: "no fixed point for
  n <= X" and "no fixed point n = m·P^e (P the largest prime) with m <= M, for e >= 2, and for
  e = 1 with P < 10^24", each with exact bounds.
- **First attack:** scan m <= M with a smallest-prime-factor sieve, compute c = a(m), and solve
  the reduction for P (e = 1: test (m - 10) | c·10^(L+1) + 1 for L <= 24; e >= 2: integer roots).
  Every n <= 3M has m <= M (P >= 3 when m >= 2), so the same scan is exhaustive up to 3M.

## Plan

search.py: the scan above with a sieve, writing result.json (bounds, counts, any witness).
verify.py: re-derives the bounds with separate code (different sieve, direct digit strings for
a(m), a separate e >= 2 solver), checks every recorded witness from its factorization with exact
primality tests, and rejects malformed records. No Lean work (Lean is not available locally).
