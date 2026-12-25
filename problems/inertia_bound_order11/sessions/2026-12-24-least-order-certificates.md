# Session: least-order-certificates (2026-12-24)

Problem: [Least order of a graph whose inertia bound is attained by no real symmetric weight matrix](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** which graphs on at most 11 vertices have no real weight matrix with exactly alpha(G)
  nonnegative eigenvalues? Is the least order of such a graph 11?
- **Hypotheses:** real symmetric matrices with zero diagonal and zeros at non-edges; edges may have weight 0;
  graphs simple, connected or not. Two scouting reports by this account named the complement of the Groetzsch
  graph and a 23-edge graph as candidates and one list of 573 alpha-critical graphs of order 11.
- **Why it matters:** settles statements 1 and 2 of STATEMENT.md, and with Hermitian matrices statement 3.
- **First experiment:** make the list of connected alpha-critical graphs of order 11 again by two programs
  written without reuse of the first one, and compare.
- **Falsified if:** the lists differ, an integer weight matrix exists for one of the three graphs, or an
  alpha-critical graph of order at most 10 has none.
- **Stop when:** each listed graph has a matrix or a sign contradiction, checked from the definitions.
- **Changed since earlier attempts:** other enumeration programs, other numerical method for the matrices, a
  written proof by odd cycles in place of a search for conflicting minors.

## Outcome

- The lists agree: 573 graphs from all 1,006,700,565 connected graphs of order 11 (critical_cover.c), from all
  12,005,168 graphs of order 10 by one-vertex extension (critical_extend.c), and by the generator in verify.py.
- Integer matrices for all 740 listed graphs of order at most 11 but two (search.py, about 80 s of CPU time).
- The two others and one more graph have short sign contradictions (PROOF.md, sections 4 and 5): six and four
  minors. The same four minors serve the graphs with 23 and 24 edges. All 29 graphs one edge above the three
  have matrices, so the count for order 11 is three.
- All three have matrices over the Gaussian integers.

## Next question

Is there a graph on 12 vertices without a Hermitian weight matrix that attains the bound?
