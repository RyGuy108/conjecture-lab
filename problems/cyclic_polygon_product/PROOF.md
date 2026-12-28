# Proof: the area of a cyclic polygon and the product of the numbers s - a_i

The statement is the strongest case of Question 3.5, inequality (21), of H.-T. Ku, M.-C. Ku and X.-M. Zhang, Bull. Austral. Math. Soc. 56 (1997) 409-420. It is stated as a conjecture of Zhang in A. R. Chouikha, arXiv:math/0103210v1, Conjecture 2, p. 5.

**Theorem.** Let n >= 5, and let a convex n-gon inscribed in a circle have sides a_1, ..., a_n > 0, semiperimeter s and area A. Then

    (1)   A  <=  (n/(n-2))^2 / (n tan(pi/n)) * ( (s - a_1)(s - a_2)...(s - a_n) )^(2/n),

with equality only for the regular n-gon.

For n = 4 both sides of (1) are equal for every cyclic quadrilateral, by Brahmagupta's formula. The proof moves two sides at a time towards each other. Section 5 rests on six inequalities in one variable and one number in Lemma 8, which verify.py proves in rational
arithmetic; everything else is by hand.

## 1. Notation

For numbers a_1, ..., a_n >= 0, each less than s = (a_1 + ... + a_n)/2, there is one cyclic convex polygon with these sides, up to the order of the sides, where sides of length 0 are left out. This is well known; a proof is at the end of this section. Its radius R and the numbers t_i in [0, pi) are determined by

    (2)   a_i = 2R sin t_i,   t_1 + ... + t_n = pi.

At least three of the t_i are positive. The t_i are half the central angles; a longest side has the largest t_i, and that t_i may be more than pi/2. The area is A = (R^2/2) sum sin 2t_i, also when the centre lies outside. Both sides of (1) make sense for such
*degenerate* n-gons, and depend continuously on the a_i. R and the t_i are smooth functions of the a_i, by the implicit function theorem for (2), used in a full neighbourhood also where some a_i = 0 (there t_i takes both signs). Take t_1 as a largest angle. If the derivative of (2) vanishes in a direction (dR, dt_i) with da_i = 0, then cos t_i dt_i = -sin t_i dR/R for all i and sum dt_i = 0. If t_1 = pi/2, this gives dR = 0 and then all dt_i = 0. Otherwise
dR sum tan t_i = 0, and sum tan t_i is not 0: it is positive if all t_i < pi/2, and if t_1 > pi/2, then tan t_1 = -tan(t_2 + ... + t_n) < -(tan t_2 + ... + tan t_n), since at least two of these are positive.

Put b_i = s - a_i > 0. By scaling we may take s = 1 when that helps; then 0 < b_i <= 1.

For the two sides a_1 and a_2 write q = t_1 + t_2, d = (t_1 - t_2)/2, T = tan(q/2), B = pi - q = t_3 + ... + t_n. As a third side exists, 0 < B, and q > 0 if a_1 > 0. Let X = sum over i >= 3 of sin t_i. With R = 1:

    (3)   s = X + 2 sin(q/2) cos d,   b_1 b_2 = X^2 - 4 cos^2(q/2) sin^2 d,
    (4)   A = (1/2) sum_{i>=3} sin 2t_i + sin q (1 - 2 sin^2 d).

Indeed sin t_1 + sin t_2 = 2 sin(q/2) cos d and sin t_1 - sin t_2 = 2 cos(q/2) sin d, so b_1 = X - 2 cos(q/2) sin d and b_2 = X + 2 cos(q/2) sin d.

**Lemma 1.** Let a_1 + a_2 be fixed, with the other sides fixed too, and p = a_1 a_2. Then dA/dp = T/2 and d(b_1 b_2)/dp = 1.

*Proof.* The second is b_1 b_2 = s^2 - s(a_1 + a_2) + p. For the first, dA/da_i = R cos t_i: by A = (R^2/2) sum sin 2t_i and (2), dA = R dR sum sin 2t_i + R^2 sum cos 2t_i dt_i, and da_i = 2 dR sin t_i + 2R cos t_i dt_i, so
sum R cos t_i da_i = R dR sum sin 2t_i + 2R^2 sum cos^2 t_i dt_i, which is the same because sum dt_i = 0. Now let a_1 = c + z and a_2 = c - z. Then dA/dz = R(cos t_1 - cos t_2) = -2R sin(q/2) sin d, and dp/dz = -2z = -(a_1 - a_2) = -4R cos(q/2) sin d.
Divide; for d = 0 take the limit. QED

*(2) has exactly one solution.* Let a_1 be a largest side. As a_1 < s, at least two of the other a_i are positive. Put u = 1/(2R), so 0 < u <= 1/a_1, and h(u) = sum_{i>=2} arcsin(a_i u). In (2) at most one t_i is larger than pi/2, and then its side is longer than every other one, because sin t_i is the sine of the sum of the others. So t_i = arcsin(a_i u) for i >= 2, and there are two kinds of solutions:

- t_1 = arcsin(a_1 u) <= pi/2 and arcsin(a_1 u) + h(u) = pi. The left side increases strictly from 0, so there is one such u if h(1/a_1) >= pi/2, and none otherwise.
- t_1 = pi - arcsin(a_1 u) > pi/2, so u < 1/a_1 and f(u) := h(u) - arcsin(a_1 u) = 0. Here f(u) > 0 for small u, as f'(0) = 2(s - a_1) > 0. At a zero of f in (0, 1/a_1), u f'(u) = sum_{i>=2} tan t_i - tan(sum_{i>=2} t_i) < 0, since at least two of these t_i are positive and their sum is less than pi/2. So f changes from positive to negative at each zero, and there is at most one; there is one if f(1/a_1) < 0, that is h(1/a_1) < pi/2.
  If h(1/a_1) >= pi/2, there is none: after a zero f would stay negative, so f(1/a_1) = 0. Then every a_i with i >= 2 is less than a_1, because two sides a_1 and a third positive one give h(1/a_1) > pi/2. So f'(u) tends to minus infinity as u tends to 1/a_1, and f is positive just before 1/a_1, not negative.

So there is always exactly one solution. The polygon with the central angles 2t_i in a circle of radius R has the given sides, and every cyclic convex polygon with these sides gives a solution.

## 2. Merging two angles

**Lemma 2.** Let k >= 1 and t_1, ..., t_k >= 0 with sum B < pi. Then

    (5)   (sum sin t_i)^2  <=  tan(B/2) [ (1/2) sum sin 2t_i + sin B ].

*Proof.* For one angle both sides are sin^2 B, since tan(B/2)(cos B + 1) = sin B. We show that the right side minus the left side does not grow when two of the angles are replaced by their sum and 0. Let the two angles be m + e and m - e with 0 <= e <= m, put
x = cos e and c = cos m, so c <= x <= 1, and let X_0 be the sum of the sines of the other angles, whose sum is 2v = B - 2m. The two sines sum to 2x sin m, and half the sum of the sines of the doubled angles is sin 2m (2x^2 - 1); after merging x is replaced by c. So the
difference falls by

    (6)   2 tan(B/2) sin 2m (x^2 - c^2) - 4 sin m (x - c) X_0 - 4 sin^2 m (x^2 - c^2)  =  4 sin m (x - c) [ (x + c) sin(v)/cos(B/2) - X_0 ],

because c tan(B/2) - sin m = sin(B/2 - m)/cos(B/2). Here X_0 <= 2v and x + c >= 2c, so (6) is >= 0 if sin v cos m >= v cos(m + v). As m, v >= 0 and m + v = B/2 < pi/2, we have cos(m + v) <= cos m cos v, and v cos v <= sin v. QED

**Lemma 3.** A >= b_1 b_2 T for every two sides of a (possibly degenerate) cyclic polygon.

*Proof.* If q = 0, then T = 0. Let q > 0 and put R = 1. Lemma 2 for t_3, ..., t_n, with tan(B/2) = 1/T and sin B = sin q, gives T X^2 <= (1/2) sum_{i>=3} sin 2t_i + sin q. By (3), b_1 b_2 T = T X^2 - 2 sin q sin^2 d. Compare with (4). QED

**Lemma 4.** For n >= 4, A^2 <= b_1 b_2 ... b_n s^(4-n). (This is the right-hand inequality in P. Levy's problem of 1966; see STATEMENT.md for its history.)

*Proof.* Let s = 1. For n = 4 there is equality, by Brahmagupta's formula, also with sides 0 (Heron). Let n >= 5 and let a_1, a_2 be two smallest sides; if one of them is 0, leave it out. Their sum is at most 4/n < 1. Keep the sum and let p = a_1 a_2 decrease to 0; all sides stay below s. By
Lemma 1 and Lemma 3, d/dp (log A - (1/2) log(b_1 b_2)) = T/(2A) - 1/(2 b_1 b_2) <= 0, so A^2/(b_1...b_n) does not fall. At the end one side is 0 and its b_i is 1, which leaves an (n-1)-gon. By induction the last value is at most 1. QED

**Lemma 5.** Let n >= 5 and s = 1. The function H = log A - (2/n) sum log b_i on the set of all (a_1, ..., a_n) with sum 2 and 0 <= a_i < 1 has a maximum.

*Proof.* By Lemma 4, H <= (1/2 - 2/n) sum log b_i. All b_i are at most 1 and 1/2 > 2/n, so H tends to minus infinity when some a_i tends to 1. So the values above a given one lie over a compact set, and H is continuous. QED

## 3. The one inequality that is needed

**Proposition 6.** Let n >= 5, let a_1 be a longest side of a possibly degenerate cyclic n-gon and let a_2 < a_1 be another side, a_2 = 0 allowed. Then

    (7)   A < (n/4) b_1 b_2 T.

*Proof of the Theorem from Proposition 6.* Take a maximum of H from Lemma 5 and suppose that not all sides are equal. Choose a longest side a_1 and a side a_2 < a_1. By Lemma 1, moving them towards each other with a_1 + a_2 fixed, so that p grows, changes H at the rate
dH/dp = T/(2A) - (2/n)/(b_1 b_2) > 0. This contradicts the maximum. So the maximum is attained only when all sides are 2/n. There b_i = 1 - 2/n and A = 1/(n tan(pi/n)), which is the equality case of (1). QED

By (3), (4) and 4T cos^2(q/2) = 2 sin q, (7) says with R = 1 that O > 0, where

    (8)   O = (n/4) T X^2 - (1/2) sum_{i>=3} sin 2t_i - sin q (1 + ((n-4)/2) sin^2 d).

Note 0 < d <= q/2 < pi/2, with d = q/2 only if t_2 = 0.

## 4. Proposition 6 for q >= 4/3

Merge t_3, ..., t_n step by step, each time the two largest of them that are left, until one angle B is left; n, q and d do not change. In one step let the two angles be m + e and m - e, x = cos e, c = cos m, and let v and X_0 be as in Lemma 2, w = m + v = B/2. The computation of (6), with T = cot w,
gives that O falls by 4 sin m (x - c) K, where

    (9)   K sin w = (x + c) [ ((n-4)/4) cos w sin m - sin v ] + (n/4) X_0 cos w.

**Lemma 7.** If q >= 4/3, then K > 0 in every step in which both angles are positive.

*Proof.* If v = 0, then K sin w = (x + c)((n-4)/4) cos w sin m > 0. Let v > 0. If the bracket in (9) is >= 0, then K > 0, since X_0 > 0. Otherwise the right side of (9) is smallest for x = 1. The other angles are at most m - e <= m, and sin(y)/y decreases, so with S = sin(m)/m we have
X_0 >= 2v S. There are N = n - 4 >= 1 of them, if angles that are 0 are counted too, also those left by earlier steps; each is at most m, so 2v <= N m. With sin v <= v and C = cos w,

    K sin w  >=  (1 + c)( N C m S/4 - v ) + (1 + N/4) 2v S C.

Put N m >= 2v in the first bracket and N >= 1 in the second term:

    (10)   K sin w / v  >=  -(1 + c) + C S ( (1 + c)/2 + 5/2 )  =  -(1 + c) + C S (6 + c)/2.

Now S = cos(m/2) sin(m/2)/(m/2) >= cos^2(m/2) = (1 + c)/2, as sin y >= y cos y. And c >= C, as m <= w. So (10) is positive if C (6 + C) > 4, that is C > sqrt(13) - 3 = 0.6055... Here C = cos(B/2) = sin(q/2) >= sin(2/3) > 2/3 - (2/3)^3/6 = 50/81 = 0.617... QED

After the last step X = sin B = sin q, and (8) becomes, with cos B = 2 sin^2(q/2) - 1 and T sin q = 2 sin^2(q/2),

    (11)   O = sin q [ (n/2) sin^2(q/2) - cos B - 1 - ((n-4)/2) sin^2 d ] = ((n-4)/2) sin q ( sin^2(q/2) - sin^2 d )  >=  0.

If t_2 > 0, this is positive. If t_2 = 0, at least two of t_3, ..., t_n are positive, since the polygon has at least three sides; so in at least one step both angles are positive, and there O fell by a positive amount. In both cases O > 0 at the start.

## 5. Proposition 6 for q <= 4/3

All t_i are at most t_1 <= q. So B = t_3 + ... + t_n <= (n - 2) q, that is

    (12)   n >= 1 + pi/q.

As q <= 4/3 < pi/2, B > q. The sine is concave on [0, q], so sin t_i >= t_i sin(q)/q and X >= B sin(q)/q > sin q. By sin^2 d <= sin^2(q/2), O >= O_n, where O_n is (8) with sin^2 d replaced by sin^2(q/2). For fixed angles O_n increases with the number n in (8), also for real n: by T sin^2 q = 2 sin q sin^2(q/2) the coefficient
of n is (T/4)(X^2 - sin^2 q) > 0. So **O_n >= O_nu for every real nu <= n**, with the same angles t_3, ..., t_n. Here O_nu is only the formula (8) with n replaced by nu; no polygon with nu sides is meant.

Let nu >= 4 and a > 0. From X^2 >= 2hX - h^2 with h = 2a/(nu T),

    (13)   O_nu >= sum_{i>=3} g(t_i) - a^2/(nu T) - sin q (1 + ((nu-4)/2) sin^2(q/2)),   g(t) = a sin t - (1/2) sin 2t.

**Lemma 8.** (i) If 0 < a <= 3, then g(t) >= (a - 1) t for 0 <= t <= 4/3. (ii) If a = 2, then g is convex on [0, 1].

*Proof.* (i) says t - (1/2) sin 2t >= a (t - sin t), and the right side grows with a, so let a = 3. The function 3 sin t - (1/2) sin 2t - 2t is 0 at 0 and has the derivative 3 cos t - cos 2t - 2 = (2 cos t - 1)(1 - cos t), which is >= 0 up to pi/3 and negative after that. So its least value on [0, 4/3] is at 0 or at 4/3, and at 4/3 it is
0.0205... > 0 (verify.py). (ii) The second derivative is 2 sin t (2 cos t - 1) >= 0 for t <= pi/3, and 1 < pi/3. QED

With Lemma 8(i), (13) gives O_nu >= L(a, nu, q), and for a = 2 and q <= 1 Jensen's inequality for the n - 2 angles t_3, ..., t_n gives O_n >= M(n, q), where

    (14)   L(a, nu, q) = (a - 1)(pi - q) - a^2/(nu T) - sin q (1 + ((nu-4)/2) sin^2(q/2)),
    (15)   M(n, q) = 2(n-2) sin((pi-q)/(n-2)) - ((n-2)/2) sin(2(pi-q)/(n-2)) - 4/(nT) - sin q (1 + ((n-4)/2) sin^2(q/2)).

**Lemma 9.** (verify.py)

| | n | q | inequality |
| --- | --- | --- | --- |
| A | all n >= 5 | 1 <= q <= 4/3 | L(3, 5, q) > 0 |
| B | n = 5 | pi/4 <= q <= 1 | M(5, q) > 0 |
| C | all n >= 6 | 7/10 <= q <= 1 | L(3, 6, q) > 0 |
| D | n = 6 | pi/5 <= q <= 7/10 | M(6, q) > 0 |
| E | all n >= 7 | pi/6 <= q <= 7/10 | L(5/2, 7, q) > 0 |
| F | all n >= 7 | 0 < q <= pi/6 | L(5/2, 1 + pi/q, q) > 0 |

By (12), q >= pi/4 for n = 5 and q >= pi/5 for n = 6, and in case F the number nu = 1 + pi/q >= 7 is at most n. So the table covers all n >= 5 and all q <= 4/3, and O >= O_n > 0 in each case. This proves Proposition 6 and the Theorem. QED

In case F, 1/(nu T) = q/((pi + q) T) and (nu - 4)/2 = (pi - 3q)/(2q). With tan(q/2) >= q/2 + q^3/24, sin q <= q - q^3/6 + q^5/120, sin(q) sin^2(q/2) <= q^3/4,

    (16)   L(5/2, 1 + pi/q, q)  >=  (3/2)(pi - q) - (25/4)/((pi + q)(1/2 + q^2/24)) - (q - q^3/6 + q^5/120) - (pi - 3q) q^2/8,

and verify.py shows that the right side is positive on [0, pi/6], the end 0 included.

*How verify.py proves Lemma 9.* It cuts the range of q into short intervals [u, v] with rational ends. On [u, v] the first term of (14) is smallest at v, T is smallest at u, and sin q and sin^2(q/2) are largest at v. In (15) the sum of the first two terms increases with pi - q, because its derivative
in that variable is 2 cos y - cos 2y = 1 + 2 cos y - 2 cos^2 y > 0 with y = (pi-q)/(n-2) in (0, pi/2). In (16) each term is bounded at the end where it is worst, and the two factors of the last term are bounded separately. Sines and cosines are enclosed by partial sums of their alternating series, and pi by 3.14159265 and 3.14159266, all in fractions.

## 6. What is not shown

- Inequality (22) of the source, the companion with harmonic means, is not treated here; the source says that it fails for some polygons.
- (1) is not claimed to be new. X.-M. Zhang's papers of 1997 and 1998 have not been read (STATEMENT.md).

## 7. What the program checks

verify.py proves Lemma 9 and the number in Lemma 8; for case F of Lemma 9 it proves that the right side of (16) is positive, and (16) itself is by hand. check_lemmas.py tests the identities (3), (4), (6), (9), (11) by computer algebra or at random points, and Lemmas 1 to 4, 7 and 8, Proposition 6, (13) to (16) and the Theorem at random polygons in floating point, from the definitions.
