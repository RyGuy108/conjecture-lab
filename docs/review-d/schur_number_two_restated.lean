import ConjectureLab.Problems.SchurNumberTwo
open ConjectureLab.Problems.SchurNumberTwo ConjectureLab.Challenges.SchurNumberTwo
#print axioms schurNumber_two
#check (schurNumber_two : IsGreatest {n | ∃ c : Fin n → Fin 2, ∀ x y z : Fin n, ((x : ℕ) + 1) + ((y : ℕ) + 1) = (z : ℕ) + 1 → ¬(c x = c y ∧ c y = c z)} 4)
-- reviewer's own restatement over the integers 1..n, proved from the repo's theorem
theorem review_restated :
    (∃ c : ℕ → Bool, ∀ x y z, 1 ≤ x → 1 ≤ y → z ≤ 4 → x + y = z → ¬(c x = c y ∧ c y = c z)) ∧
    (∀ n, 5 ≤ n → ∀ c : ℕ → Bool, ∃ x y z, 1 ≤ x ∧ 1 ≤ y ∧ z ≤ n ∧ x + y = z ∧ c x = c y ∧ c y = c z) := by
  constructor
  · refine ⟨fun i => i == 2 || i == 3, ?_⟩
    intro x y z hx hy hz h
    subst h
    have : x ≤ 4 := by omega
    have : y ≤ 4 := by omega
    interval_cases x <;> interval_cases y <;> simp_all
  · intro n hn c
    by_contra hno
    have hmem : n ∈ {n | ∃ c : Fin n → Fin 2, SchurFree c} := by
      refine ⟨fun i => if c (i + 1) then 1 else 0, ?_⟩
      intro x y z hxyz hcol
      apply hno
      refine ⟨x + 1, y + 1, z + 1, by omega, by omega, by omega, hxyz, ?_⟩
      obtain ⟨h1, h2⟩ := hcol
      constructor
      · by_cases a : c (x + 1) <;> by_cases b : c (y + 1) <;> simp_all
      · by_cases a : c (y + 1) <;> by_cases b : c (z + 1) <;> simp_all
    have := schurNumber_two.2 hmem
    omega
#print axioms review_restated
