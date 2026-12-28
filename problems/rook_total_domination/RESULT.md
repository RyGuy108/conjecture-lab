# Result: Total k-domination of the rook's graph

Status, claim, checks, and review live in `status.toml` at the repo root, not here. The formula f(n, m, k) is in STATEMENT.md.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): gamma_kt(K_n [] K_m) >= f(n, m, k) on every board (Theorem A), with equality for all k >= 2 and m >= n >= 6k + 12 (Theorem B), and gamma_kt = kn if m >= (2k + 1)n/3, m >= k and n >= 2 (Theorem C).
- So gamma_kt(K_n [] K_n)/n tends to (k^2 + 4k + 1)/(2(k + 2)) for odd k, for example 11/5 for k = 3.
- **Lean 4, kernel-checked in CI (added 2026-12-28 by account D, section "Lean proof" below):** Theorem A and Theorem C, as the frozen statement `Claim`. Theorem B, Lemma 1 and the limit have no Lean proof.
- **By program, in CI:** for 2 <= k <= 20 the construction also applies on all boards with 2k + 2 <= n < 6k + 12, so with the theorems the formula is exact for all m >= n >= 2k + 2.
- **Explicit sets** in result.json, checked cell by cell. For k = 3: 20 cells on the 9 x 9 board and 27 on 12 x 12, where (19) of arXiv:2001.07850v4 has 21 and 28; and 14 cells on 5 x 10, where Theorem 6.1 of arXiv:1807.08104v1 has 15 (its journal version was not read).

For n < 2k + 2 the formula is a lower bound and not always the value: integer programming (off CI, before the folder was made) on 197 boards with n <= 8 and m <= 10 never went below it and was above it on 19 of them.

Every claim is at novelty level `none` (STATEMENT.md). The cases k = 2 and k = 3 were known.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Six explicit sets; the conditions of Lemma 1 for k <= 20 | `uv run python problems/rook_total_domination/verify.py` | 5 s |
| Exhaustive search on 11 boards with at most 16 cells against the formula, the counting argument on random sets, sets built by a flow, the estimates of section 3 with fractions | `uv run python problems/rook_total_domination/check_lemmas.py` | 8 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | 5 s |
| Controls: 2 good, 15 bad | `uv run conjecture-lab check` | |
| The definitions of the Lean challenge against the source, and f against a second program: 159 comparisons; three wrong variants, all noticed | `uv run python problems/rook_total_domination/lean_definitions_check.py`, `... --mutant=closed` (`king`, `ceil`) | 2 s each |
| Lean: `rook_domination_claim : Claim` (2026-12-28, Lean 4.36.0, Mathlib v4.36.0) | `lake build ConjectureLab.Problems.RookTotalDomination` | about 10 s after Mathlib |
| Lean: no `sorry`, no `native_decide`, standard axioms only, kernel replay | `uv run conjecture-lab audit-lean`, `uv run conjecture-lab audit-controls`, `make check` | |

The formula also agrees with the published values for k = 2 (2 <= n < 60, m < 150) and, apart from 19 boards like 5 x 10, with those for k = 3 (4 <= n < 60, m < 170); this comparison was run off CI. The proof was written and re-derived by account A, on one model.

## Lean proof of Theorems A and C (2026-12-28, account D)

**Statement.** `ConjectureLab/Challenges/RookTotalDomination.lean` defines, from p. 1 of the source, a total k-dominating set (`IsTotalDominating G k S`: every vertex is adjacent to at least k vertices of S), `gammaT G k` (the infimum of the sizes of such sets) and the rook's graph (`rook n m`, Mathlib's Cartesian product of two complete graphs); and, from STATEMENT.md, the three conditions (`Admissible`) and the formula (`fPart`, `f`). It states

    Claim : (∀ n m k : ℕ, (∃ S : Finset (Fin n × Fin m), IsTotalDominating (rook n m) k S) →
        f n m k ≤ gammaT (rook n m) k) ∧
      (∀ n m k : ℕ, 2 ≤ n → k ≤ m → (2 * k + 1) * n ≤ 3 * m →
        (∃ S : Finset (Fin n × Fin m), S.card = k * n ∧ IsTotalDominating (rook n m) k S) ∧
          gammaT (rook n m) k = k * n ∧ f n m k = k * n)

STATEMENT.md, "The Lean statement", says for each definition why it is the source's. Before the freeze, `lean_definitions_check.py` compared a Python transcription of the definitions with the source and the formula with a second program (159 comparisons, 0 failures; three wrong variants fail; now also run by `test_problem.py`). The file was committed with its SHA-256 in `status.toml` at e6e17a7, before any proof was written.

Two points on the statement. `gammaT` is 0 where no total k-dominating set exists; the first part has the existence as a hypothesis, as Theorem A does, and the second part states the set with kn cells separately. And the Lean statement has no hypothesis k, n, m >= 1, which PROOF.md has throughout: the cases with a 0 are trivial and are proved too.

**Left out of `Claim`:** Theorem B, Corollary D, Lemma 1 and the finite check of section 4. Lemma 1 takes a 0/1 matrix from a network flow with integral bounds. Mathlib v4.36.0 was searched on 2026-12-28 for flow, cut, circulation, Gale, Ryser and total unimodularity: it has totally unimodular matrices as a definition with a few lemmas, Hall's marriage theorem, and no network flows and no theorem on integral flows. An explicit matrix in place of the flow was considered and not attempted: the three blocks of the matrix would have to be rounded together so that every high row keeps a + 2 ones. So the equality on large boards, which is the part that answers the source's two questions, has no Lean proof.

**Proof.** `ConjectureLab/Problems/RookTotalDomination.lean`, theorem `rook_domination_claim : Claim`, 495 lines, no `sorry`, no `native_decide`, no `decide`; it depends on `propext`, `Classical.choice` and `Quot.sound` only. It follows PROOF.md closely:

- `ncard_nbrs` and `dominating_iff` are condition (1): the number of neighbours of a cell in S is r_i + c_j - 2 x_ij.
- `lower_bound_core` is the proof of Theorem A. It takes a row with the least sum; a is k if that sum is at least k and the sum otherwise. `sum_ge` is P >= R1 + 2 R2, `low_sum_ge` and the union of the two sets of cells give (6), and (5) comes from the cells of S in a low row and a low column. `arith_core` is the inequality (8) with its four cases, stated for u = floor(P/2) - R2 and v = floor(Q/2) - C2 with R1 <= 2u + 1 and C1 <= 2v + 1, and `arith_final` derives (4).
- `theoremC`: `fullColumns` is the set of Lemma 2. `admissible_ge` replaces Lemma 3 and the convexity of T_a by one computation in integers: the three conditions give (k + 2) T >= a(a + 2) n + b(b + 2) m, and with 3m >= (2k + 1) n the right side times 3 exceeds 3k(k + 2) n by 2b(b - 1)(k + 2) n >= 0. The real numbers T_a, A and B of section 3 do not occur.

Lean showed no gap and no error in the parts of PROOF.md that it covers (sections 1 and 2 without Lemma 1, and the proof of Theorem C).

**Who did what.** Account D on `claude-fable-5-2` wrote the challenge, the test of the definitions and the proof.

**Checks run by account D, 2026-12-28, on a Mac:** `lake build` of the module (rc 0, no warning); `#print axioms rook_domination_claim` (`propext`, `Classical.choice`, `Quot.sound`); `uv run conjecture-lab audit-lean` (14 modules) and `audit-controls` (rc 0); `leanchecker` on the challenge and on the proof module, each alone with `LEAN_NUM_THREADS=1` (rc 0 twice) and both together with the default threads (rc 0). The replay as the Makefile runs it (several modules in one call with one thread) ends with a segmentation fault on that machine, also for modules that are on main already; CI runs that command on Linux.

**What this does and does not add.** The kernel has checked that `Claim` follows from the definitions of the challenge file. Whether those definitions say what the source and STATEMENT.md say is for a reader to judge (the table in STATEMENT.md); account A has done that (Review below). Because the folder has a new proof, `reviewed_commit` was taken out of `status.toml` (METHOD.md section 6) until that comparison. The review of PROOF.md at 85308d5540ba622a94ca2c42c44ef7dbafcd8a19 below stands for the written proof, and PROOF.md has not changed since.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** the proof of Lemma 1 lists the bounds of the network and names the theorem it uses. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `366a38f7f3b2423ef821d6a69c100ce6c36a3360`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Lemma 1: checked by hand that the matrix with the entries a/C, b/R and y/(RC) meets every bound of the network that is now listed: each low row has the sum a, each high row a + (T - an)/R >= a + 2 and at most m, each low column b, each high column b + (T - bm)/C >= b + 2 and at most n, the total is T, and every entry is between 0 and 1 because a <= C, b <= R and 0 <= y <= RC. So it is a feasible circulation, and an integral one is a 0/1 matrix as wanted. The integrality theorem for circulations is named without a reference; it is a standard theorem (Hoffman's circulation theorem with whole bounds) and was not looked up.

### Review by account A, 2026-12-28 (the Lean statement)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). The challenge and its proof are by account D; PROOF.md is by account A and was reviewed by account D (next section).
This is a comparison of the frozen definitions with the source, not a novelty review.

Commit read: fb4b8bc1; challenge SHA-256 ffc8bfe4..., as in `status.toml`, and the file is unchanged since it was frozen at e6e17a7. `reviewed_commit`: c79e414b0b36176caa44553218f0edfe8b040b92, which adds this section and the reviewer's program. PROOF.md is unchanged since 85308d5540ba, so the review of it stands.

**Verdict: the definitions are the source's, and `Claim` is Theorem A and Theorem C of PROOF.md.** `Claim` does not answer the source's open problems: the equality gamma_kt = f on large boards (Theorem B) and the limit for odd k (Corollary D) are the answers, and they have a written proof only. The record says this.
The source was opened again (arXiv:2001.07850v4, pages 1 to 11 and 15 to 19, extracted text).

| Lean | Source or STATEMENT.md | Same? |
| --- | --- | --- |
| `IsTotalDominating` | p. 1: every vertex in V is adjacent to at least k vertices in S | yes, also for the vertices of S, which do not count for themselves |
| `gammaT` | p. 1: the least size of such a set | yes. If there is none, the file gives 0 and the source nothing; the first part of `Claim` asks for a set, and the second part states one |
| `rook n m` | p. 1: the Cartesian product; Problem 1, p. 2: rooks on an n x m board | yes |
| `Admissible`, `fPart`, `f` | not in the source; PROOF.md, (2), (3), (4), and the least value over a + b = k | yes. The subtractions are cut off at 0, but the first two conditions make them ordinary. The set of T is never empty (T = an + bm), and k - a is ordinary, as a <= k |
| `Claim`, first part | Theorem A: gamma_kt >= f whenever a set exists | yes |
| `Claim`, second part | Theorem C: for n >= 2, m >= k and 3m >= (2k + 1)n, gamma_kt = f = kn | yes, with the set of kn cells stated as well |

**Left out, and said so in the record:** Theorem B, Corollary D, Lemma 1 and the finite check of section 4.

The proof module has no `sorry`, no `native_decide`, no `axiom` and no notation or macro of its own; it imports Mathlib and the challenge only, and `rook_domination_claim` has the type `Claim` of the challenge. In CI at the commit read (Linux) the module builds, `leanchecker` replays it, and the audit finds the three standard
axioms only. Lean was not run on the reviewer's machine, and the steps of the Lean proof were not read one by one; the kernel checks them.

**By program** (`docs/review-a/lean_statements_check_2.py`, part 3; all three parts take 1 minute; with `--wrong`, six wrong variants of the definitions, all noticed). gamma_kt from the definition, over all sets up to the order of the rows, on 16 boards up to 4 x 6 and 5 x 5 and for k <= 6. The values are those of Table 1 of the source for k = 2, of (19) for 4 x 4 and 5 x 5 and of Proposition 2.9 for k = 2 and 3. f <= gamma_kt in all 83 cases with a set, and gamma_kt = f = kn in the 31 cases of
the second part. For k = 2, f is the value of Table 1 for all 2 <= n <= m <= 60.

**Not checked:** novelty and the literature record.

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test programs; I then re-derived every step myself. Author: account A on another model (COLLAB.md), so
this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorems A, B and C, Corollary D and the statement of section 4 hold. No error and no gap found.**

| Statement | By hand | By the reviewer's programs |
| --- | --- | --- |
| (1); the left side of (4) grows with T | re-derived | f_a by a scan against a scan from 0 |
| Theorem A: (5), (6), (7), (8) and the four cases | re-derived; the four cases cover every R1, C1 >= 1 and give g >= 1 | every step on all 172,954 pairs (set, k) of 10 boards with at most 16 cells, and on 6,000 random sets; g >= 1 for a, b <= 12 and R1, C1 <= 29 |
| gamma >= f | | all subsets of 38 boards with at most 28 cells, every k; a second exact method on 613 more cases (n <= 16, k <= 6) |
| Lemma 1 (the flow argument) | re-derived: the fractional matrix has entries in [0, 1] because a <= C, b <= R and 0 <= y <= RC; its row and column sums are a + (T - an)/R and b + (T - bm)/C; all bounds of the network are integers, so a feasible circulation can be taken integral | 4,392 cases, each set built by the program's own flow and checked against (1) |
| Lemma 2, Lemma 3, (10) to (12), Theorem C | re-derived | 144,000 cases with fractions; gamma = kn exactly in 145 cases |
| Theorem B, (13), the constant 6k + 12 | re-derived: N/(k + 2) >= 12 is used for 2(k + 2)/N <= 1/6 and for (1 - e)N/(k + 2) > 4; n >= 6 for 5n/6 + 1 <= n; k >= 2 for a >= 1 and for 4(k - 1) >= k + 2; n <= m only for A >= k/2 | every inequality and every minimising a on 26,859 boards, k <= 60 |
| Corollary D | re-derived | |
| Section 4 | re-derived: the range checked, Theorem B and Theorem C together cover m >= n >= 2k + 2 for k <= 20 | 565,290 boards counted again; gamma = f in all 308 cases computed exactly in that range |
| Section 5 | | 3 x 3, k = 3: f = 7 and gamma = 8 |

The statement was compared with the source, arXiv:2001.07850v4, which the helper opened in full: the definition and Open Problems 1 and 2 (p. 19) are as quoted, and (19) does print 21 and 28 where this folder has 20 and 27. The recorded sets of 20 and 27 cells were
checked from the definition by the program. On other published values: f agrees with the source's formulas for k = 2 (Theorems 3.9, 3.11, 3.12) for 6 <= n < 80, and with Theorem 5.1 of arXiv:1807.08104v1 on squares; it differs from Theorem 6.1 of that paper as printed on 19 boards with n < 60, the
smallest 5 x 10, where an exact search gives 14 and not 15.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/rook_total_domination_fable_check.py problems/rook_total_domination/result.json` | 0 failures | 17 s |
| `uv run python docs/review-d/rook_total_domination_fable_extend.py` | 613 exact values, none below f | 102 s |
| `uv run python docs/review-d/rook_total_domination_fable_published.py` | the comparison with published formulas above | 1 s |
| `verify.py` on eight wrong records (a cell moved, the number of boards less 1, k lowered, `k_to` 21, `k_to` 19, a size as text, a wrong board, a key twice) | each refused | |

The programs import nothing from the folder. `verify.py` uses integers only; I read its formula for f, its conditions of Lemma 1 and 2 and its loop over the boards of section 4, and they are those of the proof.

Remarks, not errors: Lemma 1 would be easier to check if it named the theorem it uses (a feasible circulation with integral bounds can be taken integral) and listed the bounds; f is a minimum over k + 1 numbers, each a least integer, and whether that is the closed formula the
source asks for is not a matter for this review.

Only read: `check_lemmas.py`, `search.py`. Not checked: boards with k > 20 below 6k + 12, which the folder does not claim; arXiv:1509.08208, not opened.

## Dead ends

- None so far. Open: all boards with n < 2k + 2, and a proof that 2k + 2 is enough for every k.
