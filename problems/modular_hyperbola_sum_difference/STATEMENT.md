# Sums against differences on the modular hyperbola xy = 1 mod n: densities and normal order of c(n)

- **Field:** number theory (modular hyperbolas, additive functions)
- **Source:** D. Eichhorn, M. R. Khan, A. H. Stein, C. L. Yankov, "Sums and differences of the coordinates of points on modular hyperbolas", INTEGERS 9 Supplement (2009), Article 3 (Proceedings of the Integers Conference 2007), https://math.colgate.edu/~integers/j3proc/j3proc.pdf, Section 4.1, p. 20 ("Unanswered Questions and Ongoing Work"):
  "We have not resolved the following 3 questions."
  "Does the density of A = {n ∈ Z+ : c(n) = 1} equal 0?" "This would follow if we could prove that for any n ∈ A, the odd prime factors of n are all congruent to 1 mod 4."
  "What is the density of {n ∈ Z+ : c(n) < 1}? Is it non-zero?"
  "What is the normal order of c(n)?"
  Also M. R. Khan, "Modular hyperbolas and the coefficients of (x^(-1)+6+x)^k", INTEGERS 11A (2011), Article 13, https://math.colgate.edu/~integers/a11int2009/a11int2009.pdf, p. 2: "it is an open question whether or not the set {n : D(Z∗n) ≤ 0} has positive density."
  (Quotes read through WebFetch on 2026-12-27, the EKSY ones twice with the same result; the text extraction drops subscripts and bars.)
- **Added:** 2026-12-27
- **Other AI projects on this source:** none found (Literature check).

## Statement

For n >= 2, H_n = {(x, y) : x y = 1 mod n, 1 <= x, y <= n - 1}; S(n) = {(x + y) mod n : (x, y) in H_n} and D(n) = {(x - y) mod n : (x, y) in H_n} are EKSY's S-bar(n) and D-bar(n); c(n) = #S(n)/#D(n), and c(1) = 1. Khan's D(Z_n^*) is #S(n) - #D(n). Densities are natural densities. A normal order of c is a positive function F with (1 - epsilon) F(n) <= c(n) <= (1 + epsilon) F(n) for every epsilon > 0 and all n outside a set of density 0.

**Targets.** (Q1) Does {n : c(n) = 1} have density 0? (Q2) What is the density of {n : c(n) < 1}, and is it non-zero? (Q3) What is the normal order of c(n)? (Khan) Does {n : D(Z_n^*) <= 0} have positive density?

**Claimed here (written proof, PROOF.md):** ln c(n) has a continuous limiting distribution G; so (Q1) yes; (Q2) the density exists, equals G(0) (about 0.138 numerically, value not determined), and is positive, with lower density more than 0.012 by an explicit construction; (Khan) yes, density G(0); (Q3) c has no non-decreasing normal order. Checked by program: #S(n), #D(n) for n <= 3000 and the facts used (verify.py), the explicit arithmetic of the construction (check_lemmas.py).

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior --no-fetch` in the 27 repositories of prior-repos.toml, with the sources https://math.colgate.edu/~integers/j3proc/j3proc.pdf, arXiv:1212.2930, arXiv:1103.2879 and the words "modular hyperbola", "modular hyperbolas", "Eichhorn", "x+x^{-1}", "Erdos-Wintner", "Erdős–Wintner": no work on c(n). Matches were unrelated (modular hyperbolas in Jacobsthal and Kloosterman settings, Eichhorn's partition papers, Erdős–Wintner models of other functions, x + x^(-1) in polynomial identities).
  - Repositories outside prior-repos.toml, cloned and searched as text for "modular hyperbola", "Eichhorn", "Yankov", "coordinates of points on modular": 73is37backwards/loose-ends, richcfno1/formal-math-studies, Saliodev/solved-conjectures: nothing. The eight repositories of GitHub user Gh0stBlock (GitHub repository search `user:Gh0stBlock`): none on this subject. aadrianvv/kiwi-math-slopdrop is in prior-repos.toml.
  - GitHub code search: `"modular hyperbola" density` (174 results, the first pages unrelated), `"modular hyperbolas" "normal order"` (0), `"Eichhorn" "Yankov"` (unrelated name lists), `"coordinates of points on modular hyperbolas"` (only an author index), `"x + x^{-1}" "x - x^{-1}" density` (4, unrelated).
  - OpenAlex: works citing EKSY (W2499227780; 3): I. E. Shparlinski, "Modular hyperbolas", Japan. J. Math. 7 (2012); A. Bower, R. Evans, V. Luo, S. J. Miller, arXiv:1212.2930 (INTEGERS 13 (2013) A31); S. Hanrahan, M. R. Khan, Involve 3 (2010). Works citing arXiv:1212.2930 (6): sumset and diffset papers of S. J. Miller and coauthors, and three 2026 papers on other questions. A semantic search on limit laws for these ratios found nothing more.
  - Web search: the EKSY title with its authors; "modular hyperbolas" with Eichhorn, Khan, Stein, Yankov and j3proc; Khan's title: only the sources, BELM and Shparlinski's survey.
  - Repeated 2026-12-31, before adding this folder: `conjecture-lab prior` with both sources over the 29 repositories of prior-repos.toml (no match); the 148 repositories of GitHub user dylanireland (names and descriptions, and code search `user:dylanireland` for "modular hyperbola", "modular hyperbolas", "Eichhorn", "Yankov": nothing); GitHub code search `"modular hyperbolas" density` (132), `"modular hyperbola" "sum set"` (4), `"coordinate sum" "modular hyperbola"` (39): the works on other questions that cite Bower, Evans, Luo and Miller (DomTheDeveloper/math, a paper on factor sums; gabrielguimaraessani/hyperbola-integer-coverings, tangents to the real hyperbola), author indexes and name lists; OpenAlex, works citing EKSY (still 3, as above) and five wordings since 2024 (one 2026 paper on no-three-in-line subsets of a modular hyperbola, another question).
  - The review MR2521951 of EKSY, as a screening report of 2026-12-28 quotes it: the counts are multiplicative, and c has opposite log-log orders on products of the first k primes congruent to 3 mod 4 and on their fixed higher powers (credited under What is known; the review itself not opened here).
  - Not searched: Google Scholar, MathSciNet, zbMATH; Zenodo could not be reached from this machine.
  - A separate check through a browser, 2027-01-01: the three questions in EKSY (p. 20), the same uncertainty in Khan (p. 2), and Theorems 3.11 and 3.12 of arXiv:1212.2930 (pp. 7-8) were read. Searches in INTEGERS and on arXiv: no limit law and no positive density of c(n) < 1 found. It notes that Theorem 3.12 is on c_2(a; n) > L within E_a and cannot simply be used with a = 1 and the sign reversed. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources:**
  - EKSY, opened 2026-12-27 (Section 4.1, the definitions on pp. 1, 5 and 14, Propositions 1 and 2, Theorems 13 and 22, through WebFetch).
  - Khan, INTEGERS 11A (2011), Article 13, opened 2026-12-27 (p. 2, through WebFetch).
  - A. Bower, R. Evans, V. Luo, S. J. Miller, "Coordinate sum and difference sets of d-dimensional modular hyperbolas", arXiv:1212.2930, opened 2026-12-27 through WebFetch: lower densities within the set E_a (Theorem 3.12), extremal bounds 1/log log n << c_2(a; n) << log log n (Theorem 3.11), c_2(a; p^k) = 1 for p = 1 mod 4 (Corollary 3.7); no density of {c = 1} or {c < 1}, no limit law, no normal order.
  - I. E. Shparlinski, "Modular hyperbolas", arXiv:1103.2879, pp. 29-30 read in an earlier session of this round: reports the EKSY results and asks Question 24 on the unreduced sets; nothing on these densities.
  - P. Erdős, A. Wintner, Amer. J. Math. 61 (1939) 713-721; P. Lévy, Studia Math. 3 (1931) 119-155; P. Erdős, J. London Math. Soc. 13 (1938) 119-127: cited for standard theorems, not opened.
- **What is known:** EKSY prove the multiplicativity of #S and #D, the values at prime powers, that {c(n) > 1} has lower density at least (63/64) prod over p = 3 mod 4 of (1 - 1/p^2) = 0.84..., that {c(n) >= L} has positive lower density for every L > 0, and, as the review MR2521951 reports, that c has opposite log-log orders on two subsequences: products of the first k primes congruent to 3 mod 4, and their fixed higher powers (review seen in a screening report of 2026-12-28; this part of EKSY was not compared line by line). Bower, Evans, Luo and Miller extend the lower densities to c_2(a; n) on E_a (densities relative to E_a and to their parameters, not densities on all integers) and bound c_2 between 1/log log n and log log n. No source found answers the three questions or Khan's.
- **Verdict:** open in the places searched. This folder adds a written proof of answers to all three questions (the third in the form "no non-decreasing normal order") and to Khan's, reviewed for correctness by account D on another model (RESULT.md, Review).

## Target screen

- **Why this target:** three precise questions, open since 2009, with a clean structure (c is multiplicative).
- **Best known and the gap:** lower density 0.84 of {c > 1} (EKSY); nothing on {c = 1}, {c < 1} or normal order.
- **What would count:** any one of the answers; the value of the density of {c < 1} would be more.
- **First attack:** g = ln c is additive with g(p) of size 2/p on primes p = 3 mod 4 and 0 elsewhere; apply the Erdős–Wintner theorem and the continuity criterion.

## Plan

verify.py recomputes #S(n) and #D(n) from the definition for n <= 3000 and checks the facts F1 to F5 and the counts of n with c(n) < 1, = 1, > 1. search.py builds the table from prime powers by multiplicativity. check_lemmas.py checks the facts again with its own code and the constants of the construction as exact rationals. The limit theorems are cited.
