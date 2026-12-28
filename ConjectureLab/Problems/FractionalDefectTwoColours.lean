module

public import Mathlib
public import ConjectureLab.Challenges.FractionalDefectTwoColours

/-!
# Two-colourings with fractional defect

Problem record: `problems/fractional_defect_two_colours/`. The definitions and `Claim` are frozen
in `ConjectureLab.Challenges.FractionalDefectTwoColours`. The final theorem is
`fractional_defect_claim : Claim`.

* A colouring with two colours is given by the usage `r v` of the first colour (`ofRed`); the
  defect of `v` is then the sum of `1 - |r v - r w|` over its neighbours (`defect_ofRed`), and a
  colouring with all defects below `b` gives `D G 2 < b` (`D_lt_of_colouring`).

* Theorem 1 (`outerplanar_part`) follows section 1 of PROOF.md. The vertices are numbered round
  the circle. The path through the numbering is added to the graph, which adds no crossing, makes
  the graph connected and cannot lower a defect. The layers are the distances from vertex `0`
  (`layered_dist`). `lemma1`, `upper_unique`, `lower_unique`, `child_lt_upper`, `lower_lt_child`
  and `lemma3` are Lemmas 1 to 3; `code` is the place in the order `<<`; `defect_lt_two` is the
  estimate (3), with `K = 2n + 2` for the number `n` of vertices in place of `2D + 2`.

* The infimum in `D` is attained (`D_attained`), by compactness, so `D` is the minimum of the
  source, and `D G 2 < b` says that some colouring has all defects below `b` (`D_two_lt_iff`).

* Theorem 2 (`rook_part`) uses explicit matrices instead of the induction with property P of
  PROOF.md: the 3 x 5 matrix `B` of Lemma 4, then `b` pairs of columns `colY e`, `colZ e` with
  one small `e` that depends on `b` (`A`, `good_A`), then pairs of rows `y`, `1 - y` with no
  perturbation (`addRows`, `good_addRows`, `exists_good`); `D_lt_of_matrix` turns a matrix into
  a colouring of `K_m □ K_n`, and the transposed matrix gives the boards with three columns.
-/

@[expose] public section

namespace ConjectureLab.Problems.FractionalDefectTwoColours

open ConjectureLab.Challenges.FractionalDefectTwoColours SimpleGraph

/-! ## Colourings with two colours from the usage of the first colour -/

section Basic

variable {V : Type}

/-- The colouring with two colours in which `r v` is the usage of the first colour on `v`. -/
def ofRed (r : V → ℝ) (h0 : ∀ v, 0 ≤ r v) (h1 : ∀ v, r v ≤ 1) : Colouring V 2 where
  usage v j := if j = 0 then r v else 1 - r v
  nonneg v j := by
    split_ifs
    · exact h0 v
    · linarith [h1 v]
  total v := by simp [Fin.sum_univ_two]

/-- Equation (1) of PROOF.md: the overlap of two vertices. -/
theorem overlap_eq (x y : ℝ) : min x y + min (1 - x) (1 - y) = 1 - |x - y| := by
  rcases le_total x y with h | h
  · rw [min_eq_left h, min_eq_right (by linarith), abs_of_nonpos (by linarith)]
    ring
  · rw [min_eq_right h, min_eq_left (by linarith), abs_of_nonneg (by linarith)]
    ring

open Classical in
/-- The defect of a vertex in the colouring `ofRed r`. -/
theorem defect_ofRed [Fintype V] (G : SimpleGraph V) (r : V → ℝ) (h0 : ∀ v, 0 ≤ r v)
    (h1 : ∀ v, r v ≤ 1) (v : V) :
    defect G (ofRed r h0 h1) v = ∑ w, if G.Adj v w then 1 - |r v - r w| else 0 := by
  unfold defect
  refine Finset.sum_congr rfl fun w _ => ?_
  split_ifs
  · simp [ofRed, Fin.sum_univ_two, overlap_eq]
  · rfl

theorem defect_nonneg [Fintype V] (G : SimpleGraph V) {k : ℕ} (f : Colouring V k) (v : V) :
    0 ≤ defect G f v := by
  classical
  unfold defect
  refine Finset.sum_nonneg fun w _ => ?_
  split_ifs
  · exact Finset.sum_nonneg fun j _ => le_min (f.nonneg v j) (f.nonneg w j)
  · exact le_rfl

/-- A colouring all of whose defects are below `b` shows `D G k < b`. -/
theorem D_lt_of_colouring [Fintype V] (G : SimpleGraph V) {k : ℕ} (f : Colouring V k) {b : ℝ}
    (hb : 0 < b) (h : ∀ v, defect G f v < b) : D G k < b := by
  have hbdd : BddBelow (Set.range fun f : Colouring V k => ⨆ v, defect G f v) :=
    ⟨0, by
      rintro x ⟨g, rfl⟩
      exact Real.iSup_nonneg fun v => defect_nonneg G g v⟩
  refine lt_of_le_of_lt (ciInf_le hbdd f) ?_
  rcases isEmpty_or_nonempty V with hV | hV
  · rw [Real.iSup_of_isEmpty]
    exact hb
  · obtain ⟨v, hv⟩ := exists_eq_ciSup_of_finite (f := fun v => defect G f v)
    rw [← hv]
    exact h v

end Basic

/-! ## Outerplanar graphs: layers

The vertices are `0, ..., n - 1` in their order round the circle. `d` is a layering: in the end
it is the distance from the vertex `0` in a connected graph. -/

section Layers

variable {n : ℕ}

/-- The hypotheses on the graph `H` on `Fin n` and the layering `d` that sections 1 of PROOF.md
uses: no two edges cross, neighbours lie in the same layer or in adjacent layers, every vertex
outside layer 0 has a parent, and only the vertex `0` is in layer 0. -/
structure Layered (H : SimpleGraph (Fin n)) (d : Fin n → ℕ) : Prop where
  nc : ∀ a b c e : Fin n, H.Adj a b → H.Adj c e → ¬(a < c ∧ c < b ∧ b < e)
  step : ∀ v w, H.Adj v w → d v ≤ d w + 1
  parent : ∀ v, d v ≠ 0 → ∃ x, H.Adj v x ∧ d x + 1 = d v
  root : ∀ v, d v = 0 → v.val = 0

variable {H : SimpleGraph (Fin n)} {d : Fin n → ℕ}

/-- Lemma 1 of PROOF.md. -/
theorem lemma1 (hL : Layered H d) {a b : Fin n} (hab : H.Adj a b) :
    ∀ k, ∀ x : Fin n, d x = k → a < x → x < b → min (d a) (d b) + 1 ≤ d x := by
  intro k
  induction k using Nat.strong_induction_on with
  | _ k ih =>
    intro x hk hax hxb
    have hx0 : d x ≠ 0 := fun h0 => by
      have h1 := hL.root x h0
      have h2 := Fin.lt_def.1 hax
      omega
    obtain ⟨p, hxp, hp⟩ := hL.parent x hx0
    rcases lt_trichotomy p a with h1 | h1 | h1
    · exact absurd ⟨h1, hax, hxb⟩ (hL.nc p x a b hxp.symm hab)
    · subst h1
      have := min_le_left (d p) (d b)
      omega
    · rcases lt_trichotomy p b with h2 | h2 | h2
      · have := ih (d p) (by omega) p rfl h1 h2
        omega
      · subst h2
        have := min_le_right (d a) (d p)
        omega
      · exact absurd ⟨hax, hxb, h2⟩ (hL.nc a b x p hab hxp)

/-- Lemma 2 of PROOF.md: at most one neighbour above `v` in its layer. -/
theorem upper_unique (hL : Layered H d) {v w w' : Fin n} (hw : H.Adj v w) (hdw : d w = d v)
    (hvw : v < w) (hw' : H.Adj v w') (hdw' : d w' = d v) (hvw' : v < w') : w = w' := by
  by_contra hne
  rcases lt_or_gt_of_ne hne with h | h
  · have := lemma1 hL hw' (d w) w rfl hvw h
    rw [hdw', min_self] at this
    omega
  · have := lemma1 hL hw (d w') w' rfl hvw' h
    rw [hdw, min_self] at this
    omega

/-- Lemma 2 of PROOF.md: at most one neighbour below `v` in its layer. -/
theorem lower_unique (hL : Layered H d) {v u u' : Fin n} (hu : H.Adj v u) (hdu : d u = d v)
    (huv : u < v) (hu' : H.Adj v u') (hdu' : d u' = d v) (huv' : u' < v) : u = u' := by
  by_contra hne
  rcases lt_or_gt_of_ne hne with h | h
  · have := lemma1 hL hu.symm (d u') u' rfl h huv'
    rw [hdu, min_self] at this
    omega
  · have := lemma1 hL hu'.symm (d u) u rfl h huv
    rw [hdu', min_self] at this
    omega

/-- Lemma 2 of PROOF.md: the children of `v` are below its upper neighbour in its layer. -/
theorem child_lt_upper (hL : Layered H d) {v w x : Fin n} (hdw : d w = d v)
    (hvw : v < w) (hx : H.Adj v x) (hdx : d x = d v + 1) : x < w := by
  by_contra hnot
  have hne : x ≠ w := fun h => by
    rw [h] at hdx
    omega
  have hwx : w < x := lt_of_le_of_ne (not_lt.1 hnot) (Ne.symm hne)
  have := lemma1 hL hx (d w) w rfl hvw hwx
  rw [hdx, min_eq_left (by omega)] at this
  omega

/-- Lemma 2 of PROOF.md: the children of `v` are above its lower neighbour in its layer. -/
theorem lower_lt_child (hL : Layered H d) {v u x : Fin n} (hdu : d u = d v)
    (huv : u < v) (hx : H.Adj v x) (hdx : d x = d v + 1) : u < x := by
  by_contra hnot
  have hne : x ≠ u := fun h => by
    rw [h] at hdx
    omega
  have hxu : x < u := lt_of_le_of_ne (not_lt.1 hnot) hne
  have := lemma1 hL hx.symm (d u) u rfl hxu huv
  rw [hdx, min_eq_right (by omega)] at this
  omega

/-- Either `v` is full (it has a lower and an upper neighbour in its layer), or all its
neighbours in its layer are one vertex `z0`. -/
theorem full_or_not (hL : Layered H d) (v : Fin n) :
    (∃ u w, H.Adj v u ∧ d u = d v ∧ u < v ∧ H.Adj v w ∧ d w = d v ∧ v < w) ∨
      ∃ z0, ∀ z, H.Adj v z → d z = d v → z = z0 := by
  by_cases hu : ∃ u, H.Adj v u ∧ d u = d v ∧ u < v
  · obtain ⟨u, hu1, hu2, hu3⟩ := hu
    by_cases hw : ∃ w, H.Adj v w ∧ d w = d v ∧ v < w
    · obtain ⟨w, hw1, hw2, hw3⟩ := hw
      exact Or.inl ⟨u, w, hu1, hu2, hu3, hw1, hw2, hw3⟩
    · refine Or.inr ⟨u, fun z hz hdz => ?_⟩
      rcases lt_trichotomy z v with h | h | h
      · exact lower_unique hL hz hdz h hu1 hu2 hu3
      · exact absurd h (H.ne_of_adj hz).symm
      · exact absurd ⟨z, hz, hdz, h⟩ hw
  · by_cases hw : ∃ w, H.Adj v w ∧ d w = d v ∧ v < w
    · obtain ⟨w, hw1, hw2, hw3⟩ := hw
      refine Or.inr ⟨w, fun z hz hdz => ?_⟩
      rcases lt_trichotomy z v with h | h | h
      · exact absurd ⟨z, hz, hdz, h⟩ hu
      · exact absurd h (H.ne_of_adj hz).symm
      · exact upper_unique hL hz hdz h hw1 hw2 hw3
    · refine Or.inr ⟨v, fun z hz hdz => ?_⟩
      rcases lt_trichotomy z v with h | h | h
      · exact absurd ⟨z, hz, hdz, h⟩ hu
      · exact h
      · exact absurd ⟨z, hz, hdz, h⟩ hw

/-- `key v` of PROOF.md: the least number among `v` and its children. -/
noncomputable def key (H : SimpleGraph (Fin n)) (d : Fin n → ℕ) (v : Fin n) : ℕ :=
  sInf {m : ℕ | ∃ x : Fin n, x.val = m ∧ (x = v ∨ (H.Adj v x ∧ d x = d v + 1))}

theorem key_le_self (v : Fin n) : key H d v ≤ v.val :=
  Nat.sInf_le ⟨v, rfl, Or.inl rfl⟩

theorem key_le_child {v x : Fin n} (hx : H.Adj v x) (hdx : d x = d v + 1) : key H d v ≤ x.val :=
  Nat.sInf_le ⟨x, rfl, Or.inr ⟨hx, hdx⟩⟩

theorem lt_key {v : Fin n} {t : ℕ} (hv : t < v.val)
    (hc : ∀ x, H.Adj v x → d x = d v + 1 → t < x.val) : t < key H d v := by
  obtain ⟨x, hx, h⟩ := Nat.sInf_mem (s := {m : ℕ | ∃ x : Fin n, x.val = m ∧
    (x = v ∨ (H.Adj v x ∧ d x = d v + 1))}) ⟨v.val, v, rfl, Or.inl rfl⟩
  change x.val = key H d v at hx
  rw [← hx]
  rcases h with h | ⟨h1, h2⟩
  · rw [h]
    exact hv
  · exact hc x h1 h2

theorem le_key {v : Fin n} {t : ℕ} (hv : t ≤ v.val)
    (hc : ∀ x, H.Adj v x → d x = d v + 1 → t ≤ x.val) : t ≤ key H d v := by
  obtain ⟨x, hx, h⟩ := Nat.sInf_mem (s := {m : ℕ | ∃ x : Fin n, x.val = m ∧
    (x = v ∨ (H.Adj v x ∧ d x = d v + 1))}) ⟨v.val, v, rfl, Or.inl rfl⟩
  change x.val = key H d v at hx
  rw [← hx]
  rcases h with h | ⟨h1, h2⟩
  · rw [h]
    exact hv
  · exact hc x h1 h2

/-- The place of `v` in the order `<<` of PROOF.md, as a number: the pairs `(key v, v)` in
lexicographic order. -/
noncomputable def code (H : SimpleGraph (Fin n)) (d : Fin n → ℕ) (v : Fin n) : ℕ :=
  key H d v * n + v.val

theorem code_lt_of_key_lt {z w : Fin n} (h : key H d z < key H d w) : code H d z < code H d w := by
  have h1 : (key H d z + 1) * n ≤ key H d w * n := Nat.mul_le_mul_right n h
  have h2 := z.isLt
  unfold code
  rw [Nat.add_mul, Nat.one_mul] at h1
  omega

theorem code_lt_of_key_le {z w : Fin n} (h : key H d z ≤ key H d w) (hzw : z < w) :
    code H d z < code H d w := by
  have h1 : key H d z * n ≤ key H d w * n := Nat.mul_le_mul_right n h
  have h2 := Fin.lt_def.1 hzw
  unfold code
  omega

theorem code_lt_sq (v : Fin n) : code H d v < n * n := by
  have h1 := key_le_self (H := H) (d := d) v
  have h2 := v.isLt
  have h3 : (key H d v + 1) * n ≤ n * n := Nat.mul_le_mul_right n (by omega)
  unfold code
  rw [Nat.add_mul, Nat.one_mul] at h3
  omega

/-- Lemma 3 of PROOF.md. Only a vertex `w` above `v` in the layer of `v` is used: neither the
lower neighbour of `v` nor the edge from `v` to `w`. -/
theorem lemma3 (hL : Layered H d) {v w : Fin n} (hdw : d w = d v) (hvw : v < w) :
    code H d v < code H d w ∧ ∀ x, H.Adj v x → d x ≠ d v → code H d x < code H d w := by
  have hkw : v.val < key H d w := lt_key (Fin.lt_def.1 hvw) fun x hx hdx =>
    Fin.lt_def.1 (lower_lt_child hL hdw.symm hvw hx hdx)
  refine ⟨code_lt_of_key_lt (lt_of_le_of_lt (key_le_self v) hkw), fun x hx hdx => ?_⟩
  have h1 := hL.step v x hx
  have h2 := hL.step x v hx.symm
  rcases Nat.lt_or_gt_of_ne hdx with h | h
  · -- `x` is a parent of `v`
    exact code_lt_of_key_lt (lt_of_le_of_lt (key_le_child hx.symm (by omega)) hkw)
  · -- `x` is a child of `v`
    have hdx' : d x = d v + 1 := by omega
    have hxw : x < w := child_lt_upper hL hdw hvw hx hdx'
    rcases lt_trichotomy x v with h3 | h3 | h3
    · exact code_lt_of_key_lt
        (lt_of_le_of_lt (key_le_self x) (lt_trans (Fin.lt_def.1 h3) hkw))
    · exact absurd h3 (H.ne_of_adj hx).symm
    · refine code_lt_of_key_le (le_trans (key_le_self x) (le_key (Fin.lt_def.1 hxw).le ?_)) hxw
      intro x' hx' hdx''
      by_contra hlt
      have hx'x : x' < x := Fin.lt_def.2 (by omega)
      have hvx' : v < x' := lower_lt_child hL hdw.symm hvw hx' hdx''
      exact hL.nc v x x' w hx hx'.symm ⟨hvx', hx'x, hxw⟩

end Layers

/-! ## Outerplanar graphs: the colouring -/

section Estimate

variable {n : ℕ} {H : SimpleGraph (Fin n)} {d : Fin n → ℕ}

/-- The colouring of PROOF.md: `s v` in even layers and `1 - s v` in odd layers. -/
noncomputable def red (d : Fin n → ℕ) (s : Fin n → ℝ) (v : Fin n) : ℝ :=
  if Even (d v) then s v else 1 - s v

theorem overlap_same {s : Fin n → ℝ} {v z : Fin n} (h : d z = d v) :
    1 - |red d s v - red d s z| = 1 - |s v - s z| := by
  unfold red
  rw [h]
  split_ifs
  · rfl
  · rw [show 1 - s v - (1 - s z) = -(s v - s z) by ring, abs_neg]

theorem overlap_cross {s : Fin n → ℝ} {v z : Fin n} (hv1 : s v ≤ 1 / 4)
    (hz1 : s z ≤ 1 / 4) (h : d z = d v + 1 ∨ d z + 1 = d v) :
    1 - |red d s v - red d s z| = s v + s z := by
  have hpar : Even (d z) ↔ ¬Even (d v) := by
    rcases h with h | h
    · rw [h, Nat.even_add_one]
    · rw [← h, Nat.even_add_one, not_not]
  unfold red
  by_cases hev : Even (d v)
  · rw [ite_eq_left hev, ite_eq_right fun h' => hpar.1 h' hev, abs_of_nonpos (by linarith)]
    ring
  · rw [ite_eq_right hev, ite_eq_left (hpar.2 hev), abs_of_nonneg (by linarith)]
    ring

open Classical in
/-- The estimate in the proof of Theorem 1 of PROOF.md: every defect is below 2. -/
theorem defect_lt_two (hn : 0 < n) (hL : Layered H d) (s : Fin n → ℝ) (hs0 : ∀ v, 0 < s v)
    (hs1 : ∀ v, s v ≤ 1 / (4 * n))
    (hs2 : ∀ z w, code H d z < code H d w → (2 * n + 2) * s z ≤ s w) (v : Fin n) :
    (∑ z, if H.Adj v z then 1 - |red d s v - red d s z| else 0) < 2 := by
  have hn1 : (1 : ℝ) ≤ n := Nat.one_le_cast.2 hn
  have hq : ∀ z, s z ≤ 1 / 4 := fun z =>
    (hs1 z).trans (one_div_le_one_div_of_le (by norm_num) (by linarith))
  have hcross : ∀ z, H.Adj v z → d z ≠ d v → 1 - |red d s v - red d s z| = s v + s z :=
    fun z hz hdz => by
      have h1 := hL.step v z hz
      have h2 := hL.step z v hz.symm
      exact overlap_cross (hq v) (hq z) (by omega)
  have hle1 : ∀ z, 1 - |red d s v - red d s z| ≤ 1 := fun z => by
    linarith [abs_nonneg (red d s v - red d s z)]
  rcases full_or_not hL v with ⟨u, w, hu1, hu2, hu3, hw1, hw2, hw3⟩ | ⟨z0, hz0⟩
  · obtain ⟨hcv, hcx⟩ := lemma3 hL hw2 hw3
    have hK : (0 : ℝ) < 2 * n + 2 := by linarith
    obtain ⟨q, hqdef⟩ : ∃ q : ℝ, q = s w / (2 * n + 2) := ⟨_, rfl⟩
    have hKq : (2 * n + 2) * q = s w := by
      rw [hqdef]
      field_simp
    have hq0 : 0 < q := by
      rw [hqdef]
      exact div_pos (hs0 w) hK
    have hsmall : ∀ z, (2 * (n : ℝ) + 2) * s z ≤ s w → s z ≤ q := fun z hz => by
      rw [← hKq] at hz
      exact le_of_mul_le_mul_left hz hK
    have hsv : s v ≤ q := hsmall v (hs2 v w hcv)
    have hsw1 : s w ≤ 1 := (hq w).trans (by norm_num)
    have hterm : ∀ z, (if H.Adj v z then 1 - |red d s v - red d s z| else 0) ≤
        (if z = u then (1 : ℝ) else 0) + (if z = w then 1 - s w else 0) + 2 * q := by
      intro z
      have hA : (0 : ℝ) ≤ if z = u then (1 : ℝ) else 0 := by split_ifs <;> norm_num
      have hB : (0 : ℝ) ≤ if z = w then 1 - s w else 0 := by
        split_ifs
        · linarith
        · exact le_rfl
      by_cases hadj : H.Adj v z
      · rw [ite_eq_left hadj]
        by_cases hzu : z = u
        · rw [ite_eq_left hzu]
          linarith [hle1 z]
        · by_cases hzw : z = w
          · rw [ite_eq_right hzu, ite_eq_left hzw, hzw, overlap_same hw2]
            have := neg_abs_le (s v - s w)
            linarith
          · have hdz : d z ≠ d v := fun hdz => by
              rcases lt_trichotomy z v with h | h | h
              · exact hzu (lower_unique hL hadj hdz h hu1 hu2 hu3)
              · exact (H.ne_of_adj hadj).symm h
              · exact hzw (upper_unique hL hadj hdz h hw1 hw2 hw3)
            rw [hcross z hadj hdz]
            have := hsmall z (hs2 z w (hcx z hadj hdz))
            linarith
      · rw [ite_eq_right hadj]
        linarith
    refine lt_of_le_of_lt (Finset.sum_le_sum fun z _ => hterm z) ?_
    rw [Finset.sum_add_distrib, Finset.sum_add_distrib, Finset.sum_ite_eq' Finset.univ u,
      Finset.sum_ite_eq' Finset.univ w, ite_eq_left (Finset.mem_univ _),
      ite_eq_left (Finset.mem_univ _),
      Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    nlinarith
  · have hterm : ∀ z, (if H.Adj v z then 1 - |red d s v - red d s z| else 0) ≤
        (if z = z0 then (1 : ℝ) else 0) + 1 / (2 * n) := by
      intro z
      have hpos : (0 : ℝ) ≤ 1 / (2 * n) := by positivity
      have hA : (0 : ℝ) ≤ if z = z0 then (1 : ℝ) else 0 := by split_ifs <;> norm_num
      by_cases hadj : H.Adj v z
      · rw [ite_eq_left hadj]
        by_cases hdz : d z = d v
        · rw [ite_eq_left (hz0 z hadj hdz)]
          linarith [hle1 z]
        · rw [hcross z hadj hdz]
          have h1 := hs1 v
          have h2 := hs1 z
          have h3 : (1 : ℝ) / (4 * n) + 1 / (4 * n) = 1 / (2 * n) := by
            field_simp
            ring
          linarith
      · rw [ite_eq_right hadj]
        linarith
    refine lt_of_le_of_lt (Finset.sum_le_sum fun z _ => hterm z) ?_
    rw [Finset.sum_add_distrib, Finset.sum_ite_eq' Finset.univ z0, ite_eq_left (Finset.mem_univ _),
      Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    have h3 : (n : ℝ) * (1 / (2 * n)) = 1 / 2 := by
      field_simp
    rw [h3]
    norm_num

/-- The numbers `s` of PROOF.md, equation (2), with `K = 2n + 2` and the place of `v` in the
order `<<` taken as `code v`. -/
theorem exists_s (hn : 0 < n) (H : SimpleGraph (Fin n)) (d : Fin n → ℕ) :
    ∃ s : Fin n → ℝ, (∀ v, 0 < s v) ∧ (∀ v, s v ≤ 1 / (4 * n)) ∧
      ∀ z w, code H d z < code H d w → (2 * n + 2) * s z ≤ s w := by
  have hn0 : (0 : ℝ) < n := Nat.cast_pos.2 hn
  have hK1 : (1 : ℝ) ≤ 2 * n + 2 := by linarith
  have hK0 : (0 : ℝ) < 2 * n + 2 := by linarith
  have hD : (0 : ℝ) < 4 * n * (2 * n + 2) ^ (n * n) := by positivity
  refine ⟨fun v => (2 * n + 2) ^ code H d v / (4 * n * (2 * n + 2) ^ (n * n)),
    fun v => div_pos (pow_pos hK0 _) hD, fun v => ?_, fun z w h => ?_⟩
  · have hpow : ((2 : ℝ) * n + 2) ^ code H d v ≤ (2 * n + 2) ^ (n * n) :=
      pow_le_pow_right₀ hK1 (code_lt_sq v).le
    rw [div_le_div_iff₀ hD (by positivity)]
    nlinarith
  · have hpow : ((2 : ℝ) * n + 2) * (2 * n + 2) ^ code H d z ≤ (2 * n + 2) ^ code H d w := by
      rw [← pow_succ']
      exact pow_le_pow_right₀ hK1 h
    change (2 * (n : ℝ) + 2) * ((2 * n + 2) ^ code H d z / (4 * n * (2 * n + 2) ^ (n * n))) ≤
      (2 * n + 2) ^ code H d w / (4 * n * (2 * n + 2) ^ (n * n))
    rw [← mul_div_assoc]
    exact div_le_div_of_nonneg_right hpow hD.le

open Classical in
theorem exists_red (hn : 0 < n) (hL : Layered H d) :
    ∃ r : Fin n → ℝ, (∀ v, 0 ≤ r v) ∧ (∀ v, r v ≤ 1) ∧
      ∀ v, (∑ z, if H.Adj v z then 1 - |r v - r z| else 0) < 2 := by
  obtain ⟨s, hs0, hs1, hs2⟩ := exists_s hn H d
  have hn1 : (1 : ℝ) ≤ n := Nat.one_le_cast.2 hn
  have hq : ∀ z, s z ≤ 1 / 4 := fun z =>
    (hs1 z).trans (one_div_le_one_div_of_le (by norm_num) (by linarith))
  refine ⟨red d s, fun v => ?_, fun v => ?_, defect_lt_two hn hL s hs0 hs1 hs2⟩
  · unfold red
    split_ifs
    · exact (hs0 v).le
    · linarith [hq v]
  · unfold red
    split_ifs
    · linarith [hq v]
    · linarith [hs0 v]

end Estimate

/-! ## Outerplanar graphs: Theorem 1 -/

section Outerplanar

/-- In a connected graph on `Fin n` without crossing edges, the distance from the vertex `0` is
a layering. -/
theorem layered_dist {n : ℕ} (hn : 0 < n) {H : SimpleGraph (Fin n)} (hc : H.Connected)
    (hnc : ∀ a b c e : Fin n, H.Adj a b → H.Adj c e → ¬(a < c ∧ c < b ∧ b < e)) :
    Layered H fun v => H.dist ⟨0, hn⟩ v where
  nc := hnc
  step v w h := by
    have h1 := hc.dist_triangle (u := (⟨0, hn⟩ : Fin n)) (v := w) (w := v)
    rw [dist_eq_one_iff_adj.2 h.symm] at h1
    exact h1
  parent v hv := by
    obtain ⟨p, hp⟩ := hc.exists_walk_length_eq_dist v ⟨0, hn⟩
    cases p with
    | nil => exact absurd dist_self hv
    | cons h q =>
      rename_i x
      refine ⟨x, h, ?_⟩
      rw [Walk.length_cons] at hp
      have h1 := dist_le q
      have h2 := hc.dist_triangle (u := v) (v := x) (w := (⟨0, hn⟩ : Fin n))
      rw [dist_eq_one_iff_adj.2 h] at h2
      change H.dist ⟨0, hn⟩ x + 1 = H.dist ⟨0, hn⟩ v
      rw [dist_comm (u := (⟨0, hn⟩ : Fin n)) (v := x), dist_comm (u := (⟨0, hn⟩ : Fin n)) (v := v)]
      omega
  root v h := by
    have h1 := hc.dist_eq_zero_iff.1 h
    rw [← h1]

/-- Theorem 1 of PROOF.md, the first part of `Claim`. If the graph is not connected, the path
through the numbering is added to it first: this adds no crossing, makes the graph connected, and
can only make the defects larger. -/
theorem outerplanar_part (V : Type) [Fintype V] (G : SimpleGraph V) (h : Outerplanar G) :
    D G 2 < 2 := by
  classical
  obtain ⟨n, e, hnc⟩ := h
  rcases Nat.eq_zero_or_pos n with hn | hn
  · subst hn
    have : IsEmpty V := e.isEmpty
    exact D_lt_of_colouring G (ofRed (fun _ => 0) (fun _ => le_rfl) fun _ => zero_le_one) two_pos
      fun v => isEmptyElim v
  · obtain ⟨H, hH⟩ : ∃ H : SimpleGraph (Fin n), H = G.comap e.symm ⊔ pathGraph n := ⟨_, rfl⟩
    have hadj : ∀ a b : Fin n, H.Adj a b ↔
        G.Adj (e.symm a) (e.symm b) ∨ a.val + 1 = b.val ∨ b.val + 1 = a.val := fun a b => by
      rw [hH, sup_adj, comap_adj, pathGraph_adj]
    have hHnc : ∀ a b c f : Fin n, H.Adj a b → H.Adj c f → ¬(a < c ∧ c < b ∧ b < f) := by
      intro a b c f hab hcf ⟨h1, h2, h3⟩
      have h1' := Fin.lt_def.1 h1
      have h2' := Fin.lt_def.1 h2
      have h3' := Fin.lt_def.1 h3
      rcases (hadj a b).1 hab with hG1 | hP1
      · rcases (hadj c f).1 hcf with hG2 | hP2
        · refine hnc (e.symm a) (e.symm b) (e.symm c) (e.symm f) hG1 hG2 ?_
          simp only [Equiv.apply_symm_apply]
          exact ⟨h1, h2, h3⟩
        · omega
      · omega
    have hconn : H.Connected := by
      obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
      rw [hH]
      exact (connected_pathGraph_add_one k).mono le_sup_right
    obtain ⟨r, h0, h1, hr⟩ := exists_red hn (layered_dist hn hconn hHnc)
    refine D_lt_of_colouring G (ofRed (fun v => r (e v)) (fun v => h0 _) fun v => h1 _) two_pos
      fun v => ?_
    rw [defect_ofRed]
    have hov : ∀ w, 0 ≤ 1 - |r (e v) - r (e w)| := fun w => by
      have := abs_le.2 (⟨by linarith [h0 (e v), h1 (e w)], by linarith [h1 (e v), h0 (e w)]⟩ :
        -1 ≤ r (e v) - r (e w) ∧ r (e v) - r (e w) ≤ 1)
      linarith
    calc (∑ w, if G.Adj v w then 1 - |r (e v) - r (e w)| else 0)
        ≤ ∑ w, if H.Adj (e v) (e w) then 1 - |r (e v) - r (e w)| else 0 := by
          refine Finset.sum_le_sum fun w _ => ?_
          by_cases hvw : G.Adj v w
          · have hH' : H.Adj (e v) (e w) := (hadj _ _).2 (Or.inl (by simpa using hvw))
            rw [ite_eq_left hvw, ite_eq_left hH']
          · rw [ite_eq_right hvw]
            split_ifs
            · exact hov w
            · exact le_rfl
      _ = ∑ z, if H.Adj (e v) z then 1 - |r (e v) - r z| else 0 :=
          Equiv.sum_comp e fun z => if H.Adj (e v) z then 1 - |r (e v) - r z| else 0
      _ < 2 := hr (e v)

end Outerplanar

/-! ## The infimum in `D` is the least value

`D G k` is defined as an infimum. The source defines `D(G, k)` as a minimum, which exists because
"the objective function is continuous and the feasible region is a closed bounded set". This
section proves that: the infimum is attained, so `D G k` is the minimum of the source, and
`D G k < b` says that some colouring has all its defects below `b`. -/

section Attained

variable {V : Type} [Fintype V]

open Classical in
/-- The largest defect, as a function of the usages. -/
noncomputable def big (G : SimpleGraph V) (k : ℕ) (u : V → Fin k → ℝ) : ℝ :=
  ⨆ v, ∑ w, if G.Adj v w then ∑ j, min (u v j) (u w j) else 0

theorem big_usage (G : SimpleGraph V) {k : ℕ} (f : Colouring V k) :
    big G k f.usage = ⨆ v, defect G f v := rfl

theorem continuous_big (G : SimpleGraph V) (k : ℕ) : Continuous (big G k) := by
  classical
  rcases isEmpty_or_nonempty V with hV | hV
  · have h : big G k = fun _ => sSup (∅ : Set ℝ) := by
      funext u
      unfold big
      rw [iSup_of_empty']
    rw [h]
    exact continuous_const
  · have h : big G k = fun u => Finset.univ.sup' Finset.univ_nonempty
        fun v => ∑ w, if G.Adj v w then ∑ j, min (u v j) (u w j) else 0 := by
      funext u
      rw [Finset.sup'_univ_eq_ciSup]
      rfl
    rw [h]
    refine Continuous.finset_sup'_apply _ fun v _ => ?_
    refine continuous_finsetSum _ fun w _ => ?_
    split_ifs
    · exact continuous_finsetSum _ fun j _ => by fun_prop
    · exact continuous_const

/-- The usages of the colourings form a compact set. -/
theorem isCompact_usages (V : Type) (k : ℕ) :
    IsCompact {u : V → Fin k → ℝ | (∀ v j, 0 ≤ u v j) ∧ ∀ v, ∑ j, u v j = 1} := by
  have hbox : IsCompact (Set.pi Set.univ fun _ : V => Set.pi Set.univ fun _ : Fin k =>
      Set.Icc (0 : ℝ) 1) :=
    isCompact_univ_pi fun _ => isCompact_univ_pi fun _ => isCompact_Icc
  refine hbox.of_isClosed_subset ?_ ?_
  · have h1 : IsClosed {u : V → Fin k → ℝ | ∀ v j, 0 ≤ u v j} := by
      simp only [Set.ofPred_forall]
      exact isClosed_iInter fun v => isClosed_iInter fun j =>
        isClosed_le continuous_const (by fun_prop)
    have h2 : IsClosed {u : V → Fin k → ℝ | ∀ v, ∑ j, u v j = 1} := by
      simp only [Set.ofPred_forall]
      exact isClosed_iInter fun v => isClosed_eq (by fun_prop) continuous_const
    exact h1.inter h2
  · rintro u ⟨h0, h1⟩ v - j -
    refine ⟨h0 v j, ?_⟩
    rw [← h1 v]
    exact Finset.single_le_sum (fun i _ => h0 v i) (Finset.mem_univ j)

/-- The infimum in `D G k` is attained, if there is a colouring at all. -/
theorem D_attained (G : SimpleGraph V) (k : ℕ) [Nonempty (Colouring V k)] :
    ∃ f : Colouring V k, (⨆ v, defect G f v) = D G k ∧
      ∀ g : Colouring V k, (⨆ v, defect G f v) ≤ ⨆ v, defect G g v := by
  obtain ⟨f0⟩ := (inferInstance : Nonempty (Colouring V k))
  obtain ⟨u, ⟨hu0, hu1⟩, hmin⟩ := (isCompact_usages V k).exists_isMinOn
    ⟨f0.usage, f0.nonneg, f0.total⟩ (continuous_big G k).continuousOn
  have hle : ∀ g : Colouring V k, (⨆ v, defect G ⟨u, hu0, hu1⟩ v) ≤ ⨆ v, defect G g v :=
    fun g => hmin (⟨g.nonneg, g.total⟩ : g.usage ∈ {u : V → Fin k → ℝ |
      (∀ v j, 0 ≤ u v j) ∧ ∀ v, ∑ j, u v j = 1})
  refine ⟨⟨u, hu0, hu1⟩, le_antisymm (le_ciInf hle) ?_, hle⟩
  exact ciInf_le ⟨0, by
    rintro x ⟨g, rfl⟩
    exact Real.iSup_nonneg fun v => defect_nonneg G g v⟩ _

instance : Nonempty (Colouring V 2) :=
  ⟨ofRed (fun _ => 0) (fun _ => le_rfl) fun _ => zero_le_one⟩

/-- For a graph with at least one vertex, `D(G, 2) < b` says that some colouring has all its
defects below `b`. -/
theorem D_two_lt_iff [Nonempty V] (G : SimpleGraph V) (b : ℝ) :
    D G 2 < b ↔ ∃ f : Colouring V 2, ∀ v, defect G f v < b := by
  constructor
  · intro h
    obtain ⟨f, hf, -⟩ := D_attained G 2
    exact ⟨f, fun v => lt_of_le_of_lt (le_ciSup (Finite.bddAbove_range _) v) (hf ▸ h)⟩
  · rintro ⟨f, hf⟩
    obtain ⟨v⟩ := (inferInstance : Nonempty V)
    exact D_lt_of_colouring G f (lt_of_le_of_lt (defect_nonneg G f v) (hf v)) hf

end Attained

/-! ## Matrices: the defect of a cell of the rook's graph -/

section Matrices

/-- The overlap of two usages `x` and `y` of the first colour, equation (1) of PROOF.md. -/
def ov (x y : ℝ) : ℝ := 1 - |x - y|

theorem ov_le_hi (x y : ℝ) : ov x y ≤ y + (1 - x) := by
  unfold ov
  linarith [le_abs_self (x - y)]

theorem ov_le_lo (x y : ℝ) : ov x y ≤ (1 - y) + x := by
  unfold ov
  linarith [neg_abs_le (x - y)]

theorem ov_add_le (x a b : ℝ) : ov x a + ov x b ≤ 2 - (a - b) := by
  unfold ov
  linarith [neg_abs_le (x - a), le_abs_self (x - b)]

theorem ov_add_le' (x a b : ℝ) : ov x a + ov x b ≤ 2 - (b - a) := by
  unfold ov
  linarith [le_abs_self (x - a), neg_abs_le (x - b)]

variable {ι κ : Type} [Fintype ι] [Fintype κ]

/-- The defect of the cell `(i, j)` when the cell `(i', j')` of the rook's graph has usage
`M i' j'` of the first colour. Both sums run over the whole row and the whole column; the cell
itself is counted once in each, with overlap 1, hence the `- 2`. -/
def rdef (M : ι → κ → ℝ) (i : ι) (j : κ) : ℝ :=
  (∑ j', ov (M i j) (M i j')) + (∑ i', ov (M i j) (M i' j)) - 2

theorem rdef_le_hi (M : ι → κ → ℝ) (i : ι) (j : κ) :
    rdef M i j ≤ (∑ j', M i j') + (∑ i', M i' j) - 2 +
      ((Fintype.card κ : ℝ) + Fintype.card ι) * (1 - M i j) := by
  have h1 : ∑ j', ov (M i j) (M i j') ≤ ∑ j', (M i j' + (1 - M i j)) :=
    Finset.sum_le_sum fun j' _ => ov_le_hi _ _
  have h2 : ∑ i', ov (M i j) (M i' j) ≤ ∑ i', (M i' j + (1 - M i j)) :=
    Finset.sum_le_sum fun i' _ => ov_le_hi _ _
  rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul] at h1 h2
  unfold rdef
  linarith

theorem rdef_le_lo (M : ι → κ → ℝ) (i : ι) (j : κ) :
    rdef M i j ≤ ((Fintype.card κ : ℝ) - ∑ j', M i j') + ((Fintype.card ι : ℝ) - ∑ i', M i' j) - 2 +
      ((Fintype.card κ : ℝ) + Fintype.card ι) * M i j := by
  have h1 : ∑ j', ov (M i j) (M i j') ≤ ∑ j', ((1 - M i j') + M i j) :=
    Finset.sum_le_sum fun j' _ => ov_le_lo _ _
  have h2 : ∑ i', ov (M i j) (M i' j) ≤ ∑ i', ((1 - M i' j) + M i j) :=
    Finset.sum_le_sum fun i' _ => ov_le_lo _ _
  rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, Finset.sum_const, Finset.sum_const,
    Finset.card_univ, nsmul_eq_mul, nsmul_eq_mul, mul_one] at h1 h2
  unfold rdef
  linarith

theorem rdef_transpose (M : ι → κ → ℝ) (i : ι) (j : κ) :
    rdef (fun j i => M i j) j i = rdef M i j := by
  unfold rdef
  ring

theorem rdef_comp {α β : Type} [Fintype α] [Fintype β] (e₁ : α ≃ ι) (e₂ : β ≃ κ)
    (M : ι → κ → ℝ) (i : α) (j : β) :
    rdef (fun i j => M (e₁ i) (e₂ j)) i j = rdef M (e₁ i) (e₂ j) := by
  unfold rdef
  rw [Equiv.sum_comp e₂ fun j' => ov (M (e₁ i) (e₂ j)) (M (e₁ i) j'),
    Equiv.sum_comp e₁ fun i' => ov (M (e₁ i) (e₂ j)) (M i' (e₂ j))]

theorem rdef_eq_sum [DecidableEq ι] [DecidableEq κ] (M : ι → κ → ℝ) (i : ι) (j : κ) :
    rdef M i j = ∑ i', ∑ j', ((if j = j' then ov (M i j) (M i' j') else 0) +
      (if i = i' then ov (M i j) (M i' j') else 0) -
      (if i = i' then (if j = j' then (2 : ℝ) else 0) else 0)) := by
  have h1 : ∑ i', ∑ j', (if j = j' then ov (M i j) (M i' j') else 0) =
      ∑ i', ov (M i j) (M i' j) := by simp
  have h2 : ∑ i', ∑ j', (if i = i' then ov (M i j) (M i' j') else 0) =
      ∑ j', ov (M i j) (M i j') := by
    rw [Finset.sum_comm]
    simp
  have h3 : ∑ i', ∑ j', (if i = i' then (if j = j' then (2 : ℝ) else 0) else 0) = 2 := by
    rw [Finset.sum_comm]
    simp
  simp only [Finset.sum_sub_distrib, Finset.sum_add_distrib, h1, h2, h3]
  unfold rdef
  ring

/-- In the colouring of the rook's graph given by the matrix `M`, the defect of the cell `(i, j)`
is `rdef M i j`. -/
theorem defect_rook (M : ι → κ → ℝ) (h0 : ∀ p : ι × κ, 0 ≤ M p.1 p.2)
    (h1 : ∀ p : ι × κ, M p.1 p.2 ≤ 1) (i : ι) (j : κ) :
    defect (completeGraph ι □ completeGraph κ) (ofRed (fun p : ι × κ => M p.1 p.2) h0 h1) (i, j) =
      rdef M i j := by
  classical
  rw [defect_ofRed, Fintype.sum_prod_type, rdef_eq_sum]
  refine Finset.sum_congr rfl fun i' _ => Finset.sum_congr rfl fun j' _ => ?_
  simp only [boxProd_adj, completeGraph_eq_top, top_adj, ov]
  by_cases hi : i = i' <;> by_cases hj : j = j' <;> simp [hi, hj]
  norm_num

/-- Step 0: a matrix with `m` rows and `n` columns, entries in `[0, 1]` and every `rdef` below
`b` shows `D(K_m □ K_n, 2) < b`. -/
theorem D_lt_of_matrix {m n : ℕ} (hm : Fintype.card ι = m) (hn : Fintype.card κ = n)
    (M : ι → κ → ℝ) (h0 : ∀ i j, 0 ≤ M i j) (h1 : ∀ i j, M i j ≤ 1) {b : ℝ} (hb : 0 < b)
    (h : ∀ i j, rdef M i j < b) :
    D (completeGraph (Fin m) □ completeGraph (Fin n)) 2 < b := by
  let e₁ : Fin m ≃ ι := (Fintype.equivFinOfCardEq hm).symm
  let e₂ : Fin n ≃ κ := (Fintype.equivFinOfCardEq hn).symm
  refine D_lt_of_colouring _ (ofRed (fun p : Fin m × Fin n => M (e₁ p.1) (e₂ p.2))
    (fun p => h0 _ _) (fun p => h1 _ _)) hb ?_
  rintro ⟨i, j⟩
  refine lt_of_eq_of_lt (defect_rook (fun i j => M (e₁ i) (e₂ j)) _ _ i j) ?_
  rw [rdef_comp]
  exact h _ _

/-! ## Step 2: adding two rows -/

/-- The conditions on a matrix `M` that survive adding the rows `y` and `1 - y`. -/
structure Good (y : κ → ℝ) (M : ι → κ → ℝ) : Prop where
  nonneg : ∀ i j, 0 ≤ M i j
  le_one : ∀ i j, M i j ≤ 1
  rdef_lt : ∀ i j, rdef M i j < ((Fintype.card ι : ℝ) + Fintype.card κ) / 2 - 1
  col : ∀ j, |∑ i, M i j - (Fintype.card ι : ℝ) / 2| < 3 / 2
  col_one : ∀ j, y j = 1 → |∑ i, M i j - (Fintype.card ι : ℝ) / 2| < 1 / 2

/-- The matrix `M` with the two further rows `y` and `1 - y`. -/
def addRows (y : κ → ℝ) (M : ι → κ → ℝ) : ι ⊕ Bool → κ → ℝ :=
  Sum.elim M fun c j => cond c (y j) (1 - y j)

omit [Fintype κ] in
theorem sum_addRows (y : κ → ℝ) (M : ι → κ → ℝ) (j : κ) :
    ∑ i', addRows y M i' j = ∑ i, M i j + 1 := by
  simp only [addRows, Fintype.sum_sum_type, Fintype.sum_bool, Sum.elim_inl, Sum.elim_inr,
    Bool.cond_true, Bool.cond_false]
  ring

theorem card_addRows : (Fintype.card (ι ⊕ Bool) : ℝ) = Fintype.card ι + 2 := by
  rw [Fintype.card_sum, Fintype.card_bool]
  push_cast
  ring

theorem rdef_addRows_inl (y : κ → ℝ) (M : ι → κ → ℝ) (i : ι) (j : κ) :
    rdef (addRows y M) (Sum.inl i) j =
      rdef M i j + (ov (M i j) (y j) + ov (M i j) (1 - y j)) := by
  simp only [rdef, addRows, Fintype.sum_sum_type, Fintype.sum_bool, Sum.elim_inl, Sum.elim_inr,
    Bool.cond_true, Bool.cond_false]
  ring

theorem good_addRows {y : κ → ℝ} (hy : ∀ j, y j = 0 ∨ y j = 1)
    (hs : ∑ j, y j = ((Fintype.card κ : ℝ) + 1) / 2) {M : ι → κ → ℝ} (h : Good y M) :
    Good y (addRows y M) := by
  have hs' : ∑ j, (1 - y j) = (Fintype.card κ : ℝ) - ((Fintype.card κ : ℝ) + 1) / 2 := by
    rw [Finset.sum_sub_distrib, hs]
    simp
  have htrue : ∀ j, addRows y M (Sum.inr true) j = y j := fun j => rfl
  have hfalse : ∀ j, addRows y M (Sum.inr false) j = 1 - y j := fun j => rfl
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · rintro (i | c) j
    · exact h.nonneg i j
    · rcases hy j with hj | hj <;> cases c <;> simp [addRows, hj]
  · rintro (i | c) j
    · exact h.le_one i j
    · rcases hy j with hj | hj <;> cases c <;> simp [addRows, hj]
  · rintro (i | c) j
    · rw [rdef_addRows_inl, card_addRows]
      have h1 := h.rdef_lt i j
      have h2 : ov (M i j) (y j) + ov (M i j) (1 - y j) ≤ 1 := by
        rcases hy j with hj | hj
        · have := ov_add_le' (M i j) (y j) (1 - y j)
          rw [hj] at this ⊢
          linarith
        · have := ov_add_le (M i j) (y j) (1 - y j)
          rw [hj] at this ⊢
          linarith
      linarith
    · have hcol := sum_addRows y M j
      have hc := h.col j
      have hc1 := h.col_one j
      rw [abs_lt] at hc hc1
      have hhi := rdef_le_hi (addRows y M) (Sum.inr c) j
      have hlo := rdef_le_lo (addRows y M) (Sum.inr c) j
      rw [hcol, card_addRows] at hhi hlo
      rw [card_addRows]
      cases c
      · simp only [hfalse] at hhi hlo
        rw [hs'] at hhi hlo
        rcases hy j with hj | hj
        · rw [hj] at hhi
          linarith [hc.2]
        · rw [hj] at hlo
          linarith [(hc1 hj).1]
      · simp only [htrue] at hhi hlo
        rw [hs] at hhi hlo
        rcases hy j with hj | hj
        · rw [hj] at hlo
          linarith [hc.1]
        · rw [hj] at hhi
          linarith [(hc1 hj).2]
  · intro j
    rw [sum_addRows, card_addRows]
    have e : ∑ i, M i j + 1 - ((Fintype.card ι : ℝ) + 2) / 2 =
        ∑ i, M i j - (Fintype.card ι : ℝ) / 2 := by ring
    rw [e]
    exact h.col j
  · intro j hj
    rw [sum_addRows, card_addRows]
    have e : ∑ i, M i j + 1 - ((Fintype.card ι : ℝ) + 2) / 2 =
        ∑ i, M i j - (Fintype.card ι : ℝ) / 2 := by ring
    rw [e]
    exact h.col_one j hj

/-- A good matrix with `μ` rows gives a good matrix with `μ + 2 a` rows. -/
theorem exists_good {y : κ → ℝ} (hy : ∀ j, y j = 0 ∨ y j = 1)
    (hs : ∑ j, y j = ((Fintype.card κ : ℝ) + 1) / 2) {M₀ : ι → κ → ℝ} (h₀ : Good y M₀) (a : ℕ) :
    ∃ (ι' : Type) (_ : Fintype ι') (M : ι' → κ → ℝ),
      Fintype.card ι' = Fintype.card ι + 2 * a ∧ Good y M := by
  induction a with
  | zero => exact ⟨ι, inferInstance, M₀, by simp, h₀⟩
  | succ a ih =>
    obtain ⟨ι', _, M, hc, hM⟩ := ih
    exact ⟨ι' ⊕ Bool, inferInstance, addRows y M,
      by rw [Fintype.card_sum, hc, Fintype.card_bool]; ring, good_addRows hy hs hM⟩

end Matrices

/-! ## Step 1: the matrix with 3 rows and `5 + 2 b` columns -/

section Base

/-- The matrix with 3 rows and 5 columns. -/
noncomputable def B : Fin 3 → Fin 5 → ℝ :=
  ![![1 / 69, 1, 1 / 69, 4 / 69, 1], ![1, 1 / 69, 1, 11 / 69, 28 / 69], ![0, 0, 0, 1, 1]]

/-- The first column of each added pair of columns. -/
def colY (e : ℝ) : Fin 3 → ℝ := ![1, 1 - e, 0]

/-- The second column of each added pair of columns. -/
def colZ (e : ℝ) : Fin 3 → ℝ := ![0, e, 1]

/-- The matrix `B` followed by `b` copies of the pair of columns `colY e`, `colZ e`. -/
noncomputable def A (b : ℕ) (e : ℝ) (i : Fin 3) : Fin 5 ⊕ (Fin b × Bool) → ℝ :=
  Sum.elim (B i) fun p => cond p.2 (colY e i) (colZ e i)

/-- The 0/1 vector that marks the columns 0, 1, 2 of `B` and every column `colY`. -/
def yv (b : ℕ) : Fin 5 ⊕ (Fin b × Bool) → ℝ :=
  Sum.elim ![1, 1, 1, 0, 0] fun p => cond p.2 1 0

theorem B_mem (i : Fin 3) (j : Fin 5) : 0 ≤ B i j ∧ B i j ≤ 1 := by
  fin_cases i <;> fin_cases j <;> norm_num [B]

theorem rdef_B_le (i : Fin 3) (j : Fin 5) : rdef B i j ≤ 206 / 69 := by
  fin_cases i <;> fin_cases j <;>
    norm_num [rdef, ov, B, Fin.sum_univ_five, Fin.sum_univ_three]

theorem colY_mem {e : ℝ} (he0 : 0 < e) (he : e ≤ 1 / 1000) (i : Fin 3) :
    0 ≤ colY e i ∧ colY e i ≤ 1 := by
  fin_cases i <;> simp [colY]
  constructor <;> linarith

theorem colZ_mem {e : ℝ} (he0 : 0 < e) (he : e ≤ 1 / 1000) (i : Fin 3) :
    0 ≤ colZ e i ∧ colZ e i ≤ 1 := by
  fin_cases i <;> simp [colZ]
  constructor <;> linarith

theorem card_cols (b : ℕ) : Fintype.card (Fin 5 ⊕ (Fin b × Bool)) = 5 + 2 * b := by
  simp [Fintype.card_sum, Fintype.card_prod, mul_comm]

theorem card_cols_real (b : ℕ) : (Fintype.card (Fin 5 ⊕ (Fin b × Bool)) : ℝ) = 5 + 2 * b := by
  rw [card_cols]
  push_cast
  ring

theorem yv_mem (b : ℕ) (j : Fin 5 ⊕ (Fin b × Bool)) : yv b j = 0 ∨ yv b j = 1 := by
  rcases j with j | ⟨k, c⟩
  · fin_cases j <;> simp [yv]
  · cases c <;> simp [yv]

theorem sum_yv (b : ℕ) :
    ∑ j, yv b j = ((Fintype.card (Fin 5 ⊕ (Fin b × Bool)) : ℝ) + 1) / 2 := by
  rw [card_cols_real]
  simp only [yv, Fintype.sum_sum_type, Fintype.sum_prod_type, Fintype.sum_bool, Sum.elim_inl,
    Sum.elim_inr, Bool.cond_true, Bool.cond_false, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul, Fin.sum_univ_five]
  norm_num
  ring

theorem sum_A_row (b : ℕ) (e : ℝ) (i : Fin 3) : ∑ j, A b e i j = ∑ j, B i j + b := by
  have h : colY e i + colZ e i = 1 := by
    fin_cases i <;> simp [colY, colZ]
  simp only [A, Fintype.sum_sum_type, Fintype.sum_prod_type, Fintype.sum_bool, Sum.elim_inl,
    Sum.elim_inr, Bool.cond_true, Bool.cond_false, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul, h, mul_one]

theorem sum_A_true (b : ℕ) (e : ℝ) (k : Fin b) : ∑ i, A b e i (Sum.inr (k, true)) = 2 - e := by
  simp [A, colY, Fin.sum_univ_three]
  ring

theorem sum_A_false (b : ℕ) (e : ℝ) (k : Fin b) : ∑ i, A b e i (Sum.inr (k, false)) = 1 + e := by
  simp [A, colZ, Fin.sum_univ_three]
  ring

theorem rdef_A_inl (b : ℕ) (e : ℝ) (i : Fin 3) (j : Fin 5) :
    rdef (A b e) i (Sum.inl j) =
      rdef B i j + b * (ov (B i j) (colY e i) + ov (B i j) (colZ e i)) := by
  simp only [rdef, A, Fintype.sum_sum_type, Fintype.sum_prod_type, Fintype.sum_bool, Sum.elim_inl,
    Sum.elim_inr, Bool.cond_true, Bool.cond_false, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul]
  ring

theorem bracket_le {e : ℝ} (he0 : 0 < e) (x : ℝ) (i : Fin 3) :
    ov x (colY e i) + ov x (colZ e i) ≤ 1 + 2 * e := by
  have h1 := ov_add_le x (colY e i) (colZ e i)
  have h2 := ov_add_le' x (colY e i) (colZ e i)
  fin_cases i <;> simp [colY, colZ] at h1 h2 ⊢ <;> linarith

theorem sum_B_row (i : Fin 3) :
    (∑ j, B i j = 144 / 69 ∧ i = 0) ∨ (∑ j, B i j = 178 / 69 ∧ i = 1) ∨
      (∑ j, B i j = 2 ∧ i = 2) := by
  fin_cases i <;> norm_num [B, Fin.sum_univ_five]

theorem rdef_A_true {b : ℕ} {e : ℝ} (he0 : 0 < e) (he : e ≤ 1 / 1000) (hbe : b * e ≤ 1 / 1000)
    (i : Fin 3) (k : Fin b) : rdef (A b e) i (Sum.inr (k, true)) < 3 + b := by
  have hhi := rdef_le_hi (A b e) i (Sum.inr (k, true))
  have hlo := rdef_le_lo (A b e) i (Sum.inr (k, true))
  have hent : A b e i (Sum.inr (k, true)) = colY e i := rfl
  have h3 : (Fintype.card (Fin 3) : ℝ) = 3 := by simp
  rw [sum_A_row, sum_A_true, card_cols_real, h3, hent] at hhi hlo
  rcases sum_B_row i with ⟨hr, rfl⟩ | ⟨hr, rfl⟩ | ⟨hr, rfl⟩
  · have hv : colY e 0 = 1 := by simp [colY]
    rw [hr, hv] at hhi
    linarith
  · have hv : colY e 1 = 1 - e := by simp [colY]
    rw [hr, hv] at hhi
    nlinarith
  · have hv : colY e 2 = 0 := by simp [colY]
    rw [hr, hv] at hlo
    linarith

theorem rdef_A_false {b : ℕ} {e : ℝ} (he0 : 0 < e) (he : e ≤ 1 / 1000) (hbe : b * e ≤ 1 / 1000)
    (i : Fin 3) (k : Fin b) : rdef (A b e) i (Sum.inr (k, false)) < 3 + b := by
  have hhi := rdef_le_hi (A b e) i (Sum.inr (k, false))
  have hlo := rdef_le_lo (A b e) i (Sum.inr (k, false))
  have hent : A b e i (Sum.inr (k, false)) = colZ e i := rfl
  have h3 : (Fintype.card (Fin 3) : ℝ) = 3 := by simp
  rw [sum_A_row, sum_A_false, card_cols_real, h3, hent] at hhi hlo
  rcases sum_B_row i with ⟨hr, rfl⟩ | ⟨hr, rfl⟩ | ⟨hr, rfl⟩
  · have hv : colZ e 0 = 0 := by simp [colZ]
    rw [hr, hv] at hlo
    linarith
  · have hv : colZ e 1 = e := by simp [colZ]
    rw [hr, hv] at hlo
    nlinarith
  · have hv : colZ e 2 = 1 := by simp [colZ]
    rw [hr, hv] at hhi
    linarith

/-- Step 1: the matrix `A b e` is good when `e` is positive and small. -/
theorem good_A {b : ℕ} {e : ℝ} (he0 : 0 < e) (he : e ≤ 1 / 1000) (hbe : b * e ≤ 1 / 1000) :
    Good (yv b) (A b e) := by
  have h3 : (Fintype.card (Fin 3) : ℝ) = 3 := by simp
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · rintro i (j | ⟨k, c⟩)
    · exact (B_mem i j).1
    · cases c
      · exact (colZ_mem he0 he i).1
      · exact (colY_mem he0 he i).1
  · rintro i (j | ⟨k, c⟩)
    · exact (B_mem i j).2
    · cases c
      · exact (colZ_mem he0 he i).2
      · exact (colY_mem he0 he i).2
  · rintro i (j | ⟨k, c⟩)
    · rw [rdef_A_inl, card_cols_real, h3]
      have h1 := rdef_B_le i j
      have h2 := mul_le_mul_of_nonneg_left (bracket_le he0 (B i j) i) (Nat.cast_nonneg b)
      linarith
    · rw [card_cols_real, h3]
      cases c
      · linarith [rdef_A_false he0 he hbe i k]
      · linarith [rdef_A_true he0 he hbe i k]
  · rintro (j | ⟨k, c⟩)
    · rw [h3, abs_lt]
      fin_cases j <;> norm_num [A, B, Fin.sum_univ_three]
    · rw [h3, abs_lt]
      cases c
      · rw [sum_A_false]
        constructor <;> linarith
      · rw [sum_A_true]
        constructor <;> linarith
  · rintro (j | ⟨k, c⟩) hj
    · rw [h3, abs_lt]
      fin_cases j <;> norm_num [yv] at hj <;> norm_num [A, B, Fin.sum_univ_three]
    · rw [h3, abs_lt]
      cases c
      · norm_num [yv] at hj
      · rw [sum_A_true]
        constructor <;> linarith

end Base

/-! ## Step 3: all cases -/

theorem rook_aux (a b : ℕ) :
    D (completeGraph (Fin (3 + 2 * a)) □ completeGraph (Fin (5 + 2 * b))) 2 < 3 + a + b ∧
      D (completeGraph (Fin (5 + 2 * b)) □ completeGraph (Fin (3 + 2 * a))) 2 < 3 + a + b := by
  have hb1 : (0 : ℝ) < 1000 * ((b : ℝ) + 1) := by positivity
  have he0 : (0 : ℝ) < 1 / (1000 * ((b : ℝ) + 1)) := by positivity
  have he : 1 / (1000 * ((b : ℝ) + 1)) ≤ 1 / 1000 := by
    rw [div_le_div_iff₀ hb1 (by norm_num)]
    nlinarith [(Nat.cast_nonneg b : (0 : ℝ) ≤ b)]
  have hbe : (b : ℝ) * (1 / (1000 * ((b : ℝ) + 1))) ≤ 1 / 1000 := by
    rw [mul_one_div, div_le_div_iff₀ hb1 (by norm_num)]
    nlinarith [(Nat.cast_nonneg b : (0 : ℝ) ≤ b)]
  obtain ⟨ι, _, M, hc, hM⟩ := exists_good (yv_mem b) (sum_yv b) (good_A he0 he hbe) a
  have hι : Fintype.card ι = 3 + 2 * a := by simpa using hc
  have hκ := card_cols b
  have hbound : ∀ i j, rdef M i j < 3 + a + b := by
    intro i j
    have := hM.rdef_lt i j
    rw [hι, hκ] at this
    push_cast at this
    linarith
  have hpos : (0 : ℝ) < 3 + a + b := by positivity
  exact ⟨D_lt_of_matrix hι hκ M hM.nonneg hM.le_one hpos hbound,
    D_lt_of_matrix hκ hι (fun j i => M i j) (fun j i => hM.nonneg i j) (fun j i => hM.le_one i j)
      hpos fun j i => by rw [rdef_transpose]; exact hbound i j⟩

theorem ceil_half (c : ℕ) : (⌈((2 * c + 1 : ℕ) : ℝ) / 2⌉₊ : ℝ) = c + 1 := by
  have h : ⌈((2 * c + 1 : ℕ) : ℝ) / 2⌉₊ = c + 1 := by
    rw [Nat.ceil_eq_iff (by omega), Nat.add_sub_cancel]
    push_cast
    constructor <;> linarith
  rw [h]
  push_cast
  ring

/-- Conjecture 3(b) of the source, the second part of the frozen `Claim`. -/
theorem rook_part : ∀ m n : ℕ, 3 ≤ m → 3 ≤ n → Odd (m * n) → 9 < m * n →
    D (completeGraph (Fin m) □ completeGraph (Fin n)) 2 <
      (⌈(m : ℝ) / 2⌉₊ : ℝ) + (⌈(n : ℝ) / 2⌉₊ : ℝ) - 2 := by
  intro m n hm hn hodd h9
  obtain ⟨⟨k, rfl⟩, ⟨l, rfl⟩⟩ := Nat.odd_mul.mp hodd
  rw [ceil_half, ceil_half]
  by_cases h5 : 5 ≤ 2 * l + 1
  · obtain ⟨a, rfl⟩ : ∃ a, k = a + 1 := ⟨k - 1, by omega⟩
    obtain ⟨b, rfl⟩ : ∃ b, l = b + 2 := ⟨l - 2, by omega⟩
    have h := (rook_aux a b).1
    have e1 : 2 * (a + 1) + 1 = 3 + 2 * a := by ring
    have e2 : 2 * (b + 2) + 1 = 5 + 2 * b := by ring
    rw [e1, e2]
    push_cast
    linarith
  · have hl : l = 1 := by omega
    subst hl
    have hk : 2 ≤ k := by omega
    obtain ⟨b, rfl⟩ : ∃ b, k = b + 2 := ⟨k - 2, by omega⟩
    have h := (rook_aux 0 b).2
    have e1 : 2 * (b + 2) + 1 = 5 + 2 * b := by ring
    have e2 : 2 * 1 + 1 = 3 + 2 * 0 := by norm_num
    rw [e1, e2]
    push_cast at h ⊢
    linarith

/-! ## The claim -/

/-- The frozen statement: Theorems 1 and 2 of PROOF.md. -/
theorem fractional_defect_claim : Claim :=
  ⟨outerplanar_part, rook_part⟩

end ConjectureLab.Problems.FractionalDefectTwoColours
