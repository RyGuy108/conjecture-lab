# Zeros of the inverse period-doubling sequence

- **Field:** combinatorics on words (automatic sequences)
- **Source:** N. Rampersad, M. Stipulanti, "The Formal Inverse of the Period-Doubling Sequence", J. Integer Sequences 21 (2018), arXiv:1807.11899v1, Problem 29, p. 19 (another number in the journal version):
  "Let us define an increasing sequence b = (b_n) satisfying {b_n | n in N} = {m in N | u_m = 0} (sequence A317544 in [15]). We have b = 0, 2, 3, 4, 6, 8, 9, 10, 11, ... Is the sequence b k-regular for some k >= 2?"
- **Added:** 2026-12-27
- **Other AI projects on this source:** **one answered the question first:** A. Kravatskiy, alexlegeartis/MathNotSlop, `results/number-theory/rampersad-stipulanti-ipd-zero-positions-nonregular` (https://github.com/alexlegeartis/MathNotSlop, commit 0756e84), a few hours before this folder (Literature check). lefttosolve2/open-math-agents has Lemma 9 of the paper in Lean and says that the question on the positions of 0 is open; no work on that question. Three public lists of open problems name the paper (oneski/left-to-solve-dossiers, dsj1984/whatssettled-data, AccelerateHumanity/open-math-swarm); they were seen in a
  code search and not read.

## Statement

d_n is the exponent of 2 in n + 1, mod 2, for n >= 0. D = sum d_n X^n over the field with two elements, and U = sum u_n X^n is the series with u_0 = 0 and D(U(X)) = X. b is the increasing sequence of all n >= 0 with u_n = 0.

**Target.** Is there a k >= 2 for which b is k-regular, that is, for which the subsequences (b_{k^e n + j})_n with 0 <= j < k^e all lie in one finitely generated group of integer sequences?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml, fetched on 2026-12-27: the source, A317544, "inverse of the period-doubling": the repository above.
  - OpenAlex: the 4 papers listed as citing the source, by title and abstract: none is on this question. alphaXiv, two web search engines: nothing. GitHub code search for the number of the source: the repositories above and one that uses the paper for another purpose.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
  - 2027-01-01, six more repositories of other AI projects (now in prior-repos.toml): **an earlier answer was found.** A. Kravatskiy, "Nonregular zero positions of the inverse period-doubling sequence (2018)", alexlegeartis/MathNotSlop, `results/number-theory/rampersad-stipulanti-ipd-zero-positions-nonregular`, commit 0756e84 of 26 December 2026, 23:37 UTC. This folder was first committed on 27 December 2026, 04:39 UTC, five hours later. The README and the proof were read there; the proof was compared, not checked line by line.
    It proves the same theorem, no k >= 2. In the journal version of the source (J. Integer Sequences 21 (2018)) the question is Problem 27, as that note says. Like ours it passes to the gaps and to the positions a_j - j - 1. Then it uses the theorem of Cobham and Durand to reduce to powers of 2, and the largest words of a regular language; ours uses the leading digits 1010 and the least elements above 2^m.
- **Sources:**
  - The source, opened 2026-12-26, read.
  - J.-P. Allouche, J. Shallit, "The ring of k-regular sequences", Theoret. Comput. Sci. 98 (1992) 163-197: a k-regular sequence with finitely many values is k-automatic. Used as a standard fact, not opened.
- **What is known:** the source shows that u is 2-automatic, describes the positions of 1 by their binary words, and proves that the sequence of these positions is not k-regular for any k.
- **Verdict:** answered first by Kravatskiy (26 December 2026): no. The proof here was written without knowledge of that note and is a second one, by another route in its last two steps. Apart from that only the list of first gaps (verify.py) is not in his note.

## Target screen

- **Why this target:** the other half of a question that the source answers for the ones.
- **Best known and the gap:** nothing on the zeros. The method for the ones does not carry over directly, because the gaps between zeros are bounded.
- **What would count:** a yes with a k, or a proof that no k works.
- **First attack:** the zeros have gaps 1 and 2, so b k-regular would make the sequence of gaps k-automatic.

## Plan

Locate the gaps of 2 through the positions of the ones. The shift between the two is a counting function that grows like a power of the golden ratio, which no finite automaton can follow. verify.py lists where the first such gap after 2^m comes.
