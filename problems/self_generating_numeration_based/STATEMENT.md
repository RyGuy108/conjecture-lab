# A self-generating numeration system of Garth, Palmer and Ta is based and greedy

- **Field:** combinatorics on words, numeration systems
- **Source:** D. Garth, J. Palmer, H. Ta, "Self generating sets and numeration systems", INTEGERS 9 Supplement (2009), Article 4 (Proceedings of the Integers Conference 2007), https://math.colgate.edu/~integers/j4proc/j4proc.pdf, Section 5, p. 14 (address found from https://math.colgate.edu/~integers/vol9supp.html; read 2026-12-27 through a fetch tool, three times, which quoted the pieces below; the pieces agree between the readings). Also in Combinatorial Number Theory, de Gruyter 2009, doi 10.1515/9783110208504.41.
  "For example, numerical evidence seems to suggest that if F = {2x, 4x + 1, 16x + 3, 32x + 11} then the resulting numeration system is based. In particular, the base two expansions of the elements of S_F seem to correspond to the set of greedy representations of N with respect to the sequence b0 = 1, b1 = 2, b2 = 4, b3 = 7, b4 = 13, and bn = bn−1 + bn−2 + bn−4 + bn−5."
  The same section ends: "the characterization of all self generating based numeration systems remains an open problem", and "the question of which based numeration systems are greedy and which are lazy also remains open". p. 14 also says: "Theorem 2 does not guarantee that the numeration systems are greedy with respect to their bases."
  (The text was assembled from quoted pieces of at most 125 characters each; "S_F" stands for the subscripted symbol of the PDF.)
- **Added:** 2026-12-27 (draft; not yet a lab folder)
- **Other AI projects on this source:** none found (Literature check).

## Statement

Definitions as in the source (pp. 1-4, read through the fetch tool): for a finite set F of maps of the non-negative integers, S_F is "the smallest set containing 0 that is closed under any function in F". Each element is identified with its base two expansion, most significant digit first. Here 0 is the empty word; the source takes the word 0, and nothing depends on this. (The convention 0 in N is used.) The radix order compares length first, then lexicographically; listing S_F in this order gives an order-preserving bijection N: S_F -> N. For a word w = w_k ... w_0, pi_B(w) = sum_{i=0}^{k} b_i w_i. S_F is *based* if there is a strictly increasing sequence B = (b_i) of natural numbers with b_0 = 1 and N(w) = pi_B(w) for all w in S_F. A based system is *greedy* if, whenever w in S_F - {0} and pi_B(w) = pi_B(v) for a binary word v that starts with 1, w is at least v in the radix order. (The source lets v be any word other than 0. Word for word this never holds, because 0w has the value of w and is longer; what is meant are words without leading zeros.)

**Conjecture (GPT, Section 5).** For F = {2x, 4x + 1, 16x + 3, 32x + 11}, S_F is based with base b_0 = 1, b_1 = 2, b_2 = 4, b_3 = 7, b_4 = 13, b_n = b_{n-1} + b_{n-2} + b_{n-4} + b_{n-5} (n >= 5), and the expansions of its elements are the greedy representations of N in this base.

**What this folder states** (PROOF.md): the conjecture is true; and for the family F_d = {2^j x + c_j : t_j = 1}, where d = t_1 ... t_m runs over the binary words with t_1 = t_m = 1 that satisfy the Parry condition (PROOF.md, Setting), S_{F_d} is based if and only if every minimal forbidden word of the beta-shift of d is a palindrome, and then it is greedy. The conjecture is d = 11011; GPT's Theorem 2 is d = (1 0^{k-2})^n 1, which this also shows to be greedy. This answers the open characterization of the source only inside this family, not for all F.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `uv run conjecture-lab prior --no-fetch --source https://math.colgate.edu/~integers/j4proc/j4proc.pdf --term "self generating" --term "self-generating set" --term "Garth" --term "32x+11" --term "32x + 11" --term "numeration system" --term "beta-shift"` over the 27 repositories of prior-repos.toml: matches only for other numeration systems (Kreczman's thesis, alternate bases, Fibonacci systems), OEIS self-generating sequences A003157, A005243, A286044, and unrelated words containing "Garth". Nothing on this source.
  - Clones (depth 1, 2026-12-27) of aadrianvv/kiwi-math-slopdrop, 73is37backwards/loose-ends, richcfno1/formal-math-studies, Saliodev/solved-conjectures, Gh0stBlock/open-math-agents and Gh0stBlock/kimberling-h357, text search for "self generating", "self-generating", "garth", "numeration system", "Palmer and Ta", "beta-expansion", "parry": only an OEIS list in Gh0stBlock/open-math-agents (self-generating sequences, a Rényi-Parry paper) and unrelated files. The list of all Gh0stBlock repositories could not be read here; Gh0stBlock/CubeJerry could not be cloned.
  - GitHub code search: `"Garth" "Palmer" "self generating"` (0 results); `"32x+11"` (17 files, none on self-generating sets); `"self generating" numeration based greedy` (shell release notes).
  - OpenAlex: the chapter W2486952647 has 1 citing work, D. Garth and J. Palmer, "Self-similar sequences and generalized Wythoff arrays", Fibonacci Quart. 54 (2016), read through the authors' PDF (https://sites.math.rutgers.edu/~jp1535/files/selfsimilarns.pdf): it cites the source only for an example, a lemma and a theorem, and does not treat the conjecture. Full-text search "self-generating set numeration system based greedy Garth": A. Lacroix, PhD thesis, Liège 2013 (https://orbi.uliege.be/bitstream/2268/147877/1/these_Lacroix_Anne.pdf), read through a fetch tool in two parts: does not cite the source and has nothing on based systems or beta-numeration.
  - M. Rigo, "On the recognizability of self-generating sets", J. Integer Seq. 13 (2010) 10.2.2, read through a fetch tool: cites Garth and Gouge, not the source; it is about k-recognizability.
  - Web search: `"16x+3" "32x+11" self generating`, `Garth Palmer Ta conjecture self generating numeration system based greedy proof beta-expansion`, `beta-shift language closed under reversal minimal forbidden words palindromes simple Parry number characterization`: nothing on the conjecture. The last search found work on palindromes in the infinite words of simple Parry numbers (Ambrož, Frougny, Masáková, Pelantová, arXiv:math/0603608), titles only, which is about another object, and E. Charlier, C. Cisternino, M. Stipulanti, arXiv:2202.04938 (abstract read): a correction of Bertrand-Mathis's characterization of Bertrand numeration systems.
  - Not searched or not read: Google Scholar, MathSciNet, zbMATH; OEIS (the site refuses the fetch tool here) for the base 1, 2, 4, 7, 13, 23, 42, 76, ...; the beta-numeration literature beyond the items above (for example Frougny and Sakarovitch's survey chapter, Lothaire), which may state the reversal criterion in other words.
- **Sources:**
  - The source, opened 2026-12-27 (through a fetch tool; p. 14 and pp. 1-4 quoted as above).
  - A. Bertrand-Mathis, "Comment écrire les nombres entiers dans une base qui n'est pas entière", Acta Math. Hungar. 54 (1989) 237-241: not opened; cited as the classical source of Lemma 4 of PROOF.md, which is proved there in full.
- **What is known:** GPT prove that their Theorem 2 family is based (without greediness) and state the conjecture from numerical evidence. No later work on it was found.
- **Verdict:** open in the source; no earlier proof found in the places above. This folder adds a written proof of the conjecture and of a criterion for the family F_d.

## Target screen

- **Why this target:** a precise conjecture from numerical evidence in a 2009 proceedings volume, with a known toolbox (beta-shifts) that the source does not use.
- **Best known and the gap:** GPT Theorem 2 (based, not greedy) for one family; the conjecture is outside it.
- **What would count:** a proof of the conjecture (full); its check for all elements below a bound (partial); a criterion for a wider family (more).
- **First attack:** describe S_F as a regular language and compare it with the greedy language of the linear recurrence.

## Plan

PROOF.md proves the theorem and the corollaries. verify.py rechecks the conjecture on all elements below 2^20 with its own code, greediness by listing all words of at most 16 letters, and that S_F is the set of words avoiding 111 and 11011 up to that bound. check_lemmas.py tests every lemma on all 69 Parry words of length at most 8 and all words of at most 11 letters.
