# Result: Planar hypohamiltonian graph on 35 vertices (and planar almost hypohamiltonian on 32)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Both questions stay open; nothing was found. Recorded:

1. **Negative searches (computational, exhaustive within the class; not proofs).** Class:
   3-connected plane graphs with minimum degree 3 whose faces are all 4-gons and 5-gons and
   whose f4 4-gons form one disk-shaped patch (the core), the rest 5-gons.
   - **35 vertices, nine 4-gons, every core (2026-12-22):** all 23,414 nine-4-gon disk
     patches. Their pentagon fillings give 127,356,745 graphs, 1,564,708 of them
     non-Hamiltonian and 3-connected, and **none is hypohamiltonian**. Split by the Grinberg
     filter (`gen/gfilter.py`):
     - the 175 patches that pass it: 127,220 graphs, none hypohamiltonian, 21 almost
       hypohamiltonian (21 isomorphism classes; almost hypohamiltonian planar graphs on 35
       vertices were already known, Durias et al., Cor. 2.24, so not new as a kind);
     - the other 23,239 patches: 127,229,525 graphs, 1,467,178 non-Hamiltonian and
       3-connected, none hypohamiltonian and none almost hypohamiltonian. The closest have
       3 vertices whose removal leaves a non-Hamiltonian graph (39 patches reach 3).
   - **32 vertices, almost hypohamiltonian (2026-12-22):** three 4-gons (the only blocking
     three-4-gon patch, three 4-gons round a cubic vertex): 1,995 graphs, none almost
     hypohamiltonian (best: 2 bad vertices). Nine 4-gons, all 23,414 patches: 16,874,388
     graphs, 153,622 of them non-Hamiltonian and 3-connected, **none almost
     hypohamiltonian** (and none hypohamiltonian). By the filter: the 175 blocking patches
     gave 14,762 graphs (best 4 bad vertices); the other 23,239 gave 16,859,626 graphs
     (best 4 bad vertices, 40 patches reach 4).
2. **Reproduction (exact).** With five 4-gons and all 31 five-4-gon disk patches (no
   filter), the same generator returns at 34 vertices exactly Tsai's two hypohamiltonian
   graphs (House of Graphs 51071 and 51073, each found once per labelling of its core) and at
   31 vertices exactly Wiener's almost hypohamiltonian graph (House of Graphs 51072). So
   within this class those are the only examples at 34 and 31. Durias et al. searched only
   Tsai's configuration with degree-4 attaching vertices, at 28 and 31.

So a planar hypohamiltonian graph on 35 vertices, if one exists, has a face other than a
4-gon or 5-gon, or its 4-gons do not form one disk, or it has 3 or 15 4-gons (3 is ruled
out by Durias et al., Section 4.1, among 4/5-face graphs). Likewise a planar almost
hypohamiltonian graph on 32 vertices, if one exists, has another face size, 4-gons not
forming one disk, f4 = 15, or three 4-gons in a non-blocking patch (f4 must be 0 mod 3 at
32; only f4 = 3, 9, 15 are odd and small).

## How it was checked

- `uv run python problems/planar_hypohamiltonian_35/search.py` rebuilds every run in
  `CASES` (needs `cc`) and writes `runs.json` (totals and per-core counts for every core
  with a non-Hamiltonian completion) and `witnesses.jsonl` (every completed graph with at
  most one bad vertex, as oriented faces). About 25 minutes on 4 cores.
- `uv run python problems/planar_hypohamiltonian_35/search.py sweep DIR` runs the 23,239
  patches that fail the filter (case `hypo_35_f4_9_rest`), one record per patch in DIR, and
  skips patches already in DIR, so it can be stopped and restarted. It took about 19 hours
  of wall time on 4 cores (2026-12-21/22, with two restarts).
  `search.py sweep32 DIR` does the same at 32 vertices (case `almost_32_f4_9_rest`, about
  30 minutes on 4 cores, 2026-12-22), also through the shell driver and the same binary. The run here used an
  equivalent shell driver calling the same `gen/fill.c` binary with the same arguments; its
  per-patch logs were turned into DIR records and `search.py sweep` built the
  `runs.json` entry from them. `runs.json` keeps per-patch counts only for patches whose
  best graph has at most 3 bad vertices, plus a histogram of the best value per patch.
- `gen/fill.c` was sped up for the long run (edges of a new face are added as its
  vertices are chosen, so the degree bound prunes early): about 6 times faster, with
  identical output on the 31- and 34-vertex controls and on 37 nine-4-gon patches (25 from
  the long run, 12 of the 175). The earlier cases in `runs.json` were produced by the
  previous version.
- `result.json` (from `search.assemble()`) holds the four Tsai graphs as found, Wiener's
  graph and one of the 35-vertex almost hypohamiltonian graphs. `verify.py` re-checks each
  with separate plain code: sphere map, face sizes, minimum degree 3, 3-connectivity, no
  Hamiltonian cycle (exhaustive), and a checked Hamiltonian cycle of G - v for every
  non-exceptional v (none for the exceptional one). Controls in `controls/verify/`.
- Isomorphism of the found 34s with House of Graphs 51071 and 51073, and of the 31 with
  51072, was checked with networkx 3.7 against the graph6 strings Ryan copied (2026-12-17).
- Generator checks: each completed graph is produced once per labelling of the core (the
  face at the first boundary edge of the shortest open region is fixed first, so the order
  of choices is determined by the graph); the 34 and 31 controls above.
- What verify.py cannot re-check: that the searches were exhaustive. That rests on
  `gen/patches.py`, `gen/gfilter.py` and `gen/fill.c` and the controls.

## Review

Not reviewed. The none-found results at 35 and 32 rest on the generator, not on verify.py,
so they stay computational evidence until a reviewer on a different model has re-run or
re-derived the searches (for example with an independent generator such as plantri) and
written a receipt. verify.py checks only the recorded graphs.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The constructions were checked again by
separately written code, `docs/review-d/second_checks.py`. It rebuilds the sphere from the faces and
counts Hamiltonian cycles of each graph, and of each graph less a vertex, by adding edges one at a
time (the counter agrees with known counts for K_4..K_7, the Petersen graph, Q_3 and Q_4, and with
brute force on random graphs). It also refuses a damaged copy of each. The none-found results at 35
and 32 were not checked again. This is not a review of the statement or of the literature check.

## Dead ends

- 2026-12-17 (codes-and-designs scout): one-vertex insertions into the 34s with up to two
  edges removed (about 46,000 graphs, best 3 bad vertices); simulated annealing on duals
  with nine 4-faces (best 3 bad; the control run never found a known 34, so it rules out
  nothing); replacing a vertex of a 34 by two (about 58,000 graphs, all Hamiltonian);
  removing three vertices from 31 hypohamiltonian 38s built by Thomassen's operation
  (about 558,000 graphs, none hypohamiltonian; best an almost hypohamiltonian 35).
- A general generator starting from one 4-gon with mixed 4- and 5-gons (no core) did not
  finish 28 vertices in 10 minutes, so the full class is out of reach this way.
- The 3-by-3 grid of 4-gons, unfiltered, at 35: 6,700 graphs, 92 non-Hamiltonian, none
  hypohamiltonian (best 8 bad vertices). It fails the Grinberg filter.
- plantri: not in Ubuntu 24.04's archive; McKay's site and Debian's package servers are
  blocked from the lab machine, so the generator here is self-written.
