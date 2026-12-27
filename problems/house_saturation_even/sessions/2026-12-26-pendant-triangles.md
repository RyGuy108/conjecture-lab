# Session: pendant-triangles (2026-12-26)

Problem: [House-saturated graphs with the fewest edges on an even number of vertices](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** when does removing or adding a pendant triangle (two adjacent vertices of degree 2 with a common neighbour h) keep a graph house-saturated, and are all recorded extremal graphs for even n made this way from a few small graphs?
- **Hypotheses:** G is any house-saturated graph; x(G) = 2e − 3(n − 1); the recorded lists are those of `problems/house_saturation/result.json` for n = 6, 8, 10, 12, 14.
- **Why it matters:** pendant triangles keep x, so a complete answer reduces the extremal graphs for even n to the graphs with x = 1 and no pendant triangle.
- **First experiment:** strip pendant triangles from the 28 recorded graphs for n = 6, ..., 14 and count the graphs that are left.
- **Falsified if:** a recorded extremal graph on 10 or more vertices without a pendant triangle, or a graph where removing one breaks saturation.
- **Stop when:** the rule for adding a triangle is proved and tested on every enumerated graph, or a counterexample to it is found.
- **Changed since earlier attempts:** first attempt. The exploration (stripping the recorded lists, a first enumeration program) was done in scratch files before this record existed; the programs of this folder repeat it.

## Outcome

Stripping leaves four graphs: D, Q, R on 6 vertices and B' on 8. Lemmas 1 to 4 of PROOF.md give the exact rule (h must be eligible; several hubs must be pairwise adjacent). The enumeration of `search.py` finds, with x = 1: for n = 8 three graphs without a pendant triangle (B', and N_1, N_2 with no eligible vertex), for n = 10 none. Tested by `check_lemmas.py` (Lemma 2 on 1099 vertex choices, Lemma 3 on 1955 placements, no failure). A guess that failed is in RESULT.md, Dead ends: that a graph without a pendant triangle has at least 2n − 5 edges.

## Next question

Is the number of vertices of a house-saturated graph with x = 1 and no pendant triangle bounded? Next session: the case with a vertex of degree 1.
