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
- **Refresh (2026-12-14):**
  - WebSearch "Lysenstøen "New lower bounds for six small hypergraph Ramsey numbers" arXiv":
    arXiv:2611.25143 again; nothing newer.
  - WebSearch "R(6,6;4) lower bound hypergraph Ramsey projective line PGL(2,q) colouring
    2026": only arXiv:2611.25143 and unrelated papers.
  - WebSearch "Özdemir zenodo hypergraph Ramsey R(5,5;4) lower bound 49": found the
    Zenodo record below (via its DOI in arXiv:2611.25143).
  - WebSearch "hypergraph Ramsey number lower bound "R(6,6;4)" OR "R(5,6;4)" OR "R(5,5;4)"
    new colouring December 2026": arXiv:2611.25143 and arXiv:2605.04105 (asymptotic
    r_4(5,n) only, opened, no small values). No newer small-number bound found.
  - WebSearch "Radziszowski "Small Ramsey Numbers" dynamic survey DS1 revision hypergraph
    table": revision #18.
- **Sources opened 2026-12-14 (each through a fetch tool's summary):**
  - Lysenstøen, arXiv:2611.25143, re-read for details: Theorem 1 colourings are invariant
    under G(n,a) = {x -> a^i x + b}: C_37 (G(37,10), order 111, 78 triple orbits),
    C_70 (Z_69 + inf, G(69,4)), C_98 (Z_97 + inf, G(97,4)). 4-uniform ones are functions of
    the cross-ratio class on PG(1,q), q prime: PGL(2,q) for q = 193 (R(5,6;4) >= 195), 499
    and 599 (R(6,6;4) >= 601, found by probSAT in about 6*10^4 flips), PSL(2,199) "narrow
    classes" (43 unknowns) for R(5,6;4) >= 201. Appendix C lists PGL (5,5;4)-colourings at
    q = 7, 13, 17, 23, 47. Reported failures (family-only, no certificates): (5,6;4) PGL
    UNSAT for the primes 197..331 not found, PSL found only at 163, 167, 179, 191, 193, 199
    in 163..331; (6,6;4) on PG(1,701) no answer; (4,5;3) G(37,10) + fixed point UNSAT, Z_39
    and Z_43 no answer; (5,5;3) and (4,6;3) two-fixed-point families UNSAT. Only prime q
    are reported for the projective line.
  - K. Özdemir, "Lower bounds for the hypergraph Ramsey numbers R(5,5;4) and R(5,6;4) from
    PSL(2,q)-invariant colourings", Zenodo, 2026-10-27, doi:10.5281/zenodo.23689461:
    R(5,5;4) >= 49 (PSL(2,47), 10 orbits), R(5,6;4) >= 159 (PSL(2,157)), and a derived
    R(6,6;4) >= 317 with no colouring. It cites (garbled on the page) the survey's 35 and
    67 and an H. Yang Zenodo record (doi:10.5281/zenodo.22698342, not opened) with
    R(5,5;4) >= 36.
  - S. Radziszowski, Small Ramsey Numbers, Electron. J. Combin. Dynamic Survey DS1,
    revision #18 (2026-04-24), cs.rit.edu/~spr/ElJC/ejcram18.pdf: the fetched text stops in
    Section 5, before the hypergraph section 7, so its table could not be read here; the
    survey values above are as quoted by arXiv:2611.25143 and the Zenodo record.
  - K. Hashimoto, "Improved Constructive Lower Bounds for Small Hypergraph Ramsey Numbers"
    and Part II, Zenodo, Nov 2026, concept doi:10.5281/zenodo.24462206, code and witnesses at
    github.com/ramuza0113-sketch/ramsey-r664-621 (commit c3fddbe): R(6,6;4) >= 685 (PSL(2,683),
    checked here by crosscheck_hashimoto685.c), and many more claims not checked here, among
    them R(5,5;3) >= 110 and R(5,7;4) >= 711. Found on 2026-12-16, after our 633 result.
- **What is known:** best lower bounds R(4,5;3) >= 38, R(4,6;3) >= 71, R(5,5;3) >= 99,
  R(5,6;4) >= 201, R(6,6;5) >= 84 (arXiv:2611.25143); R(6,6;4) >= 685 (Hashimoto,
  Zenodo 2026, checked here; arXiv:2611.25143 has 601), R(5,5;4) >= 49
  (Özdemir, Zenodo 2026; also a PGL(2,47) colouring in arXiv:2611.25143); R(4,4;3) = 13
  (McKay and Radziszowski, as cited by arXiv:2611.25143).
- **Verdict:** open. Upper bounds are far away. This problem adds R(6,6;4) >= 633, which is
  not a record: K. Hashimoto's R(6,6;4) >= 685 (Zenodo doi:10.5281/zenodo.24462206, Nov 2026)
  beats it (RESULT.md), reproductions of three
  records, and family-only search evidence (RESULT.md).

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
