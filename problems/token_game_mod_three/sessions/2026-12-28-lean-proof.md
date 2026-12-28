# Session: lean-proof (2026-12-28)

Problem: [Taking one token from one or two piles: when 3 | T decides](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** a Lean 4 proof of `Claim` in the frozen challenge `ConjectureLab/Challenges/TokenGameModThree.lean`: there is a strictly increasing f such that every position with piles of at most n tokens and at least f(n) piles of each size 1, ..., n is a P-position exactly if 3 divides the number of tokens (Theorem 2 of PROOF.md as the existence of a threshold function, without the polynomial bound).
- **Hypotheses:** as in `Claim`; positions are multisets of pile sizes (0 is an empty pile), `Step` is one token from one pile or one token from each of two different piles, and `Lose` and `Win` are the P- and N-positions by mutual induction.
- **Why it matters:** the kernel would check from the rules that a threshold function exists, which is the question of McBee's Remark 3.1.
- **First experiment:** PROOF.md uses a computation up to 54 tokens for n = 3 and up to 96 tokens for n = 5, which is too much for the kernel. Plan, checked numerically before the freeze (15 exceptions for piles up to 3, equal to the lists of Lemma 3.3 of Danai, Ellis and Thanatipanonda; 358 positions with at most 20 tokens): (1) for piles up to 3, the explicit rule with the 15 exceptions, checked by the kernel on the 358 positions, and then "two full levels of T without exception give all higher levels"; (2) for n odd and layers j >= 5 every position has at least five odd piles, so the step of Lemma 1 costs 3 and not 6, and n = 5 needs no computation; (3) Lemma 1 as in PROOF.md otherwise.
- **Falsified if:** a step of PROOF.md, sections 1 to 3, that Lean refuses and that cannot be repaired without changing the argument, apart from the two replacements above; that would be recorded as a gap, not patched.
- **Stop when:** `lake build` accepts a theorem of type `Claim` with no `sorry`, or two serious attempts have failed.
- **Changed since earlier attempts:** first attempt.

## Outcome

`lake build ConjectureLab.Problems.TokenGameModThree` accepts `token_game_claim : Claim` (709 lines, no `sorry`, no `native_decide`; `#print axioms` gives `propext`, `Classical.choice`, `Quot.sound`). First attempt; the plan of the contract held.

- Sections 1 and 2 of PROOF.md (Theorem 1 (i) and (ii), Lemma 1 with cases (a) to (e), statement (1)) went through as written. Lean showed no gap in them.
- Piles of at most 3 tokens: the kernel checks 358 positions with at most 20 tokens (`tableCheck_true`), and the step from level to level (`level_step`, not in PROOF.md) gives the rest.
- Cost 3 in the layers j >= 5 for every n gives the step from n to n + 1 for every n >= 3 with no computation.
- Not proved in Lean: Lemma 2, Lemma 3, the bound (2), the polynomial of Theorem 2, the lists for n = 4 and n = 5.

Details are in RESULT.md, "Lean proof that a threshold function exists".

## Next question

Does the recursion A_n <= 4 max(A_(n-1), 4n) + 48 of the Lean proof improve to a polynomial bound in Lean, by the bound (2) of PROOF.md for n >= 7?
