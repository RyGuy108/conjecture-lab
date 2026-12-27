# Session: degree-one (2026-12-26)

Problem: [House-saturated graphs with the fewest edges on an even number of vertices](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** does a house-saturated graph with x = 1, a vertex of degree 1 and no pendant triangle have at most 8 vertices?
- **Hypotheses:** G house-saturated on n ≥ 5 vertices, 2e − 3(n − 1) = 1, some vertex u of degree 1, no two adjacent vertices of degree 2 with a common neighbour.
- **Why it matters:** with the rule for pendant triangles it gives all extremal graphs with a vertex of degree 1 for every even n: the families D(i, j) and Q(i, j).
- **First experiment:** the count of `problems/house_saturation/PROOF.md`, Section 3, from u: the sum of S is 1/2 instead of 0, so list the ways to spend the extra half.
- **Falsified if:** a graph with these properties on 10 or more vertices; the enumeration would show one on 10 vertices.
- **Stop when:** a proof of the bound, or a case of the count that cannot be closed.
- **Changed since earlier attempts:** first attempt.

## Outcome

Proved as Lemma 5 of PROOF.md (Section 4), and with it Theorem 2. The components of G[V_3] with sum 0 are edges with one upper neighbour each; without pendant triangles their upper neighbours lie in different components of G[V_2], and that costs more than the half unit allows (4.3, 4.4). The rest is a short case list (4.5, 4.6). `check_lemmas.py` tests the counting statements on 264 choices of u; statement 4.3 is reached by none of them, and that is said in PROOF.md, Section 7. In a first write-up the case l = 3 used "every child of z_i has one upper neighbour" before V_2 was known to be the triangle; the order of the steps was changed.

## Next question

The same for minimum degree 2: is there a house-saturated graph with x = 1, minimum degree 2 and no pendant triangle on 16 or more vertices? Not attempted: Cases 2 and 3 of the odd-n proof would have to be redone with one spare half unit.
