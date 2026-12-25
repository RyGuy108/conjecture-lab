# Session: least-order (2026-12-24)

Problem: [Smallest claw-free subcubic graphs with no (1,1,3,3,4)-packing colouring](../STATEMENT.md). Account B. Written up at the end of the day from work done in several cut-off sittings.

## Contract

- **Question:** is there a connected claw-free subcubic graph on 13 to 35 vertices without a (1,1,3,3,4)-packing colouring, and which are there on 36?
- **Hypotheses:** simple, connected, maximum degree at most 3 (smaller degrees allowed), no induced K_{1,3}; classes V_1..V_5, empty ones allowed, distances in G greater than 1, 1, 3, 3, 4.
- **Why it matters:** the least order is asked for in Section 6 of arXiv:2610.33803; 36 is an upper bound there.
- **First experiment:** compare the profiles of the colourings of short strings of path vertices, triangles and diamonds, to see which strings can be shortened.
- **Falsified if:** a graph on 13 to 35 vertices without a colouring turns up in any of the programs.
- **Stop when:** the finite check left by the shortening is done and a program without the shortening agrees as far as it goes.
- **Changed since earlier attempts:** first attempt.

## Outcome

No such graph on 13 to 35 vertices and exactly four on 36, by a written proof with a finite check (PROOF.md, verify.py); not reviewed. RESULT.md has the commands. The direct program without the shortening of strings
was completed to order 32.

## Next question

Does PROOF.md hold when read by a person or another model? Weakest steps: Lemma 2 (iii) and the treatment of loops in Lemma 7.
