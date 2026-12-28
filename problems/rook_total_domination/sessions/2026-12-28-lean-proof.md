# Session: lean-proof (2026-12-28)

Problem: [Total k-domination of the rook's graph](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** a Lean 4 proof of `Claim` in the frozen challenge `ConjectureLab/Challenges/RookTotalDomination.lean`: Theorem A of PROOF.md (gamma_kt(K_n [] K_m) >= f(n, m, k) on every board that has a total k-dominating set) and Theorem C (if n >= 2, m >= k and 3m >= (2k + 1)n, then gamma_kt = f = kn, with a set of kn cells).
- **Hypotheses:** as in `Claim`, for all natural numbers n, m, k, the degenerate ones included; `gammaT` is the infimum of the sizes of the total k-dominating sets and `f` the minimum over a = 0, ..., k of the least T with the three conditions.
- **Why it matters:** the kernel would check Theorems A and C from the definitions of the challenge file. Theorem B and Corollary D are left out: Lemma 1 needs an integral flow, and Mathlib v4.36.0 has no network flows (searched for flow, cut, circulation, Gale, Ryser; only totally unimodular matrices as a definition).
- **First experiment:** the number of neighbours of a cell in S as r_i + c_j - 2 x_ij; then the counting of section 1 on a finite set of cells with row sums and column sums, and the inequality (8) as a statement on natural numbers.
- **Falsified if:** a step of section 1 or of the proof of Theorem C that Lean refuses and that cannot be repaired without changing the argument; that would be recorded as a gap, not patched.
- **Stop when:** `lake build` accepts a theorem of type `Claim` with no `sorry`, or two serious attempts have failed.
- **Changed since earlier attempts:** first attempt.

## Outcome

`Claim` is proved: `ConjectureLab/Problems/RookTotalDomination.lean`, theorem `rook_domination_claim`, 495 lines, first attempt. `lake build ConjectureLab.Problems.RookTotalDomination` succeeds, and `#print axioms` gives `propext`, `Classical.choice` and `Quot.sound`. Theorem A follows section 1 of PROOF.md step by step. Theorem C uses the full columns of Lemma 2 and one computation in integers in place of Lemma 3 and the convexity of T_a. Details in RESULT.md, "Lean proof".

## Next question

Can Lemma 1 be proved in Lean without a flow, by an explicit 0/1 matrix whose three blocks are rounded together? That would open Theorem B.
