# Session: cayley-first (2026-12-16)

Problem: [Cages n(6,9) and n(6,10): small 6-regular graphs of girth 9 and 10](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an explicit 6-regular graph of girth 9 (resp. 10) with n of the order of a few thousand, giving the first reasonable upper bound for n(6,9) (resp. n(6,10))?
- **Hypotheses:** Simple undirected 6-regular graph, girth exactly g (shortest cycle), any number of vertices n; n(k,g) is the least such n.
- **Why it matters:** Table 2 of arXiv:2511.07247 lists "?" for both cells; any explicit graph within a small factor of the Moore bounds (937, 1562) fills them.
- **First experiment:** Random Cayley graphs Cay(G, {x1, x2, x3}^{+-1}) over SL/PSL(2,q) x Z_m, accepting a triple when the 937 reduced words of length <= 4 are distinct (and, for g = 10, no length-5 word returns to that ball).
- **Falsified if:** No group of order below about 10^4 gives girth 9 in 10^6 trials.
- **Stop when:** A verified graph for each girth, or about 60 minutes of compute.
- **Changed since earlier attempts:** First attempt.

## Outcome

n(6,9) <= 3960 (SL(2,11) x Z_3) and n(6,10) <= 6480 (PSL(2,9) x Z_18, bipartite). Reproduce with
`python3 problems/cage_degree6_girth9_10/search.py`; check with `python3 problems/cage_degree6_girth9_10/verify.py`.
Groups below these orders that gave nothing are listed in RESULT.md, Dead ends.

## Next question

Do voltage lifts of small girth-6 6-regular graphs, or vertex excision from the (6,12) generalized hexagon graph, give girth 10 below 6480?
