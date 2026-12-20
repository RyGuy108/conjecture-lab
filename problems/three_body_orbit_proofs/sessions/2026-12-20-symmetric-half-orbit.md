# Session: symmetric-half-orbit (2026-12-20)

Problem: [Existence proofs for numerically found three-body periodic orbits](../STATEMENT.md). One bounded session, about 2.5 hours of one core.

## Contract

- **Question:** Can the reflection symmetry of self-dual orbits 4-7 (arXiv:2308.16159 Table 2: syzygy at T/4 for 4, 5, 6, isosceles at T/4 for 7) replace the brake test at T/2 by a test at T/4, and does that, with better-chosen box radii, prove self-dual 4, 6 and 7 in a few minutes each?
- **Hypotheses:** as in STATEMENT.md (planar, G = 1, unit masses, free fall from (x, y), (-1/2, 0), (1/2, 0); seeds read as exact decimals). New lemma: if the motion is collision-free on [0, s] and at time s the state is fixed by the reversing symmetry (q, v) -> (S q, -S v), S a reflection (with the swap of bodies 2 and 3 in the isosceles case), then the velocities vanish at 2 s and the motion has period 4 s.
- **Why it matters:** integrating to T/4 instead of T/2 halves the steps and passes only one of the two close binary encounters, so the derivative to invert is roughly the square root of the old one; self-dual 4, 6, 7 are the open rows of Table 2.
- **First experiment:** float check that the three symmetry conditions vanish at T/4 for self-dual 4-7 (and not for the centrally symmetric self-dual 1); then verify.py with test "syzygy"/"isosceles" on self-dual 5 (control, already proved by the brake test), 6, 7 and 4 at 192 bits, radii 2^-90.
- **Falsified if:** the symmetry conditions do not vanish at T/4 in floats, or the T/4 test still fails or still needs more than about 10 minutes per orbit.
- **Stop when:** self-dual 4, 6, 7 pass in a few minutes each, or about 2.5 hours.
- **Changed since earlier attempts:** the 2026-12-18 session tested only the brake conditions at T/2 and only radii 2^-90; this one uses the T/4 symmetry and also varies the radius (a 2^-70 run of the old test on self-dual 6 failed with a far larger ratio, so its error term grows faster than linearly in the radius, which points to smaller radii).

## Outcome

Confirmed. The syzygy (self-dual 4, 6, and 5 as a control) and isosceles (self-dual 7) conditions vanish at T/4 in floats and not for the centrally symmetric self-dual 1. With the reflection test at T/4, 192 bits, order 24, variational order 12, radii 2^-90, search.py certified self-dual 4 (step tolerance 2^-150, 237 s), self-dual 6 (2^-150, 302 s) and self-dual 7 (2^-140, 255 s); at 2^-140 self-dual 4 and 6 fail the Brouwer test (ratios 2.2 and 1.9). `uv run python problems/three_body_orbit_proofs/verify.py` re-proves all seven orbits in result.json in 3 min 55 s wall on 4 cores (5,029, 5,538 and 4,905 steps for 4, 6, 7; inclusion ratios at most 1.4e-3, 2.4e-3, 4.1e-3). The brake test at T/2 with radii 2^-70 still fails on self-dual 6.

## Next question

Do the remaining uncertified rows of Table 1 of arXiv:2308.16159 (the i.c.s not yet proved here or by Takimoto) have a reflection or central symmetry that the same T/4 test, or a point-reflection variant, can use?
