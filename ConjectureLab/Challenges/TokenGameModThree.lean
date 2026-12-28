module

public import Mathlib

/-!
# Challenge: a threshold function for the token game with one or two piles per move

Problem record: `problems/token_game_mod_three/` (STATEMENT.md, and Theorem 2 of PROOF.md, as the
statement that a threshold function exists).

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.TokenGameModThree` and a theorem listed there must have type exactly
`Claim`.

The game is Version C of A. Danai, P. Ellis, T. A. Thanatipanonda, "Generalizing OOOOOOB",
arXiv:2605.23213v1: "a player may remove any one token or select two piles and remove one token
from each", and "The last player to move wins" (p. 1).

The question is Remark 3.1 of J. McBee, "Disproof of Conjecture 3.1 on Multi-Pile OOOOOOB
(Version C) and Failure of Threshold Amendments", hexagonmath.org/2612.01254v1. Its definitions
(section 1): "In Version C, a position is a finite multiset of positive pile sizes, and on each
turn a player may either: (1) remove 1 token from one pile, or (2) choose two distinct piles and
remove 1 token from each. Let (a_1, ..., a_n) denote the position containing a_i piles of size i
for each 1 <= i <= n (dropping empty piles), with total token count T(a) = sum of i a_i." Its
formal model (section 2.1) is a list of pile sizes in which "0 entries correspond to empty piles
(unavailable to pick)", with outcome classes Win and Lose "defined cleanly by mutual induction:
Win p holds if some Step p q reaches Lose q, and Lose p holds if every Step p q reaches Win q".
Remark 3.1: "It remains open whether there exists a growing threshold function f(n) (e.g., linear
in n) such that a_i >= f(n) for all 1 <= i <= n forces (a_1, ..., a_n) to be a P-position if and
only if 3 | T(a)."

Mathlib (v4.36.0) has multisets, but no combinatorial games (no file of it names games, Nim or
impartial games), so the moves and the outcome classes are defined here, as in the source's own
model.
-/

@[expose] public section

namespace ConjectureLab.Challenges.TokenGameModThree

/-- A move of Version C from the position `p` to the position `q`. A position is a multiset of
pile sizes; a pile of size 0 is an empty pile, from which nothing can be taken, as in section 2.1
of the source. The first kind of move takes one token from one pile with `s + 1` tokens. The
second kind takes one token from each of two different piles, with `s + 1` and `s' + 1` tokens
(two different piles may have the same size). -/
def Step (p q : Multiset ℕ) : Prop :=
  (∃ (s : ℕ) (r : Multiset ℕ), p = (s + 1) ::ₘ r ∧ q = s ::ₘ r) ∨
    ∃ (s s' : ℕ) (r : Multiset ℕ), p = (s + 1) ::ₘ (s' + 1) ::ₘ r ∧ q = s ::ₘ s' ::ₘ r

mutual

/-- The N-positions: the player to move wins, that is, some move leads to a P-position. -/
inductive Win : Multiset ℕ → Prop
  | intro {p q : Multiset ℕ} : Step p q → Lose q → Win p

/-- The P-positions: the player to move loses, that is, every move leads to an N-position. A
position without a move is of this kind: who takes the last token wins. -/
inductive Lose : Multiset ℕ → Prop
  | intro {p : Multiset ℕ} : (∀ q, Step p q → Win q) → Lose p

end

/-- The statement: a growing threshold function exists.

There is a strictly increasing function `f` such that for every `n`, every position whose piles
have at most `n` tokens and which has at least `f n` piles of each size `1, ..., n` is a
P-position exactly if 3 divides its number of tokens. -/
def Claim : Prop :=
  ∃ f : ℕ → ℕ, StrictMono f ∧ ∀ (n : ℕ) (p : Multiset ℕ), (∀ x ∈ p, x ≤ n) →
    (∀ i, 1 ≤ i → i ≤ n → f n ≤ p.count i) → (Lose p ↔ 3 ∣ p.sum)

end ConjectureLab.Challenges.TokenGameModThree
