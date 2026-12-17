# Session: heule-disk-cut (2026-12-13)

Problem: [5-chromatic unit-distance graphs in small disks](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** Rebuild Heule's candidate set W = V1939 ∪ θ_4(V1939) (arXiv:1805.12181) in
  exact Q(√3, √5, √11) arithmetic, cut it to the closed disk of radius r about the origin for
  r ∈ {2, 3/2, 5/4, 23/20}, and ask for each r whether the unit-distance graph on the cut set
  is 4-colourable. For the smallest r where it is not, shrink to a small non-4-colourable
  subgraph (UNSAT cores, then vertex deletion) and record it with an LRAT proof.
- **Hypotheses:** points are distinct points of the plane; edges are pairs at Euclidean
  distance exactly 1 (checked in exact field arithmetic); "in a disk of radius r" means every
  point p has |p − c|^2 ≤ r^2 for one stated rational centre c (closed disk, as STATEMENT.md).
- **Why it matters:** a non-4-colourable cut at r = 3/2 with fewer than 773 vertices, at
  r = 5/4 with fewer than 5,713, or at r = 23/20 with fewer than 8,168, beats a record of
  arXiv:2611.06269; otherwise an exactly verified graph in a stated disk is a reproduction
  of the kind of result that paper reports.
- **First experiment:** build W (floats only to find candidate unit pairs, every pair then
  decided exactly), solve 4-colourability of the cut at r = 2 and r = 3/2 with CaDiCaL 1.9.5
  (python-sat), symmetry breaking on one triangle.
- **Falsified if:** the cut at r = 3/2 is 4-colourable (then this candidate set cannot give
  a radius 3/2 graph without adding points).
- **Stop when:** a minimized non-4-colourable cut with an LRAT proof checked by verify.py is
  recorded for the smallest radius that works, or 75 minutes pass.
- **Changed since earlier attempts:** first attempt on this problem in the lab.

## Outcome

- W rebuilt exactly: |V151| = 151, |V1939| = 1,939 (as in arXiv:1805.12181), |W| = 3,877,
  26,814 unit edges (`search.py`, `candidate_set`, `unit_edges`).
- W itself (closed disk of radius 2 about the origin, 60 points on the circle) is not
  4-colourable: CaDiCaL 1.9.5, trimmed LRAT proof of 53 MB accepted by verify.py's checker
  (`search.py record OUT.json PROOF_DIR`, then `verify.py OUT.json --proof PROOF_DIR/proof.lrat`).
- Falsified for origin-centred disks: W cut to the open disk of radius 2, and to radius
  19/10, is 4-colourable, so origin-centred cuts give nothing below radius 2.
- Beyond the contract (same candidate set, off-centre disks): the cut to the disk of centre
  (1, 0) and radius 3/2 (1,925 points) is not 4-colourable; every cut tried at radius 5/4,
  1.33 and 1.4 is 4-colourable (RESULT.md, Dead ends).
- Shrinking W by rotation orbits was too slow (30–90 s per UNSAT test); stopped.

## Next question

How small can the 1,925-point radius 3/2 cut be made (session shrink-three-halves)?
