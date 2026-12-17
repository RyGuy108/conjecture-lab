# Halving lines: point sets with many halving lines (lower bounds on h(n))

- **Field:** math
- **Source:** Erdős–Lovász–Simmons–Straus halving-line problem; small-n bounds in Ábrego et al.
  (DCG 2012), Bereg–Haghpanah (CALDAM 2020; DAM 2022), Rodrigo–Lantarón–López (Axioms 2025, 2026)
- **Added:** 2026-12-17

## Statement

Let P be a set of n points in the plane with no three collinear. A *halving line* of P is a
line through two points of P with (n-2)/2 points of P strictly on each side (n even), or with
(n-3)/2 and (n-1)/2 points on the two sides (n odd). h(n) is the maximum number of halving
lines over all such P. The task here is lower bounds: an explicit P with integer coordinates
and k halving lines shows h(n) >= k. No Lean challenge.

## Literature check

- **Searches (2026-12-17):**
  - Web: "maximum number of halving lines 34 points h(34) lower bound" (found the two Axioms
    papers, Khovanova–Yang arXiv:1210.4959, Bereg–Haghpanah DAM 2022, Zenodo 25223184, an
    asymptotic claim); "halving lines lower bounds table small n 36 points Ábrego
    Fernández-Merchant" (found arXiv:1102.5065, the CSUN preprints, OEIS A076523); "Bereg
    Haghpanah halving pseudolines table" (found the NSF PAR copy of the CALDAM paper and the
    UPM paper on n = 32); "Aichholzer rectilinear crossing number project halving lines".
  - GitHub code and repository search "halving lines" (2026-12-17): FireflySentinel/halving-lines
    (cloned, commit of 2026-12-17: asymptotic n^(1+o(1)) claim with Lean, no small-n sets),
    fireflyprotector/planar-halving-lines-lean (asymptotic, not opened), dgne58/halving-lines-counterexample,
    vlopez/HalvingLines (2013), AyushAg1002/halving-line-pruning, openai/math and MColbrook/AIM
    (asymptotic problem statements only).
  - A helper sweep on 2026-12-17 (same session) read: OEIS A076523; Rodrigo et al. Axioms 14:62
    and 15:771; Zenodo deposits 23677013 and 23673452 (Özdemir: crossing-number sets only),
    25289780 and 24618870 (no halving-line values), 25168218 (verifyhash, claims h(32) >= 77,
    not verified here); dgne58 (h(30) >= 70); aghilliotti/Okidoki9903 MATH-10169 (h(72) >= 223,
    h(84) >= 273, h(96) >= 323); V3R1T4S and the leaps-in-bounds problem families (no
    halving-line family). It also counted the halving lines of every public 2026
    rectilinear-crossing upper-bound certificate in leaps-in-bounds for n = 28..100.
  - Aichholzer's rectilinear crossing page (ist.tugraz.at): not reachable from this session
    (robots.txt unreadable), not read.
- **Sources (opened unless stated):**
  - S. Bereg, M. Haghpanah, "New algorithms and bounds for halving pseudolines", CALDAM 2020,
    LNCS 12016, 463-475 (NSF PAR copy par.nsf.gov/servlets/purl/10196126, read 2026-12-17);
    journal version Discrete Appl. Math. 2022, doi:10.1016/j.dam.2021.05.029 (abstract read
    2026-12-17: new bounds for pseudolines only).
  - J. Rodrigo, S. Lantarón, M. D. López, Axioms 15(10):771, 15 Oct 2026 (read 2026-12-17).
  - J. Rodrigo et al., Axioms 14(1):62, Jan 2025 (odd n; read by the helper).
  - B. Ábrego et al., "On ≤k-edges, crossings, and halving lines of geometric drawings of K_n",
    DCG 47 (2012), arXiv:1102.5065 (cited by Axioms 15:771 for n <= 33; not opened).
- **What is known:**
  - h(n) is known exactly for n <= 27 (Axioms 15:771, citing Ábrego et al.).
  - Point sets, published: the "Prev" column of Bereg–Haghpanah's table gives h(34) >= 79,
    h(36) >= 84 (and 38: 94, 40: 103, 44: 112). Axioms 15:771 (Oct 2026) still uses 112 for
    n = 44 and improves only n = 44, 65, 72, 73, 84, 96.
  - Pseudolines (not known to be realizable by points): Bereg–Haghpanah give
    81 <= h~(34) <= 86 and 88 <= h~(36) <= 94. Since h(n) <= h~(n), these upper bounds hold for h.
  - Public 2026 crossing-number sets (leaps-in-bounds certificates) have 80 halving lines at
    n = 34 (rectilinear-crossing-34-upper-16619) and 84 at n = 36 (rectilinear-crossing-36-upper-21174).
  - D. Patel, "Rectilinear and pseudolinear crossing numbers of complete graphs on 31 to 36
    vertices", Zenodo preprint, 12 Dec 2026, doi:10.5281/zenodo.25132346 (metadata and
    abstract read through OpenAlex 2026-12-17; the record itself did not load). It proves
    the rectilinear crossing numbers 16,619 (n = 34) and 21,174 (n = 36), attained by
    previously known drawings, i.e. the crossing values of the two certificates above. A
    second independent check (2026-12-17) reports 80 and 84 halving lines for Patel's sets,
    the best earlier sets it found. The abstract mentions halving lines only at n = 35.
  - Best values found for n = 28..100 (published or counted from public sets) are in
    `bar.txt`; the only claim found above it is h(32) >= 77 (Zenodo 25168218, unverified).
- **Verdict:** open. For n = 34 and n = 36 no point set with more than 80 and 84 halving lines
  was found (rechecked 2026-12-17, including Patel 2026). This problem adds explicit integer point sets: new lower bounds where they beat
  the values above, pending review.

## Target screen

- **Why this target:** finite cases of a classical extremal problem with exact, cheap checks;
  most n in 28..100 have never been optimized for halving lines directly (only for crossings).
- **Best known and the gap:** see `bar.txt` and the literature above; for even n the
  pseudoline bounds of Bereg–Haghpanah show how much room the point-set bounds may still have.
- **What would count:** any n with an explicit set beating the best known value.
- **First attack:** simulated annealing over integer coordinates, seeded from public
  crossing-number sets, maximizing the number of halving pairs (with the neighbouring
  k-edge counts as a tie-breaker).

## Plan

`hopt.c` moves one point at a time (step size log-uniform in 1e-3..10 times the nearest-point
distance), rejects any move that creates a collinear triple (exact __int128 orientation
tests), and accepts by the Metropolis rule on score = 1000 e_k + e_(k-1) + e_(k+1), where e_j
counts directed pairs with exactly j points to the left. `verify.py` re-checks every recorded
set from scratch in plain Python: all triples for collinearity and, for each pair, a direct
count of the points on each side.
