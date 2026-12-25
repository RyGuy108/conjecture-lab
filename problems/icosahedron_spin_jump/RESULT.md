# Result: Magnetization jump of the classical Heisenberg antiferromagnet on the icosahedron

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

With H_h = sum over the 30 edges of s_i.s_j - h M on the icosahedron graph, unit vectors s_i, M = sum of s_i^z:

- For no real h does a ground state have 4.7228 <= M <= 5.0992.
- There is exactly one field h* with M < 4.7228 in all ground states below it and M > 5.0992 in all ground states above
  it, and 2.93806 < h* < 2.93808. In units of the saturation field 5 + sqrt 5: 0.40602 < h*/h_sat < 0.40604.
- At h* both kinds of ground state exist, and the magnetization jumps by more than 0.3850. (From the window alone: 0.3764.)
- Every state with M >= 5 has exchange energy H_0 >= -5 sqrt 5 + (M - 2) + (4 + sqrt 5)(M - 2)^2/20. For M > 5 equality holds only
  for the decagon states (STATEMENT.md) and the state with all spins along the field.
- For h* < h < 5 + sqrt 5 the ground states are exactly the decagon states with M = mu(h) = 2 + 10 (h - 1)/(4 + sqrt 5), and
  E(h) = -5 sqrt 5 - 2 h - 5 (h - 1)^2/(4 + sqrt 5). For h >= 5 + sqrt 5 only the state with all spins along the field is one.
- So there is no jump above h*, at saturation included. The upper end of the jump is exactly mu(h*), and 5.10782 < mu(h*) < 5.10786.
- On the way: E(2.938069) >= -20.068083. The two test states show E(2.938069) <= -20.06808028.

This is the jump reported in Phys. Rev. Lett. 94, 207203 (2005) from numerical minimization (there B_c = 2h* = 5.87614, M from
4.71461 to 5.10784, and the same high-field states). The formulas for the high-field states are in arXiv:1410.3444. The novelty level is "none": no complete novelty record has been made (STATEMENT.md).

Not shown: that there is no other jump at a field between 0 and h*, what the ground states below h* look like, the exact lower end of
the jump, the exact h*.

## How it was checked

| What | Where | Checked by |
| --- | --- | --- |
| the graph, the test states, all inequalities of the deduction | result.json | verify.py (Fractions), check2.cpp (fixed point with error bound) |
| the two polynomial identities | result.json | verify.py (basis z, u, conj(u), class sums), check2.cpp (x, y, z, every coefficient) |
| the eight positive definite matrices | result.json | verify.py (integer Cholesky with remainder), check2.cpp (congruence, diagonal dominance) |
| above the jump: the 77 positive definite matrices over Q(sqrt 5) | branch.json.gz | verify_branch.py (leading minors, exact), check_branch.cpp (congruence, diagonal dominance, with error terms) |
| above the jump: the identity for the average over the automorphisms | branch.json.gz | verify_branch.py (class sums, integers), check_branch.cpp (all 120 images in x, y, z, modulo seven primes with a size bound) |
| above the jump: the 73 relations, the ten-vertex graph, the numbers | branch.json.gz, result.json | verify_branch.py, check_branch.cpp |
| the lemmas and displayed formulas of PROOF.md, on explicit states | PROOF.md | check_lemmas.py (floating point; a test of the text, not a proof) |
| the argument from these facts to the theorems | PROOF.md | see Review |

```sh
uv run python problems/icosahedron_spin_jump/verify.py        # 15 to 25 s
cd problems/icosahedron_spin_jump
g++ -O2 -std=c++17 -o /tmp/check2 check2.cpp && /tmp/check2 result.json    # 10 to 17 s
cd ../..
uv run python problems/icosahedron_spin_jump/verify_branch.py      # 4 to 6 s
cd problems/icosahedron_spin_jump
gunzip -c branch.json.gz > /tmp/branch.json
g++ -O2 -std=c++17 -o /tmp/check_branch check_branch.cpp && /tmp/check_branch /tmp/branch.json result.json    # 15 to 25 s
uv run python problems/icosahedron_spin_jump/check_lemmas.py       # 20 to 30 s; with --controls 40 to 50 s
uv run conjecture-lab check          # all problems
uv run pytest problems/icosahedron_spin_jump
```

Run on 2026-12-24 with Python 3.13.18 and g++ 13.3.0 on one core of a 2.6 GHz Xeon. Output of verify.py:

```text
two certificates with matrices of sizes 555, 468, 270, 92; 485 classes of monomials compared
CLAIM: E(2938069/1000000) >= -20068083/1000000
CLAIM: for no real h does a ground state of H_h on the icosahedron graph have magnetization M with 47228/10000 <= M <= 50992/10000
CLAIM: critical field h* > 293806/100000
CLAIM: critical field h* < 293808/100000
CLAIM: magnetization jump at h* > 3764/10000
```

Output of check2, which is not run by `conjecture-lab check`, but by pytest where g++ is present:

```text
graph, test states and deduction hold: M = 4.7146149111, 5.1078381540; H = -20.068080279477, -20.068080280476; bound on the window -20.068079947032
window_certificate: matrix of size 555 positive definite (dominance margin 1.000)
window_certificate: matrix of size 468 positive definite (dominance margin 1.000)
window_certificate: matrix of size 270 positive definite (dominance margin 1.000)
window_certificate: matrix of size 92 positive definite (dominance margin 1.000)
window_certificate: identity holds, 113680 Cartesian monomials compared
energy_certificate: matrix of size 555 positive definite (dominance margin 1.000)
energy_certificate: matrix of size 468 positive definite (dominance margin 1.000)
energy_certificate: matrix of size 270 positive definite (dominance margin 1.000)
energy_certificate: matrix of size 92 positive definite (dominance margin 1.000)
energy_certificate: identity holds, 113680 Cartesian monomials compared
ACCEPTED: window [47228/10000, 50992/10000], h* in (293806/100000, 293808/100000), jump > 3764/10000
```

A build with `-fsanitize=undefined` gives the same output and no report (34 s).

Output of verify_branch.py:

```text
77 positive definite matrices of total size 476; 1467 classes of monomials compared
premises from result.json, checked by verify.py: the window and the bounds for h*
CLAIM: no state with M >= 5 has H_0 < -5 sqrt(5) + (M - 2) + (4 + sqrt(5)) (M - 2)^2 / 20
CLAIM: no state with M > 5 has H_0 = -5 sqrt(5) + (M - 2) + (4 + sqrt(5)) (M - 2)^2 / 20, except the decagon states and the state with all spins up
CLAIM: upper end of the magnetization jump at h* > 510782/100000
CLAIM: upper end of the magnetization jump at h* < 510786/100000
CLAIM: magnetization jump at h* > 3850/10000
```

Output of check_branch, which pytest runs where g++ is present:

```text
graph and ring hold
deduction holds: upper end between 510782/100000 and 510786/100000, jump > 3850/10000
73 relations hold
77 matrices positive definite (smallest dominance margin 1.000)
identity holds: 373578 Cartesian monomials compared, 163 with a nonzero coefficient; coefficients below 2^323, modulus above 2^426
ACCEPTED: H_0 >= -5 sqrt 5 + (M - 2) + (4 + sqrt 5)(M - 2)^2 / 20 for M >= 5, and the relations for equality
```

A build with `-fsanitize=undefined` gives the same output and no report (18 s).

`check_lemmas.py` tests the text of PROOF.md: 92 statements, about 115000 cases. The graph comes from the coordinates of the regular
icosahedron, energies from sums over edges, ground states at 18 fields from minimization with 60 random starts each, and the certificates are evaluated at random
states. It found no wrong formula. With `--controls` it replaces each of the 58 printed formulas and numbers by a wrong one, and every change is noticed.
pytest runs both. What it does not reach is listed at the top of PROOF.md.

**Controls.** The good control is another certificate, from a rerun of `builder/`, with a weaker statement. There are 17 bad
ones, and both checkers reject each of them: g or the energy floor raised by 10^-9; one matrix entry changed by one unit of
the common denominator (about 10^-24 and 10^-21), in each certificate; an edge switch that keeps the graph 5-regular; the graph relabelled; a
test spin off the sphere by one unit in a numerator; a window wider by 0.0001 on either side; a bracket for h* that is
too narrow; a block missing, a block truncated, no blocks, an entry given twice, a float, a file cut short; and
one in which weight is moved between two entries so that the identity stays true while a matrix is no longer positive
definite.

*Controls for the branch above the jump.* The good control is a certificate from a rerun of `builder/branch/` with other rounding,
renamed sites and weaker bounds. There are 21 bad ones, and both checkers reject each of them. Among them: one matrix entry changed by one unit of the common
denominator (about 4 * 10^-85), in the rational or in the sqrt 5 part; one coefficient of a form; the denominator plus 1; blocks that are not positive definite but cancel, so
that the identity stays true; a block with the entry 2 - sqrt 5, which is negative for the root used and positive for the other one; a form with a
zero matrix, which would let any relation be "shown"; a relation missing, changed, or with a map that is not an automorphism; a 5-regular
graph that is not the icosahedron; bounds one unit too sharp; missing blocks, a wrong factor, a float, a cut file.

*Two further checks in floating point, not kept here.* The average over the 120 images was evaluated directly, with 120 digits, from the record at two random states
(M = -0.70 and M = 7.89), with the automorphisms from networkx: it agrees with f to 10^-116, while p itself varies between images from 8.1 to 20.5 and from 6.9 to 16.5.
And 40 constrained minimizations of f at each of 20 values of M found the minimum 0 to rounding for 4.93 <= M < 12, -0.006 at M = 4.9 and -0.028 at M = 4.8.

The script of the pilot work, which has a third expansion code, accepted the window certificate in its original
format (13 s, run again on 2026-12-24; its positivity step uses floats, so it is not kept here).

**What the two checkers share:** the file result.json, its reading as orbits of matrix entries (written twice), and the
author. verify_branch.py and check_branch.cpp share the file branch.json.gz, the bounds for h* read from result.json, and the author.

`search.py` looks for low-energy states numerically. Near h* it finds only the two known local minima among the lowest values
(200 random starts at each of 6 fields, 17 s). This is evidence, not part of the proof.

`builder/README.md` and `builder/branch/README.md` say how to make the certificates again (about 2 and 4 minutes).

## Review

Review: one reading by a second agent of the same model on 2026-12-24, both parts, with separate check code: no error found. No person and no
other model has read it; the deduction in PROOF.md and the four checkers still need that.

## Dead ends

From the notes of the pilot work (floating point, not repeated here):

- One Lagrange multiplier per spin (the diagonal semidefinite bound) fails in a field: it does not see that spins have only
  three components.
- Sums of squares with monomials of degree at most 2 are not enough at the jump: the bound is lower than the energy of the test
  states by 0.008 to 0.010 for every c that was tried.
- With degree 3 on single sites and edges but no triangles, a jump can be shown (at c = 1/2, m = 4.925, h0 = 2.938), but only
  the window 4.877 to 4.973. That certificate is implied by the one here and is not stored.
- The general solver clarabel stalled on this problem with a wrong fourth digit; the small solver in `builder/ipm.py` did not.
- "Exactly one jump" needs, in addition, that E is differentiable on (0, h*). No certificate for that was tried here. Above h* it is
  shown in part 2 of PROOF.md.
