module

public import ConjectureLab.Challenges.IsolationPackingTwoTrees

/-!
# Conjecture 3 of Gómez and Gutiérrez on domination and packing is false

Problem record: `problems/isolation_packing_two_trees/`. The definitions, `Claim`, `FamilyCase`
and `SeventeenVertexCase` are frozen in `ConjectureLab.Challenges.IsolationPackingTwoTrees`.

The proofs follow RATIO.md, section 1, and the note's Theorem 1, step by step, for every number
`m` of blocks at once; nothing is found by search.

* `γ ≥ 2m + 1`: a dominating set has a vertex among `z, y, b`, and two among the seven vertices
  with index `j`, for each `j` (`two_le_card_block`, `dom_lower`).
* `γ ≤ 2m + 1`: `b` and all `r j`, `s j` dominate (`domSet_isDominating`).
* `ρ ≤ m + 1`: a packing has at most one of `b, y, z, c 0, ...`, which all lie in `N[b]`, and at
  most one vertex of each block (`pack_upper`).
* `ρ ≥ m + 1`: `z` and all `v j` form a packing (`packSet_isPacking`).
* The graph is maximal outerplanar: the vertices are added on outer edges in the order of RATIO.md
  (`isMOP_family`).
-/

@[expose] public section

namespace ConjectureLab.Problems.IsolationPackingTwoTrees

open ConjectureLab.Challenges.IsolationPackingTwoTrees

deriving instance DecidableEq for Base
deriving instance DecidableEq for ConjectureLab.Challenges.IsolationPackingTwoTrees.Part

instance : Fintype Base :=
  ⟨{.b, .y, .z}, by intro x; cases x <;> simp⟩

instance : Fintype ConjectureLab.Challenges.IsolationPackingTwoTrees.Part :=
  ⟨{.c, .p, .q, .r, .s, .u, .v}, by intro x; cases x <;> simp⟩

/-- Membership in a closed neighbourhood, written out. -/
theorem mem_closedNbhd {V : Type} (G : SimpleGraph V) (v w : V) :
    w ∈ closedNbhd G v ↔ w = v ∨ G.Adj v w := by
  simp [closedNbhd]

/-- Splits a vertex into its ten kinds. -/
macro "vtx_cases " x:term : tactic =>
  `(tactic| rcases $x:term with (_ | _ | _) | ⟨_, (_ | _ | _ | _ | _ | _ | _)⟩)

/-! ## The number of vertices -/

theorem card_vtx (m : ℕ) : Nat.card (Vtx m) = 7 * m + 3 := by
  have hB : Fintype.card Base = 3 := rfl
  have hP : Fintype.card ConjectureLab.Challenges.IsolationPackingTwoTrees.Part = 7 := rfl
  rw [Nat.card_eq_fintype_card, Fintype.card_sum, Fintype.card_prod, Fintype.card_fin, hB, hP]
  omega

/-! ## Domination -/

/-- The index of a vertex, and `none` for `b`, `y`, `z`. -/
def indexOf {m : ℕ} : Vtx m → Option (Fin m)
  | .inl _ => none
  | .inr (j, _) => some j

/-- A dominating set has a vertex among `b`, `y`, `z`, because `N[z] = {z, y, b}`. -/
theorem one_le_card_base (m : ℕ) (D : Finset (Vtx m)) (hD : IsDominating (family m) D) :
    1 ≤ (D.filter fun x => indexOf x = none).card := by
  obtain ⟨w, hw, hwz⟩ := hD (.inl .z)
  rw [Nat.succ_le_iff, Finset.card_pos]
  refine ⟨w, Finset.mem_filter.mpr ⟨hw, ?_⟩⟩
  rw [mem_closedNbhd] at hwz
  vtx_cases w <;> simp_all [family, FamilyEdge, indexOf]

/-- A dominating set has two of the seven vertices with index `j`: `N[u j] = {u, p, s}`,
`N[v j] = {v, s, r}` and `N[q j] = {q, p, r, c}` (all with index `j`) have no common vertex. -/
theorem two_le_card_block (m : ℕ) (D : Finset (Vtx m)) (hD : IsDominating (family m) D)
    (j : Fin m) : 2 ≤ (D.filter fun x => indexOf x = some j).card := by
  obtain ⟨w₁, hw₁, h₁⟩ := hD (.inr (j, .u))
  obtain ⟨w₂, hw₂, h₂⟩ := hD (.inr (j, .v))
  obtain ⟨w₃, hw₃, h₃⟩ := hD (.inr (j, .q))
  rw [mem_closedNbhd] at h₁ h₂ h₃
  have e₁ : w₁ = .inr (j, .u) ∨ w₁ = .inr (j, .p) ∨ w₁ = .inr (j, .s) := by
    vtx_cases w₁ <;> simp_all [family, FamilyEdge]
  have e₂ : w₂ = .inr (j, .v) ∨ w₂ = .inr (j, .s) ∨ w₂ = .inr (j, .r) := by
    vtx_cases w₂ <;> simp_all [family, FamilyEdge]
  have e₃ : w₃ = .inr (j, .q) ∨ w₃ = .inr (j, .p) ∨ w₃ = .inr (j, .r) ∨ w₃ = .inr (j, .c) := by
    vtx_cases w₃ <;> simp_all [family, FamilyEdge]
  have i₁ : indexOf w₁ = some j := by rcases e₁ with rfl | rfl | rfl <;> rfl
  have i₂ : indexOf w₂ = some j := by rcases e₂ with rfl | rfl | rfl <;> rfl
  have i₃ : indexOf w₃ = some j := by rcases e₃ with rfl | rfl | rfl | rfl <;> rfl
  rw [Nat.succ_le_iff, Finset.one_lt_card]
  by_cases h : w₁ = w₂
  · -- then `w₁ = w₂ = s j`, which is not in `N[q j]`
    refine ⟨w₁, Finset.mem_filter.mpr ⟨hw₁, i₁⟩, w₃, Finset.mem_filter.mpr ⟨hw₃, i₃⟩, ?_⟩
    intro h'
    rw [← h] at e₂
    rw [← h'] at e₃
    rcases e₁ with e | e | e <;> rw [e] at e₂ e₃ <;> simp at e₂ e₃
  · exact ⟨w₁, Finset.mem_filter.mpr ⟨hw₁, i₁⟩, w₂, Finset.mem_filter.mpr ⟨hw₂, i₂⟩, h⟩

/-- `γ ≥ 2m + 1`. -/
theorem dom_lower (m : ℕ) (D : Finset (Vtx m)) (hD : IsDominating (family m) D) :
    2 * m + 1 ≤ D.card := by
  rw [Finset.card_eq_sum_card_fiberwise (f := indexOf) (t := Finset.univ)
    (fun x _ => Finset.mem_coe.mpr (Finset.mem_univ _)), Fintype.sum_option]
  have h := Finset.sum_le_sum (s := (Finset.univ : Finset (Fin m)))
    (fun j _ => two_le_card_block m D hD j)
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h
  have h₀ := one_le_card_base m D hD
  omega

/-- The dominating set of the note: `b` and all `r j` and `s j`. -/
def domSet (m : ℕ) : Finset (Vtx m) :=
  insert (.inl .b)
    ((Finset.univ.image fun j : Fin m => (.inr (j, .r) : Vtx m)) ∪
      Finset.univ.image fun j : Fin m => (.inr (j, .s) : Vtx m))

theorem domSet_isDominating (m : ℕ) : IsDominating (family m) (domSet m) := by
  intro x
  simp only [mem_closedNbhd]
  rcases x with (_ | _ | _) | ⟨j, (_ | _ | _ | _ | _ | _ | _)⟩
  -- b, y, z and c j are equal or adjacent to b
  · exact ⟨.inl .b, by simp [domSet], by simp⟩
  · exact ⟨.inl .b, by simp [domSet], by simp [family, FamilyEdge]⟩
  · exact ⟨.inl .b, by simp [domSet], by simp [family, FamilyEdge]⟩
  · exact ⟨.inl .b, by simp [domSet], by simp [family, FamilyEdge]⟩
  -- p j, q j, r j and v j are equal or adjacent to r j
  · exact ⟨.inr (j, .r), by simp [domSet], by simp [family, FamilyEdge]⟩
  · exact ⟨.inr (j, .r), by simp [domSet], by simp [family, FamilyEdge]⟩
  · exact ⟨.inr (j, .r), by simp [domSet], by simp⟩
  -- s j and u j are equal or adjacent to s j
  · exact ⟨.inr (j, .s), by simp [domSet], by simp⟩
  · exact ⟨.inr (j, .s), by simp [domSet], by simp [family, FamilyEdge]⟩
  · exact ⟨.inr (j, .r), by simp [domSet], by simp [family, FamilyEdge]⟩

theorem card_domSet_le (m : ℕ) : (domSet m).card ≤ 2 * m + 1 := by
  have h₁ := Finset.card_insert_le (.inl .b : Vtx m)
    ((Finset.univ.image fun j : Fin m => (.inr (j, .r) : Vtx m)) ∪
      Finset.univ.image fun j : Fin m => (.inr (j, .s) : Vtx m))
  have h₂ := Finset.card_union_le (Finset.univ.image fun j : Fin m => (.inr (j, .r) : Vtx m))
    (Finset.univ.image fun j : Fin m => (.inr (j, .s) : Vtx m))
  have h₃ := Finset.card_image_le (s := (Finset.univ : Finset (Fin m)))
    (f := fun j : Fin m => (.inr (j, .r) : Vtx m))
  have h₄ := Finset.card_image_le (s := (Finset.univ : Finset (Fin m)))
    (f := fun j : Fin m => (.inr (j, .s) : Vtx m))
  rw [Finset.card_univ, Fintype.card_fin] at h₃ h₄
  unfold domSet
  omega

/-- `γ = 2m + 1`. -/
theorem dominationNumber_family (m : ℕ) : dominationNumber (family m) = 2 * m + 1 := by
  apply IsLeast.csInf_eq
  refine ⟨⟨domSet m, domSet_isDominating m, ?_⟩, ?_⟩
  · exact le_antisymm (card_domSet_le m) (dom_lower m _ (domSet_isDominating m))
  · rintro n ⟨D, hD, rfl⟩
    exact dom_lower m D hD

/-! ## Packing -/

/-- The block of a vertex, and `none` for `b`, `y`, `z` and the `c j`. -/
def blockOf {m : ℕ} : Vtx m → Option (Fin m)
  | .inl _ => none
  | .inr (_, .c) => none
  | .inr (j, _) => some j

/-- `b`, `y`, `z` and the `c j` all lie in `N[b]`. -/
theorem b_mem_closedNbhd (m : ℕ) (x : Vtx m) (hx : blockOf x = none) :
    (.inl .b : Vtx m) ∈ closedNbhd (family m) x := by
  rw [mem_closedNbhd]
  vtx_cases x <;> simp_all [family, FamilyEdge, blockOf]

/-- A vertex of block `j` has two of `p j`, `r j`, `s j` in its closed neighbourhood: these
three form a triangle, and each of `q j`, `u j`, `v j` is adjacent to two of them. -/
theorem block_hubs (m : ℕ) (j : Fin m) (x : Vtx m) (hx : blockOf x = some j) :
    ((.inr (j, .p) : Vtx m) ∈ closedNbhd (family m) x ∧
        (.inr (j, .r) : Vtx m) ∈ closedNbhd (family m) x) ∨
      ((.inr (j, .p) : Vtx m) ∈ closedNbhd (family m) x ∧
        (.inr (j, .s) : Vtx m) ∈ closedNbhd (family m) x) ∨
      ((.inr (j, .r) : Vtx m) ∈ closedNbhd (family m) x ∧
        (.inr (j, .s) : Vtx m) ∈ closedNbhd (family m) x) := by
  simp only [mem_closedNbhd]
  vtx_cases x <;> simp_all [family, FamilyEdge, blockOf]

/-- So two vertices of one block have a common vertex in their closed neighbourhoods: two pairs
out of three things share one. -/
theorem block_common (m : ℕ) (j : Fin m) (x y : Vtx m) (hx : blockOf x = some j)
    (hy : blockOf y = some j) :
    ∃ w, w ∈ closedNbhd (family m) x ∧ w ∈ closedNbhd (family m) y := by
  rcases block_hubs m j x hx with ⟨a, b⟩ | ⟨a, b⟩ | ⟨a, b⟩ <;>
    rcases block_hubs m j y hy with ⟨c, d⟩ | ⟨c, d⟩ | ⟨c, d⟩ <;>
    first
      | exact ⟨_, a, c⟩
      | exact ⟨_, a, d⟩
      | exact ⟨_, b, c⟩
      | exact ⟨_, b, d⟩

/-- A packing has at most one vertex in each class of `blockOf`. -/
theorem card_class_le_one (m : ℕ) (S : Finset (Vtx m)) (hS : IsPacking (family m) S)
    (a : Option (Fin m)) : (S.filter fun x => blockOf x = a).card ≤ 1 := by
  rw [Finset.card_le_one]
  intro x hx y hy
  rw [Finset.mem_filter] at hx hy
  by_contra hxy
  have hdis := Set.disjoint_left.mp (hS x hx.1 y hy.1 hxy)
  rcases a with _ | j
  · exact hdis (b_mem_closedNbhd m x hx.2) (b_mem_closedNbhd m y hy.2)
  · obtain ⟨w, hwx, hwy⟩ := block_common m j x y hx.2 hy.2
    exact hdis hwx hwy

/-- `ρ ≤ m + 1`. -/
theorem pack_upper (m : ℕ) (S : Finset (Vtx m)) (hS : IsPacking (family m) S) :
    S.card ≤ m + 1 := by
  rw [Finset.card_eq_sum_card_fiberwise (f := blockOf) (t := Finset.univ)
    (fun x _ => Finset.mem_coe.mpr (Finset.mem_univ _)), Fintype.sum_option]
  have h := Finset.sum_le_sum (s := (Finset.univ : Finset (Fin m)))
    (fun j _ => card_class_le_one m S hS (some j))
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h
  have h₀ := card_class_le_one m S hS none
  omega

/-- The packing of the note: `z` and all `v j`. -/
def packSet (m : ℕ) : Finset (Vtx m) :=
  insert (.inl .z) (Finset.univ.image fun j : Fin m => (.inr (j, .v) : Vtx m))

theorem packSet_isPacking (m : ℕ) : IsPacking (family m) (packSet m) := by
  intro x hx y hy hxy
  rw [Set.disjoint_left]
  intro w hwx hwy
  rw [mem_closedNbhd] at hwx hwy
  simp only [packSet, Finset.mem_insert, Finset.mem_image, Finset.mem_univ, true_and] at hx hy
  rcases hx with rfl | ⟨i, rfl⟩ <;> rcases hy with rfl | ⟨i', rfl⟩ <;>
    vtx_cases w <;> simp_all [family, FamilyEdge]

theorem card_packSet (m : ℕ) : (packSet m).card = m + 1 := by
  unfold packSet
  rw [Finset.card_insert_of_notMem (by simp), Finset.card_image_of_injective _
    (fun i j h => by simpa using h), Finset.card_univ, Fintype.card_fin]

/-- `ρ = m + 1`. -/
theorem packingNumber_family (m : ℕ) : packingNumber (family m) = m + 1 := by
  apply IsGreatest.csSup_eq
  refine ⟨⟨packSet m, packSet_isPacking m, card_packSet m⟩, ?_⟩
  rintro n ⟨S, hS, rfl⟩
  exact pack_upper m S hS

/-! ## The graph is maximal outerplanar -/

/-- Short names for the vertices. -/
abbrev vb {m : ℕ} : Vtx m := .inl .b
abbrev vy {m : ℕ} : Vtx m := .inl .y
abbrev vz {m : ℕ} : Vtx m := .inl .z
abbrev vc {m : ℕ} (j : Fin m) : Vtx m := .inr (j, .c)
abbrev vp {m : ℕ} (j : Fin m) : Vtx m := .inr (j, .p)
abbrev vq {m : ℕ} (j : Fin m) : Vtx m := .inr (j, .q)
abbrev vr {m : ℕ} (j : Fin m) : Vtx m := .inr (j, .r)
abbrev vs {m : ℕ} (j : Fin m) : Vtx m := .inr (j, .s)
abbrev vu {m : ℕ} (j : Fin m) : Vtx m := .inr (j, .u)
abbrev vv {m : ℕ} (j : Fin m) : Vtx m := .inr (j, .v)

/-- One step of the construction, keeping what the later steps use: the two new outer edges,
and every old outer edge other than the one that was covered. -/
theorem mopStage_step {V : Type} {G : SimpleGraph V} {S : Set V} {O : Set (Sym2 V)} {u v : V}
    (w : V) (h : MopStage G S O) (huv : s(u, v) ∈ O) (hw : w ∉ S)
    (hadj : ∀ x ∈ S, G.Adj w x ↔ x = u ∨ x = v) :
    ∃ O', MopStage G (insert w S) O' ∧ s(w, u) ∈ O' ∧ s(w, v) ∈ O' ∧
      ∀ e ∈ O, e ≠ s(u, v) → e ∈ O' :=
  ⟨_, .ear S O u v w h huv hw hadj, by simp, by simp, fun _ he hne => Or.inl ⟨he, hne⟩⟩

/-- The neighbours of `q j`, `r j`, `s j`, `u j` and `v j`. -/
theorem adj_vq (m : ℕ) (j : Fin m) (x : Vtx m) :
    (family m).Adj (vq j) x ↔ x = vp j ∨ x = vr j ∨ x = vc j := by
  vtx_cases x <;> simp [family, FamilyEdge, Fin.ext_iff] <;> omega

theorem adj_vr (m : ℕ) (j : Fin m) (x : Vtx m) :
    (family m).Adj (vr j) x ↔ x = vp j ∨ x = vq j ∨ x = vs j ∨ x = vv j := by
  vtx_cases x <;> simp [family, FamilyEdge, Fin.ext_iff]
  omega

theorem adj_vs (m : ℕ) (j : Fin m) (x : Vtx m) :
    (family m).Adj (vs j) x ↔ x = vp j ∨ x = vr j ∨ x = vu j ∨ x = vv j := by
  vtx_cases x <;> simp [family, FamilyEdge, Fin.ext_iff]

theorem adj_vu (m : ℕ) (j : Fin m) (x : Vtx m) :
    (family m).Adj (vu j) x ↔ x = vs j ∨ x = vp j := by
  vtx_cases x <;> simp [family, FamilyEdge, Fin.ext_iff] <;> omega

theorem adj_vv (m : ℕ) (j : Fin m) (x : Vtx m) :
    (family m).Adj (vv j) x ↔ x = vs j ∨ x = vr j := by
  vtx_cases x <;> simp [family, FamilyEdge, Fin.ext_iff] <;> omega

/-- The end of a block, as in RATIO.md: once `p j` is there on an outer edge `p j, c j`, add
`q` on `p c`, `r` on `p q`, `s` on `p r`, `u` on `p s` and `v` on `s r`. An outer edge `c i, b`
stays outer. -/
theorem block_tail (m : ℕ) (j : Fin m) (S : Set (Vtx m)) (O : Set (Sym2 (Vtx m)))
    (h : MopStage (family m) S O) (hpc : s(vp j, vc j) ∈ O)
    (hq : vq j ∉ S) (hr : vr j ∉ S) (hs : vs j ∉ S) (hu : vu j ∉ S) (hv : vv j ∉ S) :
    ∃ O', MopStage (family m)
        (insert (vv j) (insert (vu j) (insert (vs j) (insert (vr j) (insert (vq j) S))))) O' ∧
      ∀ i : Fin m, s(vc i, vb) ∈ O → s(vc i, vb) ∈ O' := by
  -- q on the outer edge p c
  obtain ⟨O₁, h₁, hqp, -, k₁⟩ := mopStage_step (vq j) h hpc hq (by
    intro x hx
    have : x ≠ vr j := by rintro rfl; exact hr hx
    rw [adj_vq]; tauto)
  -- r on the outer edge q p
  obtain ⟨O₂, h₂, -, hrp, k₂⟩ := mopStage_step (vr j) h₁ hqp (by simp [hr]) (by
    intro x hx
    have : x ≠ vs j := by rintro rfl; simp [hs] at hx
    have : x ≠ vv j := by rintro rfl; simp [hv] at hx
    rw [adj_vr]; tauto)
  -- s on the outer edge r p
  obtain ⟨O₃, h₃, hsr, hsp, k₃⟩ := mopStage_step (vs j) h₂ hrp (by simp [hs]) (by
    intro x hx
    have : x ≠ vu j := by rintro rfl; simp [hu] at hx
    have : x ≠ vv j := by rintro rfl; simp [hv] at hx
    rw [adj_vs]; tauto)
  -- u on the outer edge s p
  obtain ⟨O₄, h₄, -, -, k₄⟩ := mopStage_step (vu j) h₃ hsp (by simp [hu])
    (fun x _ => adj_vu m j x)
  -- v on the outer edge s r
  obtain ⟨O₅, h₅, -, -, k₅⟩ := mopStage_step (vv j) h₄ (k₄ _ hsr (by simp)) (by simp [hv])
    (fun x _ => adj_vv m j x)
  refine ⟨O₅, h₅, fun i hi => ?_⟩
  exact k₅ _ (k₄ _ (k₃ _ (k₂ _ (k₁ _ hi (by simp)) (by simp)) (by simp)) (by simp)) (by simp)

/-- The vertices that are there before block `n` starts: `b`, `y`, `z`, the `c j` with `j ≤ n`,
and the blocks `j < n`. -/
def InStage (m n : ℕ) : Vtx m → Prop
  | .inl _ => True
  | .inr (j, .c) => j.val ≤ n
  | .inr (j, _) => j.val < n

def stage (m n : ℕ) : Set (Vtx m) := {x | InStage m n x}

/-- The start: the triangle `c0 y b`, then `z` on `y b`. The edge `c0 b` is outer. -/
theorem stage_zero (m : ℕ) (i : Fin m) (hi : i.val = 0) :
    ∃ O, MopStage (family m) (stage m 0) O ∧ s(vc i, vb) ∈ O := by
  have h₀ := MopStage.triangle (G := family m) (vc i) vy vb
    (by simp [family, FamilyEdge, hi]) (by simp [family, FamilyEdge])
    (by simp [family, FamilyEdge])
  obtain ⟨O, hO, -, -, k⟩ := mopStage_step vz h₀ (u := vy) (v := vb) (by simp) (by simp) (by
    intro x hx
    vtx_cases x <;> simp [family, FamilyEdge] at hx ⊢)
  have hset : stage m 0 = insert vz {vc i, vy, vb} := by
    ext x
    vtx_cases x <;> simp [stage, InStage, Fin.ext_iff, hi]
  rw [hset]
  exact ⟨O, hO, k _ (by simp) (by simp)⟩

/-- A block that is not the last: `c (n + 1)` on `c n, b`, then `p` on `c n, c (n + 1)`, then
the rest of the block. The edge `c (n + 1), b` is outer. -/
theorem stage_succ (m n : ℕ) (i i' : Fin m) (hi : i.val = n) (hi' : i'.val = n + 1)
    (h : ∃ O, MopStage (family m) (stage m n) O ∧ s(vc i, vb) ∈ O) :
    ∃ O, MopStage (family m) (stage m (n + 1)) O ∧ s(vc i', vb) ∈ O := by
  obtain ⟨O₀, h₀, hcb⟩ := h
  have hm := i'.isLt
  -- c (n + 1) on the outer edge c n, b
  obtain ⟨O₁, h₁, hc'c, hc'b, -⟩ := mopStage_step (vc i') h₀ hcb
    (by simp [stage, InStage, hi']) (by
      intro x hx
      vtx_cases x <;> simp [stage, InStage, family, FamilyEdge, Fin.ext_iff, hi, hi'] at hx ⊢ <;>
        omega)
  -- p on the outer edge c (n + 1), c n
  obtain ⟨O₂, h₂, -, hpc, k₂⟩ := mopStage_step (vp i) h₁ hc'c
    (by simp [stage, InStage, hi]) (by
      intro x hx
      vtx_cases x <;> simp [stage, InStage, family, FamilyEdge, Fin.ext_iff, hi, hi'] at hx ⊢ <;>
        omega)
  obtain ⟨O₃, h₃, k₃⟩ := block_tail m i _ O₂ h₂ hpc
    (by simp [stage, InStage, hi]) (by simp [stage, InStage, hi]) (by simp [stage, InStage, hi])
    (by simp [stage, InStage, hi]) (by simp [stage, InStage, hi])
  have hset : stage m (n + 1) = insert (vv i) (insert (vu i) (insert (vs i) (insert (vr i)
      (insert (vq i) (insert (vp i) (insert (vc i') (stage m n))))))) := by
    ext x
    vtx_cases x <;> simp [stage, InStage, Fin.ext_iff, hi, hi'] <;> omega
  rw [hset]
  exact ⟨O₃, h₃, k₃ i' (k₂ _ hc'b (by simp [Fin.ext_iff, hi, hi']))⟩

/-- The last block: `p` on `c n, b`, then the rest of the block. Now every vertex is there. -/
theorem stage_last (m n : ℕ) (i : Fin m) (hi : i.val = n) (hn : n + 1 = m)
    (h : ∃ O, MopStage (family m) (stage m n) O ∧ s(vc i, vb) ∈ O) : IsMOP (family m) := by
  obtain ⟨O₀, h₀, hcb⟩ := h
  -- p on the outer edge c n, b
  obtain ⟨O₁, h₁, hpc, -, -⟩ := mopStage_step (vp i) h₀ hcb
    (by simp [stage, InStage, hi]) (by
      intro x hx
      vtx_cases x <;> simp [stage, InStage, family, FamilyEdge, Fin.ext_iff, hi] at hx ⊢ <;>
        omega)
  obtain ⟨O₂, h₂, -⟩ := block_tail m i _ O₁ h₁ hpc
    (by simp [stage, InStage, hi]) (by simp [stage, InStage, hi]) (by simp [stage, InStage, hi])
    (by simp [stage, InStage, hi]) (by simp [stage, InStage, hi])
  have hset : (Set.univ : Set (Vtx m)) = insert (vv i) (insert (vu i) (insert (vs i)
      (insert (vr i) (insert (vq i) (insert (vp i) (stage m n)))))) := by
    ext x
    rcases x with (_ | _ | _) | ⟨j, (_ | _ | _ | _ | _ | _ | _)⟩ <;>
      simp [stage, InStage, Fin.ext_iff, hi] <;> have := j.isLt <;> omega
  exact ⟨O₂, hset ▸ h₂⟩

/-- Every stage is reached. -/
theorem stage_all (m n : ℕ) (hn : n < m) :
    ∃ O, MopStage (family m) (stage m n) O ∧ s(vc ⟨n, hn⟩, vb) ∈ O := by
  induction n with
  | zero => exact stage_zero m _ rfl
  | succ n ih => exact stage_succ m n ⟨n, by omega⟩ ⟨n + 1, hn⟩ rfl rfl (ih (by omega))

/-- `family m` is a maximal outerplanar graph, for every `m ≥ 1`. -/
theorem isMOP_family (m : ℕ) (hm : 0 < m) : IsMOP (family m) :=
  stage_last m (m - 1) ⟨m - 1, by omega⟩ rfl (by omega) (stage_all m (m - 1) (by omega))

/-! ## A check of the definitions on the sun

The paper's exception, the sun, is a maximal outerplanar graph with `γ = 2` and `ρ = 1`, so
`2 γ > 3 ρ`: with the definitions above the conjecture does need its exception, and `sun` is the
graph it excludes. These are statements about six vertices, checked case by case. -/

instance : DecidableRel sun.Adj := by
  unfold sun
  infer_instance

/-- No vertex of the sun dominates alone. -/
theorem sun_not_dominated_by_one : ∀ v : Fin 6, ∃ x : Fin 6, ¬(v = x ∨ sun.Adj x v) := by
  decide

/-- Any two vertices of the sun have a common vertex in their closed neighbourhoods. -/
theorem sun_common : ∀ u v : Fin 6, ∃ w : Fin 6, (w = u ∨ sun.Adj u w) ∧ (w = v ∨ sun.Adj v w) := by
  decide

theorem dominationNumber_sun : dominationNumber sun = 2 := by
  apply IsLeast.csInf_eq
  constructor
  · refine ⟨{0, 1}, ?_, rfl⟩
    intro v
    simp only [mem_closedNbhd, Finset.mem_insert, Finset.mem_singleton, exists_eq_or_imp,
      exists_eq_left]
    revert v
    decide
  · rintro n ⟨D, hD, rfl⟩
    obtain ⟨w₀, hw₀, -⟩ := hD 0
    obtain ⟨x, hx⟩ := sun_not_dominated_by_one w₀
    obtain ⟨w₁, hw₁, h₁⟩ := hD x
    rw [mem_closedNbhd] at h₁
    rw [Nat.succ_le_iff, Finset.one_lt_card]
    exact ⟨w₀, hw₀, w₁, hw₁, fun h => hx (h ▸ h₁)⟩

theorem packingNumber_sun : packingNumber sun = 1 := by
  apply IsGreatest.csSup_eq
  constructor
  · refine ⟨{0}, ?_, rfl⟩
    intro u hu v hv huv
    rw [Finset.mem_singleton] at hu hv
    exact absurd (hu.trans hv.symm) huv
  · rintro n ⟨S, hS, rfl⟩
    rw [Finset.card_le_one]
    intro x hx y hy
    by_contra hxy
    obtain ⟨w, hwx, hwy⟩ := sun_common x y
    exact Set.disjoint_left.mp (hS x hx y hy hxy) ((mem_closedNbhd _ _ _).mpr hwx)
      ((mem_closedNbhd _ _ _).mpr hwy)

theorem isMOP_sun : IsMOP sun := by
  have h₀ := MopStage.triangle (G := sun) 0 1 2 (by decide) (by decide) (by decide)
  obtain ⟨O₁, h₁, -, -, k₁⟩ := mopStage_step (3 : Fin 6) h₀ (u := 0) (v := 1) (by simp)
    (by simp) (by intro x _; revert x; decide)
  obtain ⟨O₂, h₂, -, -, k₂⟩ := mopStage_step (4 : Fin 6) h₁ (u := 1) (v := 2)
    (k₁ _ (by simp) (by decide)) (by simp) (by intro x _; revert x; decide)
  obtain ⟨O₃, h₃, -⟩ := mopStage_step (5 : Fin 6) h₂ (u := 0) (v := 2)
    (k₂ _ (k₁ _ (by simp) (by decide)) (by decide)) (by simp) (by intro x _; revert x; decide)
  have hset : (Set.univ : Set (Fin 6)) = insert 5 (insert 4 (insert 3 {0, 1, 2})) := by
    ext x
    fin_cases x <;> simp
  exact ⟨O₃, hset ▸ h₃⟩

/-- The sun does not satisfy the inequality of the conjecture. -/
theorem sun_exceeds : ¬(2 * dominationNumber sun ≤ 3 * packingNumber sun) := by
  rw [dominationNumber_sun, packingNumber_sun]
  omega

/-! ## The frozen statements -/

/-- Theorem 1 of RATIO.md with the exact values, for every `k ≥ 2`. -/
theorem family_case : FamilyCase := by
  intro k hk
  obtain ⟨m, rfl⟩ : ∃ m, k = m + 1 := ⟨k - 1, by omega⟩
  rw [Nat.add_sub_cancel]
  refine ⟨?_, isMOP_family m (by omega), packingNumber_family m, ?_⟩
  · rw [card_vtx]; omega
  · rw [dominationNumber_family]; omega

/-- A graph with 17 vertices is not the sun, which has 6. -/
theorem not_isSun_family_two : ¬IsSun (family 2) := by
  rintro ⟨e⟩
  have h := Nat.card_congr e.toEquiv
  rw [card_vtx] at h
  simp at h

/-- The case `k = 3`. -/
theorem seventeen_vertex_case : SeventeenVertexCase :=
  ⟨card_vtx 2, isMOP_family 2 (by omega), not_isSun_family_two, packingNumber_family 2,
    dominationNumber_family 2⟩

/-- Conjecture 3 of Gómez and Gutiérrez is false, stated as the frozen `Claim`: the graph with
17 vertices has `2 γ = 10 > 9 = 3 ρ`. -/
theorem conjecture3_false : Claim := by
  intro h
  have h₁ := h (Vtx 2) (family 2) (isMOP_family 2 (by omega)) not_isSun_family_two
  rw [dominationNumber_family, packingNumber_family] at h₁
  omega

end ConjectureLab.Problems.IsolationPackingTwoTrees

end
