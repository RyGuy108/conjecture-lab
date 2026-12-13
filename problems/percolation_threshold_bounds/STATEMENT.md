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
- **What is known:** p_c ≤ 0.666894 (2024). The best rigorous lower bound was not found in
  this search and must be looked up before any session.
- **Verdict:** open, but the method and its compute are not yet known here.

## Target screen

- **Why this target:** the one exact, open, small-compute physics target found in the
  second search.
- **Best known and the gap:** upper bound 0.666894 against the estimate 0.5927.
- **What would count:** any rigorous bound tighter than the published one. Partial: a
  reproduction of the 0.666894 bound with exact checks, recorded as a check of a published
  result.
- **First attack:** get the full chapter or Oberly's thesis, reproduce the bound at the
  published region size, then try the next region size and measure how the compute grows.

## Plan

The substitution method reduces the bound to the sign of explicit polynomials in p with
integer coefficients over a finite region. search.py enumerates the region's configurations
and builds the polynomials. verify.py recomputes them independently with integers and checks
the sign at the claimed rational p exactly (Sturm sequences or interval endpoints in
Fraction). Do not start a session until the method is read and the compute per region size
is estimated.
