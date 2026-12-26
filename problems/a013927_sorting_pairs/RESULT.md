# Result: A013927, sorting pairs in bins

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**a(29) = 551 and a(35) = 805. Not new: github.com/FlareZ123/sniper had both eight days earlier (STATEMENT.md, What is known).** result.json has a solution of exactly
ceil(n(2n-1)/3) moves for each, which meets Winkler's lower bound. Neither n is in OEIS
A013927 or arXiv:2612.11309 (read 2026-12-17), and neither is of the form 2^k + 1.
This folder has no solution for a(24) and a(26); the same repository does, and `check` in verify.py accepts both of its move lists (376 and 442 moves, run on 2026-12-26).

Both solutions have the shape P + core + reverse(P) of Strehler's Lemma 9, with P his phase A
(the waves W(ceil(f/2) <- f) for f = 2, ..., n-1) and reverse(P) played backwards with labels
v -> n+1-v. The core has 159 moves for n = 29 and 227 for n = 35. The same skeleton re-finds
n = 21, 23 and 27 in under a second (n = 27 kept as a control).

## How it was checked

- `python3 problems/a013927_sorting_pairs/verify.py` (exit 0, under a second) replays every
  move on piles {1,1}, ..., {n,n} with plain integers, rejects out-of-range boundaries and
  exchanges of equal cards, checks the final row is {n,n}, ..., {1,1}, and checks the move count
  equals ceil(n(2n-1)/3). Any exchange of two cards is a legal move, so passing proves the term.
- A second checker written separately (a different representation, outside the repo) agrees on
  both solutions.
- Controls: 3 good (the OEIS example for n = 3, Strehler's n = 23 solution, our n = 27), 9 bad
  (one move missing, one extra, one changed, two swapped, boundary out of range, wrong n, float
  n, an exchange of equal cards, no solutions).
- `python3 problems/a013927_sorting_pairs/search.py` compiles core_search.c (gcc -O2) and
  rebuilds result.json in about 40 s (n = 29: 84M nodes; n = 35: 11M nodes). The pruning:
  under standard moves, for each pair of values u < v, the sum over the four copy pairs of
  sgn(pos u - pos v) never increases, so every state on the core must be at least the target on
  every pair.

## Review

None yet.

## Dead ends

- n = 24, 26: the phase-A skeleton fails within 20 nodes for every even n tried (20, 24, 26, 30,
  32), exhaustively, so even n needs another shape. For n = 20, all 2,025 pairs of phase-A-type
  openings with extra waves also failed.
- Time reversal combined with mirroring the row (middle state with pile i equal to pile
  n+1-i): exhaustive search finds no such solution for any even n from 8 to 32 (n not 1 mod 3).
- Plain wave-level DFS for n = 24, 26 from 3- and 5-wave openings: about 170 restarts at 5M
  nodes each, and 372 restarts of 8 minutes each in an earlier round, found nothing. Searches
  finish easily from 15 to 20 waves into a known solution, so the opening is the hard part.
- n = 28, 31 (1 mod 3, where the bound allows 2 extra defect): a relaxed core search found
  nothing in 5 minutes and also failed on the known n = 25, so it is not yet a working method.
- n = 39, 41 with the phase-A skeleton: nothing in 170 s each.
- Next: a different skeleton for even n (Strehler's even solutions n = 20, 22 are not of the
  P + core + reverse(P) form); terms n = 37, 38 and beyond with the odd skeleton.
