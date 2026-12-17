# Session: shrink-three-halves (2026-12-13)

Problem: [5-chromatic unit-distance graphs in small disks](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** W cut to the open disk of centre (1, 0) and radius 3/2 (1,925 points,
  session heule-disk-cut) has no 4-colouring by CaDiCaL. How small a non-4-colourable
  subgraph of it can vertex deletion find, and is it below 773 vertices (the radius 3/2
  record of arXiv:2611.06269)?
- **Hypotheses:** the same as session heule-disk-cut: distinct points of K = Q(√3, √5, √11),
  edges at exact distance 1, closed disk |p − (1, 0)|^2 ≤ (3/2)^2 checked exactly.
- **Why it matters:** fewer than 773 vertices in a disk of radius 3/2 would be a new upper
  bound on m(3/2); otherwise the recorded graph is an exactly checked radius 3/2 example
  with its size stated, not a record.
- **First experiment:** iterate LRAT cores (trace hints back from the empty clause), then
  delete blocks of vertices (split a block when its removal makes the graph 4-colourable),
  CaDiCaL with a conflict budget per test.
- **Falsified if:** deletion stalls above 773 vertices (then no record from this cut).
- **Stop when:** the deletion pass ends or 50 minutes pass; then record the smallest graph
  with its trimmed LRAT proof.
- **Changed since earlier attempts:** heule-disk-cut shrank the whole of W by rotation
  orbits and was too slow (30–90 s per test on 3,000+ points); this starts from the
  1,925-point disk cut and deletes single vertices in blocks.

## Outcome

- LRAT-hint cores: 1,925 → 1,731 → 1,718 → 1,704 → 1,699 vertices (4 rounds, about 20 s each).
- Block deletion (`shrink_blocks`, seed 0, blocks of 32, 10^6 conflicts per test):
  1,699 → 1,649 in 61 tests and 16 minutes; stopped by hand at the 50-minute mark of the
  session budget. Falsified for this method and time: it stalls far above 773.
- Recorded: the 1,649-vertex graph (8,645 edges) in `result.json`, strictly inside the disk
  of centre (1, 0) and radius 3/2; verify.py checks the geometry and a 5-colouring; its
  trimmed LRAT proof (133 MB, 277,049 lemmas) is accepted by verify.py's checker in 17 s but
  is not committed, so non-4-colourability is computational evidence in CI.
- Not a record: arXiv:2611.06269 has 773 vertices at radius 3/2.

## Next question

Does a proof-guided deletion (drop the vertices the LRAT proof of the current graph never
uses, as drat-trim cores do, but with a proof-minimising solver run) reach a few hundred
vertices fast enough to beat 773 at radius 3/2, and does W plus more rotated copies
(θ_3^{1/2}, θ_2) give any non-4-colourable cut at radius 5/4?
