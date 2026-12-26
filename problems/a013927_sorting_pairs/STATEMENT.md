# A013927: sorting pairs in bins, terms at Winkler's bound

- **Field:** math
- **Source:** OEIS A013927 (Brightwell, Littman, Winkler); M. Strehler, "Reversing piles of two
  cards by adjacent transpositions", arXiv:2612.11309v1 (7 Dec 2026); H. Ito, J. Teruyama,
  Y. Yoshida, Progress in Informatics 9 (2012) 3-7
- **Added:** 2026-12-17

## Statement

There are n piles of two cards, {1,1}, {2,2}, ..., {n,n}, in a row. A move exchanges one card of
a pile with one card of an adjacent pile. a(n) is the least number of moves that reverse the
row, ending with {n,n}, ..., {1,1}. Winkler's lower bound is a(n) >= ceil(n(2n-1)/3), so a
solution with exactly that many moves determines a(n). Ito, Teruyama and Yoshida conjectured
that n = 6 is the only n where the bound is not reached (a(6) = 23 > 22). No Lean challenge.

## Literature check

- **Searches (2026-12-17):** OEIS A013927 page (opened); arXiv abs and HTML of 2612.11309
  (opened, wave lists copied); web searches "sorting pairs in bins Winkler", "A013927 a(24)",
  "reversing piles of two cards adjacent transpositions" (found only the OEIS entry, the Ito et
  al. paper and Strehler's paper).
- **What is known:** OEIS lists a(1..23) (a(9)..a(23) from Strehler, Dec 2026) and comments
  a(25) = 409, a(27) = 477; it also records a(n) = n(2n-1)/3 for n = 2^k + 1 (Ito et al.), which
  covers n = 33 and 65. Strehler gives optimal solutions for 9 <= n <= 23, 25 and 27, proves the
  bound again with a potential function, shows (Corollary 5) that for n not 1 mod 3 a solution
  meets the bound iff every move is a "standard move" (high card of the left pile with low card
  of the right, in destination labels), and says n = 24 (bound 376) and n = 26 (bound 442) are
  open: no solution of that length was found.
- **Found later (2026-12-26, `conjecture-lab prior`):** github.com/FlareZ123/sniper, an AI project, `problems/winkler-card-pile-reversal`,
  first committed on 9 December 2026, eight days before this folder. a(24) = 376 (commit 4c8fd81f1d), a(26) = 442 and a(28) = 514
  (e6f9eee6d5), and a theorem (01bc60d9c7): if a solution at the bound for k starts with the sweep over the boundaries 1, ..., k-1, there is one for 2k-1. It lists
  a(29) = 551, a(35) = 805 and every other odd n from 31 to 45. Later commits claim more even terms and infinite families. Read there: the README and the proof of the theorem. Checked here: the move lists for 24 and 26, by `check` in verify.py.
- **Verdict:** a(29) and a(35) are not new, and a(24) and a(26) are no longer open. On 2026-12-17 the searches above had found no term beyond n = 27 except n = 33.

## Target screen

- **Why this target:** a named puzzle with an OEIS entry and a stated conjecture, extended 10
  days before this problem was added; a solution is a list of integers checked in milliseconds.
- **Best known and the gap:** terms known for n <= 23, 25, 27, 33, 65 (and 2^k + 1); a(24),
  a(26) stated open; nothing reported for 28 <= n <= 32 or n >= 34 except 2^k + 1.
- **What would count:** a solution of exactly ceil(n(2n-1)/3) moves for a new n (easy variant,
  "farming" terms), and above all for n = 24 or 26. Showing a(24) > 376 would disprove the
  Ito-Teruyama-Yoshida conjecture, but needs an exhaustive search we do not have.
- **First attack:** depth-first search over Strehler's standard moves, seeded with the start of
  his solutions; then the time-reversal symmetry (Lemma 9) with his phase A as a fixed prefix.

## Plan

search.py (with core_search.c) builds solutions of the form P + core + reverse(P), where P is
Strehler's phase A, and searches the core wave by wave with an exact pruning invariant.
result.json lists each solution as n and its boundaries. verify.py replays every move on actual
piles with plain integers and checks the final row and the move count against the bound.
