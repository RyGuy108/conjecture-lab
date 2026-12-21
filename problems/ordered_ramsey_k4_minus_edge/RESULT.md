# Result: Ordered Ramsey numbers of the orderings of K4 minus an edge

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

All six orderings of K_4 minus an edge are determined, with explicit colourings for the lower
bounds and LRAT-checked SAT refutations for the upper bounds (D<ab> = all pairs of 1 < 2 < 3 < 4
except {a, b}):

| Ordering | Value | arXiv:2511.04364 Table 6 | Overman et al. (AJC 2024) Table 1 |
| --- | --- | --- | --- |
| D12, D34 | 12 | 12 | 12, 12 |
| D13, D24 | **14** | [14, 17] | 15 (D13, wrong), 14 (D24) |
| D14 | **15** | [15, 16] | 15 |
| D23 | **13** | [13, 14] | 13 |

So the three K_4^- cells that arXiv:2511.04364 leaves open are closed, at the lower ends of its
intervals. Against Overman et al.: their D23, D24 and D14 values are confirmed with certificates,
and their D13 entry (15) is wrong; it contradicts reflection (D13 and D24 are mirror images) and
their own Theorem 3.5, whose proof is for D13 and gives at most 14.

Off-diagonal, recorded only as one lower bound: a colouring of the ordered K_14 with no red D13
and no blue D14 (result.json), so R_ord(D13, D14) >= 15, where Overman et al.'s Table 1 prints
14 for the pair (1-3, 1-4). The rest of their off-diagonal table is not checked here.

## How it was checked

- `python3 problems/ordered_ramsey_k4_minus_edge/verify.py` (under 1 s): each colouring in
  result.json (D12, D34 on K_11; D23 on K_12; D13, D24 on K_13; D14 on K_14; the (D13, D14)
  colouring on K_14) is checked over every 4-subset for a red copy of H1 or a blue copy of H2.
  Controls: 2 good, 11 bad (one-edge flip, claim one too strong, K_14 colouring claimed for
  K_15, D13 colouring relabelled D12, off-diagonal roles swapped, duplicate / out-of-range /
  reversed edges, empty list, float, truncated file).
- `python3 problems/ordered_ramsey_k4_minus_edge/verify_unsat.py` (about 3 s): rebuilds, with
  its own code, every refuted CNF (one per class for D12, D34, D23, D13, D24 at N = 12, 12, 13,
  14, 14; 64 cubes for D14 at N = 15) and checks its SHA-256 against unsat.json, and checks that
  the D14 cubes are exactly the 64 sign patterns of the six split edges. With
  `K4E_LRAT_DIR=DIR` it also checks the size and SHA-256 of each proof file
  `<ordering>_N<n>_c<m>.lrat` found in DIR. Controls: 2 good, 9 bad.
- Why the CNFs prove the upper bounds is spelled out in verify_unsat.py's docstring (the only
  symmetry used is the colour swap, by the unit clause x(1, 2) red; the cubes cover every
  colouring of the split edges).
- Proofs: CaDiCaL 1.7.3 (Ubuntu package cadical 1.7.4-1), `cadical -q --lrat=true
  --binary=false F.cnf F.lrat`, on CNFs written by `search.py cnf` and `search.py cubes`
  (byte-identical to verify_unsat.py's rebuild). 69 text LRAT files, 2,260,144,153 bytes in
  total (D14 cubes 2.2 GB, the largest 199 MB), kept outside the repo; rebuilding them takes
  about 10 minutes of solver time. Every file was accepted by lrat_check.c (gcc -O2) and by
  check_lrat.py, both copied unchanged from problems/ordered_ramsey_five_vertex (they are this
  repo's own checkers, not drat-trim or cake_lpr, which were not run here).
- `python3 -m pytest problems/ordered_ramsey_k4_minus_edge` (13 tests, about 7 s): the two CNF
  builders agree byte for byte, the search reproduces D12, D34 and D23 end to end, the D13
  witness reflects to a D24 witness, and both verify scripts accept the records.
- Tools: python-sat 1.9.dev27 (CaDiCaL 1.9.5) for the colourings; gcc 13; one 4-core cloud
  machine.

## Review

None yet.

## Dead ends

- D14 at N = 15 as one CNF: UNSAT after about 25 minutes of CaDiCaL 1.7.3 without a proof; the
  64-cube split above was about 3.5 times faster in total and gave small proofs.
- Counting D14 colourings to try one-vertex extensions instead: more than 200,000 colourings of
  K_13 with {1, 2} red, so that route was dropped.
- Off-diagonal screen (60 to 120 s per CNF, uncertified, evidence only): (D12, D13) = 14,
  (D12, D14) = 14 and (D13, D23) = 14 (Overman et al. print 14, 14 and 15); (D12, D23) >= 13,
  (D12, D24) >= 14, (D12, D34) >= 13 undecided at those N; (D13, D14) >= 15 as recorded. The
  sweep was stopped to give the D14 cubes the machine.
