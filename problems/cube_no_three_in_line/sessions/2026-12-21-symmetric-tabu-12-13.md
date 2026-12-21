# Session: symmetric-tabu-12-13 (2026-12-21)

Problem: [Cube no-three-in-line: large point sets in the n×n×n grid](../STATEMENT.md). One bounded
session of about 30 minutes, run while expanding the paper draft.

## Contract

- **Question:** Does the order-12 symmetric tabu search (`c3l_ls.c`, S3 axis permutations plus the
  central inversion), which reproduced the published bounds for n = 9, 10, 11, beat the 179 and
  205 sets at n = 12 and 13 that noline_ls.c found without symmetry?
- **Hypotheses:** as in 2026-12-13-tabu-records.md.
- **Why it matters:** larger explicit witnesses raise the new lower bounds for a(12) and a(13).
- **First experiment:** `./c3l_ls n seed seconds out.txt -t 5 -g 120/000 -g 102/000 -g 012/111`,
  seeds 1 to 4, then plain runs (no group) started from the best symmetric set.
- **Falsified if:** no run beats 179 / 205.
- **Stop when:** about 30 minutes of wall time with at most 4 runs at once.
- **Changed since earlier attempts:** first symmetric runs at n = 12 and 13 (earlier n = 12, 13
  runs used noline_ls.c with no symmetry).

## Outcome

a(12) >= 194 and a(13) >= 222 (were 179 and 205). gcc -O2, 4-core Linux box, 12 runs from 02:28 to
02:51 UTC, about 5,400 core-seconds:

| n | seeds (symmetric, 420 to 480 s each) | best | time to best (s) |
| --- | --- | --- | --- |
| 12 | 1, 2, 3, 4 | 194 (all four; the same set) | 1.9, 22.2, 97.9, 258.7 |
| 13 | 1, 4 | 222 (the same set) | 127.5, 154.7 |
| 13 | 2, 3 | 218 (two different sets) | 254.5, 148.0 |

Plain runs started from the 194 and the 222 (`-t 5` 450 s, and `-t 10 -k 50000 8` 420 s, two per
n) found nothing larger. Both sets are invariant under the order-12 group (20 and 22 orbits).
Witnesses: data/tabu_n12_k194.txt, data/tabu_n13_k222.txt, recorded in result.json by
`search.py --record`.

Checks: verify.py accepts both (all triples, integer cross products). Independently, a separate
line-enumeration checker (every primitive direction, at most 2 points per line) and the paper's
standalone ancillary checker accept both and reject corrupted copies. Literature check on
2026-12-21: OEIS A399138 lists bounds only up to n = 11; nothing found for n = 12, 13 above
164 and 169 on arXiv or Zenodo.

## Next question

Is 194 the largest set invariant under this group at n = 12 (182 orbits; an exact search over
orbits may be feasible)? Do other groups (e.g. the full 48-element cube group, or the cyclic group
alone) do better at n = 12, 13?
