module

public import Mathlib
public import ConjectureLab.Challenges.OrientationDistancePaths

/-!
# Colourings of orientation distance graphs

Problem record: `problems/orientation_distance_paths/`. The definitions and `Claim` are frozen in
`ConjectureLab.Challenges.OrientationDistancePaths`.

The proof follows PROOF.md. The final theorem is `orientation_distance_claim : Claim`.

* Theorem B (`theoremB`): let `D` be an orientation that every isomorphism fixes. For an
  orientation `X` count the arcs of `X` that are not arcs of `D` (`diffSet`). Isomorphic
  orientations have the same count (`ncard_diffSet_iso`) and the reversal of one arc changes it by
  one (`ncard_diffSet_reversal`), so its parity is a proper colouring with two colours.

* Theorem A for `k ≥ 3` (`theoremA`). An orientation of the path is given by its digits
  (`dig`, `mkOri`, `eq_mkOri`): digit `i` says that edge `i` points from vertex `i` to vertex
  `i + 1`. A bijection of the vertices that keeps adjacency is the identity or the turn
  (`path_auto`), so isomorphic orientations have the same digits, or the digits of the one are
  those of the other read from the other end and exchanged (`digits_of_iso`, `iso_of_turn`). A
  reversal changes one digit (`digits_of_reversal`, `reversal_or_of_flip`).

  Four colours (`colorable_four`): with `2j + 1` edges, the colour of a string is the parity of
  the number of pairs `i < j` in which the edges `i` and `2j - i` have the same digit (`cnt`),
  together with `firstOdd`: in the first such pair the digit differs from the middle digit. Both
  are unchanged by the turn (`colour_turn`); changing a digit other than the middle one changes
  the first (`cnt_flip`); changing the middle digit changes the second if some pair has equal
  digits (`firstOdd_flip`), and otherwise gives the turned string, so the same vertex
  (`turn_of_no_pair`).

  Three colours are not enough (`not_colorable_three`): the nine vertices `pt j a b` of
  PROOF.md, section 3, are different (`pt_inj`) and joined along the grid (`adj_first`,
  `adj_second`) and to their opposites (`adj_opposite`). That these nine points with sixteen
  edges have no proper colouring with three colours is `nine_check`, proved by `decide`.
-/

@[expose] public section

namespace ConjectureLab.Problems.OrientationDistancePaths

open ConjectureLab.Challenges.OrientationDistancePaths SimpleGraph

/-! ## Theorem B -/

section TheoremB

variable {V : Type} {G : SimpleGraph V}

/-- The arcs of `X` that are not arcs of `D`: one for each edge on which `X` and `D` differ. -/
def diffSet (D X : Orientation G) : Set (V × V) :=
  {p | X.1 p.1 p.2 ∧ ¬D.1 p.1 p.2}

/-- A bijection that carries one orientation of `G` onto another is an automorphism of `G`. -/
theorem adj_iff_of_iso {X X' : Orientation G} {σ : Equiv.Perm V}
    (h : ∀ u v, X.1 u v ↔ X'.1 (σ u) (σ v)) (u v : V) : G.Adj u v ↔ G.Adj (σ u) (σ v) := by
  rw [← (X.2 u v).1, ← (X'.2 (σ u) (σ v)).1, h u v, h v u]

/-- If `D` is isomorphic to no other orientation, every automorphism of `G` keeps its arcs. -/
theorem fixed_arcs {D : Orientation G} (hD : ∀ D' : Orientation G, Iso D D' → D' = D)
    {σ : Equiv.Perm V} (hσ : ∀ u v, G.Adj u v ↔ G.Adj (σ u) (σ v)) (a b : V) :
    D.1 (σ a) (σ b) ↔ D.1 a b := by
  let D' : Orientation G := ⟨fun a b => D.1 (σ a) (σ b), fun u v => by
    refine ⟨?_, (D.2 (σ u) (σ v)).2⟩
    rw [(D.2 (σ u) (σ v)).1, ← hσ u v]⟩
  have hiso : Iso D D' := ⟨σ⁻¹, fun u v => by simp [D']⟩
  have h2 : D'.1 a b ↔ D.1 a b := by rw [hD D' hiso]
  exact h2

theorem ncard_diffSet_iso {D : Orientation G} (hD : ∀ D' : Orientation G, Iso D D' → D' = D)
    {X X' : Orientation G} (h : Iso X X') : (diffSet D X').ncard = (diffSet D X).ncard := by
  obtain ⟨σ, hσ⟩ := h
  have hfix := fixed_arcs hD (adj_iff_of_iso hσ)
  have hset : diffSet D X' = Prod.map σ σ '' diffSet D X := by
    ext ⟨a, b⟩
    simp only [diffSet, Set.mem_ofPred_eq, Set.mem_image, Prod.exists, Prod.map_apply,
      Prod.mk.injEq]
    constructor
    · intro ⟨h1, h2⟩
      refine ⟨σ.symm a, σ.symm b, ⟨?_, ?_⟩, by simp, by simp⟩
      · rw [hσ]
        simpa using h1
      · rw [← hfix]
        simpa using h2
    · rintro ⟨a', b', ⟨h1, h2⟩, rfl, rfl⟩
      exact ⟨(hσ a' b').1 h1, fun h => h2 ((hfix a' b').1 h)⟩
  rw [hset, Set.ncard_image_of_injective _ (σ.injective.prodMap σ.injective)]

theorem ncard_diffSet_reversal [Finite V] (D : Orientation G) {X X' : Orientation G}
    (h : Reversal X X') : Even (diffSet D X').ncard ↔ ¬Even (diffSet D X).ncard := by
  obtain ⟨u, v, huv, h⟩ := h
  have hXvu : ¬X.1 v u := fun h' => (X.2 u v).2 ⟨huv, h'⟩
  by_cases hD : D.1 u v
  · have hDvu : ¬D.1 v u := fun h' => (D.2 u v).2 ⟨hD, h'⟩
    have hset : diffSet D X' = insert (v, u) (diffSet D X) := by
      ext ⟨a, b⟩
      simp only [diffSet, Set.mem_ofPred_eq, Set.mem_insert_iff, Prod.mk.injEq, h a b]
      constructor
      · rintro ⟨⟨h1, -⟩ | ⟨rfl, rfl⟩, h3⟩
        · exact Or.inr ⟨h1, h3⟩
        · exact Or.inl ⟨rfl, rfl⟩
      · rintro (⟨rfl, rfl⟩ | ⟨h1, h3⟩)
        · exact ⟨Or.inr ⟨rfl, rfl⟩, hDvu⟩
        · exact ⟨Or.inl ⟨h1, fun ⟨ha, hb⟩ => h3 (ha ▸ hb ▸ hD)⟩, h3⟩
    have hnot : (v, u) ∉ diffSet D X := fun h' => hXvu h'.1
    rw [hset, Set.ncard_insert_of_notMem hnot, Nat.even_add_one]
  · have hDvu : D.1 v u := by
      have h1 := (D.2 u v).1.2 ((X.2 u v).1.1 (Or.inl huv))
      tauto
    have hset : diffSet D X' = diffSet D X \ {(u, v)} := by
      ext ⟨a, b⟩
      simp only [diffSet, Set.mem_ofPred_eq, Set.mem_sdiff, Set.mem_singleton_iff, Prod.mk.injEq,
        h a b]
      constructor
      · rintro ⟨⟨h1, h2⟩ | ⟨rfl, rfl⟩, h3⟩
        · exact ⟨⟨h1, h3⟩, h2⟩
        · exact absurd hDvu h3
      · rintro ⟨⟨h1, h3⟩, h2⟩
        exact ⟨Or.inl ⟨h1, h2⟩, h3⟩
    have hmem : (u, v) ∈ diffSet D X := ⟨huv, hD⟩
    rw [hset, ← Set.ncard_sdiff_singleton_add_one hmem, Nat.even_add_one, not_not]

/-- Theorem B of PROOF.md. -/
theorem theoremB [Finite V] (G : SimpleGraph V)
    (h : ∃ D : Orientation G, ∀ D' : Orientation G, Iso D D' → D' = D) :
    (Do G).IsBipartite := by
  classical
  obtain ⟨D, hD⟩ := h
  have key : ∀ X X' : Orientation G, Reversal X X' →
      decide (Even (diffSet D X).ncard) ≠ decide (Even (diffSet D X').ncard) := by
    intro X X' hr heq
    have h1 := ncard_diffSet_reversal D hr
    have h2 : Even (diffSet D X).ncard ↔ Even (diffSet D X').ncard := by simpa using heq
    tauto
  let col : Quotient (isoSetoid G) → Bool :=
    Quotient.lift (fun X : Orientation G => decide (Even (diffSet D X).ncard))
      (fun X X' hXX' => by
        have h1 : (diffSet D X').ncard = (diffSet D X).ncard := ncard_diffSet_iso hD hXX'
        simp only [h1])
  have hc : (Do G).Colorable (Fintype.card Bool) :=
    (Coloring.mk col (fun {a b} hab => by
      obtain ⟨-, X, X', rfl, rfl, hr⟩ := hab
      rcases hr with hr | hr
      · exact key X X' hr
      · exact (key X' X hr).symm)).colorable
  rwa [Fintype.card_bool] at hc

end TheoremB

/-! ## Orientations of a path and their digits -/

section Path

variable {n : ℕ}

/-- The digit of the edge between `i` and `i + 1`: it says that the arc goes from `i` to
`i + 1`. (PROOF.md, section 1: "1 for an edge that points away from the start".) -/
def dig (D : Orientation (pathGraph n)) (i : ℕ) : Prop :=
  ∃ u v : Fin n, u.val = i ∧ v.val = i + 1 ∧ D.1 u v

theorem arc_iff (D : Orientation (pathGraph n)) (u v : Fin n) :
    D.1 u v ↔ (u.val + 1 = v.val ∧ dig D u.val) ∨ (v.val + 1 = u.val ∧ ¬dig D v.val) := by
  constructor
  · intro h
    have hadj : (pathGraph n).Adj u v := (D.2 u v).1.1 (Or.inl h)
    rcases pathGraph_adj.1 hadj with h1 | h1
    · exact Or.inl ⟨h1, u, v, rfl, h1.symm, h⟩
    · refine Or.inr ⟨h1, ?_⟩
      rintro ⟨u', v', hu', hv', h'⟩
      have e1 : u' = v := Fin.ext hu'
      have e2 : v' = u := Fin.ext (by omega)
      rw [e1, e2] at h'
      exact (D.2 u v).2 ⟨h, h'⟩
  · rintro (⟨h1, u', v', hu', hv', h'⟩ | ⟨h1, h2⟩)
    · have e1 : u' = u := Fin.ext hu'
      have e2 : v' = v := Fin.ext (by omega)
      rw [e1, e2] at h'
      exact h'
    · have hadj : (pathGraph n).Adj u v := pathGraph_adj.2 (Or.inr h1)
      rcases (D.2 u v).1.2 hadj with h | h
      · exact h
      · exact absurd ⟨v, u, rfl, h1.symm, h⟩ h2

/-- The orientation of the path with the digits `x`. -/
def mkOri (n : ℕ) (x : ℕ → Prop) : Orientation (pathGraph n) :=
  ⟨fun u v => (u.val + 1 = v.val ∧ x u.val) ∨ (v.val + 1 = u.val ∧ ¬x v.val), fun u v => by
    have h1 : ¬(u.val + 1 = v.val ∧ v.val + 1 = u.val) := by omega
    rw [pathGraph_adj]
    tauto⟩

/-- Every orientation of the path is given by its digits. -/
theorem eq_mkOri (D : Orientation (pathGraph n)) : D = mkOri n (dig D) :=
  Subtype.ext (funext fun u => funext fun v => propext (arc_iff D u v))

theorem mkOri_succ (x : ℕ → Prop) {a b : Fin n} (h : a.val + 1 = b.val) :
    (mkOri n x).1 a b ↔ x a.val := by
  change (a.val + 1 = b.val ∧ x a.val) ∨ (b.val + 1 = a.val ∧ ¬x b.val) ↔ x a.val
  have h1 : ¬(b.val + 1 = a.val) := by omega
  tauto

theorem mkOri_pred (x : ℕ → Prop) {a b : Fin n} (h : a.val + 1 = b.val) :
    (mkOri n x).1 b a ↔ ¬x a.val := by
  change (b.val + 1 = a.val ∧ x b.val) ∨ (a.val + 1 = b.val ∧ ¬x a.val) ↔ ¬x a.val
  have h1 : ¬(b.val + 1 = a.val) := by omega
  tauto

theorem dig_lt {D : Orientation (pathGraph n)} {i : ℕ} (h : dig D i) : i + 1 < n := by
  obtain ⟨u, v, -, hv, -⟩ := h
  have := v.isLt
  omega

/-! ### The automorphisms of the path -/

/-- A map of the path into the natural numbers that is injective, keeps neighbours next to each
other and sends `0` to `0` is the identity. -/
theorem path_inj (f : Fin n → ℕ) (hinj : Function.Injective f)
    (hadj : ∀ u v : Fin n, u.val + 1 = v.val → f u + 1 = f v ∨ f v + 1 = f u)
    (h0 : ∀ u : Fin n, u.val = 0 → f u = 0) : ∀ u : Fin n, f u = u.val := by
  suffices h : ∀ m : ℕ, ∀ u : Fin n, u.val ≤ m → f u = u.val from fun u => h u.val u le_rfl
  intro m
  induction m with
  | zero => exact fun u hu => by rw [h0 u (by omega)]; omega
  | succ m ih =>
    intro u hu
    by_cases hlt : u.val ≤ m
    · exact ih u hlt
    · have hum : u.val = m + 1 := by omega
      have hw := ih ⟨m, by have := u.isLt; omega⟩ le_rfl
      rcases hadj ⟨m, by have := u.isLt; omega⟩ u (by simp [hum]) with h1 | h1
      · simp only at hw
        omega
      · simp only at hw
        have hm : 1 ≤ m := by omega
        have hw' := ih ⟨m - 1, by have := u.isLt; omega⟩ (by simp)
        simp only at hw'
        have heq : f ⟨m - 1, by have := u.isLt; omega⟩ = f u := by omega
        have := congrArg Fin.val (hinj heq)
        simp only at this
        omega

/-- A bijection of the vertices of the path that keeps adjacency is the identity or the turn
`i ↦ n - 1 - i` (PROOF.md, section 1: "This is the only automorphism besides the identity"). -/
theorem path_auto (σ : Equiv.Perm (Fin n))
    (h : ∀ u v : Fin n, (pathGraph n).Adj u v ↔ (pathGraph n).Adj (σ u) (σ v)) :
    (∀ u, σ u = u) ∨ (∀ u, (σ u).val + u.val + 1 = n) := by
  rcases Nat.eq_zero_or_pos n with hn | hn
  · subst hn
    exact Or.inl fun u => u.elim0
  simp only [pathGraph_adj] at h
  have hstep : ∀ u v : Fin n, u.val + 1 = v.val →
      (σ u).val + 1 = (σ v).val ∨ (σ v).val + 1 = (σ u).val := fun u v huv => (h u v).1 (Or.inl huv)
  obtain ⟨z, hz0⟩ : ∃ z : Fin n, z.val = 0 := ⟨⟨0, hn⟩, rfl⟩
  have hz : (σ z).val = 0 ∨ (σ z).val + 1 = n := by
    by_contra hcon
    have hlt := (σ z).isLt
    obtain ⟨a, ha⟩ : ∃ a : Fin n, a.val = (σ z).val - 1 := ⟨⟨_, by omega⟩, rfl⟩
    obtain ⟨b, hb⟩ : ∃ b : Fin n, b.val = (σ z).val + 1 := ⟨⟨_, by omega⟩, rfl⟩
    have h1 := (h z (σ.symm a)).2 (by rw [Equiv.apply_symm_apply]; omega)
    have h2 := (h z (σ.symm b)).2 (by rw [Equiv.apply_symm_apply]; omega)
    have heq : σ.symm a = σ.symm b := Fin.ext (by omega)
    have := congrArg Fin.val (σ.symm.injective heq)
    omega
  have hzu : ∀ u : Fin n, u.val = 0 → u = z := fun u hu => Fin.ext (by omega)
  rcases hz with hz | hz
  · left
    intro u
    have h0 : ∀ u : Fin n, u.val = 0 → (σ u).val = 0 := fun u hu => by rw [hzu u hu, hz]
    exact Fin.ext (path_inj (fun u => (σ u).val) (Fin.val_injective.comp σ.injective) hstep h0 u)
  · right
    intro u
    have h0 : ∀ u : Fin n, u.val = 0 → n - 1 - (σ u).val = 0 := fun u hu => by
      rw [hzu u hu]
      omega
    have hinj : Function.Injective fun u : Fin n => n - 1 - (σ u).val := fun a b hab => by
      have ha := (σ a).isLt
      have hb := (σ b).isLt
      exact σ.injective (Fin.ext (by simp only at hab; omega))
    have hstep' : ∀ u v : Fin n, u.val + 1 = v.val →
        n - 1 - (σ u).val + 1 = n - 1 - (σ v).val ∨ n - 1 - (σ v).val + 1 = n - 1 - (σ u).val :=
      fun u v huv => by
        have ha := (σ u).isLt
        have hb := (σ v).isLt
        have := hstep u v huv
        omega
    have := path_inj (fun u => n - 1 - (σ u).val) hinj hstep' h0 u
    have hu := (σ u).isLt
    omega

end Path

/-! ## Isomorphisms and reversals in terms of digits -/

section PathMoves

variable {n : ℕ}

/-- Isomorphic orientations of the path have the same digits, or the digits of the one are those
of the other read from the other end and exchanged (PROOF.md, section 1). -/
theorem digits_of_iso {x y : ℕ → Prop} (h : Iso (mkOri n x) (mkOri n y)) :
    (∀ i, i + 1 < n → (y i ↔ x i)) ∨ (∀ i, i + 1 < n → (y (n - 2 - i) ↔ ¬x i)) := by
  obtain ⟨σ, hσ⟩ := h
  rcases path_auto σ (adj_iff_of_iso hσ) with hid | hrev
  · left
    intro i hi
    obtain ⟨a, ha⟩ : ∃ a : Fin n, a.val = i := ⟨⟨i, by omega⟩, rfl⟩
    obtain ⟨b, hb⟩ : ∃ b : Fin n, b.val = i + 1 := ⟨⟨i + 1, hi⟩, rfl⟩
    have h1 := hσ a b
    rw [hid a, hid b, mkOri_succ x (a := a) (b := b) (by omega),
      mkOri_succ y (a := a) (b := b) (by omega), ha] at h1
    exact h1.symm
  · right
    intro i hi
    obtain ⟨a, ha⟩ : ∃ a : Fin n, a.val = i := ⟨⟨i, by omega⟩, rfl⟩
    obtain ⟨b, hb⟩ : ∃ b : Fin n, b.val = i + 1 := ⟨⟨i + 1, hi⟩, rfl⟩
    have h1 := hσ a b
    have e1 := hrev a
    have e2 := hrev b
    rw [mkOri_succ x (a := a) (b := b) (by omega),
      mkOri_pred y (a := σ b) (b := σ a) (by omega)] at h1
    have e3 : (σ b).val = n - 2 - i := by omega
    rw [e3, ha] at h1
    tauto

/-- The converse for the turn. -/
theorem iso_of_turn {x y : ℕ → Prop} (h : ∀ i, i + 1 < n → (y (n - 2 - i) ↔ ¬x i)) :
    Iso (mkOri n x) (mkOri n y) := by
  refine ⟨Fin.revPerm, fun u v => ?_⟩
  change (u.val + 1 = v.val ∧ x u.val) ∨ (v.val + 1 = u.val ∧ ¬x v.val) ↔
    ((Fin.rev u).val + 1 = (Fin.rev v).val ∧ y (Fin.rev u).val) ∨
      ((Fin.rev v).val + 1 = (Fin.rev u).val ∧ ¬y (Fin.rev v).val)
  have hu := u.isLt
  have hv := v.isLt
  rw [Fin.val_rev, Fin.val_rev]
  by_cases h1 : u.val + 1 = v.val
  · have h2 : ¬(v.val + 1 = u.val) := by omega
    have h3 : n - (v.val + 1) + 1 = n - (u.val + 1) := by omega
    have h4 : ¬(n - (u.val + 1) + 1 = n - (v.val + 1)) := by omega
    have e : n - (v.val + 1) = n - 2 - u.val := by omega
    have h5 := h u.val (by omega)
    rw [← e] at h5
    tauto
  · by_cases h2 : v.val + 1 = u.val
    · have h3 : n - (u.val + 1) + 1 = n - (v.val + 1) := by omega
      have h4 : ¬(n - (v.val + 1) + 1 = n - (u.val + 1)) := by omega
      have e : n - (u.val + 1) = n - 2 - v.val := by omega
      have h5 := h v.val (by omega)
      rw [← e] at h5
      tauto
    · have h3 : ¬(n - (u.val + 1) + 1 = n - (v.val + 1)) := by omega
      have h4 : ¬(n - (v.val + 1) + 1 = n - (u.val + 1)) := by omega
      tauto

/-- A reversal changes exactly one digit. -/
theorem digits_of_reversal {x y : ℕ → Prop} (h : Reversal (mkOri n x) (mkOri n y)) :
    ∃ i0, i0 + 1 < n ∧ (y i0 ↔ ¬x i0) ∧ ∀ i, i + 1 < n → i ≠ i0 → (y i ↔ x i) := by
  obtain ⟨u, v, huv, h⟩ := h
  have hu := u.isLt
  have hv := v.isLt
  have hedge : ∀ a b : Fin n, a.val + 1 = b.val →
      (y a.val ↔ (x a.val ∧ ¬(a = u ∧ b = v)) ∨ (a = v ∧ b = u)) := fun a b hab => by
    have h1 := h a b
    rwa [mkOri_succ y hab, mkOri_succ x hab] at h1
  rcases huv with ⟨h1, hx⟩ | ⟨h1, hx⟩
  · refine ⟨u.val, by omega, ?_, ?_⟩
    · have h2 := hedge u v h1
      have hne : ¬(u = v ∧ v = u) := by
        rintro ⟨e, -⟩
        rw [e] at h1
        omega
      have hrfl : u = u ∧ v = v := ⟨rfl, rfl⟩
      tauto
    · intro i hi hne
      obtain ⟨a, ha⟩ : ∃ a : Fin n, a.val = i := ⟨⟨i, by omega⟩, rfl⟩
      obtain ⟨b, hb⟩ : ∃ b : Fin n, b.val = i + 1 := ⟨⟨i + 1, hi⟩, rfl⟩
      have h2 := hedge a b (by omega)
      have h3 : ¬(a = u ∧ b = v) := by
        rintro ⟨e, -⟩
        rw [e] at ha
        omega
      have h4 : ¬(a = v ∧ b = u) := by
        rintro ⟨e1, e2⟩
        rw [e1] at ha
        rw [e2] at hb
        omega
      rw [ha] at h2
      tauto
  · refine ⟨v.val, by omega, ?_, ?_⟩
    · have h2 := (hedge v u h1).2 (Or.inr ⟨rfl, rfl⟩)
      tauto
    · intro i hi hne
      obtain ⟨a, ha⟩ : ∃ a : Fin n, a.val = i := ⟨⟨i, by omega⟩, rfl⟩
      obtain ⟨b, hb⟩ : ∃ b : Fin n, b.val = i + 1 := ⟨⟨i + 1, hi⟩, rfl⟩
      have h2 := hedge a b (by omega)
      have h3 : ¬(a = u ∧ b = v) := by
        rintro ⟨e1, e2⟩
        rw [e1] at ha
        rw [e2] at hb
        omega
      have h4 : ¬(a = v ∧ b = u) := by
        rintro ⟨e, -⟩
        rw [e] at ha
        omega
      rw [ha] at h2
      tauto

/-- Changing one digit from true to false is a reversal. -/
theorem reversal_of_flip {x y : ℕ → Prop} {i0 : ℕ} (hi0 : i0 + 1 < n) (hx : x i0) (hy : ¬y i0)
    (hrest : ∀ i, i + 1 < n → i ≠ i0 → (y i ↔ x i)) : Reversal (mkOri n x) (mkOri n y) := by
  obtain ⟨u, hu⟩ : ∃ u : Fin n, u.val = i0 := ⟨⟨i0, by omega⟩, rfl⟩
  obtain ⟨v, hv⟩ : ∃ v : Fin n, v.val = i0 + 1 := ⟨⟨i0 + 1, hi0⟩, rfl⟩
  refine ⟨u, v, Or.inl ⟨by omega, by rwa [hu]⟩, fun a b => ?_⟩
  have ha := a.isLt
  have hb := b.isLt
  have eau : a = u ↔ a.val = i0 := by rw [Fin.ext_iff, hu]
  have ebv : b = v ↔ b.val = i0 + 1 := by rw [Fin.ext_iff, hv]
  have eav : a = v ↔ a.val = i0 + 1 := by rw [Fin.ext_iff, hv]
  have ebu : b = u ↔ b.val = i0 := by rw [Fin.ext_iff, hu]
  rw [eau, ebv, eav, ebu]
  change (a.val + 1 = b.val ∧ y a.val) ∨ (b.val + 1 = a.val ∧ ¬y b.val) ↔
    (((a.val + 1 = b.val ∧ x a.val) ∨ (b.val + 1 = a.val ∧ ¬x b.val)) ∧
      ¬(a.val = i0 ∧ b.val = i0 + 1)) ∨ (a.val = i0 + 1 ∧ b.val = i0)
  clear eau ebv eav ebu
  by_cases hA : a.val + 1 = b.val
  · have hB : ¬(b.val + 1 = a.val) := by omega
    have hC : ¬(a.val = i0 + 1 ∧ b.val = i0) := by omega
    by_cases hP : a.val = i0
    · have hQ : b.val = i0 + 1 := by omega
      have hya : ¬y a.val := by rwa [hP]
      constructor
      · rintro (⟨-, h1⟩ | ⟨h1, -⟩)
        · exact absurd h1 hya
        · exact absurd h1 hB
      · rintro (⟨-, h1⟩ | h1)
        · exact absurd ⟨hP, hQ⟩ h1
        · exact absurd h1 hC
    · have h1 := hrest a.val (by omega) hP
      have hPQ : ¬(a.val = i0 ∧ b.val = i0 + 1) := fun h => hP h.1
      clear hrest hx hy ha hb hu hv hi0
      tauto
  · by_cases hB : b.val + 1 = a.val
    · by_cases hS : b.val = i0
      · have hR : a.val = i0 + 1 := by omega
        have hyb : ¬y b.val := by rwa [hS]
        constructor
        · exact fun _ => Or.inr ⟨hR, hS⟩
        · exact fun _ => Or.inr ⟨hB, hyb⟩
      · have h1 := hrest b.val (by omega) hS
        have hPQ : ¬(a.val = i0 ∧ b.val = i0 + 1) := by omega
        have hRS : ¬(a.val = i0 + 1 ∧ b.val = i0) := fun h => hS h.2
        clear hrest hx hy ha hb hu hv hi0
        tauto
    · have hC : ¬(a.val = i0 + 1 ∧ b.val = i0) := by omega
      constructor
      · rintro (⟨h1, -⟩ | ⟨h1, -⟩)
        · exact absurd h1 hA
        · exact absurd h1 hB
      · rintro (⟨⟨h1, -⟩ | ⟨h1, -⟩, -⟩ | h1)
        · exact absurd h1 hA
        · exact absurd h1 hB
        · exact absurd h1 hC

theorem reversal_or_of_flip {x y : ℕ → Prop} {i0 : ℕ} (hi0 : i0 + 1 < n) (hflip : y i0 ↔ ¬x i0)
    (hrest : ∀ i, i + 1 < n → i ≠ i0 → (y i ↔ x i)) :
    Reversal (mkOri n x) (mkOri n y) ∨ Reversal (mkOri n y) (mkOri n x) := by
  by_cases hx : x i0
  · exact Or.inl (reversal_of_flip hi0 hx (by tauto) hrest)
  · exact Or.inr (reversal_of_flip hi0 (by tauto) hx fun i hi hne => (hrest i hi hne).symm)

end PathMoves

/-! ## Four colours are enough

The path has `2j + 2` vertices and the edges `0, ..., 2j`; edge `j` is the middle one and the turn
exchanges the edges `i` and `2j - i`. -/

section Colour

/-- The number of the pairs `i < j` in which the edges `i` and `2j - i` have the same digit. In
PROOF.md these are the `i` with `s_i ≠ 0`, so the parity is that of `s_1 + ... + s_j`. -/
noncomputable def cnt (j : ℕ) (x : ℕ → Prop) : ℕ :=
  {i : ℕ | i < j ∧ (x i ↔ x (2 * j - i))}.ncard

/-- In the first pair with equal digits, the digit differs from the middle digit. In PROOF.md this
says that the first `s_i` that is not `0` is positive, for the name with middle digit `0`. -/
def firstOdd (j : ℕ) (x : ℕ → Prop) : Prop :=
  ∃ i, i < j ∧ (x i ↔ x (2 * j - i)) ∧ (∀ i', i' < i → ¬(x i' ↔ x (2 * j - i'))) ∧ ¬(x i ↔ x j)

theorem iff_same {a b c d : Prop} (h1 : c ↔ a) (h2 : d ↔ b) : (c ↔ d) ↔ (a ↔ b) := by tauto

theorem iff_flip_left {a b c d : Prop} (h1 : c ↔ ¬a) (h2 : d ↔ b) : (c ↔ d) ↔ ¬(a ↔ b) := by
  tauto

theorem iff_flip_right {a b c d : Prop} (h1 : c ↔ a) (h2 : d ↔ ¬b) : (c ↔ d) ↔ ¬(a ↔ b) := by
  tauto

theorem cnt_congr {j : ℕ} {x y : ℕ → Prop}
    (h : ∀ i, i < j → ((y i ↔ y (2 * j - i)) ↔ (x i ↔ x (2 * j - i)))) : cnt j y = cnt j x := by
  have hset : {i : ℕ | i < j ∧ (y i ↔ y (2 * j - i))} = {i : ℕ | i < j ∧ (x i ↔ x (2 * j - i))} :=
    Set.ext fun i => ⟨fun ⟨hi, h1⟩ => ⟨hi, (h i hi).1 h1⟩, fun ⟨hi, h1⟩ => ⟨hi, (h i hi).2 h1⟩⟩
  unfold cnt
  rw [hset]

/-- The colour does not change under the turn. -/
theorem colour_turn {j : ℕ} {x y : ℕ → Prop} (h : ∀ i, i ≤ 2 * j → (y (2 * j - i) ↔ ¬x i)) :
    cnt j y = cnt j x ∧ (firstOdd j y ↔ firstOdd j x) := by
  have h' : ∀ i, i ≤ 2 * j → (y i ↔ ¬x (2 * j - i)) := fun i hi => by
    have h1 := h (2 * j - i) (by omega)
    rwa [show 2 * j - (2 * j - i) = i by omega] at h1
  have hpair : ∀ i, i < j → ((y i ↔ y (2 * j - i)) ↔ (x i ↔ x (2 * j - i))) := fun i hi => by
    have h1 := h' i (by omega)
    have h2 := h i (by omega)
    tauto
  have hmid : y j ↔ ¬x j := by
    have h1 := h j (by omega)
    rwa [show 2 * j - j = j by omega] at h1
  refine ⟨cnt_congr hpair, ?_⟩
  constructor
  · rintro ⟨i, hi, h1, h2, h3⟩
    refine ⟨i, hi, (hpair i hi).1 h1, fun i' hi' hc => h2 i' hi' ((hpair i' (by omega)).2 hc), ?_⟩
    have h4 := h' i (by omega)
    have h5 := (hpair i hi).1 h1
    tauto
  · rintro ⟨i, hi, h1, h2, h3⟩
    refine ⟨i, hi, (hpair i hi).2 h1, fun i' hi' hc => h2 i' hi' ((hpair i' (by omega)).1 hc), ?_⟩
    have h4 := h' i (by omega)
    tauto

/-- Changing a digit other than the middle one changes the parity of `cnt`. -/
theorem cnt_flip {j i0 : ℕ} {x y : ℕ → Prop} (hi0 : i0 ≤ 2 * j) (hne : i0 ≠ j)
    (hflip : y i0 ↔ ¬x i0) (hrest : ∀ i, i ≤ 2 * j → i ≠ i0 → (y i ↔ x i)) :
    Even (cnt j y) ↔ ¬Even (cnt j x) := by
  obtain ⟨p, hp, hpp⟩ : ∃ p, p < j ∧ (i0 = p ∨ i0 = 2 * j - p) := by
    rcases Nat.lt_or_ge i0 j with h | h
    · exact ⟨i0, h, Or.inl rfl⟩
    · exact ⟨2 * j - i0, by omega, Or.inr (by omega)⟩
  have hflip_p : (y p ↔ y (2 * j - p)) ↔ ¬(x p ↔ x (2 * j - p)) := by
    rcases hpp with h | h
    · have h1 := hrest (2 * j - p) (by omega) (by omega)
      rw [h] at hflip
      exact iff_flip_left hflip h1
    · have h1 := hrest p (by omega) (by omega)
      rw [h] at hflip
      exact iff_flip_right h1 hflip
  have hsame : ∀ i, i < j → i ≠ p → ((y i ↔ y (2 * j - i)) ↔ (x i ↔ x (2 * j - i))) :=
    fun i hi hip => iff_same (hrest i (by omega) (by omega))
      (hrest (2 * j - i) (by omega) (by omega))
  have hfin : ∀ z : ℕ → Prop, {i : ℕ | i < j ∧ (z i ↔ z (2 * j - i))}.Finite :=
    fun z => (Set.finite_lt_nat j).subset fun i hi => hi.1
  unfold cnt
  by_cases hx : (x p ↔ x (2 * j - p))
  · have hset : {i : ℕ | i < j ∧ (x i ↔ x (2 * j - i))} =
        insert p {i : ℕ | i < j ∧ (y i ↔ y (2 * j - i))} := by
      ext i
      constructor
      · rintro ⟨hi, h1⟩
        by_cases hip : i = p
        · exact Or.inl hip
        · exact Or.inr ⟨hi, (hsame i hi hip).2 h1⟩
      · rintro (h1 | ⟨hi, h1⟩)
        · rw [h1]
          exact ⟨hp, hx⟩
        · by_cases hip : i = p
          · rw [hip]
            exact ⟨hp, hx⟩
          · exact ⟨hi, (hsame i hi hip).1 h1⟩
    have hnot : p ∉ {i : ℕ | i < j ∧ (y i ↔ y (2 * j - i))} := fun h => hflip_p.1 h.2 hx
    rw [hset, Set.ncard_insert_of_notMem hnot (hfin y), Nat.even_add_one, not_not]
  · have hset : {i : ℕ | i < j ∧ (y i ↔ y (2 * j - i))} =
        insert p {i : ℕ | i < j ∧ (x i ↔ x (2 * j - i))} := by
      ext i
      constructor
      · rintro ⟨hi, h1⟩
        by_cases hip : i = p
        · exact Or.inl hip
        · exact Or.inr ⟨hi, (hsame i hi hip).1 h1⟩
      · rintro (h1 | ⟨hi, h1⟩)
        · rw [h1]
          exact ⟨hp, hflip_p.2 hx⟩
        · by_cases hip : i = p
          · rw [hip]
            exact ⟨hp, hflip_p.2 hx⟩
          · exact ⟨hi, (hsame i hi hip).2 h1⟩
    have hnot : p ∉ {i : ℕ | i < j ∧ (x i ↔ x (2 * j - i))} := fun h => hx h.2
    rw [hset, Set.ncard_insert_of_notMem hnot (hfin x), Nat.even_add_one]

theorem firstOdd_iff {j i1 : ℕ} {x : ℕ → Prop} (h1 : i1 < j) (hp : x i1 ↔ x (2 * j - i1))
    (hmin : ∀ i', i' < i1 → ¬(x i' ↔ x (2 * j - i'))) : firstOdd j x ↔ ¬(x i1 ↔ x j) := by
  constructor
  · rintro ⟨i, hi, h2, h3, h4⟩
    have hii : i = i1 := by
      rcases Nat.lt_trichotomy i i1 with h | h | h
      · exact absurd h2 (hmin i h)
      · exact h
      · exact absurd hp (h3 i1 h)
    rwa [hii] at h4
  · exact fun h => ⟨i1, h1, hp, hmin, h⟩

/-- Changing the middle digit changes `firstOdd`, if some pair has equal digits. -/
theorem firstOdd_flip {j : ℕ} {x y : ℕ → Prop} (hflip : y j ↔ ¬x j)
    (hrest : ∀ i, i ≤ 2 * j → i ≠ j → (y i ↔ x i))
    (hex : ∃ i, i < j ∧ (x i ↔ x (2 * j - i))) : firstOdd j y ↔ ¬firstOdd j x := by
  classical
  have hmin := fun i' (hi' : i' < Nat.find hex) => Nat.find_min hex hi'
  obtain ⟨h1, hp⟩ := Nat.find_spec hex
  have hsame : ∀ i, i < j → ((y i ↔ y (2 * j - i)) ↔ (x i ↔ x (2 * j - i))) := fun i hi =>
    iff_same (hrest i (by omega) (by omega)) (hrest (2 * j - i) (by omega) (by omega))
  rw [firstOdd_iff (x := x) h1 hp (fun i' hi' hc => hmin i' hi' ⟨by omega, hc⟩),
    firstOdd_iff (x := y) h1 ((hsame _ h1).2 hp)
      (fun i' hi' hc => hmin i' hi' ⟨by omega, (hsame i' (by omega)).1 hc⟩)]
  have a1 := hrest (Nat.find hex) (by omega) (by omega)
  tauto

/-- If no pair has equal digits, changing the middle digit gives the turned orientation. -/
theorem turn_of_no_pair {j : ℕ} {x y : ℕ → Prop} (hflip : y j ↔ ¬x j)
    (hrest : ∀ i, i ≤ 2 * j → i ≠ j → (y i ↔ x i))
    (hno : ¬∃ i, i < j ∧ (x i ↔ x (2 * j - i))) :
    ∀ i, i ≤ 2 * j → (y (2 * j - i) ↔ ¬x i) := by
  intro i hi
  rcases Nat.lt_trichotomy i j with h | h | h
  · have a1 := hrest (2 * j - i) (by omega) (by omega)
    have a2 : ¬(x i ↔ x (2 * j - i)) := fun hc => hno ⟨i, h, hc⟩
    tauto
  · rw [h, show 2 * j - j = j by omega]
    exact hflip
  · have a1 := hrest (2 * j - i) (by omega) (by omega)
    have a2 : ¬(x (2 * j - i) ↔ x (2 * j - (2 * j - i))) :=
      fun hc => hno ⟨2 * j - i, by omega, hc⟩
    rw [show 2 * j - (2 * j - i) = i by omega] at a2
    tauto

variable {n j : ℕ}

open Classical in
/-- The colour of an orientation of the path with `2j + 2` vertices (PROOF.md, section 2). -/
noncomputable def col (j : ℕ) {n : ℕ} (D : Orientation (pathGraph n)) : Bool × Bool :=
  (decide (Even (cnt j (dig D))), decide (firstOdd j (dig D)))

theorem col_iso (hn : n = 2 * j + 2) {D D' : Orientation (pathGraph n)} (h : Iso D D') :
    col j D = col j D' := by
  have h' : Iso (mkOri n (dig D)) (mkOri n (dig D')) := by rwa [← eq_mkOri, ← eq_mkOri]
  rcases digits_of_iso h' with h1 | h1
  · have hdig : dig D' = dig D := funext fun i => propext (by
      by_cases hi : i + 1 < n
      · exact h1 i hi
      · exact ⟨fun h => absurd (dig_lt h) hi, fun h => absurd (dig_lt h) hi⟩)
    unfold col
    rw [hdig]
  · have h2 : ∀ i, i ≤ 2 * j → (dig D' (2 * j - i) ↔ ¬dig D i) := fun i hi => by
      have h3 := h1 i (by omega)
      rwa [show n - 2 - i = 2 * j - i by omega] at h3
    obtain ⟨e1, e2⟩ := colour_turn h2
    unfold col
    rw [e1, decide_eq_decide.2 e2]

theorem col_reversal (hn : n = 2 * j + 2) {D D' : Orientation (pathGraph n)}
    (h : Reversal D D') (hiso : ¬Iso D D') : col j D ≠ col j D' := by
  have h' : Reversal (mkOri n (dig D)) (mkOri n (dig D')) := by rwa [← eq_mkOri, ← eq_mkOri]
  obtain ⟨i0, hi0, hflip, hrest⟩ := digits_of_reversal h'
  have hrest' : ∀ i, i ≤ 2 * j → i ≠ i0 → (dig D' i ↔ dig D i) :=
    fun i hi hne => hrest i (by omega) hne
  intro heq
  unfold col at heq
  rw [Prod.mk.injEq, decide_eq_decide, decide_eq_decide] at heq
  obtain ⟨heq1, heq2⟩ := heq
  by_cases hmid : i0 = j
  · rw [hmid] at hflip hrest'
    by_cases hex : ∃ i, i < j ∧ (dig D i ↔ dig D (2 * j - i))
    · have h1 := firstOdd_flip hflip hrest' hex
      tauto
    · apply hiso
      rw [eq_mkOri D, eq_mkOri D']
      exact iso_of_turn fun i hi => by
        have h1 := turn_of_no_pair hflip hrest' hex i (by omega)
        rwa [show n - 2 - i = 2 * j - i by omega]
  · have h1 := cnt_flip (by omega) hmid hflip hrest'
    tauto

/-- PROOF.md, section 2. -/
theorem colorable_four (hn : n = 2 * j + 2) : (Do (pathGraph n)).Colorable 4 := by
  let c : Quotient (isoSetoid (pathGraph n)) → Bool × Bool :=
    Quotient.lift (col j) (fun D D' h => col_iso hn h)
  have hc : (Do (pathGraph n)).Colorable (Fintype.card (Bool × Bool)) :=
    (Coloring.mk c (fun {a b} hab => by
      obtain ⟨hne, D, D', rfl, rfl, hr⟩ := hab
      have hiso : ¬Iso D D' := fun h => hne (Quotient.sound h)
      rcases hr with hr | hr
      · exact col_reversal hn hr hiso
      · exact (col_reversal hn hr fun h => hiso ((iso_equivalence _).symm h)).symm)).colorable
  have h4 : Fintype.card (Bool × Bool) = 4 := by simp
  rwa [h4] at hc

end Colour

/-! ## Three colours are not enough -/

section LowerBound

variable {j : ℕ}

/-- The digits of the nine orientations of PROOF.md, section 3, for `a, b` in `0, 1, 2` (the
`s_1 + 1` and `s_2 + 1` there). The edges `0` and `2j` have the digits `00`, `01`, `11` for
`a = 0, 1, 2`; the edges `1` and `2j - 1` the same for `b`; every other pair has the digits `01`,
and the middle digit is `0`. -/
def nine (j a b : ℕ) (i : ℕ) : Prop :=
  (i = 0 ∧ a = 2) ∨ (i = 2 * j ∧ 1 ≤ a) ∨ (i = 1 ∧ b = 2) ∨ (i + 1 = 2 * j ∧ 1 ≤ b) ∨
    (j < i ∧ i + 1 < 2 * j)

/-- The vertex of the orientation distance graph with these digits. -/
def pt (j a b : ℕ) : Quotient (isoSetoid (pathGraph (2 * j + 2))) :=
  Quotient.mk _ (mkOri (2 * j + 2) (nine j a b))

theorem nine_zero (hj : 2 ≤ j) (a b : ℕ) : nine j a b 0 ↔ a = 2 := by
  unfold nine
  omega

theorem nine_one (hj : 2 ≤ j) (a b : ℕ) : nine j a b 1 ↔ b = 2 := by
  unfold nine
  omega

theorem nine_last (hj : 2 ≤ j) (a b : ℕ) : nine j a b (2 * j) ↔ 1 ≤ a := by
  unfold nine
  omega

theorem nine_prev (hj : 2 ≤ j) (a b : ℕ) : nine j a b (2 * j - 1) ↔ 1 ≤ b := by
  unfold nine
  omega

theorem nine_mid (hj : 2 ≤ j) (a b : ℕ) : ¬nine j a b j := by
  unfold nine
  omega

/-- The nine vertices are different. -/
theorem pt_inj (hj : 2 ≤ j) {a b a' b' : ℕ} (ha : a ≤ 2) (hb : b ≤ 2) (ha' : a' ≤ 2)
    (hb' : b' ≤ 2) (h : pt j a b = pt j a' b') : a = a' ∧ b = b' := by
  have hiso : Iso (mkOri (2 * j + 2) (nine j a b)) (mkOri (2 * j + 2) (nine j a' b')) :=
    Quotient.exact h
  rcases digits_of_iso hiso with h1 | h1
  · have e0 := h1 0 (by omega)
    have e1 := h1 1 (by omega)
    have e2 := h1 (2 * j) (by omega)
    have e3 := h1 (2 * j - 1) (by omega)
    rw [nine_zero hj, nine_zero hj] at e0
    rw [nine_one hj, nine_one hj] at e1
    rw [nine_last hj, nine_last hj] at e2
    rw [nine_prev hj, nine_prev hj] at e3
    omega
  · have e := h1 j (by omega)
    rw [show 2 * j + 2 - 2 - j = j by omega] at e
    exact absurd (e.2 (nine_mid hj a b)) (nine_mid hj a' b')

theorem adj_of_flip {n : ℕ} {x y : ℕ → Prop} {i0 : ℕ} (hi0 : i0 + 1 < n) (hflip : y i0 ↔ ¬x i0)
    (hrest : ∀ i, i + 1 < n → i ≠ i0 → (y i ↔ x i))
    (hne : Quotient.mk (isoSetoid (pathGraph n)) (mkOri n x) ≠ Quotient.mk _ (mkOri n y)) :
    (Do (pathGraph n)).Adj (Quotient.mk _ (mkOri n x)) (Quotient.mk _ (mkOri n y)) :=
  ⟨hne, mkOri n x, mkOri n y, rfl, rfl, reversal_or_of_flip hi0 hflip hrest⟩

/-- Neighbours in the first coordinate. -/
theorem adj_first (hj : 2 ≤ j) {a b : ℕ} (ha : a + 1 ≤ 2) (hb : b ≤ 2) :
    (Do (pathGraph (2 * j + 2))).Adj (pt j a b) (pt j (a + 1) b) := by
  have hne : pt j a b ≠ pt j (a + 1) b := fun h => by
    have h1 := (pt_inj hj (by omega) hb (by omega) hb h).1
    omega
  rcases Nat.eq_zero_or_pos a with h0 | h0
  · refine adj_of_flip (i0 := 2 * j) (by omega) ?_ ?_ hne
    · unfold nine
      omega
    · intro i hi hne'
      unfold nine
      omega
  · refine adj_of_flip (i0 := 0) (by omega) ?_ ?_ hne
    · unfold nine
      omega
    · intro i hi hne'
      unfold nine
      omega

/-- Neighbours in the second coordinate. -/
theorem adj_second (hj : 2 ≤ j) {a b : ℕ} (ha : a ≤ 2) (hb : b + 1 ≤ 2) :
    (Do (pathGraph (2 * j + 2))).Adj (pt j a b) (pt j a (b + 1)) := by
  have hne : pt j a b ≠ pt j a (b + 1) := fun h => by
    have h1 := (pt_inj hj ha (by omega) ha (by omega) h).2
    omega
  rcases Nat.eq_zero_or_pos b with h0 | h0
  · refine adj_of_flip (i0 := 2 * j - 1) (by omega) ?_ ?_ hne
    · unfold nine
      omega
    · intro i hi hne'
      unfold nine
      omega
  · refine adj_of_flip (i0 := 1) (by omega) ?_ ?_ hne
    · unfold nine
      omega
    · intro i hi hne'
      unfold nine
      omega

/-- Opposite points are neighbours: reverse the middle edge and read from the other end. -/
theorem adj_opposite (hj : 2 ≤ j) {a b : ℕ} (ha : a ≤ 2) (hb : b ≤ 2) (hab : ¬(a = 1 ∧ b = 1)) :
    (Do (pathGraph (2 * j + 2))).Adj (pt j a b) (pt j (2 - a) (2 - b)) := by
  have hne : pt j a b ≠ pt j (2 - a) (2 - b) := fun h => by
    have h1 := pt_inj hj ha hb (by omega) (by omega) h
    omega
  have hcls : Quotient.mk (isoSetoid (pathGraph (2 * j + 2)))
      (mkOri (2 * j + 2) fun i => i = j ∨ nine j a b i) = pt j (2 - a) (2 - b) :=
    Quotient.sound (iso_of_turn fun i hi => by
      unfold nine
      omega)
  rw [← hcls] at hne ⊢
  refine adj_of_flip (i0 := j) (by omega) ?_ ?_ hne
  · unfold nine
    omega
  · intro i hi hne'
    unfold nine
    omega

/-- The nine points with these sixteen edges have no proper colouring with three colours
(PROOF.md, section 3, where this is proved by hand). -/
theorem nine_check :
    ∀ c00 c01 : Fin 3, c00 ≠ c01 → ∀ c02 : Fin 3, c01 ≠ c02 → ∀ c10 : Fin 3, c00 ≠ c10 →
    ∀ c11 : Fin 3, c10 ≠ c11 → c01 ≠ c11 → ∀ c12 : Fin 3, c11 ≠ c12 → c02 ≠ c12 → c10 ≠ c12 →
    ∀ c20 : Fin 3, c10 ≠ c20 → c02 ≠ c20 → ∀ c21 : Fin 3, c20 ≠ c21 → c11 ≠ c21 → c01 ≠ c21 →
    ∀ c22 : Fin 3, c21 ≠ c22 → c12 ≠ c22 → c00 ≠ c22 → False := by
  decide

theorem not_colorable_three (hj : 2 ≤ j) : ¬(Do (pathGraph (2 * j + 2))).Colorable 3 := by
  rintro ⟨C⟩
  have v1 := fun (a b : ℕ) (ha : a + 1 ≤ 2) (hb : b ≤ 2) => C.valid (adj_first hj ha hb)
  have v2 := fun (a b : ℕ) (ha : a ≤ 2) (hb : b + 1 ≤ 2) => C.valid (adj_second hj ha hb)
  have v3 := fun (a b : ℕ) (ha : a ≤ 2) (hb : b ≤ 2) (hab : ¬(a = 1 ∧ b = 1)) =>
    C.valid (adj_opposite hj ha hb hab)
  exact nine_check (C (pt j 0 0)) (C (pt j 0 1)) (v2 0 0 (by omega) (by omega))
    (C (pt j 0 2)) (v2 0 1 (by omega) (by omega))
    (C (pt j 1 0)) (v1 0 0 (by omega) (by omega))
    (C (pt j 1 1)) (v2 1 0 (by omega) (by omega)) (v1 0 1 (by omega) (by omega))
    (C (pt j 1 2)) (v2 1 1 (by omega) (by omega)) (v1 0 2 (by omega) (by omega))
    (v3 1 0 (by omega) (by omega) (by omega))
    (C (pt j 2 0)) (v1 1 0 (by omega) (by omega)) (v3 0 2 (by omega) (by omega) (by omega))
    (C (pt j 2 1)) (v2 2 0 (by omega) (by omega)) (v1 1 1 (by omega) (by omega))
    (v3 0 1 (by omega) (by omega) (by omega))
    (C (pt j 2 2)) (v2 2 1 (by omega) (by omega)) (v1 1 2 (by omega) (by omega))
    (v3 0 0 (by omega) (by omega) (by omega))

end LowerBound

/-! ## The claim -/

/-- Theorem A of PROOF.md for `k ≥ 3`. -/
theorem theoremA (k : ℕ) (hk : 3 ≤ k) : (Do (pathGraph (2 * k))).chromaticNumber = 4 := by
  obtain ⟨j, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
  rw [show 2 * (j + 1) = 2 * j + 2 by ring]
  have h4 : (Do (pathGraph (2 * j + 2))).Colorable 4 := colorable_four rfl
  have h3 : ¬(Do (pathGraph (2 * j + 2))).Colorable 3 := not_colorable_three (by omega)
  have h := (chromaticNumber_eq_iff_colorable_not_colorable (n := 3)).2 ⟨h4, h3⟩
  rw [h]
  norm_num

/-- The frozen statement. -/
theorem orientation_distance_claim : Claim :=
  ⟨theoremA, fun _ _ G h => theoremB G h⟩

end ConjectureLab.Problems.OrientationDistancePaths
