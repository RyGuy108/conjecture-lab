# Session: nonregular-blocks (2026-12-21)

Problem: [Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** does OA(80; 5 * 2^12; 3) exist with each 16-run block an arbitrary OA(16; 2^12; 2) (any projection of the five Hadamard matrices of order 16, not only regular designs)? Same question for OA(72; 3 * 2^13; 3) (24-run blocks) and OA(96; 3 * 2^17; 3) (32-run blocks).
- **Hypotheses:** split by the g-level factor, the array exists iff there are g strength-2 two-level blocks of N/g runs whose J3 values (sum of +-1 triple products) cancel over the blocks for every triple of the a two-level columns. Blocks are taken as signed column subsets of saturated OA(N/g; 2^(N/g - 1); 2) from a finite pool; this is a sufficient, not exhaustive, class.
- **Why it matters:** any zero-cost state gives an explicit array beating a row (80: 12 > 11 here, > 10 published; 72: 13 > 12; 96: 17 > 16). Regular-block SAT for 80/12 ran 40 min per case without an answer; nonregular blocks have J3 = +-8 entries, a larger space.
- **First experiment:** tabu search (jsearch.c) over block designs, column assignments and signs minimising sum over triples of (sum of J3)^2; first reproduce a = 10, 11 at 80 runs and the known a = 12 (72) and 16 (96).
- **Falsified if:** the search fails to reproduce the known values quickly (then it is too weak to say anything), or stalls at a positive cost for the targets within the time budget (route not settled, nothing claimed).
- **Stop when:** a zero-cost state is verified, or about 45 minutes of total search compute (one process, nice 10) are used.
- **Changed since earlier attempts:** earlier rounds used only regular blocks (SAT for 80 runs, local search for 96 runs). This session allows nonregular blocks from all Hadamard classes of order 16 and Paley/Kronecker/Sylvester classes of order 24 and 32.

## Outcome

- Found OA(80; 5 · 2^12; 3) (new; published best 10), not by the planned non-regular route
  but by an exhaustive one-column extension of the repo's 11-column array:
  `python3 problems/mixed_oa_strength3/tabu/extend.py problems/mixed_oa_strength3/blocks.json 1 2`
  ("a = 12: 2 extensions" (one up to complementing the new column), "a = 13: 0"). Recorded
  as the third entry of blocks.json / result.json; `verify.py` exits 0.
- Non-regular blocks (tabu.c with pools from gen_pool.py): the tabu search is too weak here
  (no a = 10 with the mixed pool in 60 s, while regular-only finds it in 4 s), so nothing is
  learnt about non-regular blocks.
- a = 13 at 80 runs: lns.c neighbourhoods (r <= 5 around the 12-column array, r = 4 around 25
  other 12-column solutions): none. 96 runs, a = 17, regular blocks: lns r = 1, 2 from the
  three-copies-of-the-odd-weight-cap solution: none. 72 runs: not searched. Details and run
  times in RESULT.md, Dead ends.

## Next question

Is there an OA(80; 5 · 2^13; 3) from regular blocks? A SAT run (python-sat, needs Ryan's
environment) with block 0 fixed to the complement of {1, 2} (all 2-sets of PG(3, 2) are
equivalent under GL(4, 2), so this is one case) would settle it within the regular class.
