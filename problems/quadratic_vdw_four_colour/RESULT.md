# Result: Four-colour quadratic polynomial van der Waerden numbers W(x^2 + jx; 4)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Where this stands (2026-12-24): a reproduction, nothing here is claimed as new.** The text below this
paragraph was written on 13 and 14 December 2026; where it says "new", read this paragraph instead.

- The six target values W(x^2 + jx; 4) for j = 2, 3, 4, 5, 6, 8 were published on 25 November 2026, before the run here:
  C. O'Neill, M. Kirkby and "Astra", "The optimal constant for four-colour quadratic van der Waerden numbers",
  Theorem 2 (github.com/charlieoneill11/maths-releases, folder quadratic-differences). The values agree.
- The same paper proves C_4 = 57, so the question about C_4 below is settled there.
- W(2x^2 + 3x; 4) and W(2x^2 + 5x; 4) follow in one line from it by Proposition 2.9 of arXiv:2611.14913, and
  W(5x^2 + 9x; 4) is within reach of the methods of that paper.
- For the other pairs (e, f) no earlier source was found, but each is a small finite computation that any SAT solver
  settles. They are recorded as computations, with novelty "none" (`claims.toml`).

**Checks redone (2026-12-24).** `verify.py` now searches with bit sets, so `result_slow.json` runs in CI too, and it prints
one CLAIM line for each of the 42 + 3 entries. Off-CI, a helper of account B recomputed every recorded value with its own code, with LRAT
proofs accepted by its own checker. That covers the values listed below as SAT only, and three pairs listed as not
determined: W(7x^2 + 4x; 4) = 210, W(8x^2 + 5x; 4) = 353, W(13x^2 + x; 4) = 365. Lower bounds only, by colourings,
for (8, 1) >= 293, (8, 3) >= 233, (9, 2) >= 265, (10, 1) >= 391, (9, 4) >= 277, (10, 3) >= 301, (11, 2) >= 329,
(12, 1) >= 479. These off-CI values are not in the record and are not claimed.

Partial (not reviewed). With W(P; 4) as in Definition 1.3 of arXiv:2611.14913 (d over all
integers, so D(x^2 + jx) also holds m(j - m) for 0 < m < j):

| P | W(P; 4) | D(P) up to W - 1 | status |
| --- | --- | --- | --- |
| x^2 + 2x | 82 | 1, 3, 8, 15, 24, 35, 48, 63, 80 | new |
| x^2 + 3x | 81 | 2, 4, 10, 18, 28, 40, 54, 70 | new |
| x^2 + 4x | 75 | 3, 4, 5, 12, 21, 32, 45, 60 | new |
| x^2 + 5x | 89 | 4, 6, 14, 24, 36, 50, 66, 84 | new |
| x^2 + 6x | 73 | 5, 7, 8, 9, 16, 27, 40, 55, 72 | new |
| x^2 + 8x | 53 | 7, 9, 12, 15, 16, 20, 33, 48 | new |

"New" means: arXiv:2611.14913 (Table 1, Lemma 4.2) gives only W <= 97 for these six, and no
other source opened (STATEMENT.md) has exact values. The possible earlier source
github.com/zaprice/polyvdw (2020), opened 2026-12-14 (its README and results/bounds.tex),
gives only large "elementary configuration" upper bounds for four colours and no exact
four-colour value, so it does not contain these values.

### Further (e, f) (2026-12-14, sessions/2026-12-14-ef-sweep.md)

Coprime pairs suffice: D(n P) = n D(P) splits [N] into n residue classes, so
W(n P; 4) = n (W(P; 4) - 1) + 1, and D(e x^2 - f x) = D(e x^2 + f x) (d -> -d), so f >= 0.
Recorded in `result.json` with the same proof standard (colouring of [W - 1], verify.py's own
exhaustive backtracking for [W]):

- W(x^2; 4) = 58, a reproduction of Canakci et al. (SAT; cited in arXiv:2611.14913, not
  opened), re-proved here by backtracking (12,737 nodes).
- 26 new values, all coprime (e, f) with e >= 1, f >= 1, e + f <= 14, not in Table 1:

| P | W(P; 4) | (W - 1)/(e + f) |
| --- | --- | --- |
| 2x^2 + 3x | 41 | 40/5 |
| 3x^2 + 2x | 63 | 62/5 |
| 4x^2 + 1x | 118 | 117/5 |
| 5x^2 + 1x | 93 | 92/6 |
| 2x^2 + 5x | 45 | 44/7 |
| 3x^2 + 4x | 75 | 74/7 |
| 4x^2 + 3x | 81 | 80/7 |
| 5x^2 + 2x | 146 | 145/7 |
| 3x^2 + 5x | 79 | 78/8 |
| 5x^2 + 3x | 145 | 144/8 |
| 7x^2 + 1x | 131 | 130/8 |
| 4x^2 + 5x | 113 | 112/9 |
| 7x^2 + 3x | 203 | 202/10 |
| 9x^2 + 1x | 229 | 228/10 |
| 1x^2 + 10x | 53 | 52/11 |
| 3x^2 + 8x | 35 | 34/11 |
| 4x^2 + 7x | 97 | 96/11 |
| 1x^2 + 11x | 45 | 44/12 |
| 5x^2 + 7x | 175 | 174/12 |
| 7x^2 + 5x | 297 | 296/12 |
| 1x^2 + 12x | 55 | 54/13 |
| 2x^2 + 11x | 23 | 22/13 |
| 3x^2 + 10x | 81 | 80/13 |
| 4x^2 + 9x | 76 | 75/13 |
| 1x^2 + 13x | 65 | 64/14 |
| 5x^2 + 9x | 73 | 72/14 |

- Also exact, by verify.py's backtracking on `result_slow.json` (run outside
  `conjecture-lab check`, 221 s on the loaded machine; left out of `result.json` to keep the
  check far under its 600 s limit): W(5x^2 + 4x; 4) = 150 (3,986,165 nodes),
  W(5x^2 + 6x; 4) = 169 (1,221,012), W(5x^2 + 8x; 4) = 115 (2,541,655). Command:
  `uv run python problems/quadratic_vdw_four_colour/verify.py problems/quadratic_vdw_four_colour/result_slow.json`.
- SAT evidence only (CaDiCaL 1.9.5 colouring of [W - 1] and UNSAT at [W], no checked
  proof; verify.py's backtracking did not finish [W] within 60 s, or 500 s for 6x^2 + x):
  W(6x^2 + x; 4) = 181, W(7x^2 + 2x; 4) = 202, W(6x^2 + 5x; 4) = 229,
  W(11x^2 + x; 4) = 295, W(6x^2 + 7x; 4) = 192, W(7x^2 + 6x; 4) = 241,
  W(9x^2 + 5x; 4) = 405, W(11x^2 + 3x; 4) = 333. Colourings kept in
  ~/runs/r5-qvdw-2/ (sweep_9.json, sweep2.jsonl) on the machine used.
- Not determined (the linear SAT search ran out of its 90 s cap): (e, f) = (8, 1), (7, 4),
  (8, 3), (9, 2), (10, 1), (8, 5), (9, 4), (10, 3), (11, 2), (12, 1), (13, 1).

**C_4:** the largest (W - 1)/(e + f) among the new exact values is 296/12 (about 24.7) for
7x^2 + 5x; among the SAT-only values it is 404/14 (about 28.9) for 9x^2 + 5x. Every pair
determined has ratio well under 57, the lower bound on C_4 from W(x^2; 4) = 58, and under 48
(x^2 + x). So no (e, f) found here raises the lower bound on C_4; large ratios come with
large e and small f, and those are the pairs left undetermined above.

Each value rests on a recorded 4-colouring of [W - 1] with no two integers of one colour at a
distance in D(P) (lower bound) and on verify.py's own exhaustive search showing [W] has no such
colouring (upper bound). The same code and record reproduce all nine exact values of
arXiv:2611.14913 Table 1 (97, 49, 33, 25, 49, 29, 57, 41, 17), which checks that the
definition is read as the paper reads it. Data: `result.json`.

## How it was checked

- `uv run python problems/quadratic_vdw_four_colour/search.py` (python-sat 1.9.dev25,
  CaDiCaL 1.9.5, Python 3.13.18; about 1.5 s) tries n = 1, 2, ... for each polynomial with a
  direct 4-colouring CNF (vertex 1 fixed to colour 0) until UNSAT, and writes W and the last
  satisfying colouring (colours renamed in first-use order) to `result.json`.
- `uv run python problems/quadratic_vdw_four_colour/verify.py` (about 2 s for all 15 entries,
  well under the 600 s limit) does not use SAT or search.py. It rebuilds D(P) by solving
  e d^2 + f d = +-g with exact integer square roots, checks every pair of each colouring of
  [W - 1], and runs an exhaustive DSatur backtracking search (forward checking; colours tried
  in first-use order, which is complete because unused colours are interchangeable) on [W].
  Search nodes for the six new upper bounds: 130,169 (j = 2), 346 (3), 59,200 (4), 2,612 (5),
  1,092 (6), 598 (8).
- Controls: `controls/verify/good/` (the nine Table 1 entries alone; x^2 + 8x with colours
  renamed) and `controls/verify/bad/` (W one low for x^2 + 2x, so [81] is colourable; W one
  high, so the colouring of [82] must have a monochromatic pair; colouring one short; the
  "d >= 1 only" reading for x^2 + 8x, whose W would be 347 and whose colouring has
  monochromatic pairs at distances m(8 - m); a monochromatic pair 1, 10; a colour 4;
  colours = 3; no entries; a missing colouring; e = true; a duplicate entry; a float W).
- `uv run pytest problems/quadratic_vdw_four_colour`: the record equals a fresh search; the
  two distance-set constructions agree; verify.py's backtracking agrees with brute force (2
  and 3 colours, n <= 10) and with the SAT solver (4 colours, 10 <= n <= 60) on random cases.
- Cross-check, evidence only (not committed; ~/runs/qvdw/lrat/ on the machine
  used): CaDiCaL 1.9.5 through python-sat with `lrat = 1`, `binary = 0` refuted all 15
  instances [W] (vertex 1 fixed to colour 0), and `problems/rado_three_colour_b11/check_lrat.py`
  (this repo's own checker, not an established one) verified every proof. Largest proof:
  3.2 MB (x^2 + 4x). This agrees with verify.py; the upper bounds rest on verify.py, not on
  these proofs.
- 2026-12-14 additions: `verify.py` on the 42-entry `result.json` took 67 s (load average
  about 6 on 4 cores); `pytest` 104 s. New controls: good `ef_negative_f.json`
  (2x^2 - 3x, 3x^2 - 2x accepted with the colourings of 2x^2 + 3x, 3x^2 + 2x),
  `ef_scaled_4_6.json` (W(4x^2 + 6x; 4) = 81 from the scaling identity); bad
  `ef_5_2_w_one_low.json` ([145] is colourable for 5x^2 + 2x; found in 32 s),
  `ef_4_1_w_one_high.json`, `ef_scaled_value_not_doubled.json` (W(2x^2 + 3x) copied to
  4x^2 + 6x), `ef_2_3_d_positive_only.json` (the d >= 1 reading gives W(2x^2 + 3x; 4) = 439
  by SAT; its colouring clashes at distance |P(-1)| = 1). New tests: f -> -f leaves D
  unchanged; the scaling identity by SAT on four small cases.
- Lean: none; the Lean build is not available on the machine used.

## Review

None yet.

## Dead ends

- None for these six values: the first encoding and the first backtracking order were enough.
- 2026-12-14: verify.py's pure-Python backtracking does not scale to the large-e, small-f
  pairs (6x^2 + x, [181]: no answer in 500 s; seven others no answer in 60 s), and the linear
  SAT search (a fresh CaDiCaL call for every n) needs over 90 s for eleven pairs with
  e + f <= 14. Both are limits of these tools, not evidence about the values.
- Reading the definition with d >= 1 only (differences P(d) > 0) does not reproduce Table 1
  (screening probe on fm/b-litsweep); it would give, for example, W(x^2 + 8x; 4) = 347
  instead of 53 (SAT, this session, evidence only). Recorded so nobody uses that reading.
