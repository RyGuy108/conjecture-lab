# At how many points does a matrix from l_2^n to l_p^n attain its norm?

- **Field:** norms of matrices, geometry of l_p
- **Source:** W. Linde, "The number of points where a linear mapping from l_2^n into l_p^n attains its norm", Note di Matematica 12 (1992) 145-155, https://doi.org/10.1285/i15900932v12p145. From the abstract: "We prove card(C) < infinity for 1 <= p < 2. This follows from properties of the Taylor expansion of x -> ||Sx||_p near points in C. The case 2 < p < infinity remains open. But we show by an example that for p > 2 the behaviour of x -> ||Sx||_p may be completely different as for p < 2."
  The abstract is about a regular, that is invertible, real n x n matrix S, and so is this folder. Only the abstract was read, as OpenAlex has it. The paper itself is a scan that could not be read here.
- **Added:** 2026-12-28
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

S is a real invertible n x n matrix, |S| its norm as a map from l_2^n to l_p^n, and C the set of the z with |z|_2 = 1 and |Sz|_p = |S|.

**Target.** Is C finite for all S if 2 < p < infinity?

In other words: does an ellipsoid inside the unit ball of l_p^n touch its boundary only at finitely many points?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: norm-attaining points, contact points of ellipsoids: nothing.
  - OpenAlex: no work listed as citing the source. Two web search engines, alphaXiv: nothing on this question.
  - Google Scholar (by title: the article found, no list of citing works) and MathSciNet (review of the source, if any): a first look through a browser, 2026-12-28, no earlier answer to the target seen. It was not a complete search.
  - 2027-01-01, before the folder was added: `conjecture-lab prior` in all 35 repositories of prior-repos.toml (two of them as older copies), for the source and the words "norm attaining", "attains its norm" and "W. Linde": nothing on this question. A web search engine (3 queries) and alphaXiv (1 query): the papers of D. Sain and others below, nothing on maps from l_2^n.
  - Not searched: zbMATH. OpenAlex was not repeated on 2027-01-01.
- **Sources:**
  - The abstract of the source, read 2026-12-27. The full text must be read before any claim, also for the case p = 1 and for the example with p > 2.
  - Not read: later papers of W. Linde. The PDF on the journal's page was tried again on 2027-01-01; it has no text that could be read.
  - Near, on maps from l_p^2 to itself: D. Sain, arXiv:1608.00755, Theorem 2.7 (read): for a whole number p >= 2 a map that is not a multiple of an isometry attains its norm at no more than 2(8p-5) points; he asks for the best bound. D. Sain, K. Paul, K. Mandal, arXiv:1806.01051, Theorem 2.3 (through a page reader), have 4(4p-3). Neither treats l_2^n, other n or a p that is not a whole number, and neither cites Linde.
- **What is known** (abstract): C is finite for 1 <= p < 2 and regular S. The review in MathSciNet has 1 < p < 2.
- **Verdict:** open in the abstract of 1992; no answer found in the places above. This folder adds a proof that C is finite for all p > 2, with a bound that depends on n only.

## Target screen

- **Why this target:** a question open since 1992 in a paper without listed citations; for even p it is a question about polynomials.
- **Best known and the gap:** one half of the range of p.
- **What would count:** a proof for all p > 2, or a matrix with infinitely many such points.
- **First attack:** Lagrange's rule gives polynomial equations for even p; for other p they are equations between exponentials.

## Plan

verify.py proves the exact numbers of points for some 2 x 2 matrices. PROOF.md has the proof for all p and n.
