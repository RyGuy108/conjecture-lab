# Several gamblers: least variance of the time to ruin

- **Field:** probability (stochastic control, gambler's ruin)
- **Source:** I. Grigorescu, Y.-C. Yao, "Maximizing the variance of the time to ruin in a multiplayer game with selection", Adv. Appl. Probab. 48 (2016) 610-630, doi:10.1017/apr.2016.17, problem (7), p. 612, and p. 614:
  "However, for the minimization problem (7), we have yet to find a strategy that attains the minimum variance of the duration of the game."
  The abstract calls it "the (open) problem of minimizing the variance of the time to ruin".
- **Added:** 2026-12-27

## Statement

K >= 2 players hold fortunes that are integers >= 0, with N units in all. In each round a strategy chooses two players with positive fortunes, using the past and extra randomness if it likes, but not the coming flips. A fair coin is flipped, and the loser gives one unit to the winner. T is the number of rounds until one player has all N units. The mean of T is the same for all strategies.

**Target.** Find a strategy with the least variance of T among all strategies, for every start.

**Answer given here.** Always let two players play whose fortunes have the least difference among all pairs of players with positive fortunes (any such pair). PROOF.md also gives the least variance as a sum of maxima over partitions. PROOF_CONVEX.md shows more: this rule makes T smallest in the convex order, and its law is that of a sum of independent hitting times.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - Citing works: OpenAlex (1), zbMATH (1) and Semantic Scholar (2, the same work as an article and as a preprint): Kehagias et al., below.
  - OpenAlex by meaning, "minimizing the variance of the duration of a multiplayer gambler's ruin game by choosing which two players play" (first 20 read as titles), and by words, "gambler's ruin" or "time to ruin" with "variance" and "players" or "selection" since 2014 (all 6) and the newest 40 of 71 on gambler's ruin since 2025 (titles): nothing on a choice of pairs that minimizes the variance.
  - zbMATH, "time to ruin" multiplayer variance: only the source.
  - alphaXiv (arXiv) on strategies, variance and duration for several players, best matches and newest first: nothing. Web search with the title of the source and with the question in words: nothing. DataCite, "gambler's ruin" and "variance" (11 titles): nothing.
  - GitHub: code, repositories, issues and pull requests, for the DOI, the authors, and words of the question: no work on it. `conjecture-lab prior` in the 27 repositories of prior-repos.toml, fetched on 2026-12-27 (one, lefttosolve2/open-math-agents, could not be updated; its earlier copy was searched): no match for the DOI or "time to ruin"; "Grigorescu" gives only other papers.
  - The list of papers on I. Grigorescu's home page: no later paper on the question. Y.-C. Yao's page could not be reached.
  - Not searched then: Google Scholar, MathSciNet (citing works: see below). The listings of arXiv math.PR for the last twelve months were not read one by one.
- **Searches for the second proof** (convex order and law of T under the closest pair, 2026-12-28):
  - Citing works in OpenAlex: of the source (1), of Ross 2009 (7), of Bruss, Louchard and Turner 2003 (20), of Amano et al. 2001 (4), of Stirzaker 1994 (none).
  - OpenAlex by words (19 wordings: three-player ruin, tower problem, pairing, controller, convex order, compulsive gambler, exit time from a simplex under control), alphaXiv, web, Zenodo, Mathematics Stack Exchange, MathOverflow, GitHub code, `conjecture-lab prior`: nothing on the convex order or on a product of hyperbolic cosines.
  - The weakest part is the same question for Brownian motion in a simplex, where the wording can differ a lot.
  - Google Scholar (2 works that cite the source) and MathSciNet (1, MR5093021), 2026-12-28: all on the game with three players, nothing on the least variance or the convex order.
  - Not read: K. Amano et al. 2001 (by its indexed description it has a pot for the players who are left, and nobody who chooses a pair), D. Stirzaker 1994 (Math. Scientist 19), S. M. Ross 2011, and most of Bruss, Louchard and Turner 2003. Not searched: Google Scholar and MathSciNet by words.
- **Sources:**
  - The source, read on 2026-12-27 in the author's offprint: the part on the least variance (p. 614) in full, and the sections on the largest variance in part.
  - A. Kehagias, G. Gkyzis, A. Karakoulakis, A. Kyprianidis, "Three-Gambler Ruin Game: A Game Theoretic Analysis", Dyn. Games Appl. 16 (2026) 866-883, doi:10.1007/s13235-025-00641-7; read as arXiv:2406.07878v1 but for p. 15: each player chooses opponents to win more often; nothing on the variance.
  - P. Diaconis, S. N. Ethier, "Gambler's ruin and the ICM", arXiv:2011.07610v3, read in part: pairs are chosen at random.
  - S. M. Ross, "A simple solution to a multiple player gambler's ruin problem", Amer. Math. Monthly 116 (2009) 77-81: not opened; the source quotes it for the mean of T.
- **What is known:** the mean of T does not depend on the strategy (Ross 2009). The largest variance is reached only by always playing the two largest fortunes (Grigorescu and Yao 2016, Theorem 1). For the least variance they show that always playing the two smallest fortunes is not best: from (1, 2, 2) it gives 24, and another strategy gives 22. The same example rules out playing the smallest against the largest.
- **Verdict:** open in the source; no solution found in the places above. This folder adds two written proofs, one for the variance and one for the convex order.

## Target screen

- **Why this target:** a precise question that the authors of the source call open, with a simple answer to test by computer.
- **Best known and the gap:** two natural strategies are ruled out by one example; no candidate is left standing in the source.
- **What would count:** an optimal strategy for every start; or for three players; or a proof that no simple one exists.
- **First attack:** solve the dynamic programming equation of the source (Proposition 2 there) on small cases, read off the strategy, and look for a formula for the value.

## Plan

Split d^2, the cost of a round, into the simple costs s_M(d) = [d >= M] + [d >= M + 1]. For each M guess the value function, a maximum over partitions, and show the two inequalities of dynamic programming.

For the convex order: find the generating function of T under the closest pair as a product along one path, and show that the loss from any other pair, divided by (1 - z)^2, is a power series with coefficients >= 0.
