# Session: nonhydra-sample (2026-12-12)

Problem: [Fractran busy beaver BBf(24): deciding holdouts](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Can any of the 115 non-Hydra programs in sz24_2117.txt be decided (halt with checked step count, or non-halt with a closed invariant set containing state 2) by a certificate shape verify.py re-checks exactly?
- **Hypotheses:** Definitions as in STATEMENT.md (first applicable rule, start state 2, halt = no rule applies). No reliance on the unofficial hydra/equivalence files for any claim; they are used only to choose targets.
- **Why it matters:** Each decided program is a partial result for the BBf(24) holdout list.
- **First experiment:** Simulate each of the 115 non-Hydra holdouts for 10^7 steps in C; record rule-usage, register growth and macro cycles; cluster.
- **Falsified if:** All 115 show Collatz-like/unbounded irregular growth with no candidate invariant of the tried shapes (then record dead end).
- **Stop when:** About 60 minutes of work, or a verified certificate for at least one program.
- **Changed since earlier attempts:** first attempt

## Outcome

No holdout decided. 110 of the 115 non-Hydra holdouts grow exponentially; 5 grow
polynomially and look like one machine. For `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]` a hand
macro map (checked against direct simulation for 4,367 iterations; verify.py re-checks 300)
gives the exact halting test n ≡ 1 mod 3 and 3e = n + 2; iterating it 10^11 times finds no
halt. The 13 BBf(23) holdouts all grow exponentially. Details and commands in RESULT.md.

## Next question

Can the macro map of `[14/15, 1/66, 9/2, 121/3, 5/7, 10/11]` be proved (parametric
symbolic simulation of one iteration), and does the backward tree of the halting line
3e = n + 2 under the map close up under some modulus, giving a non-halting invariant?
