module

public import Mathlib
public import ConjectureLab.Challenges.CirculantGeneralPosition

/-!
# The general position number of the circulant digraphs Circ(n, {1, ..., d})

Problem record: `problems/circulant_general_position/`. The definitions and `Claim` are frozen in
`ConjectureLab.Challenges.CirculantGeneralPosition`.

The proof follows PROOF.md (Lemmas 1 and 2 and Theorem 2); nothing is found by search. For a gap
`g ≥ 1` write `g = d * cq d g + rho d g` with `1 ≤ rho d g ≤ d`, so that `cq d g + 1` is the `c(g)`
and `rho d g` the `ρ(g)` of PROOF.md.

* Walks (`walk_exists_sum`, `walk_of_sum`): there is a walk with `k` arcs from `x` to `y` exactly
  when `y = x + t` for some `k ≤ t ≤ k d`.
* Lemma 1 (`dist_eq`): for `x ≠ y` the distance from `x` to `y` is `cq d g + 1`, where `g` is the
  gap `(y - x).val`.
* Betweenness (`le_of_onShortestPath`, `onShortestPath_of_eq`): with gaps `a` from `u` to `w`, `b`
  from `w` to `v` and `g` from `u` to `v`, if `w` is on a shortest path from `u` to `v` then
  `c(a) + c(b) ≤ c(g)`, and if `c(a) + c(b) = c(g)` then `w` is on a shortest path.
* Lemma 2 (`cq_add_or`, `rr_add`): in a set in general position, if going up from `x` one meets
  `y` before `z`, then `ρ(x, z) = ρ(x, y) + ρ(y, z)`.
* The sum `ρ(x, y) + ρ(y, x)` is `r` or `r + d` (`rr_add_rr`) and is the same for all pairs of a
  set in general position (`rr_pair_eq`).
* Upper bound (`card_le`): fix `x0` in the set. The values `ρ(x0, y)` are distinct. If all sums are
  `r` they lie in `1, ..., r - 1`. Otherwise all sums are `r + d`, every `ρ` is at least `r`, and
  the values `ρ(x0, y)` lie in `r, ..., d` and differ pairwise by at least `r`.
* Lower bound (`image_gp`, `multiples_gp`, `initial_gp`): the sets `{0, r, 2r, ..., ⌊d/r⌋ r}` and
  `{0, 1, ..., r - 1}` are in general position.
-/

@[expose] public section

namespace ConjectureLab.Problems.CirculantGeneralPosition

open ConjectureLab.Challenges.CirculantGeneralPosition

/-! ## The numbers `c(g) - 1` and `ρ(g)` -/

/-- `cq d g` is `c(g) - 1`, where `c(g)` is `g / d` rounded up, for `g ≥ 1`. -/
def cq (d g : ℕ) : ℕ := (g - 1) / d

/-- `rho d g` is `ρ(g)`: the residue of `g` modulo `d`, taken in `1, ..., d`. -/
def rho (d g : ℕ) : ℕ := (g - 1) % d + 1

theorem rho_pos (d g : ℕ) : 1 ≤ rho d g := Nat.le_add_left 1 _

theorem rho_le {d : ℕ} (hd : 1 ≤ d) (g : ℕ) : rho d g ≤ d := Nat.mod_lt _ hd

theorem cq_rho {d g : ℕ} (hg : 1 ≤ g) : g = d * cq d g + rho d g := by
  have h := Nat.div_add_mod (g - 1) d
  unfold cq rho
  omega

/-- The decomposition `g = d m + ρ` with `1 ≤ ρ ≤ d` is unique. -/
theorem cq_rho_unique {d g m ρ : ℕ} (h1 : 1 ≤ ρ) (h2 : ρ ≤ d) (h : g = d * m + ρ) :
    cq d g = m ∧ rho d g = ρ := by
  have hg : g - 1 = (ρ - 1) + d * m := by omega
  have hd : 0 < d := by omega
  have hlt : ρ - 1 < d := by omega
  unfold cq rho
  rw [hg, Nat.add_mul_div_left _ _ hd, Nat.add_mul_mod_self_left, Nat.div_eq_of_lt hlt,
    Nat.mod_eq_of_lt hlt]
  omega

/-- `c(g) ≤ k` when `g ≤ k d`. -/
theorem cq_succ_le {d g k : ℕ} (hg : 1 ≤ g) (h : g ≤ k * d) : cq d g + 1 ≤ k := by
  by_contra hk
  have h1 : k * d ≤ cq d g * d := Nat.mul_le_mul_right d (by omega)
  have h2 : cq d g * d = d * cq d g := Nat.mul_comm _ _
  have h3 := cq_rho (d := d) hg
  have h4 := rho_pos d g
  omega

/-- Lemma 2 of PROOF.md for numbers: either `c(a + b) = c(a) + c(b)`, or
`ρ(a + b) = ρ(a) + ρ(b)`. -/
theorem cq_add_or {d a b : ℕ} (hd : 1 ≤ d) (ha : 1 ≤ a) (hb : 1 ≤ b) :
    cq d (a + b) = cq d a + cq d b + 1 ∨ rho d (a + b) = rho d a + rho d b := by
  have ea := cq_rho (d := d) ha
  have eb := cq_rho (d := d) hb
  have ha1 := rho_pos d a
  have hb1 := rho_pos d b
  have ha2 := rho_le hd a
  have hb2 := rho_le hd b
  by_cases hρ : rho d a + rho d b ≤ d
  · right
    exact (cq_rho_unique (m := cq d a + cq d b) (by omega) hρ (by rw [Nat.mul_add]; omega)).2
  · left
    exact (cq_rho_unique (m := cq d a + cq d b + 1) (ρ := rho d a + rho d b - d) (by omega)
      (by omega) (by rw [Nat.mul_add, Nat.mul_add, Nat.mul_one]; omega)).1

/-- A number in `1, ..., 2d` that is congruent to `r` modulo `d` is `r` or `r + d`. -/
theorem residue_cases {d q r m ρ : ℕ} (hr1 : 1 ≤ r) (hrd : r ≤ d) (h1 : 1 ≤ ρ) (h2 : ρ ≤ 2 * d)
    (h : d * m + ρ = q * d + r) : ρ = r ∨ ρ = r + d := by
  have e : m * d = d * m := Nat.mul_comm _ _
  rcases lt_trichotomy m q with hlt | rfl | hgt
  · rcases Nat.lt_or_ge (m + 1) q with h' | h'
    · have h3 : (m + 2) * d ≤ q * d := Nat.mul_le_mul_right d h'
      have e' : (m + 2) * d = d * m + 2 * d := by ring
      omega
    · have hq : q = m + 1 := by omega
      subst hq
      have e' : (m + 1) * d = d * m + d := by ring
      omega
  · omega
  · have h3 : (q + 1) * d ≤ m * d := Nat.mul_le_mul_right d hgt
    have e' : (q + 1) * d = q * d + d := by ring
    omega

theorem div_lt_div_of_add_le {r a b : ℕ} (hr : 1 ≤ r) (h : a + r ≤ b) : a / r < b / r := by
  have h1 : (a + r) / r = a / r + 1 := Nat.add_div_right a hr
  have h2 : (a + r) / r ≤ b / r := Nat.div_le_div_right h
  omega

variable {n d : ℕ}

/-! ## Walks -/

/-- The arc lengths of a walk with `k` arcs sum to a number between `k` and `k d`. -/
theorem walk_exists_sum {k : ℕ} {x y : ZMod n} (h : Walk n d k x y) :
    ∃ t : ℕ, k ≤ t ∧ t ≤ k * d ∧ y = x + (t : ZMod n) := by
  induction h with
  | nil x => exact ⟨0, le_rfl, by simp, by simp⟩
  | cons ha _ ih =>
    obtain ⟨c, hc1, hcd, rfl⟩ := ha
    obtain ⟨t, ht1, ht2, rfl⟩ := ih
    refine ⟨c + t, by omega, ?_, by push_cast; ring⟩
    rw [Nat.add_mul, Nat.one_mul]
    omega

/-- Every sum between `k` and `k d` is reached by a walk with `k` arcs. -/
theorem walk_of_sum : ∀ (k t : ℕ) (x : ZMod n), k ≤ t → t ≤ k * d →
    Walk n d k x (x + (t : ZMod n))
  | 0, t, x, _, h2 => by
    have ht : t = 0 := by simpa using h2
    subst ht
    simpa using Walk.nil (n := n) (d := d) x
  | k + 1, t, x, h1, h2 => by
    rw [Nat.add_mul, Nat.one_mul] at h2
    have hd : 1 ≤ d := by
      rcases Nat.eq_zero_or_pos d with rfl | h
      · simp at h2; omega
      · exact h
    have hk : k ≤ k * d := Nat.le_mul_of_pos_right k hd
    obtain ⟨c, hc1, hcd, hct, hc3, hc4⟩ :
        ∃ c : ℕ, 1 ≤ c ∧ c ≤ d ∧ c ≤ t ∧ k ≤ t - c ∧ t - c ≤ k * d := by
      by_cases h : t ≤ k * d + 1
      · exact ⟨1, le_rfl, hd, by omega, by omega, by omega⟩
      · exact ⟨t - k * d, by omega, by omega, by omega, by omega, by omega⟩
    have e : (t : ZMod n) = (c : ZMod n) + ((t - c : ℕ) : ZMod n) := by
      rw [← Nat.cast_add]
      congr 1
      omega
    have hw := walk_of_sum k (t - c) (x + (c : ZMod n)) hc3 hc4
    rw [e, ← add_assoc]
    exact Walk.cons ⟨c, hc1, hcd, rfl⟩ hw

/-! ## Gaps in `ZMod n` -/

theorem val_sub_pos [NeZero n] {x y : ZMod n} (h : x ≠ y) : 1 ≤ (y - x).val := by
  rw [Nat.one_le_iff_ne_zero, Ne, ZMod.val_eq_zero, sub_eq_zero]
  exact fun e => h e.symm

/-- The gap from `x` up to `y` and the gap from `y` up to `x` sum to `n`. -/
theorem val_sub_add [NeZero n] {x y : ZMod n} (h : x ≠ y) : (y - x).val + (x - y).val = n := by
  have h0 : y - x ≠ 0 := sub_ne_zero.mpr h.symm
  have h1 : (x - y).val = n - (y - x).val := by
    rw [← neg_sub y x, ZMod.neg_val]
    simp [h0]
  have h2 := ZMod.val_lt (y - x)
  omega

/-- If going up from `x` one meets `y` no later than `z`, the gap from `y` to `z` is the difference
of the gaps. -/
theorem val_sub_sub [NeZero n] {x y z : ZMod n} (h : (y - x).val ≤ (z - x).val) :
    (z - y).val = (z - x).val - (y - x).val := by
  rw [← ZMod.val_sub h, sub_sub_sub_cancel_right]

/-- Cyclic rotation: if going up from `x` one meets `y` before `z`, then going up from `y` one
meets `z` before `x`. -/
theorem val_cyc [NeZero n] {x y z : ZMod n} (hxy : x ≠ y)
    (h : (y - x).val < (z - x).val) : (z - y).val < (x - y).val := by
  have h1 := val_sub_sub h.le
  have h2 := val_sub_add hxy
  have h3 := ZMod.val_lt (z - x)
  omega

/-! ## Distances (Lemma 1) and betweenness -/

theorem val_le_of_walk [NeZero n] {k : ℕ} {x y : ZMod n} (h : Walk n d k x y) :
    (y - x).val ≤ k * d := by
  obtain ⟨t, _, ht2, rfl⟩ := walk_exists_sum h
  rw [add_sub_cancel_left, ZMod.val_natCast]
  exact (Nat.mod_le _ _).trans ht2

theorem walk_cq [NeZero n] (hd : 1 ≤ d) {x y : ZMod n} (hxy : x ≠ y) :
    Walk n d (cq d (y - x).val + 1) x y := by
  have hg := val_sub_pos hxy
  have h1 := cq_rho (d := d) hg
  have h2 := rho_le hd (y - x).val
  have h3 : cq d (y - x).val ≤ (y - x).val - 1 := Nat.div_le_self _ _
  have hw := walk_of_sum (d := d) (cq d (y - x).val + 1) (y - x).val x (by omega)
    (by rw [Nat.add_mul, Nat.one_mul, Nat.mul_comm]; omega)
  rwa [ZMod.natCast_zmod_val, add_sub_cancel] at hw

/-- Lemma 1 of PROOF.md: the distance from `x` to `y ≠ x` is `c(g)` for the gap `g`. -/
theorem dist_eq [NeZero n] (hd : 1 ≤ d) {x y : ZMod n} (hxy : x ≠ y) :
    dist n d x y = cq d (y - x).val + 1 := by
  have hw := walk_cq hd hxy
  unfold ConjectureLab.Challenges.CirculantGeneralPosition.dist
  apply le_antisymm
  · exact Nat.sInf_le hw
  · exact le_csInf ⟨_, hw⟩ fun k hk => cq_succ_le (val_sub_pos hxy) (val_le_of_walk hk)

/-- If `w` is on a shortest path from `u` to `v`, then `c(a) + c(b) ≤ c(g)` for the gaps `a` from
`u` to `w`, `b` from `w` to `v` and `g` from `u` to `v`. -/
theorem le_of_onShortestPath [NeZero n] (hd : 1 ≤ d) {u w v : ZMod n} (huw : u ≠ w) (hwv : w ≠ v)
    (huv : u ≠ v) (h : OnShortestPath n d u w v) :
    cq d (w - u).val + cq d (v - w).val + 1 ≤ cq d (v - u).val := by
  obtain ⟨i, j, hi, hj, hij⟩ := h
  have h1 := cq_succ_le (val_sub_pos huw) (val_le_of_walk hi)
  have h2 := cq_succ_le (val_sub_pos hwv) (val_le_of_walk hj)
  rw [dist_eq hd huv] at hij
  omega

/-- If `c(a) + c(b) = c(g)`, then `w` is on a shortest path from `u` to `v`. -/
theorem onShortestPath_of_eq [NeZero n] (hd : 1 ≤ d) {u w v : ZMod n} (huw : u ≠ w) (hwv : w ≠ v)
    (huv : u ≠ v) (h : cq d (w - u).val + cq d (v - w).val + 1 = cq d (v - u).val) :
    OnShortestPath n d u w v :=
  ⟨_, _, walk_cq hd huw, walk_cq hd hwv, by rw [dist_eq hd huv]; omega⟩

/-! ## Sets in general position: the residues of the gaps -/

/-- `rr n d x y` is `ρ` of the gap going up from `x` to `y`. -/
def rr (n d : ℕ) (x y : ZMod n) : ℕ := rho d (y - x).val

/-- Lemma 2 of PROOF.md in a set in general position: if going up from `x` one meets `y` before
`z`, then `ρ(x, z) = ρ(x, y) + ρ(y, z)`. -/
theorem rr_add [NeZero n] (hd : 1 ≤ d) {S : Finset (ZMod n)} (hS : IsGeneralPosition n d S)
    {x y z : ZMod n} (hx : x ∈ S) (hy : y ∈ S) (hz : z ∈ S) (hxy : x ≠ y) (hxz : x ≠ z)
    (hyz : y ≠ z) (h : (y - x).val < (z - x).val) :
    rr n d x z = rr n d x y + rr n d y z := by
  have hb := val_sub_sub h.le
  have ha1 := val_sub_pos hxy
  have hb1 := val_sub_pos hyz
  have hg : (z - x).val = (y - x).val + (z - y).val := by omega
  unfold rr
  rw [hg]
  rcases cq_add_or hd ha1 hb1 with hc | hc
  · exfalso
    apply hS x hx z hz y hy hxz hxy.symm hyz
    apply onShortestPath_of_eq hd hxy hyz hxz
    rw [hg]
    omega
  · exact hc

/-- The two gaps between `x` and `y` have `ρ(x, y) + ρ(y, x)` equal to `r` or to `r + d`. -/
theorem rr_add_rr [NeZero n] {q r : ℕ} (hd : 1 ≤ d) (hn : n = q * d + r) (hr1 : 1 ≤ r)
    (hrd : r ≤ d) {x y : ZMod n} (hxy : x ≠ y) :
    rr n d x y + rr n d y x = r ∨ rr n d x y + rr n d y x = r + d := by
  have h1 := cq_rho (d := d) (val_sub_pos hxy)
  have h2 := cq_rho (d := d) (val_sub_pos hxy.symm)
  have h3 := val_sub_add hxy
  have h4 := rho_pos d (y - x).val
  have h5 := rho_pos d (x - y).val
  have h6 := rho_le hd (y - x).val
  have h7 := rho_le hd (x - y).val
  unfold rr
  exact residue_cases (q := q) (m := cq d (y - x).val + cq d (x - y).val) hr1 hrd (by omega)
    (by omega) (by rw [Nat.mul_add]; omega)

theorem rr_cycle [NeZero n] (hd : 1 ≤ d) {S : Finset (ZMod n)} (hS : IsGeneralPosition n d S)
    {x y z : ZMod n} (hx : x ∈ S) (hy : y ∈ S) (hz : z ∈ S) (hxy : x ≠ y) (hxz : x ≠ z)
    (hyz : y ≠ z) (h : (y - x).val < (z - x).val) :
    rr n d x y + rr n d y x = rr n d x z + rr n d z x ∧
      rr n d x y + rr n d y x = rr n d y z + rr n d z y := by
  have h2 : (z - y).val < (x - y).val := val_cyc hxy h
  have h3 : (x - z).val < (y - z).val := val_cyc hyz h2
  have e1 := rr_add hd hS hx hy hz hxy hxz hyz h
  have e2 := rr_add hd hS hy hz hx hyz hxy.symm hxz.symm h2
  have e3 := rr_add hd hS hz hx hy hxz.symm hyz.symm hxy h3
  omega

/-- In a set in general position, `ρ(x, y) + ρ(y, x)` is the same for all pairs. -/
theorem rr_pair_eq [NeZero n] (hd : 1 ≤ d) {S : Finset (ZMod n)} (hS : IsGeneralPosition n d S)
    {x y z : ZMod n} (hx : x ∈ S) (hy : y ∈ S) (hz : z ∈ S) (hxy : x ≠ y) (hxz : x ≠ z)
    (hyz : y ≠ z) :
    rr n d x y + rr n d y x = rr n d x z + rr n d z x ∧
      rr n d x y + rr n d y x = rr n d y z + rr n d z y := by
  have hne : (y - x).val ≠ (z - x).val := fun h =>
    hyz (sub_left_inj.mp (ZMod.val_injective n h))
  rcases Nat.lt_or_gt_of_ne hne with h | h
  · exact rr_cycle hd hS hx hy hz hxy hxz hyz h
  · have h' := rr_cycle hd hS hx hz hy hxz hxy hyz.symm h
    omega

/-- Of two further points of a set in general position, one is met first going up from `x`. -/
theorem rr_step [NeZero n] (hd : 1 ≤ d) {S : Finset (ZMod n)} (hS : IsGeneralPosition n d S)
    {x y z : ZMod n} (hx : x ∈ S) (hy : y ∈ S) (hz : z ∈ S) (hxy : x ≠ y) (hxz : x ≠ z)
    (hyz : y ≠ z) :
    rr n d x z = rr n d x y + rr n d y z ∨ rr n d x y = rr n d x z + rr n d z y := by
  have hne : (y - x).val ≠ (z - x).val := fun h =>
    hyz (sub_left_inj.mp (ZMod.val_injective n h))
  rcases Nat.lt_or_gt_of_ne hne with h | h
  · exact Or.inl (rr_add hd hS hx hy hz hxy hxz hyz h)
  · exact Or.inr (rr_add hd hS hx hz hy hxz hxy hyz.symm h)

/-! ## The upper bound -/

/-- A set in general position has at most `max r (d / r + 1)` vertices. -/
theorem card_le [NeZero n] {q r : ℕ} (hd : 1 ≤ d) (hn : n = q * d + r) (hr1 : 1 ≤ r)
    (hrd : r ≤ d) {S : Finset (ZMod n)} (hS : IsGeneralPosition n d S) :
    S.card ≤ max r (d / r + 1) := by
  rcases S.eq_empty_or_nonempty with rfl | ⟨x0, hx0⟩
  · simp
  have hcard : (S.erase x0).card + 1 = S.card := Finset.card_erase_add_one hx0
  have hmem : ∀ y ∈ S.erase x0, y ∈ S ∧ x0 ≠ y := fun y hy =>
    ⟨Finset.mem_of_mem_erase hy, (Finset.ne_of_mem_erase hy).symm⟩
  by_cases hA : ∀ y ∈ S.erase x0, rr n d x0 y + rr n d y x0 = r
  · -- Case (A): the values `ρ(x0, y)` are distinct and lie in `1, ..., r - 1`.
    have hle : (S.erase x0).card ≤ (Finset.Icc 1 (r - 1)).card := by
      apply Finset.card_le_card_of_injOn (fun y => rr n d x0 y)
      · intro y hy
        have h1 := hA y hy
        have h2 : 1 ≤ rr n d x0 y := rho_pos d _
        have h3 : 1 ≤ rr n d y x0 := rho_pos d _
        simp only [Finset.coe_Icc, Set.mem_Icc]
        omega
      · intro y hy z hz hyz
        by_contra hne
        have hyz' : rr n d x0 y = rr n d x0 z := hyz
        have h1 : 1 ≤ rr n d y z := rho_pos d _
        have h2 : 1 ≤ rr n d z y := rho_pos d _
        rcases rr_step hd hS hx0 (hmem y hy).1 (hmem z hz).1 (hmem y hy).2 (hmem z hz).2 hne
          with h | h <;> omega
    rw [Nat.card_Icc] at hle
    have hmax := le_max_left r (d / r + 1)
    omega
  · -- Case (B): all sums are `r + d`, so every `ρ` is at least `r`.
    push Not at hA
    obtain ⟨y0, hy0, hne0⟩ := hA
    have hG0 : rr n d x0 y0 + rr n d y0 x0 = r + d := by
      rcases rr_add_rr hd hn hr1 hrd (hmem y0 hy0).2 with h | h
      · exact absurd h hne0
      · exact h
    have hG : ∀ y ∈ S.erase x0, rr n d x0 y + rr n d y x0 = r + d := by
      intro y hy
      by_cases hyy : y0 = y
      · subst hyy
        exact hG0
      · have h := (rr_pair_eq hd hS hx0 (hmem y0 hy0).1 (hmem y hy).1 (hmem y0 hy0).2
          (hmem y hy).2 hyy).1
        omega
    have hge : ∀ y ∈ S.erase x0, ∀ z ∈ S.erase x0, y ≠ z → r ≤ rr n d y z := by
      intro y hy z hz hyz
      have h1 := (rr_pair_eq hd hS hx0 (hmem y hy).1 (hmem z hz).1 (hmem y hy).2
        (hmem z hz).2 hyz).2
      have h2 := hG y hy
      have h3 : rr n d z y ≤ d := rho_le hd _
      omega
    have hle : (S.erase x0).card ≤ (Finset.Icc 1 (d / r)).card := by
      apply Finset.card_le_card_of_injOn (fun y => rr n d x0 y / r)
      · intro y hy
        have h1 := hG y hy
        have h2 : rr n d y x0 ≤ d := rho_le hd _
        have h3 : rr n d x0 y ≤ d := rho_le hd _
        have h4 : r ≤ rr n d x0 y := by omega
        simp only [Finset.coe_Icc, Set.mem_Icc]
        exact ⟨(Nat.one_le_div_iff hr1).mpr h4, Nat.div_le_div_right h3⟩
      · intro y hy z hz hyz
        by_contra hne
        have hyz' : rr n d x0 y / r = rr n d x0 z / r := hyz
        rcases rr_step hd hS hx0 (hmem y hy).1 (hmem z hz).1 (hmem y hy).2 (hmem z hz).2 hne
          with h | h
        · have h1 := hge y hy z hz hne
          have h2 := div_lt_div_of_add_le hr1 (a := rr n d x0 y) (b := rr n d x0 z) (by omega)
          omega
        · have h1 := hge z hz y hy (Ne.symm hne)
          have h2 := div_lt_div_of_add_le hr1 (a := rr n d x0 z) (b := rr n d x0 y) (by omega)
          omega
    rw [Nat.card_Icc] at hle
    have hmax := le_max_right r (d / r + 1)
    omega

/-! ## The lower bound: two sets in general position -/

theorem val_natCast_sub [NeZero n] {i j : ℕ} (hj : j < n) (hij : i ≤ j) :
    ((j : ZMod n) - (i : ZMod n)).val = j - i := by
  rw [← Nat.cast_sub hij, ZMod.val_natCast, Nat.mod_eq_of_lt (by omega)]

theorem natCast_ne [NeZero n] {i j : ℕ} (hi : i < n) (hj : j < n) (h : i ≠ j) :
    (i : ZMod n) ≠ (j : ZMod n) := by
  intro e
  have h1 := congrArg ZMod.val e
  rw [ZMod.val_natCast, ZMod.val_natCast, Nat.mod_eq_of_lt hi, Nat.mod_eq_of_lt hj] at h1
  exact h h1

theorem val_natCast_sub_down [NeZero n] {i j : ℕ} (hj : j < n) (hij : i < j) :
    ((i : ZMod n) - (j : ZMod n)).val = n - (j - i) := by
  have h1 := val_natCast_sub (n := n) hj hij.le
  have h2 := val_sub_add (natCast_ne (n := n) (by omega) hj hij.ne)
  omega

/-- A set of numbers below `n` whose upward gaps are at most `d` (so that `c = 1`) and whose
downward gaps all have the same `c = M + 1` gives a set in general position: with `c(g) = 1` there
is no room for two arcs, and with `c(g) = M + 1` one of the two parts already needs `M + 1` arcs. -/
theorem image_gp [NeZero n] (hd : 1 ≤ d) (A : Finset ℕ) (M : ℕ) (hA : ∀ i ∈ A, i < n)
    (hup : ∀ i ∈ A, ∀ j ∈ A, i < j → j - i ≤ d)
    (hdown : ∀ i ∈ A, ∀ j ∈ A, i < j → cq d (n - (j - i)) = M) :
    IsGeneralPosition n d (A.image fun i : ℕ => (i : ZMod n)) ∧
      (A.image fun i : ℕ => (i : ZMod n)).card = A.card := by
  constructor
  · intro u hu v hv w hw huv hwu hwv hon
    simp only [Finset.mem_image] at hu hv hw
    obtain ⟨i, hi, rfl⟩ := hu
    obtain ⟨j, hj, rfl⟩ := hv
    obtain ⟨l, hl, rfl⟩ := hw
    have hij : i ≠ j := fun h => huv (by rw [h])
    have hli : l ≠ i := fun h => hwu (by rw [h])
    have hle := le_of_onShortestPath hd (Ne.symm hwu) hwv huv hon
    have up : ∀ a ∈ A, ∀ b ∈ A, a < b → cq d ((b : ZMod n) - (a : ZMod n)).val = 0 := by
      intro a ha b hb hab
      have h := hup a ha b hb hab
      rw [val_natCast_sub (hA b hb) hab.le]
      exact Nat.div_eq_of_lt (by omega)
    have down : ∀ a ∈ A, ∀ b ∈ A, a < b → cq d ((a : ZMod n) - (b : ZMod n)).val = M := by
      intro a ha b hb hab
      rw [val_natCast_sub_down (hA b hb) hab]
      exact hdown a ha b hb hab
    rcases Nat.lt_or_gt_of_ne hij with h | h
    · rw [up i hi j hj h] at hle
      omega
    · rw [down j hj i hi h] at hle
      rcases Nat.lt_or_gt_of_ne hli with h' | h'
      · rw [down l hl i hi h'] at hle
        omega
      · rw [down j hj l hl (by omega)] at hle
        omega
  · apply Finset.card_image_of_injOn
    intro a ha b hb hab
    by_contra hne
    exact natCast_ne (hA a (by simpa using ha)) (hA b (by simpa using hb)) hne hab

/-- The set `{0, r, 2r, ..., ⌊d/r⌋ r}` is in general position. -/
theorem multiples_gp [NeZero n] {q r : ℕ} (hd : 1 ≤ d) (hdn : d < n) (hn : n = q * d + r)
    (hr1 : 1 ≤ r) (hrd : r ≤ d) :
    ∃ S : Finset (ZMod n), IsGeneralPosition n d S ∧ S.card = d / r + 1 := by
  have hq : 1 ≤ q := by
    rcases Nat.eq_zero_or_pos q with rfl | h
    · simp at hn
      omega
    · exact h
  obtain ⟨p, rfl⟩ := Nat.exists_eq_add_of_le hq
  have hpd : (1 + p) * d = d * p + d := by ring
  have hmul : ∀ i, i < d / r + 1 → i * r ≤ d := fun i hi =>
    (Nat.mul_le_mul_right r (Nat.lt_succ_iff.mp hi)).trans (Nat.div_mul_le_self d r)
  have hA : ∀ a ∈ (Finset.range (d / r + 1)).image (fun i => i * r), a < n := by
    intro a ha
    simp only [Finset.mem_image, Finset.mem_range] at ha
    obtain ⟨i, hi, rfl⟩ := ha
    have := hmul i hi
    omega
  have hgap : ∀ a ∈ (Finset.range (d / r + 1)).image (fun i => i * r),
      ∀ b ∈ (Finset.range (d / r + 1)).image (fun i => i * r), a < b → r ≤ b - a ∧ b ≤ d := by
    intro a ha b hb hab
    simp only [Finset.mem_image, Finset.mem_range] at ha hb
    obtain ⟨i, hi, rfl⟩ := ha
    obtain ⟨j, hj, rfl⟩ := hb
    have hij : i < j := Nat.lt_of_mul_lt_mul_right hab
    have h1 : (i + 1) * r ≤ j * r := Nat.mul_le_mul_right r hij
    have h2 : (i + 1) * r = i * r + r := by ring
    have h3 := hmul j hj
    omega
  obtain ⟨h1, h2⟩ := image_gp (n := n) hd ((Finset.range (d / r + 1)).image (fun i => i * r)) p hA
    (fun a ha b hb hab => by have := hgap a ha b hb hab; omega)
    (fun a ha b hb hab => by
      have := hgap a ha b hb hab
      exact (cq_rho_unique (m := p) (ρ := d + r - (b - a)) (by omega) (by omega) (by omega)).1)
  refine ⟨_, h1, ?_⟩
  rw [h2, Finset.card_image_of_injective _ (fun a b h => Nat.eq_of_mul_eq_mul_right hr1 h),
    Finset.card_range]

/-- The set `{0, 1, ..., r - 1}` is in general position. -/
theorem initial_gp [NeZero n] {q r : ℕ} (hd : 1 ≤ d) (hdn : d < n) (hn : n = q * d + r)
    (hrd : r ≤ d) :
    ∃ S : Finset (ZMod n), IsGeneralPosition n d S ∧ S.card = r := by
  have hqd : q * d = d * q := Nat.mul_comm _ _
  obtain ⟨h1, h2⟩ := image_gp (n := n) hd (Finset.range r) q
    (fun a ha => by have := Finset.mem_range.mp ha; omega)
    (fun a ha b hb hab => by have := Finset.mem_range.mp hb; omega)
    (fun a ha b hb hab => by
      have := Finset.mem_range.mp hb
      exact (cq_rho_unique (m := q) (ρ := r - (b - a)) (by omega) (by omega) (by omega)).1)
  exact ⟨_, h1, by rw [h2, Finset.card_range]⟩

/-! ## The theorem -/

/-- Theorem 2 of PROOF.md, the conjecture of the source: for `n > d ≥ 1` and `n = q d + r` with
`1 ≤ r ≤ d`, the general position number of `Circ(n, {1, ..., d})` is `max r (d / r + 1)`. -/
theorem gp_circulant : Claim := by
  intro n d q r hd hdn hn hr1 hrd
  have : NeZero n := ⟨by omega⟩
  have hbound : ∀ k ∈ {k | ∃ S : Finset (ZMod n), IsGeneralPosition n d S ∧ S.card = k},
      k ≤ max r (d / r + 1) := by
    rintro k ⟨S, hS, rfl⟩
    exact card_le hd hn hr1 hrd hS
  have hbdd : BddAbove {k | ∃ S : Finset (ZMod n), IsGeneralPosition n d S ∧ S.card = k} :=
    ⟨_, hbound⟩
  unfold gp
  apply le_antisymm
  · exact csSup_le ⟨r, initial_gp hd hdn hn hrd⟩ hbound
  · exact max_le (le_csSup hbdd (initial_gp hd hdn hn hrd))
      (le_csSup hbdd (multiples_gp hd hdn hn hr1 hrd))

end ConjectureLab.Problems.CirculantGeneralPosition
