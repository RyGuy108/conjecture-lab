# Session: guard-lemma (2026-12-24)

Problem: [Least order of a graph needing four cops against an attacking robber](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** What is the least order of a connected graph G with cc(G) >= 4, and the least order with cc(G) - c(G) >= 2, and which graphs attain them?
- **Hypotheses:** G finite, simple, connected; the rules of STATEMENT.md (the robber may attack from his first move on, not when he is placed).
- **Why it matters:** This is the case k = 2 of Question 7.2 of arXiv:2612.35905 and the question after it.
- **First experiment:** Count the graphs with 11 and 12 vertices in which no three vertices dominate all vertices of degree at least 3.
- **Falsified if:** an exact solution of the game contradicts the guard lemma, or a graph on at most 11 vertices has cc >= 4.
- **Stop when:** order 12 is settled by two programs, or the lemma fails.
- **Changed since earlier attempts:** first attempt in this repository. Two exploratory programs outside the repository had suggested the values 12 and 13;
  their generators and solvers were not read for this session.

## Outcome

- No connected graph on at most 10 vertices, eight on 11 and 35,558 on 12 have the property of the first experiment (search with an early version of search.cpp). All 35,558 were solved exactly
  with three cops: the robber wins on one of them only, the cubic graph of the claim.
- The guard lemma (PROOF.md, Lemma 2) removes all but six of these. Its local form (Lemma 4) makes the generation short enough for verify.py, and gives a hand
  proof that eleven vertices are not enough (Theorem B).
- Reproduce: `uv run python problems/attacking_robber_small/verify.py`, and `search.cpp` as described in RESULT.md.
- Order 13, off-CI: 26 graphs with cc >= 4, exactly one of them with c = 2.

## Next question

Is there a hand proof that the graph of order 12 is the only one? By PROOF.md, Section 3, only maximum degree 3 with eight vertices, or 4 with seven, outside N[v] is left.
