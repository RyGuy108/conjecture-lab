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

- (a) Reproduced: S (built by `search.py build` from McCarthy's description) and its complement
  have 0 Petersen embeddings (c/check.c, full count) and verify.py finds no copy in either
  colour. Controls behave: K_10 has 10! embeddings; every single-edge flip of S creates a copy.
  So R(P,P) >= 22 is confirmed, as a reproduction.
- (b)(i) No one-vertex extension of S: UNSAT (`search.py extend`).
- (b)(ii) Quotient blow-ups, k <= 7 parts: maximum 21 vertices (k = 5: only S; k = 6, 7: S with a
  part split). The k = 5 run rediscovered S, so the screen passes its control.
- (b)(iii) Circulants: Petersen-free only at n = 18; none for 19 <= n <= 30.
- Extra (cyclic symmetry, lazy SAT): no K_22 colouring invariant under a cyclic permutation with
  at most two fixed points among 512 cycle types: 485 UNSAT (no certificate), 27 undecided in
  120 s (cyclic_lazysat.txt). On K_21 the same loop finds colourings for 15 types, all isomorphic
  to S or its complement. Unrestricted lazy SAT does not find S on K_21 in 300 s.
- Details and commands: RESULT.md, Dead ends.

## Next question

Is S the unique Petersen-free colouring of K_21 up to isomorphism and colour swap? If yes, every
Petersen-free colouring of K_22 would restrict to a copy of S on any 21 of its vertices, and S has
no one-vertex extension (UNSAT here, 21 variables), so R(P,P) = 22 would follow. Settling
uniqueness needs a stronger exact search than the unrestricted lazy SAT tried here (which did not
even find S in 300 s), for example SAT with symmetry breaking and an LRAT certificate.
