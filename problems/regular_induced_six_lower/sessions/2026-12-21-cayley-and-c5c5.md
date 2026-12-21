# Session: cayley-and-c5c5 (2026-12-21)

Problem: [Graphs with no regular induced subgraph on six vertices: lower bounds for N_6 and N_{>=6}](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** Does any Cayley graph of a group of order 28 lie in R_6(28), or of order 21 in R_{>=6}(21)? Does any graph of order 28 containing C_5[C_5] as an induced subgraph lie in R_6(28)? Does any known order-27 witness extend by one vertex?
- **Hypotheses:** definitions exactly as STATEMENT.md (empty and complete graphs are regular); Cayley graphs Cay(G, S) with S inverse-closed, 1 not in S, over all groups G of the given order up to isomorphism; C_5[C_5] fixed on vertices 0..24, the other three vertices and their adjacencies free.
- **Why it matters:** a hit gives N_6 >= 29 or N_{>=6} >= 22; a miss rules out the most symmetric candidates and the whole family that all known order-27 witnesses belong to.
- **First experiment:** exhaustive Cayley enumeration (cayley.c) over all inverse-closed S for groups of order 21, 27, 28, plus orders 16..27 as calibration.
- **Falsified if:** (for the Cayley idea) no Cayley graph of order 28 is in R_6; (for C_5[C_5]) CaDiCaL reports UNSAT on the three-vertex extension.
- **Stop when:** all three enumerations are finished, or about 45 minutes of compute.
- **Changed since earlier attempts:** first attempt here; Dyson-McKay used vertex-deletion re-extension and edge moves, not Cayley enumeration or SAT over three vertices.
## Outcome

- Cayley screen: no Cayley graph of any group of order 26, 27 or 28 is in R_6; none of order
  21 is in R_6 (so none in R_{>=6}). `search.py cayley 28 6` (14.6 s).
- C_5[C_5] + 3 free vertices: UNSAT (1.0 s), LRAT proof checked by verify.py. C_5[C_5] minus
  a vertex + 4: UNSAT (5.1 s), proof checked. Minus any pair (4 orbits) or triple (8 orbits)
  + 5 or 6: UNSAT without checked certificates (25 to 216 s each).
- Known witnesses: no one-vertex extension (proofs checked); no G - v plus two vertices
  (216 instances, uncertified). Order-25 Cayley graphs in R_6 plus three vertices: all 28 UNSAT.
- Annealing from random graphs is too weak here (fails at n = 24 for R_6; reaches
  R_{>=6}(19) but stalls at cost 3 and 2 for n = 20 and 21). Details in RESULT.md.

## Next question

Is there a graph in R_6(28) with no induced subgraph of C_5[C_5] on 22 or more vertices,
for example one built from a different order-25 or order-26 member of R_6 (Dyson's eight
order-25 (5,6)-graphs, once the Zenodo files can be fetched)?
