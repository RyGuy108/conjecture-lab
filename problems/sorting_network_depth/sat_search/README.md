# SAT search tools (account B, 2026-12-13)

Our own code; nothing here is copied from SorterHunter or Wang's repository.

- `extract.py SITE_HTML table.json`: parse the networks from Dobbelaere's
  `sorting_networks_extended.html` (we used the site's git repository,
  github.com/bertdobbelaere/bertdobbelaere.github.io, commit df96b3b of 2026-12-12).
- `sn.c` (`gcc -O3 -march=native -o sn sn.c`): 0-1 tester (`sn test NET`), redundant-comparator
  check (`sn redund NET`) and distinct unsorted outputs of a prefix (`sn prefix NET K OUT`),
  for n ≤ 32. `tonet.py table.json KEY OUT.net` writes a table network in its format.
- `suffix_sat.py table.json KEY L K`: keep all but the last L layers of a table network and ask
  CaDiCaL 1.9.5 (python-sat 1.9.dev27) for L layers with at most K comparators (last layer
  restricted to (i, i+1)).
- `sat3.py PREFIX.json L [--sym] [--tail2] [--K k]`: faster encoding (only channels between
  the lowest 1 and the highest 0 of each vector get variables); `--sym` forces a reflection
  symmetric suffix and keeps one vector per reflection-complement pair; `--tail2` restricts the
  last layer to (i, i+1) and the one before to (i, i+1), (i, i+2). These restrictions make an
  UNSAT answer a statement about the restricted search only.
- `sweep.sh KEY L`: `sat3.py --tail2` on the last L layers of a table network with one
  comparator fewer than it has there.
- `pfx.py`, `beam.py N DEPTH WIDTH TRIES SEED`, `build_pre.py SPEC OUT KEEP SEED`: output sets of
  block prefixes, a beam search for reflection-symmetric block prefixes, and greedy symmetric
  extra layers. `spec26a.json`, `spec26b.json`: Van Voorhis's 16-channel 5-layer prefix beside a
  10-channel prefix from `beam_10_5.json`, on 26 channels (two placements); `pre26*.json` are
  the prefixes given to the SAT solver.

None of these runs found a network, so there is no result.json yet; verify.py checks any
network that is recorded later.
