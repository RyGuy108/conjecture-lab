module

public import Mathlib

/-!
# Schur number `S(2) = 4`

Problem record: `problems/schur_number_two/`.

A coloring of `{1, …, n}` with `k` colors is *Schur-free* if no color class contains
`x, y, z` (not necessarily distinct) with `x + y = z`. The Schur number `S(k)` is the
largest `n` that admits a Schur-free `k`-coloring. `S(2) = 4` is the first nontrivial value.

`{1, …, n}` is encoded as `Fin n`, where `i : Fin n` stands for the integer `i + 1`.
-/

@[expose] public section

namespace ConjectureLab.Problems.SchurNumberTwo

/-- `c` colors `{1, …, n}` with no monochromatic solution of `x + y = z`. -/
def SchurFree {n k : ℕ} (c : Fin n → Fin k) : Prop :=
  ∀ x y z : Fin n, ((x : ℕ) + 1) + ((y : ℕ) + 1) = (z : ℕ) + 1 → ¬(c x = c y ∧ c y = c z)

instance {n k : ℕ} (c : Fin n → Fin k) : Decidable (SchurFree c) := by
  unfold SchurFree; infer_instance

/-- Restricting a Schur-free coloring to an initial segment keeps it Schur-free. -/
theorem SchurFree.restrict {m n k : ℕ} (hmn : m ≤ n) {c : Fin n → Fin k}
    (hc : SchurFree c) : SchurFree (c ∘ Fin.castLE hmn) := by
  intro x y z hxyz hcol
  exact hc (Fin.castLE hmn x) (Fin.castLE hmn y) (Fin.castLE hmn z) (by simpa using hxyz)
    (by simpa using hcol)

/-- The coloring `{1, 4} ↦ 0`, `{2, 3} ↦ 1` of `{1, …, 4}` is Schur-free. -/
theorem schurFree_witness : SchurFree (![0, 1, 1, 0] : Fin 4 → Fin 2) := by
  decide

/-- No 2-coloring of `{1, …, 5}` is Schur-free: an exhaustive check of all 32 colorings. -/
theorem not_schurFree_five : ∀ c : Fin 5 → Fin 2, ¬SchurFree c := by
  decide

/-- `S(2) = 4`: four is the largest `n` such that `{1, …, n}` has a Schur-free 2-coloring. -/
theorem schurNumber_two : IsGreatest {n | ∃ c : Fin n → Fin 2, SchurFree c} 4 := by
  refine ⟨⟨_, schurFree_witness⟩, ?_⟩
  rintro n ⟨c, hc⟩
  by_contra h
  exact not_schurFree_five _ (hc.restrict (by omega))

end ConjectureLab.Problems.SchurNumberTwo

end
