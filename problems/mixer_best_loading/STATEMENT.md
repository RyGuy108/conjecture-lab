# The best way to load a one-dimensional mixer

- **Field:** operations research (Markov chains)
- **Source:** K. Uchimura, T. Yoshizawa, K. Shimura, "An optimization problem in a finite Markov chain applied to solid particle mixing", J. Oper. Res. Soc. Japan 26 (1983) 85-104, doi:10.15807/jorsj.26.85, free copy at https://www.jstage.jst.go.jp/article/jorsj/26/2/26_KJ00001202386/_pdf, section 5 (b), p. 100:
  "In case n ≠ 2^m the similar theorem as in case n = 2^m has not yet been obtained. But we can find the eigenvectors. The number of vectors in C is finite for any fixed n, so that the optimal feeding vectors can be determined if all vectors are surveyed."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the 35 repositories of prior-repos.toml (2027-01-01).

## Statement

A mixer has n cells in a row. In each step a particle moves to the left and to the right neighbour cell with probability q each and stays with probability 1 - 2q, 0 < q <= 1/2. A move over an end of the row leaves it in its cell. (The source writes p for 1 - 2q and assumes 1/2 <= p < 1, that is 0 < q <= 1/4. Its physical model has q = 1/4.) P is the matrix of transition probabilities. Its eigenvalues are 1 - 2q + 2q cos(kπ/n), and u_k(i) = cos((2i+1)kπ/(2n)), 0 <= i < n, are eigenvectors, k = 0, ..., n-1.

A half load, in the source a feeding vector of the class C, is a vector x of zeros and ones with n/2 ones, so n is even. After N steps the concentrations are x P^N. They tend to (1/2, ..., 1/2). The source asks for the half loads that get there fastest and makes this precise as follows. Let k(x) be the least k >= 1 with <x, u_k> ≠ 0, and normalize the u_k. Then x is at least as good as x' if k(x) > k(x'), or if k(x) = k(x') = k and |<x, u_k>| <= |<x', u_k>|. The best half loads in this order are called optimal.

The theorem of the source (section 4): for n = 2^m, m >= 2, the optimal half loads are 0110 0110 ... 0110 and 1001 1001 ... 1001.

**Target.**

1. The similar theorem for every even n: which half loads are optimal.
2. More precisely: after how many steps N these loads are the best ones, when loads are compared by the distance |x P^N - (1/2, ..., 1/2)|.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in 27 repositories, fetched the same day (one of them could not be updated and was searched in an older copy): the source, "particle mixing", "Uchimura", "feeding vector": no file on this question ("Uchimura" is there the name of an identity for divisors).
  - GitHub code search: `"solid particle mixing" Markov`: nothing. GitHub repository search: `particle mixing Markov chain initial`, `Uchimura Markov mixing`, `fastest mixing initial distribution path`: nothing.
  - OpenAlex: no work is listed as citing the source; two works are listed as citing the paper of Akao, Shindo and Angel, the source and a survey (below).
  - alphaXiv (question in words, with the keywords solid particle mixing, Markov chain, initial distribution, tridiagonal): nothing on this question.
  - One web search with the words of the question: the source, the paper of Akao, Shindo and Angel, and works on other questions.
  - Again on 2027-01-01, before this folder was added: `conjecture-lab prior` in 35 repositories (source, "particle mixing", "Uchimura", "feeding vector", "solid mixing"; two of them could only be searched in older copies): matches in 4, all on other subjects. GitHub code search (five queries) and repository search (three): nothing. alphaXiv: nothing on this question. Four web searches: papers of V. Mizonov, H. Berthiaux and others on loading a mixer in layers, by computation with Markov chains. Of these, "Influence of multilayer loading of dissimilar particulate solids into a batch mixer on mixing kinetics and capacity" was looked at through an automatic summary of its page: it compares 1, 2, 4 and 8 double layers in a row of 48 cells and has no general statement on the best load. "Theoretical search for solutions to minimize negative influence of segregation in mixing of particulate solids" (Particuology, 2016) was seen only as an abstract. OpenAlex was out of its daily allowance, so the citing works were not listed again.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources opened** (2026-12-27):
  - The source, read in full in the machine-read text of the free copy.
  - Y. Akao, H. Shindo, H. Angel, "Synthesis of a mixing system and its optimal feeding strata" (in Japanese), J. Soc. Powder Technol. Japan 19 (1982) 639-645, doi:10.4164/sptj.19.639, read in the machine-read text. It compares 15 half loads for n = 16 and q = 1/4 by computation and simulation and finds 1001 1001 1001 1001 the fastest, with 5 steps to its limit of accuracy. It has no proof and treats no other n.
- **Not opened:** M. Satoh, K. Terashita, "Survey of recent advances in research on powder mixing in Japan", KONA 1 (1983) 82-89, doi:10.14356/kona.1983013, which cites that paper (its page was seen on 2027-01-01, but the text could not be fetched); L. T. Fan and others, Computers and Chemical Engineering 2 (1978) 19-32; the conference papers of 1970 and 1977 that the source cites.
- **Same objective:** the order used here (first the least k, then the size of <x, u_k>) is the one of the source, which compares loads for a large number of steps. Its known answer, repeated 0110 or 1001 for n = 2^m >= 4, is the case n = 2^m of Theorem 1 here. The count of steps in target 2 is a further question that the source does not ask.
- **What is known:** the case n = 2^m, with a proof that uses that cyclotomic polynomials of 2-power order have a simple form (source).
- **Verdict:** open in the source; no solution found in the places above. This folder adds a written proof for every even n and for the number of steps.

## Target screen

- **Why this target:** a precise question left open in a paper about a real process, with no work known that cites it.
- **Best known and the gap:** n a power of 2; all other even n are open in the source.
- **What would count:** the optimal half loads for every even n; or, better, the number of steps from which they are best.
- **First attack:** the load 1001 1001 ... lies in one eigenspace for every even n. Show that every other vector of signs has a component on a slower mode, with a lower bound for its size.

## Plan

One step decides the case q >= 1/3 cell by cell. For smaller q, sums over windows of four cells give a lower bound for the slow modes. verify.py checks the order of the source exactly for n up to 16 and computes the first step at which the pattern wins.
