# Stratified against simple random sampling in the stochastic precedence order

- **Field:** probability and statistics
- **Source:** P. J. Boland, H. Singh, B. Cukic, "The stochastic precedence ordering with applications in sampling and testing", J. Appl. Prob. 41 (2004) 73-82, doi:10.1239/jap/1077134668, free copy at https://stacks.cdc.gov/view/cdc/196809/cdc_196809_DS1.pdf, Remark 3, p. 80:
  "We have seen that θ̄_g ≤ θ_sp ≤ θ̄_cg, but that in general no universal ordering exists between θ_sp and θ̄_a. We conjecture that θ̄_a ≤ θ_sp for small values of θ_i (i = 1,…,k)."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the 27 repositories of prior-repos.toml (2026-12-27, repeated 2026-12-28).

## Statement

A population is divided into k strata. In stratum i the proportion of items with some attribute is θ_i in [0, 1]. In stratified sampling n_i >= 1 items are drawn at random with replacement from stratum i, for each i. Let n = n_1 + ... + n_k, let X_i be binomial with n_i trials and rate θ_i, independent, and X = X_1 + ... + X_k. In simple random sampling n items are drawn at random with replacement from the whole population. Their number with the attribute is Y, binomial with n trials and a rate θ, independent of X.

For random variables U and V, U >=_sp V (stochastic precedence) means P(U > V) >= P(U < V). Theorem 2 of the source: if 0 < θ_i < 1 for some i, there is exactly one θ_sp in (0, 1) such that X >=_sp Y if and only if θ <= θ_sp. The means are

- θ̄_a = (n_1 θ_1 + ... + n_k θ_k)/n, the arithmetic mean,
- θ̄_g = (θ_1^{n_1} ... θ_k^{n_k})^{1/n}, the geometric mean, and
- θ̄_cg = 1 - ((1-θ_1)^{n_1} ... (1-θ_k)^{n_k})^{1/n}, the complementary geometric mean.

**Target.** The conjecture that θ̄_a <= θ_sp if all θ_i are small. The source does not say how small. So the target is: find the largest c such that θ̄_a <= θ_sp whenever all θ_i <= c, and conditions that are as weak as possible.

θ̄_a <= θ_sp means the same as P(X > Y) >= P(X < Y) for θ = θ̄_a. In PROOF.md each stratum is written as n_i single trials with the rate θ_i; the rates are then t_1, ..., t_n and m = θ̄_a is their mean.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in 27 repositories, fetched the same day (one of them could not be updated and was searched in an older copy): the source, "stochastic precedence", "stratified sampling": no file on this question.
  - GitHub code search: `"stochastic precedence" binomial`, `"stochastic precedence" Bernoulli`, `"Boland" "Cukic" "stochastic precedence"`. One hit names the source, Ranbaixin/lean-m519774-eb7d47c3 (24 December 2026). The lines shown by the search say that it takes the definition from the source and treats another question; the repository itself was not opened.
  - GitHub repository search: `stochastic precedence`, `stratified random sampling conjecture`, `Boland Singh Cukic`, `Poisson binomial conjecture`: nothing on this question.
  - OpenAlex: all 59 works listed as citing the source, by title; `"stochastic precedence" AND (binomial OR Bernoulli)`: only the source.
  - alphaXiv (question in words, with the keywords stochastic precedence, stratified sampling, Poisson binomial, Boland): arXiv:1908.10024 and arXiv:2610.10664, below; nothing else on this question.
  - Two web searches with the words of the question: the source and works on other questions.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Searches repeated** (2026-12-28, before the stronger theorem was written in):
  - `conjecture-lab prior` with the source and the same words, in the same 27 repositories (two of them in an older copy, because they could not be updated): no file on this question.
  - GitHub code search `"stochastic precedence" binomial`: outside this repository nothing on this question. GitHub repository search `stochastic precedence`, `stratified random sampling conjecture`, `poisson binomial comparison`: two repositories with a similar name. long-mathematics/poisson-binomial-comparison (C. D. Long, "The exact Poisson-binomial comparison in every dimension", 13 September 2026; abstract and main theorem read) compares the tails of two sums whose rates are ordered trial by trial, for a given gap of the means; that is another question. yspennstate/poisson-binomial-centered-separation could not be opened here; its one-line description is "A lower bound for the excess in the centered Poisson binomial comparison".
  - OpenAlex `"stochastic precedence" AND (binomial OR Bernoulli OR sampling)`: the source and three works on estimation. alphaXiv (question in words) and one web search: the source and works on other questions.
- **Sources opened** (2026-12-27):
  - The source, read in full.
  - I. Kleiner, "Why distance two is exceptional for Poisson-binomial point probabilities", arXiv:2610.10664v1 (7 October 2026), read in full. It does not mention sampling or the source, but its Theorem 1.1 together with a short averaging argument gives the conjecture for small rates (PROOF.md, section 5).
  - W. Tang, F. Tang, "The Poisson binomial distribution - Old & New", arXiv:1908.10024v1, sections 1, 2 and 4: cites the source in a list; states the theorems of Newton and Darroch used here. Nothing on the conjecture in these sections.
- **Not opened:**
  - P. J. Boland, H. Singh, "Stochastic comparisons of Bernoulli sums and binomial random variables", in Advances in Distribution Theory, Order Statistics, and Inference (2006), 3-11, doi:10.1007/0-8176-4487-3_1 (the publisher's page did not load). Two of the three authors return to the subject there, so this is the most likely place for an earlier answer.
  - P. J. Boland, "The probability distribution for the number of successes in independent trials", Comm. Statist. Theory Methods 36 (2007) 1327-1331.
  - M. Xu, N. Balakrishnan, "On the convolution of heterogeneous Bernoulli random variables", J. Appl. Prob. 48 (2011) 877-884 (abstract only).
  - J. N. Darroch's paper of 1964; its theorem is quoted from arXiv:1908.10024.
- **What is known:** θ̄_g <= θ_sp <= θ̄_cg, and for n = 2 with n_1 = n_2 = 1: θ̄_a <= θ_sp if and only if θ̄_a <= 1/2, for different rates (source, Theorem 2 and Example 3).
- **Verdict:** open in the source; no solution found in the places above, and a chapter of 2006 by two of its authors was not read. For small rates the conjecture has a short proof from older results. This folder adds a written proof under the condition greatest rate + 2 mean rate <= 3/2, where 3/2 can't be raised. It gives the best constant c = 1/2, and it shows that a mean rate of at most 1/4 is always enough.

## Target screen

- **Why this target:** a printed conjecture with a practical meaning. It says when stratified testing finds more cases than random testing more often than not, from the average rate, which is what one knows in practice.
- **Best known and the gap:** only n = 2 is settled in the source.
- **What would count:** the best constant c; or a proof for all rates below some explicit constant.
- **First attack:** replace the least and the greatest rate by their mean, and find the sign of the change. This gave the condition greatest rate + mean rate <= 1 (the version of 27 December 2026).

## Plan

Write P(X > Y) - P(X < Y) as an integral of the sine of a phase. Each trial adds a phase of the right sign exactly when its rate + 2 mean rate <= 3/2. Show that the part of the integral before the phase reaches pi is larger than the rest. verify.py checks the statement on grids of rates with integers.
