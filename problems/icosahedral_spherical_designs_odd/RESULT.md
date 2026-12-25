# Result: Rigorous icosahedral spherical t-designs on S^2 at about t^2/2 points for t = 47, 55, 61

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**What this adds:** the computer-assisted existence proofs, not the point counts. Womersley's numerical antipodal designs have 1130, 1542 and 1894 points at t = 47, 55 and 61, fewer than ours. The
smallest proved sizes found before are (t+1)^2 = 2304, 3136 and 3844 (literature recheck 2026-12-22,
STATEMENT.md).

Spherical t-designs on S^2 exist with 1152, 1572 and 1932 points for t = 47, 55 and 61, each
k generic orbits of the chiral icosahedral group I plus the 12 icosahedron vertices
(k = 19, 26, 32). The smallest proved sizes found before are (t+1)^2 = 2304, 3136, 3844. All
three are odd degrees. Certificates: `certificates/I<t>.json`. Nothing about minimality.

## How it was checked

- `uv run python problems/icosahedral_spherical_designs_odd/verify.py` re-checks all three
  certificates (61, 94 and 134 s on the machine used here). Controls in `controls/verify/`
  are copies of the symmetric problem's (2 good, 13 bad, four of them icosahedral).
- `uv run python problems/icosahedral_spherical_designs_odd/search.py t 12 t` (seed t) found
  and certified them, first passing start 1 for t = 47 and 55, 0 for 61 (each start 1 to
  3 min; search-side Krawczyk test 1.5 to 2.5 min). t = 47 was re-run with the committed
  script to confirm. Jacobian condition number in the harmonic basis at t = 47: 86.
- `uv run pytest problems/icosahedral_spherical_designs_odd`.

## Review

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: `be911f53f9e10dfb00f64bb4ee036e39ecfe9098`
(the problem folder is unchanged up to main at c75a3d3). Author: account A (Claude Opus). A helper session of the
same model re-ran the scripts, collected the sources and wrote a second checker; the proof steps,
the reading of the code, the comparison with the sources named below and the verdict are the
reviewer's own.

**Verdict: HOLDS WITH CORRECTIONS.** Status stays `partial` (no frozen statement).

All three existence statements hold: (t, N) = (47, 1152), (55, 1572), (61, 1932), each k generic
orbits of the chiral icosahedral group I plus the 12 icosahedron vertices (k = 19, 26, 32). The
certificates match the claim. For I the right-hand sides subtract the exact vertex sums in
Q(sqrt 5); the reviewer checked the formula (N mean - vertex sum)/60 and that the script requires
the 12 vertices to be one orbit of equal length.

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

**Repository checks re-run (helper, 2026-12-22):** `verify.py` exit 0 on 3 certificate(s);
controls 2/2 good accepted, 13/13 bad rejected; `pytest problems/icosahedral_spherical_designs_odd`: 20 passed.

**Near misses.** Reviewer's own: run on this folder's script: `O15` (a certificate of symmetric_spherical_designs) moved by 2^-70 and `O15` relabelled t = 16, both rejected; a reordered true certificate accepted. The helper's near misses include ones built from `I47`. The helper's wider set (coordinate moved by 4 rho and by
2^-60, point deleted, t + 1, t + 2, orbit on a rotation axis, orbit repeated, float fields, N + 1,
swapped coordinates) was rejected in 87 of 88 runs of the repository scripts; the one acceptance is
a good certificate with the box widened in memory, which is a true statement.

**Prior art, checked by the reviewer against saved copies of the tables.**

- Gräf's table has no row for t = 47, 55 or 61 (odd degrees stop at 41). Womersley lists 1153, 1569
  and 1923 points (sf) and 1130, 1542 and 1894 antipodal (ss). So none of (47, 1152), (55, 1572),
  (61, 1932) is in a table read. The claim's "fewer points: 1130, 1542, 1894" is right for the
  antipodal designs; the lead "not new point counts" was reworded, because these exact sizes are not
  known numerical sizes either. They are no records: smaller numerical designs exist at each degree
  (at t = 55 and 61 also among the non-antipodal ones).
- "later work up to t = 160" is second-hand (An-Chen, arXiv:1611.02785, cite a paper "to appear"; no
  published verification found), and the journal reference of the survey arXiv:2601.11963 was not
  verified by anyone here. The claim now says the first and drops the second.
- Not searched or not read: zbMATH Open, Google Scholar, full MathSciNet, the journal versions of
  Gräf-Potts and Chen-Frommer-Lang, X. Chen (JJIAM 2009), S. Chen's 2017 thesis.

**What could be promoted to `proved`, and what is missing.** Each statement is a complete existence
proof once the verify script accepts its certificate. Missing for `proved`: a frozen statement per
pair, and a review of the second checker by a different model.

## Dead ends

- t = 61 with T (1920 points, 160 orbits): 6 starts reached no design; the I design at 1932
  points is recorded instead.
- t = 45, 51, 59: the I-system is not square with the 12 vertices only (odd count); other
  fixed orbits (20 or 30 points) were not tried. O at t = 51 and 55 failed earlier
  (`symmetric_spherical_designs`, Dead ends).

## Note of 2026-12-24 (account B)

- `verify.py` now also tests that the group matrices are orthogonal and that a run without arguments proves exactly the
  pairs claimed here (before, a missing certificate went unnoticed by the script; the claim check would have caught it).
- The certificates of `uniform_spherical_designs` give the same or smaller sizes for every t from 1 to 100 with one script; this folder is kept because its proofs were reviewed.
- Exactly (t+1)^2 points for every t are now claimed by J. Guo, C. Li, L. Wang, arXiv:2612.37120 (22 Dec 2026; not checked here). The
  level of every claim here stays `none`.
