# Total-collapse primes: complete lists beyond 10^6

- **Field:** number theory (arithmetic dynamics over finite fields)
- **Source:** OEIS A401667, A400024, A400025 (Igor M. Zhuk, Nov 2026), whose entries say
  "completeness of the list above 10^6 is not established"; companion preprint I. M. Zhuk,
  *Total-Collapse Primes of Polynomial Maps over GF(p): Eighteen Families and Two Related
  Sequences*, Zenodo doi:10.5281/zenodo.23856837 (2026).
- **Added:** 2026-12-21

## Statement

For a prime p, a map f : GF(p) -> GF(p) and a nonempty set A of GF(p) with f(A) contained in A,
call p a *total-collapse prime* for (f, A) if every x in GF(p) has an iterate f^k(x) in A
(k >= 0). Since A is invariant and GF(p) is finite, this holds iff every periodic point of f lies
in A. So p fails iff some x not in A is periodic (f^L(x) = x for some L >= 1), and then the
whole cycle of x avoids A (a cycle meeting the invariant set A lies in A).

The three families (exact OEIS definitions, read 2026-12-21):

1. **A401667.** Primes p >= 5 with f = K(u) = (u^3 - 7u)/6 (division by 6 in GF(p)) and
   A = {-1, 0, 1}. Data: 5, 7, 13, 19, 31, 47, 59, 73, 151, 331, 401, 1943069, 83584483,
   158450797, 1554906533.
2. **A400024.** Primes p with f = T(x) = V_8(x)^2, V_8(x) = ((x^2 - 2)^2 - 2)^2 - 2, and
   A = {1}. Data: 3, 5, 13, 17, 23, 47, 71, 89, 193, 313, 863, 1103, 1777, 107183, 84814153,
   342037921.
3. **A400025.** Primes p with f = T(x) = V_9(x)^2, V_9 = V_3 o V_3, V_3(x) = x(x^2 - 3), and
   A = {0}. Data: 2, 11, 73, 1297, 6733, 7393, 658871, 1295447.

4. **A402158** (added during the work; its entry is complete only to 10^6, "a bounded-step
   orbit scan up to 5*10^8 found no further terms"). Primes p with
   f = T(z) = (z + 2) P(z) + z, P(z) = z^7 + 5z^6 + 6z^5 - 2z^4 - 4z^3 + 2z^2 + 9z - 1, and
   A = {-2}. Data: 3, 7, 17, 233, 1373, 1531, 5861, 27427, 52937, 125287.

For A400024, A400025 and A402158 the definitions run over all primes; A = {1} (V_8(1) = -1) and
A = {0} and A = {-2} (T(-2) = -2) are fixed for every p. For A401667, 6 is invertible since p >= 5, K(0) = 0, and K swaps
1 and -1, so A is invariant.

**Claim targeted here.** For each family F and a bound N_F, the terms p <= N_F are exactly the
listed ones: every other prime p <= N_F has a periodic point outside A (recorded as a
certificate), and every listed p <= N_F collapses (full traversal of GF(p)). This is a finite
statement per family; no Lean challenge (a computation over millions of primes, checked by
certificates).

## Literature check

- **Searches:** 2026-12-21.
  - OEIS entries A401667, A400024, A400025 (internal format), and the sister entries A402659,
    A400026, A402158, A402935, A402936, A403569, A403391, A401173, A398745, A402310: read for
    definitions, data and completeness comments.
  - GitHub Nondual-Observer/total-collapse-primes-oeis: README and cards CARD_05, CARD_06,
    CARD_11 (one commit; the cards repeat the OEIS text: same terms, same "completeness above
    10^6 is not established").
  - Zenodo record 23856837 (v1.0.1, 1 Nov 2026): metadata; no later version listed.
  - DataCite `query="total-collapse"` and `query=Zhuk collapse primes`: nothing relevant.
  - Web search `"total-collapse primes" OR "A401667" OR "A400025" OR "A400024" Zhuk GF(p)`:
    the OEIS page, a GitHub card, and hexagonmath.org/2611.00883v1 (the same preprint, 11 pp,
    22 Nov 2026), which proves necessary conditions and does not claim completeness.
  - OEIS history pages: refused to the fetch tool (bot check), not read.
- **Sources:** (all opened 2026-12-21)
  - I. M. Zhuk, OEIS A401667 (%I #7, Nov 13 2026), A400024 (%I #5, Nov 28 2026), A400025
    (%I #5, Nov 29 2026).
  - I. M. Zhuk, Total-Collapse Primes of Polynomial Maps over GF(p): Eighteen Families and Two
    Related Sequences, Zenodo doi:10.5281/zenodo.23856837 (2026); hexagonmath.org/2611.00883v1
    (abstract and front matter).
  - T. Vasiga and J. Shallit, On the iteration of certain quadratic maps over GF(p), Discrete
    Math. 277 (2004) 219-240 (cited by Zhuk; not opened).
- **What is known:** each entry says: no other terms below 10^6 by exhaustive traversal; terms
  above 10^6 were found by a bounded-step orbit scan (to 2 * 10^9) and each certified by full
  traversal; completeness above 10^6 is not established. Necessary conditions given there:
  A401667: Kronecker(13, p) <= 0 and min(Kronecker(19, p), Kronecker(-5, p)) <= 0 (fixed points
  +-sqrt(13); 2-cycles from u^4 - 7u^2 + 36); A400024: p != 7 (mod 12); A400025: p = 2 or
  p == +-1 (mod 12). For the K_5 and K_8 sisters (A403569, A403391) the author reports
  exhaustive searches to 3.5 * 10^8 and 2.5 * 10^8; for A401667, A400024 and A400025, no bound
  beyond 10^6.
- **Verdict:** open as stated (complete lists above 10^6 not established anywhere found). This
  problem adds certified complete lists up to N_F. A term found above 10^6 and missing from the
  OEIS data would be new; finding the listed terms again is a reproduction.

### Recheck by account D, 2026-12-23

Opened by the helper (2026-12-23): OEIS A401667, A400024, A400025, A402158 (text format; revision
stamps unchanged; the completeness comments as quoted above); the author's repository
Nondual-Observer/total-collapse-primes-oeis (one commit, 2026-12-15): exact bound 10^6 for these
four cards, "completeness of the lists above P_exact remains open". Not opened: the Zenodo PDF
(doi:10.5281/zenodo.23856837); Vasiga, Shallit (2004); OEIS history pages. Not searched: MathSciNet,
zbMATH, Google Scholar. The lead reviewer did not re-open these pages.

Verdict unchanged: no source found that settles completeness on (10^6, bound].

## Target screen

- **Why this target:** an obscure finite variant (OEIS completeness), stated as open in the
  entries themselves.
- **Best known and the gap:** complete to 10^6 (exhaustive); partial lists to 2 * 10^9 from a
  bounded-step orbit scan. Gap: completeness on (10^6, N].
- **What would count:** complete lists to 10^8 for all three (full target); a smaller bound for
  some family (partial, recorded with its bound); any new term.
- **First attack:** per prime, the QR obstruction where the entry gives one (O(log p)), else
  forward orbits from small start points with Brent cycle detection, stopping early when the
  orbit enters A and remembering distinguished points known to reach A, so later starts merge
  cheaply; full traversal only when many starts all reach A. Each excluded prime then carries a
  one-byte certificate (the start point whose orbit closes a cycle outside A).

## Plan

`tc.c` scans the primes in [lo, hi] for one family and writes one code per prime: 0 = term
(full traversal), 1 = QR/basin lemma, c >= 2 = the orbit of x = c closes a cycle outside A
(large c escape to an explicit list). Codes are stored lzma-compressed with the term list.
`verify.py` (pure Python, exact integers, no code from this folder): re-sieves to N and checks
that the code file covers each prime once, in order; that code 0 sits exactly at the claimed
terms; for a seeded random sample of primes, re-checks each certificate from scratch (lemma:
an explicit periodic point outside A via Tonelli-Shanks, or a polynomial gcd with x^p - x
showing the basin of A is too small; orbit: walk from c, find the cycle by Floyd, check that it
avoids A); and for every prime below a small bound recomputes the full functional graph and
compares. Full traversal of the large terms is `verify.py --terms` (slow, optional) and is
also done by the C search.
