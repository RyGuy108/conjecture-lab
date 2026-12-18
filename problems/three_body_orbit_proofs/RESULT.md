# Result: Existence proofs for numerically found three-body periodic orbits

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Computer-assisted existence proofs, checked by verify.py in exact integer arithmetic, for
four equal-mass free-fall periodic orbits of Hristov, Hristova, Dmitrašinović and Tanikawa
(arXiv:2308.16159). For each seed (x0, y0, T0) in result.json there are (x, y, T) with
|x - x0|, |y - y0| <= 2^-90 and |T/2 - T0/2| <= 2^-90 such that the free fall from (x, y)
is collision-free, not an equilibrium, and periodic with period T:

| name | source | new? | every squared pair distance, all time, at least |
|---|---|---|---|
| selfdual_1 | Table 2, self-dual 1 | no: control (Takimoto 2026, Euler row 1) | 9/100000 |
| table1_ic2 | Table 1, i.c. 2 (same orbit as i.c. 1) | as far as checked | 1/2000000000 |
| table1_ic4 | Table 1, i.c. 4 (same orbit as i.c. 3) | as far as checked | 9/100000000 |
| selfdual_5 | Table 2, self-dual 5 | as far as checked | 3/100000000 |

"As far as checked" means: not among the orbits certified in the sources listed in
STATEMENT.md (searched 2026-12-18); MathSciNet, zbMATH and a full cross-match of sol_80.txt
against the certified records' files were not searched. Nothing is claimed about
uniqueness, least period or stability.

## How it was checked

`uv run python problems/three_body_orbit_proofs/verify.py` re-runs every proof from the
seeds and parameters in result.json (in parallel, one process per orbit; 2 to 5 minutes per
orbit on one core of the 4-core machine used here). `search.py` chooses the parameters:
`uv run python problems/three_body_orbit_proofs/search.py selfdual_1 table1_ic2 table1_ic4 selfdual_5`.

The argument, as verify.py implements it:

1. **Brake lemma.** Total linear and angular momentum vanish for all time (zero initial
   velocities, centre-of-mass frame). Suppose the motion is collision-free on [0, tau] and
   at time tau three of (v1x, v1y, v2x, v2y) vanish while the coefficient of the fourth in
   the angular momentum is nonzero. Then the angular momentum forces the fourth to vanish,
   and linear momentum gives v3 = 0, so all velocities vanish at tau. The equations are
   reversible, so q(tau + s) = q(tau - s); hence q(2 tau) = q(0) with zero velocities, and
   the motion is periodic with period 2 tau, collision-free for all time, and is not an
   equilibrium because the initial acceleration is nonzero (checked).
2. **Validated flow.** Fixed-point interval arithmetic on Python integers (precision 2^-192
   to 2^-224), every operation rounded outward. Each Taylor step (order 24) first finds a
   box W with X + [0, h] f(W) inside the interior of W, so the solution exists on the step
   and stays in W, which also bounds all pair distances away from zero; the Lagrange
   remainder is evaluated on W. The set of states reached from the parameter box is kept as
   c + C (u - u0) + B r, r in a box (Lohner's QR method; the inverse of the nearly orthogonal
   B is enclosed rigorously). The derivative of the step map over the hull comes from an
   order-12 Taylor expansion of the variational equation, whose remainder is bounded with a
   Gronwall estimate in a scaled norm; the mean value theorem then makes each step hold for
   every parameter in the box.
3. **Brouwer test.** With w = (x, y, tau), the three chosen velocities satisfy
   F(w) in F0 + Cf (w - w0) + E for every w in the box. For a rational Q with det Q != 0,
   -Q (F0 + E) + (I - Q Cf)[-r, r] inside (-r, r) shows that w -> w - Q F(w) maps the box
   into itself, so F has a zero there (Brouwer).

Known-good control: controls/verify/good/selfdual_1.json. Known-bad controls: the same seed
with x moved by 10^-14 (the test fails), a float literal, a repeated velocity component,
and a radius of 1. test_problem.py also checks the interval operations and the rigorous
matrix inverse against exact rationals on random inputs, and that search.py reproduces the
recorded control.

Seeds come from the paper's tables (35 digits); the database files could not be
downloaded from this machine.

## Review

Not reviewed.

## Dead ends

- Self-dual 4 (Table 2): certified by verify.py with 256 bits, order 32, variational order
  10, step tolerance 2^-230, radii 2^-90 (18,865 steps, about 70 minutes), above the
  lab's 10-minute verify limit, so left out of result.json and the claim. At 192 bits the
  Brouwer test fails (ratio 3.2).
- Self-dual 6 and 7: the Brouwer test fails at 192 bits (ratios 83 and 31); 224-bit runs
  did not finish within 13 minutes and were stopped.
- Self-dual 2, 3 and 8 were not tried: Takimoto (2026) already certifies them (with 1, 9,
  27 and 28; STATEMENT.md).
- Cost driver: every orbit here has a close binary encounter (pair distance 2*10^-5 to
  3*10^-4 in a float scan), where steps shrink to about 2^-25. A regularised formulation
  would likely be much faster.
- An earlier version multiplied interval powers h^(N+1) with fixed-point rounding, which
  lost all precision at small steps; verify.py now multiplies by the exact rational h^(N+1).
