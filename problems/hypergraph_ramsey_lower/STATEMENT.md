# Small hypergraph Ramsey numbers: new lower bounds

- **Field:** math (Ramsey theory)
- **Source:** C. Lysenstøen, "New lower bounds for six small hypergraph Ramsey numbers",
  arXiv:2611.25143 (Nov 2026).
- **Added:** 2026-12-13

## Statement

R(s,t;k) is the least N such that every red/blue colouring of the k-element subsets of an
N-set has s points whose k-subsets are all red or t points whose k-subsets are all blue.
A lower bound R(s,t;k) ≥ N+1 is witnessed by a colouring of the k-subsets of an N-set with
neither. **Target (one number at a time):** an explicit colouring that raises any of
R(4,5;3) ≥ 38, R(4,6;3) ≥ 71, R(5,5;3) ≥ 99, R(5,6;4) ≥ 201, R(6,6;4) ≥ 601,
R(6,6;5) ≥ 84 (the bounds of arXiv:2611.25143), or any other small R(s,t;k) above its best
published lower bound.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "small Ramsey numbers new lower bounds 2026 arXiv": found arXiv:2611.25143 and
    arXiv:2603.09172 (graph case).
  - WebSearch "R(4,5;3) hypergraph Ramsey lower bound 39 OR 38 December 2026": found only
    arXiv:2611.25143 and older work (a Contributions to Discrete Mathematics paper on
    R(4,5;3), cdm.ucalgary.ca article 62416, not opened).
- **Sources opened (read 2026-12-13, through a fetch tool's summary):**
  - Lysenstøen, arXiv:2611.25143 (Nov 2026): R(4,5;3) ≥ 38 (from 35), R(4,6;3) ≥ 71,
    R(5,5;3) ≥ 99, R(5,6;4) ≥ 201, R(6,6;4) ≥ 601, R(6,6;5) ≥ 84, plus derived bounds.
    3-uniform colourings are invariant under the affine maps of Z_n (n = 37, 69, 97; the last
    two with a point at infinity); 4-uniform ones under PSL(2,q) or PGL(2,q) on the
    projective line (q = 199, 599); the 5-uniform one under the affine maps of Z_83. Found
    with Glucose and CaDiCaL (PySAT) and a probSAT-style local search; each checked
    exhaustively by independent Python, C and C++ programs. Searches with no answer: Z_39 and
    Z_43 (timed out), PG(1, F_701) for R(6,6;4), Z_83 with a fixed point and Z_89 for
    R(6,6;5). Some invariant families on Z_37, Z_69 and Z_97 were UNSAT; the paper says
    none of these is an upper bound.
  - A. Nagda, P. Raghavan, A. Thakurta, arXiv:2603.09172 (Mar 2026): AlphaEvolve raised
    nine graph Ramsey lower bounds, so the graph case (k = 2) is crowded and not a target.
- **What is known:** the bounds above.
- **Verdict:** open.

## Target screen

- **Why this target:** a one-author paper with named searches that timed out, and
  witnesses that are exact finite objects.
- **Best known and the gap:** lower bounds as above; upper bounds are far away.
- **What would count:** any bound raised by one or more. Partial: reproduced colourings with
  checks, and recorded UNSAT results for invariant families (labelled as family-only, not
  upper bounds).
- **First attack:** resume the Z_39 and Z_43 affine-invariant searches for R(4,5;3) with
  cube-and-conquer on 4 cores.

## Plan

search.py encodes a group-invariant colouring by its orbit colours and asks a SAT solver or
local search for one with no red K_s^(k) and no blue K_t^(k). A colouring goes to result.json
as the group, the orbit representatives and their colours. verify.py expands it to every
k-subset and checks every s-subset and t-subset directly with integers. For 4- and
5-uniform cases on hundreds of points that is too many subsets, so verify.py must check
orbit representatives of s- and t-subsets under the group, and that reduction needs its own
written argument in RESULT.md.
