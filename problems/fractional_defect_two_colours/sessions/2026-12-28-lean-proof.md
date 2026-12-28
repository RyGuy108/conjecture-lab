# Session: lean-proof (2026-12-28)

Problem: [Two-colourings with fractional defect: outerplanar graphs and rook's graphs](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** a Lean 4 proof of `Claim` in the frozen challenge `ConjectureLab/Challenges/FractionalDefectTwoColours.lean`: D(G, 2) < 2 for every outerplanar graph on a finite vertex set, and D(K_m [] K_n, 2) < ceil(m/2) + ceil(n/2) - 2 for m, n >= 3 with mn odd and greater than 9.
- **Hypotheses:** as in `Claim`; `Outerplanar` is the numbering of the vertices with no two crossing edges, and `D` the infimum over colourings of the supremum of the defects.
- **Why it matters:** the kernel would check Theorems 1 and 2 of PROOF.md from the definitions of the challenge file.
- **First experiment:** the colouring from the usage r(v) of the first colour, its defect as the sum of 1 - |r(v) - r(w)| over the neighbours, and "all defects below b gives D < b". Then the rook part with explicit matrices (the 3 x 5 matrix of Lemma 4, columns added in pairs with one small number e that depends on n, then rows added in pairs with no perturbation), and the outerplanar part with the layers of PROOF.md after the path through the numbering is added to the graph, which makes it connected and can only raise defects.
- **Falsified if:** a step of PROOF.md that Lean refuses and that cannot be repaired without changing the argument; that would be recorded as a gap, not patched. The wrong sentence in the proof of Lemma 4 that the review of 2026-12-27 found (the balanced rows are the first and second) is known and is not such a gap.
- **Stop when:** `lake build` accepts a theorem of type `Claim` with no `sorry`, or two serious attempts have failed.
- **Changed since earlier attempts:** first attempt.

## Outcome

`Claim` is proved: `ConjectureLab/Problems/FractionalDefectTwoColours.lean`, theorem `fractional_defect_claim`, 1119 lines, first attempt. `lake build ConjectureLab.Problems.FractionalDefectTwoColours` succeeds, and `#print axioms` gives `propext`, `Classical.choice` and `Quot.sound`. Theorem 1 follows PROOF.md after the path through the numbering is added to the graph. Theorem 2 is proved by explicit matrices and not through Lemma 5, so Lemma 5 has no Lean proof. The same file proves that the infimum in `D` is attained. Details in RESULT.md, "Lean proof".

## Next question

none for this claim. Open for Lean: that `Outerplanar` is the same as outerplanarity defined by drawings in the plane, which needs planar graphs in Mathlib.
