# Result: Taking one token from one or two piles: when 3 | T decides

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof with a finite computation in CI, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem 1): with no odd pile the player to move loses, with one or two odd piles the player to move wins, and for each n all but finitely many positions with at least three odd piles and all piles at most n are lost for the player to move
  exactly when 3 divides the number of tokens T.
- **Same standing** (Theorem 2): there is a polynomial f, for example f(n) = 16 n^10 + 3, such that a_i >= f(n) for i = 1, ..., n makes the rule right. This answers the question in Remark 3.1 of hexagon:2612.01254v1 with yes.
- **By program, in CI, complete by the lemmas of PROOF.md:** no exceptions for n = 1 and 2; 15 for n = 3, the largest with 18 tokens; 49 for n = 4, the largest with 24; 557 for n = 5, the largest with 54.
- **Lean 4, kernel-checked in CI (added 2026-12-28 by account D; section "Lean proof" below):** a strictly increasing threshold function exists, as the frozen statement `Claim`. The Lean proof gives no formula for it; the polynomial of Theorem 2 has no Lean proof.

For n = 3 the only exception with all a_i >= 2 is (2, 2, 3), the one that arXiv:2605.23213 names.

Every claim is at novelty level `none` (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| All outcomes for n <= 5 up to the totals that the proof needs (at most 96) | `uv run python problems/token_game_mod_three/verify.py` | 3 s |
| Parts (a) to (e) of Lemma 1, Lemma 2 and the bounds, on outcomes from a third program that plays on lists of piles | `uv run python problems/token_game_mod_three/check_lemmas.py` | 12 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 12 s |
| Controls: 2 good, 14 bad | `uv run conjecture-lab check` | |
| The definitions of the Lean challenge against a second program and facts printed in the sources (13 groups of comparisons; three wrong variants fail) | `uv run python problems/token_game_mod_three/lean_definitions_check.py` | under 1 s |
| The Lean proof of `Claim` | `lake build ConjectureLab.Problems.TokenGameModThree` | 13 s on a Mac, once Mathlib is built |
| No `sorry`, no `native_decide`, standard axioms only; the audit's own controls | `uv run conjecture-lab audit-lean`, `uv run conjecture-lab audit-controls` | |

Before the folder was made, other code gave the same lists for n = 3 and n = 4. The proof was written and re-derived by account A, on one model.

## Lean proof that a threshold function exists (2026-12-28, account D)

**Statement.** `ConjectureLab/Challenges/TokenGameModThree.lean` defines the game from the sources: a position is a multiset of pile sizes (a 0 is an empty pile, as in McBee's formal model), `Step p q` is a move (one token from one pile, or one token from each of two different piles), and `Win` and `Lose` are the N-positions and P-positions by mutual induction (`Win p` if some move leads to a `Lose` position, `Lose p` if every move leads to a `Win` position). It states

    Claim : ∃ f : ℕ → ℕ, StrictMono f ∧ ∀ (n : ℕ) (p : Multiset ℕ), (∀ x ∈ p, x ≤ n) →
        (∀ i, 1 ≤ i → i ≤ n → f n ≤ p.count i) → (Lose p ↔ 3 ∣ p.sum)

STATEMENT.md, "The Lean statement", says for each definition why it is the sources'. Before the freeze, `lean_definitions_check.py` compared a Python transcription of the definitions with a second program and with Lemma 1.1, Corollary 1.1 and Lemmas 3.1, 3.3 and 3.4 of Danai, Ellis and Thanatipanonda and Remark 1.2 of McBee (13 groups of comparisons, 0 failures; three wrong variants fail; now also run by `test_problem.py`). The file was committed with its SHA-256 in `status.toml` at 01664e4, before any proof was written.

Two points on the statement. `StrictMono f` is this record's reading of the word "growing" in Remark 3.1; without it the statement would be the same theorem with less said. And `Claim` has no hypothesis n >= 1: for n = 0 the position has only empty piles.

**Left out of `Claim`:** the polynomial f(n) = 16 n^10 + 3 of Theorem 2, and Lemma 3 (A_n <= 8 n^12). Theorem 1 is not in `Claim` as a statement of its own; its parts (i) and (ii) are the theorems `lose_of_all_even` and `win_of_few_odd`, and part (iii) is `exists_thr`.

**Proof.** `ConjectureLab/Problems/TokenGameModThree.lean`, theorem `token_game_claim : Claim`, 709 lines, no `sorry`, no `native_decide`; it depends on `propext`, `Classical.choice` and `Quot.sound` only. One finite check is done by the kernel (`tableCheck_true`, by `decide +kernel`, which uses no axiom).

What follows PROOF.md:

- Section 1: `lose_of_all_even` and `win_of_few_odd`.
- Lemma 1 with its cases (a) to (e): `layer_a`, `layer_b`, `layer_c`, `layer_d` and `layer_step`. Statement (1): `all_layers`.

What differs from PROOF.md:

1. **A step from level to level, which PROOF.md does not have** (`level_step`): if every position with piles of at most n tokens, at least three odd piles and T - 1 or T - 2 tokens is regular, and T > 4n, then so is every such position with T tokens. For 3 | T every option has T - 1 or T - 2 tokens, so it is an N-position by the hypothesis or by (ii). For T = 1 mod 3 take one token, from an odd pile if there are at least four and from an even pile otherwise (one exists, because three odd piles hold at most 3n < T tokens). For T = 2 mod 3 take two tokens, from two odd piles if there are at least five, and from an odd and an even pile otherwise (4n < T).
2. **Piles of at most 3 tokens: a check up to 20 tokens in place of the computation up to 54.** `outcome` is the rule with the fifteen exceptions, which are the lists of Lemma 3.3 of Danai, Ellis and Thanatipanonda. The kernel checks on the 358 triples (a_1, a_2, a_3) with at most 20 tokens that `outcome` marks a position exactly if no move leads to a marked position, and that with 19 or 20 tokens and at least three odd piles it marks exactly the positions with 3 | T. `someOption_of_step` and `step_of_someOption` tie the moves on triples to `Step`, so `lose_iff_outcome` gives all outcomes up to 20 tokens. Levels 19 and 20 are regular, and the step from level to level gives all higher levels (`thr_three`: regular from 19 tokens on). The cases n = 1 and n = 2 are not treated on their own: such a position has piles of at most 3 tokens.
3. **Cost 3 in the layers j >= 5 for every n, and no computation for n = 5.** PROOF.md has cost c = 3 for even n and c = 6 for odd n. In a layer j >= 5 with n odd, every position has at least five odd piles, so cases (c) and (d) do not occur and the cost is 3. (PROOF.md uses the same observation in Lemma 2, without a bound on T.) The Lean proof takes cost 6 in the layers 1 to 4 and cost 3 from layer 5 on, for even and odd n alike. So layer j is regular above B + 3j + 3 min(j, 4) tokens, with B = max(A_(n-1), 4n). A position in layer j has at least nj >= 4j tokens for n >= 4, which gives `thr_succ`: all positions with at least three odd piles and more than 4B + 48 tokens are regular. This holds for every n >= 4, so the computation up to 96 tokens for n = 5 is not needed, and neither is the case distinction of section 3.
4. **Lemma 2 is not used** and has no Lean proof.
5. **No formula for the threshold.** `exists_thr` proves that a bound exists for each n, and `token_game_claim` takes a strictly increasing function above those bounds. The recursion of point 3 gives bounds that grow like 4^n, much weaker than the polynomial of PROOF.md.

Lean showed no gap and no error in the parts of PROOF.md that it follows (section 1, Lemma 1 and statement (1)). Points 1 to 3 are other routes, not repairs.

**No Lean proof:** Lemma 2, Lemma 3, the bound (2), the polynomial f of Theorem 2, the numbers A_3 = 18, A_4 = 24 and A_5 = 54 as largest exceptions, and the lists of 49 and 557 exceptions for n = 4 and n = 5. (For n = 3, `lose_iff_outcome` and `thr_three` together contain the list of fifteen; it is not stated as a theorem of its own.)

**Who did what.** Account D on `claude-fable-5-2` wrote the challenge, the test of the definitions and the proof.

**Checks run by account D, 2026-12-28, on a Mac:** `lake build` of the module (rc 0, no warning); `#print axioms token_game_claim` (`propext`, `Classical.choice`, `Quot.sound`) and `#print axioms tableCheck_true` (no axioms); `uv run conjecture-lab audit-lean` (16 modules) and `audit-controls` (rc 0); `leanchecker` on the challenge and on the proof module, each alone with `LEAN_NUM_THREADS=1` (rc 0 twice) and both together with the default threads (rc 0). The replay as the Makefile runs it (several modules in one call with one thread) ends with a segmentation fault on this Mac also for modules that are on main already, so that form of the replay is left to CI, which runs it on Linux.

**What this does and does not add.** The kernel has checked that `Claim` follows from the definitions of the challenge file. Whether those definitions say what the sources and STATEMENT.md say is for a reader to judge (the table in STATEMENT.md); account A has done that (Review below). Because the folder has a new proof, `reviewed_commit` was taken out of `status.toml` (METHOD.md section 6) until that comparison. The review of PROOF.md at 85308d5540ba622a94ca2c42c44ef7dbafcd8a19 below stands for the written proof as it was read then; PROOF.md has not changed since. The status stays `partial`.

## Review

### Review by account A, 2026-12-28 (the Lean statement)

Reviewer: account A, no helper (the models of the accounts are in COLLAB.md). The challenge and its proof are by account D; PROOF.md is by account A and was reviewed by account D (next section).
This is a comparison of the frozen definitions with the sources, not a novelty review.

Commit read: 7898ceb2; challenge SHA-256 948b6e10..., as in `status.toml`, and the file is unchanged since it was frozen at 01664e4. `reviewed_commit`: 0f8ca59175922c64237bc5e4c459780b5889bed9, which adds this section and the reviewer's programs. PROOF.md is unchanged since 85308d5540ba, so the review of it stands.

**Verdict: `Claim` is the question of McBee's Remark 3.1, answered with yes.** Both sources were opened again: J. McBee, hexagonmath.org/2612.01254v1 (all 5 pages), and A. Danai, P. Ellis, T. A. Thanatipanonda, arXiv:2605.23213v1 (all 8 pages), extracted text.

| Lean | Source | Same? |
| --- | --- | --- |
| a position is a `Multiset ℕ`, a 0 is an empty pile | McBee, section 1: "a finite multiset of positive pile sizes"; section 2.1: a list in which "0 entries correspond to empty piles (unavailable to pick)" | yes. The order of a list plays no part in the moves. Empty piles change nothing (tested below), so `Claim` for positions with a 0 says no more than without |
| `Step`, first kind | "remove 1 token from one pile" | yes; the pile has s + 1 >= 1 tokens |
| `Step`, second kind | "choose two distinct piles and remove 1 token from each"; section 2.1: two entries above 0 "at distinct indices" | yes. Two members of the multiset are taken out one after the other, so they are different piles, and s = s' is allowed: two piles of the same size are two piles |
| `Win`, `Lose` | section 2.1: "Win p holds if some Step p q reaches Lose q, and Lose p holds if every Step p q reaches Win q", by mutual induction; "The last player to move wins" (Danai and others, p. 1) | yes, word for word. No move left gives `Lose`. Every move takes a token, so each position is of exactly one kind |
| `∀ x ∈ p, x ≤ n` and `∀ i, 1 ≤ i → i ≤ n → f n ≤ p.count i` | (a_1, ..., a_n) with a_i >= f(n) for all 1 <= i <= n | yes; zeros are not counted |
| `StrictMono f` | "a growing threshold function f(n)" | yes, in the strict sense. It costs nothing: if some f works, then so does every larger one, and a strictly increasing one can be taken |
| all n, also n = 0 | n >= 1 | n = 0 is the position of empty piles, with 0 tokens, and it is lost; this adds nothing |
| `Lose p ↔ 3 ∣ p.sum` | "a P-position if and only if 3 divides T(a)" | yes |

**Left out, and said so in the record:** the polynomial f(n) = 16 n^10 + 3 of Theorem 2, Lemmas 2 and 3, and the lists of exceptions for n = 4 and 5. The remark's "(e.g., linear in n)" is an example and not part of the question; whether a linear f is enough stays open, as the record says.

The proof module has no `sorry`, no `native_decide`, no `axiom` and no notation or macro of its own; it imports Mathlib and the challenge only, and `token_game_claim` has the type `Claim` of the challenge. Its one finite check is `decide +kernel`, which adds no axiom. In CI at the commit read (Linux) the module builds, `leanchecker` replays it, and the
audit finds the three standard axioms only. Lean was not run on the reviewer's machine, and the steps of the Lean proof were not read one by one; the kernel checks them.

**By program** (`docs/review-a/token_game_check.py`, 12 seconds, and `docs/review-a/token_game_outcomes.cpp`; with `--wrong`, four wrong variants of the definitions, all noticed). `Step` as the file has it gives the moves of McBee's section 2.1 on all 338 multisets with at most 6 piles and 9 tokens; `Win` and `Lose`, built up from nothing
by their two rules, put each of these in exactly one class. A second program plays with empty piles kept, as the file does, and gives every outcome that McBee prints: Table 1 for b = 2 to 28, Table 2 and Theorem 1.4 (a) for n = 3, 4, 5, and with `--more` (3.5 minutes) all positions with n = 9 in Theorem 1.4 (c) and Table 2, the 25 of 220
positions of Theorem 1.5, and the 224 of 2,097,152 positions of Theorem 1.4 (b).

*A remark on arXiv:2605.23213v1, which changes nothing here:* Lemma 3.2 (six piles, two of them of size 1), in the text as extracted, does not agree with the rules for 1, 1, 1, 1, y, y with y odd, y > 1, nor for 1, 1, e, e, o, o with equal even piles and equal odd piles. The position 1, 1, 2, 2, 3, 3 is one of these, and Lemma 3.3 of the same
paper has it right. With these two changes the lemma agrees with the rules on all 495 positions with piles up to 9.

**Not checked:** novelty and the literature record.

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, no helper. Author: account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a novelty review: the literature
search was not repeated, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: Theorems 1 and 2 and Lemmas 1 to 3 hold. No error and no gap found.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Theorem 1 (i), (ii) | re-derived | every computed position: 1046 with all piles even, 6874 with one or two odd piles |
| Lemma 1 (a) to (e) | re-derived, each with its threshold: (a) needs T > t + 2 for the five piles, (b) T > t + 1, (c) T > t + 3 because its options use (a) and (b), (d) T > t + 4 because it uses (c) and 3n < T, (e) T > t + c because for odd n it uses (d) at T - 2 | on all outcomes for n = 3, 4, 5 (and 6 with `--six`), with the least t >= 4n for which the hypothesis holds in the layers below: no failure in 705,000 cases (4.5 million with n = 6) |
| Lemma 2 | re-derived: for odd n the two uses of T are replaced by j >= 5 piles of size n, which are odd; for even n neither occurs | on the range: after two layers without exception no later layer has one |
| Section 3: (1), (2) | re-derived; (1) is Lemma 1 with t = B + c(j - 1) | (1) for every layer with an exception; (2) for n = 4 and n = 6 |
| Section 3, stopping rule for n = 3 and n = 5 | re-derived: J >= 3 is what Lemma 2 needs for layer J + 2 | layers 6, 7 and 11, 12 are the first two empty ones, and the ranges 54 and 96 reach B + 6(J + 1) |
| Section 3, table | | 0, 0, 15, 49, 557 exceptions; largest totals 18, 24, 54; B = 12, 18, 24 |
| Lemma 3 and Theorem 2 | re-derived: the six numbers, Bernoulli's inequality, and 12(n - 6) >= 6(n - 1) for n >= 11 | the numbers 108 to 11398 with fractions; the three inequalities for 12 <= n <= 5000; f(n) n(n + 1)/2 > 8 n^12 for n <= 5000 |

The statement was compared with both sources, which I opened on 2026-12-27: the rules are those of Version C of arXiv:2605.23213v1 (one token from one pile, or one from each of two piles), its Lemma 1.1 and
Corollary 1.1 are Theorem 1 (i) and (ii), and Remark 3.1 of hexagon:2612.01254v1 asks for a threshold f(n), "e.g., linear in n". Theorem 2 gives a polynomial one; that a linear one is not shown is said in section 5.

The program is `docs/review-d/token_game_mod_three_fable_check.py`. It imports nothing from the folder and uses integers only. It stores a position as the tuple (a_1, ..., a_n) and makes the moves on the
tuple, where `verify.py` uses numbers in base 256, and it has a second solver on sorted lists of piles.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/token_game_mod_three_fable_check.py` | 1,440,290 cases, 0 failures | 9 s |
| the same with `--six` | n = 6 up to 108 tokens: 9424 exceptions, the largest with 99 tokens; 0 failures | 72 s |
| `verify.py` on six wrong records of my own (one exception dropped, a regular position added, a wrong largest total, the bound too small for n = 3, 4, 5) | each refused with the right reason | |

Three things the program checks that the folder's programs do not:

- The 15 exceptions for n = 3 are exactly the 15 positions with at least three odd piles that Lemma 3.3 of arXiv:2605.23213v1 lists as irregular.
- The three outcomes for n = 7 in Theorem 1.3 of hexagon:2612.01254v1, (2,2,2,2,2,2,3) won, (0,2,2,2,2,2,3) lost and (2,2,2,2,2,2,4) lost, come out the same. They are exceptions with 63, 61 and 70 tokens, which fits
  A_7 <= 756.
- For n = 6 all outcomes up to 108 tokens: by (2) the list is complete, so A_6 = 99 by my program alone; the proof only uses A_6 <= 108.

Only read, not re-derived: nothing in PROOF.md. Not checked: the folder's `check_lemmas.py` and `search.py` (read in part only); the literature search; whether a smaller f works. One remark, not an error:
`verify.py` accepts any bound for n = 1 and 2, which is right, because A_1 = A_2 = 0 is proved in section 3 without a computation.

## Dead ends

- For n = 3 and n = 5 the induction alone does not stop, because each layer may add up to 6 tokens while a pile has only n. Two consecutive layers without exceptions, found by computation, close these cases.
