# Proof: Sibuya's (3.5) for Stirling numbers of the second kind

The statement is (3.5) of M. Sibuya, "Log-concavity of Stirling numbers and unimodality of Stirling distributions", Ann. Inst. Statist. Math. 40
(1988), p. 699, where it is "numerically suggested" and not proved.

S(n, m) is the number of partitions of an n-element set into m non-empty blocks, for n >= 1. The facts used about it are S(n, n) = 1, S(n, n-1) = n(n-1)/2,
S(n, 0) = S(n, n+1) = 0, S(n, m) > 0 for 1 <= m <= n, and

    (0)   S(n+1, m) = m S(n, m) + S(n, m-1)      (n >= 1, m >= 1).

**Theorem.** For all integers 2 <= m <= n-1,

    (1)   (m-1)^2 (n-m) S(n, m)^2  >  m^2 (n-m+1) S(n, m-1) S(n, m+1).

Dividing by positive numbers, (1) says that a_m > a_{m+1}, where a_m = (m-1)^2/(n-m+1) * S(n, m)/S(n, m-1). So (1) for all m is
exactly Sibuya's statement: a_m, m = 2, ..., n, is strictly decreasing.

The proof takes an inequality of Gy (Lemma 1; a short proof is included), turns it into a lower bound on S(n, m)^2 with a term in
S(n, m-1)/S(n, m) (Lemma 2), and bounds that ratio from below by induction (Lemma 4).

## 1. Gy's inequality

**Lemma 1** (Gy). For 2 <= m <= n,

    (2)   (m-1) S(n, m) S(n+1, m)  >=  (m+1) S(n+1, m+1) S(n, m-1).

This is the case (n, p, j) -> (n+1, m+1, m) of S(p-1, j-1) S(n-1, p-1) S(n, j) >= S(p, j) S(n, p) S(n-1, j-1), 1 <= j <= p <= n, conjectured by Gy (Integers 26 (2026),
A108, Conjecture 2.1) and proved by him in full (Corollary 1.1 of the preprint doi:10.5281/zenodo.22960306) with a bijection. The proof below is a
special case of another one, in the public repository EvanDashRust/Conjecture-Killers (`notes/gy-stirling-proof.md`).

*Proof.* Put H_d(k) = S(k+d, k) for d >= 0, k >= 1, and H_d(0) = 0 for d >= 1. Then H_0(k) = 1, H_1(k) = k(k+1)/2, all H_d(k) with k >= 1 are positive, and (0) gives

    (3)   H_d(k) - H_d(k-1) = k H_{d-1}(k)      (d >= 1, k >= 1).

Let F_d(k) = H_d(k+1) H_1(k) and Q_d(k) = F_d(k)/H_{d+1}(k) for k >= 1. We show by induction on d that Q_d is weakly decreasing in k. Q_0 = 1.
Let d >= 1. By (3), for k >= 1, with F_d(0) = 0,

    F_d(k) - F_d(k-1) = [H_d(k+1) - H_d(k)] H_1(k) + H_d(k) [H_1(k) - H_1(k-1)] = (k+1) H_{d-1}(k+1) H_1(k) + k H_d(k),

and H_{d+1}(k) - H_{d+1}(k-1) = k H_d(k). The quotient of the two differences is

    (4)   [F_d(k) - F_d(k-1)] / [H_{d+1}(k) - H_{d+1}(k-1)] = (1 + 1/k) Q_{d-1}(k) + 1,

which is weakly decreasing in k, as Q_{d-1} is positive and weakly decreasing. Since F_d(0) = H_{d+1}(0) = 0, Q_d(k) is the mean of the first k of
these quotients, with the positive weights j H_d(j), j = 1, ..., k. Such means of a weakly decreasing sequence are weakly decreasing. This proves the claim for d.

Now take d = n-m >= 0 and compare k = m-1 >= 1 with k = m: Q_d(m-1) >= Q_d(m) reads

    S(n, m) (m-1)m/2 / S(n, m-1)  >=  S(n+1, m+1) m(m+1)/2 / S(n+1, m),

which is (2). ∎

**Lemma 2.** For 2 <= m <= n,

    (5)   m(m-1) S(n, m)^2  >=  (m+1)^2 S(n, m+1) S(n, m-1) + 2 S(n, m) S(n, m-1).

*Proof.* Put S(n+1, m) = m S(n, m) + S(n, m-1) and S(n+1, m+1) = (m+1) S(n, m+1) + S(n, m) into (2) and collect the terms S(n, m) S(n, m-1). ∎

(5) is inequality (2.4) of Gy's paper in Integers.

## 2. What is left to show

From here on d = n-m, and for m >= 2, d >= 0

    R(m, d) = S(m+d, m-1) / S(m+d, m) > 0,
    f(m, d) = (m-1) [m^3 - d(m^2-m-1)] / (2 m^2 (d+1)).

**Lemma 3.** Let m >= 2 and d >= 1. If R(m, d) > f(m, d), then (1) holds for n = m+d.

*Proof.* Write S = S(n, m). By (5), S(n, m-1) S(n, m+1) <= S^2 [m(m-1) - 2R(m, d)] / (m+1)^2. So (1) follows from

    (m-1)^2 (m+1)^2 d  >  m^2 (d+1) [m(m-1) - 2R(m, d)],

that is, from 2 m^2 (d+1) R(m, d) > (m-1) [m^3 (d+1) - d (m-1)(m+1)^2]. As (m-1)(m+1)^2 = m^3 + m^2 - m - 1, the bracket is
m^3 - d(m^2-m-1), and the condition is R(m, d) > f(m, d). ∎

## 3. The ratio R for m >= 4

**Lemma 4.** R(m, d) >= f(m, d) for all m >= 4 and d >= 0, with strict inequality for d >= 1.

*Proof.* For d = 0 both sides are m(m-1)/2. Let n = m+d. Divide (0) for S(n+1, m-1) and for S(n+1, m) by S(n, m), and use
S(n, m-2)/S(n, m) = R(m-1, d+1) R(m, d). This gives, for m >= 3 and d >= 0,

    (6)   R(m, d+1) = R(m, d) [m - 1 + R(m-1, d+1)] / [m + R(m, d)].

*Row m = 4.* f(4, d) = 3(64 - 11d)/(32(d+1)) is negative for d >= 6, and R > 0. For d = 1, ..., 5 (n = 5, ..., 9):

| d | R(4, d) | f(4, d) |
| --- | --- | --- |
| 1 | 25/10 | 159/64 |
| 2 | 90/65 | 21/16 |
| 3 | 301/350 | 93/128 |
| 4 | 966/1701 | 3/8 |
| 5 | 3025/7770 | 9/64 |

and R(4, d) > f(4, d) in each line (left sides rounded down, right sides up: 2.5 > 2.485, 1.384 > 1.313, 0.86 > 0.727, 0.567 > 0.375, 0.389 > 0.141).

*Rows m >= 5.* Let m >= 5, and let the lemma hold for m-1 (all d) and for (m, d). We show R(m, d+1) > f(m, d+1). If f(m, d+1) <= 0
there is nothing to show. Otherwise m^3 - (d+1)(m^2-m-1) > 0, and then r = f(m, d) > f(m, d+1) > 0, because in f(m, .) the numerator goes down
and the denominator goes up. Let r' = f(m-1, d+1). The right side of (6) is increasing in R(m, d) (as x/(m+x) is, and m - 1 + R(m-1, d+1) > 0), and then, with the
positive factor r/(m+r), increasing in R(m-1, d+1). With R(m, d) >= r and R(m-1, d+1) >= r' (r' may be negative),

    R(m, d+1)  >=  r [m - 1 + R(m-1, d+1)] / (m + r)  >=  r (m - 1 + r') / (m + r).

It remains to see that r(m-1+r') > f(m, d+1)(m+r). Expanding,

    (7)   r (m-1+r') - f(m, d+1) (m+r)  =  { d [m^5(m-3) + 2m^4 + 3m^3 - 4m^2 - m + 1] + m^3 [m^2(m-1)(m-3) - 1] } / (4 m^4 (m-1)(d+2)).

For m >= 4 both square brackets are positive: 2m^4 > 4m^2, 3m^3 > m, and m^2(m-1)(m-3) >= 48. So (7) is positive for every d >= 0. ∎

## 4. End of the proof

*m >= 4.* Lemma 4 and Lemma 3.

*m = 2 and m = 3.* f(2, d) = (8-d)/(8(d+1)) <= 0 for d >= 8 and f(3, d) = (27-5d)/(9(d+1)) < 0 for d >= 6, while R > 0. So Lemma 3 gives (1) for these d.
The remaining cases are d = 1, ..., 7 for m = 2 and d = 1, ..., 5 for m = 3 (R > f fails in some of them, so (1) is computed):

| m = 2, n | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| left side of (1) | 9 | 98 | 675 | 3844 | 19845 | 96774 | 455175 |
| right side of (1) | 8 | 72 | 400 | 1800 | 7224 | 27048 | 96800 |

| m = 3, n | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- |
| left side of (1) | 144 | 5000 | 97200 | 1449616 | 18663120 |
| right side of (1) | 126 | 4050 | 72540 | 992250 | 11665458 |

In each column the left side is larger. ∎

## 5. Remarks (not used above)

- **How far this goes beyond known results.** Theorem 3.1 of Sibuya's paper has (3.2), which is (1) with the factor (m+1)/(m-1) in place of m^2/(m-1)^2 (also strict),
  and Gy showed that (5) implies (3.2), by a lower bound on S(n, m)/S(n, m+1) of the same kind as Lemma 4. The new factor is the old one times
  m^2/(m^2-1). So the theorem is a small sharpening of a known inequality, and the step from (5) to it is short. By the computation in Lemma 3, R > f is
  exactly what (5) needs to give (1); the point is that the induction closes for this f.
- **The constant.** For m = n-1 the left side of (1) divided by the right side is 3n(n-2)/((n-1)(3n-5)), as S(n, n-2) = n(n-1)(n-2)(3n-5)/24. This tends to 1. So (1) with
  a constant c > 1 on the right side is false.
- For d >= 1, R(m, d) > f(m, d) fails exactly for (m, d) = (2, 1), ..., (2, 7), (3, 1), (3, 2). There (5) alone does not give (1), so some finite check is needed.

## 6. Checks by program

`check_lemmas.py` computes the Stirling numbers from the definition (set partitions counted one by one for n <= 9) and by inclusion and exclusion for larger n, and
compares both sides of (0) to (7), the tables and the remarks with them. Multiplied by 4 m^4 (m-1)^2 (d+1)(d+2),
(7) is an identity between polynomials of degree at most 10 in m and at most 2 in d; it is tested on a grid of 20 by 10 points, which proves it. The inductions themselves are checked only by reading.
