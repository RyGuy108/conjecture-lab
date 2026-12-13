# Existence proofs for numerically found three-body periodic orbits

- **Field:** physics / math (celestial mechanics, validated numerics)
- **Source:** X. Li and S. Liao, "Discovery of 10,059 new three-dimensional periodic orbits
  of general three-body problem", arXiv:2508.08568.
- **Added:** 2026-12-13

## Statement

Newtonian three-body problem with unit gravitational constant, masses as given in the source
for each orbit. For an orbit in the source's list with initial condition y0 and period T,
**target (one orbit at a time):** prove there is a true periodic solution within a stated,
explicit distance of y0, with period within a stated distance of T, by a computer-assisted
argument (for example an interval Newton or Krawczyk test on a shooting map, with
rigorously enclosed flow).

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "computer-assisted proof existence periodic orbits three-body problem interval
    arithmetic CAPD Li Liao new orbits rigorous": found arXiv:2508.08568, arXiv:2407.19159,
    arXiv:2105.07204, arXiv:2205.03922 and older papers; no rigorous proof of Li-Liao orbits.
  - WebSearch "rigorous computer-assisted proof periodic orbits planar three-body problem Li
    Liao orbits validated 2024 2025": same; nothing for Li-Liao orbits.
  - Light search only. Before any session, search again under "validated numerics",
    "choreographies", Kapela, Zgliczyński, Simó and Lessard.
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - Li and Liao, arXiv:2508.08568: grid search with DOP853, Newton refinement and Clean
    Numerical Simulation, accepted when δ(T) < 10^-10; 1,996 of 10,059 linearly stable; one
    orbit's initial condition to 70 digits; Tianhe-2 supercomputer. No rigorous existence
    proof is claimed.
  - C. Joung and O. van Koert, "Computational Symplectic Topology and Symmetric Orbits in the
    Restricted Three-Body Problem", arXiv:2407.19159v3: interval arithmetic with the CAPD
    library (C¹-Lohner) to prove symmetric periodic orbits in the restricted problem;
    code at github.com/ckjoung/soir; no run times given.
- **What is known:** the Li-Liao orbits exist numerically; computer-assisted proofs exist for
  other three-body orbits (restricted problem; older work on choreographies).
- **Verdict:** apparently open for the Li-Liao orbits, after a light search.

## Target screen

- **Why this target:** turns numerical discoveries into theorems with C++ validated numerics
  on one machine; a batch of proofs would be a short paper.
- **Best known and the gap:** numerical evidence only (residual below 10^-10).
- **What would count:** a validated existence proof for one or more named orbits, with the
  enclosure radius. Partial: a proof pipeline that works on a classical orbit (for example
  the figure-eight) as a control, and recorded failures with their reasons.
- **First attack:** reproduce a known computer-assisted proof of the figure-eight with CAPD,
  then apply the same shooting and Krawczyk test to the most stable Li-Liao orbits, using
  symmetry to reduce dimension.

## Plan

search.py (C++ with CAPD) computes enclosures and records the interval data as rationals.
Lab-rule caveat: verify.py must use exact arithmetic, so it can at most re-check the
rational interval data of the final Krawczyk step, not the flow enclosure itself. Record that
scope limit in any claim, or keep the status at partial with the flow step stated as relying
on CAPD.
