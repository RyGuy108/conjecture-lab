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

None by another account or model.

## Could this be a paper?

Only together with `uniform_spherical_designs`; see there, also for the sources not read.

## Dead ends

See `uniform_spherical_designs`. The tetrahedral certificates at t = 101, 104, 106 and 110 have 433 to 513 orbits and take several minutes each.
