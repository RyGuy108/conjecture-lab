# Proofs

Reviewed for correctness by account D on another model on 2026-12-25 (RESULT.md, Review: no error found), and by no person. Before that a second agent of the authors' model family re-derived the lemmas (RESULT.md, Review). `check_lemmas.py` tests the lemmas on small cases from the definitions. Sections 0 to 4 and the text of section 5 were written by the author of this record. Section 1 (the defect identity) and
section 4 (sets of the conjectured density for every k) have an earlier source: Y. Saito's
unrefereed repository of 9 December 2026 (STATEMENT.md). The proofs below were found and written
before that source was read. Section 5 has the lower bound for all k; it too was proved earlier, by Y. Tsujimura and again by T. Bakhodirkhodzhaev
(December 2026, STATEMENT.md), which was found after this text was written. So nothing here is a new theorem. Section 6 says which steps a program checks.

## 0. Definitions

For k >= 1 the **strip** H_k has the vertices (i, x), 0 <= i < k, x in Z, the horizontal edges
(i, x)-(i, x+1), and the vertical edges (i, x)-(i+1, x) for 0 <= i < k-1 and i + x odd. Every vertex
has degree 3, except that the vertices of row 0 with x even and those of row k-1 with k-1+x odd
have lost their vertical edge. So for k >= 2 the degrees are 2 and 3, and for k = 1 all degrees are 2.
Exchanging "odd" for "even" gives an isomorphic graph (move by one column), so this is the H_k of
Gomes and Wakabayashi (arXiv:2608.01574), whose convention differs only in that. (The source writes the vertex set as [k] x Z and the edges as u - v in {(+-1, 0), (0, (-1)^(i+j-1))} for u = (i, j). Read literally, with the first coordinate the one that is bounded, this is another graph, for k = 1 a perfect matching. The graph meant has the edges (+-1, 0) along the rows: the source calls H_1 the infinite path, with density 2/5, and its H_k has k rows.)

N(v) is the open neighbourhood. A set S of vertices is **locating-dominating** (LD) if N(v) cap S is
nonempty for every v outside S, and N(u) cap S != N(v) cap S for distinct u, v outside S.
The density of S is the infimum over w of limsup_r |N_r(w) cap S| / |N_r(w)|, where N_r(w) is the set of
vertices at distance 1 to r from w; d*(H_k) is the infimum of the density over all LD sets.

For v outside S put n(v) = |N(v) cap S|. If n(v) = 1, v is **private** to its only neighbour in S. For c in S let
p(c) be the number of vertices private to c, d(c) its degree, and t(c) = |N(c) cap S|.

**Lemma 0.** S is LD if and only if n(v) >= 1 for all v outside S and p(c) <= 1 for all c in S.

*Proof.* The first condition is the same in both. If u != v are outside S with N(u) cap S = N(v) cap S nonempty, then this common set
has one element, because two common neighbours would give a cycle of length 4 and the hexagonal grid
has girth 6 (H_1 is a path). So u and v are both private to that element c, and p(c) >= 2. Conversely two vertices private to the
same c have the same neighbourhood in S. QED

**Defects.** Let S be LD. A vertex c in S has D(c) = (1 - p(c)) + (3 - d(c)) + t(c) defects. A vertex v outside S
has D(v) = 1 defect if n(v) = 3, and D(v) = 0 otherwise. By Lemma 0 all these are integers >= 0.

## 1. The defect identity

**Lemma 1.** Let S be LD in H_k and let W be the set of all vertices in n consecutive columns. Then
| sum_{v in W} D(v) - 2 (3|S cap W| - kn) | <= 4k.

*Proof.* Let E be the number of pairs (c, v) of neighbours with c in S cap W and v outside S, and F the same with
v in W and c in S anywhere. A pair counted in only one of them is a horizontal edge that leaves W; there are at most 2k such edges, so |E - F| <= 2k.
By definition E = sum over c in S cap W of (d(c) - t(c)). Let P be the number of private vertices in W and T the number of v in W outside S with n(v) = 3.
Then F = 2(kn - |S cap W|) - P + T. Let Q = sum over c in S cap W of p(c), the number of vertices private to a member of S cap W. A vertex counted in only one of P, Q has its edge to S leaving W,
so |P - Q| <= 2k. Now

sum_{v in W} D(v) = sum_{c in S cap W} (4 - p(c) - (d(c) - t(c))) + T = 4|S cap W| - Q - E + T
= 4|S cap W| - Q - E + F - 2(kn - |S cap W|) + P = 2(3|S cap W| - kn) + (P - Q) + (F - E). QED

## 2. From defects to density

**Lemma 2.** Let S be LD in H_k.
(a) If there are numbers q >= 0 and M such that, for all n, every n consecutive columns hold at least qn - M defects, then the density of S is at least 1/3 + q/(6k).
(b) If S is periodic with period L (invariant under x -> x + L) and has R defects in L consecutive columns, its density is 1/3 + R/(6kL).

*Proof.* The distance between (i, x) and (i', x') is at least |x - x'|, and at most |x - x'| + 2k + 1: starting at (i, x), go toward row i' one row at a time: whenever the vertex reached has no vertical edge toward row i', first take one horizontal step, from column x to x+1 or from x+1 back to x
(of two neighbours in a row exactly one has the vertical edge in a given direction, by the parity rule). This reaches row i' in at most 2k steps, in column x or x+1; then go along the row.
So N_r(w) with w in column y contains the columns y - (r - 2k - 1), ..., y + (r - 2k - 1), without w, and lies in the columns y - r, ..., y + r.
Hence |N_r(w)| = 2kr + O(1) and |N_r(w) cap S| = |S cap W_r| + O(1), where W_r is the set of columns y - r..y + r and O(1) depends only on k. By Lemma 1 with n = 2r + 1,
|S cap W_r| = kn/3 + (defects in W_r)/6 + O(1). In (a) this is at least kn/3 + qn/6 + O(1); divide by
|N_r(w)| = kn + O(1) and let the radius r grow. In (b) the number of defects in W_r is nR/L + O(1), and the quotient converges to 1/3 + R/(6kL) for each w. QED

Put s = k + 4 if k = 1 (mod 3) and s = k + 2 if k = 2 (mod 3). Conjecture 9 of arXiv:2608.01574 says d*(H_k) = 1/3 + 1/(3ks) for these k; by Lemma 2
this is a mean of 2/s defects per column.

## 3. Lower bound for a fixed k: a finite search

**Labels.** Let S be LD. Give each edge, seen from one end v towards the other end w, a label:
0 if v, w in S; 1 if v, w are both outside S; 2 if v in S and w is private to v; 3 if v in S, w is outside S and not private to v;
4 and 5 are 2 and 3 with v and w exchanged. The map FLIP, which fixes 0 and 1 and exchanges 2 with 4 and 3 with 5, turns the label seen from v into the one seen from w.
The labels seen from v determine whether v is in S, and D(v):

- all labels in {0, 2, 3}: v in S, p(v) = number of 2s, which is at most 1, t(v) = number of 0s, d(v) = number of labels;
- all labels in {1, 4, 5}: v outside S, n(v) = number of labels 4 or 5, which is at least 1; a 4 occurs exactly when n(v) = 1;
- no other combination occurs (the labels 0, 2, 3 say that v is in S, the others that it is not).

These are the rules of the function `defects` in verify.py. The **state** at a cut between the columns x - 1 and x is the k-tuple of labels of the horizontal edges
(i, x-1)-(i, x), seen from the left, together with the parity of x. Given the state before a column, a **step** chooses labels for the vertical edges and the outgoing
horizontal edges of the column so that all rules hold; its **cost** is the sum of D over the column. Every LD set gives a two-sided infinite sequence of steps, whose
costs are the numbers of defects in its columns. (Every such sequence of steps also comes from an LD set, but this is not needed.)

Fix a rate P/Q > 0 (positive integers; for the conjecture P/Q = 2/s). For a sequence of steps with costs c_1, c_2, ..., c_n put a_j = Q(c_1 + ... + c_j) - P j, a_0 = 0. Call the sequence **negative** if
a_j < 0 for 1 <= j <= n.

**Lemma 3.** If the values a_n of all negative sequences are bounded below by -B (B >= 0), then every n consecutive columns of every LD set hold at least (P/Q) n - B/Q defects.

*Proof.* Take the steps of the n columns and let h be the last index in 0..n at which a_h is largest. Then a_j - a_h < 0 for h < j <= n, so the steps h+1, ..., n form a negative
sequence (or none), and a_n - a_h >= -B. As a_h >= a_0 = 0, a_n >= -B. QED

**Lemma 4.** Let m = floor(Q/P). In a negative sequence of length n the first min(m, n) steps cost 0.

*Proof.* If c_1 + ... + c_j >= 1 with j <= m, then a_j >= Q - P m >= 0. QED

**The search** (verify.py, `lower_bound_holds`; lower_a.cpp). For both parities of the first column, list all states that can follow m steps of cost 0, and give them the value -P m. Then repeat: for each
state with a recorded value v and each step from it with cost c, if v - P + Qc < 0 and the state reached has no value or a larger one, record v - P + Qc for it. Stop when nothing changes.

**Lemma 5.** If the search stops, the values of all negative sequences are at least min(-P m, least recorded value).

*Proof.* A negative sequence of length n < m has a_n >= -P n > -P m. For n >= m we show by induction on n that the state reached has a recorded value at most a_n. For n = m this is Lemma 4 and the first list. If it holds for
the first n steps of a negative sequence of length n + 1, with recorded value v <= a_n, then v - P + Q c_{n+1} <= a_{n+1} < 0, so when the search has stopped the state reached has a value at most a_{n+1}. QED

**Theorem A.** If the search stops for k with the rate P/Q, then d*(H_k) >= 1/3 + P/(6kQ). (Lemmas 5, 3 and 2(a).)

The first list is made row by row: a filling of a k x m window with cost 0 is built from the top row down to row h - 1 and from the bottom row up to row h, keeping only the labels on the vertical edges to
the next row and the right-hand labels; the two halves are joined where the labels of the vertical edges between the rows h-1 and h agree. Steps are listed the same way, by single rows and pairs of
rows joined by a vertical edge, because no other rows interact inside a column; steps with the same right-hand labels are represented by the cheapest.

**The second program** (lower_b.cpp) uses other states. After column x it keeps for each row only what S on the columns up to x forces: in S, and whether the left neighbour is private to the vertex; or outside S with 0, 1 or 2 known neighbours in S,
where for one known neighbour that lies to the left it also keeps whether that neighbour already has a private vertex. A step chooses S on the next column. A defect is charged as soon as S on the columns seen so far forces it; the total charged on n columns
differs from the number of defects there by at most a constant depending on k, charges are >= 0, and the argument of Lemmas 3 to 5 applies with charges in place of costs; we use this program only as a cross-check and do not write the details out. (A defect at column y is charged no earlier than column y and
no later than column y + 2, since D(v) depends on S within distance 2.) Its first list comes from all 0/1 fillings of a k x m window
in which no defect and no violation of Lemma 0 is forced by the window alone. This may include fillings that no sequence of free steps produces; more states in the first list can only lower the recorded values, so a search that stops still proves the bound.

## 4. Upper bound for all k not divisible by 3

**The plane pattern.** Let G be the hexagonal grid on Z^2 with the vertical edges (j, x)-(j+1, x) for j + x odd. Let O be the set of all (j, x) with

- x = 0 (mod 3), if j = 0 or 3 (mod 6);
- x = 1 or 5 (mod 6), if j = 1 or 2 (mod 6);
- x = 2 or 4 (mod 6), if j = 4 or 5 (mod 6).

(O1) O is invariant under (j, x) -> (j+3, x+3), (j, x) -> (j, x+6) and (j, x) -> (j, -x): each maps the three lines of the definition to each other.
These maps, and every translation by (a, b) with a + b even, are automorphisms of G.
(O2) O is invariant under (j, x) -> (3-j, x), as j -> 3-j exchanges 0 and 3, 1 and 2, 4 and 5 mod 6. (This map is not an automorphism of G; (O2) only speaks about the set.)
(O3) O has no element with x - j = 1 or x - j = 2: by (O1) it is enough to look at j = 0, 1, 2, that is at (0,1), (1,2), (2,3), (0,2), (1,3), (2,4), and none is in O.

Call a set of vertices of G **perfect** if it is LD in G and has no defects: no two elements are adjacent, every element has exactly one private vertex, and every vertex outside has one or two neighbours in the set.

**Lemma 6.** O is perfect.

*Proof.* By (O1) every vertex can be moved to one with 0 <= j <= 2 and 0 <= x <= 3. The neighbours in O:

| vertex | in O? | neighbours (left, right, vertical) | in O |
|---|---|---|---|
| (0,0) | yes | (0,-1), (0,1), (-1,0) | none |
| (0,1) | no | (0,0), (0,2), (1,1) | (0,0), (1,1) |
| (0,2) | no | (0,1), (0,3), (-1,2) | (0,3), (-1,2) |
| (0,3) | yes | (0,2), (0,4), (1,3) | none |
| (1,0) | no | (1,-1), (1,1), (2,0) | (1,-1), (1,1) |
| (1,1) | yes | (1,0), (1,2), (0,1) | none |
| (1,2) | no | (1,1), (1,3), (2,2) | (1,1) |
| (1,3) | no | (1,2), (1,4), (0,3) | (0,3) |
| (2,0) | no | (2,-1), (2,1), (1,0) | (2,-1), (2,1) |
| (2,1) | yes | (2,0), (2,2), (3,1) | none |
| (2,2) | no | (2,1), (2,3), (1,2) | (2,1) |
| (2,3) | no | (2,2), (2,4), (3,3) | (3,3) |

So no two elements are adjacent and every vertex outside has one or two neighbours in O. Private vertices: those equivalent to (1,2), (1,3), (2,2), (2,3). For the four kinds of elements:
(0,0) has the neighbours (0,1) and (0,-1), both of the kind (0,1), not private, and (-1,0), which (3,3) moves to (2,3), private. (0,3): (0,2) and (0,4) are of the kind (0,2), since (0,4) -> (0,-4) -> (0,2); not private; (1,3) is private.
(1,1): (1,0) and (0,1) are not private, (1,2) is. (2,1): (2,0) is not private, (2,2) is, and (3,1) is moved by (-3,-3) to (0,-2), of the kind (0,2), not private. QED

**The sets.** Let k = 1 or 2 (mod 3) and write

- k = 2 (mod 3): s = k + 2, rows j = 0, ..., k-1, e = -1;
- k = 1 (mod 3): s = k + 4, rows j = 1, ..., k, e = +1.

Let H be the subgraph of G induced by these rows; it is isomorphic to H_k (exchange of parity, section 0, in the second case). Let O' = {(j, x) : (j+e, x+e) in O}. For x in Z let |x|_s be the distance from x to the nearest multiple of 2s, so 0 <= |x|_s <= s. Define

S = {(j, x) in H : (j, t) in O if t <= j, and (j, t) in O' if t > j, where t = |x|_s}.

S has period 2s. As O' is a translate of O along (1, 1), it is perfect, and by (O3) it has no element with x - j = 1 or 2.

**Lemma 7.** (a) If |x| <= j + 2, then (j, x) in S if and only if (j, x) in O. (b) If j + 1 <= x <= 2s - j - 1, then (j, x) in S if and only if (j, x) in O'.

*Proof.* First, in both cases j + 2 <= s - 1 for every row j (k + 1 = s - 1 for e = -1 with j <= k - 1, and k + 2 < s - 1 for e = +1 with j <= k). (a) So |x|_s = |x| = t. For t <= j use the definition and x -> -x in (O1). For t = j+1 and t = j+2, neither O nor O' contains (j, t), by (O3).
(b) O' is invariant under x -> 2s - x: (j+e, 2s-x+e) is in O if and only if (j+e, x-e-2s) is (O1), and this is the translate of (j+e, x+e) by -(2e+2s), a multiple of 6: for e = -1, s = k+2 = 1 (mod 3) and
2s - 2 = 0 (mod 6); for e = 1, s = k+4 = 2 (mod 3) and 2s + 2 = 0 (mod 6). So it is enough to take j + 1 <= x <= s, where |x|_s = x > j and the definition says O'. QED

Up to the translations by 2s, every vertex (j, x) of H satisfies |x| <= j (**inner**) or j + 1 <= x <= 2s - j - 1 (**outer**), because these two ranges make up a full period.

Call the translates of O and O' by (0, 2sm), m an integer, the **models**. Each is perfect, because 2s is even. (O and O' themselves are in general not invariant under x -> x + 2s.)

**Lemma 8.** Let v be a vertex of H. If v is outside S, there is a model A such that S and A agree on all neighbours of v in H. If v is in S, there is a model A for which S and A agree on all vertices of H at distance at most 2 from v in G.

*Proof.* S is invariant under x -> x + 2s, and this translation maps models to models, so we may take v inner or outer in the sense above. One step along an edge of G changes |x| - j by at most 1: a horizontal step changes x by 1 and a vertical step changes j by 1, never both. In the same way it changes z = min(x, 2s - x) - j by at most 1.
Inner v in S: |x| - j <= 0, so vertices within distance 2 have |x| - j <= 2, and Lemma 7(a) gives A = O. Inner v outside S: the same.
Outer v: z >= 1. If v is in S, then v is in O' by Lemma 7(b), so z is not 1 or 2 by (O3) and the symmetry x -> 2s - x of O'. So z >= 3, vertices within distance 2 have z >= 1, and Lemma 7(b) gives A = O'. If v is outside S and z >= 2, its neighbours have z >= 1, and A = O'.
If z = 1, then x = j + 1 or x = 2s - j - 1; put m = 0 or m = 1 accordingly, so that |x - 2sm| = j + 1. The neighbours (j', x') have |x' - 2sm| - j' <= 2, and A = O + (0, 2sm) by Lemma 7(a) and the period of S. QED

**Lemma 9.** Let tau(j, x) = (j*, s - x), with j* = k - 1 - j for e = -1 and j* = k + 1 - j for e = +1. As a map of Z^2, tau is an automorphism of G and exchanges O and O'.
It restricts to an automorphism of H that maps S to S.

*Proof.* The vertical edge (j, x)-(j+1, x), j + x odd, goes to the pair of (j* - 1, s-x) and (j*, s-x), an edge if j* - 1 + s - x is odd. This number is 2k - (j + x) for e = -1 and 2k + 4 - (j + x) for e = +1, so it is odd.
Horizontal edges go to horizontal edges, and tau is an involution, so it is an automorphism of G; it reverses the order of the rows of H, so it maps H to H.

tau(j, x) is in O' if and only if (j* + e, s - x + e) is in O.
For e = -1, k = 3m + 2: this point is (3m - j, 3m + 3 - x). Subtracting 3m from both coordinates (O1), then using x -> -x, then adding 3 to both gives (-j, 3 - x), (-j, x - 3), (3 - j, x), and by (O2) the last is in O if and only if (j, x) is.
For e = +1, k = 3m + 1: the point is (3m + 3 - j, 3m + 6 - x); subtracting 3m + 3 gives (-j, 3 - x), and one goes on as before.
So tau maps O onto O', and, being an involution, O' onto O.

Let v = (j, x) be inner, |x| <= j. Then x* = s - x satisfies |s - x*| <= j = s - 3 - j* (for e = -1, k - 1 = s - 3; for e = +1, k + 1 = s - 3). So j* + 3 <= x* <= 2s - j* - 3, and Lemma 7 gives: tau(v) in S iff tau(v) in O' iff v in O iff v in S.
Let v be outer with j + 3 <= x <= 2s - j - 3. Then w = tau(v) has |s - x| <= s - 3 - j = j*, so w is inner, and the case just treated, applied to w, says that w is in S iff tau(w) = v is.
The remaining vertices of H are, up to translation by 2s, those with z = 1 or 2 (z as in Lemma 8). They are not in S by Lemma 7(b) and (O3), and tau maps their set to itself, because it exchanges the inner vertices with those of z >= 3. QED

**Lemma 10.** S is LD in H, and the only vertices with defects are, up to translation by 2s:
for e = -1: (0, 0) and (k-1, s), with 2 defects each; for e = +1: (1, 1), (1, -1), (k, s-1), (k, s+1), with 1 defect each.

*Proof.* H arises from G by deleting the vertical edges above the first row and below the last. Call the first row j0 (0 or 1) and let u = (j0, x) be a vertex of H that loses its edge to w = (j0 - 1, x); this happens exactly when j0 - 1 + x is odd.
Translating by 2s changes no parity and maps S to S, so below we write O and O' also for their translates by multiples of 2s.

*Claim: if u is outside S, then w is not in the set A of Lemma 8 for u; if u is in S, then up to translation u is (0, 0) or (1, +-1).*
Case e = -1: j0 = 0 and x is even. If x is a multiple of 2s, u is a translate of (0, 0), which is in S. Otherwise u is outer with z = min(x, 2s-x) >= 2 (for 0 < x < 2s). O' in row 0 is O in row -1, so u in S would need x - 1 = 2 or 4 (mod 6), x odd: no. So u is not in S, A = O' by the proof of Lemma 8, and w in O' means (-2, x-1) in O, x - 1 = 2 or 4 (mod 6), again x odd: no.
Case e = +1: j0 = 1 and x is odd. If |x| = 1, u is in O by definition, inner, so in S. Otherwise 3 <= x <= 2s - 3 after a translation, u is outer with z >= 2. u in S would need (2, x+1) in O, so x + 1 = 1 or 5 (mod 6) and x even: no. So u is not in S, A = O', and w = (0, x) in O' would need (1, x+1) in O, x even: no. This proves the claim.

By Lemma 9 the same holds for the edges below the last row, with tau of the exceptional vertices: if u loses its lower edge, tau(u) loses its upper edge. (For k = 1 every vertex loses exactly one of the two edges, since its only vertical edge in G goes either up or down.)

So for every vertex v of H outside S, the neighbours in S of v in H are its neighbours in A in the graph G, where A is the set of Lemma 8 for v: S and A agree on the neighbours that remain, and an edge that is lost goes to a vertex not in A. (For a lost lower edge apply tau: tau(v) is outside S, and the set S has one or two neighbours there by the case just treated; hence so it has at v.)
As A is perfect, v has one or two neighbours in S. In particular n(v) >= 1 and n(v) != 3.

Let c be in S, with the set A of Lemma 8, and first suppose that c keeps its three edges. Its neighbours are not in A, hence not in S. Let v be one of them. We show that v is private to c for S in H if and only if it is for A in G.
The neighbours of v in H are within distance 2 of c, so S and A agree on them. So this is clear unless v has lost an edge, to a vertex w of G, and then it is enough that w is not in A.
First let v = (j0, x) be in the first row and have lost its upper edge. If c is outer, A = O', and w is not in O' by the computations in the proof of the claim, where the last step used only the parity of x. If c is inner, A = O and |x| <= j0 + 1, since v is a neighbour of c. For e = -1, x is even, so x = 0, and v = (0, 0) would be in S. For
e = +1, x is odd, so |x| = 1, and v would be in S again. So this case does not occur.
Now let v be in the last row and have lost its lower edge. Then tau(v) has lost its upper edge and is a neighbour of tau(c), which is in S and keeps its three edges. By Lemma 9 tau carries S to S and A to the set belonging to tau(c) (c inner gives tau(c) outer; c outer and in S has z >= 3 and gives tau(c) inner), so the first case applies.
As A is perfect, p(c) = 1, d(c) = 3, t(c) = 0: no defect.

Now let c be in S and have lost an edge. By the claim and Lemma 9 we may suppose that c = (0, 0) or c = (1, +-1), with the upper edge lost; these are inner, and A = O. The two horizontal neighbours v of c lie in the first row and have the other parity, so they lose no upper edge; they lose no lower edge if k >= 2.
For e = -1 (so k >= 2), v = (0, +-1) has in O the two neighbours (0, 0) and (1, +-1), so it is not private to c. So p(c) = 0, d(c) = 2, t(c) = 0: two defects.
For e = +1 and c = (1, 1) (the other case is its mirror image): v = (1, 0) has the neighbours (1, 1) and (1, -1) in S; it is not private. v = (1, 2) has in O only the neighbour (1, 1); its neighbours in H are among those in G and S agrees with O on them (Lemma 7(a), |x| - j <= 2), so it is private to c, for k = 1 too. So p(c) = 1, d(c) = 2, t(c) = 0: one defect.

So p(c) <= 1 for every c in S and n(v) >= 1 for every v outside S, and S is LD by Lemma 0. The vertices listed are different: for e = -1 the rows 0 and k-1 differ (k >= 2) and for e = +1 the columns 1, -1, s-1, s+1 are different mod 2s (s >= 5). QED

**Theorem B.** For every k >= 1 not divisible by 3, S is an LD set of H_k of density 1/3 + 1/(3ks), with s = k + 4 for k = 1 (mod 3) and s = k + 2 for k = 2 (mod 3).

*Proof.* Lemma 10: 4 defects in a period of 2s columns. Lemma 2(b) with R = 4 and L = 2s: density 1/3 + 4/(12ks). QED

With Theorem A: if the search stops for k with the rate 2/s, then d*(H_k) = 1/3 + 1/(3ks), and the set S attains it.

*What S looks like.* O and O' differ by a slip along the diagonal direction (1, 1). Because O has two neighbouring empty diagonals, a slip line along them costs nothing. S has one such line that zigzags between the two boundaries, and pays 2 defects at each boundary.

## 5. Lower bound for all k not divisible by 3

The idea of this section (trapezoids, the averaging, and the certificate of three automata) was found by another agent of the same account on 2026-12-24. The author of this record read that
agent's text, but not its programs, and then wrote the proof below and the checking program verify_all_k.py. Only the tables of the automata were taken over.

Let k = 1 or 2 (mod 3), N = k + 2 for k = 1 (mod 3) and N = k + 1 for k = 2 (mod 3). Then s = 2N - k. H_k is as in section 0: rows 0, ..., k-1, vertical edges (i, x)-(i+1, x) for i + x odd.
Call (i, x) a site of type A if i + x is odd and of type B if i + x is even. The vertical edge of an A, if it has one, goes down (to row i + 1), that of a B goes up. The two neighbours of an A in its row are B's and the other way round.

For odd a let T(a) be the set of all (i, x) with 0 <= i < k and a + i <= x <= a + 2N - 2 - i. In row i this is a stretch of 2N - 2i - 1 sites, which starts and ends with an A; it has N - i of type A and N - i - 1 of type B.
The last row has N - k + 1 A's, that is 3 for k = 1 (mod 3) and 2 for k = 2 (mod 3).

**Lemma 11.** If for every LD set S of H_k and every odd a the vertices of T(a) have at least 2 defects together, then every n consecutive columns of every LD set hold at least 2n/s - M defects, with M depending only on k, and d*(H_k) >= 1/3 + 1/(3ks).

*Proof.* The map r(i, x) = (k-1-i, x+k) is an automorphism of H_k: the edge (i, x)-(i+1, x), i + x odd, goes to the pair (k-2-i, x+k), (k-1-i, x+k), and k - 2 - i + x + k is odd. It exchanges the types, as (k-1-i) + (x+k) = i + x + 1 (mod 2).
If S is LD, so is r(S), and the vertex v has as many defects in S as r(v) in r(S). So the hypothesis, applied to r(S), says that also T'(a) = r^{-1}(T(a)) has at least 2 defects for S.

Count the odd a with (i, x) in T(a): these are the odd a with x - 2N + 2 + i <= a <= x - i. The two ends have the parity of i + x and differ by 2(N - 1 - i) >= 0. So there are N - i of them for type A and N - i - 1 for type B.
And (i, x) is in T'(a) if and only if r(i, x) is in T(a); r(i, x) lies in row k-1-i and has the other type. This gives N - (k-1-i) - 1 = N - k + i values of a for type A and N - (k-1-i) = N - k + 1 + i for type B.
The sum is 2N - k = s for both types: every vertex lies in exactly s of all the sets T(a), T'(a).

For m >= 1 and any y take the m odd numbers a in y+1, ..., y+2m. The 2m sets T(a), T'(a) hold at least 4m defects together, counted with multiplicity at most s, and lie in the columns y + 1 - k, ..., y + 2m + 2N - 2.
So any 2m + 2N - 2 + k consecutive columns hold at least 4m/s = (2/s)(2m) defects. For given n choose the largest m >= 0 with 2m + 2N - 2 + k <= n (if there is one); then 2m >= n - 2N - k, which gives the first claim with M = 2(2N + k)/s. (For smaller n the number 2n/s - M is negative.)
The second claim is Lemma 2(a) with q = 2/s. QED

It remains to show that T = T(a) always has at least 2 defects. Fix an LD set S and a, and use the labels of section 3. The **side sites** of row i are (i, a+i-1) and (i, a+2N-1-i), the neighbours in the row of the first and the last site of T; they are of type B and not in T.
So row i with its side sites reads B A B A ... A B with N - i A's and N - i + 1 B's. For i >= 1 the B's are in the columns a+i-1, a+i+1, ..., a+2N-1-i, exactly those of the A's of row i-1 in T, so the vertical edges of these B's are the edges that go down from the A's of row i-1.
For i < k - 1 let w_i be the word of the labels of the edges going down from the A's of row i, from left to right, seen from the A. It has N - i letters.

The number of defects of a site, and the condition that its labels are possible, depends only on the labels of its two or three edges. So for a row, given the labels of all its horizontal and vertical edges (including the outer horizontal edges of the side sites), all is determined.
Call a sequence of labels for the edges of a row B A B ... A B **possible** if the rules of section 3 hold at every site, the side sites included; the defects of the row are those of its sites other than the side sites.

**Lemma 12.** Let V_0, V_1, V_2 be the three automata of certificate.json: each has a start state 0, for each state and each of the letters 0, ..., 5 one next state, and for each state an output 0, 1 or 2; V_j(w) is the output of the state reached from state 0 by reading w. Then:
(a) every possible row without upper edges, with any number >= 1 of A's and lower word w, has at least V_1(w) defects;
(b) for j = 0, 1, 2, every possible row with upper word u and lower word w, with any number >= 1 of A's, has at least V_{j+1}(w) - V_j(u) defects (indices mod 3);
(c) every possible row with 3 A's and no vertical edges has at least 2 defects;
(d) every possible row with 2 A's, upper word u and no lower edges has at least 2 - V_1(u) defects;
(e) every possible row with 3 A's, upper word u and no lower edges has at least 2 - V_0(u) defects.
(Here an upper word gives the labels seen from the upper end, as w_i does.)

*Proof.* By program (verify_all_k.py). A row is read from left to right. What matters for the rest of the row is only: the label of the last horizontal edge, the states of the two automata, the number of defects so far, where all numbers >= 2 may be replaced by 2, because the outputs are at most 2, and in (c) to (e) the number of A's so far.
These are finitely many situations. The program explores all that occur, from every label of the outer edge of the left side site, and tests the inequality each time a B may be the right side site, that is after every number >= 1 of A's in (a) and (b), and after the given number in (c) to (e). QED

**Lemma 13.** T has at least 2 defects.

*Proof.* The labels that S gives to the edges are possible at every vertex. For k = 1 use (c): T has one row with N = 3 A's, and there are no vertical edges. Let k >= 2. By induction on i, the rows 0, ..., i of T have at least V_{i+1 mod 3}(w_i) defects together, for 0 <= i <= k-2: for i = 0 this is (a), as row 0 has no upper edges, and the
step from i - 1 to i is (b) with j = i mod 3, u = w_{i-1} and w = w_i. So the rows 0, ..., k-2 have at least V_{k-1 mod 3}(w_{k-2}) defects. If k = 2 (mod 3), this is V_1, the last row has 2 A's, and (d) gives 2 defects in all. If k = 1 (mod 3), it is V_0, the last row has 3 A's, and (e) gives 2. QED

**Theorem C.** For every k >= 1 not divisible by 3, d*(H_k) >= 1/3 + 1/(3ks), with s = k + 4 for k = 1 (mod 3) and s = k + 2 for k = 2 (mod 3). (Lemmas 11 and 13.)

*A stronger form.* For every LD set S of H_k and every n >= 1, any n consecutive columns contain at least kn(1/3 + 1/(3ks)) - k - 1 elements of S. Indeed, by Lemmas 1, 11 and 13 the number is at least
kn/3 + (2n/s - M - 4k)/6 with M = 2(2N + k)/s, and 2N = s + k, so M = 2 + 4k/s < 6 and (M + 4k)/6 < 1 + 2k/3 < k + 1. So the bound of Theorem C also holds with liminf in place of limsup in the definition of density.

*Sharpness (not used).* In the set S of Theorem B every T(a) and T'(a), a odd, has exactly 2 defects: for a in one period these are 2s trapezoids, they cover the 4 defects of a period s times each, 4s in all, and each has at least 2. So the 2 in Lemma 13 cannot be raised.
The size of the trapezoid and the parity of a matter too, but this is known by program only: with one A fewer in each row some possible labelling has fewer than 2 defects (k <= 130, second_checker.py --exact 130), and for even a the least number is 1 or 0 for k = 2, 4, 5, 7, 8 (integer programs, one solver).

**Multiples of 3** (known: Gomes and Wakabayashi, Corollary 7(b); a short proof for completeness). For every k, d*(H_k) >= 1/3 by Lemma 2(a) with q = 0 and M = 0. For k = 3m let S be the set of the (i, x) with i = 0 (mod 3) and i + x odd, or i = 2 (mod 3) and i + x even.
A vertex in a row i = 1 (mod 3) has no neighbour in S in its row, and exactly one through its vertical edge: up to (i-1, x) if i + x is even, down to (i+1, x) if i + x is odd. A vertex outside S in a row i = 0 or 2 (mod 3) has both its neighbours in the row in S. So n(v) >= 1 for all v outside S. The private vertices all lie in the rows
i = 1 (mod 3), and an element of S has at most one neighbour there, so p(c) <= 1. By Lemma 0, S is LD; it holds every second vertex of two rows out of three, so its density is 1/3.

So d*(H_k) = 1/3 for k = 0 (mod 3), and Theorems B and C give d*(H_k) = 1/3 + 1/(3ks) for the other k. This is Conjecture 9 of Gomes and Wakabayashi.

## 6. What programs check

- Lemma 12: verify_all_k.py, in CI, and second_checker.py, a program of another author, in test_problem.py. The latter also finds the least defects of the trapezoid (Lemma 13) without the certificate, for k <= 14 in CI and k <= 130 off CI. Lemma 11, Lemma 13 and the statement that the labels decide the defects are by hand. Lemma 13 is also tested for k = 1, 2, 4, 5, 7, 8 without the certificate, by listing all words w_i with at most 1 defect above them (test_problem.py).
- Theorem B: `density_of` in verify.py tests the definition of LD and the density of S directly, for the recorded k in CI, for k <= 60 in test_problem.py (which also tests Lemma 8 for k <= 40), and for k <= 200 with `search.py --upto 200`. The proof for all k is by hand.
- The hypothesis of Theorem A (the search stops): verify.py for the recorded k, in CI; lower_a.cpp and lower_b.cpp off CI (RESULT.md). This is a second route to the lower bound for single k; it does not use section 5. Lemmas 0 to 5 are by hand.
