# Session: size-at-fixed-depth (2026-12-13)

Problem: [Sorting networks: new depth or size records for 18 to 40 channels](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Written after the fact for the first probe (05:20-06:30 UTC); the later sweep (07:15-07:45 UTC)
followed this contract as written then in the working notes.

- **Question:** can any table network for 18 ≤ n ≤ 29 lose a comparator by re-solving only
  its last L layers (L = 4, 5, and L = 6 for the 28-channel depth-13 network), keeping its
  depth? That would be a new (size, depth) pair in Dobbelaere's table.
- **Hypotheses:** the first depth - L layers are kept exactly; the suffix has L layers and at
  most (its current size - 1) comparators; last layer (i, i+1) only, and with `--tail2` the
  one before (i, i+1), (i, i+2) only (search restrictions).
- **Why it matters:** Wang's 13-layer networks for 27 and 28 (152 and 159 comparators) are
  recent and may not be size-optimised.
- **First experiment:** `sn redund` on every table network for 18 ≤ n ≤ 32, then
  `suffix_sat.py` / `sweep.sh` per network.
- **Falsified if:** every instance is UNSAT.
- **Stop when:** a network is found and verified, or after all listed instances.
- **Changed since earlier attempts:** first attempt in this lab.

## Outcome

No improvement. (1) No table network for 18 ≤ n ≤ 32 (30 networks, table commit df96b3b of
2026-12-12) has a redundant comparator (`sn redund`). (2) UNSAT with one comparator fewer in
the last L layers, CaDiCaL 1.9.5:
- `suffix_sat.py` (last layer adjacent only): 26/141/13, 27/152/13, 28/159/13 at L = 5
  (41-87 s each); 28/159/13 at L = 6 with ≤ 64 comparators (1299 s; 663 prefix outputs).
- `sweep.sh` (`--tail2`), L = 4 and 5, each under 5 minutes: 18/78/11, 19/87/11, 20/93/11,
  21/100/12, 22/107/12, 22/106/13, 23/116/12, 23/115/13, 24/122/12, 24/120/13, 25/131/13,
  26/139/14, 27/148/14, 29/165/14.
These are solver answers without proofs (computational evidence only), and the `--tail2`
ones only cover the restricted suffixes.

## Next question

Does changing the prefix (not only the suffix) help: re-solve layers 6 to 13 of the
28-channel depth-13 network with a size bound, starting from Wang's 5-layer prefix?
