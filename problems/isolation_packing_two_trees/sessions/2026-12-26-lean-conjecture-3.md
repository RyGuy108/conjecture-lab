# Session: lean-conjecture-3 (2026-12-26)

Problem: [Isolation number, domination number and packing number in 2-trees and outerplanar graphs](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Can Theorem 1 of RATIO.md be proved in Lean 4 from definitions written out in the challenge file, first for k = 3 (17 vertices, rho = 3, gamma = 5, a maximal outerplanar graph that is not the sun), so that Conjecture 3 of Gómez and Gutiérrez is refuted, and then for every k >= 2?
- **Hypotheses:** The definitions of `ConjectureLab/Challenges/IsolationPackingTwoTrees.lean`: finite simple graphs; a dominating set meets every closed neighbourhood; the closed neighbourhoods of a packing are pairwise disjoint; a maximal outerplanar graph is a triangle with vertices added on outer edges; the graph `family m` with m = k - 1 blocks. For every k >= 2, exactly as in RATIO.md.
- **Why it matters:** The kernel then checks the hand proof of RATIO.md, section 1, and the only thing left to read is whether the Lean statements say what the paper says.
- **First experiment:** Before any proof: export the edges of `family m` for m = 1, 2, 3, 4 from Lean and compare them with G_k built from the words of RATIO.md by a separate Python program, which also finds gamma and rho from the definitions for k = 2, 3, 4.
- **Falsified if:** The exported graph differs from G_k, or its gamma, rho or number of edges differs from 2k - 1, k and 2n - 3; or a step of the hand proof does not go through in Lean.
- **Stop when:** `Claim`, `SeventeenVertexCase` and `FamilyCase` are proved without sorry, native_decide or new axioms; or the 17-vertex case is still stuck after two serious attempts, and then report what blocks it.
- **Changed since earlier attempts:** first attempt

## Outcome

<What happened: each result with the command that reproduces it, or why the idea failed.
Record anything that ruled out a route in RESULT.md under Dead ends as well.>

## Next question

<One concrete question for the next session, or "none".>
