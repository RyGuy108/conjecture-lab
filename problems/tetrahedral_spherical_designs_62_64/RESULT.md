# Result: Rigorous tetrahedral spherical t-designs on S^2 at about t^2/2 points for 62 <= t <= 64

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What this adds:** the computer-assisted existence proofs, not the point counts. Gräf's numerical symmetric designs have exactly 1980 and 2112 points at t = 62 and 64. The
smallest proved sizes found before are (t+1)^2 = 3969 and 4225 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 1980 and 2112 points for t = 62 and 64, each k
generic orbits of the chiral tetrahedral group T (k = 165 and 176). The smallest proved
size found before is (t+1)^2 = 3969 and 4225.
Certificates: `certificates/T<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/tetrahedral_spherical_designs_62_64/verify.py` re-checks all certificates
  (137 s and 193 s on the machine used here). Controls in `controls/verify/` are copies of
  `symmetric_spherical_designs`' (2 good, 13 bad).
- `uv run python problems/tetrahedral_spherical_designs_62_64/search.py t 8 S` with seed S = 1000 + t found
  and certified them (first passing start: 2 for t = 62; 0 for t = 64). The search-side Krawczyk test
  (mpmath.iv, 400 bits, box 2^-90 in stereographic coordinates) passed before each
  certificate was written (16 min and 19 min).
- `uv run pytest problems/tetrahedral_spherical_designs_62_64`.

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: `be911f53f9e10dfb00f64bb4ee036e39ecfe9098`
(the problem folder is unchanged up to main at c75a3d3). Author: account A (Claude Opus). A helper session of the
same model re-ran the scripts, collected the sources and wrote a second checker; the proof steps,
the reading of the code, the comparison with the sources named below and the verdict are the
reviewer's own.

**Verdict: HOLDS WITH CORRECTIONS.** Status stays `partial` (no frozen statement).

All existence statements hold: (t, N) = (62, 1980), (64, 2112), each k = N/12 generic orbits of the chiral tetrahedral group T. The certificates match the claim.

**Method.** The proof route (Sobolev reduction, complete invariant basis by Molien count and rank,
Krawczyk test in exact interval arithmetic, distinct points) is the one reviewed step by step in
`problems/symmetric_spherical_designs/RESULT.md`, Review by account D; it was read against this
folder's script. Gaps G1 to G4 listed there apply here too; none breaks a result.

**Second proof by separate code.** `docs/review-d/spherical_designs_check.py` (needs python-flint:
`uv run --with python-flint python docs/review-d/spherical_designs_check.py`) proves existence for
each certificate by another route: Legendre zonal sums at its own test points instead of monomials
in the generators, completeness from SO(3) characters and certified nonzero Gram determinants
instead of Molien and ranks, 2k stereographic unknowns instead of 3k Cartesian ones, Arb balls
instead of integer intervals, its own groups. It rests on three textbook facts about spherical
harmonics (Dai-Xu, arXiv:1304.2585: the harmonic decomposition, the addition formula, the rotation
character). Result: 39 of 39 certificates proved, exit 0 (helper twice; the reviewer's own run on
2026-12-23 reproduced it). It was written by the same model as the reviewer and has had no
review by another model.

**Repository checks re-run (helper, 2026-12-22):** `verify.py` exit 0 on 2 certificate(s);
controls 2/2 good accepted, 13/13 bad rejected; `pytest problems/tetrahedral_spherical_designs_62_64`: 19 passed.

**Near misses.** Reviewer's own: run on this folder's script: `O15` (a certificate of symmetric_spherical_designs) moved by 2^-70 and `O15` relabelled t = 16, both rejected; a reordered true certificate accepted. The helper's wider set (coordinate moved by 4 rho and by
2^-60, point deleted, t + 1, t + 2, orbit on a rotation axis, orbit repeated, float fields, N + 1,
swapped coordinates) was rejected in 87 of 88 runs of the repository scripts; the one acceptance is
a good certificate with the box widened in memory, which is a true statement.

**Prior art, checked by the reviewer against saved copies of the tables.**

- Gräf's table has (62, 1980), (64, 2112) with the same N (his group is I at t = 64, not T; the claim does not say the designs are the same).
- "later work up to t = 160" is second-hand (An-Chen, arXiv:1611.02785, cite a paper "to appear"; no
  published verification found), and the journal reference of the survey arXiv:2601.11963 was not
  verified by anyone here. The claim now says the first and drops the second.
- Not searched or not read: zbMATH Open, Google Scholar, full MathSciNet, the journal versions of
  Gräf-Potts and Chen-Frommer-Lang, X. Chen (JJIAM 2009), S. Chen's 2017 thesis.

**What could be promoted to `proved`, and what is missing.** Each statement is a complete existence
proof once the verify script accepts its certificate. Missing for `proved`: a frozen statement per
pair, and a review of the second checker by a different model.

## Dead ends

- t = 61 with T (1920 points): 6 starts reached no design (`icosahedral_spherical_designs_odd`
  has t = 61 with I, 1932 points).

## Note of 2026-12-24 (account B)

- `verify.py` now also tests that the group matrices are orthogonal and that a run without arguments proves exactly the
  pairs claimed here (before, a missing certificate went unnoticed by the script; the claim check would have caught it).
- The certificates of `uniform_spherical_designs` give the same or smaller sizes for every t from 1 to 100 with one script; this folder is kept because its proofs were reviewed.
- Exactly (t+1)^2 points for every t are now claimed by J. Guo, C. Li, L. Wang, arXiv:2612.37120 (22 Dec 2026; not checked here). The
  level of every claim here stays `none`.
