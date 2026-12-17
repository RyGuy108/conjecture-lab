# Session: reproduce-and-screen (2026-12-17)

Problem: [Ramsey number of the Petersen graph: lower bound R(P,P) >= 23?](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** (a) Does the Sachs-graph colouring of K_21 really have no monochromatic
  Petersen subgraph (two independent exact checks)? (b) Does any colouring of K_22 exist that
  is (i) a one-vertex extension of the Sachs colouring, or (ii) a blow-up of a quotient graph
  on at most 7 parts whose parts are red cliques or red independent sets, or (iii) a circulant
  colouring of K_n for 22 <= n <= 30, with no monochromatic Petersen subgraph?
- **Hypotheses:** Petersen copies are subgraphs, not necessarily induced; colourings are of
  all edges of K_n; parts of a blow-up have size 1..9 (a part of size >= 10 is a monochromatic
  K_10, which contains P).
- **Why it matters:** (a) is the reproduction of the best known bound R(P,P) >= 22; any hit in
  (b) gives R(P,P) >= 23 (new); misses in (b) are recorded negative screens that steer later
  search away from these families.
- **First experiment:** build the Sachs graph from McCarthy's description; count Petersen
  embeddings in it and its complement with the C search (expect 0 and 0); check K_10 (expect
  10! embeddings). Then the quotient screen for k <= 5, which must rediscover the C_5 blow-up
  with sizes 5,5,1,5,5 (21 vertices) as a control.
- **Falsified if:** a Petersen embedding is found in S or S̄ (McCarthy wrong), or the
  quotient screen fails to rediscover 21 for k = 5 (screen buggy).
- **Stop when:** (a) and (b)(i)-(iii) are done, or 75 minutes have passed.
- **Changed since earlier attempts:** first attempt on this problem in the lab.

## Outcome

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
