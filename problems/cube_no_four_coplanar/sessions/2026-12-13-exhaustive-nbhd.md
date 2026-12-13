# Session: exhaustive-nbhd (2026-12-13)

Problem: [Cube no-four-coplanar: large point sets in the n×n×n grid](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** For the recorded 58-set S in {0..27}^3: is there D in S with |D| = d <= 3 and a set A of d+1 cells such that (S \ D) + A has no four coplanar (a 59-set)? Then: a 59-set invariant under a fixed-point-free cube symmetry (C2 or S4 type)?
- **Hypotheses:** Statement as in STATEMENT.md; S is the verified 58-set from result.json; the neighbourhood is enumerated exactly (integer determinants), every D of size d and every A of size d+1.
- **Why it matters:** A hit gives b(28) >= 59 (checked by verify.py); a miss documents that the 58-set is locally maximal in the (d, d+1) exchange neighbourhood, a dead end for local repair.
- **First experiment:** nbhd.c: for each empty cell, list the S-triples whose plane contains it, compute its hitting sets of size <= 3 (the D that free it); for each D, backtrack over A among the freed cells. d = 1, then 2, then 3.
- **Falsified if:** Every D of size <= 3 frees too few mutually compatible cells (no A of size d+1).
- **Stop when:** A verified 59-set, or all d <= 3 exhausted plus about 20 min of symmetric search; about 60 min total, runs <= 20 min, one core, 4 GB.
- **Changed since earlier attempts:** Earlier sessions used stochastic tabu search only (stalled at 1 coplanar quadruple). This session is exact and exhaustive on a bounded neighbourhood, plus symmetry-restricted search.

## Outcome

New bound **b(28) >= 59** (verify.py exit 0; literature best 56). The recorded 58-set turned out to be
a strict local maximum: no (drop d, add d+1) exchange for any d <= 7 (`./nbhd s58.txt 7`, 161 s), and
its only equal-size swap with d <= 5 is one 4-for-4 swap. A breadth-first walk over <= 6-point swaps
(`plateau.py s58.txt 5 6 200 1100`) found a 59-set at the 3rd 58-set visited (26 s); it shares 48
points with the old set. The same walk from the 59-set exhausted 103 59-sets at d <= 5 without a 60-set
(1004 s). Symmetry-restricted search was not reached. Details in RESULT.md.

## Next question

Does a longer plateau walk from the 59-set (the 88 queued sets and beyond, or d = 6 exchanges) reach a
60-set, and does the same walk beat 54 at n = 24 or 25 from a tabu-found start?
