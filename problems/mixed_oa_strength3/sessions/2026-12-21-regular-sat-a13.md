# Session: regular-sat-a13 (2026-12-21)

Problem: [Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** does OA(80; 5 * 2^13; 3) exist with every 16-run block a regular design
  (block b, column c is <u, v_bc> + e_bc for distinct nonzero v_bc in F_2^4)? If yes, a = 14
  in the same class. Optionally OA(96; 3 * 2^17; 3) with regular 32-run blocks.
- **Hypotheses:** the block criterion of STATEMENT.md (strength 3 iff for each triple of
  two-level columns the signed line occurrences cancel over the g blocks). Symmetry breaking,
  each step WLOG: (i) block 0's point set is the complement of {1, 2} (all 2-sets of PG(3, 2)
  are one GL(4, 2) orbit; for a = 14 the complement of {1}), columns in increasing point order
  (column permutation); (ii) block 0 all signs + (complement columns); (iii) each block b >= 1
  in "first-appearance echelon form": the v_bc in column order are either in the span of the
  unit vectors met so far or the next unit vector (GL(4, 2) acting on block b alone; one
  representative per orbit); (iv) in each block b >= 1 the columns carrying a newly met unit
  vector have sign + (translation u -> u + w of block b's rows); (v) blocks 1..4 in
  non-decreasing lexicographic order of their vector sequences (block permutation).
- **Why it matters:** SAT gives an explicit OA(80; 5 * 2^13; 3), a new record (best here 12,
  published 10). UNSAT settles a = 13 only within the regular-block class, as computational
  evidence (CaDiCaL 1.7.3; an LRAT proof checked by this repo's lrat_check.c is still not an
  established checker).
- **First experiment:** encode in DIMACS (own encoder, no pysat), check the encoding on
  controls: a = 12 with block 0 = complement of {1, 2, 3} must be SAT and its model must expand
  to an array verify.py accepts; the known 12-column solution, put into canonical form, must
  satisfy the CNF as fixed units. Then a = 13, CaDiCaL 1.7.3 under nice and timeout.
- **Falsified if:** controls fail (encoding wrong), or the a = 13 run ends without an answer
  in the time limit (route not settled; nothing claimed).
- **Stop when:** a = 13 answered (then a = 14), or about 75 minutes of solver time used.
- **Changed since earlier attempts:** round 4 ran the pysat encoding with only block 0 fixed
  (a = 12, 40 min per case, no answer). New here: per-block GL(4, 2) and translation
  normal forms for blocks 1..4, block-order lex constraints, a direct clause encoding of the
  cancellation condition (no cardinality network), and a = 13 instead of 12.

## Outcome

- Answered: no OA(80; 5 · 2^13; 3) has five regular 16-run blocks. Proof by counting
  (`python3 problems/mixed_oa_strength3/regular_bound.py`, under 1 s): every pair of columns
  must have its sum point missing from an odd number of blocks, a 13-column block has only 12
  such pairs, and 5 · 12 < 78. So 12 is the maximum within the regular-block class, and the
  recorded 12-column array is optimal there. a = 14 is therefore excluded as well (no run needed).
- Solver agrees: `sat/regular_sat.py encode 5 4 13 1,2 a13.cnf` and CaDiCaL 1.7.3 return UNSAT
  in 214 s (236 s with a text LRAT proof, 1.56 GB, accepted in 25 s by the repo's own
  `sat/lrat_check.c`; evidence only, no established checker).
- Encoder controls: a = 12 (block 0 the complement of the line {1, 2, 3}) SAT in 5 s, decoded
  array accepted by verify.py and not extendable to 13 (`tabu/extend.py`); the recorded
  12-column array satisfies the CNF by unit propagation; small cases agree with the bound.
- 96 runs, 3 · 2^17, three regular 32-run blocks (with pair-parity clauses): two CaDiCaL runs of
  30 and 25 minutes, no answer. The lemma allows a <= 23 there. 72 runs not touched.
- Compute: about 67 minutes of solver time in total (two processes at most, nice 10).

## Next question

Does an OA(80; 5 · 2^13; 3) exist with at least one non-regular 16-run block? The counting
argument uses J3 in {0, ±16}; non-regular blocks have J3 = ±8 entries, so a SAT model of the
general array (or of blocks drawn from the five Hadamard classes of order 16) is the next step.
