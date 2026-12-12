module

public import Mathlib

/-!
# Challenge: Schur number `S(2) = 4`

Problem record: `problems/schur_number_two/`.

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.SchurNumberTwo` and must have type exactly `Claim`.

A coloring of `{1, …, n}` with `k` colors is *Schur-free* if no color class contains
`x, y, z` (not necessarily distinct) with `x + y = z`. The Schur number `S(k)` is the
largest `n` that admits a Schur-free `k`-coloring.

`{1, …, n}` is encoded as `Fin n`, where `i : Fin n` stands for the integer `i + 1`.
-/

@[expose] public section

namespace ConjectureLab.Challenges.SchurNumberTwo

/-- `c` colors `{1, …, n}` with no monochromatic solution of `x + y = z`. -/
def SchurFree {n k : ℕ} (c : Fin n → Fin k) : Prop :=
  ∀ x y z : Fin n, ((x : ℕ) + 1) + ((y : ℕ) + 1) = (z : ℕ) + 1 → ¬(c x = c y ∧ c y = c z)

instance {n k : ℕ} (c : Fin n → Fin k) : Decidable (SchurFree c) := by
  unfold SchurFree; infer_instance

/-- `S(2) = 4`: four is the largest `n` such that `{1, …, n}` has a Schur-free 2-coloring. -/
def Claim : Prop :=
  IsGreatest {n | ∃ c : Fin n → Fin 2, SchurFree c} 4

end ConjectureLab.Challenges.SchurNumberTwo

end
