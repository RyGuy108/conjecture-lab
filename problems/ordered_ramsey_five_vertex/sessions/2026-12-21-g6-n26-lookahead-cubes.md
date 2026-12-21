# Session: g6-n26-lookahead-cubes (2026-12-21)

Problem: [Ordered Ramsey numbers of two 5-vertex ordered graphs (Table 7 of arXiv:2511.04364)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** For n = 26 and G6 = {12,13,23,25,34,45}: (a) which symmetry reductions of the CNF search.build(26, 6) are sound beyond the colour swap already used; (b) does a lookahead split of that CNF (branching on the pairs that most shorten clauses, typically middle pairs) give cubes that CaDiCaL 1.7.3 decides within a per-cube time limit, and how many cubes are decided; (c) is there a K_26 colouring with no monochromatic increasing G6 inside a structured class (colourings invariant under the reversal i -> 27 - i, and small periodic classes), which would give R_ord(G6) >= 27?
- **Hypotheses:** As STATEMENT.md: all red/blue colourings of the pairs of [n]; a copy is an increasing 5-subset t1 < ... < t5 whose six G6 pairs have one colour; non-edges unconstrained. Structured classes are subsets of all colourings, so a SAT answer there is a genuine colouring (checked by verify.py), while UNSAT there says nothing about n = 26 in general.
- **Why it matters:** A K_26 colouring raises the published-and-ours lower bound 26 to 27. Decided cubes are partial evidence toward R_ord(G6) = 26; a refutation of every cube with LRAT proofs checked only by this folder's lrat_check.c would still be computational evidence, not a proof (AGENTS.md).
- **First experiment:** Check by computation whether reversal maps the G6 clause set to itself (with or without colour swap). Then reversal-invariant SAT at n = 24, 25 (calibration) and 26 with CaDiCaL, 120 s each. Then a C lookahead cuber on the n = 26 CNF, cubes at a few depths, a sample of cubes conquered at 20 to 60 s each.
- **Falsified if:** (b) sampled cubes at every depth tried time out, or the decided fraction extrapolates to far more than the budget; (c) the structured classes are UNSAT already at n <= 25 or time out at n = 26.
- **Stop when:** A verified K_26 colouring, or about 120 CPU-minutes in total (at most 2 processes, nice 10, timeouts).
- **Changed since earlier attempts:** Round 7 split on the pairs at vertex 1 (first pairs in the order) with no decided cube; this session splits by a lookahead score (dynamic, middle pairs), runs many short cubes, and adds structured classes not tried before (round 7 tried only colourings depending on j - i, largest K_14).

## Outcome

No answer at n = 26 in about 90 CPU-minutes, so R_ord(G6) >= 26 stands and nothing new is
claimed. (a) Reversal is not a symmetry (G6 reversed is {12,14,23,34,35,45}; no clause set is
mapped onto another), and colour refinement shows that, apart from the two pairs {1,25} and
{1,26} that occur in no clause, the CNF's automorphism group is {identity, colour swap}, which
one unit clause already breaks; the only freedom is which pair carries that unit
(`symmetry_g6.py`). (b) `cube_la.c` (lookahead cuber) with the unit moved to the middle pair
{13,14} branches on middle pairs; Knuth estimates put the pure lookahead tree at about 2^30
leaves; adaptive cube-and-conquer (`conquer_g6.py adapt`, 8 s per CaDiCaL run, split 4 levels
on timeout) under one random depth-10 cube refuted 865/4096 of it in 3,010 job-seconds (831
UNSAT cubes, all LRAT proofs accepted by this folder's lrat_check.c, so evidence only), about
20 times the rate with the unit at {1,2} (0.43% in 1,215 s). Extrapolated, a full refutation
needs on the order of 4,000 CPU-hours. (c) Reversal-invariant colourings stop at K_20 and
shift-invariant ones at K_15 to K_21 (P <= 12), so no structured witness for n = 26. Details
and commands: RESULT.md, Dead ends (fourth round); logs in runs/.

## Next question

With a cluster-scale budget, does adaptive cube-and-conquer with the unit at {13,14} refute
all 1,024 depth-10 cubes (about 4 CPU-hours each by this session's one sample), and can the
cube proofs be checked by an established checker (drat-trim's lrat-check or cake_lpr, which
would need the owner's yes to install) and joined with the tree into one certificate?
