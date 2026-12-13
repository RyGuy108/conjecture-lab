# Session: macro-lemma (2026-12-13)

Problem: [Fractran busy beaver BBf(24): deciding holdouts](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is the hand macro map for P = [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] (S(n,e) = 2*5^n*11^e -> S(n+1, f(n,e)), halting iff n = 1 mod 3 and 3e = n+2) correct for ALL n, e >= 0, with an exact Fractran step count per macro step?
- **Hypotheses:** Fractran semantics as in STATEMENT.md (first applicable rule; halt iff none applies). Parameters are arbitrary nonnegative integers. Nothing from the earlier session is assumed; the map is re-derived as explicit register transitions.
- **Why it matters:** A proved map turns the 10^11-iteration macro run into a proof that P does not halt within ~7e21 steps, and reduces deciding P to a question about an explicit integer map.
- **First experiment:** Print the run-length-compressed rule sequence of one macro step for several (n, e), read off the loop blocks, then write a symbolic (affine-in-parameters) trace checker with loop induction.
- **Falsified if:** A symbolic case whose trace does not close (a guard not provable, or end state not S(n+1, f)), or any (n, e) where direct simulation disagrees with the map.
- **Stop when:** All macro cases symbolically checked and exhaustively cross-checked for small n, e; or about 60 minutes.
- **Changed since earlier attempts:** Earlier session only compared the map with simulation along the actual run (4,367 iterations); this one checks each rule for general parameters.

## Outcome

The macro map is now 15 parametric cases with explicit rule traces. `verify.py` checks every
case symbolically for all parameter values: affine register forms, with loops checked at
both endpoint iterations. Coverage of all (n, e) and the loop induction step are argued in
prose in RESULT.md. Finite cross-checks: simulation for parameters 0..4, partition of
n, e < 120, and an exact 20,000-step orbit. P halts iff the f-orbit of (1,3) meets
3e = n+2, n ≡ 1 mod 3. It does not halt within 628,669,494 steps. P is not decided.
Reproduce with `python3 problems/fractran_bbf24/verify.py`.

## Next question

Does the backward tree of the halting line under the now-proved map f close up modulo some
m, or does a residue or size invariant keep the orbit of (1,3) off the line?
