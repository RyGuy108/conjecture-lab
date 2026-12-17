# Rigorous bounds on the square-lattice site percolation threshold

- **Field:** physics (statistical mechanics)
- **Source:** J. C. Wierman and S. P. Oberly, "A new upper bound for the site percolation
  threshold of the square lattice", in Combinatorics, Graph Theory and Computing (Springer,
  2024).
- **Added:** 2026-12-13

## Statement

In site percolation on Z^2 each vertex is open independently with probability p. The
threshold p_c is the infimum of p for which an infinite open cluster exists with positive
probability; simulations give p_c ≈ 0.5927. **Target:** a proof, with every computed
quantity checked in exact arithmetic, that p_c < 0.666894 (a better rigorous upper bound)
or a better rigorous lower bound than the best published one. A bound for another lattice's
site or bond threshold also counts if it beats that lattice's best published rigorous
bound.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "rigorous bounds site percolation threshold square lattice substitution method
    Wierman improved 2025 2026": found the Wierman–Oberly chapter, an FAU conference
    abstract, a (4,8^2) lattice paper (MaRDI portal 2089559, not opened) and older work.
  - WebSearch "site percolation square lattice rigorous upper bound 2025 2026 new improvement
    substitution method": found arXiv:2601.09950 (supercritical disconnection estimates, not
    a threshold bound); nothing beating 0.666894.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - Wierman and Oberly (Springer chapter, 2024; full text paywalled, only the abstract
    read): upper bound p_c ≤ 0.666894, down from 0.679492, the first improvement since 1995;
    substitution method comparing a self-matching lattice with the square lattice in two
    stages, with new computational reductions that allow larger regions.
  - Oberly, FAU conference abstract (oberly55.pdf): the same method; no numbers on
    computational limits.
  - Z. Li, arXiv:2601.09950 (Jan 2026): bounds supercritical disconnection probabilities on
    general graphs; not a threshold bound.
- **Searches (2026-12-17):**
  - WebSearch "lower bound site percolation threshold square lattice rigorous 0.556 van den
    Berg Ermakov improved" and an extended search with Menshikov / van den Berg 2010-2026:
    found the van den Berg-Ermakov paper, the OpenPhysics-Bench "Problem 18" items, a GitHub
    repo (bochencs/opb-p18-site-percolation-l3, claims p_c >= 248679644/446632477 ~ 0.556788;
    not opened, rate-limited) and the Hexagon preprint 2611.00065 below.
  - WebSearch "Wierman Oberly 0.666894 ... substitution method", "rigorous bounds percolation
    thresholds Archimedean lattices substitution method", "site percolation square lattice upper
    bound substitution method 0.6463 ... 2026": found the items below.
  - WebSearch on kagome bond, hexagonal site (0.743359 / 0.656246 / 0.739695) and honeycomb
    site computer-assisted bounds; WebSearch "zenodo site percolation threshold square lattice
    rigorous bound substitution 2026" (nothing new on Zenodo); the Leaps in Bounds registry
    README (github.com/daniel-munro/leaps-in-bounds) lists no percolation constants.
- **Sources opened 2026-12-17 (all through a fetch tool's summary, not read verbatim):**
  - van den Berg and Ermakov, Random Structures Algorithms 8 (1996) 199-212 (CORE copy and CWI
    report BS-R9526): p_c > 0.556, previous 0.503 (Toth 1985), 0.522 (Zuev 1988), 0.541
    (Menshikov-Pelikh 1989). Method: a growth-process comparison on a two-layer auxiliary
    lattice, reduced by hand to 13 stochastic-domination inequalities on {0,1}^3; refining it
    needs new local analysis (the children of b_3), not just more compute.
  - Wierman, "Substitution method critical probability bounds" (Hammersley festschrift chapter,
    1990): the method for kagome bond (refinement order on boundary partitions, domination on
    up-sets = a flow ordering).
  - Riordan and Walters, arXiv math/0702232 (2007): 1-independent / finite-box criteria give
    only 99.9999% confidence intervals (square site [0.5925, 0.5930]); with simulated events
    they are not rigorous bounds.
  - May and Wierman, CPC 16 (2007) (abstract): non-crossing partitions; kagome bond
    0.522197-0.526873, (3,12^2) bond 0.739773-0.741125, hexagonal site upper 0.743359.
  - Wierman, Yu, Huang, EJC 22 (2015) P2.52 (abstract): kagome bond 0.522394 < p_c < 0.526750.
  - Wierman, J. Phys. A 55 (2022) 224017 (abstract): hexagonal site 0.656246 < p_c < 0.739695.
  - Niedbala Giraudin, hexagon:2611.00065v1 (Nov 2026; record says primarily AI-generated with
    Claude, not checked by any human): 0.556921 <= p_c <= 0.6463. Upper bound: substitution
    method, 4x4 tiles, two stages LG(0.50001) -> H(0.5755) -> S(0.6463), exact max-flow on D4
    orbits; partition counts 16977/13823 and 12061/8051. Cites Ashton (2026), p_c >= 0.5567.
  - Xu, hexagon:2611.01212v1 (Nov 2026; primarily AI-generated, Codex): claims 0.592234 < p_c <
    0.593227, revised in v2-v4 (v2 note: [0.55855, 0.63345] -> [0.59001, 0.5949]); unreviewed,
    unstable across versions.
  - dsnsgithub/percolation-lean (GitHub, README dated to 2026-12-05; "proven and formalized
    with GPT 6.2 Astra and Gemini 4 Neon"): Lean-checked 0.5642 <= p_c <= 0.6198 via a
    Comparator check; method not described in the README. Its history table also lists an
    Oberly-Wierman poster (2024), p_c <= 0.662869, and hexagon:2612.00400v2, 0.56275 / 0.6275
    (neither opened).
  - Patel, github.com/ronak14p/honeycomb-site-percolation-enclosure-proof (Dec 13, 2026,
    AI-assisted, unreviewed): honeycomb site 0.677795 < p_c < 0.717330.
- **What is known:** peer-reviewed: 0.556 < p_c (1996) and p_c <= 0.666894 (2024; poster
  0.662869). Unreviewed 2026 claims, mostly by AI agents: lower up to 0.5642 and upper down to
  0.6198 (Lean-checked), and a two-sided interval of width < 0.01 (Xu, unstable). Neighbouring
  lattices (hexagonal site, kagome bond) have also had AI-agent claims since November 2026.
- **Verdict:** open for any genuinely new bound, but crowded: beating 0.6198 or 0.5642 needs a
  new idea or much larger regions, not a re-run of the 4x4 chain.

## Target screen

- **Why this target:** the substitution method is fully described in openly readable sources
  (Wierman 1990 chapter, hexagon:2611.00065), a 4x4 reproduction takes minutes, and it gives an
  exact, independent check of an unreviewed bound below the peer-reviewed 0.666894.
- **Best known and the gap:** upper 0.666894 (peer-reviewed), 0.6198 (Lean-checked AI claim);
  lower 0.556 (peer-reviewed; van den Berg-Ermakov 1996), 0.5642 (Lean-checked AI claim);
  estimate 0.592746.
- **What would count:** a rigorous upper bound below 0.6198 or lower bound above 0.5642 (new);
  partial: an exact, independently verified reproduction of a bound below 0.666894.
- **First attack:** reproduce the 4x4 chain LG -> H -> S with exact flows and a certificate;
  then look for cheap gains (stage split). Larger tiles (4x6, 6x6: 2^24, 2^36 states, much
  larger partition posets) are the next step and are beyond this session's budget.

## Plan

The substitution method compares, tile by tile, the law of the ghost partition of a tile of G
at p with that of G' at p' in the refinement order; a monotone coupling (Strassen) carries
percolation from G to G'. search.py enumerates all tile states, builds the partition laws as
integer polynomials in p, and finds the coupling as an exact integer max-flow on D4 orbits
(networkx). result.json records the flow; verify.py recomputes both laws by its own
enumeration and checks the coupling's marginals exactly, without any max-flow.
