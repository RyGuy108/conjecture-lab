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
- **Refresh (account B, 2026-12-13):**
  - WebSearch "5-chromatic unit distance graph disk radius 3/2 5/4 23/20 arXiv",
    "5-chromatic unit-distance graph small disk radius new record December 2026" and
    "arXiv 2611.06269 OR "5-chromatic unit-distance graph" disk fewer vertices Heule
    Przybocki 449": nothing newer than arXiv:2611.06269 and arXiv:2611.28518 on disks; the
    other hits are the older records (arXiv:1804.02385, 1805.12181, 2010.12665, 2106.11824,
    1907.00929) and the Preprints.org sphere paper.
  - Opened arXiv:2611.06269 again (fetch-tool summary of the PDF): Table 1 gives G_773
    (3,817 edges, disk centre (0,0), radius 3/2, smallest enclosing radius 1.49395, vertex
    critical), G_5713 (25,482 edges, centre (0,0), radius 5/4, enclosing radius 1.24821) and
    G_8168 (41,556 edges, centre (7/16, −1693/5000), radius 23/20, enclosing radius
    1.14962); coordinates in Q(√3, √5, √11) stored as 16 integers over 96; previous
    records 11,725 (radii 3/2 and 5/4) and 31,171 (radius 23/20, also the best known near
    radius 1). The paper does not describe how its point sets were found. Its data are
    arXiv ancillary files; we did not download them.
  - Opened M. J. H. Heule, "Computing small unit-distance graphs with chromatic number 5",
    arXiv:1805.12181 (Geombinatorics 2018) (fetch-tool summary): V31 = origin plus
    θ_1^j θ_3^k (1,0), j = 0..5, k ∈ {−1, −1/2, 0, 1/2, 1}, where θ_i is the rotation by
    arccos((2i−1)/(2i)); V151 = (V31 ⊕ V31) cut to radius 1; V1939 = V31 ⊕ V151;
    V1939 ∪ θ_4(V1939) is 5-chromatic; DRAT proofs of about 14,000–19,000 lemmas. This is
    the construction we reproduce and cut to small disks.
  - Opened Heule and Przybocki, arXiv:2611.28518 (fetch-tool summary): it gives no diameter
    or enclosing radius for G_449.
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
