# Result: Planar hypohamiltonian graph on 35 vertices (and planar almost hypohamiltonian on 32)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Both questions stay open; nothing was found. Recorded:

1. **Negative searches (computational, exhaustive within the class; not proofs).** Class:
   3-connected plane graphs with minimum degree 3 whose faces are all 4-gons and 5-gons and
   whose f4 4-gons form one disk-shaped patch (the core), the rest 5-gons, with the core one
   of those that block a Hamiltonian cycle by Grinberg's theorem (`gen/gfilter.py`).
   - **35 vertices, nine 4-gons:** 23,414 nine-4-gon disk patches; 175 pass the Grinberg
     filter; filling their outsides gives 127,220 graphs, 97,530 of them non-Hamiltonian and
     3-connected, **none hypohamiltonian**. 21 are almost hypohamiltonian (21 isomorphism
     classes); almost hypohamiltonian planar graphs on 35 vertices were already known
     (Durias et al., Cor. 2.24), so these are not new as a kind.
   - **32 vertices, almost hypohamiltonian:** three 4-gons (the only blocking three-4-gon
     patch, three 4-gons round a cubic vertex): 1,995 graphs, none almost hypohamiltonian
     (best: 2 bad vertices). Nine 4-gons (the same 175 cores): 14,762 graphs, none.
2. **Reproduction (exact).** With five 4-gons and all 31 five-4-gon disk patches (no
   filter), the same generator returns at 34 vertices exactly Tsai's two hypohamiltonian
   graphs (House of Graphs 51071 and 51073, each found once per labelling of its core) and at
   31 vertices exactly Wiener's almost hypohamiltonian graph (House of Graphs 51072). So
   within this class those are the only examples at 34 and 31. Durias et al. searched only
   Tsai's configuration with degree-4 attaching vertices, at 28 and 31.

Not covered, so the questions stay open: 4-gon cores that fail the Grinberg filter (they
need a non-Grinberg reason to be non-Hamiltonian; a 40-core random sample at 35 gave 162,406
graphs and none hypohamiltonian, and all 23,239 such cores would take about 14 CPU-hours
times 4 here), 4-gons not forming one disk, f4 = 15, and faces other than 4- and 5-gons.

## How it was checked

- `uv run python problems/planar_hypohamiltonian_35/search.py` rebuilds every run above
  (needs `cc`) and writes `runs.json` (totals and per-core counts for every core with a
  non-Hamiltonian completion) and `witnesses.jsonl` (every completed graph with at most one
  bad vertex, as oriented faces). About 25 minutes on 4 cores.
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

Not reviewed.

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
