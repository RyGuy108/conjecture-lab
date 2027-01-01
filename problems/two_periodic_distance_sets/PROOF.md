# Proof: no 2-periodic distance set contains an even number

The statement is the conjecture on p. 29 of I. Havel and B. Zelinka, "On 2-periodic graphs of a certain graph operator", Discuss. Math. Graph Theory 21 (2001) 13-30: "If S is an R(n)-fixed point for certain n >= 1 then S" is a subset of the odd numbers of [n] "(i.e., S contains no even number)." The source reduces it to one of three cases (p. 29, case III); the proof below does not use this.

## 1. Definitions

Fix n >= 1 and write [n] = {1, ..., n}. For a subset X of [n] join two 0-1 vectors of length n if the number of places in which they differ is in X. Let T(X) be the set of the numbers of places in which two vectors differ that are at distance more than 2 in this graph. S is an R(n)-fixed point if T(T(S)) = S and S is neither empty nor [n]. (T exchanges these two sets, and [n] contains 2 if n >= 2.)

A triple (i, j, k) of numbers in [n] is *good* if i + j + k is even and at most 2n, and each of the three is at most the sum of the other two. This is symmetric. It says exactly that there are vectors u and v with i and j ones for which u + v, modulo 2, has k ones: if h is the number of common ones, then k = i + j - 2h, and h can be any number with h >= 0, h <= i, h <= j and i + j - h <= n.

Let X² be the set of all c in [n] for which there are a, b in X, a = b allowed, with (a, b, c) good. Then

    T(X) = [n] \ (X ∪ X²).

**Theorem.** *An R(n)-fixed point contains no even number.*

## 2. Reduction

**Proposition.** *Let R be a nonempty subset of [n] and S = T(R), and suppose R ⊆ T(S). If S contains an even number, then the least even number of R ∪ S lies in R.*

*Proof of the Theorem from the Proposition.* **(0)** Let S be an R(n)-fixed point and R = T(S), so T(R) = S. Then R ≠ ∅, since otherwise S = T(∅) = [n]. By definition of T, R and S are disjoint. Suppose S contains an even number.

- The Proposition for (R, S) says that the least even number e of R ∪ S lies in R.
- So R contains an even number. S is nonempty, R = T(S), and S = T(R), so the Proposition also applies with R and S exchanged. It says that e lies in S.

This contradicts R ∩ S = ∅. Hence S contains no even number (and, by the same argument for R, neither does T(S)). QED

## 3. Proof of the Proposition

Put C = [n] \ (R ∪ S). The hypotheses give:

**(1)** R ∩ S = ∅. No triple (r, r', s) with r, r' in R and s in S is good, because S = T(R). No triple (s, s', r) with s, s' in S and r in R is good, because R ⊆ T(S).

**(2)** Every c in C lies in R², because c is neither in R nor in T(R) = S.

**(3)** If r in R, s in S and (r, s, z) is good, then z is in C. Indeed z in R would make (r, z, s) a good triple forbidden by (1), and z in S would make (s, z, r) one.

**(4)** If r in R and s in S, then |r - s| is in C. We have r ≠ s by (1), so |r - s| is in [n], and (r, s, |r - s|) is good: its sum is 2 max(r, s) <= 2n, and the largest of the three is the sum of the other two. Apply (3).

Now assume, for a contradiction, that the least even number x of R ∪ S lies in S.

**(5)** *R contains an even number.* Suppose all numbers in R are odd. A good triple has even sum, so all numbers in R² are even, and by (2) all numbers in C are even. Take any r in R. By (4), |x - r| is in C, but it is odd. Contradiction.

Let y be the least even number in R. By the choice of x, and since x is not in R, we have **y > x**, and every even number in R is at least y.

**(6)** *R contains an odd number.* Suppose all numbers in R are even. Again all numbers in R², hence in C, are even. If S contains an odd number s, then |s - y| is in C by (4) and is odd, a contradiction. If S contains no odd number, then the number 1 is in none of R, S, C, a contradiction.

**(7)** *Every t in R satisfies 2t < x or 2t > 2n - x.* The triple (t, t, x) is not good by (1). Its sum is even, and t <= t + x always holds. So x > 2t or 2t + x > 2n.

Call t in R **small** if 2t < x and **large** if 2t > 2n - x. No t is both, since x <= 2n - x; a small number is less than a large one. Since y > x, y is not small, so y is large.

**(8)** *If R contains a small odd number and a is the largest one, then R contains a large odd number r₁ with r₁ + y + x - a <= 2n.* By (4), c = x - a is in C (a < x), and c is odd. By (2) there are r₁, t in R with (r₁, t, c) good. As c is odd, one of the two is odd and the other is even; let r₁ be the odd one, so t >= y. If r₁ were small, then r₁ <= a, and the triangle inequality t <= r₁ + c would give y <= a + (x - a) = x, a contradiction. So r₁ is large, and the condition r₁ + t + c <= 2n gives r₁ + y + x - a <= 2n.

**(9)** *If R contains a large odd number, it also contains a small odd number.* Let b be the least large odd number in R, and c = 2n - x - b.

- c is in [n]: x and b are at most n and have different parity, so c >= 1. Also 2b > 2n - x and 2b <= 2n give x + b >= x + n - x/2 > n, so c < n.
- (x, b, c) is good: the sum is 2n, and a triple with sum 2n and all entries at most n satisfies the triangle inequalities.

So c is in C by (3), and c is odd. By (2) there are r₁ odd and t even in R with (r₁, t, c) good, and t >= y. If r₁ were large, then r₁ >= b and r₁ + t + c >= b + y + 2n - x - b = 2n + (y - x) > 2n, a contradiction. So by (7) r₁ is small.

**(10)** By (6), (7), (8), (9), R contains both small and large odd numbers. From now on a is the largest small odd number in R and b is the least large odd number in R. By (8), since r₁ >= b,

  b + y + x - a <= 2n.  (*)

**(11)** The triple (a, b, x) is not good by (1), and its sum is even. Since a < b, the inequality a <= b + x holds. So one of the following three holds.

**(12)** *a + b + x > 2n.* Adding (*) gives a + b + x + 2n > 2n + b + y + x - a, that is 2a > y > x. This contradicts that a is small.

**(13)** *x > a + b.* Adding (*) gives x + 2n > a + b + b + y + x - a, that is 2b < 2n - y < 2n - x. This contradicts that b is large.

**(14)** *b > a + x.* Then (*) gives x < b - a <= 2n - x - y, so y < 2n - 2x. The triple (x, x, y) is not good by (1), its sum is even, and x <= x + y holds. So y > 2x or 2x + y > 2n, and the second is excluded by y < 2n - 2x. Hence 2x < y < 2n - 2x, so 2x < n.

*(14a) The number n - x is in S.* It is in [n].

- It is not in R: n > 2x gives 2(n - x) >= x and 2(n - x) <= 2n - x, so (7) excludes it.
- It is not in C. Otherwise by (2) there are t, t' in R, t <= t', with (t, t', n - x) good. If both are small, t + t' < x < n - x. If both are large, t + t' + (n - x) > (2n - x) + (n - x) = 3n - 2x > 2n. If t is small and t' is large, t' - t > (n - x/2) - x/2 = n - x. In every case the triple is not good.

*(14b) End.* Both y and b are large elements of R; y is even and b is odd. Let r be the one with the parity of n. Then (x, n - x, r) is good: the sum n + r is even and at most 2n; r <= n = x + (n - x); and since 2r > 2n - x we have r > n - x and r > x (as r > n - x/2 and n > 2x), so x <= (n - x) + r and n - x <= x + r. As x and n - x are in S and r is in R, this contradicts (1).

All three cases of (11) are impossible. So the least even number of R ∪ S is not in S, hence it is in R. QED

## 4. What is checked by program

check_lemmas.py compares T with the graph for n <= 5, tests steps (1) to (7) and (14a) and the Proposition for all sets R with n <= 11, and the inequalities in steps (8) to (14b) for all numbers with n <= 32. verify.py lists all R(n)-fixed points for n <= 16.
