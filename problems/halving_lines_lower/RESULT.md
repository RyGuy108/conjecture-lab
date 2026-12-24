# Result: Halving lines: point sets with many halving lines (lower bounds on h(n))

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**h(34) >= 81 and h(36) >= 87**: explicit sets of 34 and 36 integer points in general position
with 81 and 87 halving lines (result.json). The best values found in the literature check are
h(34) >= 79 and h(36) >= 84 (point-set column of Bereg–Haghpanah's table, CALDAM 2020), and
80 and 84 halving lines in the public 2026 crossing-number sets (see STATEMENT.md), the
drawings that Patel (Zenodo, Dec 2026) proves crossing-optimal; a second independent check
(2026-12-17) also found 80 and 84 as the best earlier sets and recounted 81 and 87 for the
sets here. Larger values, 82 and 90, are now known (Review of 2026-12-22 below). For comparison, Bereg–Haghpanah's pseudoline bounds are
81 <= h~(34) <= 86 and 88 <= h~(36) <= 94, so h(34) <= 86 and h(36) <= 94.

## How it was checked

- `uv run python problems/halving_lines_lower/verify.py` (exit 0, < 1 s): integer coordinates,
  distinct points, no collinear triple (all C(n,3) integer cross products), and for every pair
  a direct count of the points strictly to the left; plain Python ints. Controls: 1 good
  (n = 12, 18 halving lines, the known h(12)), 7 bad (over- and under-claimed count,
  collinear triple, duplicate point, float coordinate, wrong n, missing point).
- An earlier brute-force counter written separately (O(n^3), also checks general position)
  gave the same counts, 81 and 87.
- Search: `hopt.c` (gcc -O2 -lm), simulated annealing over integer coordinates, exact
  __int128 orientation tests (see STATEMENT.md, Plan). One core, shared 4-core machine:
  - n = 34: seeded from the public leaps-in-bounds certificate
    rectilinear-crossing-34-upper-16619 (80 halving lines), 120 s run: 81 within 2 s.
  - n = 36: seeded from rectilinear-crossing-36-upper-21174 (84 halving lines), 150 s run,
    seed 12: 85, 86, 87 within 4 s. A further 400 s from the 87-set (seed 31) found nothing better.
  Runs are time-limited and seed-dependent, so not bit-reproducible; the recorded sets are
  the certificate. `search.py --record FILE...` writes result.json from the output files.

## Review

None yet.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then
claude-fable-5-2 re-ran verify.py and the checker in docs/review-d, and confirmed the audit finding that the claim is superseded: deleting points from R. Chappell's public 38-point set gives 82 and 90 halving lines (my own count, and verify.py, on docs/review-d/halving_lines_h34_82.json and halving_lines_h36_90.json; the 38-point file matches github.com/rhyschappell/rcn-records records/n038.asc byte for byte).

Commit reviewed: 72e5187ead204ca091b300c2d2e7262bb5c8db93. Author: account B (Claude Opus).
The result folder is unchanged between efb611d (the commit the paper cites) and this commit.

**Verdicts.**

- h(34) >= 81: **holds**. The 34 recorded points are distinct, no three collinear, 81 halving lines.
- h(36) >= 87: **holds**. Same for the 36 points, 87 halving lines.
- Previous values: **holds**. Table 1 of Bereg-Haghpanah (NSF PAR copy, re-read) gives Prev 79 / 84
  and pseudoline LB/UB 81/86 and 88/94. I recounted the public sets: Chappell n034 80, n036 84;
  archived Aichholzer best034 79, best036 84. Patel Table 4 lists 80 and 84.
- h(34) <= 86, h(36) <= 94: **holds as a citation** (quoted correctly; the proof of those
  pseudoline bounds was not re-checked).
- Newness: no larger value found in the searches below. This is a search result, not a proof of novelty.

**Re-run.** `verify.py`: exit 0, 0.07 s. Controls: good/n12_h18 exit 0; all 7 bad exit 1.
`pytest problems/halving_lines_lower`: 12 passed. No Lean challenge; `make check` not run.

**Own checker.** `python3 docs/review-d/halving_lines_lower_check.py` (about 1 s): allowable-sequence
sweep (exact integer slope order, adjacent transpositions), a different method from side counting.
Gives 81 and 87, rejects all 7 bad controls, accepts the good one. It also confirms: crossings
16,774 and 21,197 (counted over all quadruples and by the k-edge identity), the k-edge vectors,
hull size 3, convex layers, degree histograms, hull vertices of degree 1. Separately against the
seed sets: 45 and 107 triples differ in orientation, 73 and 68 halving lines are shared, same hull
for n = 34 and one vertex changed for n = 36.

**Near misses** (all rejected by verify.py and by the checker, except as noted): n=36 claimed 88;
n=34 claimed 80; a point moved exactly onto a line through two others; a point dropped; a point
moved so the count falls to 75; `n` written as 36.0; a boolean coordinate.

**Search rerun.** hopt from best036 (same points as the registry certificate), 30 s, seed 12:
reached 87 at 28 s. From Chappell n034, 20 s and 2 x 40 s (seeds 1, 2, 7): stayed at 80. The RNG
seed of the recorded n = 34 run is not stated. The witness does not depend on this.

**Statement check.** The definition of h(n) and the two bounds match what verify.py tests.
Two wording points in the `claim` (neither affects the bounds):
1. "pseudoline bounds of the same paper" follows the sentence about Patel, whose paper is also
   about pseudolines. It should say Bereg-Haghpanah.
2. "80 and 84 in public 2026 crossing-number sets": the 84-line set for n = 36 is Aichholzer's
   older best036 (registry entry added 2026), not a 2026 set.

Proposed: "... and 80 (n = 34, R. Chappell, 2026) and 84 (n = 36, Aichholzer's best036) in public
crossing-number sets ... Upper bounds h(34) <= 86, h(36) <= 94 are the pseudoline bounds of
Bereg-Haghpanah."

**Paper (halving-line section and intro).** Numbers, previous bounds, tables and structural
statements that I checked match the data. Points to fix or note:
- "best general bounds ... O(n^{4/3})" (section and intro) omits the OpenAI preprint "A power saving
  for planar halving lines" (Sept 2026), which claims O(n^{4/3-eps}), and December 2026 preprints
  claiming n^{1+o(1)}. All unrefereed; none read in full or verified here. None affects n = 34, 36.
- "Patel proves" minimality: an unrefereed preprint using Lean with native evaluation; "reports a
  proof" is safer.
- Not checkable from the repo: the ancillary standalone checker and negative_tests.py, the second
  counter, the "separate script" for k-edges, and the proposal rates of 28,000 and 36,000 per
  second (I saw about 4,000 to 6,000 on a heavily loaded Mac, which says nothing either way).

**Prior art, 2026-12-22.**
- Bereg-Haghpanah, par.nsf.gov/servlets/purl/10196126: table re-read (above). Journal version not re-read.
- Aichholzer page: live site timed out; web.archive.org copy of best034/036/038 read (2021 captures).
- Leaps in Bounds: cr(K34), cr(K36) pages and the two certificate files; no halving-line entry found.
- zerothesis.com front page and a site search "zerothesis halving lines challenge": no halving-line challenge seen.
- DataCite `query="halving lines"`: asymptotic preprints, 32 points with 77 (25168218), 30 points
  with 70 (24151619), and a deposit with this paper's title (10.5281/zenodo.25500254, not read,
  HTTP 403). Nothing at n = 34 or 36.
- Patel, zenodo 25132346 (PDF read through the API): Table 4 as quoted.
- Rodrigo et al., Axioms 15:771 (mdpi): improves n = 44, 65, 72, 73, 84, 96 only.
- alphaXiv "lower bounds ... halving lines ... 34 or 36 points": Holmsen-Lee arXiv:2612.34200
  (asymptotic, pseudolines); Salmaci, 30 points with 70. Nothing at 34 or 36.
- Web searches "halving lines 34 points 36 points lower bound h(34) point set 2026",
  "\"halving lines\" leapsinbounds OR zerothesis point set record", "\"halving lines\" 2026 new lower
  bounds n=34 n=36 github OR zenodo ...", "... \"34 points\" OR \"36 points\" ...": nothing larger.
- OEIS A076523 (ends at n = 26 points); OpenAlex, same topic: only Axioms 15:771.
- arXiv:1102.5065 Table 1 (exact values n <= 27) and arXiv:1210.4959 Lemma 3.2 / Theorem 3.3 match the paper's use.

**Not verified.** The proofs of the pseudoline upper bounds; Patel's crossing-minimality proof; the
timing and non-improvement statements for other n; the ancillary files of the paper.

## Dead ends

- Same search, 120-300 s per n from the best public crossing sets, no improvement over the
  best known value at n = 37 (148), 38 (98), 40 (105), 42 (114), 44 (120), 46 (124), 48 (131),
  50 (141), 52 (147), 58 (168); n = 35 reproduced 137 (best known 137).
- Growing the 36-point set to 38 points (two random points added, 300 s): only 92 (best 98).
  Adding two points to the 34-point set and annealing at n = 36 (200 s): only 81.
- Not tried: odd n above 37, n > 60, longer runs, other move types (swaps of two points,
  moves along k-edges).
