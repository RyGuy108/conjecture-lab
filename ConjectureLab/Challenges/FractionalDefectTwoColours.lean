module

public import Mathlib

/-!
# Challenge: two-colourings with fractional defect

Problem record: `problems/fractional_defect_two_colours/` (STATEMENT.md, and Theorems 1 and 2 of
PROOF.md).

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.FractionalDefectTwoColours` and a theorem listed there must have type
exactly `Claim`.

The source is W. Goddard, H. Xu, "Colorings with fractional defect", arXiv:1702.01442v2. Its
definitions (section 2, p. 3): "Consider a graph G and k a number of colors. For color j, let
f_j(v) be the usage of color j on vertex v. Then the defect of vertex v is given by
df(v) = sum over w in N(v) of sum over j = 1..k of min(f_j(v), f_j(w)). In general, the problem
is to minimize max_v df(v) over all colorings such that f_j(v) is nonnegative and
sum_{j=1}^k f_j(v) = 1 for all vertices v. We denote this minimum by D(G, k)". It conjectures
"D(G, 2) < 2 for any outerplanar graph G" (Conjecture 1, p. 6) and "If m >= 3, n >= 3, and mn is
odd and greater than 9, then D(K_m [] K_n, 2) < ceil(m/2) + ceil(n/2) - 2" (Conjecture 3(b),
p. 16), where `[]` is the Cartesian product.

Mathlib (v4.36.0) has simple graphs, complete graphs and the Cartesian product, but no colourings
with fractional usage, no defect and no outerplanar graphs, so these are defined here.
-/

@[expose] public section

namespace ConjectureLab.Challenges.FractionalDefectTwoColours

open SimpleGraph

variable {V : Type}

/-- A colouring of the vertices `V` with `k` colours, in the sense of the source: `usage v j` is
the usage `f_j(v)` of colour `j` on the vertex `v`. Every usage is non-negative, and the usages
on one vertex add up to 1. -/
structure Colouring (V : Type) (k : ℕ) where
  /-- `usage v j` is the usage of colour `j` on vertex `v`. -/
  usage : V → Fin k → ℝ
  nonneg : ∀ v j, 0 ≤ usage v j
  total : ∀ v, ∑ j, usage v j = 1

open Classical in
/-- The defect of the vertex `v`, equation (1) of the source: the sum, over the neighbours `w` of
`v` and the colours `j`, of the smaller of the usages of `j` on `v` and on `w`. The sum runs over
all vertices `w`, and those that are not neighbours of `v` contribute 0. -/
noncomputable def defect [Fintype V] (G : SimpleGraph V) {k : ℕ} (f : Colouring V k) (v : V) : ℝ :=
  ∑ w, if G.Adj v w then ∑ j, min (f.usage v j) (f.usage w j) else 0

/-- `D(G, k)` of the source: the largest defect of a vertex, made as small as possible over all
colourings with `k` colours. It is written as an infimum over the colourings of the supremum over
the vertices. For a finite graph with at least one vertex the supremum is the largest defect, and
the infimum is attained (the source: "the objective function is continuous and the feasible
region is a closed bounded set"), so it is the minimum of the source. Lean's conventions give the
value 0 when there is no vertex, and when `k = 0`. -/
noncomputable def D [Fintype V] (G : SimpleGraph V) (k : ℕ) : ℝ :=
  ⨅ f : Colouring V k, ⨆ v, defect G f v

/-- `G` is outerplanar, in the form "the vertices can be put on a circle so that the edges are
chords no two of which cross". `e` numbers the vertices `0, ..., n - 1` in their order round the
circle. Two chords `ab` and `cd` cross exactly when their four ends are different and alternate
round the circle, which, after exchanging the two chords or the two ends of a chord if needed, is
`e a < e c < e b < e d`. The source does not define "outerplanar"; that a graph can be drawn in
the plane with every vertex on the outer face exactly when it can be drawn in this way is a
standard fact, which is not proved here. -/
def Outerplanar (G : SimpleGraph V) : Prop :=
  ∃ (n : ℕ) (e : V ≃ Fin n),
    ∀ a b c d : V, G.Adj a b → G.Adj c d → ¬(e a < e c ∧ e c < e b ∧ e b < e d)

/-- Conjecture 1 and Conjecture 3(b) of the source.

First part: `D(G, 2) < 2` for every outerplanar graph `G` on a finite vertex set.

Second part: for `m, n ≥ 3` with `mn` odd and greater than 9, the rook's graph
`K_m □ K_n` (Mathlib's Cartesian product `□` of the complete graphs on `Fin m` and `Fin n`) has
`D(K_m □ K_n, 2) < ⌈m/2⌉ + ⌈n/2⌉ - 2`. -/
def Claim : Prop :=
  (∀ (V : Type) [Fintype V] (G : SimpleGraph V), Outerplanar G → D G 2 < 2) ∧
    (∀ m n : ℕ, 3 ≤ m → 3 ≤ n → Odd (m * n) → 9 < m * n →
      D (completeGraph (Fin m) □ completeGraph (Fin n)) 2 <
        (⌈(m : ℝ) / 2⌉₊ : ℝ) + (⌈(n : ℝ) / 2⌉₊ : ℝ) - 2)

end ConjectureLab.Challenges.FractionalDefectTwoColours
