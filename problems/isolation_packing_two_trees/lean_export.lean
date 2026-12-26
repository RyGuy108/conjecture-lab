/-
Prints the edges of `family m` for m = 1, 2, 3, 4, as the frozen challenge
`ConjectureLab/Challenges/IsolationPackingTwoTrees.lean` defines them, each in the direction of `FamilyEdge`.
The output is `lean_family_edges.txt`; test_problem.py compares it with the graph G_k of RATIO.md, section 1.
This file is not part of the Lean library and proves nothing. Run from the repository root:

    lake env lean problems/isolation_packing_two_trees/lean_export.lean > problems/isolation_packing_two_trees/lean_family_edges.txt
-/
import ConjectureLab.Challenges.IsolationPackingTwoTrees
open ConjectureLab.Challenges.IsolationPackingTwoTrees

instance (m : ℕ) : DecidableRel (FamilyEdge m) := fun x y => by
  unfold FamilyEdge; split <;> infer_instance

def baseName : Base → String
  | .b => "b" | .y => "y" | .z => "z"
def partName : Part → String
  | .c => "c" | .p => "p" | .q => "q" | .r => "r" | .s => "s" | .u => "u" | .v => "v"
def vname {m : ℕ} : Vtx m → String
  | .inl x => baseName x
  | .inr (i, t) => partName t ++ toString i.val

def verts (m : ℕ) : List (Vtx m) :=
  [Base.b, Base.y, Base.z].map Sum.inl ++
    (List.finRange m).flatMap fun i =>
      [Part.c, Part.p, Part.q, Part.r, Part.s, Part.u, Part.v].map fun t => Sum.inr (i, t)

def edges (m : ℕ) : List String :=
  (verts m).flatMap fun x => (verts m).filterMap fun y =>
    if FamilyEdge m x y then some (vname x ++ " " ++ vname y) else none

#eval IO.println ("M1 " ++ String.intercalate "," (edges 1))
#eval IO.println ("M2 " ++ String.intercalate "," (edges 2))
#eval IO.println ("M3 " ++ String.intercalate "," (edges 3))
#eval IO.println ("M4 " ++ String.intercalate "," (edges 4))
