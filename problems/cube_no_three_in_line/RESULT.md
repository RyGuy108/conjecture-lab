# Result: Cube no-three-in-line: large point sets in the n×n×n grid

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Session 2026-12-13 (local search, sessions/2026-12-13-local-search-7-10.md):

- **New (easy) bounds:** a(13) >= 205 (cited: a(13) >= 169 = 13^2, arXiv:2609.25133 Prop. 3.1) and
  a(12) >= 179 (no stated bound found; a(11) >= 164 gives a(12) >= 164). These n were simply
  not searched in the literature; the margin says little about difficulty.
- **Reproduction:** a(8) >= 94, matching arXiv:2609.25133 Table 2 (not beaten).
- **Not reached:** n = 7 best 73 (cited 74, OEIS A399138 comment by Zhuang); n = 8 no 95.

Earlier session:

Reproduction only: the quadric sets {(x, y, x^2 - e y^2 mod p)} (e a non-square mod p) give
p^2 points with no three collinear for p = 5, 7, 11 (a(p) >= p^2, as in OEIS A399138 and
arXiv:2609.25133). These are far below the published bounds a(5) = 40, a(7) >= 73,
a(11) >= 164. No new bound; status stays open.

## How it was checked

All six recorded sets (quadric p = 5, 7, 11; local search n = 8, 12, 13 from data/ls_*.txt) pass
`python3 problems/cube_no_three_in_line/verify.py` (exit 0, 1.2 s, all C(k,3) triples, plain ints).
Local-search sets come from noline_ls.c (gcc -O2; run via `search.py --ls ...`), one core, ulimit -v 4000000.
Runs are time-limited, so reruns may stop at a different step:

| n | command (`search.py --ls` args) | result |
| --- | --- | --- |
| 12 | `12 160 3 300 out` | 179 (min 1 collinear triple at 180) |
| 13 | `13 185 4 360 out` | 205 (min 1 at 206) |
| 8 | `8 85 2 300 out`, then `ILS=1` with `8 200 5 300 out2 <best 91 set>` | 91, then 94 at 76 s |
| 8 | `8 95 6 300 out3 <94 set>` (tabu at K = 95) | no 95; min 1 collinear triple |
| 7 | `7 66 1 300 out`, then `ILS=1 7 200 7 240` from the 72 | 72, then 73 |

New bad control: n13_one_replaced_collinear.json (205-set with one point swapped onto a line).

Earlier session:

`python3 problems/cube_no_three_in_line/search.py --record` writes result.json;
`python3 problems/cube_no_three_in_line/verify.py` (exit 0, < 1 s) checks every triple's cross
product with plain ints. Controls: 2 good (p = 5 with x^2 + 2y^2, p = 7), 5 bad (one collinear
triple, out of range, duplicate, float, wrong size).

## Review

None yet.

## Dead ends

- Symmetric orbit search (GENS = r2, c3, inv, r4, r2+sw), n = 8, 100 s each: 88-90, below plain tabu+ILS.
- n = 7: tabu 300 s + ILS 240 s stop at 73 < 74. n = 8: tabu at K = 95 for 300 s from the 94 never valid.

- x^2 + y^2 is isotropic mod 5 (p = 1 mod 4), so its p = 5 graph has collinear triples; a
  non-square e is needed. No record search for n = 7..11 was run this session.
