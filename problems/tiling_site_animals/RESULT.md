# Result: Site animals on the rhombille and kisrhombille node graphs (OEIS A378416, A379178)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Terms not listed in these OEIS entries (read 2026-12-17) and derivable from published data (below),
each counted by two independently written programs that agree, and that also reproduce every
published term:

- **A378416** (rhombille / dice node graph): a(17) = 6088153317, a(18) = 25925200860,
  a(19) = 110715903838, a(20) = 474051035790 (OEIS has a(1..16), J. Peters 2024).
- **A379178** (kisrhombille node graph): a(14) = 40482709263, a(15) = 263515632497,
  a(16) = 1722320092124 (OEIS has a(1..13), J. Peters 2024).

The OEIS pages were re-read on 2026-12-17: still 16 and 13 terms, keyword "more", no
"Extended by" line. Not submitted to OEIS (that needs Ryan's yes).

**Literature recheck (2026-12-17): derivable from published data.** OEIS A343398 (to
n = 20) and A344213 (to n = 16) count the same animals up to rotation and reflection, with
the last terms by Bert Dobbelaere (June 2025). `burnside.py` converts the fixed counts
above into those free counts exactly, for every n (data/burnside_full.txt). So these terms
were not listed in A378416 and A379178 but are not a new enumeration; the match with Dobbelaere's
independent counts also confirms them.

## How it was checked

- `uv run python problems/tiling_site_animals/verify.py` (exit 0, about 10 s): the record has
  the right shape, every value is a positive int, the two programs agree on every term, the
  published terms equal the OEIS lists hard-coded in verify.py, every new term has values
  from both programs, and a third method (pure-Python canonical-form BFS over geometric
  nodes, no shared code) recounts a(1..9) of A378416 and a(1..7) of A379178. Controls: 1 good,
  6 bad (see controls/verify/). A wrong new term on which both programs agree cannot be
  caught by verify.py; only a third full-size count could.
- Program A, `program_a_redelmeier.c` (written by a helper in this session): Redelmeier's
  algorithm on a periodic incidence table over the triangular lattice; animal rooted at its
  minimum cell in the order (y, x, t). Runs, gcc -O2, one core each:
  - dice N = 20, split in 2 ranks at depth 9: 838 s + 831 s CPU.
  - kisr N = 16, split in 2 ranks at depth 7: 2234 s + 2265 s CPU.
  - Same program with `SWAP=1` (reflected lattice, so a different root order and search
    tree): dice N = 20 (1666 s) and kisr N = 15 (737 s), same counts.
- Program B, `program_b_geometric.c` (written separately, without reading program A): nodes
  from Euclidean coordinates (a/12, b·sqrt(3)/12), edges by an integer squared-distance rule,
  each animal attributed to its maximum node in the order (y, x); split over the period-cell
  representatives in 3 ranks:
  - dice N = 20: 557 s + 489 s + 414 s CPU (data/B_dice20_*.txt).
  - kisr N = 16: 1193 s + 1036 s + 1091 s CPU (data/B_kisr16_*.txt).
- `uv run python problems/tiling_site_animals/burnside.py` (exit 0, about 30 s): Burnside
  over the 12 point-group elements of p6m. For each rotation, one isometry per class of
  lattice offsets (1, 3, 4, 3, 1 classes for 60..300 degrees); for each mirror, the offsets
  that give true reflections (glides fix no finite set). `symmetric_animals.c` counts the
  animals fixed by each isometry with Redelmeier's algorithm on the orbit graph and keeps a
  set only if its full preimage is connected, so animals that are symmetric rings around
  the rotation centre are counted. Mirror-symmetric animals are counted up to translation
  along the mirror. Every total is divisible by 12, and the quotient equals A343398 a(1..20)
  and A344213 a(1..16). test_problem.py runs it to n = 11 and checks that a fixed count off
  by 12 is caught.
- `uv run python problems/tiling_site_animals/search.py --record` rebuilds result.json from
  the logs in data/; `search.py --run dice 12` compiles both programs and compares them.
- Not done: no third program for the new terms beyond a(9) / a(7); the agreement of two
  independent programs that both reproduce all 16 and 13 published terms is the evidence.

## Review

None yet.

## Dead ends

- First reading of the definitions counted tiles instead of nodes (that gives the kagome-type
  numbers 3, 6, 14, 36, ...); the OEIS terms match node animals, as the statement says.
- Neighbour-avoiding self-avoiding walks on bcc / fcc (A336906, A336907) were counted by one
  program only (a(17) = 5514055728440, a(18) = 29605912267400 for bcc, with two different
  depth settings of the same code). Not confirmed by an independent program, so not claimed.
