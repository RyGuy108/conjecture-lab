# Result: Unordered canonical Ramsey number CR(4,4): lower bound

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Literature recheck 2026-12-19:** see STATEMENT.md and the claim in status.toml, which
supersede the novelty statements below.

**CR(4,4) >= 37**, by an explicit colouring of K_36 with no orderable K_4 and no rainbow K_4
(result.json): the lexicographic blow-up GK_6[GK_6] of the 1-factorization GK_6 of K_6 (35
colours). This is a direct corollary of a known construction, not a new idea: GK_6 is a CR(3,4)
witness (proper, and every K_4 has a pair of opposite edges in one colour), and blowing up a
CR(3,4) witness by itself is the blow-up behind Jiang's lower bound CR(s,t) = Ω((t^3/log t)^{s-2})
(as described in arXiv:2409.11574). It improves the lower bound 26 printed in Table 4 of
arXiv:2511.04364 (Richer's general bound); the printed upper bound is 45. We found no source that
states CR(4,4) >= 37 or any bound above 26, but we do not call it new. No colouring of K_37 was
found; every structured family we tried at n = 37 is unsatisfiable (uncertified SAT answers, see
Dead ends).

Why the blow-up works (verify.py checks it directly in any case): with parts P_1..P_6 (each a copy
of GK_6 on fresh colours) and cross edges coloured by GK_6, a K_4 with one vertex per part is a K_4
of GK_6 (proper and not rainbow, so neither bad); in a K_4 of type 3+1 the lone vertex is a
monochromatic star, but the opposite triangle lies in one part and is rainbow; in types 2+2 and
2+1+1 no vertex has its three edges in one colour, and two cross edges are equal, so they are
neither orderable nor rainbow; a K_4 inside a part is a K_4 of GK_6.

## How it was checked

- `uv run python problems/canonical_ramsey_cr44/verify.py` (exit 0, about 2 s): for each of the
  C(36,4) = 58,905 4-sets (and the 15 of GK_6), all 24 orderings are tested against the definition
  of orderable (colour of v_i v_j, i < j, depends only on v_i) and the six colours are counted for
  rainbow. Exact integer comparisons only.
- Controls: 3 good files (GK_6[GK_6]; GK_6, a 12-vertex SAT witness and a 20-vertex cyclic witness;
  K_4 coloured by its three perfect matchings) and 13 bad ones (GK_6[GK_6] with one inner edge
  recoloured to a cross colour; with one part monochromatic; plus a 37th vertex on 36 fresh colours,
  whose only bad 4-sets are rainbow; single K_4s that are orderable with the star at the last
  vertex, orderable through the middle vertex of the triangle, and rainbow; asymmetric matrix,
  float, bool, zero colour, non-zero diagonal, n mismatch, empty list).
- test_problem.py also checks that search.py's star test (bad iff rainbow, or some vertex has a
  monochromatic star and the opposite triangle is not rainbow) agrees with verify.py's definition
  on 3000 random coloured K_4s, rebuilds result.json exactly, and re-runs two extension SAT checks.
- A separate C checker (cr44check.c, star test) also gives 0 bad 4-sets on GK_6[GK_6].

Tools: python-sat 1.9.dev25 (CaDiCaL 1.5.3 as `cadical153`) in the repo env, and 1.9.dev27 in the
scratch tools venv for most runs below. No Lean challenge; the Lean build is not available on this
machine.

## Review

None yet.

## Dead ends

All SAT answers below are uncertified CaDiCaL output (no DRAT/LRAT proof): computational
evidence, each ruling out only the family named. Scratch logs are kept on the work machine, not in the repo.

- **One-vertex extension of GK_6[GK_6]:** UNSAT (exact model: each of the 36 new edges gets an old
  colour or a new one; 0.4 s; `search.py extend 1`).
- **Drop k vertices of GK_6[GK_6], add k + 1 (exact SAT, `search.py extend k+1 LIST`):** UNSAT for
  every pattern of removed vertices per part, one representative per pattern (GK_6's automorphism
  group PGL(2,5) is 3-transitive on vertices and on parts, so this covers all removal sets touching
  at most three parts with at most three vertices in a part; for larger patterns it is one
  representative), for k = 1 to 6 (for k = 6 all eleven patterns, 13 to 87 s each). This includes removing a whole part (30 + 7, 13 s) and a
  transversal, one vertex per part (30 + 7). Each run took 0.6 to 92 s. Re-adding k (not k + 1) is
  SAT, as it must be.
- **Large-neighbourhood walk** (drop 1 to 3 random vertices of a 36-vertex witness, try to add one
  more than removed, else re-add the same number with random solver phases): 45 steps, every
  36-vertex state had 35 colours and GK_6[GK_6]'s class profile (each vertex: five colour classes
  of size 6 and five of size 1); no 37.
- **Module partitions** (colour-blind SAT; vertices split into parts, all edges between two parts
  in one colour, edges inside parts free, colours may repeat anywhere; `search.py modules`): UNSAT
  at n = 37 for part sizes 6^6+1, 7+6^5, 5^7+2, 6^5+1^7, 6^5+2^3+1, 4^9+1, 7^5+2, 6^5+3+2+2,
  8+6^4+5; UNSAT at n = 35 or 36 for 5^7, 4^9, 3^12, 2^18, 5^6+4+1, 6^5+4+1; SAT for 6^6 and 6^5+5
  (each a few seconds).
- **Cayley colourings** (colour of xy depends only on ±(y - x) in Z_n): SAT for n = 8, 10, 12, 16, 20, UNSAT
  for n = 24, 26, 30, 31, 32, 36, 37.
- **Colourings preserved up to colour permutation by a group** (colour-blind SAT with eq constant on
  orbits of edge pairs; `group_sat.py`): the cyclic group generated by one permutation of cycle
  type 37 (UNSAT; this covers every subgroup of AGL(1,37) containing the translations), 36+1,
  35+1+1, 30+6+1, 24+12+1, 21+14+1+1, 18+18+1, 15+15+7 (all UNSAT, 24 to 101 s); smaller groups (cycle types 9^4+1, 7^5+1+1, 6^6+1) did not run: the eager
  transitivity model (about 5 * 10^7 clauses) exceeded the 6 GB memory cap; Z_n regular on n vertices: SAT for n = 20, 24, 30, 36 and UNSAT for
  26, 28, 32, 34 (the Z_30 and Z_36 witnesses have the class profiles of GK_6[GK_6] minus a
  transversal and of GK_6[GK_6], and neither extends by one vertex); groups on the 6 x 6 grid plus
  one fixed vertex (n = 37): S_5 x S_5 (PGL(2,5) on parts and inside parts), S_5 diagonal, S_5 on
  parts only, S_5 inside parts only, Z_6 x Z_6: all UNSAT. The same S_5 x S_5 model on the
  36-vertex grid alone is SAT (GK_6[GK_6]).
- **Random extension walk from GK_6** (add a vertex by exact SAT with random phases, delete a random
  vertex when stuck; 110 s): never above 17 vertices. Unstructured search is far from 36, as the
  tabu search of arXiv:2511.04364 (which stayed at 25) and the scout's annealing at n = 37 (stalled
  at about 156 bad 4-sets) also suggest.

Heuristic note, not evidence: for t = 3 the known values CR(4,3) - 1 = 5, CR(5,3) - 1 = 10 = 5 * 2
and CR(6,3) - 1 = 25 = 5 * 5 (arXiv:2511.04364; X. Li, arXiv:2608.22350, determines CR(s,3) for all
s) are product values; the analogue for t = 4 would be CR(4,4) = 37.
