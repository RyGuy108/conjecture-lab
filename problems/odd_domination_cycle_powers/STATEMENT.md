# Odd dominating sets of complements of cycle powers

- **Field:** graph theory (parity domination, Lights Out)
- **Source:** three papers.
  - Y. Caro, W. F. Klostermeyer, J. L. Goldwasser, "Odd and residue domination numbers of a graph", Discuss. Math. Graph Theory 21 (2001) 119-136, doi:10.7151/dmgt.1137. P. 125: "Conjecture 1. Let G = [the complement of] C_n^k where n is odd. Then γ1(G) ≥ max{⌊n/(k+1)⌋, n/gcd(n, k(k+1))}." P. 134: "Problem 1. Characterize the odd domination number for complements of powers of cycles. In particular, we leave open the case when gcd(n, k(k + 1)) < k." P. 135: "Problem 7. Find an infinite family of even-order graphs such that each graph in the class has γ1(G) + γ1([complement of] G) = 2n − 4 (or 2n − 3). Likewise for graphs with n ≡ 3 (mod 6) vertices."
  - Y. Caro, W. F. Klostermeyer, "The odd domination number of a graph", J. Combin. Math. Combin. Comput. 44 (2003) 65-83, https://combinatorialpress.com/article/jcmcc/Volume%20044/vol-044-paper%206.pdf, p. 82: Problem 1 (the value for all k > 2), Problem 2 ("In particular, is it true that p(D) ≤ 2k(k + 1)?") and Problem 4 (as Problem 7 above).
  - Y. Caro, W. F. Klostermeyer, R. Yuster, "Connected odd dominating sets in graphs", Discuss. Math. Graph Theory 25 (2005) 225-239, doi:10.7151/dmgt.1276, section 4: "For which n and k, such that n ≥ 2k + 3, does [the complement of] C_n^k have a CODS?", whether it always has one for k = 3 and k = 4, and whether it always has one for n ≡ 4 mod 8.
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-27).

## Statement

A set D of vertices of a graph G is odd dominating if for every vertex v the number of elements of D among v and its neighbours is odd. The odd domination number γ1(G) is the least size of such a set. A CODS is an odd dominating set that induces a connected graph. C_n^k is the graph on the residues mod n in which two are joined if their distance round the cycle is 1, ..., k. p(D) is the period of an odd dominating set of the complement of C_n^k, seen as a sequence that satisfies q(j) + q(j+k) + q(j+k+1) = q(j+2k+1) mod 2.

**Target.** The conjecture and the problems quoted above.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - The AI repositories of prior-repos.toml: the DOIs, "odd dominating", "odd domination number", "Klostermeyer": nothing.
  - OpenAlex: the 9 works that cite the paper of 2001 and the 6 that cite that of 2005, and the 29 works on odd or parity domination, by title: none is on complements of cycle powers or on the sum for a graph and its complement.
  - alphaXiv, GitHub code search, two web search engines: nothing.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The three papers above, opened 2026-12-27; the one of 2003 is a scan, of which p. 65-72, 76-78, 81 and 82 were read.
  - Not read: M. Frangež, "Odd dominating sets in graphs", thesis, University of Primorska 2015, which cites the paper of 2001; J. Goldwasser, W. Klostermeyer, Ars Combin. 83 (2007).
- **What is known:** for the complement of C_n^k: the value for k = 1 and 2, the value n if gcd(n, k(k + 1)) = 1, and the lower bound floor(n/(k + 1)) (2003, Theorems 3 to 5 and Fact 6). For a graph with its complement: at most 2n for odd n, reached for n = 1, 5 mod 6, and at most 2n - 3 for even n (2003, Theorem 11), with one example of order 10 and sum 2n - 4. The paper of 2005 reports that (n, k) = (16, 5), (16, 6) and (24, 10) have no CODS.
- **Verdict:** open in the sources; no solution found in the places above, but a thesis on the subject was not read. This folder adds written proofs for all the questions quoted.

## Target screen

- **Why this target:** seven questions from one small topic that one algebraic idea might settle together.
- **Best known and the gap:** see above; nothing for general k with common factors.
- **What would count:** the value for all n and k; an infinite family for the sum; the pairs (n, k) without a CODS.
- **First attack:** compute all odd dominating sets for small n, and read them as polynomials over F_2.

## Plan

Factor the neighbourhood polynomial of the cycle power, describe the kernel, and read off sizes, periods and connectedness. For the sum, build graphs for which only one odd dominating set exists. verify.py lists all sets of vertices for orders up to 16.
