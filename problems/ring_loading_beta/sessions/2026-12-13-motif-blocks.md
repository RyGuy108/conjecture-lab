# Session: motif-blocks (2026-12-13)

Problem: [Schrijver–Seymour–Winkler ring loading constant: lower bound by finite certificate](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there an instance with entries in (1/16)Z, 12 ≤ m ≤ 22, built by block moves from segments of the two known 9/8 instances, with alpha > 9/8 (k in {1..m})?
- **Hypotheses:** Same definition as STATEMENT.md. alpha is invariant under the Mobius rotation T (move the last pair to the front with u and v swapped; T^m swaps u and v) and under reversal, so instances live on a doubled circle of 2m pairs; both known 9/8 instances share the block (12,2),(5,11),(4,4),(11,5),(2,12),(8,8) (in units of 1/16). Every candidate is evaluated exactly (integer DFS over all 2^m choices).
- **Why it matters:** A hit is a new lower bound; a miss records that recombining the 9/8 building blocks on the Mobius circle does not pass 9/8 for m ≤ 22 at denominator 16.
- **First experiment:** Metropolis local search on integer words: random Mobius rotation, then one of: replace a block by a library segment (all segments of length 1..8 of both doubled circles, and their reversals), insert a short segment, delete 1-2 pairs, set a pair to a vocabulary value, reverse a block; score alpha minus a small minimizer-count term; exact C evaluation of every move.
- **Falsified if:** Millions of exact evaluations over m in 12..22 never exceed 18/16.
- **Stop when:** A verified instance above 9/8, or about 15 minutes on one core.
- **Changed since earlier attempts:** The 2026-12-12 annealer used single-pair +-2/N moves and pair swaps; this one moves whole blocks taken from the known certificates and uses the Mobius-rotation symmetry found today.

## Outcome

No instance above 9/8. About 16 million exact evaluations (N = 16: 8.1 million, m 12..22;
N = 48 with fine moves: 5.3 million, m 14..22; N = 32 with fine moves: 2.6 million, m 14..22)
never exceeded 9/8. The Möbius-rotation invariance used for the moves is now a test in
test_problem.py. Details in RESULT.md, Dead ends.

## Next question

Are there 9/8 instances not built from the shared block (12,2),(5,11),(4,4),(11,5),(2,12),(8,8)
(for example Däubel's m = 12 instance), and do their blocks recombine differently?
