# Result: Neighbour-avoiding self-avoiding walks on the bcc lattice (OEIS A336906)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Two terms of OEIS A336906, **a(17) = 5514055728440** and **a(18) = 29605912267400**, with no earlier
source found (searches of 2026-12-17).
Each was counted by two independently written programs that agree on every n they share
and reproduce all published terms a(0..16). The OEIS page was re-read on 2026-12-17: 17
terms, keyword "more", no "Extended by" line. Not submitted to OEIS (that needs Ryan's yes).

## How it was checked

- `uv run python problems/naw_bcc_walks/verify.py` (exit 0, about 7 s): shape, positive ints,
  agreement of the two programs on every n where both ran, a(0..16) equal to OEIS, both
  programs present for each new term, and a(0..8) recounted by a third method (plain Python
  depth-first search in Cartesian coordinates over all 8 first steps, no symmetry).
  Controls: 1 good, 7 bad. A wrong new term on which both programs agree cannot be caught by
  verify.py; only a third full-size count could.
- Program A, `program_a_symmetric.c` (written by a helper in this session): Cartesian
  coordinates, per-site counters of adjacent walk sites, prefixes of length K expanded only
  when lexicographically minimal under the cubic group (orbit weights). Runs, gcc -O2:
  - N = 18, K = 7, 2 ranks: 1100 s + 1058 s CPU (data/C1_naw_18_r*.log, merged in
    data/C1_naw_18_merged.txt).
  - N = 17, K = 5, unsplit: 432 s CPU (data/C1_naw_17_K5.log), same a(0..17).
- Program B, `program_b_basis.c` (written separately): coordinates in the basis
  u=(1,1,1), v=(1,1,-1), w=(1,-1,1), each candidate's 8 neighbours scanned directly, symmetry
  only for the first two steps (factor 8; second-step weights 1, 3, 3). N = 18 split in 4
  ranks at depth 7: 5455 s + 5437 s + 5406 s + 5426 s CPU (data/B_naw18_*.txt; ranks summed
  for n >= 8). Unsplit, it reproduces a(0..13) in 5 s.
- `uv run python problems/naw_bcc_walks/search.py --record` rebuilds result.json from data/;
  `search.py --run 12` compiles both programs and compares them.

## Review

None yet.

## Dead ends

None. The fcc analogue (A336907) was not attempted.
