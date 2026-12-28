# Odd dominating sets of complements of cycle powers

- **Field:** graph theory (parity domination, Lights Out)
- **Source:** three papers.
  - Y. Caro, W. F. Klostermeyer, J. L. Goldwasser, "Odd and residue domination numbers of a graph", Discuss. Math. Graph Theory 21 (2001) 119-136, doi:10.7151/dmgt.1137. P. 125: "Conjecture 1. Let G = [the complement of] C_n^k where n is odd. Then γ1(G) ≥ max{⌊n/(k+1)⌋, n/gcd(n, k(k+1))}." P. 134: "Problem 1. Characterize the odd domination number for complements of powers of cycles. In particular, we leave open the case when gcd(n, k(k + 1)) < k." P. 135: "Problem 7. Find an infinite family of even-order graphs such that each graph in the class has γ1(G) + γ1([complement of] G) = 2n − 4 (or 2n − 3). Likewise for graphs with n ≡ 3 (mod 6) vertices."
  - Y. Caro, W. F. Klostermeyer, "The odd domination number of a graph", J. Combin. Math. Combin. Comput. 44 (2003) 65-83, https://combinatorialpress.com/article/jcmcc/Volume%20044/vol-044-paper%206.pdf, p. 82: Problem 1 (the value for all k > 2), Problem 2 ("In particular, is it true that p(D) ≤ 2k(k + 1)?") and Problem 4 (as Problem 7 above).
  - Y. Caro, W. F. Klostermeyer, R. Yuster, "Connected odd dominating sets in graphs", Discuss. Math. Graph Theory 25 (2005) 225-239, doi:10.7151/dmgt.1276, section 4: "For which n and k, such that n ≥ 2k + 3, does [the complement of] C_n^k have a CODS?", whether it always has one for k = 3 and k = 4, and whether it always has one for n ≡ 4 mod 8.
- **Added:** 2026-12-27
- **Other AI projects on this source:** one, and it was first on one part: D. Ireland, "Connected odd dominating sets in complements of powers of cycles" (https://github.com/dylanireland/connected-odd-domination-cycles, commit d9bc614 of 24 December 2026, not refereed) answers the three problems of the paper of 2005. It was not among the repositories of prior-repos.toml, which had no match on 2026-12-27; found 2026-12-28 and added there.

## Statement

A set D of vertices of a graph G is odd dominating if for every vertex v the number of elements of D among v and its neighbours is odd. The odd domination number γ1(G) is the least size of such a set. A CODS is an odd dominating set that induces a connected graph. C_n^k is the graph on the residues mod n in which two are joined if their distance round the cycle is 1, ..., k. p(D) is the period of an odd dominating set of the complement of C_n^k, seen as a sequence that satisfies q(j) + q(j+k) + q(j+k+1) = q(j+2k+1) mod 2.

**Target.** The conjecture and the problems quoted above.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - The AI repositories of prior-repos.toml: the DOIs, "odd dominating", "odd domination number", "Klostermeyer": nothing.
  - OpenAlex: the 9 works that cite the paper of 2001 and the 6 that cite that of 2005, and the 29 works on odd or parity domination, by title: none is on complements of cycle powers or on the sum for a graph and its complement.
  - alphaXiv, GitHub code search, two web search engines: nothing. These searches missed Ireland's repository, which was three days old.
  - 2026-12-28: the 107 repositories that D. Ireland has made since 15 December 2026, searched as text for the DOIs above and by topic: only the one named above is on these questions.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The three papers above, opened 2026-12-27; the one of 2003 is a scan, of which p. 65-72, 76-78, 81 and 82 were read.
  - D. Ireland, "Connected odd dominating sets in complements of powers of cycles" (https://github.com/dylanireland/connected-odd-domination-cycles, commit d9bc614 of 24 December 2026, not refereed): README.md and paper.tex, read 2026-12-28.
  - Not read: M. Frangež, "Odd dominating sets in graphs", thesis, University of Primorska 2015, which cites the paper of 2001; J. Goldwasser, W. Klostermeyer, Ars Combin. 83 (2007).
- **What is known:**
  - Least size, for the complement of C_n^k: n if and only if gcd(n, k(k + 1)) = 1 (2001, Theorem 1); n/(k + 1) if k + 1 divides n and n is odd (2001, Proposition 9); n/k if gcd(n, k(k + 1)) = k and n is odd (2001, Proposition 10); all n for k = 3 (2001, Fact 11); n/2 for n a power of 2 (2001, Theorem 12); all n for k = 1 and 2, and the lower bound floor(n/(k + 1)) (2003, Theorems 3 to 5 and Fact 6).
  - Connected sets, for n >= 2k + 3: they exist for odd n, for n = 2 mod 4, for k = 1 and 2, for k and k + 1 if k is odd and 2(k + 1) divides n, for 4k and n = 12k, and in a further family with n > 8k (2005, Theorems 6 and 7); (n, k) = (16, 5), (16, 6) and (24, 10) have none (2005, by computer).
  - **Connected sets, all n and k: Ireland, 24 December 2026.** There is one except for n = 2k + 4 with k = 2 mod 4, k >= 6, and for n = 2k + 6 with k = 1 mod 4, k >= 5, k not 9. This is Theorem C of this folder: n = 2k + 4 and k = 2 mod 4 mean that 8 divides n and k = n/2 - 2, and n = 2k + 6 and k = 1 mod 4 mean that 8 divides n and k = n/2 - 3; k >= 6 and k >= 5 mean n >= 16, and k = 9 is (24, 9). Ireland also counts all odd dominating sets. The least size is left open there, and sums and periods are not treated.
  - For a graph with its complement: at most 2n for odd n, reached for n = 1, 5 mod 6, and at most 2n - 3 for even n >= 6 (2003, Theorem 11, printed there for all even n), with one example of order 10 and sum 2n - 4.
- **Verdict:** the three questions on connected sets were answered first by Ireland. The proof here was written on 27 December 2026 without knowledge of that work, and comes after it. For the other questions no earlier solution was found in the places above, but a thesis on the subject was not read. This folder adds written proofs for all the questions quoted.

## Target screen

- **Why this target:** seven questions from one small topic that one algebraic idea might settle together.
- **Best known and the gap:** see above; when the folder was begun, no answer for general k with common factors was known to us.
- **What would count:** the value for all n and k; an infinite family for the sum; the pairs (n, k) without a CODS.
- **First attack:** compute all odd dominating sets for small n, and read them as polynomials over F_2.

## Plan

Factor the neighbourhood polynomial of the cycle power, describe the kernel, and read off sizes, periods and connectedness. For the sum, build graphs for which only one odd dominating set exists. verify.py lists all sets of vertices for orders up to 16.
