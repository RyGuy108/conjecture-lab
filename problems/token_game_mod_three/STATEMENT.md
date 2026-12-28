# Taking one token from one or two piles: when 3 | T decides

- **Field:** combinatorial game theory (Nim variants)
- **Source:** J. McBee, "Disproof of Danai-Ellis-Thanatipanonda Conjecture 3.1 on Multi-Pile OOOOOOB (Version C) and Failure of Threshold Amendments", https://hexagonmath.org/2612.01254v1 (12 Dec 2026), Remark 3.1:
  "It remains open whether there exists a growing threshold function f(n) ... such that a_i >= f(n) for all 1 <= i <= n forces (a_1,...,a_n) to be a P-position if and only if 3 | T(a)."
  The conjecture that it repairs is Conjecture 3.1 of A. Danai, P. Ellis, T. Thanatipanonda, "Generalizing OOOOOOB", Discrete Math. Lett. 18 (2026) 129-136, arXiv:2605.23213v1, with the threshold 2.
- **Added:** 2026-12-27
- **Other AI projects on this source:** FlareZ123/sniper names the threshold question of McBee's Remark 3.1 as a next step and has no attempt at it; 1337isnot1337/solved-conjectures only lists the paper among citing works. s66lem/conjectures treats another game of the paper (Version B).

## Statement

A position is a finite collection of piles of tokens; a_i is the number of piles with i tokens, and T the number of all tokens. A move takes one token from one non-empty pile, or one token from each of two different non-empty piles. Who takes the last token wins. A position is a P-position if the player to move loses with best play.

**Target.** Is there a function f such that every position with largest pile n and a_i >= f(n) for i = 1, ..., n is a P-position exactly when 3 divides T?

The Lean statement is described below.

## The Lean statement (added 2026-12-28)

`ConjectureLab/Challenges/TokenGameModThree.lean` states the target in Lean 4 as `Claim`. It was written from the definitions of the two sources (Danai, Ellis and Thanatipanonda, p. 1; McBee, sections 1 and 2.1 and Remark 3.1, all opened and read on 2026-12-28) and frozen before any Lean proof. Mathlib v4.36.0 has multisets and no combinatorial games, so the file defines the game itself:

| Lean | What it is | Why it is the statement above |
| --- | --- | --- |
| a position `p : Multiset ℕ` | a finite multiset of pile sizes; a 0 is an empty pile | McBee, section 1: "a position is a finite multiset of positive pile sizes"; his formal model (section 2.1) keeps "0 entries" for "empty piles (unavailable to pick)". Empty piles change neither the moves nor the number of tokens |
| `Step p q` | `p = (s + 1) ::ₘ r` and `q = s ::ₘ r` for some s and r; or `p = (s + 1) ::ₘ (s' + 1) ::ₘ r` and `q = s ::ₘ s' ::ₘ r` | "(1) remove 1 token from one pile, or (2) choose two distinct piles and remove 1 token from each". Two different piles are two members of the multiset; they may have the same size |
| `Lose p`, `Win p` | by mutual induction: `Win p` if some q with `Step p q` has `Lose q`; `Lose p` if every q with `Step p q` has `Win q` | the P-positions and N-positions; "The last player to move wins", so a position without a move is lost for the player to move. This is the definition in McBee's section 2.1. Every step lowers the number of tokens, so each position is of exactly one kind (proved in the proof module, not part of `Claim`) |
| `∀ x ∈ p, x ≤ n` and `∀ i, 1 ≤ i → i ≤ n → f n ≤ p.count i` | all piles have at most n tokens, and for i = 1, ..., n there are at least f(n) piles with i tokens | "a_i >= f(n) for all 1 <= i <= n", where (a_1, ..., a_n) is "the position containing a_i piles of size i" |
| `p.sum` | the sum of the pile sizes | T, "total token count T(a) = sum of i a_i" |
| `Claim` | there is `f : ℕ → ℕ` with `StrictMono f` such that for all n and all p with the two hypotheses: `Lose p ↔ 3 ∣ p.sum` | the target: a threshold function exists. `StrictMono f` is the word "growing" of the remark |

`Claim` is Theorem 2 of PROOF.md as the statement that a threshold function exists. It leaves out the polynomial bound f(n) = 16 n^10 + 3 and Lemma 3, and Theorem 1 as a statement of its own (the proof needs parts (i) and (ii) and proves them on the way; part (iii) is proved as "for each n there is a number above which every position with at least three odd piles follows the rule").

The definitions were tested before the freeze: `lean_definitions_check.py` writes them out in Python and compares what they give with a second program that plays the game as the sources word it (the 241 positions with piles up to 4 and at most 14 tokens, each also with two empty piles added) and with facts printed in the sources: Lemma 1.1, Corollary 1.1, Lemma 3.1, Lemma 3.3 (the range of its Figure 3.1 and all positions with at most 24 tokens), Lemma 3.4, McBee's Remark 1.2, and that with threshold 2 and n = 3 the rule fails exactly at (2, 2, 3): 13 groups of comparisons, 0 failures, under 1 s. Three wrong variants (only one pile per move; two piles must differ in size; the last player to move loses) fail 11, 10 and 10 of the groups.

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 26 repositories of prior-repos.toml, fetched the same day (one, lefttosolve2/open-math-agents, could not be updated; its earlier copy was searched): both sources, "slow Nim", "Moore Nim": the two repositories above.
  - GitHub code search for the number of the source: no work on it. alphaXiv and web search on slow Nim with at most two piles, newest first: the papers below.
  - Not searched: Google Scholar, MathSciNet, zbMATH. Zenodo and DataCite could not be reached from the machine used. Later versions of the source were not looked for after 2026-12-26.
- **Sources:**
  - The source, opened 2026-12-26, read, and arXiv:2605.23213v1, opened 2026-12-26.
  - V. Gurvich, N. B. Ho, arXiv:1508.05777: slow Nim with few piles; opened, no rule with 3 | T. V. Gurvich, S. Heubach, N. B. Ho, N. Chikin, "Slow k-Nim", Integers 20 (2020) G3: not opened; quoted from arXiv:2612.25516.
  - V. Gurvich, M. Naumova, arXiv:2612.25516 (December 2026), read in full: another question on the same games. arXiv:2611.27343 (November 2026), read through a summary of its statements: remoteness for at most five piles. Neither has the rule.
- **What is known:** the conjecture with threshold 2 is false (McBee, December 2026). For few piles the P-positions are known (Gurvich and others).
- **Verdict:** open in the source; no solution found in the places above. This folder adds a written proof that such an f exists.

## Target screen

- **Why this target:** a recent, precise question with a simple rule behind it.
- **Best known and the gap:** the threshold 2 fails; nothing for growing thresholds.
- **What would count:** any f; a good f; or a proof that none exists.
- **First attack:** show that only finitely many positions with piles up to n and three or more odd piles break the rule.

## Plan

An induction on the largest pile and on the number of piles of that size. n = 3 and n = 5 need a finite computation from the rules, which verify.py does.
