module

public import Mathlib

/-!
# Challenge: Conjecture 3 of Gómez and Gutiérrez on domination and packing is false

Problem record: `problems/isolation_packing_two_trees/` (RATIO.md, Theorem 1 of section 1, and
statement R of STATEMENT.md).

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.IsolationPackingTwoTrees` and a theorem listed there must have type
exactly `Claim`.

The conjecture (R. Gómez and J. Gutiérrez, "Domination and packing in graphs", Discrete Math. 348
(2025) 114393, Conjecture 3, as copied in RATIO.md): for any maximal outerplanar graph `G`
distinct from the sun graph, `γ(G) ≤ (3/2) ρ(G)`.

Graphs are Mathlib's `SimpleGraph`: finite or infinite, without loops and multiple edges.
Everything below that the conjecture needs is defined here, since Mathlib (v4.36.0) has no
domination number, packing number or outerplanar graph.
-/

@[expose] public section

namespace ConjectureLab.Challenges.IsolationPackingTwoTrees

/-! ## Domination and packing -/

/-- The closed neighbourhood `N[v]`: the vertex `v` and its neighbours. -/
def closedNbhd {V : Type} (G : SimpleGraph V) (v : V) : Set V :=
  insert v (G.neighborSet v)

/-- `D` is a dominating set of `G`: it meets the closed neighbourhood of every vertex, that is,
every vertex is in `D` or has a neighbour in `D`. -/
def IsDominating {V : Type} (G : SimpleGraph V) (D : Finset V) : Prop :=
  ∀ v : V, ∃ w ∈ D, w ∈ closedNbhd G v

/-- `S` is a packing of `G`: the closed neighbourhoods of two different vertices of `S` have no
common vertex. -/
def IsPacking {V : Type} (G : SimpleGraph V) (S : Finset V) : Prop :=
  ∀ u ∈ S, ∀ v ∈ S, u ≠ v → Disjoint (closedNbhd G u) (closedNbhd G v)

/-- The domination number `γ(G)`: the least size of a dominating set. (The infimum of a set of
natural numbers is its least element when the set is not empty. For a finite graph it is not
empty, since the set of all vertices is dominating.) -/
noncomputable def dominationNumber {V : Type} (G : SimpleGraph V) : ℕ :=
  sInf {n | ∃ D : Finset V, IsDominating G D ∧ D.card = n}

/-- The packing number `ρ(G)`: the largest size of a packing. (The supremum of a set of natural
numbers is its greatest element when the set is not empty and bounded. For a finite graph it is
both: the empty set is a packing, and no packing has more vertices than the graph.) -/
noncomputable def packingNumber {V : Type} (G : SimpleGraph V) : ℕ :=
  sSup {n | ∃ S : Finset V, IsPacking G S ∧ S.card = n}

/-! ## Maximal outerplanar graphs -/

/-- `MopStage G S O`: the part of `G` on the vertex set `S` is a triangulated polygon, and `O` is
the set of its outer edges (the sides of the polygon). It is built as a maximal outerplanar graph
with at least three vertices is built:

* a triangle of `G`, all three of whose edges are outer;
* a new vertex `w`, not in `S`, whose neighbours in `S` are exactly the two ends of one outer edge
  `uv`. The edge `uv` is then no longer outer, and `wu` and `wv` are. -/
inductive MopStage {V : Type} (G : SimpleGraph V) : Set V → Set (Sym2 V) → Prop
  | triangle (a b c : V) (hab : G.Adj a b) (hbc : G.Adj b c) (hac : G.Adj a c) :
      MopStage G {a, b, c} {s(a, b), s(b, c), s(a, c)}
  | ear (S : Set V) (O : Set (Sym2 V)) (u v w : V) (h : MopStage G S O) (huv : s(u, v) ∈ O)
      (hw : w ∉ S) (hadj : ∀ x ∈ S, G.Adj w x ↔ x = u ∨ x = v) :
      MopStage G (insert w S) ((O \ {s(u, v)}) ∪ {s(w, u), s(w, v)})

/-- `G` is a maximal outerplanar graph with at least three vertices: all of `G` is reached by
starting from a triangle and adding vertices on outer edges. -/
def IsMOP {V : Type} (G : SimpleGraph V) : Prop :=
  ∃ O : Set (Sym2 V), MopStage G Set.univ O

/-! ## The sun -/

/-- The sun: the triangle `0 1 2` and, for each of its sides, one more vertex joined to the two
ends of that side (`3` on `0 1`, `4` on `1 2`, `5` on `0 2`). -/
def sun : SimpleGraph (Fin 6) :=
  SimpleGraph.fromEdgeSet
    {s(0, 1), s(1, 2), s(0, 2), s(3, 0), s(3, 1), s(4, 1), s(4, 2), s(5, 0), s(5, 2)}

/-- `G` is the sun graph, up to the names of the vertices. -/
def IsSun {V : Type} (G : SimpleGraph V) : Prop :=
  Nonempty (G ≃g sun)

/-! ## The conjecture -/

/-- Conjecture 3 of Gómez and Gutiérrez: `γ(G) ≤ (3/2) ρ(G)` for every maximal outerplanar graph
`G` distinct from the sun, written as `2 γ(G) ≤ 3 ρ(G)`. -/
def Conjecture3 : Prop :=
  ∀ (V : Type) [Finite V] (G : SimpleGraph V),
    IsMOP G → ¬IsSun G → 2 * dominationNumber G ≤ 3 * packingNumber G

/-- The conjecture is false. -/
def Claim : Prop :=
  ¬Conjecture3

/-! ## The graphs of RATIO.md, section 1

`family m` has `m` blocks; the graph `G_k` of RATIO.md is `family (k - 1)`. Its vertices are
`b`, `y`, `z` and, for each `j < m`, the seven vertices `c j`, `p j`, `q j`, `r j`, `s j`, `u j`,
`v j`. Blocks are counted from `0` here and from `1` in RATIO.md: block `j` here is block
`i = j + 1` there, its six vertices are `p j, ..., v j`, and the vertex called `c'` there, which
is `c(i - 1)`, is `c j`. So the vertices `c 0, ..., c (m - 1)` are `c0, ..., c(k-2)`. -/

/-- The three vertices outside the blocks other than the `c`. -/
inductive Base
  | b | y | z

/-- The seven kinds of vertices with an index. -/
inductive Part
  | c | p | q | r | s | u | v

/-- The vertices of `family m`. -/
abbrev Vtx (m : ℕ) : Type := Base ⊕ (Fin m × Part)

/-- The edges of `family m`, each written in one direction. -/
def FamilyEdge (m : ℕ) : Vtx m → Vtx m → Prop
  -- the start: c0 b, c0 y, y b, y z, z b (the line for `c j`, `b` also holds the edges c(i) b)
  | .inr (_, .c), .inl .b => True
  | .inr (j, .c), .inl .y => j.val = 0
  | .inl .y, .inl .b => True
  | .inl .y, .inl .z => True
  | .inl .z, .inl .b => True
  -- block j: the triangle p r s, u joined to p and s, v joined to s and r, q joined to p and r
  | .inr (i, .p), .inr (j, .r) => i = j
  | .inr (i, .p), .inr (j, .s) => i = j
  | .inr (i, .r), .inr (j, .s) => i = j
  | .inr (i, .u), .inr (j, .p) => i = j
  | .inr (i, .u), .inr (j, .s) => i = j
  | .inr (i, .v), .inr (j, .s) => i = j
  | .inr (i, .v), .inr (j, .r) => i = j
  | .inr (i, .q), .inr (j, .p) => i = j
  | .inr (i, .q), .inr (j, .r) => i = j
  -- c' = c j joined to q j and p j; if block j is not the last, c (j + 1) joined to p j
  | .inr (i, .c), .inr (j, .q) => i = j
  | .inr (i, .c), .inr (j, .p) => i = j ∨ i.val = j.val + 1
  -- if block j is not the last, c (j + 1) joined to c j (and to b, first line)
  | .inr (i, .c), .inr (j, .c) => i.val = j.val + 1
  -- in the last block, p joined to b
  | .inr (j, .p), .inl .b => j.val + 1 = m
  | _, _ => False

/-- The graph with `m` blocks: two different vertices are adjacent when `FamilyEdge` joins them in
one of the two directions. -/
def family (m : ℕ) : SimpleGraph (Vtx m) :=
  SimpleGraph.fromRel (FamilyEdge m)

/-- Theorem 1 of RATIO.md, with the values of `γ` and `ρ` (which RATIO.md gets from the bounds
`γ ≥ 2k - 1`, `ρ ≤ k` and Theorem B, and the note proves directly): for every `k ≥ 2` the graph
`G_k` is a maximal outerplanar graph on `7k - 4` vertices with `ρ = k` and `γ = 2k - 1`. -/
def FamilyCase : Prop :=
  ∀ k : ℕ, 2 ≤ k →
    Nat.card (Vtx (k - 1)) = 7 * k - 4 ∧ IsMOP (family (k - 1)) ∧
      packingNumber (family (k - 1)) = k ∧ dominationNumber (family (k - 1)) = 2 * k - 1

/-- The case `k = 3`: `G_3` has 17 vertices, is maximal outerplanar, is not the sun, and has
`ρ = 3` and `γ = 5`. Since `2 · 5 > 3 · 3`, it contradicts the conjecture. -/
def SeventeenVertexCase : Prop :=
  Nat.card (Vtx 2) = 17 ∧ IsMOP (family 2) ∧ ¬IsSun (family 2) ∧
    packingNumber (family 2) = 3 ∧ dominationNumber (family 2) = 5

end ConjectureLab.Challenges.IsolationPackingTwoTrees

end
