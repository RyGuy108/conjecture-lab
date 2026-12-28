# Result: The growth constant of concave partitions: ln pc(n) ~ (9 zeta(3)/pi^2)^(1/3) n^(1/3) (ln n)^(2/3)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): ln pc(n)/(n^(1/3)(ln n)^(2/3)) tends to (9 zeta(3)/pi^2)^(1/3) = 1.03107... The upper bound comes from the area identity n(C) = (1/2) integral X_C^2 + sum (u + v - 1)/2 (Lemma 1'), linearised with a hyperbola-shaped Xi and Rankin's method; the lower bound from a product of independent slope blocks, each counted with a tilted geometric measure and Chebyshev's inequality.
- **Earlier work:** the order n^(1/3)(ln n)^(2/3), and with it the failure of the source's conjecture in its "grows as n^(1/3)" reading, is due to GitHub richcfno1/formal-math-studies, `studies/concave-partition-growth` (literature check of 2026-12-20, Lean-checked), which leaves the constant open. The chain description (Lemma 1) is older (Crispin Quiñonez 2002, as cited there). This folder adds only the constant.
- **By program, in CI:** pc(n) for 0 <= n <= 150, equal to the OEIS b-file of A084913; pc(150) = 173960223.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27, in a scratch copy of the repository (commit 31eae37 of main with this folder added).

| What | Command | Time |
| --- | --- | --- |
| pc(n), n <= 150, by chains counted column by column; n <= 32 from the definition; against the record | `uv run python problems/concave_partition_growth_constant/verify.py` | 1.6 s |
| Lemmas of PROOF.md on small cases, from the definitions (PROOF.md, section 5) | `uv run python problems/concave_partition_growth_constant/check_lemmas.py` | 10 s |
| Eleven wrong variants, all noticed | `... check_lemmas.py --self-test` | 15 s |
| Tests: record, 3 good and 18 bad controls, search.py rewrites the record, the row and column counts agree | `uv run pytest problems/concave_partition_growth_constant -q` | |
| Records, claims, controls | `uv run conjecture-lab check` | |

The record also equals the b-file of OEIS A084913 (n <= 150, V. Jovovic), compared once by hand: `python3 -c` over both files, 151 equal values. search.py counts the same chains row by row (steepest edge first); verify.py counts them column by column (flattest edge first) and, separately, tests every partition of n <= 32 against the definition through the convex hull of I(lambda).

Earlier in this round, outside this folder, the proof was read line by line by a second agent on the same model, who found five slips, none affecting the theorem: the variance bound used b(u) <= eta s u + 1 instead of eta s u + 2^omega(u) (now in check_lemmas.py as the self-test "error 1", which fails at u = 91); a remark on numerics; t0 with an approximate budget; the attribution of the bound on D(x); and a garbled remark on mixed areas. All are corrected in PROOF.md. That reader is not a different model, so this is not a review.

## Scratch-copy run

In /home/claude/lab-scratch-b, a copy of main at 31eae37 (history fetched in full with `git fetch --unshallow`, so that the reviewed commits of other folders resolve), with this folder in problems/ and its entry appended to status.toml, on 2026-12-27:

- `uv run pytest problems/concave_partition_growth_constant -q`: 26 passed in 37 s.
- `uv run conjecture-lab status --write` and `uv run conjecture-lab paper-data` (README tables, docs/results.md, COLLAB.md board, papers/claims.sty), then `uv run conjecture-lab check --part 22/117` (all structural, claim-file and control checks for every problem; the verify scripts of this problem only): exit 0, "checked 117 problem(s), 0 settled: ok". The full `check` without `--part` was started and stopped after 20 minutes; it runs every problem's verify scripts.
- The check reported 10 folders waiting for a review by a different model, this one and modular_hyperbola_sum_difference among them, which is the limit: with both added, `conjecture-lab new` makes no further folder until one is reviewed.

## Review

None yet by a different model.

## Dead ends

- Without the logarithmic factor: the conjecture's "grows as n^(1/3)" cannot hold, because the slope blocks of section 3 give about (1/3) ln c usable blocks, each worth order c^(1/3).
- A rigorous numerical lower bound from the Chebyshev form of section 3 is empty at reachable sizes (sigma is comparable to E S for budgets of 100 to 200); exact block counts were used instead to see the constant numerically (not in this folder).
- The exact ratio at reachable n (1.389 at n = 10^4, still rising) is far from 1.031; the approach is only logarithmic, of order ln ln n/ln n, so numerics cannot show the constant.
