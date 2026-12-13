# Result: Cube no-three-in-line: large point sets in the n×n×n grid

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproductions only; no published lower bound was beaten.

- Quadric sets {(x, y, x^2 - e y^2 mod p)} (e a non-square mod p): a(p) >= p^2 for p = 5, 7, 11
  (as in OEIS A399138 and arXiv:2609.25133).
- Session 2026-12-13 (one-flip tabu search `c3l_ls.c`, our own code, no published witness
  used as a seed): explicit sets reproducing a(5) >= 40, a(6) >= 64 (the exact values) and the
  published lower bounds a(8) >= 94, a(9) >= 116, a(10) >= 138, a(11) >= 164
  (arXiv:2609.25133, Table 2). They are in found/ and result.json. Not new.
- n = 7: best found 73, below the current record a(7) >= 74 (OEIS comment by Zihan Zhuang,
  Dec 2026; Nishida, arXiv:2612.00585, Prop. 5, per MathWorld). Not recorded as a witness.

## How it was checked

`python3 problems/cube_no_three_in_line/search.py --record` writes result.json from the quadric
construction and every file in found/; `python3 problems/cube_no_three_in_line/verify.py`
(exit 0, about 1 s) checks every triple's cross product with plain ints for all 9 witnesses.
Controls: 2 good, 5 bad (unchanged; the record format did not change).

Witness commands (gcc 13 -O2, one core, `c3l_ls n seed seconds out [options]`; the run stops on
wall time, so the step count and the exact set can differ between machines; the default
options are `-w 3 2 -t 10 -k 200000 4`):

| witness | command | time to the size |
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

- x^2 + y^2 is isotropic mod 5 (p = 1 mod 4), so its p = 5 graph has collinear triples; a
  non-square e is needed. No record search for n = 7..11 was run this session.
- Session 2026-12-13, one-flip tabu search `c3l_ls.c` on E = WN * sum_L max(0, cnt_L - 2)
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

