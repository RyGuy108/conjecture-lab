# Result: Rigorous bounds on the square-lattice site percolation threshold

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Reproduction, not a new record: p_c(site, Z^2) <= 0.64614 (= 32307/50000), proved by Wierman's
substitution method with 4x4 tiles in two stages, LG at 0.50001 -> H at 0.5754 -> S at 0.64614,
with every partition law and the coupling checked in exact integers by `verify.py`. This is
below the peer-reviewed 0.666894 (Wierman-Oberly 2024) and agrees with (and very slightly
sharpens, by re-splitting the stages) the 0.6463 of the unreviewed, AI-generated preprint
hexagon:2611.00065v1 that used the same chain. It does not beat later unreviewed AI-agent
claims (0.6275, hexagon:2612.00400v2; Lean-checked 0.6198, github dsnsgithub/percolation-lean).
No lower bound was obtained (published 0.556, van den Berg-Ermakov 1996).

Lattices (vertex set Z^2, nearest-neighbour edges; a face [i,i+1]x[j,j+1] may carry both
diagonals): S none; H the faces with i, j both odd; LG the faces with i = j (mod 2). LG is the
line graph of Z^2, so p_c(site, LG) = 1/2 (Kesten 1980).

## How it was checked

- Code written here from the method description (the preprint's code was not read).
  `search.py` enumerates the 2^16 states of a tile, builds the ghost-partition laws as integer
  polynomials in p, groups them into D4 orbits and runs an exact integer max-flow (networkx
  preflow-push, Python integers) from the orbits of G to the orbits of G'. Counts match the
  preprint exactly: stage 1 16977 (LG) / 13823 (H) partitions, 2265 / 1851 orbits, 300547 arcs;
  stage 2 12061 (H) / 8051 (S), 1625 / 1105 orbits, 135731 arcs.
- Calibration: 2x2 tiles, H at 0.586668 against S holds at 0.6795 and fails at 0.6794
  (consistent with Wierman 1995's 0.679492; the 0.586668 is the preprint's parameter).
- Thresholds on the grids tried (exact max-flow; deficit = missing flow over total mass):
  stage 1 LG(0.50001) <= H(q) holds at q = 0.5754, 0.5755, fails at 0.5753 (7.7e-5), 0.5752,
  0.5750, 0.5745; stage 2 H(0.5755) <= S(q) holds at 0.6463, fails at 0.6462 (6.2e-5), as the
  preprint says; H(0.5754) <= S(q) holds at 0.64614, 0.64615, 0.64618, 0.6462 and fails at
  0.64612 (1.8e-5) and 0.6461 (6.1e-5).
  `python problems/percolation_threshold_bounds/search.py stage H S 4 1 1 0.5754 0.64614,0.64612`
- `result.json`: the two flows (5736 and 3627 orbit arcs; each flow value stored in hex as a
  multiple of the stage's "unit", the gcd of its values). Rebuild with
  `python problems/percolation_threshold_bounds/search.py chain 4 0.50001 0.5754 0.64614`
  (tools venv with numpy and networkx; about 2 minutes on one core).
- `verify.py` (exact integers, no max-flow, no code shared with search.py) re-enumerates both
  laws per stage, checks crossing edges of G are crossing edges of G', checks each arc is a
  refinement, spreads each arc over the 8 tile symmetries and checks the marginals equal the
  two laws exactly; it also checks the chain starts at LG with p > 1/2 and ends at S. About 6 s.
  Controls: one good 2x2 chain (bound 0.69) and nine bad ones (lowered bound with the same
  flow, an arc that is not a refinement, base at exactly 1/2, flow off by one, unit doubled,
  a one-stage LG -> S chain whose crossing diagonals are lost, bound mismatch, stages that do
  not chain, a float parameter).
- Lean: not built (not available on this machine).

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The bound was checked again by
separately written code, `docs/review-d/percolation_threshold_bounds_check.py`. It lists the states
of each tile with its own cluster search, shows that both laws are symmetric under the 8 symmetries
of the square, and compares the recorded weight of each symmetry class with its probability (4 s).
It refuses six changed records, among them a bound smaller by 1/50000. The step from the coupling to
percolation was also checked by hand and is written out at the top of the script. The docstring of
verify.py was read first, for the argument; its code was not used. Kesten's theorem is cited, not
checked. This is not a review of the statement or of the literature check.

## Dead ends

- 2026-12-17: a one-stage lower bound S(p) <= LG(1/2) on 4x4 tiles (if S percolated at p, LG
  would percolate at 1/2, which it does not) fails badly: deficit 8% at p = 0.53, 11% at 0.54,
  14% at 0.55 for both tile offsets (0,0) and (1,1). The substitution route to a lower bound
  needs a better comparison lattice or much larger tiles.
- 2026-12-17: re-splitting the 4x4 chain gains only 1.6e-4 over 0.6463 (stage 1 bottoms out at
  0.5754 on the 1e-4 grid). Further gains need larger regions: the next sizes (4x6, 6x6) have
  2^24 and 2^36 tile states and far larger partition posets; not attempted in this session.
- The van den Berg-Ermakov lower bound is a hand reduction to 13 inequalities; improving it
  needs new local analysis (their paper says the children of b_3 must be included), not just
  compute. Not attempted.
