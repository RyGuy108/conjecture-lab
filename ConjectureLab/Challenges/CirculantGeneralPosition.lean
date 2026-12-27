module

public import Mathlib

/-!
# Challenge: the general position number of the circulant digraphs Circ(n, {1, ..., d})

Problem record: `problems/circulant_general_position/` (STATEMENT.md, and Theorem 2 of PROOF.md).

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.CirculantGeneralPosition` and a theorem listed there must have type
exactly `Claim`.

The conjecture (U. Chandran S.V., G. Di Stefano, G. Erskine, Haritha S., E. J. Thomas, J. Tuite,
"The general position number of digraphs", arXiv:2604.15909v1, Section 3.1, the sentence after
Theorem 3.3, as written in STATEMENT.md): for `n > d ≥ 1` and `n = q d + r` with `1 ≤ r ≤ d`, the
general position number of `Circ(n, {1, ..., d})` is `max(r, ⌊d/r⌋ + 1)`.

Mathlib (v4.36.0) has no directed distance and no general position sets, so everything the
statement needs is defined here. The vertices are the integers mod `n`, Mathlib's `ZMod n`.
-/

@[expose] public section

namespace ConjectureLab.Challenges.CirculantGeneralPosition

/-- The arcs of `Circ(n, {1, ..., d})`: there is an arc from `x` to `y` when `y = x + c` in the
integers mod `n` for some `c` with `1 ≤ c ≤ d`. -/
def Arc (n d : ℕ) (x y : ZMod n) : Prop :=
  ∃ c : ℕ, 1 ≤ c ∧ c ≤ d ∧ y = x + (c : ZMod n)

/-- `Walk n d k x y`: there is a directed walk with exactly `k` arcs from `x` to `y`. -/
inductive Walk (n d : ℕ) : ℕ → ZMod n → ZMod n → Prop
  | nil (x : ZMod n) : Walk n d 0 x x
  | cons {k : ℕ} {x y z : ZMod n} (h : Arc n d x y) (w : Walk n d k y z) : Walk n d (k + 1) x z

/-- The distance from `x` to `y`: the least number of arcs of a directed walk from `x` to `y`
(and `0` if there is none, which does not happen for `n > d ≥ 1`). A walk with the least number
of arcs repeats no vertex, so this is the number of arcs of a shortest directed path. -/
noncomputable def dist (n d : ℕ) (x y : ZMod n) : ℕ :=
  sInf {k | Walk n d k x y}

/-- `w` lies on a shortest directed path from `u` to `v`: some walk from `u` to `w` followed by
some walk from `w` to `v` has `dist n d u v` arcs in all. -/
def OnShortestPath (n d : ℕ) (u w v : ZMod n) : Prop :=
  ∃ i j : ℕ, Walk n d i u w ∧ Walk n d j w v ∧ i + j = dist n d u v

/-- `S` is in general position: for distinct `u`, `v` in `S`, no shortest directed path from `u`
to `v` passes through a vertex `w` of `S` other than `u` and `v` (Definition 2.1 of the source).
Both orders of `u` and `v` are covered, since `u` and `v` range over all of `S`. -/
def IsGeneralPosition (n d : ℕ) (S : Finset (ZMod n)) : Prop :=
  ∀ u ∈ S, ∀ v ∈ S, ∀ w ∈ S, u ≠ v → w ≠ u → w ≠ v → ¬OnShortestPath n d u w v

/-- The general position number: the largest number of vertices of a set in general position. -/
noncomputable def gp (n d : ℕ) : ℕ :=
  sSup {k | ∃ S : Finset (ZMod n), IsGeneralPosition n d S ∧ S.card = k}

/-- The statement of the source's conjecture, with the residue `r` taken in `1, ..., d`
(`d / r` is the division of natural numbers, rounded down). -/
def Claim : Prop :=
  ∀ n d q r : ℕ, 1 ≤ d → d < n → n = q * d + r → 1 ≤ r → r ≤ d →
    gp n d = max r (d / r + 1)

end ConjectureLab.Challenges.CirculantGeneralPosition
