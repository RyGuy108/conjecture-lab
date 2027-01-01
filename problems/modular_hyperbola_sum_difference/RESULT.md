# Result: Sums against differences on the modular hyperbola xy = 1 mod n: densities and normal order of c(n)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md): ln c(n) is an additive function whose prime values are 0 except at p = 3 mod 4, where they are about 2/p. By the Erdős–Wintner theorem it has a limiting distribution G, and by Lévy's theorem G is continuous, because the sum of 1/p over p = 3 mod 4 diverges. Hence:
  - {n : c(n) = 1} has density 0 (EKSY's question 1: yes);
  - {n : c(n) < 1} has a density, G(0), and it is positive: the numbers 9m with m squarefree and free of 2, 3 and the primes p = 3 mod 4 in [7, 100] give lower density more than 0.012 (EKSY's question 2: the density exists and is non-zero; its value is not determined). Khan's set {n : #S(n) <= #D(n)} has the same density, so it is positive;
  - c has no non-decreasing normal order (EKSY's question 3, in this sense).
- **By program, in CI:** #S(n) and #D(n) for 2 <= n <= 3000 from the definition; multiplicativity and the values at primes, at prime powers p^k with p = 1 mod 4, at 9, 2 and 4 in that range; among 2 <= n <= 3000, 412 have c(n) < 1, 664 have c(n) = 1 and 1923 have c(n) > 1.

Numerically (floating point and multiplicative extrapolation, earlier in this round, not in this folder): the proportion with c(n) < 1 is 0.1387 (n <= 10^4), 0.13812 (10^5), 0.138079 (10^6), 0.138074 (3 * 10^6); the proportion with c(n) = 1 falls slowly, 0.205, 0.183, 0.166, 0.160 at the same points, as a continuous G predicts (convergence of order 1/(ln x)^(1/2)). So G(0) is about 0.138.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27, in a scratch copy of the repository (commit 31eae37 of main with this folder added).

| What | Command | Time |
| --- | --- | --- |
| #S(n), #D(n) for n <= 3000, the facts F1 to F5 in that range, the three counts, against the record | `uv run python problems/modular_hyperbola_sum_difference/verify.py` | 3 s |
| F1 to F5 with separate code, the constants of section 3 as exact rationals, the set M up to 60000 | `uv run python problems/modular_hyperbola_sum_difference/check_lemmas.py` | 1 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Tests: record, 3 good and 17 bad controls, search.py rewrites the record, three computations of the sizes agree for n <= 400 | `uv run pytest problems/modular_hyperbola_sum_difference -q` | |
| Records, claims, controls | `uv run conjecture-lab check` | |

search.py builds the table from the prime powers by multiplicativity; verify.py and check_lemmas.py compute every n from the definition, with separate code.

The proof was written in an earlier session of this round and reread here line by line by the same model. Changes in this pass: the continuity step now applies Lévy's criterion directly (max_x P(X_p = x) <= 1 - 1/p + 1/p^2 for p = 3 mod 4), instead of quoting the criterion for additive functions only; F2 for k >= 2 is attributed to Bower, Evans, Luo and Miller (Corollary 3.7) and is not used beyond the prime case; the prime case of F2 and F3 is proved; the uniform convergence in (d) is attributed to Pólya's lemma.

## Scratch-copy run

In /home/claude/lab-scratch-b, a copy of main at 31eae37 (history fetched in full with `git fetch --unshallow`, so that the reviewed commits of other folders resolve), with this folder in problems/ and its entry appended to status.toml, on 2026-12-27:

- `uv run pytest problems/modular_hyperbola_sum_difference -q`: 25 passed in 30 s.
- `uv run conjecture-lab status --write` and `uv run conjecture-lab paper-data` (README tables, docs/results.md, COLLAB.md board, papers/claims.sty), then `uv run conjecture-lab check --part 64/117` (all structural, claim-file and control checks for every problem; the verify scripts of this problem only): exit 0, "checked 117 problem(s), 0 settled: ok". The full `check` without `--part` was started and stopped after 20 minutes; it runs every problem's verify scripts.
- The check reported 10 folders waiting for a review by a different model, this one and concave_partition_growth_constant among them, which is the limit: with both added, `conjecture-lab new` makes no further folder until one is reviewed.

## Review

None yet by a different model.

## Dead ends

- EKSY's suggested route to question 1 (show that every n with c(n) = 1 has all odd prime factors = 1 mod 4) cannot work: n = 192 = 2^6 * 3 has c(n) = 1, since c(64) = 1/2 and c(3) = 2; so do 960, 2496 and 2688 among n <= 3000 (from the record). The limit law avoids the question of which n give exactly 1.
- The value G(0) = 0.138... is not determined; the limit law is the law of an infinite sum of independent variables with no closed form found.
- A normal order in the unrestricted sense always exists (F = c itself), so question 3 needs a restriction; the answer here is for non-decreasing F.
