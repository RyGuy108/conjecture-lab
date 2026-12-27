# The inverse of the generalized Thue-Morse sequence for primes above 3

- **Field:** combinatorics on words (automatic sequences)
- **Source:** L. Merta, "Formal inverses of the generalized Thue-Morse sequences and variations of the Rudin-Shapiro sequence", Discrete Math. Theor. Comput. Sci. 22:1 (2020) #15, doi:10.23638/dmtcs-22-1-15, arXiv:1810.03533v3, Conjectures 2.15, 2.16 and 2.17, pp. 12-13.
- **Added:** 2026-12-27
- **Other AI projects on this source:** kolinhuang0427/open-math-results only names the author in a list of unrelated papers. The public list MathDB has pages for Conjectures 2.15 and 2.16 (numbers 340683 and 340684, August 2026). They could not be read, so it is not known whether they hold a solution.

## Statement

For a prime p let t(m) be the sum of the base-p digits of m, mod p, and F = sum t(m) X^m over the field F_p. C = sum c_m X^m is the inverse of F under composition: F(C(X)) = X, c_0 = 0. The automaton of (c_m) has as states the sequences (c_{p^k m + j})_m, 0 <= j < p^k; the letter r leads from (u_m) to (u_{pm+r}).

**Target,** in the words of the source with its notation simplified:

- *2.15:* c_{pm+i} = 0 for all primes p > 3, all m and all i in {(p+1)/2, (p+3)/2, ..., (p+(p-4))/2}. (The last number is p - 2.)
- *2.16:* for every prime p, 0 has frequency 1 in (c_m), and there are arbitrarily long runs of zeros. The number of consecutive 1's, 2's, ..., (p-1)'s is bounded, and for p > 3 by (p+3)/2.
- *2.17:* for every prime p the automaton is synchronizing. It consists of the start, two disjoint p-cycles {(c_{p^k m})} and {(c_{p^k m + p^k - 1})} with 1 <= k <= p, a subset Q' in which every state leads to every other, and a terminal state.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml, fetched on 2026-12-27: the source, "Merta": the mention above only.
  - OpenAlex: no paper is listed as citing the source; title and abstract search for inverses of automatic sequences: four papers, all earlier or on other sequences. alphaXiv, two web search engines: nothing on p > 5. GitHub code search for the number of the source: files of solresol/function-field-littlewood, which by their names use its Rudin-Shapiro part; not read.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The source, opened 2026-12-26, read.
  - M. Gawron, M. Ulas, "On formal inverse of the Prouhet-Thue-Morse sequence", Discrete Math. 339 (2016) 1459-1470: the case p = 2, quoted from the source.
  - Not read: the two MathDB pages (the site turns programs away); a 2026 chapter "Thue-Morse Series and k-ary Partitions", which by its abstract is about the multiplicative inverse.
- **What is known:** the conjectures for p = 2, 3 and 5 (source). For p = 7 the source had no automaton.
- **Verdict:** open in the source for p >= 7; no solution found in the places above. This folder adds a written proof for all p >= 5.

## Target screen

- **Why this target:** three connected conjectures with a clear structure and hardly any follow-up.
- **Best known and the gap:** p <= 5 by computed automata; nothing for general p.
- **What would count:** any of the three for all p; or the automaton for p = 7.
- **First attack:** the inverse satisfies an equation of degree p + 1 whose discriminant part is a square root; so residues mod p can be read off.

## Plan

Write the states as polynomials of degree below p in the series S = X(1 - C). Then the letters are explicit linear maps, and the three conjectures become statements on them. verify.py builds the automata for p = 3, 5 and 7 and compares them with the definition.
