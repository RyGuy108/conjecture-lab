# Result: Cube no-three-in-line: large point sets in the n×n×n grid

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Round 4, session 2026-12-21 (sessions/2026-12-21-sym-tabu-12-18.md), c3l_ls.c under the order-12
group S3 x central inversion (`-g 120/000 -g 102/000 -g 012/111`), run after the 194 / 222 sets:

- **New (easy) bounds:** a(14) >= 242, a(15) >= 266, a(16) >= 296, a(17) >= 314, a(18) >= 344
  (data/tabu_n14..18_k*.txt). The 2026-12-21 literature check (STATEMENT.md) found no stated
  bound for n in 14..18 except a(17) >= 289 (p^2, arXiv:2609.25133 Prop. 3.1) and monotonicity.
  These n had simply not been searched; at n >= 14 every run stopped improving after about 55 s
  and a/n^2 falls to 1.06 at n = 18, so the bounds are surely far from optimal.
- The same session reproduced the 194-point set at n = 12 exactly and found 218 at n = 13
  (seed 4), below the 222 recorded above, so 218 is not kept.
- Side finding: a(9) >= 117 (Usta, Zenodo 25362645, 18 Dec 2026) beats the 116 reproduced here.
- Commands (gcc -O2, one core): `c3l_ls <n> <seed> <secs> out -t 5 -g 120/000 -g 102/000 -g 012/111`
  with (n, seed, secs) = (14, 1, 45), (15, 1, 240), (16, 2, 45), (17, 1, 60), (18, 1, 30); the
  n = 18 set is the first best at step 1825 and is deterministic for that seed.

Session 2026-12-21 (symmetric tabu, sessions/2026-12-21-symmetric-tabu-12-13.md):

- **New bounds:** a(12) >= 194 and a(13) >= 222, from `c3l_ls.c` with the order-12 group (axis
  permutations plus central inversion). These replace the 179 and 205 sets below (kept in
  result.json). Witnesses data/tabu_n12_k194.txt and data/tabu_n13_k222.txt; verify.py passes.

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

Account B (session 2026-12-13, sessions/2026-12-13-tabu-records.md; worked in parallel with
account A's round above and merged after it):

Reproductions only; no published lower bound was beaten.

- Session 2026-12-13 (one-flip tabu search `c3l_ls.c`, our own code, no published witness
  used as a seed): explicit sets reproducing a(5) >= 40, a(6) >= 64 (the exact values) and the
  published lower bounds a(8) >= 94, a(9) >= 116, a(10) >= 138, a(11) >= 164
  (arXiv:2609.25133, Table 2). They are in data/tabu_n*_k*.txt and result.json. Not new.
- n = 7: best found 73, below the current record a(7) >= 74 (OEIS comment by Zihan Zhuang,
  Dec 2026; Nishida, arXiv:2612.00585, Prop. 5, per MathWorld). Not recorded as a witness.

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

Account B (session 2026-12-13-tabu-records):

`python3 problems/cube_no_three_in_line/search.py --record` writes result.json from the quadric
construction and every file in data/ (account A's ls_*.txt and account B's tabu_*.txt; B's sets
were first saved as found/n<n>_<size>.txt and renamed on merging with account A's round);
`python3 problems/cube_no_three_in_line/verify.py` (exit 0) checks every triple's cross product
with plain ints for all 12 witnesses. Account B added no controls (the record format did not
change).

Witness commands (gcc 13 -O2, one core, `c3l_ls n seed seconds out [options]`, run via
`search.py --tabu n seed seconds out [options]`; the run stops on
wall time, so the step count and the exact set can differ between machines; the default
options are `-w 3 2 -t 10 -k 200000 4`):

| witness (data/tabu_...) | command | time to the size |
| --- | --- | --- |
| n5_40 | `c3l_ls 5 1 20 out -s 40` | < 0.1 s |
| n6_64 | `c3l_ls 6 1 60 out -s 64` | < 0.1 s |
| n8_94 | `c3l_ls 8 1 60 out -t 5` | < 60 s |
| n9_116 | `c3l_ls 9 1 60 out -t 5 -g 120/000 -g 102/000 -g 012/111` | < 60 s |
| n10_138 | `c3l_ls 10 1 60 out -t 5 -g 120/000 -g 102/000 -g 012/111` | < 60 s |
| n11_164 | `c3l_ls 11 1 60 out -t 5 -g 120/000 -g 102/000 -g 012/111` | < 60 s |

The group `-g 120/000 -g 102/000 -g 012/111` is all coordinate permutations together with the
central inversion x -> n-1-x (order 12). The n = 11 set has layer counts
18, 19, 16, 12, 11, 12, 11, 12, 16, 19, 18 along every axis (dense near the faces).

## Review

None yet.

## Dead ends

- Round 4 (2026-12-21, c3l_ls.c, -t 5 unless stated): n = 14 (35-45 s each): seeds 2, 3: 236, 242;
  weights 1/1: 242, 2/1: 218; tenure 3: 230, 10: 236; kick 30000/6: 242; groups C3 x inversion
  230, S3 234, D3 230, D4h 216, Th 224, Oh 224. n = 15 seeds 1-3: 266, 266, 260; n = 16 seeds
  1-3: 290, 296, 296. n = 12 from the 194 set (90-150 s, two groups): no gain.

- Symmetric orbit search (GENS = r2, c3, inv, r4, r2+sw), n = 8, 100 s each: 88-90, below plain tabu+ILS.
- n = 7: tabu 300 s + ILS 240 s stop at 73 < 74. n = 8: tabu at K = 95 for 300 s from the 94 never valid.

- x^2 + y^2 is isotropic mod 5 (p = 1 mod 4), so its p = 5 graph has collinear triples; a
  non-square e is needed. No record search for n = 7..11 was run this session.
- Account B, session 2026-12-13, one-flip tabu search `c3l_ls.c` on E = WN * sum_L max(0, cnt_L - 2)
  minus WD * |S| over orbits of a symmetry group (all runs one core, 40-150 s unless stated; run
  logs under /home/claude/runs/cube-three/, not committed):
  - No symmetry: n = 7: 73 (240 s, 480 s); n = 8: 91-94 (tenure 2-50, weights 1/1, 2/1, 3/2,
    5/4; tenure about 5 best); n = 9: 112-114; n = 10: 134; n = 11: 158.
  - Groups (cyclic axis rotation C3; C3 x inversion; S3 permutations; S3 with odd
    permutations times inversion; S3 x inversion; swap x<->y; swap with inversion; swap with z
    flip; rotations by pi and pi/2 about an axis; D2): n = 7 at most 73; n = 8 at most 94;
    n = 9 at most 116 (reached by C3, C3 x inversion, S3, S3 x inversion and others);
    n = 10 at most 138 (C3 x inversion, S3, S3 x inversion); n = 11 at most 164 (S3 x
    inversion and S3 with odd permutations times inversion). Every n = 8..11 run stopped
    exactly at the published bound, which suggests those bounds are the optima of the
    small-group classes, or close to the reach of this search.
  - Symmetry breaking at n = 11: six 90 s runs started from the 164-point S3 x inversion set
    (no symmetry with tenure 5 and 10, with larger kicks; inversion only; swap with
    inversion; C3 only) found nothing above 164.
