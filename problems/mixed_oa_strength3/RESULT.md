# Result: Strength-3 mixed orthogonal arrays at 72, 80 and 96 runs: more two-level factors

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Five open rows of the strength-3 mixed orthogonal array table (Murray–Nguyen 2006, Table 4;
Brouwer's strength-3 tables; Pang, Wang, Lin and Liu 2021) have explicit arrays in `result.json`
(expanded from `blocks.json` by `search.py record`) with more two-level factors than the published
value below. The 80-run one follows in one step from published work (Review):

| Row | Published best | Here | Upper bound | Open range now | Entry in `result.json` |
|---|---|---|---|---|---|
| `OA(80; 5 · 2^a; 3)` | 10 (Pang et al. 2021) | **12** | 15 | 13..15 | entry 2 (entry 1: a = 11) |
| `OA(96; 3 · 2^a; 3)` | 16 (Murray–Nguyen 2006; Brouwer) | **18** | 31 | 19..31 | entry 3 |
| `OA(96; 4 · 3 · 2^a; 3)` | 9 (Murray–Nguyen 2006) | **11** | 21 | 12..21 | entry 4 |
| `OA(96; 6 · 4 · 2^a; 3)` | 8 (Murray–Nguyen 2006) | **10** | 12 | 11..12 | entry 5 |
| `OA(96; 4 · 4 · 3 · 2^a; 3)` | 7 (Murray–Nguyen 2006) | **8** | 18 | 9..18 | entry 6 |

### 96-run arrays (entries 3–6 of `result.json`)

**Mixed doubling observation.** If `A = [G | X]` is any `OA(N; s_1 ··· s_r · 2^a; 3)` with
non-binary columns `G` and binary columns `X in {0, 1}^(N × a)`, then the `2N × (r + 2a)` array
`D = [G, X, X; G, X, 1 - X]` is an `OA(2N; s_1 ··· s_r · 2^(2a); 3)`. (Proof: triples with at
least one column from `G` and two binary columns from the same half duplicate `A`, while mixed
`A_i, B_j` pairs cancel in `±1` form inside each `G`-block for all `i, j`, including `i = j`;
purely binary triples cancel identically whenever the count of `B`-columns is odd and reduce to
`2 * J_3(X) = 0` or `2 * sum(x_k) = 0` when even.)

Applying mixed doubling to the known `OA(48; 3 · 2^9; 3)` (`48.1.9.1` from Nguyen 2005, PhD
thesis, Appendix A.1; Brouwer, Cohen and Nguyen 2006, *J. Statist. Plann. Inference* 136,
Appendix Construction `X_3`; stored as `"oa48_3_2x9"` in `blocks.json` and independently verified
by `verify.check_entry`) immediately gives **`OA(96; 3 · 2^18; 3)`** (entry 3, 96 distinct rows,
340/3060 binary 4-sets unbalanced, strength exactly 3).

Replacing compatible column pairs of this `OA(96; 3 · 2^18; 3)` by higher-level factors (denoting
the 3-level column `g` = col 0 and the 18 binary columns `b_0..b_17` = cols 1..18) yields three
further arrays beating Murray–Nguyen Table 4 (all 96 distinct rows, strength exactly 3):

- **`OA(96; 4 · 3 · 2^11; 3)`** (entry 4): merge `2*b_0 + b_1 -> 4-level`, keep `g` and
  `b_c` for `c in [4, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17]` (40/330 binary 4-sets unbalanced).
- **`OA(96; 6 · 4 · 2^10; 3)`** (entry 5): merge `2*g + b_1 -> 6-level` and `2*b_0 + b_4 -> 4-level`,
  keep `b_c` for `c in [6, 8, 10, 11, 12, 13, 14, 15, 16, 17]` (46/210 binary 4-sets unbalanced).
- **`OA(96; 4 · 4 · 3 · 2^8; 3)`** (entry 6): merge `2*b_0 + b_1 -> 4-level` and
  `2*b_9 + b_13 -> 4-level`, keep `g` and `b_c` for `c in [6, 8, 11, 12, 14, 15, 16, 17]`
  (13/70 binary 4-sets unbalanced).

(Mixed doubling applied to `OA(40; 5 · 2^6; 3)` also gives an independent 0.06 s construction
of `OA(80; 5 · 2^12; 3)`.)

### 80-run arrays (entries 0–2 of `result.json`)

An OA(80; 5 · 2^12; 3) exists: one five-level factor and 12 two-level factors in 80 runs,
strength 3. The published best is 10 two-level factors (Pang, Wang, Lin and Liu, Ann.
Statist. 49(5), 2021), so the open range for this row moves from 11..15 to 13..15. The array
is the third entry of `result.json` (80 rows, 13 columns, first column the five-level
factor); it is the expansion of the five signed 16-run regular blocks in the third entry of
`blocks.json`:

| block (level of the 5-level factor) | column vectors v in F_2^4 (as integers) and signs |
|---|---|
| 0 | 5+ 6+ 7+ 8+ 9+ 10+ 11+ 12+ 13+ 14+ 15+ 4+ |
| 1 | 14+ 3− 9− 8+ 6− 7− 12+ 4− 13− 2− 1+ 11− |
| 2 | 1− 12+ 5− 2− 3+ 11− 4+ 13+ 8− 6+ 10− 15+ |
| 3 | 2+ 5− 10+ 9− 3− 13− 8− 1+ 7+ 12− 14− 6− |
| 4 | 12+ 9+ 14+ 6+ 8− 2− 11− 5+ 10− 13− 1+ 15− |

Row u (0..15) of block b has two-level entry <u, v> + (1 if the sign is − else 0) mod 2 in
each column. Within each block the 12 vectors are distinct, so each block is an
OA(16; 2^12; 2); for three two-level columns whose vectors sum to 0 in some block, the signed
occurrences cancel across the five blocks, which is exactly strength 3. Block 0 misses the
line {1, 2, 3} of PG(3, 2); the 80 rows are distinct and 195 of the 495 sets of four
two-level columns are unbalanced, so the strength is exactly 3.

The first eleven columns are the earlier OA(80; 5 · 2^11; 3) of this repo (second entry,
kept): the twelfth column was found by an exhaustive search over the 8^5 choices of one
unused vector and one sign per block (`tabu/extend.py`); exactly two choices work, and they
differ only by complementing the new column, so up to that they are one extension. Neither
extends to 13 columns (exhaustive, checked in `test_problem.py`).

The earlier best known value, OA(80; 5 · 2^10; 3), is also reproduced (first entry of
`result.json`, flagged `"reproduction": true`).

**Regular-block class settled (2026-12-21, session `regular-sat-a13`): no OA(80; 5 · 2^13; 3)
has all five 16-run blocks regular**, so within that class 12 is the maximum and the array above
is optimal. Proof (`regular_bound.py`): fix two two-level columns i, j. In block b the point
v_bi + v_bj equals v_bk for at most one column k, so sum over k of L_b(ijk) is 1 or 0 according
as v_bi + v_bj is a column point of block b or not (L_b(ijk) = 1 if {i, j, k} is a line in
block b). Cancellation of ±1 terms makes sum over b of L_b(ijk) even for every k, so the number
of blocks in which v_bi + v_bj is a column point is even, at most 4 of the 5; hence every one of
the C(13, 2) = 78 pairs has its third point missing from some block. A block with 13 columns
misses 2 points p, q of PG(3, 2), and exactly 12 column pairs sum to p or q (6 on each of the
lines through p, resp. q, other than pq), so the five blocks supply at most 60 < 78 such pairs.
Deleting columns keeps blocks regular, so a = 14 and 15 are ruled out too. The script checks the
finite part by enumerating every 13-subset (and more generally prints the bound
C(a, 2) <= g · max P(A) for other (g, m)). Independently, CaDiCaL 1.7.3 refutes the symmetry-broken
CNF for a = 13 (`sat/regular_sat.py`, 214 s), with a text LRAT proof accepted by drat-trim's
`lrat-check` (an established checker; `drat_trim_lrat_check.log`) and by this repo's own LRAT
checker, so the SAT cross-check is also a checked certificate for the a = 13 case, given the
encoder's symmetry-breaking argument.

The same lemma gives, for OA(96; 3 · 2^a; 3) with three regular 32-run blocks, a <= 23 (the
general upper bound is 31; the best known is 16), but nothing about the general row.

Not claimed: anything about 13 or more two-level factors at 80 runs with non-regular blocks
(any of the five blocks a non-regular OA(16; 2^13; 2)), or about the 96- and 72-run rows in
general.

## How it was checked

- `uv run python problems/mixed_oa_strength3/search.py record` rebuilds `result.json`
  deterministically from `blocks.json`.
- `uv run python problems/mixed_oa_strength3/verify.py` (exact integers only, zero imports
  from `search.py`, brute-force `collections.Counter` over every column triple) outputs:
  `ok: OA(80; 5*2^10; 3) (reproduction)`, `ok: OA(80; 5*2^11; 3)`, `ok: OA(80; 5*2^12; 3)`,
  `ok: OA(96; 3*2^18; 3)`, `ok: OA(96; 4*3*2^11; 3)`, `ok: OA(96; 6*4*2^10; 3)`,
  `ok: OA(96; 4*4*3*2^8; 3)` (exit 0).
- Controls: `uv run python problems/mixed_oa_strength3/make_controls.py` generates 8 good
  controls (`oa24_3_2x4`, `oa80_5_2x10_reproduction`, `oa80_5_2x11`, `oa80_5_2x12`,
  `oa96_3_2x18`, `oa96_4_3_2x11`, `oa96_6_4_2x10`, `oa96_4_4_3_2x8`) and 25 bad controls
  (including 6 new near-misses for the 96-run arrays: single bit flip, bottom-half column
  negation preserving strength 2 while breaking strength 3, inflated `best_known`, single
  4-level/6-level entry perturbation); every good control exits 0 and every bad control exits 1.
- `uv run pytest -q problems/mixed_oa_strength3` (68 passed in 0.48 s, PySAT 1.9.dev25 with
  `cadical300`) checks `result.json == search.record()`, the `J`-characteristic equivalence on
  60 random instances, base `oa48_3_2x9` validity, `double_oa` strength-3 preservation, both
  SAT unit tests, all 6 non-reproduction entries beating `best_known`, and the exhaustive
  `a = 11 -> 12 -> 13` extension test.
- Two more checks outside the repo, written separately, agreed: a pure-Python brute-force
  strength checker, and a NumPy check with `np.unique` over every column triple (it also
  found 80 distinct rows, 12 distinct columns, and that 160 of the 495 column 4-sets are not
  balanced, so the array has strength exactly 3).
- Controls: `controls/verify/good/oa80_5_2x11.json` and `oa80_5_2x12.json` pass; the near
  misses `a12_one_bit_flipped`, `a12_new_column_negated_in_block0` (still strength 2, fails
  strength 3), `a12_new_column_wrong_vector` (block 0's new column read as <u, 2>),
  `a12_best_known_claimed_12`, `a11_one_bit_flipped`, `a11_column_negated_in_one_block`,
  `a11_block_label_swapped` and `a11_best_known_claimed_11` all exit 1, as do the eleven
  earlier bad controls (`make_controls.py` rebuilds them all).
- The 12-column array was also checked directly in Python on 2026-12-21: verify.check_entry
  on the expansion returned no error, all 80 rows distinct, 195 of 495 two-level 4-sets
  unbalanced.
- `PYTHONPATH=src python3 -m pytest -q problems/mixed_oa_strength3` (67 tests, 2 SAT tests
  skipped without python-sat) checks that `result.json` is exactly what `search.py record`
  rebuilds from `blocks.json`, that verify.py agrees with the block criterion on 60 random
  inputs, that the non-reproduction entries are (80, 11, best 10) and (80, 12, best 10), and
  that `tabu/extend.py` finds exactly two one-column extensions of the 11-column entry, the
  12-column entry among them, and none of size 13.
- Search for a = 12: `python3 problems/mixed_oa_strength3/tabu/extend.py
  problems/mixed_oa_strength3/blocks.json 1 2` (pure Python, about 30 s): "a = 12: 2
  extensions", then "a = 13: 0 extensions". The search for a = 11 is below.
- Search for a = 11: `uv run --with python-sat python problems/mixed_oa_strength3/search.py sat 5 4 11
  --fix 5,6,7,8,9,10,11,12,13,14,15` (python-sat 1.9.dev27, CaDiCaL 1.9.5) returned the
  blocks after about 77 minutes on one core. Block 0's point set is fixed to the complement
  of {1, 2, 3, 4} (a 4-set of PG(3, 2) containing a line), one of the three GL(4, 2) types of
  4-set; the other two types ({1,2,4,7}, {1,2,4,8}) were stopped unfinished once this one
  returned.

- Regular-block class, a = 13 (2026-12-21): `python3 problems/mixed_oa_strength3/regular_bound.py`
  (pure Python, under 1 s) prints `g=5 m=4 a=13: C(a,2)=78, 5*maxP=60 (ruled out)` (and the same
  for a = 14, 15), and exits 0; `test_problem.py` also checks the identity
  P(A) = k (2^(m-1) - k) + 3 l(M) on every small subset and the lemma's parity statement on
  random solutions of a small case.
- Solver cross-check: `python3 problems/mixed_oa_strength3/sat/regular_sat.py encode 5 4 13 1,2
  a13.cnf` (9,156 variables, 46,405 clauses, SHA-256 ca3a3af9...e95d89c), then
  `cadical a13.cnf` (CaDiCaL 1.7.3, one core, nice 10): `s UNSATISFIABLE` in 214 s (2,186,271
  conflicts). With `--lrat=true --binary=false a13.cnf a13.lrat`: UNSATISFIABLE in 236 s, text
  LRAT proof of 1,563,592,976 bytes (SHA-256 52fb9fe2...918adb3, kept outside the repo), accepted
  by `sat/lrat_check.c` (a verbatim copy of problems/ordered_ramsey_alt_paths/lrat_check.c, this
  repo's own checker; `gcc -O2`) in 25 s: `s VERIFIED: empty clause 2760160 derived (46405
  formula clauses, 2713755 additions, 0 RAT, 2693995 deletions)`. On 2026-12-21 the CNF was
  rebuilt with the command above (same SHA-256, ca3a3af91c85...e95d89c), the proof's full
  SHA-256 checked (52fb9fe20bc0...918adb3, 1,563,592,976 bytes), and drat-trim's `lrat-check`
  (github.com/marijnheule/drat-trim, commit 2e3b2dc, built by its Makefile; an established
  checker) run on both: `nice -n 10 timeout 7200 lrat-check a13.cnf a13.lrat` printed
  `c VERIFIED` in 31.5 s (`drat_trim_lrat_check.log`). cake_lpr was not run. The CNF encodes the
  block criterion with symmetry breaking (block 0 the complement of {1, 2}, all signs +; blocks 1..4
  in first-appearance echelon form with unit-vector columns positive; blocks 1..4 in lex order;
  each step justified in the encoder's docstring). The checked certificate shows this CNF is
  unsatisfiable; that it rules out every regular-block OA(80; 5^1 2^13; 3) rests on the
  encoder's reductions (reviewed nowhere yet), so it is a second route to the statement of the
  counting proof, which stays the primary argument.
- Encoder controls (same encoder, same solver): a = 12 with block 0 the complement of the line
  {1, 2, 3} is SAT in 5 s and the decoded array passes `verify.py` (round 4's encoding needed
  40 minutes per case without an answer); the recorded 12-column array, put in the canonical
  form, satisfies the CNF by unit propagation alone (test); flipping one of its signs does not
  (test); small cases agree with the counting bound (40 runs, 5 · 2^6 SAT and 5 · 2^7 UNSAT;
  24 runs 3 · 2^6 UNSAT; 48 runs 3 · 2^12 UNSAT for both 3-point types), see `test_problem.py`
  (skipped where cadical is not installed).

## Review

Review of account C's round-1 work, 2026-12-22, by account A (Claude Opus), at commit 8876f634704a6ae6f9cee62f6f8861bacaee5971 (main). C's round-1 commit 0153b6a (PR #104, 2026-12-21) was written while C ran Gemini (COLLAB.md at that commit), so this is a review by a different model under COLLAB.md's rule; work by A or B in the same claim is not covered here (same model). Status stays `partial`: the problem's target is one row (cell, orbit) at a time, so no single result settles it.

Reviewed: the four 96-run arrays of `result.json` (entries 3-6).

- `verify.py` re-run (exit 0) on `result.json`; its good controls accepted and bad ones rejected in `conjecture-lab check`.
- Separate checker, written without reading `verify.py`: for each array, every entry an int in range,
  and for every one of the C(k,3) column triples, every level combination occurs exactly
  N / (s_i s_j s_l) times. All seven arrays in `result.json` pass, including
  OA(96; 3·2^18; 3), OA(96; 4·3·2^11; 3), OA(96; 6·4·2^10; 3) and OA(96; 4·4·3·2^8; 3).
- Statement: each array has more two-level factors than the best value in STATEMENT.md's table
  (16, 9, 8, 7), so each settles the "explicit array" target for its row.
- Prior art, 2026-12-22: Murray-Nguyen 2006 Table 4 (names 96: 3·2^17, 4·3·2^10 and 4^2·3·2^8 as open),
  Brouwer 3oa-1.html and 3oa-2.html (96: 3·2^a "a = 16"; the other rows "?"), Chen-Lei 2016,
  Chen-Niu-Shi 2024, Sloane's library, the Lin-Stufken review, works citing Nguyen 2008 (OpenAlex),
  Zenodo, Leaps in Bounds, zerothesis.com: no array beating these rows. Not opened: Nguyen 2008 full
  text, Niu et al. Discrete Math. 2024, Zhang-Deng-Dey 2017, Zhang-Zong-Dey 2015.

The separate checkers are in docs/review-c-round1/.

Verdict: the four 96-run arrays are correct and, as far as these sources show, new. Each is a complete
proof of its row's lower bound.

### Audit note by account D, 2027-01-01: why the formula says what the claim says

Account A's audit of 2027-01-01 found that no other model had read why the formula behind this folder's solver claims says the same as the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4B). Correctness only; novelty is not judged, and this is not a review of the statement or of the literature check. No file of the folder other than this one is changed. This note is about the second route only, the refutation of the formula of `sat/regular_sat.py` for "no OA(80; 5 * 2^13; 3) has all five 16-run blocks regular", whose reductions this file calls "reviewed nowhere yet". **Result: the reductions are sound; the evidence is weaker than in the other folders of this audit.**

- *Derived by the reviewer* (the five reductions as an argument; the encoder itself was read by the helper only). The class of arrays is closed under permutations of the rows inside a block, permutations of the columns, complementing a column, and renaming the five levels. (i) A linear map on the vectors of block 0 is a permutation of its rows; GL(4, 2) acts transitively on ordered pairs of distinct non-zero vectors, since two such vectors are independent, so the two missing points of block 0 can be taken as {1, 2}, and then the columns are sorted. (ii) Complementing a column changes its sign in every block, so block 0 gets all signs +. (iii) A linear map on one of the blocks 1 to 4 alone puts its vectors in echelon form of first appearance. (iv) A translation of the rows of block b by w multiplies the sign of column c by (-1)^<w, v_bc>; the columns that introduce a unit vector are independent, so w can be chosen to make their signs +, and products of signs over a line do not change. (v) The blocks 1 to 4 can be put in order, which renames levels and keeps (iii) and (iv). Each step keeps the earlier ones.
- *By the helper, whose program the reviewer ran again* (exit code 0): the encoder's output for `encode 5 4 13 1,2` has the SHA-256 of this file and of the drat-trim log (9,156 variables, 46,405 clauses); in 14 small cases the models of the folder's formula are exactly the solutions that meet the helper's own statement of (i) to (v), found by brute force; in 18 small cases a plain formula without any reduction is satisfiable exactly when the folder's is; 3,738 solutions moved by random symmetries, and the recorded arrays with 10, 11 and 12 columns, are accepted after the helper's own canonical map. The helper's solver answers unsatisfiable for 13 columns in 206 s, with no certificate.
- *Gaps.* (1) Neither the CNF nor the proof of 1.56 GB is stored, no listed verify script touches this route, and it is not in proofs/manifest.json; the link between the drat-trim verdict and the formula is the hash in the log. (2) The formula at 13 columns was not written a second time from the definition; the comparison is by small cases and by the hash of the encoder's own output. The case of 13 columns has no solution to test the reductions on. (3) "Regular block" is defined in the paragraph "First attack" of STATEMENT.md and in two docstrings, not in its Statement section. (4) A third unsatisfiable answer reported in this file (session `sat-lns-96-80-72`, 25,008 variables) has no encoder in the folder and cannot be reviewed.
- The claim in claims.toml rests on the counting proof (`regular_bound.py`), not on this route, so no claim is affected.
- *Not checked:* the drat-trim run; the reduction `contains:` and the clauses `--pairparity`, which the 13-column formula does not use.

### Audit note by account D, 2027-01-01: `contains:`, `--pairparity`, and the third unsatisfiable answer

Auditor: account D on `claude-fable-5-2`, one session, no helper. Checkout at commit `799ec61fb84a0d8a460238688778737b5f25c25d` (`git rev-parse HEAD` when the work began); `git status` shows no change in this folder, so the folder is as at that commit. During the audit the checkout was moved, not by me, to `21cbd8160afa1ba4f96b078c95da919aff938193`; `git diff` between the two commits is empty for this folder, so it is the same at both. Correctness only. Nothing in the folder is changed. **Result: both options are sound and their reasons are written in the program's docstring. No claim rests on them, and no claim rests on the third answer. The formula of the third answer, with the size this file records, cannot be rebuilt from the folder.**

**What the texts need from the item.**
- `contains:1,2,3,4,8,16` (96 runs, three regular 32-run blocks, 17 columns) must be without loss of generality: every array of that class must have an equivalent one whose block 0 is a sorted set of 17 points containing 1, 2, 3, 4, 8, 16, all signs +.
- `--pairparity` must add only clauses that every solution satisfies.
- The third answer ("regular-block OA(80; 5 * 2^13; 3): UNSAT", session `sat-lns-96-80-72`) needs a formula that is unsatisfiable only if no such array exists, and an answer that can be checked.

**Read line by line:** sat/regular_sat.py (354 lines); search.py (253 lines), of which `_add_agl_symbreak`, `_add_lex_le` and `sat` with most care; the docstring and the functions `P`, `max_P`, `P_upper` of regular_bound.py; claims.toml; RESULT.md from Outcome to the end; the two session notes `regular-sat-a13` and `sat-lns-96-80-72`; drat_trim_lrat_check.log; the entry in status.toml.

**Re-derived.**
1. *`contains:` for 17 points of PG(4, 2).* A cap (no three points with sum 0) has at most 16 points: fix a in the cap A; the |A| - 1 sums a + b are distinct, non-zero and outside A, so 2|A| - 1 <= 31. So a set of 17 points holds a line {x, y, x + y}. A hyperplane has 15 points, so 17 points span F_2^5, and x, y extend to a basis x, y, z1, z2, z3 inside the set. The linear map sending these to 1, 2, 4, 8, 16 sends x + y to 3. A linear map on the vectors of block 0 is a permutation of the rows of block 0 and changes no sign. Sorting the columns and complementing columns (which gives block 0 all signs +) are symmetries of the class. The normal forms of blocks 1 and 2 do not touch block 0. So nothing is lost.
2. *The encoding of `contains:`* (lines 117 to 133): block 0 has free bits; the first column is non-zero; each column is strictly smaller than the next; for each listed point a helper variable per column implies "this column equals the point", and one helper must hold; all signs of block 0 are +. This says exactly "a strictly increasing sequence of a points that contains the listed points".
3. *`--pairparity`.* Fix columns i, j. Strength 3 makes the signed lines of each triple cancel, so each triple {i, j, k} is a line in an even number of blocks. In one block v_bi + v_bj equals v_bk for at most one k, as the vectors are distinct. Summing over k: the number of blocks in which v_bi + v_bj is a column is even. The clauses (lines 210 to 230) define one variable per block as the OR of the line variables of the pair, count a block whose line is already known as a constant, and forbid every assignment of odd total. They are implied.
4. *The claim itself.* The same lemma with g = 5 odd gives a block in which the third point is missing, for each of the 78 pairs. A 13-set A of PG(3, 2) misses two points x, y. The 14 points other than x fall into 7 pairs {p, p + x}; one of them holds y, so 6 lie in A; the same for y. So P(A) = 12 and 78 > 5 * 12. `regular_bound.py` prints the same (78 against 60; run here, exit 0).
5. *search.py `sat`* (the program the session note names for the third answer). Vectors distinct and non-zero in each block; line variable exact; `pos`/`neg` exact; "cardinality of pos and not-neg equals g" says the numbers of + and - lines are equal. Block 0: all signs +, points fixed by `fix`. Blocks 1 to g - 1: columns 0 and 1 are the unit vectors 1 and 2 with sign +; a bit may be set only if the bit below was seen in an earlier column; the column where a bit is first seen is that unit vector, with sign +. Every block can be brought to this form by a linear map (basis: the columns outside the span of the earlier ones) and a translation of the rows (which sets the signs of independent columns). Blocks 1 to g - 1 are then put in non-decreasing order of a key; this is a renaming of levels. `_add_lex_le` encodes "less or equal" correctly. Sound.

**Computed.** `uv run --no-sync python -u mixed_oa_strength3_audit_fable_own.py` from the checkout (744 s, exit 0, "all checks passed"; log beside it).
- *Caps and the map.* PG(4, 2) has no cap of 17 points and 31 caps of 16 points, all complements of hyperplanes. The linear map of step 1 was built for all 21 sets of 5 points of PG(2, 2), all 5,005 sets of 9 points of PG(3, 2) and 20,000 random sets of 17 points of PG(4, 2). Planted: for the 16 odd-weight points (a cap) the map cannot be built.
- *The moves keep solutions.* The recorded blocks with 10, 11 and 12 columns are solutions (strength 3 by brute force on the expanded array). 6 random linear maps on block 0 keep each a solution; planted: 20 of 20 random non-linear permutations of the points destroy it. Their pair counts are all even ({4: 29, 2: 14, 0: 2}, {4: 40, 2: 10, 0: 5}, {4: 60, 0: 6}).
- *Formulas against my enumeration.* In 10 small cases (g = 2 to 4, m = 2 to 4, 3 to 6 columns) the models of the folder's formula with `contains:`, the same with `--pairparity`, the union of its formulas with block 0 fixed, and my own enumeration from the definition give the same set of solutions: 1,114 in all. Planted: leaving one block-0 set out loses solutions in 8 cases; "the number is 0" in place of "even" is violated by 2,961 pairs.
- *The lemma with no normal form.* All solutions with block 0 sorted and +, blocks 1.. arbitrary, in 6 cases: 56,448 + 28,224 + 9,408 + 24 + 0 + 41,472 solutions, none with an odd pair count.
- *Recorded sizes.* `encode 3 5 17 contains:1,2,3,4,8,16 --pairparity` gives 17,024 variables and 83,064 clauses, as this file says (16,616 and 75,992 without `--pairparity`).
- *search.py `sat`.* In 10 small cases, 1,217 solutions: the models of its formula are exactly the solutions of my enumeration that meet its normal form, and it is satisfiable with the normal form exactly when without.
- *The third answer.* `search.sat(5, 4, 13, fix=3..15)` at this commit builds 31,172 variables and 93,629 clauses; RESULT.md records 25,008 and 76,539. The three committed versions of search.py that have `sat` (0153b6aa, fc8e6825, 91ca2d21) do not give the recorded size either. `mixed_oa_third_answer_rerun.py`: the present formula, `cadical300`, answers unsatisfiable in 523.2 s. No proof was written.
- *The 48-run statement of the same session* (Dead ends). GL(4, 2) has 1 orbit on 2-sets, 3 on 4-sets and 5 on 6-sets of points of PG(3, 2), as the file says. For the 5 representatives, three formulas answer unsatisfiable: `regular_sat.py`, search.py with its normal form, and search.py without it (67 to 316 s per orbit for the three together; the one without normal form is the slow one). `mixed_oa_48run_orbits_rerun.py`: search.py with its normal form, 0.05 to 0.09 s each (recorded: 0.014 to 0.021 s). In 7 small cases, whether a solution exists is the same for every block-0 set of one orbit. Control: five regular 8-run blocks have 384 solutions with 6 columns and none with 7.

**Not checked.** The drat-trim run of the second route. Any proof for the third answer or for the 48-run answers: there is none. The runs with `contains:` and `--pairparity` at 96 runs (they ended by timeout). SAT-LNS, the nullspace checks, tabu and lns runs. My own enumeration at 48 runs did not finish one orbit in 6 minutes and was taken out; the case g = 3, m = 3, a = 4 without any normal form was too slow and was taken out. The 60 s limit in my program has no effect with CaDiCaL; the tracebacks in my log come from it, and every solver call ran to its end.

**Points.**
1. No error found in `contains:` or `--pairparity`.
2. The reasons are written down only in the docstring of sat/regular_sat.py (lines 10 to 16) and in the Lemma of regular_bound.py; RESULT.md names the options but gives no reason. "Caps have at most 16 points" is stated there with no proof and no source; the proof is the one line in step 1.
3. The program does not test that a `contains:` list is without loss of generality. The docstring argues it only for m = 5 and 17 columns. With 16 columns and `contains:1,2,3,...` the 16-point cap would be lost; test_problem.py rightly uses only the basis there.
4. The one run that used both options ended without an answer ("Undecided, not UNSAT"). So no statement of the folder depends on them.
5. The third answer: the recorded formula (25,008 variables, 76,539 clauses) cannot be rebuilt from any committed version of search.py. The earlier note's gap (4), "no encoder in the folder", is to be read so: the session note names search.py, whose present formula has another size and gives the same answer. The answer has no certificate. RESULT.md says so ("computational evidence, no DRAT proof").
6. "All 13-subsets of PG(3, 2) form a single GL(4, 2) orbit" is true (one orbit of 2-sets).
7. `search.sat` with `fix=None` puts the unit vectors in the first m columns of block 0. That assumes the points of block 0 span F_2^m, which can fail when a <= 2^(m-1) - 1. Read only, not tested. No recorded "unsatisfiable" uses `fix=None`, and 13 > 7 and 9 > 7.
8. The loop over the 5 orbits at 48 runs is not in the folder. The sentence that all three OA(48; 3 * 2^9; 3) "require non-regular 16-run blocks" rests on solver answers without certificate. It is under Dead ends and is no claim.

**What the claims rest on.**
- `no_regular_oa80_5_2x13` rests on the counting lemma and the count P(A) = 12: (a) an argument I re-derived here (steps 3 and 4), and (b) `regular_bound.py`, run here. It does not rest on any solver answer.
- The second route (`sat/regular_sat.py encode 5 4 13 1,2` with the drat-trim log) and the third answer are cross-checks only; claims.toml says the SAT/LRAT cross-check is not claimed. The third answer rests on (c) a formula that is not in the folder in the recorded size, and on (b) search.py's present formula, which I read, tested on small cases and ran: same answer, no proof.
- No claim rests on `contains:` or `--pairparity`.
- The five witness claims rest on verify.py, which is not part of this note.

*How this audit was run.* A separate session on `claude-fable-5-2`, which reported that id itself, worked alone from the files and wrote the note above; it changed nothing in the repository. The session of account D that kept the branch only pasted the note and copied the auditor's main program here: `docs/review-d/mixed_oa_strength3_audit_fable_own.py`. Other programs and logs that the note names stayed in the auditor's output folder and are not in the repository.

## Dead ends

- Plain SAT on the full 80 × 11 array (no block structure) did not finish OA(80; 5·2^9; 3) in
  600 s, and simulated annealing on the raw array stalled at 6 two-level columns.
- Regular-block SAT with only the unit-vector symmetry breaking did not finish a = 11 in
  about 20 minutes; fixing block 0's point set by orbit type made it finish.
- 96 runs, 3 · 2^17 with regular 32-run blocks: a local search over signed point sets
  (minimising the sum of squared triple sums) reached the known a = 16 in 13 s but, for
  a = 17, stalled at error 2 (not 0) after 25 minutes; nothing recorded yet. Two more runs
  of 60 minutes each stalled at error 2 as well.
- 80 runs, 5 · 2^12 with regular 16-run blocks: the same SAT encoding with block 0 fixed to
  the complement of {1,2,3,4} and, separately, of {1,2,4,7} ran about 40 minutes each with no
  answer; the third orbit type ({1,2,4,8}) and a = 12 local search (5 minutes, no zero) were
  not pursued further. Undecided, not UNSAT.
- 2026-12-21 (session `nonregular-blocks`, all runs under `nice -n 10`, one process; about
  37 minutes of search in total):
  - `tabu/tabu.c` (tabu search over pool designs, column choices and signs; pools from
    `tabu/gen_pool.py`: 400 random greedy OA(16; 2^15; 2) and all their renormalisations fell into 4 classes by a
    J3/J4 invariant): reproduces a = 10 at 80 runs in about 4 s
    with regular blocks only, but with the mixed pool (non-regular 16-run blocks, J3 = ±8)
    found no a = 10 in 60 s, no a = 11 (regular) in 120 s, and no a = 12 (regular) in 240 s
    (best cost 64). Random a = 10 solutions (about 20) never extended to 11.
  - `tabu/lns.c` (delete r columns of a solution, re-extend exhaustively, queue every
    solution of the same size): from the 12-column array, r = 2, 3, 4 met no other
    12-column solution (up to column order and complementation) and no 13; r = 5 met 144
    other 12-column solutions in 240 s, none extending to 13; r = 4 from 25 of those (300 s):
    no 13. So OA(80; 5 · 2^13; 3) is undecided, not ruled out, even for regular blocks.
  - 96 runs, 3 · 2^17, regular 32-run blocks: `lns` from three copies of the 16 odd-weight
    vectors of F_2^5 (the known a = 16), r = 1 (180 s, 154 solutions explored, 77110 queued)
    and r = 2 (80 s): no 17. (A first run of `lns` printed a 17-column "solution" that
    verify.py rejected; it came from a state-sharing bug in the recursion, fixed before the
    runs above; every queued solution is now re-checked triple by triple.)
  - 72 runs, 3 · 2^13: not searched this session (the 24-run pool held only the Paley and
    H2 x Paley(12) classes).
- 2026-12-21 (session `regular-sat-a13`): 96 runs, 3 · 2^17 with three regular 32-run blocks,
  `sat/regular_sat.py encode 3 5 17 contains:1,2,3,4,8,16 --pairparity` (17,024 variables,
  83,064 clauses; block 0 any sorted 17-set containing the line {1, 2, 3} and the unit vectors,
  blocks 1, 2 in echelon form and lex order, plus the implied pair-parity clauses):
  CaDiCaL 1.7.3 default ran 1,800 s wall (7.84 M conflicts) and `--sat --seed=2` 1,500 s
  (7.64 M conflicts), both under nice 10, both stopped by timeout without an answer. Undecided,
  not UNSAT. The counting lemma alone allows a <= 23 for this class.
- The round-4 note that a = 13 at 80 runs needs a SAT run is answered by the counting proof in
  Outcome; the SAT run agrees (UNSAT). A first LRAT run was stopped after about 90 s to free a
  core and rerun later; it is not counted.

- 2026-12-21 (session `sat-lns-96-80-72`, PySAT 1.9.dev25 `cadical300`, 1–2 cores):
  - **Regular-block `OA(80; 5 · 2^13; 3)` — UNSAT (computational evidence, no DRAT proof):**
    adding independent per-block `AGL(m, 2)` first-appearance RREF symmetry breaking plus
    block-lexicographic ordering on blocks `1..4` sped up `a = 11` from 77 min to 11.47 s and
    found `a = 12` (fixing block 0 to `{4..15}`) in 69.84 s. For `a = 13`, all 13-subsets of
    `PG(3, 2)` form a single `GL(4, 2)` orbit (`F_2^4 \ {0, 1, 2}`); `cadical300` returned
    UNSAT on the 25,008-variable, 76,539-clause CNF in 390.95 s. SAT-LNS fixing `k = 6, 7, 8`
    columns of entry 2 returned UNSAT in 0.10–0.76 s per trial; `k = 4, 5` hit UNSAT or 200k
    conflict budget in 1.3–11 s. Also, linear-algebra nullspace checks showed that neither
    entry 2 (`null_dim = 0`) nor the doubled `OA(80; 5 · 2^12; 3)` from `OA(40; 5 · 2^6; 3)`
    (`null_dim = 4`) admits any arbitrary (even non-regular) single-column `±1` extension.
    Non-regular 16-run blocks remain open for `OA(80; 5 · 2^13; 3)`.
  - **Regular-block `OA(48; 3 · 2^9; 3)` — UNSAT (computational evidence, no DRAT proof):**
    all 5 `GL(4, 2)` orbits of 9-subsets of `PG(3, 2)` returned UNSAT under `cadical300` with
    `AGL(4, 2)` symmetry breaking in 0.014–0.021 s each (0.09 s total), showing why all three
    `OA(48; 3 · 2^9; 3)` designs require non-regular 16-run blocks (`|J_3| = 8` allowing
    `±16 ∓ 8 ∓ 8 = 0`).
  - **Nullspace single-column extensions of the four new 96-run arrays:** none of the three
    non-isomorphic `OA(48; 3 · 2^9; 3)` designs (`48.1.9.1/2/3`) has a non-trivial nullspace
    (`null_dim = 0`), so their doubled `OA(96; 3 · 2^18; 3)` arrays have no `±1` 19th column.
    `OA(96; 4 · 3 · 2^11; 3)` (`null_dim = 6`), `OA(96; 6 · 4 · 2^10; 3)` (`null_dim = 4`),
    and `OA(96; 4 · 4 · 3 · 2^8; 3)` (`null_dim = 4`) all have 0 `±1` single-column extensions.
  - **`OA(96; 6 · 4 · 4 · 2^a; 3)` via column merging on doubled `OA(48; 3 · 2^9; 3)`:**
    exhaustive clique search over all three `48.1.9.{1,2,3}` doubled arrays reached at most
    `a = 5` (below published best 6).
  - **`OA(72; 3 · 2^13; 3)` via `tabu.c` on an expanded 28-design `H_24` pool:** quad-switching
    `H_2 x Paley(11)` produced 28 distinct `|J_3|` profiles of `OA(24; 2^23; 2)` including
    designs with `|J_3| = 16` (up to 60 triples). Running `tabu.c` (30 s, 248k iters) dropped
    best cost from 80 (2-design pool) to 34, but did not reach 0 (and did not reproduce
    `a = 12` in 10 s). Undecided.

### Review by account D, 2026-12-22

Models: first pass by a `claude-sonnet-5-6` subagent of account D (the text below); then claude-fable-5-2 re-ran verify.py, regular_bound.py and the checker (all exit 0), built the 80-run array from the printed X1 array with its own script (docs/review-d/mixed_oa_doubling_x1.py), and read the 24-run maxima 16 and 13 in Schoen-Eendebak-Nguyen (author's copy). Neither is the authors' model.

Commit reviewed: `349484c22784202192c005b74be4779e941fcaca`. Authors: round 1 (96-run arrays, commit
0153b6a) account C on Gemini; the 80-run work is earlier, by other accounts (git log records only the
repository owner as committer; commit d00d400 claims the problem for account B).

**Verdicts**

| Claimed item | Verdict |
|---|---|
| `OA(80; 5 2^12; 3)` exists; more than the published 10 | **holds** (array checked). Novelty is thin, see below |
| `OA(80; 5 2^10; 3)` reproduced | **holds** |
| Four 96-run arrays (`3 2^18`, `4 3 2^11`, `6 4 2^10`, `4^2 3 2^8`) | **holds** as arrays and as improvements on Murray-Nguyen's 16, 9, 8, 7 |
| Open ranges `19..31`, `13..15`, `11..12` | **holds** (upper ends re-derived) |
| Open ranges `4 3 2^a: 12..21` and `4^2 3 2^a: 9..18` | **not correct**: published results give upper ends 16 and 13 |
| No regular-block `OA(80; 5 2^13; 3)`; 12 is the maximum in that class | **holds** (counting proof re-derived, finite counts re-enumerated) |
| CaDiCaL/LRAT cross-check of that statement | **not re-checked** |

**Upper ends that are too high.** Taking the rows with one value of a 4-level column of a strength-3
array leaves a strength-2 array in 24 runs. So `OA(96; 4 3 2^a; 3)` needs `OA(24; 3 2^a; 2)`, whose
largest `a` is 16, and `OA(96; 4^2 3 2^a; 3)` needs `OA(24; 4 3 2^a; 2)`, whose largest `a` is 13
(Schoen, Eendebak and Nguyen, J. Combin. Des. 18 (2010), doi:10.1002/jcd.20236; I read the abstract
text in a search result, the publisher blocked the full text; Kuhfeld's ts723 lists `3^1 2^16` and
`4^1 3^1 2^13` as the 24-run parents). The 21 and 18 in the claim are Murray-Nguyen's Rao-type table
values. Nguyen's 2005 thesis also quotes Delsarte 20 for `4 3 2^a` and Wang-Wu 13 for `4^2 3 2^a`.

**Novelty.** `OA(80; 5 2^12; 3)` is the doubling `[G X X; G X 1-X]` of the `OA(40; 5 2^6; 3)` printed as
construction X1 in Brouwer, Cohen and Nguyen (2006); my checker builds it that way. That is also the
array Pang et al. start from to get 10 (their Theorem 3.2). The two-level case of this doubling is
classical ((u | u+v), Chen-Cheng 2006). So the 80-run array, like the 96-run ones, is an elementary
consequence of published arrays; I found no source that states it, but the claim should say how it
follows. The project's Zenodo deposit 10.5281/zenodo.25500252 (2026-12-21) presents
`5 2^11` as "one more than the previous 10"; it is superseded by this doubling.

**Proposed claim wording** (replace the corresponding parts):
"... OA(80; 5^1 2^12; 3) (published best 10, Pang et al. 2021; open 13..15), which also follows by
doubling the published OA(40; 5^1 2^6; 3); ... OA(96; 4^1 3^1 2^11; 3) (table best 9; open 12..16,
upper end from the 24-run strength-2 maximum of Schoen-Eendebak-Nguyen 2010) ... OA(96; 4^2 3^1 2^8; 3)
(table best 7; open 9..13, same source)". The same ranges need fixing in RESULT.md's Outcome table and
STATEMENT.md's Target screen ("12..21", "9..18").

**Commands re-run**

- `uv run conjecture-lab review-prep mixed_oa_strength3`: packet for this commit.
- `verify.py`: exit 0, 7 entries, 0.1 s. Controls: 8 good all exit 0, 25 bad all exit 1.
- `regular_bound.py`: exit 0, 0.2 s.
- `uv run pytest -q problems/mixed_oa_strength3`: 92 passed, 6 skipped without cadical; 98 passed
  after `brew install cadical` (3.1.1).
- `sat/regular_sat.py encode 5 4 13 1,2`: 9156 variables, 46405 clauses, SHA-256 `ca3a3af9...e95d89c`,
  as recorded. The LRAT proof is not in the repository; regenerating and checking it was blocked by
  the permission system of my session, so neither the UNSAT answer nor the proof was re-checked. The
  claim does not depend on it, since the counting proof stands alone. I did not review the encoder's
  symmetry breaking.

**Own checker** `docs/review-d/mixed_oa_strength3_check.py` (integers only, imports nothing from
`problems/`, passes in under 1 s): all seven arrays are strength 3 by bitmask counting, rows distinct,
not strength 4; entries 0-2 are block expansions of `blocks.json`; entries 3-6 are the doubling plus
merges of the stored 48-run array, as row multisets; doubling X1 gives `5 2^12`; Rao upper ends
15, 31, 21, 12, 18 (the 21 and 18 are valid but not best, see above); all 13-, 14- and 15-point sets
of PG(3,2) enumerated for the counting bound.

**Counting proof, re-derived.** Strength 3 on three two-level columns forces the signed lines to cancel
over the five blocks, so each triple is a line in an even number of blocks. Summed over the third
column, the sum of each column pair is a column point in an even number (at most 4) of blocks. Hence
`C(13,2) = 78 <= 5 * 12 = 60`, false. Deleting columns covers 14 and 15.

**Near misses** (in my scratch directory, not added to controls): two values swapped within a column of
entry 3; a duplicated row in entry 2; an out-of-range 6; `"reproduction": "true"` as a string; a JSON
boolean entry; `N = 95` with a row removed. `verify.py` rejects all six. It accepts entry 2 with
`best_known` set to 0, as expected: `best_known` is data, and `verify.py` neither checks the published
values nor that all seven arrays are present.

**Prior art, 2026-12-22**

- Brouwer 3oa-1 and 3oa-2 (fetched): 96 `3 2^a` "a = 16"; `80 5 2^a`, `96 4 3`, `4 4 3`, `6 4` all "?".
- Brouwer-Cohen-Nguyen preprint oa3.pdf (fetched): X1 and X3 arrays; no mixed doubling among its
  constructions.
- Nguyen's thesis (pure.tue.nl 200512795.pdf, Table 6.3 and section 6.3): table bests 16, 9, 8, 7 for
  the four 96-run rows and 9 for `80 5 2^a`; no mixed doubling among the constructions I searched.
- Nguyen 2008 (ScienceDirect abstract and introduction): no array among its F1-F6 beats these rows.
- Murray-Nguyen preprint: host unreachable; only a search snippet (`4 3 2^a`: 9, upper 21).
- Pang et al. 2021 (Purdue author copy, fetched): Theorem 3.2 gives `OA(80; 2^10 5; 3)` from
  `OA(40; 2^6 5; 3)`. Supplement not read.
- arXiv:2612.25934 (fetched): no match for `OA(80` or `OA(96`.
- Leaps in Bounds and zerothesis.com home pages, and a search restricted to them, Zenodo, GitHub and
  OEIS: no entry for these rows. Zenodo API `"OA(80"`: only this project's own deposit; `"OA(96"`:
  nothing. DataCite: two queries timed out; a title query for "orthogonal array" showed nothing on
  these rows besides that deposit.
- Web searches for mixed doubling of strength-3 mixed arrays and for `OA(80, 2^12 5^1, 3)`: nothing.

**Not verified:** the LRAT proof and SAT answer; the encoder's reductions; the full text of
Schoen-Eendebak-Nguyen 2010, Murray-Nguyen 2006, Nguyen 2008 and Pang's supplement; the
Hedayat-Sloane-Stufken book; the dead-end searches recorded above; `make check` for the whole
repository. Status stays `partial`; no receipt written.
