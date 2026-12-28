module

public import Mathlib
public import ConjectureLab.Challenges.TokenGameModThree

/-!
# A threshold function for the token game with one or two piles per move

Problem record: `problems/token_game_mod_three/`. The definitions and `Claim` are frozen in
`ConjectureLab.Challenges.TokenGameModThree`. The final theorem is `token_game_claim : Claim`.

A position is *regular* if it is a P-position exactly when 3 divides its number of tokens `T`.
`Thr n A` says that every position with piles of at most `n` tokens, at least three odd piles and
`T >= A` is regular; `exists_thr` proves that such an `A` exists for every `n`, which is part
(iii) of Theorem 1 of PROOF.md, and `token_game_claim` derives `Claim` from it.

* General facts: each position is of exactly one kind (`win_or_lose`, `not_win_and_lose`); what
  a move does (`step_summary`, `move_one`, `move_two`); Theorem 1 (i) and (ii) of PROOF.md
  (`lose_of_all_even`, `win_of_few_odd`).

* The step from level to level (`level_step`), which is not in PROOF.md: if all positions with
  `T - 1` and `T - 2` tokens are regular and `T > 4n`, so are those with `T` tokens.

* Piles of at most 3 tokens: `outcome` is the rule with the fifteen exceptions of Lemma 3.3 of
  Danai, Ellis and Thanatipanonda. The kernel checks on the 358 positions with at most 20 tokens
  that `outcome` is consistent with the moves (`tableCheck_true`), which gives all outcomes up to
  20 tokens (`lose_iff_outcome`); the levels 19 and 20 are regular, and `level_step` gives
  `thr_three : Thr 3 19`. PROOF.md computes up to 54 tokens here.

* The step from layer to layer (`layer_step`, Lemma 1 of PROOF.md with its cases (a) to (e)),
  with one change: in the layers `j >= 5` the cost is 3 for every `n`, because for odd `n` such
  a position has at least five odd piles and cases (c) and (d) do not occur. With cost 6 in the
  layers 1 to 4 this gives `thr_succ` for every `n >= 4` with no computation; PROOF.md computes
  up to 96 tokens for `n = 5`.
-/

@[expose] public section

namespace ConjectureLab.Problems.TokenGameModThree

open ConjectureLab.Challenges.TokenGameModThree

/-! ## Outcome classes -/

section Outcome

theorem lose_iff {p : Multiset ℕ} : Lose p ↔ ∀ q, Step p q → Win q :=
  ⟨fun h => by cases h with | intro h => exact h, Lose.intro⟩

theorem win_iff {p : Multiset ℕ} : Win p ↔ ∃ q, Step p q ∧ Lose q :=
  ⟨fun h => by cases h with | intro hs hl => exact ⟨_, hs, hl⟩, fun ⟨_, hs, hl⟩ => Win.intro hs hl⟩

/-- Every move lowers the number of tokens. -/
theorem step_sum_lt {p q : Multiset ℕ} (h : Step p q) : q.sum < p.sum := by
  rcases h with ⟨s, r, rfl, rfl⟩ | ⟨s, s', r, rfl, rfl⟩ <;> simp only [Multiset.sum_cons] <;> omega

/-- Induction on the number of tokens. -/
theorem sum_induction {P : Multiset ℕ → Prop}
    (h : ∀ p, (∀ q : Multiset ℕ, q.sum < p.sum → P q) → P p) (p : Multiset ℕ) : P p :=
  (measure (Multiset.sum (M := ℕ))).wf.induction p h

/-- Each position is an N-position or a P-position. -/
theorem win_or_lose (p : Multiset ℕ) : Win p ∨ Lose p := by
  induction p using sum_induction with
  | h p ih =>
    by_cases hex : ∃ q, Step p q ∧ Lose q
    · exact Or.inl (win_iff.mpr hex)
    · refine Or.inr (Lose.intro fun q hq => ?_)
      rcases ih q (step_sum_lt hq) with hw | hl
      · exact hw
      · exact absurd ⟨q, hq, hl⟩ hex

/-- No position is both. -/
theorem not_win_and_lose (p : Multiset ℕ) : ¬(Win p ∧ Lose p) := by
  induction p using sum_induction with
  | h p ih =>
    rintro ⟨hw, hl⟩
    obtain ⟨q, hq, hlq⟩ := win_iff.mp hw
    exact ih q (step_sum_lt hq) ⟨lose_iff.mp hl q hq, hlq⟩

theorem win_of_not_lose {p : Multiset ℕ} (h : ¬Lose p) : Win p :=
  (win_or_lose p).resolve_right h

theorem not_lose_of_win {p : Multiset ℕ} (h : Win p) : ¬Lose p :=
  fun hl => not_win_and_lose p ⟨h, hl⟩

/-- A position follows the rule if it is a P-position exactly when 3 divides the number of
tokens. -/
def Regular (p : Multiset ℕ) : Prop := Lose p ↔ 3 ∣ p.sum

theorem regular_of_lose {p : Multiset ℕ} (hl : Lose p) (h : p.sum % 3 = 0) : Regular p :=
  ⟨fun _ => Nat.dvd_of_mod_eq_zero h, fun _ => hl⟩

theorem regular_of_win {p : Multiset ℕ} (hw : Win p) (h : p.sum % 3 ≠ 0) : Regular p :=
  ⟨fun hl => absurd hl (not_lose_of_win hw), fun hd => absurd (Nat.mod_eq_zero_of_dvd hd) h⟩

theorem Regular.lose {p : Multiset ℕ} (hr : Regular p) (h : p.sum % 3 = 0) : Lose p :=
  hr.mpr (Nat.dvd_of_mod_eq_zero h)

theorem Regular.win {p : Multiset ℕ} (hr : Regular p) (h : p.sum % 3 ≠ 0) : Win p :=
  win_of_not_lose fun hl => h (Nat.mod_eq_zero_of_dvd (hr.mp hl))

end Outcome

/-! ## The number of odd piles, and what a move does -/

section Moves

/-- The number of odd piles. -/
def odd (p : Multiset ℕ) : ℕ := p.countP fun x => x % 2 = 1

/-- What a move does: the piles stay at most `n`, the number of piles of size `n` does not grow,
and either one token goes and the number of odd piles changes by one, or two tokens go and the
number of odd piles changes by 0 or 2. -/
theorem step_summary {p q : Multiset ℕ} {n : ℕ} (h : Step p q) (hb : ∀ x ∈ p, x ≤ n) :
    (∀ x ∈ q, x ≤ n) ∧ q.count n ≤ p.count n ∧
      ((p.sum = q.sum + 1 ∧ (odd q + 1 = odd p ∨ odd q = odd p + 1)) ∨
        (p.sum = q.sum + 2 ∧ (odd q + 2 = odd p ∨ odd q = odd p ∨ odd q = odd p + 2))) := by
  rcases h with ⟨s, r, rfl, rfl⟩ | ⟨s, s', r, rfl, rfl⟩
  · simp only [Multiset.mem_cons, forall_eq_or_imp] at hb ⊢
    simp only [odd, Multiset.sum_cons, Multiset.countP_cons, Multiset.count_cons]
    refine ⟨⟨by omega, hb.2⟩, by split_ifs <;> omega, ?_⟩
    split_ifs <;> omega
  · simp only [Multiset.mem_cons, forall_eq_or_imp] at hb ⊢
    simp only [odd, Multiset.sum_cons, Multiset.countP_cons, Multiset.count_cons]
    refine ⟨⟨by omega, by omega, hb.2.2⟩, by split_ifs <;> omega, ?_⟩
    split_ifs <;> omega

/-- A pile of size `n` is odd if `n` is. -/
theorem count_le_odd {n : ℕ} (hn : n % 2 = 1) (p : Multiset ℕ) : p.count n ≤ odd p := by
  induction p using Multiset.induction_on with
  | empty => simp [odd]
  | cons a p ih =>
    simp only [odd, Multiset.countP_cons, Multiset.count_cons] at ih ⊢
    split_ifs <;> omega

/-- The piles of size `n` hold `n` tokens each. -/
theorem count_mul_le_sum (n : ℕ) (p : Multiset ℕ) : n * p.count n ≤ p.sum := by
  induction p using Multiset.induction_on with
  | empty => simp
  | cons a p ih =>
    simp only [Multiset.sum_cons, Multiset.count_cons]
    split_ifs with h
    · subst h
      rw [mul_add, mul_one]
      omega
    · rw [add_zero]
      omega

/-- If no pile is even and not empty, the odd piles hold all tokens. -/
theorem sum_le_of_no_even {n : ℕ} {p : Multiset ℕ} (hb : ∀ x ∈ p, x ≤ n)
    (he : ∀ x ∈ p, x % 2 = 1 ∨ x = 0) : p.sum ≤ n * odd p := by
  induction p using Multiset.induction_on with
  | empty => simp [odd]
  | cons a p ih =>
    simp only [Multiset.mem_cons, forall_eq_or_imp] at hb he
    have := ih hb.2 he.2
    simp only [odd, Multiset.sum_cons, Multiset.countP_cons] at this ⊢
    split_ifs with h
    · rw [mul_add, mul_one]
      omega
    · have h0 : a = 0 := he.1.resolve_left h
      rw [add_zero]
      omega

/-- If the tokens are more than `n` times the number of odd piles, some pile is even and not
empty. -/
theorem exists_even {n : ℕ} {p : Multiset ℕ} (hb : ∀ x ∈ p, x ≤ n) (h : n * odd p < p.sum) :
    ∃ x ∈ p, x % 2 = 0 ∧ x ≠ 0 := by
  by_contra hne
  push Not at hne
  refine absurd (sum_le_of_no_even hb fun x hx => ?_) (not_le.mpr h)
  by_cases h0 : x = 0
  · exact Or.inr h0
  · have := hne x hx
    omega

/-- One token from a pile `a` of the position. The number of piles of size `n` falls by one if
`a = n`, and does not change if `a` is neither `n` nor `n + 1`. -/
theorem move_one {p : Multiset ℕ} {a : ℕ} (ha : a ∈ p) (h0 : a ≠ 0) (n : ℕ) :
    ∃ q, Step p q ∧ q.sum + 1 = p.sum ∧ odd q + 2 * (a % 2) = odd p + 1 ∧
      (a = n → q.count n + 1 = p.count n) ∧ (a ≠ n → a ≠ n + 1 → q.count n = p.count n) := by
  obtain ⟨r, rfl⟩ := Multiset.exists_cons_of_mem ha
  obtain ⟨s, rfl⟩ : ∃ s, a = s + 1 := ⟨a - 1, by omega⟩
  refine ⟨s ::ₘ r, Or.inl ⟨s, r, rfl, rfl⟩, ?_⟩
  simp only [odd, Multiset.sum_cons, Multiset.countP_cons, Multiset.count_cons]
  refine ⟨by omega, by split_ifs <;> omega, fun h => ?_, fun h h' => ?_⟩ <;> split_ifs <;> omega

/-- One token from each of two different piles `a` and `b` of the position `a ::ₘ r`. The number
of piles of size `n` falls if `a = n` and `b` is at most `n`. -/
theorem move_two {r : Multiset ℕ} {a b : ℕ} (hb : b ∈ r) (ha0 : a ≠ 0) (hb0 : b ≠ 0) (n : ℕ) :
    ∃ q, Step (a ::ₘ r) q ∧ q.sum + 2 = (a ::ₘ r).sum ∧
      odd q + 2 * (a % 2) + 2 * (b % 2) = odd (a ::ₘ r) + 2 ∧
      (a = n → b ≤ n → q.count n < (a ::ₘ r).count n) := by
  obtain ⟨r', rfl⟩ := Multiset.exists_cons_of_mem hb
  obtain ⟨s, rfl⟩ : ∃ s, a = s + 1 := ⟨a - 1, by omega⟩
  obtain ⟨s', rfl⟩ : ∃ s', b = s' + 1 := ⟨b - 1, by omega⟩
  refine ⟨s ::ₘ s' ::ₘ r', Or.inr ⟨s, s', r', rfl, rfl⟩, ?_⟩
  simp only [odd, Multiset.sum_cons, Multiset.countP_cons, Multiset.count_cons]
  refine ⟨by omega, by split_ifs <;> omega, fun h h' => ?_⟩
  split_ifs <;> omega

/-- A position with an odd pile: that pile and the rest. -/
theorem exists_odd_cons {p : Multiset ℕ} (h : 1 ≤ odd p) :
    ∃ (a : ℕ) (r : Multiset ℕ), p = a ::ₘ r ∧ a % 2 = 1 := by
  obtain ⟨a, ha, ha1⟩ := Multiset.countP_pos.mp h
  obtain ⟨r, rfl⟩ := Multiset.exists_cons_of_mem ha
  exact ⟨a, r, rfl, ha1⟩

end Moves

/-! ## Few odd piles (Theorem 1 (i) and (ii) of PROOF.md) -/

section FewOdd

/-- Theorem 1 (i): if no pile is odd, the position is a P-position. -/
theorem lose_of_all_even (p : Multiset ℕ) (h : odd p = 0) : Lose p := by
  induction p using sum_induction with
  | h p ih =>
    refine Lose.intro fun q hq => ?_
    have hev : ∀ x ∈ p, x % 2 = 0 := by
      intro x hx
      have := (Multiset.countP_eq_zero.mp h) x hx
      omega
    rcases hq with ⟨s, r, rfl, rfl⟩ | ⟨s, s', r, rfl, rfl⟩
    · simp only [Multiset.mem_cons, forall_eq_or_imp] at hev
      obtain ⟨t, rfl⟩ : ∃ t, s = t + 1 := ⟨s - 1, by omega⟩
      refine Win.intro (Or.inl ⟨t, r, rfl, rfl⟩) (ih _ ?_ ?_)
      · simp only [Multiset.sum_cons]
        omega
      · simp only [odd, Multiset.countP_cons] at h ⊢
        split_ifs at h ⊢ <;> omega
    · simp only [Multiset.mem_cons, forall_eq_or_imp] at hev
      obtain ⟨t, rfl⟩ : ∃ t, s = t + 1 := ⟨s - 1, by omega⟩
      obtain ⟨t', rfl⟩ : ∃ t', s' = t' + 1 := ⟨s' - 1, by omega⟩
      refine Win.intro (Or.inr ⟨t, t', r, rfl, rfl⟩) (ih _ ?_ ?_)
      · simp only [Multiset.sum_cons]
        omega
      · simp only [odd, Multiset.countP_cons] at h ⊢
        split_ifs at h ⊢ <;> omega

/-- Theorem 1 (ii): with one or two odd piles the position is an N-position. -/
theorem win_of_few_odd (p : Multiset ℕ) (h1 : 1 ≤ odd p) (h2 : odd p ≤ 2) : Win p := by
  obtain ⟨a, r, rfl, ha⟩ := exists_odd_cons h1
  by_cases hr : odd r = 0
  · obtain ⟨q, hq, -, hodd, -⟩ := move_one (Multiset.mem_cons_self a r) (by omega) 0
    refine Win.intro hq (lose_of_all_even q ?_)
    simp only [odd, Multiset.countP_cons] at hodd hr ⊢
    split_ifs at hodd
    omega
  · obtain ⟨b, r', rfl, hb⟩ := exists_odd_cons (Nat.one_le_iff_ne_zero.mpr hr)
    obtain ⟨q, hq, -, hodd, -⟩ := move_two (Multiset.mem_cons_self b r') (a := a)
      (by omega) (by omega) 0
    refine Win.intro hq (lose_of_all_even q ?_)
    simp only [odd, Multiset.countP_cons] at hodd h2 ⊢
    split_ifs at hodd h2
    omega

/-- If 3 divides the number of tokens, there are at least three odd piles, and every option with
at least three odd piles is an N-position, then the position is a P-position. -/
theorem lose_of_options {p : Multiset ℕ} (ho : 3 ≤ odd p)
    (h : ∀ q, Step p q → 3 ≤ odd q → Win q) : Lose p := by
  refine Lose.intro fun q hq => ?_
  by_cases h3 : 3 ≤ odd q
  · exact h q hq h3
  · obtain ⟨-, -, hs⟩ := step_summary (n := p.sum) hq fun x hx => Multiset.le_sum_of_mem hx
    exact win_of_few_odd q (by omega) (by omega)

end FewOdd

/-! ## The step from level to level -/

section Levels

/-- If every position with piles of at most `n` tokens, at least three odd piles and `T - 1` or
`T - 2` tokens is regular, and `T > 4n`, then so is every such position with `T` tokens. -/
theorem level_step {n T : ℕ} (hT : 4 * n < T)
    (h : ∀ q : Multiset ℕ, (∀ x ∈ q, x ≤ n) → 3 ≤ odd q → (q.sum + 1 = T ∨ q.sum + 2 = T) →
      Regular q)
    {p : Multiset ℕ} (hb : ∀ x ∈ p, x ≤ n) (ho : 3 ≤ odd p) (hs : p.sum = T) : Regular p := by
  have key : ∀ q, Step p q → 3 ≤ odd q → Regular q := fun q hq ho' => by
    obtain ⟨hbq, -, hsq⟩ := step_summary hq hb
    exact h q hbq ho' (by omega)
  have hmod : p.sum % 3 = 0 ∨ p.sum % 3 = 1 ∨ p.sum % 3 = 2 := by omega
  rcases hmod with h0 | h1 | h2
  · -- every option has one or two odd piles, or is regular with `T - 1` or `T - 2` tokens
    refine regular_of_lose (lose_of_options ho fun q hq ho' => (key q hq ho').win ?_) h0
    obtain ⟨-, -, hsq⟩ := step_summary hq hb
    omega
  · -- one token, from an odd pile if there are four, and from an even pile otherwise
    obtain ⟨q, hq, hsum, hodd⟩ : ∃ q, Step p q ∧ q.sum + 1 = p.sum ∧ 3 ≤ odd q := by
      by_cases h4 : 4 ≤ odd p
      · obtain ⟨a, ha, ha1⟩ := Multiset.countP_pos.mp (show 0 < odd p by omega)
        obtain ⟨q, hq, hsum, hodd, -⟩ := move_one ha (by omega) 0
        exact ⟨q, hq, hsum, by omega⟩
      · have hmul : n * odd p ≤ n * 3 := Nat.mul_le_mul_left n (by omega)
        obtain ⟨x, hx, hx0, hxn⟩ := exists_even hb (by omega)
        obtain ⟨q, hq, hsum, hodd, -⟩ := move_one hx hxn 0
        exact ⟨q, hq, hsum, by omega⟩
    exact regular_of_win (Win.intro hq ((key q hq hodd).lose (by omega))) (by omega)
  · -- two tokens, from two odd piles if there are five, else from an odd and an even pile
    obtain ⟨q, hq, hsum, hodd⟩ : ∃ q, Step p q ∧ q.sum + 2 = p.sum ∧ 3 ≤ odd q := by
      obtain ⟨a, r, rfl, ha⟩ := exists_odd_cons (by omega : 1 ≤ odd p)
      obtain ⟨b, hbr, hb0, hpar⟩ : ∃ b ∈ r, b ≠ 0 ∧ 3 + 2 * (b % 2) ≤ odd (a ::ₘ r) := by
        by_cases h5 : 5 ≤ odd (a ::ₘ r)
        · have hr : 0 < odd r := by
            simp only [odd, Multiset.countP_cons] at h5 ⊢
            split_ifs at h5
            omega
          obtain ⟨b, hbr, hb1⟩ := Multiset.countP_pos.mp hr
          exact ⟨b, hbr, by omega, by omega⟩
        · have hmul : n * odd (a ::ₘ r) ≤ n * 4 := Nat.mul_le_mul_left n (by omega)
          obtain ⟨x, hx, hx0, hxn⟩ := exists_even hb (by omega)
          rcases Multiset.mem_cons.mp hx with rfl | hxr
          · omega
          · exact ⟨x, hxr, hxn, by omega⟩
      obtain ⟨q, hq, hsum, hodd, -⟩ := move_two hbr (a := a) (by omega) hb0 0
      exact ⟨q, hq, hsum, by omega⟩
    exact regular_of_win (Win.intro hq ((key q hq hodd).lose (by omega))) (by omega)

/-- `Thr n A`: every position with piles of at most `n` tokens, at least three odd piles and at
least `A` tokens is regular. -/
def Thr (n A : ℕ) : Prop :=
  ∀ p : Multiset ℕ, (∀ x ∈ p, x ≤ n) → 3 ≤ odd p → A ≤ p.sum → Regular p

end Levels

/-! ## Piles of at most three tokens -/

section UpToThree

/-- The fifteen positions with piles of at most 3 tokens and at least three odd piles that are
not regular, as the numbers of piles of sizes 1, 2 and 3. They are the exceptions of Lemma 3.3
of Danai, Ellis and Thanatipanonda (arXiv:2605.23213v1). -/
def exceptions : List (ℕ × ℕ × ℕ) :=
  [(0, 0, 4), (0, 0, 5), (0, 1, 3), (0, 2, 3), (1, 0, 2), (1, 0, 5), (1, 1, 2), (1, 1, 3),
    (1, 1, 4), (1, 1, 5), (2, 0, 1), (2, 2, 3), (3, 0, 1), (3, 0, 2), (3, 0, 5)]

/-- The outcome with `a`, `b`, `c` piles of sizes 1, 2, 3: `true` for a P-position. -/
def outcome (a b c : ℕ) : Bool :=
  if a + c = 0 then true
  else if a + c ≤ 2 then false
  else ((a + 2 * b) % 3 == 0) != exceptions.any fun e => e.1 == a && e.2.1 == b && e.2.2 == c

/-- Of `a`, `b`, `c`, the number of piles of size `s + 1`, for `s < 3`. -/
def sel (a b c s : ℕ) : ℕ := if s = 0 then a else if s = 1 then b else c

/-- The number of piles of size `i` after a pile of size `s + 1` lost a token, if it was `x`. -/
def dec (s i x : ℕ) : ℕ := if i = s + 1 then x - 1 else if i = s then x + 1 else x

/-- Whether some move leads to a position that `g` marks: one token from a pile of size `s + 1`,
or also one from another pile of size `s' + 1`. -/
def someOption (g : ℕ → ℕ → ℕ → Bool) (a b c : ℕ) : Bool :=
  (List.range 3).any fun s => decide (1 ≤ sel a b c s) &&
    (g (dec s 1 a) (dec s 2 b) (dec s 3 c) ||
      (List.range 3).any fun s' => decide (1 + (if s = s' then 1 else 0) ≤ sel a b c s') &&
        g (dec s' 1 (dec s 1 a)) (dec s' 2 (dec s 2 b)) (dec s' 3 (dec s 3 c)))

/-- The finite check, on the 358 positions with at most 20 tokens: `outcome` marks a position
exactly if no move leads to a marked position, and with 19 or 20 tokens and at least three odd
piles it marks exactly the positions whose number of tokens is divisible by 3. -/
def tableCheck : Bool :=
  (List.range 21).all fun a => (List.range 11).all fun b => (List.range 7).all fun c =>
    decide (20 < a + 2 * b + 3 * c) ||
      ((outcome a b c == !someOption outcome a b c) &&
        (decide (a + 2 * b + 3 * c < 19) || decide (a + c < 3) ||
          (outcome a b c == decide ((a + 2 * b + 3 * c) % 3 = 0))))

theorem tableCheck_true : tableCheck = true := by decide +kernel

theorem table {a b c : ℕ} (h : a + 2 * b + 3 * c ≤ 20) :
    outcome a b c = !someOption outcome a b c ∧
      (19 ≤ a + 2 * b + 3 * c → 3 ≤ a + c →
        (outcome a b c = true ↔ (a + 2 * b + 3 * c) % 3 = 0)) := by
  have hc := tableCheck_true
  simp only [tableCheck, List.all_eq_true, List.mem_range, Bool.or_eq_true, Bool.and_eq_true,
    decide_eq_true_eq, beq_iff_eq] at hc
  rcases hc a (by omega) b (by omega) c (by omega) with h' | ⟨h1, h2⟩
  · omega
  · refine ⟨h1, fun h19 h3 => ?_⟩
    rcases h2 with (h2 | h2) | h2
    · omega
    · omega
    · rw [h2, decide_eq_true_eq]

theorem sel_count (p : Multiset ℕ) {s : ℕ} (hs : s < 3) :
    sel (p.count 1) (p.count 2) (p.count 3) s = p.count (s + 1) := by
  interval_cases s <;> rfl

theorem count_one (s i : ℕ) (r : Multiset ℕ) :
    (s ::ₘ r).count i = dec s i (((s + 1) ::ₘ r).count i) := by
  simp only [dec, Multiset.count_cons]
  split_ifs <;> omega

theorem count_two (s s' i : ℕ) (r : Multiset ℕ) :
    (s ::ₘ s' ::ₘ r).count i =
      dec s' i (dec s i (((s + 1) ::ₘ (s' + 1) ::ₘ r).count i)) := by
  simp only [dec, Multiset.count_cons]
  split_ifs <;> omega

/-- A move to a marked position shows in the numbers of piles. -/
theorem someOption_of_step {g : ℕ → ℕ → ℕ → Bool} {p q : Multiset ℕ} (hb : ∀ x ∈ p, x ≤ 3)
    (h : Step p q) (hg : g (q.count 1) (q.count 2) (q.count 3) = true) :
    someOption g (p.count 1) (p.count 2) (p.count 3) = true := by
  simp only [someOption, List.any_eq_true, List.mem_range, Bool.and_eq_true, Bool.or_eq_true,
    decide_eq_true_eq]
  rcases h with ⟨s, r, rfl, rfl⟩ | ⟨s, s', r, rfl, rfl⟩
  · have hs : s < 3 := by
      have := hb (s + 1) (Multiset.mem_cons_self _ _)
      omega
    refine ⟨s, hs, ?_, Or.inl ?_⟩
    · rw [sel_count _ hs]
      simp
    · rw [← count_one, ← count_one, ← count_one]
      exact hg
  · have hs : s < 3 := by
      have := hb (s + 1) (Multiset.mem_cons_self _ _)
      omega
    have hs' : s' < 3 := by
      have := hb (s' + 1) (by simp)
      omega
    refine ⟨s, hs, ?_, Or.inr ⟨s', hs', ?_, ?_⟩⟩
    · rw [sel_count _ hs]
      simp
    · rw [sel_count _ hs']
      simp only [Multiset.count_cons]
      split_ifs <;> omega
    · rw [← count_two, ← count_two, ← count_two]
      exact hg

/-- What shows in the numbers of piles is a move. -/
theorem step_of_someOption {g : ℕ → ℕ → ℕ → Bool} {p : Multiset ℕ}
    (h : someOption g (p.count 1) (p.count 2) (p.count 3) = true) :
    ∃ q, Step p q ∧ g (q.count 1) (q.count 2) (q.count 3) = true := by
  simp only [someOption, List.any_eq_true, List.mem_range, Bool.and_eq_true, Bool.or_eq_true,
    decide_eq_true_eq] at h
  obtain ⟨s, hs, h1, h⟩ := h
  rw [sel_count _ hs] at h1
  obtain ⟨r, rfl⟩ := Multiset.exists_cons_of_mem (Multiset.one_le_count_iff_mem.mp h1)
  rcases h with h | ⟨s', hs', h2, h⟩
  · refine ⟨s ::ₘ r, Or.inl ⟨s, r, rfl, rfl⟩, ?_⟩
    rw [count_one s 1, count_one s 2, count_one s 3]
    exact h
  · rw [sel_count _ hs'] at h2
    have h3 : 1 ≤ r.count (s' + 1) := by
      simp only [Multiset.count_cons] at h2
      split_ifs at h2 <;> omega
    obtain ⟨r', rfl⟩ := Multiset.exists_cons_of_mem (Multiset.one_le_count_iff_mem.mp h3)
    refine ⟨s ::ₘ s' ::ₘ r', Or.inr ⟨s, s', r', rfl, rfl⟩, ?_⟩
    rw [count_two s s' 1, count_two s s' 2, count_two s s' 3]
    exact h

/-- With piles of at most 3 tokens, the numbers of piles of sizes 1, 2, 3 give the number of
tokens and the number of odd piles. -/
theorem counts_spec {p : Multiset ℕ} (hb : ∀ x ∈ p, x ≤ 3) :
    p.sum = p.count 1 + 2 * p.count 2 + 3 * p.count 3 ∧ odd p = p.count 1 + p.count 3 := by
  induction p using Multiset.induction_on with
  | empty => simp [odd]
  | cons x p ih =>
    simp only [Multiset.mem_cons, forall_eq_or_imp] at hb
    obtain ⟨h1, h2⟩ := ih hb.2
    have hx := hb.1
    simp only [odd] at h2 ⊢
    interval_cases x <;> simp <;> omega

/-- All outcomes with piles of at most 3 tokens and at most 20 tokens. -/
theorem lose_iff_outcome (p : Multiset ℕ) (hb : ∀ x ∈ p, x ≤ 3) (hs : p.sum ≤ 20) :
    Lose p ↔ outcome (p.count 1) (p.count 2) (p.count 3) = true := by
  induction p using sum_induction with
  | h p ih =>
    have hsum := (counts_spec hb).1
    have htab := (table (a := p.count 1) (b := p.count 2) (c := p.count 3) (by omega)).1
    constructor
    · intro hl
      by_contra hne
      have hopt : someOption outcome (p.count 1) (p.count 2) (p.count 3) = true := by
        rw [htab] at hne
        simpa using hne
      obtain ⟨q, hq, hg⟩ := step_of_someOption hopt
      have hlt := step_sum_lt hq
      exact not_win_and_lose q
        ⟨lose_iff.mp hl q hq, (ih q hlt (step_summary hq hb).1 (by omega)).mpr hg⟩
    · intro ho
      refine Lose.intro fun q hq => win_of_not_lose fun hlq => ?_
      have hlt := step_sum_lt hq
      have hg := (ih q hlt (step_summary hq hb).1 (by omega)).mp hlq
      rw [htab, someOption_of_step hb hq hg] at ho
      simp at ho

/-- With piles of at most 3 tokens, every position with at least three odd piles and at least 19
tokens is regular. -/
theorem thr_three : Thr 3 19 := by
  intro p hb ho hs
  induction p using sum_induction with
  | h p ih =>
    by_cases h20 : p.sum ≤ 20
    · obtain ⟨hsum, hodd⟩ := counts_spec hb
      have htab := (table (a := p.count 1) (b := p.count 2) (c := p.count 3) (by omega)).2
        (by omega) (by omega)
      unfold Regular
      rw [lose_iff_outcome p hb h20, htab, Nat.dvd_iff_mod_eq_zero, ← hsum]
    · exact level_step (n := 3) (by omega)
        (fun q hbq hoq hT => ih q (by omega) hbq hoq (by omega)) hb ho rfl

end UpToThree

/-! ## The step from layer to layer (Lemma 1 of PROOF.md) -/

section Layers

/-- In the layers below `j` (fewer than `j` piles of size `n`), every position with at least
three odd piles and more than `t` tokens is regular. -/
def LowerRegular (n t j : ℕ) : Prop :=
  ∀ q : Multiset ℕ, (∀ x ∈ q, x ≤ n) → 3 ≤ odd q → q.count n < j → t < q.sum → Regular q

/-- Case (a): `T = 2 mod 3` and `T > t + 2` give an N-position. Take a token from a pile of
size `n` and from another pile, such that at least three odd piles remain. -/
theorem layer_a {n t : ℕ} {p : Multiset ℕ} (hn : 1 ≤ n) (ht : 4 * n ≤ t)
    (hlow : LowerRegular n t (p.count n)) (hb : ∀ x ∈ p, x ≤ n) (ho : 3 ≤ odd p)
    (hj : 1 ≤ p.count n) (hT : t + 2 < p.sum) (h3 : p.sum % 3 = 2) : Win p := by
  obtain ⟨r, rfl⟩ := Multiset.exists_cons_of_mem (Multiset.one_le_count_iff_mem.mp hj)
  obtain ⟨b, hbr, hb0, hpar⟩ :
      ∃ b ∈ r, b ≠ 0 ∧ 1 + 2 * (n % 2) + 2 * (b % 2) ≤ odd (n ::ₘ r) := by
    by_cases h5 : 5 ≤ odd (n ::ₘ r) ∨ n % 2 = 0
    · have hr : 0 < odd r := by
        simp only [odd, Multiset.countP_cons] at ho ⊢
        split_ifs at ho <;> omega
      obtain ⟨b, hbr, hb1⟩ := Multiset.countP_pos.mp hr
      exact ⟨b, hbr, by omega, by omega⟩
    · have hmul : n * odd (n ::ₘ r) ≤ n * 4 := Nat.mul_le_mul_left n (by omega)
      obtain ⟨x, hx, hx0, hxn⟩ := exists_even hb (by omega)
      rcases Multiset.mem_cons.mp hx with rfl | hxr
      · omega
      · exact ⟨x, hxr, hxn, by omega⟩
  obtain ⟨q, hq, hsum, hodd, hcount⟩ := move_two hbr (a := n) (by omega) hb0 n
  have hlt := hcount rfl (hb b (Multiset.mem_cons_of_mem hbr))
  exact Win.intro hq
    ((hlow q (step_summary hq hb).1 (by omega) hlt (by omega)).lose (by omega))

/-- Case (b): `T = 1 mod 3`, `T > t + 1`, and `n` even or at least four odd piles give an
N-position. Take a token from a pile of size `n`. -/
theorem layer_b {n t : ℕ} {p : Multiset ℕ} (hn : 1 ≤ n) (hlow : LowerRegular n t (p.count n))
    (hb : ∀ x ∈ p, x ≤ n) (ho : 3 + n % 2 ≤ odd p) (hj : 1 ≤ p.count n) (hT : t + 1 < p.sum)
    (h3 : p.sum % 3 = 1) : Win p := by
  obtain ⟨q, hq, hsum, hodd, hcount, -⟩ :=
    move_one (Multiset.one_le_count_iff_mem.mp hj) (by omega) n
  have hc := hcount rfl
  exact Win.intro hq
    ((hlow q (step_summary hq hb).1 (by omega) (by omega) (by omega)).lose (by omega))

/-- Case (c): `n` odd, `3 | T`, four odd piles and `T > t + 3` give a P-position. -/
theorem layer_c {n t : ℕ} {p : Multiset ℕ} (hn : 1 ≤ n) (ht : 4 * n ≤ t) (hodd : n % 2 = 1)
    (hlow : LowerRegular n t (p.count n)) (hb : ∀ x ∈ p, x ≤ n) (ho : odd p = 4)
    (hj : 1 ≤ p.count n) (hT : t + 3 < p.sum) (h3 : p.sum % 3 = 0) : Lose p := by
  refine lose_of_options (by omega) fun q hq ho' => ?_
  obtain ⟨hbq, hcq, hsq⟩ := step_summary hq hb
  rcases Nat.lt_or_ge (q.count n) (p.count n) with hlt | hge
  · exact (hlow q hbq ho' hlt (by omega)).win (by omega)
  · have heq : q.count n = p.count n := by omega
    have hlow' : LowerRegular n t (q.count n) := by
      rw [heq]
      exact hlow
    rcases hsq with ⟨hs, -⟩ | ⟨hs, ho2⟩
    · exact layer_a hn ht hlow' hbq ho' (by omega) (by omega) (by omega)
    · exact layer_b hn hlow' hbq (by omega) (by omega) (by omega) (by omega)

/-- Case (d): `n` odd, `T = 1 mod 3`, three odd piles and `T > t + 4` give an N-position. Take
a token from an even pile. -/
theorem layer_d {n t : ℕ} {p : Multiset ℕ} (hn : 1 ≤ n) (ht : 4 * n ≤ t) (hodd : n % 2 = 1)
    (hlow : LowerRegular n t (p.count n)) (hb : ∀ x ∈ p, x ≤ n) (ho : odd p = 3)
    (hj : 1 ≤ p.count n) (hT : t + 4 < p.sum) (h3 : p.sum % 3 = 1) : Win p := by
  obtain ⟨x, hx, hx0, hxn⟩ := exists_even hb (by rw [ho]; omega)
  obtain ⟨q, hq, hsum, hoddq, -, hcount⟩ := move_one hx hxn n
  have hxle := hb x hx
  have hc := hcount (by omega) (by omega)
  have hlow' : LowerRegular n t (q.count n) := by
    rw [hc]
    exact hlow
  exact Win.intro hq (layer_c hn ht hodd hlow' (step_summary hq hb).1 (by omega) (by omega)
    (by omega) (by omega))

/-- Lemma 1 of PROOF.md. In a layer `j >= 1`, with `t >= 4n` and the lower layers regular above
`t`, every position with at least three odd piles and more than `t + c` tokens is regular. Here
`c = 6`, or `c = 3` if the layer is at least 5. -/
theorem layer_step {n t c : ℕ} {p : Multiset ℕ} (hn : 1 ≤ n) (ht : 4 * n ≤ t)
    (hc : c = 6 ∨ (c = 3 ∧ 5 ≤ p.count n)) (hlow : LowerRegular n t (p.count n))
    (hb : ∀ x ∈ p, x ≤ n) (ho : 3 ≤ odd p) (hj : 1 ≤ p.count n) (hT : t + c < p.sum) :
    Regular p := by
  -- cases (b) and (d) together, for a position of the same layer
  have one : ∀ q : Multiset ℕ, (∀ x ∈ q, x ≤ n) → 3 ≤ odd q → q.count n = p.count n →
      t + c < q.sum + 2 → q.sum % 3 = 1 → Win q := by
    intro q hbq hoq hcq hTq h3q
    have hlow' : LowerRegular n t (q.count n) := by
      rw [hcq]
      exact hlow
    by_cases h4 : 3 + n % 2 ≤ odd q
    · exact layer_b hn hlow' hbq h4 (by omega) (by omega) h3q
    · have hodd : n % 2 = 1 := by omega
      have hle := count_le_odd hodd q
      exact layer_d hn ht hodd hlow' hbq (by omega) (by omega) (by omega) h3q
  have hmod : p.sum % 3 = 0 ∨ p.sum % 3 = 1 ∨ p.sum % 3 = 2 := by omega
  rcases hmod with h0 | h1 | h2
  · -- case (e)
    refine regular_of_lose (lose_of_options ho fun q hq ho' => ?_) h0
    obtain ⟨hbq, hcq, hsq⟩ := step_summary hq hb
    rcases Nat.lt_or_ge (q.count n) (p.count n) with hlt | hge
    · exact (hlow q hbq ho' hlt (by omega)).win (by omega)
    · have heq : q.count n = p.count n := by omega
      have hlow' : LowerRegular n t (q.count n) := by
        rw [heq]
        exact hlow
      rcases hsq with ⟨hs, -⟩ | ⟨hs, -⟩
      · exact layer_a hn ht hlow' hbq ho' (by omega) (by omega) (by omega)
      · exact one q hbq ho' heq (by omega) (by omega)
  · exact regular_of_win (one p hb ho rfl (by omega) h1) (by omega)
  · exact regular_of_win (layer_a hn ht hlow hb ho hj (by omega) h2) (by omega)

/-- Statement (1) of PROOF.md with the costs above: in layer `j` every position with at least
three odd piles and more than `B + 3j + 3 min(j, 4)` tokens is regular. -/
theorem all_layers {n B : ℕ} (hn : 1 ≤ n) (hB : 4 * n ≤ B) (h0 : LowerRegular n B 1) :
    ∀ (j : ℕ) (p : Multiset ℕ), (∀ x ∈ p, x ≤ n) → 3 ≤ odd p → p.count n = j →
      B + 3 * j + 3 * min j 4 < p.sum → Regular p := by
  intro j
  induction j using Nat.strong_induction_on with
  | _ j ih =>
    intro p hb ho hj hT
    rcases Nat.eq_zero_or_pos j with rfl | hpos
    · exact h0 p hb ho (by omega) (by omega)
    · refine layer_step (t := B + 3 * (j - 1) + 3 * min (j - 1) 4)
        (c := if j ≤ 4 then 6 else 3) hn (by omega) ?_ ?_ hb ho (by omega) ?_
      · by_cases h4 : j ≤ 4
        · exact Or.inl (by simp [h4])
        · exact Or.inr ⟨by simp [h4], by omega⟩
      · intro q hbq hoq hcq hTq
        exact ih (q.count n) (by omega) q hbq hoq rfl (by omega)
      · split_ifs <;> omega

/-- From piles of at most `n` tokens to piles of at most `n + 1` tokens, for `n >= 3`. A position
in layer `j` has at least `4j` tokens, so above `4B + 48` tokens it is above the bound of its
layer. -/
theorem thr_succ {n A : ℕ} (hn : 3 ≤ n) (h : Thr n A) :
    Thr (n + 1) (4 * max A (4 * (n + 1)) + 49) := by
  intro p hb ho hs
  have h0 : LowerRegular (n + 1) (max A (4 * (n + 1))) 1 := by
    intro q hbq hoq hcq hTq
    refine h q (fun x hx => ?_) hoq (by omega)
    have hle := hbq x hx
    have hne : x ≠ n + 1 := fun hx' => by
      rw [hx'] at hx
      have := Multiset.one_le_count_iff_mem.mpr hx
      omega
    omega
  have hmul := count_mul_le_sum (n + 1) p
  have h4 : 4 * p.count (n + 1) ≤ (n + 1) * p.count (n + 1) :=
    Nat.mul_le_mul_right _ (by omega)
  exact all_layers (by omega) (le_max_right _ _) h0 _ p hb ho rfl (by omega)

/-- Theorem 1 (iii) of PROOF.md: for every `n` there is a number above which every position
with piles of at most `n` tokens and at least three odd piles is regular. -/
theorem exists_thr (n : ℕ) : ∃ A, Thr n A := by
  rcases Nat.lt_or_ge n 3 with h | h
  · exact ⟨19, fun p hb => thr_three p fun x hx => by
      have := hb x hx
      omega⟩
  · induction n, h using Nat.le_induction with
    | base => exact ⟨19, thr_three⟩
    | succ n hn ih =>
      obtain ⟨A, hA⟩ := ih
      exact ⟨_, thr_succ hn hA⟩

end Layers

/-! ## The threshold function -/

section Threshold

/-- A strictly increasing function with `threshold A n >= A n + 3`. -/
def threshold (A : ℕ → ℕ) : ℕ → ℕ
  | 0 => A 0 + 3
  | n + 1 => threshold A n + A (n + 1) + 4

theorem threshold_ge (A : ℕ → ℕ) (n : ℕ) : A n + 3 ≤ threshold A n := by
  cases n <;> simp only [threshold] <;> omega

/-- The frozen statement: a growing threshold function exists. -/
theorem token_game_claim : Claim := by
  choose A hA using exists_thr
  refine ⟨threshold A, strictMono_nat_of_lt_succ fun n => ?_, ?_⟩
  · simp only [threshold]
    omega
  · intro n p hb hcount
    rcases Nat.eq_zero_or_pos n with rfl | hn
    · have hodd : odd p = 0 := Multiset.countP_eq_zero.mpr fun x hx => by
        have := hb x hx
        omega
      have hsum := sum_le_of_no_even hb fun x hx => Or.inr (by
        have := hb x hx
        omega)
      have h0 : p.sum = 0 := by omega
      exact ⟨fun _ => by simp [h0], fun _ => lose_of_all_even p hodd⟩
    · have h1 := hcount 1 le_rfl hn
      have h2 := threshold_ge A n
      have h3 := count_le_odd (n := 1) rfl p
      have h4 := count_mul_le_sum 1 p
      exact hA n p hb (by omega) (by omega)

end Threshold

end ConjectureLab.Problems.TokenGameModThree
