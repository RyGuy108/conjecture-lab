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

There is no Lean statement.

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
