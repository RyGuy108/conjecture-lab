# Fixed points of sums of d*tau(d) over proper divisors (A245211, A245212), finite check

- **Field:** math (elementary number theory, computation)
- **Source:** OEIS A245211 comment "Conjecture: 21 is only number such that a(n) = n"; OEIS A245212
  comments "If a(n) = 0 then n must be > 10^7" and "Conjecture: a(n) = sigma(n) iff n is a power
  of 2". Both entries by Jaroslav Krizek, Jul 23 2014.
- **Added:** 2026-12-13

## Statement

tau = number of divisors, sigma = sum of divisors, F(n) = sum_{d|n} d*tau(d) (OEIS A060640,
multiplicative, F(p^e) = sum_{j=0}^{e} (j+1) p^j). For n >= 1:

- A245211: a(n) = sum_{d|n, d<n} d*tau(d) = F(n) - n*tau(n).
- A245212: b(n) = n*tau(n) - a(n) = 2*n*tau(n) - F(n).

Three questions (n ranges over all positive integers):

- **(Q1)** a(n) = n, i.e. F(n) = n*(tau(n)+1). Conjecture: only n = 21.
- **(Q2)** b(n) = sigma(n), i.e. F(n) + sigma(n) = 2*n*tau(n). Conjecture: exactly the powers of
  2 (n = 2^k, k >= 0; n = 1 included since b(1) = 1 = sigma(1)).
- **(Q3)** b(n) = 0, i.e. F(n) = 2*n*tau(n). OEIS: no solution n <= 10^7.

Targets here are finite or structural pieces only: exhaustive checks of Q1-Q3 for n <= N, and
for Q1 a lemma that rules out every n with tau(n) <= X (and with it every n below an explicit
bound) by exact finite case analysis. No Lean challenge (none of these is settled here).

## Literature check

- **Searches:**
  - 2026-12-13, WebSearch `"A245211" OR "A245212" sum d*tau(d) proper divisors equals n conjecture 21`
    -> the two OEIS entries and the A245212 internal page; unrelated arXiv papers (small divisors,
    divisor sums as two squares, powerfree sums). Nothing on these equations.
  - 2026-12-13, WebSearch `sum over divisors d of n of d*tau(d) equals n(tau(n)+1) perfect number analogue`
    -> general divisor-function pages, near-perfect and multiperfect papers; nothing on this equation.
  - 2026-12-13, WebSearch `"A060640" sum d*tau(d) multiplicative "n*tau(n)"` -> OEIS A060640, A038040,
    A007429 and relatives; nothing on n with F(n) = n(tau(n)+1) or F(n) = 2n tau(n).
  - OEIS could not be fetched with curl (proxy refuses oeis.org); pages were read with WebFetch.
- **Sources (opened 2026-12-13, via WebFetch):**
  - OEIS A245211 (and /internal): the conjecture; formulas a(n) = A060640(n) - A038040(n),
    a(p) = 1, a(2p) = 2p + 5; b-file n = 1..10000 (J. K. Andersen). No range beyond 10^4, no proof.
  - OEIS A245212 (and /internal): the a(n) = 0 comment (n > 10^7, searcher not named), the sigma
    conjecture, the n = 72 and 144 remarks; b-file n = 1..10000.
  - OEIS A060640 (/internal): multiplicative, Dirichlet g.f. zeta(s) zeta(s-1)^2; no mention of
    these equations.
- **What is known:** Q1 and Q2 checked to n = 10^4 (b-files); Q3 has no solution n <= 10^7 (OEIS
  comment, unsourced search). No proofs or structural results found.
- **Prior art found after the session (2026-12-13, search "A245211 21 only solution sum d*tau(d) proper divisors"):** Z. Liu, Zenodo 10.5281/zenodo.22882458 (Sept 2026, unrefereed): only 21 among squarefree n with omega(n) <= 64 and among n = p^a q. formal-conjectures issue #8382 (Nov 2026, abstract read only): only 21 among n with a prime factor <= 199. These subsume our Lemmas 1-2.
- **Verdict:** open. Any checked range past 10^4 (Q1, Q2) or 10^7 (Q3) is new; a lemma excluding
  structured families of Q1 solutions would be new as far as these searches show.

### Recheck by account D, 2026-12-23

Searched 2026-12-22 (helper) and 2026-12-23 (reviewer): GitHub code search "A245211", "A245212"; web
search "A245212" "a(n) = 0"; OEIS A245211 and A245212 (text format, last edited Nov 10 2024; ranges
10^4 in the b-files and the 10^7 comment). Not searched: MathSciNet, zbMATH, Google Scholar.

Sources opened by the reviewer on 2026-12-23 (GitHub API and Zenodo API):
- umaia1234/agentic-conjectures, `problems/oeis-a245211/README.md`, first commit 2026-08-11: exact
  check of a(n) = n for all n <= 10^9; any counterexample is coprime to 2310.
- M. A. Sugui, "Formal Verification of Parity Obstructions and Fixed-Point Exclusions for
  Proper-Divisor Moments (OEIS A245211) in Lean 4", Zenodo, v1.1.0, 2026-11-22,
  doi:10.5281/zenodo.24437886 (metadata; the PDF and the Lean text were read by the helper; not built).
- google-deepmind/formal-conjectures issue #8382, 2026-11-27.
- blakestone-x/math, `A245211/README.md` (first commit 2026-11-27) and `A245212/README.md`.
Opened by the helper only: Z. Liu, Zenodo doi:10.5281/zenodo.22882458 (2026-09-21).

What is known now: for A245211 the range 10^9 was public before this record, and the lemmas here
are contained in the unrefereed results above. For A245212 nothing beyond 10^7 (= 0) and odd part
<= 10^8 (= sigma) was found. Verdict: open; this record adds a re-checkable range to 10^10 and,
for A245211, nothing new.

## Target screen

- **Why this target:** obscure OEIS conjectures about a multiplicative function. Q1 has a
  perfect-number shape ("sum of proper divisors weighted by tau equals n") where the weights
  force strong size constraints, so a real lemma may be within reach.
- **Best known and the gap:** b-files to 10^4; Q3 to 10^7. Gap: everything beyond, and any proof.
- **What would count:** full: a proof of Q1 (unlikely; it looks as hard as odd-perfect-type
  questions). Partial: (a) Q1-Q3 exhaustively to 10^9 or more; (b) for Q1, "every solution
  other than 21 is odd, prime to 3, and has tau(n) > X", which gives an explicit lower bound on
  any other solution, possibly past the sieve range.
- **First attack:** write F(p^e) = (e+1) p^e h(p,e) with h(p,e) = sum_{i=0}^{e} (1 - i/(e+1)) p^{-i}.
  Q1 becomes prod h(p,e) = 1 + 1/tau(n). Since 1 + e/((e+1)p) <= h(p,e) < 1 + e/((e+1)(p-1)),
  every prime power p^e || n satisfies p > e*tau(n)/(e+1): primes are large compared with tau(n),
  so for each value of tau(n) an exact tree search enumerates all candidates.

## Plan

C segmented sieve for F, tau, sigma (driven by search.py) for Q1-Q3 to N. For Q1, an exact
rational tree search over exponent patterns with tau(n) <= X (search.py) and an independent
integer-only re-implementation in verify.py. verify.py also redoes a smaller sieve range directly
from the definitions. Lemma proofs in RESULT.md.
