# Result: Small ordered Ramsey numbers of cliques and monotone cycles versus alternating paths

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

New lower bound R_ord(K_4, P_7^alt) >= 23: `result.json` holds a red/blue colouring of
ordered K_22 (vertices 1..22, red edges listed, all other edges blue) with no red K_4 and no
blue P_7^alt. Table 15 of arXiv:2604.16188 gives >= 22 and Conjecture 4.22 predicts exactly
23, so this matches the conjecture; the upper bound R_ord(K_4, P_7^alt) <= 23 is not shown.
No other entry is settled here (see below).

## How it was checked

- `uv run python problems/ordered_ramsey_alt_paths/verify.py`: brute force over all
  C(22,4) 4-subsets (red K_4) and all C(22,7) increasing 7-tuples (blue P_7^alt, pattern
  1, 7, 2, 6, 3, 5, 4) with integers only; independent of search.py. Good controls:
  colourings reproducing published Table 15 values (K_3 vs P_7^alt on 14 vertices, K_4 vs
  P_5^alt on 14, K_4 vs P_6^alt on 18, K_3 vs P_6^alt on 12). Bad controls: one red edge
  turned blue, one blue edge turned red (red K_4 appears), the same colouring with the vertex
  order reversed (has a blue P_7^alt, so reversal is not a symmetry), an edge out of range, a
  duplicate edge, a claim one too strong, n = 23, a float, an empty list.
- Search: `search.py 4 7 22 dp kissat404` (Kissat 4.0.4 through python-sat 1.9.dev27, dp
  encoding described in search.py; 955 variables, 13,110 clauses), SAT in 52 s on one shared
  core, 2026-12-13. CaDiCaL 1.9.5 on the same CNF did not finish in 120 s.
- Controls reproduced with the dp encoding and CaDiCaL 1.9.5 (all match Table 15):
  K_3 row 5, 8, 10, 13, 15 (b = 3..7), K_4 row 7, 11, 15 (b = 3..5), K_5 vs P_3^alt = 9
  (SAT at N - 1 and UNSAT at N for each; UNSAT here is solver output only, no certificate).
  K_5 vs P_4^alt at N = 15 did not finish in 300 s.

## Review

No review yet.

## Dead ends

(filled in below as the work goes)
