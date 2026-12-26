# General position sets of Circ(n, {1, ..., d})

Written on 2026-12-26 for this folder. Definitions are in STATEMENT.md. No result of another paper is used, only elementary counting.
`check_lemmas.py` tests every numbered statement on small cases from the definitions.

Throughout, d >= 1, n > d, C = Circ(n, {1, ..., d}), and

    n = qd + r   with 1 <= r <= d,  so q >= 1.

(The source writes n = qd + r with 2 <= r <= d + 1. The two agree unless n ≡ 1 mod d, where the r here is 1 and the r there is d + 1.)

For an integer g >= 1 put c(g) = ceil(g/d) and ρ(g) = g − d(c(g) − 1). So ρ(g) is the residue of g mod d, taken in {1, ..., d}.

## 1. Distances

**Lemma 1.** For 1 <= g <= n − 1 the distance from x to x + g in C is c(g).

*Proof.* Arcs of lengths d, ..., d, ρ(g) give a walk of c(g) arcs. The lengths of the arcs of any walk from x to x + g sum to a positive integer congruent to
g mod n, hence to at least g, so the walk has at least g/d arcs. ∎

**Lemma 2.** Let a, b >= 1 and a + b < n, and let x, y = x + a, z = x + a + b (three distinct vertices).

1. y lies on a shortest path from x to z if and only if ρ(a) + ρ(b) > d.
2. If ρ(a) + ρ(b) <= d, then ρ(a + b) = ρ(a) + ρ(b).

*Proof.* y lies on a shortest path from x to z if and only if d(x, y) + d(y, z) = d(x, z), that is c(a) + c(b) = c(a + b) by Lemma 1. Now
a + b = d(c(a) + c(b) − 2) + ρ(a) + ρ(b) with 2 <= ρ(a) + ρ(b) <= 2d. If ρ(a) + ρ(b) > d, then c(a + b) = c(a) + c(b).
Otherwise c(a + b) = c(a) + c(b) − 1 and ρ(a + b) = ρ(a) + ρ(b). ∎

**Lemma 3.** Let x, y, z be distinct and suppose that going up from x (adding 1 repeatedly) one meets z before y. Then y is on no shortest path from x to z.

*Proof.* Let z = x + g and y = x + a with 1 <= g < a <= n − 1. Then d(x, y) + d(y, z) = c(a) + c(n − a + g) >= c(n + g) >= c(d + g) = c(g) + 1 > d(x, z),
because c(u) + c(v) >= c(u + v) and n >= d. ∎

## 2. The sets

Let S be a set of s >= 2 vertices. In cyclic order its elements have **gaps** g_1, ..., g_s >= 1 with g_1 + ... + g_s = n. Put
ρ_i = ρ(g_i) and G = ρ_1 + ... + ρ_s.

**Theorem 1.** For s >= 2 the following are equivalent.

1. S is in general position.
2. G − ρ_i <= d for every i.
3. Either (A) G = r, or (B) G = r + d and ρ_i >= r for every i.

*Proof.* **1 and 2.** For s = 2 both always hold. Let s >= 3.

Suppose S is in general position. We show by induction on k that for 1 <= k <= s − 1 any k consecutive gaps (cyclically) have ρ(their sum) = the sum of their ρ_i. This
is clear for k = 1. For k + 1 <= s − 1 consecutive gaps, let a be the sum of the first k and b the last one. Then a + b < n, and the points at the start, after a and after a + b
are three distinct vertices of S, and ρ(a) is the sum of the first k values by the induction hypothesis. So ρ(a) + ρ(b) <= d by Lemma 2.1, and ρ(a + b) = ρ(a) + ρ(b) by Lemma 2.2, which is the sum of the k + 1 values ρ_i. For
k = s − 1 this gives G − ρ_i = ρ(...) <= d for every i.

Conversely, suppose 2 holds and let x, y, z be distinct vertices of S. By Lemma 3, y can lie on a shortest path from x to z only if going up from x one meets y first. Then y = x + a and z = y + b, where a and b are sums of
two neighbouring runs of consecutive gaps, and the runs together leave out some gap g_i. The sum of the ρ_j over each run is at most G − ρ_i <= d, and it is congruent to a, respectively b, mod d. So it equals ρ(a), respectively ρ(b),
and ρ(a) + ρ(b) <= G − ρ_i <= d. By Lemma 2.1, y is not on a shortest path from x to z.

**2 and 3.** G is positive and G ≡ n ≡ r mod d. If 2 holds, G <= d + ρ_i <= 2d < r + 2d, so G = r or G = r + d, and in the second case ρ_i >= G − d = r. Conversely (A) gives
G − ρ_i < r <= d, and (B) gives G − ρ_i <= r + d − r = d. ∎

## 3. The largest sets

**Theorem 2 (the conjecture of the source).** gp(C) = max(r, floor(d/r) + 1) for all n > d >= 1.

*Proof.* The right side is at least 2: if r = 1 it is d + 1. So let S be in general position with s >= 2 vertices. In case (A) of Theorem 1, s <= G = r, since every ρ_i >= 1. In case (B), sr <= G = r + d, so
s <= 1 + d/r.

Both bounds are reached. If r >= 2, the set {0, 1, ..., r − 1} has gaps 1, ..., 1 and n − r + 1 = qd + 1, all with ρ = 1, so G = r. Let k = floor(d/r) >= 1. The set {0, r, 2r, ..., kr} has k gaps r and the gap
n − kr = (q − 1)d + (d + r − kr), where r <= d + r − kr <= d. So G = kr + d + r − kr = r + d and every ρ_i >= r. ∎

These are the two sets of Lemma 3.1 and Theorem 3.3 of the source. Its Theorem 3.2 is the case r = 1. For r >= 2 its lower bound in Theorem 3.3 is ceil((d + 1)/r) = floor(d/r) + 1.

## 4. How many sets there are

Let a_s be the number of sets of s vertices in general position, so that sum a_s x^s is the general position polynomial (Iršič, Klavžar, Rus and Tuite define it for graphs). Clearly a_0 = 1 and a_1 = n.

**Theorem 3.** For s >= 2

    s a_s = n [ C(r−1, s−1) C(q+s−1, s−1) + C(d+r−sr+s−1, s−1) C(q+s−2, s−1) ],

where the second product is read as 0 when sr > d + r.

*Proof.* Count pairs (S, v) with v in S and |S| = s. There are s a_s of them. Going up from v, S is given by its sequence of gaps, so there are n times as many pairs as sequences (g_1, ..., g_s)
that satisfy 3 of Theorem 1. Write g_i = ρ_i + d t_i with t_i >= 0. Then t_1 + ... + t_s = (n − G)/d.

In case (A) this is q. There are C(r−1, s−1) sequences ρ_i >= 1 with sum r (all are at most r <= d) and C(q+s−1, s−1) sequences t_i.
In case (B) it is q − 1. The sequences ρ_i >= r with sum r + d are counted by the sequences ρ_i − r >= 0 with sum d + r − sr, and there are C(d+r−sr+s−1, s−1) of these if sr <= d + r and none otherwise. Since s >= 2, each ρ_i <= r + d − r = d, as it must be. The sequences t_i with sum q − 1 number C(q+s−2, s−1). ∎

For s = 2 the formula gives n(n−1)/2, as it should.

**Remark (not proved, computed from Theorem 3).** The general position polynomial of C is unimodal for every d < n <= 54, and not for (n, d) = (55, 44), where the numbers a_s are
1, 55, 1485, 7535, 11605, 11561, 13860, 11550, 6600, 2475, 550, 55. Here r = 11 and q = 1. `check_lemmas.py` recomputes this from the formula.

## 5. Sets that cannot be enlarged

A set in general position is **maximal** if no vertex can be added to it. The least size of a maximal set is the lower general position number gp⁻(C) (Di Stefano, Klavžar, Krishnakumar, Tuite and Yero define it for graphs).

**Theorem 4.** If r = 1, all maximal sets have d + 1 vertices. If r >= 2, the sizes of the maximal sets are r and all integers s with

    (r + d)/(2r − 1) <= s <= (r + d)/r.

So gp⁻(C) = d + 1 if r = 1, and gp⁻(C) = min(r, ceil((r + d)/(2r − 1))) if r >= 2.

*Proof.* Since n >= 2 and any two vertices are in general position, a maximal set S has s >= 2 vertices. Adding a vertex splits one gap g_i into g_i = a + b with a, b >= 1, and ρ(a) + ρ(b) is ρ_i or ρ_i + d. So G stays the same or grows by d.

*Case (A), G = r.* Then s <= r, so r >= 2. If some ρ_i >= 2, split g_i into 1 and g_i − 1. Then ρ(1) + ρ(g_i − 1) = 1 + (ρ_i − 1), G is still r and S is not maximal. If all ρ_i = 1, then s = r. No gap can be split with G unchanged, because
ρ(a) + ρ(b) >= 2 > ρ_i. If G grows to r + d, all values must be at least r >= 2, but one of the other s − 1 >= 1 gaps still has the value 1. So S is maximal. Hence the maximal sets of this case are those with all ρ_i = 1. They have r vertices, and they exist when r >= 2 (section 3).

*Case (B), G = r + d.* G cannot grow to r + 2d, by Theorem 1. So S can be enlarged if and only if some g_i = a + b with ρ(a) + ρ(b) = ρ_i and ρ(a), ρ(b) >= r. This needs ρ_i >= 2r, and if ρ_i >= 2r then a = r works, with ρ(g_i − r) = ρ_i − r. So S is
maximal if and only if r <= ρ_i <= 2r − 1 for every i. Values ρ_i in this range with sum r + d exist if and only if sr <= r + d <= s(2r − 1). They are at most d, as in the proof of Theorem 3, and the t_i with sum q − 1 >= 0 can be chosen freely.
So the sizes in this case are the integers s >= 2 with (r + d)/(2r − 1) <= s <= (r + d)/r.

If r = 1 this leaves s = d + 1 only, and case (A) gives nothing. If r >= 2, then r + d >= 2r > 2r − 1, so every s in the range is at least 2 anyway. The range contains s = floor(d/r) + 1: with d = kr + e and 0 <= e < r,
(k + 1)(2r − 1) − (r + d) = (k + 1)(r − 1) − e >= 0. This gives the formula for gp⁻. ∎

For example, gp⁻(C) = 2 when r = 2 or r = d (for d >= 2): some pair of vertices is contained in no larger set in general position.
