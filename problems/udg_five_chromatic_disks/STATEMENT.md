# 5-chromatic unit-distance graphs in small disks

- **Field:** math (discrete geometry)
- **Source:** "Small 5-chromatic unit-distance graphs in disks of radius 3/2, 5/4 and 23/20",
  arXiv:2611.06269 (Nov 2026); M. J. H. Heule and B. Przybocki, "From two heptagrams to a
  449-vertex 5-chromatic unit-distance graph", arXiv:2611.28518 (Nov 2026).
- **Added:** 2026-12-13

## Statement

A unit-distance graph has a finite set of points in the plane as vertices and an edge
between two points exactly when they are at Euclidean distance 1 (any subgraph of this is
also allowed). For a radius r, let m(r) be the fewest vertices of a 5-chromatic unit-distance
graph whose points all lie in a closed disk of radius r. **Target:** an explicit
5-chromatic unit-distance graph in a disk of radius 5/4 with fewer than 5,713 vertices, or of
radius 23/20 with fewer than 8,168, or in a disk of radius r < 23/20 at all.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "smallest 5-chromatic unit distance graph record vertices 2025 2026": found
    arXiv:2611.06269, the Heule graphs and older records.
  - WebSearch "5-chromatic unit distance graph disk radius fewer vertices December 2026":
    found arXiv:2611.28518 (449 vertices, no disk results) and a Preprints.org paper on
    spheres (doi 10.20944/preprints202610.0589); nothing later on disks.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - arXiv:2611.06269 (Nov 2026): graphs in disks of radius 3/2, 5/4 and 23/20 with 773, 5,713
    and 8,168 vertices; the last two "can very likely be reduced"; the minimum vertex count
    for radii between 1 and 3/2 is "far from settled". The Polymath bound is
    0.86947 < r_5 ≤ 1, where r_5 is the least radius admitting any 5-chromatic unit-distance
    graph; whether r_5 < 1 is open. All computation on one laptop core: Kissat took 17 s,
    about 35 min and about 6 min for the three graphs; DRAT checks took 15 s, about 31 min
    (5.5 GB proof) and about 6 min.
  - Heule and Przybocki, arXiv:2611.28518 (24 Nov 2026): a 449-vertex, 2,198-edge
    5-chromatic unit-distance graph with 7-fold symmetry and coordinates in Q(sin(2π/21));
    previous record 509 (Parts 2020). Edges checked with exact cyclotomic integer arithmetic;
    non-4-colourability by one LSR proof checked with lsr-check; CaDiCaL 3.0.1 on an Apple
    M2 Pro, about 8,266 s. No statement about disks.
- **What is known:** m(3/2) ≤ 773, m(5/4) ≤ 5,713, m(23/20) ≤ 8,168; the overall minimum
  over all radii is at most 449.
- **Verdict:** open.

## Target screen

- **Why this target:** a refinement of the chromatic number of the plane with a fresh paper
  that says its numbers are loose, and runs that fit a laptop.
- **Best known and the gap:** the three bounds above; no lower bounds beyond trivial ones.
- **What would count:** a smaller graph for radius 5/4 or 23/20 (or 3/2), or any
  5-chromatic unit-distance graph in a disk of radius below 23/20. Partial: reproduction of
  the paper's graphs with checked proofs.
- **First attack:** compute the smallest enclosing disk of the 449-vertex graph and of its
  5-chromatic subgraphs; if one fits radius 5/4 or 23/20 it beats the disk records at once.
  Then shrink the 5,713-vertex graph by deleting symmetry orbits guided by UNSAT cores, as
  Heule and Przybocki did.

## Plan

Points are stored exactly as coordinates in a named number field (for example vectors over
Q in a basis of Q(√3, √5, √11) or Q(ζ_21)). verify.py checks every edge has squared length
exactly 1 and every point lies in the disk (squared distance to the centre ≤ r^2) with exact
field arithmetic, and checks non-4-colourability only from a DRAT, LRAT or LSR certificate.
Proof files can reach several GB; record their hashes and the command that regenerates them.
