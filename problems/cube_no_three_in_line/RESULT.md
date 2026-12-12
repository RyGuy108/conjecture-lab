# Result: Cube no-three-in-line: large point sets in the n×n×n grid

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproduction only: the quadric sets {(x, y, x^2 - e y^2 mod p)} (e a non-square mod p) give
p^2 points with no three collinear for p = 5, 7, 11 (a(p) >= p^2, as in OEIS A399138 and
arXiv:2609.25133). These are far below the published bounds a(5) = 40, a(7) >= 73,
a(11) >= 164. No new bound; status stays open.

## How it was checked

`python3 problems/cube_no_three_in_line/search.py --record` writes result.json;
`python3 problems/cube_no_three_in_line/verify.py` (exit 0, < 1 s) checks every triple's cross
product with plain ints. Controls: 2 good (p = 5 with x^2 + 2y^2, p = 7), 5 bad (one collinear
triple, out of range, duplicate, float, wrong size).

## Review

None yet.

## Dead ends

- x^2 + y^2 is isotropic mod 5 (p = 1 mod 4), so its p = 5 graph has collinear triples; a
  non-square e is needed. No record search for n = 7..11 was run this session.
