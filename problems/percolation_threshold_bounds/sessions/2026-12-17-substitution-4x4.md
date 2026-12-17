# Session: substitution-4x4 (2026-12-17)

Problem: [Rigorous bounds on the square-lattice site percolation threshold](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** Does Wierman's substitution method with 4x4 tiles, two stages LG -> H -> S
  (LG = Z^2 plus both diagonals in faces with i = j mod 2, the line graph of Z^2, site
  threshold exactly 1/2; H = Z^2 plus both diagonals in faces with i, j both odd), give
  p_c(S) <= 0.6463 when every partition law and every coupling is checked in exact integer
  arithmetic by code written here from the method description alone? This is the bound
  claimed in the unreviewed, AI-generated preprint hexagon:2611.00065v1 (Niedbala Giraudin,
  Nov 2026); the peer-reviewed record is 0.666894 (Wierman-Oberly 2024).
- **Hypotheses:** independent site percolation on the lattices above; tiles z + {0..3}^2 +
  4Z^2 with z = (0,0) for stage 1 and z = (1,1) for stage 2; the compared object is the
  partition of a tile's ghosts (vertex, crossing edge) by open paths inside the tile; a
  monotone coupling tile by tile (Strassen) carries percolation from G at p to G' at p'.
  p_c(LG) = 1/2 (Kesten 1980 via the line-graph identity).
- **Why it matters:** an independent exact check of an unreviewed bound that beats the
  published 0.666894; if it holds it is a rigorous reproduction (not new: the preprint, and
  later AI-agent claims down to 0.6198, exist). If it fails, the preprint has an error.
- **First experiment:** 2x2 tiles, stage 2 only, at the preprint's parameters (H at 0.586668
  -> S at 0.6795 holds, 0.6794 fails), as a calibration of the code; then the 4x4 chain at
  0.50001 -> 0.5755 -> 0.6463 and the failing neighbours 0.5754 / 0.6462.
- **Falsified if:** an exact max-flow at (0.50001, 0.5755) or (0.5755, 0.6463) falls short of
  the total mass, or the partition laws differ from the preprint's counts (16977 / 13823 / 12061
  / 8051 partitions).
- **Stop when:** both stages are certified with a flow certificate that verify.py rechecks, or
  a stage fails; at most 75 minutes. Then try one cheap improvement (another intermediate
  lattice or a third stage) only if time is left.
- **Changed since earlier attempts:** first attempt in this lab.

## Outcome

Confirmed, as a reproduction: the 4x4 chain is valid and certified in exact integers.
- Calibration 2x2 H(0.586668) vs S: holds at 0.6795, fails at 0.6794 (`search.py calibrate`).
- 4x4 partition and orbit counts match the preprint exactly (16977/13823, 2265/1851, 300547
  arcs; 12061/8051, 1625/1105, 135731 arcs).
- LG(0.50001) <= H(0.5754) and H(0.5754) <= S(0.64614) hold (0.5753 and 0.64612 fail), so
  p_c(site, Z^2) <= 0.64614; the preprint's 0.5755 / 0.6463 split also checks (0.6462 fails,
  deficit 6.2e-5, as it reports). Certificate in result.json, rechecked by verify.py in 6 s.
- Cheap extra: a one-stage lower bound S(p) <= LG(1/2) fails at p = 0.53 already (deficit 8%).
- Not new: unreviewed AI-agent claims already reach 0.6275 and a Lean-checked 0.6198.

## Next question

Do 4x6 tiles (2^24 states, a C or numba enumerator, a sparse-poset max-flow) push the same
two-stage chain below 0.6198, or is a different intermediate lattice needed?
