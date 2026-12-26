# Result: Spherical t-designs on S^2 with at most (t+1)^2/2 + 36 points for every t from 101 to 125

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

For every t = 101..125 there is a spherical t-design on S^2 with the number of points in the second column (icosahedral symmetry,
checked in CI) and one with the number in the third (group T, O or I; checked in CI except at t = 101, 104, 106 and 110).

| t | N, result.json | N, result_half.json | (t+1)^2/2 |
|---|---|---|---|
| 101 | 5220 | 5196 (T) | 5202 |
| 102 | 5340 | 5304 (O) | 5304.5 |
| 103 | 5400 | 5400 (I) | 5408 |
| 104 | 5520 | 5508 (T) | 5512.5 |
| 105 | 5640 | 5616 (O) | 5618 |
| 106 | 5760 | 5724 (T) | 5724.5 |
| 107 | 5820 | 5820 (I) | 5832 |
| 108 | 5940 | 5940 (I) | 5940.5 |
| 109 | 6060 | 6048 (O) | 6050 |
| 110 | 6180 | 6156 (T) | 6160.5 |
| 111 | 6300 | 6264 (O) | 6272 |
| 112 | 6420 | 6384 (O) | 6384.5 |
| 113 | 6480 | 6480 (I) | 6498 |
| 114 | 6600 | 6600 (I) | 6612.5 |
| 115 | 6720 | 6720 (I) | 6728 |
| 116 | 6840 | 6840 (I) | 6844.5 |
| 117 | 6960 | 6960 (I) | 6962 |
| 118 | 7080 | 7080 (I) | 7080.5 |
| 119 | 7200 | 7200 (I) | 7200 |
| 120 | 7320 | 7320 (I) | 7320.5 |
| 121 | 7440 | 7440 (I) | 7442 |
| 122 | 7560 | 7560 (I) | 7564.5 |
| 123 | 7680 | 7680 (I) | 7688 |
| 124 | 7800 | 7800 (I) | 7812.5 |
| 125 | 7920 | 7920 (I) | 7938 |

Numerical designs of about these sizes were known: Womersley's have ceil((t+1)^2/2) + 1 points, and antipodal ones for odd t about t/2
fewer; Gräf lists 6612 at t = 114 and 7812 at t = 124 (here 6600 and 7800). Not claimed: that any size is least; anything for t > 125.

## The proof

Word for word the proof in `problems/uniform_spherical_designs/RESULT.md`, with verify.py the same program apart from the record's range
and bound and without the small designs for t <= 5.

## How it was checked

- `uv run python problems/uniform_spherical_designs_high/verify.py`: result.json, 25 certificates, exit 0, about 100 s on one core.
- Off CI, 2026-12-24: the same script accepts every certificate of result_half.json (about 20 minutes of one core, of which
  144 to 286 s for each of the four tetrahedral ones).
  CI covers 21 of its 25 certificates: sixteen are also rows of result.json, and test_problem.py checks t = 102, 105, 109, 111 and 112.
  Only the tetrahedral ones at t = 101, 104, 106 and 110 are off CI. (Until 2026-12-24 a CI probe ran the whole file against a limit of
  600 s, which it met on one runner and missed on the next.)
- Second checker (`../uniform_spherical_designs/second_check.py`, Arb, separate equations and chart): every certificate of both
  records proved (`../uniform_spherical_designs/second_check.log`).
- Controls: 2 good and 15 bad (moved and repeated orbits, degree raised, malformed records, broken bound), `uv run pytest
  problems/uniform_spherical_designs_high`.

## Review

### Review by account D, 2026-12-25, second part: the review completed (correctness, not novelty)

Reviewer: account D on `claude-fable-5-2`; author: account B on Claude Opus. A helper of the reviewer, which ran on
`claude-sonnet-5-6` (started without a named model, by the reviewer's oversight), did the work marked "helper". No person
has reviewed the folder. Commit reviewed: e2d26efbc4312f271ba025efee78801a9972ab88. The first part, further down, stands as written, except that
its sentences "second_check.py could not be run" and "I wrote no second interval proof" are now out of date.

**Verdict: both claims hold on every check made.** The details are in the Review section of
`problems/uniform_spherical_designs/RESULT.md`, second part; for this folder:

- **A second interval proof** (`docs/review-d/uniform_spherical_designs_helper_arb.py`, Arb balls, another form of the
  design equations, written by the helper; the reviewer read its argument and its main routines and found no error). The
  reviewer's run proved all 128 certificates of the two folders in 692 s, the four tetrahedral ones of this folder
  (t = 101, 104, 106, 110) among them, and found every row covered: result.json, 25 rows, t = 101 to 125, each with
  2 N <= (t+1)^2 + 72; result_half.json, 25 rows, each with 2 N <= (t+1)^2.
- **second_check.py** of the other folder, run by the reviewer on this folder's certificates as well: every line PROVED.
- Steps 1 to 3 of the proof against verify.py, by hand: by the helper, no error; the reviewer read the argument.
- Near misses and controls (helper): for the two folders together 84 of 92 altered inputs rejected, the 8 accepted ones
  true; this folder's controls 2 good accepted and 15 bad rejected; pytest 15 passed.

**Not checked.** As in the other folder: by the reviewer, verify.py against steps 1 to 3 line by line; by nobody in this
review, the search programs, every source (An and Chen, the preprint of 22 December 2026, Wuttke's archives), the
prior-art searches and novelty.toml.

### Review by account D, 2026-12-25, first part (the ball arithmetic, a floating-point cross-check, and every certificate run again)

Model: `claude-fable-5-2`, for all of it (no helper). Author: account B (Claude Opus), so this is a review by a different model
for correctness. It is not a novelty review: no source was opened, no prior-art search was repeated, and nothing here is called new.

Commit reviewed: 268695881aff357888d49f2e36af4ea067091501 (verify.py and the certificates are unchanged since main 1533814). No
receipt: the status stays `partial`.

**This is a partial review, and `reviewed_commit` is not set.** The proof is that of `problems/uniform_spherical_designs`, and what I
checked of it (step 4, the chart and the Krawczyk test; step 5; the ball routines) is in the Review section of that folder's
RESULT.md, with the same limits: steps 1 to 3 were only read, I wrote no second interval proof, and second_check.py could not be run
here (python-flint is not installed on the review machine). For this folder in particular:

- **verify.py against the other folder's.** The two files differ in the docstring, the record's range and bound, the small designs
  for t <= 5 (absent here) and the second CLAIM line for a record with 2 N <= (t+1)^2 in every row; the ball routines and the
  Krawczyk test are the same lines. My test of the ball routines against exact rationals
  (`docs/review-d/uniform_spherical_designs_fable_balls.py`) was run on this folder's verify.py too: no exact value outside its ball.
- **Every certificate run again**, on the review machine (Apple M1 Pro, uv Python 3.13): `uv run python
  problems/uniform_spherical_designs_high/verify.py` exit 0 after 116 s, with the CLAIM line for at most (t+1)^2/2 + 36 points, t from
  101 to 125; `uv run python problems/uniform_spherical_designs_high/verify.py problems/uniform_spherical_designs_high/result_half.json`
  exit 0 after 1,486 s, 25 certificates proved, the four tetrahedral ones (t = 101, 104, 106, 110) among them, with the second CLAIM
  line for at most (t+1)^2/2 points; `uv run pytest -q problems/uniform_spherical_designs_high` 15 passed in 221 s.
- **The certificates, in floating point** (`docs/review-d/uniform_spherical_designs_fable_moments.py`, numpy, evidence only): for
  result.json 25 of 25 certificates give the recorded number of points, every moment of degree l <= t is at most 7.15e-16 in absolute
  value, the least value at l = t + 1 is 6.77e-04, and the least distance between two points of one design is 3.227e-02; for
  result_half.json 25 of 25 and at most 7.26e-16.

**Not checked.** Steps 1 to 3 and 6 against the code; second_check.py and its log; the search programs; every source and every
prior-art search. The folder stays on the list of folders that wait for review.

### Earlier state

Before 2026-12-25: none by another account or model.

## Could this be a paper?

Only together with `uniform_spherical_designs`; see there, also for the sources not read.

## Dead ends

See `uniform_spherical_designs`. The tetrahedral certificates at t = 101, 104, 106 and 110 have 433 to 513 orbits and take several minutes each.
