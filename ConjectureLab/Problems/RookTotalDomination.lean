module

public import Mathlib
public import ConjectureLab.Challenges.RookTotalDomination

/-!
# Total k-domination of the rook's graph

Problem record: `problems/rook_total_domination/`. The definitions and `Claim` are frozen in
`ConjectureLab.Challenges.RookTotalDomination`. The final theorem is
`rook_domination_claim : Claim`.

* A set `S` of cells has row sums `rowSum S i` and column sums `colSum S j`. The number of
  neighbours of a cell in `S` is the row sum plus the column sum, minus 2 if the cell is in `S`
  (`ncard_nbrs`), so `S` is total `k`-dominating exactly if condition (1) of PROOF.md holds
  (`dominating_iff`).

* Theorem A (`theoremA`) follows section 1 of PROOF.md: `lower_bound_core` finds `a`, counts the
  rows and columns with sums `a + 1` and at least `a + 2` (and `b + 1`, at least `b + 2`), and
  proves (5) and (6); `arith_core` is the inequality (8) in its four cases and `arith_final`
  derives condition (4).

* Theorem C (`theoremC`): `k` full columns (`fullColumns`, Lemma 2), and `admissible_ge`, which
  is Lemma 3 and the convexity step of PROOF.md in integers: every `T` with the three conditions
  is at least `kn` when `3m >= (2k + 1)n`.
-/

@[expose] public section

namespace ConjectureLab.Problems.RookTotalDomination

open ConjectureLab.Challenges.RookTotalDomination SimpleGraph

/-! ## Row sums and column sums of a set of cells -/

section Counting

variable {ι κ : Type}

/-- The number of cells of `S` in the row `i`. -/
def rowSum [DecidableEq ι] (S : Finset (ι × κ)) (i : ι) : ℕ := (S.filter fun p => p.1 = i).card

/-- The number of cells of `S` in the column `j`. -/
def colSum [DecidableEq κ] (S : Finset (ι × κ)) (j : κ) : ℕ := (S.filter fun p => p.2 = j).card

/-- The cells of `S` whose row has the property `P`, counted row by row. -/
theorem card_filter_fst [Fintype ι] [DecidableEq ι] (S : Finset (ι × κ)) (P : ι → Prop)
    [DecidablePred P] :
    (S.filter fun p => P p.1).card = ∑ i, if P i then rowSum S i else 0 := by
  rw [Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (t := Finset.univ)
    fun _ _ => Finset.mem_univ _]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.filter_filter]
  split_ifs with h
  · unfold rowSum
    congr 1
    ext p
    simp only [Finset.mem_filter]
    constructor
    · rintro ⟨hp, _, rfl⟩
      exact ⟨hp, rfl⟩
    · rintro ⟨hp, rfl⟩
      exact ⟨hp, h, rfl⟩
  · rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
    rintro p _ ⟨hp, rfl⟩
    exact h hp

/-- The cells of `S` whose column has the property `P`, counted column by column. -/
theorem card_filter_snd [Fintype κ] [DecidableEq κ] (S : Finset (ι × κ)) (P : κ → Prop)
    [DecidablePred P] :
    (S.filter fun p => P p.2).card = ∑ j, if P j then colSum S j else 0 := by
  rw [Finset.card_eq_sum_card_fiberwise (f := Prod.snd) (t := Finset.univ)
    fun _ _ => Finset.mem_univ _]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Finset.filter_filter]
  split_ifs with h
  · unfold colSum
    congr 1
    ext p
    simp only [Finset.mem_filter]
    constructor
    · rintro ⟨hp, _, rfl⟩
      exact ⟨hp, rfl⟩
    · rintro ⟨hp, rfl⟩
      exact ⟨hp, h, rfl⟩
  · rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
    rintro p _ ⟨hp, rfl⟩
    exact h hp

theorem card_eq_sum_rowSum [Fintype ι] [DecidableEq ι] (S : Finset (ι × κ)) :
    S.card = ∑ i, rowSum S i := by
  simpa using card_filter_fst S fun _ => True

theorem card_eq_sum_colSum [Fintype κ] [DecidableEq κ] (S : Finset (ι × κ)) :
    S.card = ∑ j, colSum S j := by
  simpa using card_filter_snd S fun _ => True

end Counting

/-! ## Counting the values of a function with a lower bound

These four statements are used for the row sums with `a` and for the column sums with `b`. -/

section Levels

variable {ι : Type} [Fintype ι]

/-- Counting by rows: `T - an >= R1 + 2 R2`. -/
theorem sum_ge (r : ι → ℕ) (a : ℕ) (h : ∀ i, a ≤ r i) :
    a * Fintype.card ι + (Finset.univ.filter fun i => r i = a + 1).card +
      2 * (Finset.univ.filter fun i => a + 2 ≤ r i).card ≤ ∑ i, r i := by
  have h1 : ∀ i, a + (if r i = a + 1 then 1 else 0) + 2 * (if a + 2 ≤ r i then 1 else 0) ≤ r i := by
    intro i
    have := h i
    split_ifs <;> omega
  calc a * Fintype.card ι + (Finset.univ.filter fun i => r i = a + 1).card +
        2 * (Finset.univ.filter fun i => a + 2 ≤ r i).card
      = ∑ i, (a + (if r i = a + 1 then 1 else 0) + 2 * (if a + 2 ≤ r i then 1 else 0)) := by
        rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum,
          ← Finset.card_filter, ← Finset.card_filter, Finset.sum_const, Finset.card_univ,
          smul_eq_mul, mul_comm]
    _ ≤ ∑ i, r i := Finset.sum_le_sum fun i _ => h1 i

/-- The sum over the low rows: at least `a` for each, and one more for each row with `a + 1`. -/
theorem low_sum_ge (r : ι → ℕ) (a : ℕ) (h : ∀ i, a ≤ r i) :
    a * (Finset.univ.filter fun i => r i ≤ a + 1).card +
      (Finset.univ.filter fun i => r i = a + 1).card ≤ ∑ i, if r i ≤ a + 1 then r i else 0 := by
  have h1 : ∀ i, a * (if r i ≤ a + 1 then 1 else 0) + (if r i = a + 1 then 1 else 0) ≤
      if r i ≤ a + 1 then r i else 0 := by
    intro i
    have := h i
    split_ifs <;> omega
  calc a * (Finset.univ.filter fun i => r i ≤ a + 1).card +
        (Finset.univ.filter fun i => r i = a + 1).card
      = ∑ i, (a * (if r i ≤ a + 1 then 1 else 0) + (if r i = a + 1 then 1 else 0)) := by
        rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.card_filter, ← Finset.card_filter]
    _ ≤ _ := Finset.sum_le_sum fun i _ => h1 i

/-- Every row is low or has at least `a + 2`. -/
theorem low_add_high (r : ι → ℕ) (a : ℕ) :
    (Finset.univ.filter fun i => r i ≤ a + 1).card +
      (Finset.univ.filter fun i => a + 2 ≤ r i).card = Fintype.card ι := by
  have h1 : ∀ i, (if r i ≤ a + 1 then 1 else 0) + (if a + 2 ≤ r i then 1 else 0) = 1 := by
    intro i
    split_ifs <;> omega
  rw [Finset.card_filter, Finset.card_filter, ← Finset.sum_add_distrib,
    Finset.sum_congr rfl fun i _ => h1 i]
  simp

/-- The rows with exactly `a + 1` hold `(a + 1) R1` cells. -/
theorem sum_level (r : ι → ℕ) (a : ℕ) :
    (∑ i, if r i = a + 1 then r i else 0) =
      (a + 1) * (Finset.univ.filter fun i => r i = a + 1).card := by
  have h1 : ∀ i, (if r i = a + 1 then r i else 0) = (a + 1) * (if r i = a + 1 then 1 else 0) := by
    intro i
    split_ifs with h
    · rw [h, mul_one]
    · rw [mul_zero]
  rw [Finset.sum_congr rfl fun i _ => h1 i, ← Finset.mul_sum, ← Finset.card_filter]

end Levels

/-! ## The arithmetic of section 1 -/

section Arithmetic

/-- The inequality (8) of PROOF.md, in its four cases: `y <= a u + b v + R1 + C1`, where
`u = floor(P/2) - R2` and `v = floor(Q/2) - C2`. -/
theorem arith_core (a b R1 C1 u v y : ℕ) (hu : R1 ≤ 2 * u + 1) (hv : C1 ≤ 2 * v + 1)
    (h1 : y ≤ R1 * C1) (h2 : y ≤ (a + 1) * R1) (h3 : y ≤ (b + 1) * C1) :
    y ≤ a * u + b * v + R1 + C1 := by
  rcases Nat.eq_zero_or_pos R1 with h0 | hR
  · subst h0
    simp only [zero_mul, Nat.le_zero] at h1
    omega
  rcases Nat.eq_zero_or_pos C1 with h0 | hC
  · subst h0
    simp only [mul_zero, Nat.le_zero] at h1
    omega
  obtain ⟨r, rfl⟩ : ∃ r, R1 = r + 1 := ⟨R1 - 1, by omega⟩
  obtain ⟨c, rfl⟩ : ∃ c, C1 = c + 1 := ⟨C1 - 1, by omega⟩
  have hr : r ≤ 2 * u := by omega
  have hc : c ≤ 2 * v := by omega
  have e1 : a * r ≤ a * (2 * u) := Nat.mul_le_mul_left a hr
  have e2 : b * c ≤ b * (2 * v) := Nat.mul_le_mul_left b hc
  rcases le_total c a with hca | hca <;> rcases le_total r b with hrb | hrb
  · -- C1 <= a + 1 and R1 <= b + 1
    have e3 : c * r ≤ a * r := Nat.mul_le_mul_right r hca
    have e4 : r * c ≤ b * c := Nat.mul_le_mul_right c hrb
    nlinarith
  · -- C1 <= a + 1 and R1 >= b + 1
    have e3 : a * b ≤ a * r := Nat.mul_le_mul_left a hrb
    have e4 : c * b ≤ a * b := Nat.mul_le_mul_right b hca
    nlinarith
  · -- C1 >= a + 1 and R1 <= b + 1
    have e3 : b * a ≤ b * c := Nat.mul_le_mul_left b hca
    have e4 : r * a ≤ b * a := Nat.mul_le_mul_right a hrb
    nlinarith
  · -- C1 >= a + 1 and R1 >= b + 1
    nlinarith

/-- Condition (4) from the counts: (6), `P >= R1 + 2 R2`, `Q >= C1 + 2 C2` and (5). -/
theorem arith_final (a b n m T R1 R2 C1 C2 L M y : ℕ) (hn : L + R2 = n) (hm : M + C2 = m)
    (hP : a * n + R1 + 2 * R2 ≤ T) (hQ : b * m + C1 + 2 * C2 ≤ T)
    (h6 : a * L + R1 + b * M + C1 ≤ T + y) (h1 : y ≤ R1 * C1) (h2 : y ≤ (a + 1) * R1)
    (h3 : y ≤ (b + 1) * C1) :
    a * n + b * m ≤ T + a * ((T - a * n) / 2) + b * ((T - b * m) / 2) := by
  obtain ⟨u, hu⟩ : ∃ u, (T - a * n) / 2 = R2 + u := Nat.exists_eq_add_of_le (by omega)
  obtain ⟨v, hv⟩ : ∃ v, (T - b * m) / 2 = C2 + v := Nat.exists_eq_add_of_le (by omega)
  have hcore := arith_core a b R1 C1 u v y (by omega) (by omega) h1 h2 h3
  rw [hu, hv, ← hn, ← hm]
  nlinarith

end Arithmetic

/-! ## The lower bound on a board -/

section Core

variable {ι κ : Type} [Fintype ι] [Fintype κ] [DecidableEq ι] [DecidableEq κ]

/-- Section 1 of PROOF.md: a set of cells with condition (1) has a number `a` in `0, ..., k` for
which its size satisfies the conditions (2), (3) and (4). -/
theorem lower_bound_core [Nonempty ι] {k : ℕ} (S : Finset (ι × κ))
    (hS : ∀ i j, k + 2 * (if (i, j) ∈ S then 1 else 0) ≤ rowSum S i + colSum S j) :
    ∃ a, a ≤ k ∧ Admissible (Fintype.card ι) (Fintype.card κ) a (k - a) S.card := by
  obtain ⟨i0, hi0⟩ := Finite.exists_min (rowSum S)
  by_cases hk : k ≤ rowSum S i0
  · -- every row sum is at least `k`: take `a = k`
    have h2 : k * Fintype.card ι ≤ S.card := by
      rw [card_eq_sum_rowSum S]
      calc k * Fintype.card ι = ∑ _i : ι, k := by simp [mul_comm]
        _ ≤ _ := Finset.sum_le_sum fun i _ => hk.trans (hi0 i)
    refine ⟨k, le_rfl, h2, ?_, ?_⟩
    · simp
    · simp only [Nat.sub_self, zero_mul, add_zero]
      exact Nat.le_add_right_of_le h2
  · -- some row sum is `a < k`
    obtain ⟨a, ha⟩ : ∃ a, a = rowSum S i0 := ⟨_, rfl⟩
    rw [← ha] at hk hi0
    obtain ⟨b, hb⟩ : ∃ b, k = a + b := Nat.exists_eq_add_of_le (by omega)
    have hkb : k - a = b := by omega
    have hcol : ∀ j, b ≤ colSum S j := by
      intro j
      have := hS i0 j
      omega
    have hT := card_eq_sum_rowSum S
    have hT' := card_eq_sum_colSum S
    have hP := sum_ge (rowSum S) a hi0
    have hQ := sum_ge (colSum S) b hcol
    rw [← hT] at hP
    rw [← hT'] at hQ
    -- the cells in a low row or a low column: (6)
    have hA : a * (Finset.univ.filter fun i => rowSum S i ≤ a + 1).card +
        (Finset.univ.filter fun i => rowSum S i = a + 1).card ≤
        (S.filter fun p => rowSum S p.1 ≤ a + 1).card := by
      rw [card_filter_fst S fun i => rowSum S i ≤ a + 1]
      exact low_sum_ge (rowSum S) a hi0
    have hB : b * (Finset.univ.filter fun j => colSum S j ≤ b + 1).card +
        (Finset.univ.filter fun j => colSum S j = b + 1).card ≤
        (S.filter fun p => colSum S p.2 ≤ b + 1).card := by
      rw [card_filter_snd S fun j => colSum S j ≤ b + 1]
      exact low_sum_ge (colSum S) b hcol
    have hU := Finset.card_union_add_card_inter (S.filter fun p => rowSum S p.1 ≤ a + 1)
      (S.filter fun p => colSum S p.2 ≤ b + 1)
    rw [← Finset.filter_and] at hU
    have hU' : ((S.filter fun p => rowSum S p.1 ≤ a + 1) ∪
        (S.filter fun p => colSum S p.2 ≤ b + 1)).card ≤ S.card :=
      Finset.card_le_card (Finset.union_subset (Finset.filter_subset _ _)
        (Finset.filter_subset _ _))
    -- the cells in a low row and a low column: (5)
    have hY : ∀ p ∈ S.filter (fun p => rowSum S p.1 ≤ a + 1 ∧ colSum S p.2 ≤ b + 1),
        rowSum S p.1 = a + 1 ∧ colSum S p.2 = b + 1 := by
      intro p hp
      obtain ⟨hpS, h1, h2⟩ := Finset.mem_filter.mp hp
      have := hS p.1 p.2
      simp only [Prod.mk.eta, hpS, ↓reduceIte] at this
      omega
    have h51 : (S.filter fun p => rowSum S p.1 ≤ a + 1 ∧ colSum S p.2 ≤ b + 1).card ≤
        (Finset.univ.filter fun i => rowSum S i = a + 1).card *
          (Finset.univ.filter fun j => colSum S j = b + 1).card := by
      rw [← Finset.card_product]
      refine Finset.card_le_card fun p hp => ?_
      obtain ⟨h1, h2⟩ := hY p hp
      simp [h1, h2]
    have h52 : (S.filter fun p => rowSum S p.1 ≤ a + 1 ∧ colSum S p.2 ≤ b + 1).card ≤
        (a + 1) * (Finset.univ.filter fun i => rowSum S i = a + 1).card := by
      rw [← sum_level (rowSum S) a, ← card_filter_fst S fun i => rowSum S i = a + 1]
      refine Finset.card_le_card fun p hp => ?_
      exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hp).1, (hY p hp).1⟩
    have h53 : (S.filter fun p => rowSum S p.1 ≤ a + 1 ∧ colSum S p.2 ≤ b + 1).card ≤
        (b + 1) * (Finset.univ.filter fun j => colSum S j = b + 1).card := by
      rw [← sum_level (colSum S) b, ← card_filter_snd S fun j => colSum S j = b + 1]
      refine Finset.card_le_card fun p hp => ?_
      exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hp).1, (hY p hp).2⟩
    refine ⟨a, by omega, ?_⟩
    rw [hkb]
    refine ⟨by omega, by omega, ?_⟩
    exact arith_final a b _ _ S.card _ _ _ _ _ _ _ (low_add_high (rowSum S) a)
      (low_add_high (colSum S) b) hP hQ (by omega) h51 h52 h53

end Core

/-! ## The rook's graph -/

section Rook

/-- The number of neighbours of the cell `v` in `S`, with 2 added if `v` is in `S`, is the row
sum plus the column sum: `r_i + c_j - 2 x_ij` of PROOF.md. -/
theorem ncard_nbrs (n m : ℕ) (S : Finset (Fin n × Fin m)) (v : Fin n × Fin m) :
    {w | w ∈ S ∧ (rook n m).Adj v w}.ncard + 2 * (if v ∈ S then 1 else 0) =
      rowSum S v.1 + colSum S v.2 := by
  classical
  have hset : {w | w ∈ S ∧ (rook n m).Adj v w} = ↑(S.filter fun w => (rook n m).Adj v w) := by
    ext w
    simp
  rw [hset, Set.ncard_coe_finset, ← Finset.sum_ite_eq' S v fun _ => 1, rowSum, colSum,
    Finset.card_filter, Finset.card_filter, Finset.card_filter, Finset.mul_sum,
    ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun w _ => ?_
  obtain ⟨i, j⟩ := v
  obtain ⟨i', j'⟩ := w
  simp only [rook, boxProd_adj, completeGraph_eq_top, top_adj, Prod.mk.injEq]
  rcases eq_or_ne i' i with rfl | h1
  · rcases eq_or_ne j' j with rfl | h2
    · simp
    · simp [h2, h2.symm]
  · rcases eq_or_ne j' j with rfl | h2
    · simp [h1, h1.symm]
    · simp [h1, h2, h1.symm, h2.symm]

/-- A set of cells is total `k`-dominating in the rook's graph exactly if condition (1) of
PROOF.md holds. -/
theorem dominating_iff (n m k : ℕ) (S : Finset (Fin n × Fin m)) :
    IsTotalDominating (rook n m) k S ↔
      ∀ i j, k + 2 * (if (i, j) ∈ S then 1 else 0) ≤ rowSum S i + colSum S j := by
  constructor
  · intro h i j
    have h1 := h (i, j)
    have h2 : _ = rowSum S i + colSum S j := ncard_nbrs n m S (i, j)
    omega
  · rintro h ⟨i, j⟩
    have h1 := h i j
    have h2 : _ = rowSum S i + colSum S j := ncard_nbrs n m S (i, j)
    change k ≤ _
    omega

/-- A number `a` with the three conditions bounds the formula. -/
theorem f_le_of_admissible {n m k a T : ℕ} (ha : a ≤ k) (h : Admissible n m a (k - a) T) :
    f n m k ≤ T :=
  (ciInf_le (OrderBot.bddBelow _) (⟨a, by omega⟩ : Fin (k + 1))).trans (Nat.sInf_le h)

/-- Every total `k`-dominating set of the rook's graph has at least `f(n, m, k)` cells. -/
theorem f_le_card (n m k : ℕ) (S : Finset (Fin n × Fin m))
    (hS : IsTotalDominating (rook n m) k S) : f n m k ≤ S.card := by
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · exact f_le_of_admissible le_rfl ⟨by simp, by simp, by simp⟩
  · have : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
    obtain ⟨a, ha, h⟩ := lower_bound_core S ((dominating_iff n m k S).mp hS)
    rw [Fintype.card_fin, Fintype.card_fin] at h
    exact f_le_of_admissible ha h

/-- Theorem A of PROOF.md. -/
theorem theoremA (n m k : ℕ) (h : ∃ S : Finset (Fin n × Fin m), IsTotalDominating (rook n m) k S) :
    f n m k ≤ gammaT (rook n m) k := by
  have hne : {t : ℕ | ∃ S : Finset (Fin n × Fin m),
      S.card = t ∧ IsTotalDominating (rook n m) k S}.Nonempty := by
    obtain ⟨S, hS⟩ := h
    exact ⟨S.card, S, rfl, hS⟩
  obtain ⟨S, hc, hS⟩ := Nat.sInf_mem hne
  unfold gammaT
  rw [← hc]
  exact f_le_card n m k S hS

end Rook

/-! ## Long boards -/

section Long

/-- Lemma 3 and the convexity step of PROOF.md, in integers: on a long board every `T` with the
three conditions is at least `kn`. -/
theorem admissible_ge {n m k a T : ℕ} (hlong : (2 * k + 1) * n ≤ 3 * m) (ha : a ≤ k)
    (h : Admissible n m a (k - a) T) : k * n ≤ T := by
  obtain ⟨b, rfl⟩ : ∃ b, k = a + b := Nat.exists_eq_add_of_le ha
  rw [Nat.add_sub_cancel_left] at h
  obtain ⟨h2, h3, h4⟩ := h
  obtain ⟨P, hP⟩ : ∃ P, T = a * n + P := Nat.exists_eq_add_of_le h2
  obtain ⟨Q, hQ⟩ : ∃ Q, T = b * m + Q := Nat.exists_eq_add_of_le h3
  have hP' : T - a * n = P := by omega
  have hQ' : T - b * m = Q := by omega
  rw [hP', hQ'] at h4
  have e1 : a * (2 * (P / 2)) ≤ a * P := Nat.mul_le_mul_left a (by omega)
  have e2 : b * (2 * (Q / 2)) ≤ b * Q := Nat.mul_le_mul_left b (by omega)
  -- (k + 2) T >= a (a + 2) n + b (b + 2) m
  have key : a * (a + 2) * n + b * (b + 2) * m ≤ (a + b + 2) * T := by
    have e3 : a * P + a * (a * n) = a * T := by rw [hP]; ring
    have e4 : b * Q + b * (b * m) = b * T := by rw [hQ]; ring
    nlinarith
  have e5 : b * (b + 2) * ((2 * (a + b) + 1) * n) ≤ b * (b + 2) * (3 * m) :=
    Nat.mul_le_mul_left _ hlong
  have e6 : 3 * ((a + b) * (a + b + 2)) * n ≤
      3 * (a * (a + 2) * n) + b * (b + 2) * ((2 * (a + b) + 1) * n) := by
    rcases Nat.eq_zero_or_pos b with rfl | hb
    · simp only [add_zero, zero_mul]
      exact le_of_eq (by ring)
    · obtain ⟨c, rfl⟩ : ∃ c, b = c + 1 := ⟨b - 1, by omega⟩
      have : 3 * (a * (a + 2) * n) + (c + 1) * (c + 1 + 2) * ((2 * (a + (c + 1)) + 1) * n) =
          3 * ((a + (c + 1)) * (a + (c + 1) + 2)) * n + 2 * (c + 1) * c * (a + c + 3) * n := by
        ring
      omega
  have e7 : 3 * (a + b + 2) * ((a + b) * n) ≤ 3 * (a + b + 2) * T := by nlinarith
  exact Nat.le_of_mul_le_mul_left e7 (by positivity)

/-- The first `k` columns of the board. -/
def fullColumns (n m k : ℕ) : Finset (Fin n × Fin m) :=
  Finset.univ.filter fun p => p.2.val < k

theorem rowSum_fullColumns {n m k : ℕ} (hk : k ≤ m) (i : Fin n) :
    rowSum (fullColumns n m k) i = k := by
  have h : (fullColumns n m k).filter (fun p => p.1 = i) =
      (Finset.univ.filter fun j : Fin m => j.val < k).map
        ⟨fun j => (i, j), fun _ _ h => (Prod.mk.inj h).2⟩ := by
    ext ⟨i', j'⟩
    rw [Finset.mem_map]
    simp only [fullColumns, Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · rintro ⟨hj, rfl⟩
      exact ⟨j', hj, rfl⟩
    · rintro ⟨j, hj, h⟩
      obtain ⟨rfl, rfl⟩ := Prod.mk.inj h
      exact ⟨hj, rfl⟩
  rw [rowSum, h, Finset.card_map, Fin.card_filter_val_lt, min_eq_right hk]

theorem colSum_fullColumns (n m k : ℕ) (j : Fin m) :
    colSum (fullColumns n m k) j = if j.val < k then n else 0 := by
  split_ifs with hj
  · have h : (fullColumns n m k).filter (fun p => p.2 = j) =
        (Finset.univ : Finset (Fin n)).map ⟨fun i => (i, j), fun _ _ h => (Prod.mk.inj h).1⟩ := by
      ext ⟨i', j'⟩
      rw [Finset.mem_map]
      simp only [fullColumns, Finset.mem_filter, Finset.mem_univ, true_and]
      constructor
      · rintro ⟨_, rfl⟩
        exact ⟨i', rfl⟩
      · rintro ⟨i, h⟩
        obtain ⟨rfl, rfl⟩ := Prod.mk.inj h
        exact ⟨hj, rfl⟩
    rw [colSum, h, Finset.card_map, Finset.card_univ, Fintype.card_fin]
  · rw [colSum, Finset.card_eq_zero, Finset.filter_eq_empty_iff]
    rintro ⟨i', j'⟩ hp rfl
    exact hj (Finset.mem_filter.mp hp).2

/-- Lemma 2 of PROOF.md: `k` full columns have `kn` cells and are total `k`-dominating. -/
theorem fullColumns_spec {n m k : ℕ} (hn : 2 ≤ n) (hk : k ≤ m) :
    (fullColumns n m k).card = k * n ∧ IsTotalDominating (rook n m) k (fullColumns n m k) := by
  constructor
  · rw [card_eq_sum_rowSum, Finset.sum_congr rfl fun i _ => rowSum_fullColumns hk i]
    simp [mul_comm]
  · rw [dominating_iff]
    intro i j
    rw [rowSum_fullColumns hk, colSum_fullColumns]
    by_cases hj : j.val < k
    · have hmem : (i, j) ∈ fullColumns n m k := by simp [fullColumns, hj]
      simp only [hj, hmem, ↓reduceIte]
      omega
    · have hmem : (i, j) ∉ fullColumns n m k := by simp [fullColumns, hj]
      simp only [hj, hmem, ↓reduceIte]
      omega

/-- Theorem C of PROOF.md. -/
theorem theoremC (n m k : ℕ) (hn : 2 ≤ n) (hk : k ≤ m) (hlong : (2 * k + 1) * n ≤ 3 * m) :
    (∃ S : Finset (Fin n × Fin m), S.card = k * n ∧ IsTotalDominating (rook n m) k S) ∧
      gammaT (rook n m) k = k * n ∧ f n m k = k * n := by
  obtain ⟨hcard, hdom⟩ := fullColumns_spec (n := n) hn hk
  have hf : f n m k = k * n := by
    refine le_antisymm (f_le_of_admissible le_rfl ⟨le_rfl, by simp, by simp⟩) ?_
    refine le_ciInf fun a => ?_
    have hne : {T : ℕ | Admissible n m a (k - a) T}.Nonempty :=
      ⟨a * n + (k - a) * m, Nat.le_add_right _ _, Nat.le_add_left _ _, by omega⟩
    exact admissible_ge hlong (by omega) (Nat.sInf_mem hne)
  refine ⟨⟨_, hcard, hdom⟩, le_antisymm ?_ ?_, hf⟩
  · exact Nat.sInf_le ⟨_, hcard, hdom⟩
  · rw [← hf]
    exact theoremA n m k ⟨_, hdom⟩

end Long

/-! ## The claim -/

/-- The frozen statement: Theorems A and C of PROOF.md. -/
theorem rook_domination_claim : Claim :=
  ⟨theoremA, theoremC⟩

end ConjectureLab.Problems.RookTotalDomination
