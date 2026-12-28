# Session: lean-proof (2026-12-28)

Problem: [Colouring the orientation distance graphs of paths](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** a Lean 4 proof of `Claim` in the frozen challenge `ConjectureLab/Challenges/OrientationDistancePaths.lean`: the chromatic number of D_o(P_2k) is 4 for k >= 3, and D_o(G) is bipartite when some orientation of the finite graph G is isomorphic to no other.
- **Hypotheses:** as in `Claim`: every k >= 3; every finite type V, every simple graph G on V, and one orientation D with D' = D for every orientation D' isomorphic to D.
- **Why it matters:** the kernel would check Theorem A for k >= 3 and Theorem B of PROOF.md from the definitions of the challenge file.
- **First experiment:** the digits of an orientation of the path (edge i points from i to i + 1 or not), and the lemma that a bijection of the vertices that keeps adjacency in the path is the identity or the turn.
- **Falsified if:** a step of PROOF.md that Lean refuses and that cannot be repaired without changing the argument; that would be recorded as a gap, not patched.
- **Stop when:** `lake build` accepts a theorem of type `Claim` with no `sorry`, or two serious attempts have failed.
- **Changed since earlier attempts:** first attempt.

## Outcome

`Claim` is proved: `ConjectureLab/Problems/OrientationDistancePaths.lean`, theorem `orientation_distance_claim`, 863 lines, first attempt. `lake build ConjectureLab.Problems.OrientationDistancePaths` succeeds, and `#print axioms` gives `propext`, `Classical.choice` and `Quot.sound`. Lean showed no gap in PROOF.md. The differences from PROOF.md (every digit string kept, a colour that the turn does not change, the nine-point argument replaced by a `decide` over three colours) are in RESULT.md, "Lean proof".

Three steps ran into the heartbeat limit and were rewritten, with no change to the argument: a `tauto` over a goal with many arithmetic atoms (`reversal_of_flip`, now by cases), `tauto` inside `cnt_flip` (now three small lemmas on `↔`), and `omega` on four unfolded copies of `nine` at once (`pt_inj`, now one small lemma for each digit).

## Next question

none for this claim. Open for Lean: the cases k = 1 and k = 2 of Theorem A and the more general form of Theorem B, which need a new challenge.
