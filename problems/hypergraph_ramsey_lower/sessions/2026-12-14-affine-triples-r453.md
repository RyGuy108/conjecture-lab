# Session: affine-triples-r453 (2026-12-14)

Problem: [Small hypergraph Ramsey numbers: new lower bounds](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a colouring of the triples of a 38-to-44-point set with no colour-0
  K_4^(3) and no colour-1 K_5^(3) that is invariant under G(n,a) = {x -> a^i x + b} on Z_n
  (plus 0 or 1 fixed points), for the (n, a, fixed) not reported in arXiv:2611.25143? Any
  such colouring on N >= 38 points gives R(4,5;3) >= N + 1 > 38.
- **Hypotheses:** colour constant on G(n,a)-orbits of triples; s = 4, t = 5; the fixed
  points are fixed by every group element. One clause per orbit of 4- and 5-subsets.
- **Why it matters:** R(4,5;3) >= 38 (arXiv:2611.25143, G(37,10) on Z_37) is the record;
  the paper reports G(37,10) with one fixed point UNSAT and Z_39, Z_43 timed out without
  naming the multipliers.
- **First experiment:** reproduce the 37-point colouring (G(37,10), 78 triple orbits), then
  Z_37 + 1 fixed point with a of order 4 and 2 and 1, then Z_n for n = 38..44 and
  Z_(n-1) + 1 with every cyclic multiplier subgroup, CaDiCaL with a 60-120 s cap each.
- **Falsified if:** every instance is UNSAT or times out (family-only evidence, no upper
  bound).
- **Stop when:** a verified colouring on >= 38 points, or the sweep over n <= 44 ends
  (about 30 minutes of compute).
- **Changed since earlier attempts:** first attempt here; the paper's failed families were
  G(37,10) + fixed point (UNSAT) and unnamed Z_39, Z_43 searches. (Note: the reproduction
  and the two Z_37 + 1 runs with a = 6, 36 were run a few minutes before this contract was
  written, as encoding checks.)

## Outcome

- Reproduced R(4,5;3) >= 38: G(37,10) on Z_37 gives 78 triple orbits (as in
  arXiv:2611.25143) and CaDiCaL finds a colouring in 3 s (`search3.py --s 4 --t 5 --n 37
  --a 10`); it is in result.json and verify.py checks it with no symmetry assumption.
- 38 points, all UNSAT (no certificates, family-only): Z_37 + 1 fixed point with G(37,6)
  and G(37,36); Z_38 with G(38,3), G(38,5), G(38,27). Z_38 with G(38,7): no answer in
  60 s (at first the cap failed: python-sat's interrupt does not stop CaDiCaL, fixed by
  running the solver in a child process).
- Stopped early: the core went to the R(6,6;4) runs (session projective-line-4-uniform),
  so Z_38 with smaller groups and Z_39..Z_41 were not run.

## Next question

Is there a G(38,7)- or G(39,a)-invariant (4,5;3)-colouring of the triples (CaDiCaL with a
longer cap, or the tabu search of probsat.c on the CNF)?
