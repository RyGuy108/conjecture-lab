# Session: lps-hoffman (2026-12-18)

Problem: [First explicit upper bounds for the smallest 5-chromatic graphs of girth 6 and 7](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an explicit graph with chi >= 5 and girth >= 6 (and >= 7) whose chromatic bound is provable, giving a first finite upper bound on n_6(5) (and n_7(5))?
- **Hypotheses:** LPS 1988: for distinct primes p, q = 1 mod 4 with (p/q) = 1, X^{p,q} is a (p+1)-regular non-bipartite Cayley graph of PSL(2,q) with all nontrivial eigenvalues in [-2 sqrt p, 2 sqrt p]. Hoffman 1970: chi >= 1 - lambda_max/lambda_min for any graph with an edge.
- **Why it matters:** Hoffman gives chi > 4 exactly when (p+1)^2 > 36p, i.e. p >= 37; the smallest q with girth >= g then bounds n_g(5).
- **First experiment:** For each prime p = 1 mod 4 with 37 <= p <= 149, scan q upward and compute the girth of X^{p,q} by BFS from the identity.
- **Falsified if:** The constructed generator set does not give a Ramanujan non-bipartite graph on small cases (eigenvalues outside the LPS interval), or the girth check disagrees with networkx.
- **Stop when:** The smallest girth-6 and girth-7 witnesses are found and re-checked by an independent script, or 60 minutes pass.
- **Changed since earlier attempts:** First attempt at an algebraic witness; the same session's semiregular-graph sampling for small witnesses found nothing (RESULT.md, Dead ends).

## Outcome

X^{41,113} (721,392 vertices, girth 6) and X^{37,229} (6,004,380 vertices, girth 7) satisfy (p+1)^2 > 36p, so chi >= 5: `search.py scan 6 120 300`, `search.py full 41 113`, `search.py full 37 229`, `verify.py`. Small cases X^{41,37}, X^{37,41}, X^{61,13} were confirmed Ramanujan and non-bipartite numerically (RESULT.md).

## Next question

Is there a 5-chromatic girth-6 graph on a few thousand vertices (a smaller Cayley graph of PSL(2,q) with fewer generators, checked by SAT with an LRAT proof or by a computed eigenvalue bound)?
