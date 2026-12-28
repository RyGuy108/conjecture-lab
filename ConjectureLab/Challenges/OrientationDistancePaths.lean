module

public import Mathlib

/-!
# Challenge: colourings of orientation distance graphs

Problem record: `problems/orientation_distance_paths/` (STATEMENT.md, and Theorems A and B of
PROOF.md).

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.OrientationDistancePaths` and a theorem listed there must have type
exactly `Claim`.

The source is W. Goddard, K. Kanakadandi, "Orientation distance graphs revisited", Discuss. Math.
Graph Theory 27 (2007) 125-136. Its definition (p. 126): the orientation distance graph `Do(G)` of
a graph `G` "has vertex set O(G), the collection of pair-wise non-isomorphic orientations of G.
Adjacency is defined between two orientations iff the reversal of one arc in one orientation
generates (an orientation isomorphic to) the other." Its last section asks for the chromatic
number of `Do(P_m)` for even `m` (item 2) and whether an orientation that "is isomorphic to no
other orientation of G" lies on no odd cycle of `Do(G)` (item 3).

Mathlib (v4.36.0) has simple graphs, the path graph, colourings and the chromatic number, but no
orientations of a graph and no orientation distance graph, so these are defined here.
-/

@[expose] public section

namespace ConjectureLab.Challenges.OrientationDistancePaths

open SimpleGraph

variable {V : Type} {G : SimpleGraph V}

/-- `D` is an orientation of `G`, where `D u v` says that there is an arc from `u` to `v`: two
vertices are joined by an arc, in one direction or the other, exactly when they are adjacent in
`G`, and never by arcs in both directions. So every edge of `G` gets exactly one direction. -/
def IsOrientation (G : SimpleGraph V) (D : V → V → Prop) : Prop :=
  ∀ u v, ((D u v ∨ D v u) ↔ G.Adj u v) ∧ ¬(D u v ∧ D v u)

/-- The orientations of `G`, all of them: orientations that are isomorphic but have different
arcs are different elements here. -/
abbrev Orientation (G : SimpleGraph V) : Type :=
  {D : V → V → Prop // IsOrientation G D}

/-- Two orientations are isomorphic, as digraphs: some bijection of the vertices carries the arcs
of the first onto the arcs of the second. -/
def Iso (D D' : Orientation G) : Prop :=
  ∃ σ : Equiv.Perm V, ∀ u v, D.1 u v ↔ D'.1 (σ u) (σ v)

/-- `D'` comes from `D` by the reversal of one arc: the arc from `u` to `v` of `D` is replaced by
the arc from `v` to `u`, and nothing else changes. -/
def Reversal (D D' : Orientation G) : Prop :=
  ∃ u v, D.1 u v ∧ ∀ a b, D'.1 a b ↔ ((D.1 a b ∧ ¬(a = u ∧ b = v)) ∨ (a = v ∧ b = u))

/-- Being isomorphic is an equivalence relation (identity, inverse and composition of
bijections). -/
theorem iso_equivalence (G : SimpleGraph V) : Equivalence (Iso (G := G)) where
  refl D := ⟨1, fun _ _ => Iff.rfl⟩
  symm := fun ⟨σ, h⟩ => ⟨σ⁻¹, fun u v => by simpa using (h (σ⁻¹ u) (σ⁻¹ v)).symm⟩
  trans := fun ⟨σ, h⟩ ⟨τ, h'⟩ => ⟨σ.trans τ, fun u v => (h u v).trans (h' (σ u) (σ v))⟩

/-- The orientations of `G` with isomorphic ones counted as one. -/
def isoSetoid (G : SimpleGraph V) : Setoid (Orientation G) :=
  ⟨Iso, iso_equivalence G⟩

/-- The orientation distance graph `Do(G)` of the source. Its vertices are the orientations of
`G` up to isomorphism. Two different vertices are adjacent when some orientation in the one class
comes from some orientation in the other class by the reversal of one arc. (This is the source's
adjacency: the reversal of one arc in one orientation gives an orientation isomorphic to the
other; and it is Theorem 3 of the source, "any isomorphic form of one vertex and any isomorphic
form of the other vertex were adjacent". A graph has no loops, so a class is not adjacent to
itself.) -/
def Do (G : SimpleGraph V) : SimpleGraph (Quotient (isoSetoid G)) where
  Adj a b := a ≠ b ∧ ∃ D D' : Orientation G,
    Quotient.mk (isoSetoid G) D = a ∧ Quotient.mk (isoSetoid G) D' = b ∧
      (Reversal D D' ∨ Reversal D' D)
  symm := ⟨fun _ _ ⟨hne, D, D', ha, hb, h⟩ => ⟨hne.symm, D', D, hb, ha, h.symm⟩⟩
  loopless := ⟨fun _ h => h.1 rfl⟩

/-- Two statements.

First (Theorem A of PROOF.md for `k ≥ 3`): for the path with `2k` vertices, `k ≥ 3`, the
orientation distance graph has chromatic number 4. `pathGraph n` is Mathlib's path on the
vertices `0, ..., n - 1`, with `i` and `i + 1` adjacent.

Second (Theorem B of PROOF.md, which settles item 3 of the source's last section): if a finite
graph `G` has an orientation that is isomorphic to no other orientation of `G`, then `Do(G)` is
bipartite, that is, it has a proper colouring with two colours. -/
def Claim : Prop :=
  (∀ k : ℕ, 3 ≤ k → (Do (pathGraph (2 * k))).chromaticNumber = 4) ∧
    (∀ (V : Type) [Finite V] (G : SimpleGraph V),
      (∃ D : Orientation G, ∀ D' : Orientation G, Iso D D' → D' = D) → (Do G).IsBipartite)

end ConjectureLab.Challenges.OrientationDistancePaths
