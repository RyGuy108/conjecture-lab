module

public import Mathlib

/-!
# Challenge: total k-domination of the rook's graph

Problem record: `problems/rook_total_domination/` (STATEMENT.md, and Theorems A and C of
PROOF.md).

The frozen statement. Its SHA-256 is pinned in `status.toml`; proofs live in
`ConjectureLab.Problems.RookTotalDomination` and a theorem listed there must have type exactly
`Claim`.

The source is W. Carballosa, J. Wisby, "Total k-domination in Cartesian product of complete
graphs", arXiv:2001.07850v4. Its definitions (p. 1): "Let G = (V, E) be a finite undirected
graph. A set S of vertices in V is said to be total k-dominating if every vertex in V is adjacent
to at least k vertices in S. The total k-domination number, gamma_kt(G), is the minimum
cardinality of a total k-dominating set in G", and "the Cartesian product of two graphs G and H
is the graph G [] H = (V, E), such that V = {(u, v) : u in V(G), v in V(H)} and two vertices
(u_1, v_1), (u_2, v_2) are adjacent in G [] H if and only if, either the case where u_1 = u_2 and
v_1 ~ v_2 or the case where v_1 = v_2 and u_1 ~ u_2". It asks (p. 19) for "a closed formula for
gamma_kt(K_n [] K_m) for every even number k >= 2" (Open Problem 1) and for
"a closed formula for gamma_kt(K_n [] K_n), or lim gamma_kt(K_n [] K_n)/n for every odd number
k >= 3" (Open Problem 2).

The formula `f` is not the source's. It is the formula of the problem record (STATEMENT.md).

Mathlib (v4.36.0) has simple graphs, complete graphs and the Cartesian product, but no
dominating sets of graphs of any kind, so total k-dominating sets are defined here.
-/

@[expose] public section

namespace ConjectureLab.Challenges.RookTotalDomination

open SimpleGraph

variable {V : Type}

/-- The set `S` of vertices is total `k`-dominating in `G`, in the sense of the source: every
vertex `v`, whether it lies in `S` or not, is adjacent to at least `k` vertices of `S`. A vertex
is never adjacent to itself, so a vertex of `S` does not count for itself. -/
def IsTotalDominating (G : SimpleGraph V) (k : ℕ) (S : Finset V) : Prop :=
  ∀ v : V, k ≤ {w : V | w ∈ S ∧ G.Adj v w}.ncard

/-- The total `k`-domination number `gamma_kt(G)` of the source: the least number of vertices of
a total `k`-dominating set. If `G` has no total `k`-dominating set, the source does not define
it, and this is `0` by Lean's convention for the infimum of the empty set of natural numbers. -/
noncomputable def gammaT (G : SimpleGraph V) (k : ℕ) : ℕ :=
  sInf {t : ℕ | ∃ S : Finset V, S.card = t ∧ IsTotalDominating G k S}

/-- The rook's graph `K_n [] K_m` of the source: the Cartesian product of the complete graphs on
`n` and on `m` vertices. Its vertices are the cells `(i, j)` of a board with `n` rows and `m`
columns, and two different cells are adjacent exactly if they share a row or a column. -/
def rook (n m : ℕ) : SimpleGraph (Fin n × Fin m) :=
  completeGraph (Fin n) □ completeGraph (Fin m)

/-- The three conditions of the problem record on `T`, for a pair `a`, `b`: `T >= an`, `T >= bm`
and `T + a floor((T - an)/2) + b floor((T - bm)/2) >= an + bm`. The subtractions are those of
natural numbers; under the first two conditions they are the ordinary ones. -/
def Admissible (n m a b T : ℕ) : Prop :=
  a * n ≤ T ∧ b * m ≤ T ∧ a * n + b * m ≤ T + a * ((T - a * n) / 2) + b * ((T - b * m) / 2)

/-- The least `T` that satisfies the three conditions for `a` and `b = k - a`. (`T = an + bm`
satisfies them, so there is one.) -/
noncomputable def fPart (n m k a : ℕ) : ℕ :=
  sInf {T : ℕ | Admissible n m a (k - a) T}

/-- The formula `f(n, m, k)` of the problem record: the minimum of `fPart n m k a` over
`a = 0, ..., k`. -/
noncomputable def f (n m k : ℕ) : ℕ :=
  ⨅ a : Fin (k + 1), fPart n m k a

/-- The statement: Theorem A and Theorem C of PROOF.md.

* Theorem A: on every board that has a total `k`-dominating set, `gamma_kt(K_n [] K_m)` is at
  least `f(n, m, k)`.
* Theorem C: if `n >= 2`, `m >= k` and `m >= (2k + 1)n/3`, then
  `gamma_kt(K_n [] K_m) = f(n, m, k) = kn`, and there is a total `k`-dominating set with `kn`
  cells. -/
def Claim : Prop :=
  (∀ n m k : ℕ, (∃ S : Finset (Fin n × Fin m), IsTotalDominating (rook n m) k S) →
      f n m k ≤ gammaT (rook n m) k) ∧
    (∀ n m k : ℕ, 2 ≤ n → k ≤ m → (2 * k + 1) * n ≤ 3 * m →
      (∃ S : Finset (Fin n × Fin m), S.card = k * n ∧ IsTotalDominating (rook n m) k S) ∧
        gammaT (rook n m) k = k * n ∧ f n m k = k * n)

end ConjectureLab.Challenges.RookTotalDomination
