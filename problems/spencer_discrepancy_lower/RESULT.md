# Result: Spencer discrepancy constant (Tao C_10c): lower bound from small matrices

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproduction, not new: C_10c >= 5/sqrt(8) ~ 1.767767 from the 8 x 8 matrix over {-1,0,1}
whose rows are the [7,4] Hamming codewords with first bit 0 (plus a zero column), the
construction of [H2026] (Huang et al., "Épi", arXiv:2610.24944; page 10c of Tao's list),
rebuilt here and re-checked exactly over all 2^7 sign classes by verify.py (`result.json`).
Our own searches also re-found the values 4/sqrt 6, 5/sqrt 8 (a different 8 x 8 ternary matrix,
`controls/verify/good/anneal8.json`), 5/3 and 7/sqrt 17 (our own 17 x 17 sign matrix,
`controls/verify/good/tabu17.json`), all at most the record.

No matrix beating 5/sqrt 8 was found in the cases below (see Dead ends).

## How it was checked

- `uv run python problems/spencer_discrepancy_lower/verify.py` (result.json) and every control:
  verify.py builds nothing from search code; it walks all 2^(n-1) sign vectors with x_1 = +1 by
  a Gray code in Python ints, checks entries |a_ij| <= denominator, squareness, the claimed
  disc as a Fraction, and the comparison disc^2 * n0 vs d0^2 * n. Controls: 5 good (Hamming 8,
  Hamming 8 halved, annealed 8 x 8, tabu 17 x 17, the 2 x 2 example of Bandeira), 8 bad
  (wrong disc, claim to beat the record, entry outside [-1,1], float entry, non-square,
  truncated, one entry zeroed (true disc 4), wrong denominator).
- `uv run pytest problems/spencer_discrepancy_lower`: controls; verify.py and the C evaluator
  agree with a plain brute force on 40 random matrices (n <= 8, entries in [-2,2]); the tabu
  search re-finds disc 4 at n = 6 and disc 5 at n = 9.
- gcc (system), Python 3 from the repo's uv environment.

## Review

None yet (status partial; a reproduction needs no receipt).

## Dead ends

Session 2026-12-13-anneal-n13-20. Search: `disc_sa.c` (simulated annealing on single entries,
and `--tabu`: pick an uncovered sign class x, try single-entry changes that make some row cover
x, take the best non-tabu one; energy = sign classes x, up to sign, with every row below the
target). One core, 300 s per case, tenure 10, seed 11, random restarts every 400000 steps.
A case (n, q, T) asks for entries in (1/q)Z with disc >= T/q; each would beat 5/sqrt 8.

| n | q | target disc | sign classes 2^(n-1) | least uncovered reached |
| --- | --- | --- | --- | --- |
| 13 | 2 | 13/2 | 4096 | 495 (3 restarts) |
| 13 | 4 | 13/2 | 4096 | 469 (3 restarts) |
| 14 | 1 | 7 | 8192 | 836 (3 restarts) |
| 14 | 2 | 7 | 8192 | 829 (2 restarts) |
| 15 | 1 | 7 | 16384 | 281 (1 restart) |
| 15 | 2 | 7 | 16384 | 413 (1 restart) |
| 18 | 1 | 8 | 131072 | 4136 (1 restart) |
| 19 | 1 | 8 | 262144 | 8424 (1 restart) |
| 20 | 1 | 8 | 524288 | 4215 (1 restart) |

Calibration: simulated annealing found disc 4 (n = 6), 5 (n = 8), 5 (n = 9) in under a second;
at n = 17, target 7 (the L2026 value), annealing stalled at 345..816 uncovered in 150..300 s
(temperature scale matters: deltas are hundreds), while the tabu search found it in 14 s.
So the tabu search is the stronger tool; it does not reliably solve the tight n = 8 case
(a perfect covering), which annealing does.

Second calibration: tabu at n = 16, target 7 (7/4, the value page 10c derives from Kéri's
K(15,4) <= 32 as a covering-code candidate, not a recorded certificate) reached 473 uncovered
classes in 300 s and no hit. So at n >= 15 this tool cannot even reach a value believed
attainable, and the n >= 15 rows say nothing about existence: they are "no example found by
this search", nothing more.

Reading: the 13 <= n <= 14 cases stay at about 10% of sign classes uncovered, far from a hit,
consistent with the tight counting there (rows of full support cover at most about 1.2 to 1.3
times 2^n sign vectors in total). For n >= 15 a stronger covering-code method is needed
(e.g. codes with a prescribed automorphism group, matrix-method constructions as in the
covering-code literature, or exact ILP on orbits), started from the known K(15,4) <= 32 and
K(17,5) <= 32 codes.
