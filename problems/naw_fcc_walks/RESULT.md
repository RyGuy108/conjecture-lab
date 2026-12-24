# Result: Neighbour-avoiding self-avoiding walks on the fcc lattice (OEIS A336907)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

One term of OEIS A336907, **a(16) = 24724822825740**, with no earlier source found (searches of
2026-12-17). It was counted by two
independently written programs that agree on every n they share and reproduce all published
terms a(0..15). The OEIS page was re-read on 2026-12-17: 16 terms, b-file to n = 15,
keyword "more", no "Extended by" line. Not submitted to OEIS (that needs Ryan's yes).

## How it was checked

- `uv run python problems/naw_fcc_walks/verify.py` (exit 0, about 7 s): shape, positive ints,
  agreement of the two programs on every n where both ran, a(0..15) equal to OEIS, both
  programs present for each new term, and a(0..7) recounted by a third method (plain Python
  depth-first search in Cartesian coordinates over all 12 first steps, no symmetry).
  Controls: 1 good, 7 bad. A wrong new term on which both programs agree cannot be caught by
  verify.py; only a third full-size count could.
- Program A, `program_a_symmetric.c` (adapted from the bcc program A): Cartesian
  coordinates, steps the 12 permutations of (+-1, +-1, 0), per-site counters of adjacent
  walk sites, prefixes of length K expanded only when lexicographically minimal under the
  cubic group (orbit weights). N = 16, K = 6, 4 ranks, gcc -O2: about 595 s CPU each
  (data/A16_*.log; ranks summed for n >= 7, n <= 6 taken from rank 0). Unsplit it
  reproduces a(0..14).
- Program B, `program_b_basis.c` (written separately): coordinates in the primitive basis
  a1 = (0,1,1), a2 = (1,0,1), a3 = (1,1,0), the 12 neighbours of each candidate scanned
  directly, symmetry only for the first two steps (factor 12; second-step weights 1, 4, 2).
  N = 16 split in 4 ranks at depth 7: 2355 s + 2361 s + 2354 s + 2365 s CPU
  (data/B16_*.txt; ranks summed for n >= 8). Unsplit it reproduces a(0..13).
- `uv run python problems/naw_fcc_walks/search.py --record` rebuilds result.json from data/;
  `search.py --run 11` compiles both programs and compares them (about 2 s).
- Literature (2026-12-17): a(1) and a(3..14) agree with 12 times Table I of Ishinabe, Phys. Rev.
  A 41 (1990) 2919, the longest printed fcc series found (test_problem.py checks this). Its N = 2
  entry, 11, counts all 132 two-step SAWs, not a(2) = 84 (see STATEMENT.md).

## Review

None yet.

## Dead ends

a(17) was not attempted: estimated about 5 h CPU for program A and 21 h for program B on
this machine.
