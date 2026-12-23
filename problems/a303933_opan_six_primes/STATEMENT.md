# OEIS A303933: odd primitive abundant numbers with 6 distinct prime factors

- **Field:** number theory (abundant numbers, exhaustive enumeration)
- **Source:** OEIS A303933 (Jacob Liddy, May 2018; keywords hard, more), https://oeis.org/A303933
- **Added:** 2026-12-21

## Statement

For a positive integer N let h(N) = sigma(N)/N (sigma = sum of divisors). N is *abundant* if
h(N) > 2, *perfect* if h(N) = 2 and *deficient* if h(N) < 2. N is *primitive abundant* if N
is abundant and every proper divisor of N is deficient (OEIS A006038 / A188439 wording).
A303933(n) is the number of odd primitive abundant N with exactly n distinct prime factors
(omega(N) = n). Known: 0, 0, 8, 576, 3913172 for n = 1..5. The target is A303933(6).

Working form used by the programs. Write N = p_1^e_1 ... p_k^e_k with odd primes
p_1 < ... < p_k. Every proper divisor of N divides some N/p_i and h is strictly increasing
under divisibility, so N is primitive abundant iff h(N) > 2 and h(N/p_i) < 2 for every i.
With r(p, e) = h(p^(e-1))/h(p^e) = 1 - (p-1)/(p^(e+1)-1), this reads
h(N) > 2 and h(N) * max_i r(p_i, e_i) < 2. Perfect divisors would need the exact value 2;
the programs compare exactly and stop with an error if h = 2 ever occurs (so no outside
result on odd perfect numbers is used).

Restricted classes recorded here (all with omega(N) = k):
- squarefree (all e_i = 1);
- Omega(N) = sum e_i equal to a given m (finite for each m);
- all e_i <= E for a given cap E (finite for each E).

No Lean challenge: this is a finite count, checked by programs.

## Literature check

- **Searches (2026-12-21):** OEIS A303933 page (read through a fetch tool: data 0, 0, 8, 576,
  3913172; comment of Jacob Liddy, Oct 16 2018: a(6) "possibly 59687996404445, but this is
  at present unverified"; no formula or program); web search "A303933 odd primitive abundant
  numbers with n distinct prime factors" (found the OEIS page, the Liddy–Riedl report, the
  Amato–Hasler–Melfi–Parton JNT paper, Zelinsky arXiv:2005.12118, Amato et al.
  arXiv:1803.00324); web search for the exact string "59687996404445" (no relevant hit);
  web search "odd primitive abundant numbers six distinct prime factors count computation
  Diciunas" (same sources, Liddy's archive page); GitHub code search "A303933" (Liddy's
  archive page at math.uakron.edu, a dossier Arnav-M10/conjectures restating the five-prime
  count, nothing with a six-prime count other than Liddy's), "59687996404445" (only
  liddyjacob/paper intro.tex, Liddy's own report source); GitHub repo search "primitive
  abundant" (liddyjacob/OPAN_Finder_Two 2018, atbolsh/primitive_abundant, bilalaytekin,
  Trigodil/opan-verify, shu195/odd-weird-sqfree-bound; README of Trigodil/opan-verify read:
  scripts for a MathOverflow question, no counts). DataCite (api.datacite.org) is blocked
  from this session (HTTP 403), so Zenodo/figshare were not searched through it.
  Refresh (2026-12-21, round 6): web search "odd primitive abundant numbers six distinct
  prime factors count verified 2026" found the same sources (Liddy–Riedl report, Amato et
  al. on arXiv and its JNT copy at libra.unine.ch, read: it says the omega = 6 count "was
  announced in 2018 by Liddy" and gives no value, and does not contain 59687996404445; OEIS
  A303933; Zelinsky arXiv:2005.12118; Liddy's archive page, now also at
  sforcey.github.io/sf34/opans0_6.html). No independent check of a(6) found.
  Refresh (2026-12-21, round 10): OEIS A303933 re-read (data still 0, 0, 8, 576, 3913172;
  a(6) only in Liddy's 2018 comment as "possibly 59687996404445 ... unverified"; no
  extension); web search "A303933" / "odd primitive abundant numbers" six distinct prime
  factors (same sources as before); web search for the exact string "59687996404445" (no
  relevant hit); GitHub code search "A303933" (only this repo) and repo search "primitive
  abundant" (same repos as before); DataCite now reachable: query "primitive abundant" (no
  record with a six-prime count) and query "A303933" (four versions of one Zenodo record,
  R. Kawane, "Unconditional Prime-Factor Lower Bounds for Odd Weird Numbers and Sharp
  Multi-Band Criteria for Primitive Weird Numbers in Erdős Problem 470", 10.5281/zenodo.24899810
  and versions, Dec 2026; its abstract, read through a fetch tool, says a "768-bit dual-bound
  symbolic closure ... certifies all 59,687,996,404,445 six-prime odd primitive abundant
  numbers pseudoperfect"; it does not say how the list was obtained or whether the count
  was enumerated independently of Liddy's database, the PDF was not opened, and it is an
  unreviewed preprint, so it is recorded as a second statement of Liddy's value, not as a
  verification); alphaXiv search "odd primitive abundant numbers" (Amato et al. 1802.07178;
  P. Wallisch, arXiv:2612.17714, Dec 2026, read: Theorem B says (a+1)^2 <= tau(N) for every
  p^a || N in an odd primitive nondeficient N; unreviewed, not used in any count here; no
  count of six-prime OPAN; and an unrelated 2612 note on divisor sums). Verdict unchanged:
  no independent count of a(6) found.
- **Sources:**
  - OEIS A303933, https://oeis.org/A303933 (read 2026-12-21).
  - J. P. Liddy and J. M. Riedl, "An algorithm to determine all odd primitive abundant
    numbers with d prime divisors", University of Akron Honors Research Projects 728 (2018),
    https://ideaexchange.uakron.edu/honors_research_projects/728/, PDF via
    https://core.ac.uk/download/232684326.pdf (read 2026-12-21 through a summarizing
    reader). States |OPAN(6)| = 59687996404445 from an implementation; the largest 6-prime
    OPAN listed is 3^38 5^28 17^16 257^8 65537^4 4294967291^2; the correctness proof of the
    algorithm is marked "THIS PROOF NEEDS WORK" in the text, and no independent check is
    described.
  - Liddy's archive page, https://www.math.uakron.edu/~sf34/opans0_6.html (read 2026-12-21):
    a ~500 MB zipped database of OPANs with 1 to 6 prime factors; no count, no verification
    statement. Not downloaded.
  - G. Amato, M. F. Hasler, G. Melfi, M. Parton, "Primitive abundant and weird numbers with
    many prime factors", J. Number Theory 201 (2019) 436–459, arXiv:1802.07178 (read
    2026-12-21 through a summarizing reader). Table 1: odd squarefree PAN with omega = 5, 6,
    7, 8: 87, 14172, 101053625, 3475496953795289. Table 2: odd PAN by Omega (with
    multiplicity) = 5, 6, 7, 8: 121, 15772, 102896101, 3475842606319962. No count of all odd
    PAN by omega.
  - V. Diciunas, "On the number of odd primitive abundant numbers with five and six distinct
    prime factors", Vilnius Conference in Combinatorics and Number Theory, abstract book
    p. 12 (2017): cited from OEIS A303933 and Amato et al., not opened.
  - L. E. Dickson, Amer. J. Math. 35 (1913) 413–422 (finiteness for each omega): cited from
    OEIS, not opened.
- **What is known:** a(3) = 8, a(4) = 576 (OEIS), a(5) = 3913172 (Diciunas 2017, per OEIS).
  a(6): only the unverified value 59687996404445 of Liddy (2018), from an algorithm whose
  correctness proof is incomplete by its own text. Squarefree counts up to omega = 8 and
  Omega-indexed counts up to Omega = 8 are published (Amato et al. 2019).
- **Verdict:** a(6) is open (one unverified value). This problem adds an independent exact
  program, reproductions of the published values it can reach, and exact counts for
  restricted six-prime classes; a full a(6) only if the computation finishes with a
  termination argument.

### Recheck by account D, 2026-12-23

Opened (saved copies; read by the reviewer on 2026-12-23): V. Diciunas, "On the number of odd
primitive abundant numbers with five and six distinct prime factors", abstract, Vilnius Conference
in Combinatorics and Number Theory 2017, abstract book pp. 11-12, Internet Archive copy
http://web.archive.org/web/20241109230252/http://mjcnt.phystech.edu/conference/vilnius/Vilnius2017.pdf :
"we prove that opa(5) = 3,913,172 ... Up to now more than 50 trillions of such numbers were found,
so opa(6) > 5 * 10^13." This replaces "not opened" for that source; his slides were not obtained.
J. Liddy's LaTeX source (public GitHub; `intro.tex`, `lexalg.tex`): the value 59687996404445, the
example with 3^38, and "THIS PROOF NEEDS WORK" in the correctness proof. OEIS A303933 (the comment
"possibly ..., at present unverified"). Opened by the helper: Amato, Hasler, Melfi, Parton,
arXiv:1802.07178v2 and J. Number Theory 201 (2019); OEIS A006038. Not opened: Dickson 1913; Hagis
1980; Chein 1979. Not searched: MathSciNet, zbMATH, Google Scholar.

What is known now: a(6) > 5*10^13 (Diciunas 2017, published abstract); a(6) = 59687996404445
announced and unverified (Liddy 2018). Verdict: open; this record's bound is above the published
one, and whether it exceeds what Diciunas reached is unknown.

## Target screen

- **Why this target:** a "hard, more" OEIS term with a single unverified value; an
  independent count, or verified restricted counts, is useful data.
- **Best known and the gap:** a(5) known; a(6) unverified (59687996404445).
- **What would count:** full a(6) with an exact program whose exponent loops provably
  terminate; failing that, exact counts of six-prime odd PAN in finite classes (squarefree,
  fixed Omega, bounded exponents), each cross-checked against published totals where
  possible (e.g. Table 2 of Amato et al. for Omega = 7).
- **First attack:** depth-first search over prime powers in increasing prime order with
  exact rational pruning; at the last prime, exponent 1 gives an interval of primes counted
  with a prime-counting function, and exponent >= 2 leaves at most two candidates near
  1/(2/h - 1).

## Plan

search.py drives a C enumerator (opan.c): exact comparisons through GMP (linked from the
system libgmp, prototypes declared by hand, no headers installed), a long double filter
with an exact fallback, and prime counts by a sieve table plus Meissel–Lehmer above it.
verify.py re-derives the small counts (k <= 4 and the six-prime classes with small Omega)
from scratch with Python integers and Fraction by brute force over explicit candidates, and
checks the recorded totals for internal consistency.
