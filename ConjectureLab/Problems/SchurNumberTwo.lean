module

public import ConjectureLab.Challenges.SchurNumberTwo

/-!
# Schur number `S(2) = 4`

Problem record: `problems/schur_number_two/`. The statement, `SchurFree`, and `Claim` are
frozen in `ConjectureLab.Challenges.SchurNumberTwo`.
-/

@[expose] public section

namespace ConjectureLab.Problems.SchurNumberTwo

open ConjectureLab.Challenges.SchurNumberTwo

/-- Restricting a Schur-free coloring to an initial segment keeps it Schur-free. -/
theorem schurFree_restrict {m n k : ℕ} (hmn : m ≤ n) {c : Fin n → Fin k}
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

/-- `S(2) = 4`, stated as the frozen `Claim`. -/
theorem schurNumber_two : Claim := by
  change IsGreatest {n | ∃ c : Fin n → Fin 2, SchurFree c} 4
  refine ⟨⟨_, schurFree_witness⟩, ?_⟩
  rintro n ⟨c, hc⟩
  by_contra h
  exact not_schurFree_five _ (schurFree_restrict (by omega) hc)

end ConjectureLab.Problems.SchurNumberTwo

end
