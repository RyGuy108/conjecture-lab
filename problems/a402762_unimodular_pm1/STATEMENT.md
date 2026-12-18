# A402762: ±1 polynomials with |f| >= 1 on the unit circle, new term a(31)

- **Field:** math (combinatorics of Littlewood polynomials)
- **Source:** OEIS A402762 (S. Manyama, Nov 26 2026), keywords "hard,more"; linked to
  Erdős Problem 525
- **Added:** 2026-12-18

## Statement

a(n) is the number of polynomials f(z) = e_0 + e_1 z + ... + e_n z^n with every e_k in
{-1, 1} such that |f(z)| >= 1 for all complex z with |z| = 1 (OEIS A402762, offset 0). The
task is to extend the table beyond a(30). No Lean challenge.

Equivalently, with c_k = sum_i e_i e_(i+k) and x = cos t, G(x) = |f(e^(it))|^2 - 1 =
(c_0 - 1) + 2 sum_(k>=1) c_k T_k(x) must be >= 0 on [-1, 1]. Since f -> -f and
f(z) -> f(-z) preserve the condition and generate a group acting freely, 4 divides a(n) for
n >= 1.

## Literature check

- **Searches (2026-12-18):** OEIS A402762 page (opened: data a(0..30), b-file n = 0..30,
  formula "4 divides a(n) for n > 0", reference to Erdős Problem 525, keywords
  nonn,hard,more, no "Extended by" line, no a(31)); erdosproblems.com/525 (opened: marked
  proved; the asymptotic question, that all but o(2^n) such polynomials have |f(z)| < 1
  somewhere on the circle, follows from Kashin 1987 and Konyagin 1994; no table of exact
  counts and no mention of A402762); web search "Erdos problem 525 polynomials ±1
  coefficients |f(z)| >= 1 unit circle count" (found the Erdős page, a mirror, and papers on
  the maximum and minimum modulus of Littlewood polynomials, e.g. arXiv:2608.00744; none
  lists exact counts); DataCite API queries "A399762 OR A398229 OR A402762" (0 records) and
  "Littlewood polynomials unit circle minimum modulus count" (2 unrelated Zenodo records);
  GitHub code search for "120151336" (only unrelated digit strings) and "A402762" (Manyama's
  repository manman4/OEIS_04, folder 402/402762: 402762_01.c, 402762_01.cpp,
  402762_even_proof.md).
- **Sources:** OEIS A402762, https://oeis.org/A402762 (read 2026-12-18). T. F. Bloom,
  Erdős Problem 525, https://www.erdosproblems.com/525 (read 2026-12-18). Kashin (1987),
  Konyagin (1994), Konyagin–Schlag (1999), Cook–Nguyen (2021) are cited from the Erdős page,
  not opened. S. Manyama, manman4/OEIS_04, 402/402762/402762_01.c and 402762_01.cpp (raw
  files read 2026-12-18 through a summarizing reader, so details are second-hand): programs
  for this count with a floating-point filter and certification backed by stated error bounds
  (MPFR-rounded cosines in the .c file) and an exact PARI/GP or multiprecision Sturm fallback;
  the .c file accepts n <= 40 but neither file lists a value for n >= 28.
- **What is known:** a(0..30) on OEIS (Manyama 2026), computed by the programs above. The Erdős problem is solved
  asymptotically (a(n) = o(2^n)); no exact values beyond a(30) were found.
- **Verdict:** open as a table extension. This problem adds a(31), counted by two programs
  that share their certification code (see RESULT.md for what that means and where floating
  point is used), with an exact recount of a(0..10) in verify.py.

## Target screen

- **Why this target:** an OEIS extension of moderate interest: a new sequence marked "hard"
  and "more", tied to a (solved) Erdős problem. It adds data, not a theorem.
- **Best known and the gap:** a(0..30) known; a(31) onward unknown.
- **What would count:** a(31) (or more) confirmed by two programs that reproduce every
  published term, with every border case decided exactly. A fully exact certification of
  the whole count would be stronger and was not done.
- **First attack:** orbit reduction by 4, Gray-code enumeration with a grid filter, interval
  certification of the survivors, exact Sturm decision of the cases left undecided.

## Plan

Two runs of the decision code with different grids and different orbit representatives (see
search.py). verify.py checks agreement and the OEIS terms and recounts a(0..10) by a third,
exact method (Sturm sequences over Fraction on G, all 2^(n+1) sign vectors).
