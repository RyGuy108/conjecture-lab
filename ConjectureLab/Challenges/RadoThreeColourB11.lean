module

public import Mathlib

/-!
# Challenge: the three-colour Rado number of `a x + 11 y = 11 z`

Problem record: `problems/rado_three_colour_b11/`.

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.RadoThreeColourB11` and must have type exactly `Claim`.

This is Conjecture 1.1 of Ahmed, Zaman and Bright (arXiv:2505.12085) at `b = 11`:
for every `a` coprime to 11 with `a > 11` and `a² + a + 11 > 11² + 11a`, the least `n`
such that every 3-colouring of `{1, …, n}` has a monochromatic solution of
`a x + 11 y = 11 z` (with `x, y, z` not necessarily distinct) is `a³ + a² + 23a + 1`.

`{1, …, n}` is encoded as `Fin n`, where `i : Fin n` stands for the integer `i + 1`.
-/

@[expose] public section

namespace ConjectureLab.Challenges.RadoThreeColourB11

/-- `c` colours `{1, …, n}` with no monochromatic solution of `a x + b y = b z`. -/
def RadoFree {n k : ℕ} (a b : ℕ) (c : Fin n → Fin k) : Prop :=
  ∀ x y z : Fin n, a * ((x : ℕ) + 1) + b * ((y : ℕ) + 1) = b * ((z : ℕ) + 1) →
    ¬(c x = c y ∧ c y = c z)

/-- Conjecture 1.1 of arXiv:2505.12085 at `b = 11`. -/
def Claim : Prop :=
  ∀ a : ℕ, 11 < a → Nat.Coprime a 11 → 11 ^ 2 + 11 * a < a ^ 2 + a + 11 →
    IsLeast {n : ℕ | ∀ c : Fin n → Fin 3, ¬RadoFree a 11 c} (a ^ 3 + a ^ 2 + 23 * a + 1)

end ConjectureLab.Challenges.RadoThreeColourB11

end
