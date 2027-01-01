# Proof: the best way to load a one-dimensional mixer

The source is K. Uchimura, T. Yoshizawa, K. Shimura, "An optimization problem in a finite Markov chain applied to solid particle mixing", J. Oper. Res. Soc. Japan 26 (1983) 85-104.

**Model.** There are n >= 2 cells 0, ..., n-1 in a row. In one step a particle in cell i moves to cell i - 1 and to cell i + 1 with probability q each, and stays with probability r = 1 - 2q, where 0 < q <= 1/2. A move over an end of the row leaves the particle in its cell. Let P be the matrix of transition probabilities. (The source calls the probability to stay p and assumes 1/2 <= p < 1, that is 0 < q <= 1/4.)

A load is a vector x of zeros and ones, where 1 stands for the first kind of particles. After N steps the expected concentrations are x P^N. If x has h ones, they tend to the uniform mixture (h/n, ..., h/n). Let V_N(x) be the squared Euclidean distance of x P^N from the uniform mixture. A load is *best* after N steps among a class of loads if it has the least V_N in this class. A *half load* has n/2 ones, n even.

**The pattern.** Let n be even. The pattern is the half load 1001 1001 1001 ..., cut after n cells, and we also call its complement 0110 0110 ... a pattern. If n is not a multiple of 4, the last group is cut in the middle: 100110 for n = 6. The pattern has n/2 ones also in this case.

**What the source proves and asks.** Let u_0, ..., u_(n-1) be the eigenvectors of P given below, in the order of falling eigenvalues. The source compares half loads by the first index k >= 1 with <x, u_k> not 0: the larger this index, the better; and if it is the same, the load with the smaller |<x, u_k>| is better (u_k normalized). Its theorem says that for n = 2^m, m >= 2, the best half loads in this sense are the two patterns. On p. 100 it says that a similar theorem has not been obtained for other n. For odd n there are no half loads.

**Theorem 1.** Let n >= 2 be even. The two patterns are orthogonal to u_1, ..., u_(n/2-1), and no other half load is. So in the sense of the source the two patterns are the only best half loads, for every even n.

**Theorem 2.** Let n >= 2 be even, and compare all half loads.

(a) If 1/3 < q <= 1/2, the two patterns are the only best half loads after N steps, for every N >= 1. If q = 1/3, they are best for every N >= 1, and they are the only best ones for N >= 2.
(b) If q < 1/3 and n >= 4, the only best half loads after one step are the alternating ones, 1010... and 0101...
(c) If q < 1/3 and N >= 1 + (3n)^(1/3) (1 - 2q)/q, the two patterns are the only best half loads after N steps.
(d) For every q: if the patterns are best after M >= 1 steps, they are best after every larger number of steps. If they are the only best ones after M steps, they are the only best ones after every larger number of steps.

So for each q there is a first step from which on the patterns are the only best half loads. `verify.py` computes it for small n; for the main case q = 1/4 of the source it is 2 for n = 4 and 3 for n = 6, 8, 10, 12, 14, while the bound in (c) gives between 6 and 8.

**Theorem 3 (one third of the cells).** Let n be a multiple of 3 and compare all loads with n/3 ones. For every N >= 1 and every 0 < q <= 1/2 the load 010 010 ... 010 is best after N steps, with V_N = (2n/9)(1 - 3q)^(2N). If q < 1/2, it is the only best one. The complement 101 101 ... 101 has the same properties among the loads with 2n/3 ones.

**Theorem 4 (closed loop).** Let n >= 4 cells form a circle, n even, with the same probabilities q, q and 1 - 2q and no ends, and compare all half loads. If q <= 1/3, the alternating load is best after every number N >= 1 of steps, with V_N = (n/4)(1 - 4q)^(2N). If q >= 1/3 and n is a multiple of 4, the load 0011 0011 ... is best after every number N >= 1 of steps, with V_N = (n/4)(1 - 2q)^(2N).

## 1. Set-up

For a vector y let (Ay)_i = y_(i-1) + y_(i+1), where y_(-1) = y_0 and y_n = y_(n-1). This describes the ends of the row: P = (1 - 2q) I + qA, and P is symmetric. For k = 0, ..., n-1 let

  u_k(i) = cos(pi k (2i+1)/(2n)), c_k = cos(pi k/n).

By the addition theorem u_k(i-1) + u_k(i+1) = 2 c_k u_k(i), also at the ends, because the function j -> cos(pi k (2j+1)/(2n)) takes equal values at j = -1 and 0, and at j = n-1 and n. So A u_k = 2 c_k u_k, and P u_k = l_k u_k with

  l_k = 1 - 2q + 2q c_k.

The c_k are different, so the u_k are orthogonal, and l_0 = 1 > l_1 > ... > l_(n-1). The vector u_0 is constant.

For a vector y let e_k(y) be the squared length of its projection on u_k. The uniform mixture is the projection of x on u_0, so

  (1) V_N(x) = sum over k >= 1 of e_k(x) l_k^(2N).

**Lemma 5.** Let E = e_1 + ... + e_(n-1) > 0. Then V_N/E >= (V_M/E)^(N/M) for N >= M >= 1.

*Proof.* This is the inequality between the power means with exponents N and M of the numbers l_k^2 >= 0 with the weights e_k/E. QED

For half loads we use the vector of signs y = 2x - (1, ..., 1). It has sum 0, so e_0(y) = 0, and e_k(y) = 4 e_k(x) for k >= 1. We write V_N(y) = 4 V_N(x); this is the squared length of P^N y. Here E = |y|^2 = n for every half load.

Let y* = (+, -, -, +, +, -, -, +, ...) be the sign vector of the pattern. In y* the sign at i + 1 is minus the sign at i - 1 for 1 <= i <= n-2; at the left end y_1 = -y_0; and at the right end y_(n-2) = -y_(n-1), because n is even (the equal neighbours of y* stand at the places (i, i+1) with i odd). So Ay* = 0. As the c_k are different and only c_(n/2) = 0, y* is a multiple of u_(n/2). In particular it is orthogonal to u_0, so the pattern is a half load, and

  (2) V_N(y*) = n (1 - 2q)^(2N).

Conversely, if a sign vector y has Ay = 0, then y_1 = -y_0 and y_(i+1) = -y_(i-1), so y = y* or y = -y*.

## 2. The main lemma, and Theorem 1

**Lemma 6.** Let n >= 2, where n may be odd, and let y be any vector of n signs, whose sum need not be 0. If n is even, let y be different from y* and -y*. Then

  sum over k = 0, ..., n-1 of e_k(y) c_k^3 (1 + c_k)^2 >= 1/8.

*Proof.* Extend y to the circle of 2n places, that is to the integers modulo 2n, by Y_j = y_j and Y_(2n-1-j) = y_j for 0 <= j < n. So Y_(-1-j) = Y_j for all j. Let S be the shift (SY)_j = Y_(j+1). The even extension of Ay is (S + S^(-1)) Y, and scalar products of extended vectors on the circle are twice those on the row. So for every polynomial f,

  (3) <Y, f((S + S^(-1))/2) Y> = 2 * sum over k of e_k(y) f(c_k).

Let x_j = Y_j + Y_(j+1) + Y_(j+2) + Y_(j+3), so x = (1 + S)(1 + S^2) Y, and let R_h = sum over j of x_j x_(j+h). On a wave of frequency v, with c = cos v, the operator (1 + S)(1 + S^2) has the squared modulus (2 + 2c)(2 + 2 cos 2v) = (2 + 2c) 4c^2, and R_0 + 2R_1 + R_2 multiplies this by 1 + 2 cos v + cos 2v = 2c(1 + c). So (3) gives

  (4) R_0 + 2R_1 + R_2 = 32 * sum over k of e_k(y) c_k^3 (1 + c_k)^2.

We show that the left side is at least 4.

*R_1 >= 0.* Each x_j is one of 0, 2, -2, 4, -4, and x_(j+1) - x_j = Y_(j+4) - Y_j is 0, 2 or -2. If x_j and x_(j+1) had opposite signs, they would differ by at least 4. So all products x_j x_(j+1) are >= 0.

*R_0 + R_2 >= 4.* We have

  (5) R_0 + R_2 = (1/2) * sum over j of (x_j + x_(j+2))^2.

Suppose first that all terms are 0. Then (1 + S^2)(1 + S)(1 + S^2) Y = 0. This operator vanishes on exactly the same waves as (1 + S)(1 + S^2), so x = 0. Then Y_(j+4) = Y_j for all j. The four places -2, -1, 0, 1 carry the values y_1, y_0, y_0, y_1, so 2(y_0 + y_1) = 0 and y_1 = -y_0. With period 4 this gives y = y_0 (+, -, -, +, +, -, -, ...). At the right end Y_n = Y_(n-1), so the places n-1 and n carry equal signs. In this pattern equal neighbours stand only at the places (i, i+1) with i odd. So n - 1 is odd, n is even, and y is y* or -y*. This was excluded.

So some term z_j = x_j + x_(j+2) = Y_j + Y_(j+1) + 2Y_(j+2) + 2Y_(j+3) + Y_(j+4) + Y_(j+5) is not 0. It is an even number, so its square is at least 4. Since Y_(-1-i) = Y_i, we have z_(-6-j) = z_j. If -6-j and j are different modulo 2n, there are two such terms, and R_0 + R_2 >= (4 + 4)/2 = 4. If they are equal modulo 2n, then Y_(j+5) = Y_j, Y_(j+4) = Y_(j+1) and Y_(j+3) = Y_(j+2), so z_j = 2(Y_j + Y_(j+1) + 2Y_(j+2)). The sum in brackets is even, so z_j is a multiple of 4 and not 0, and R_0 + R_2 >= 16/2 = 8.

So the left side of (4) is at least 4, and 4/32 = 1/8. QED

*Proof of Theorem 1.* The vector y* is a multiple of u_(n/2), so the patterns are orthogonal to u_1, ..., u_(n/2-1). Let y be the sign vector of another half load. Then e_0(y) = 0. In the sum of Lemma 6 the terms with c_k <= 0 are <= 0, so some k with c_k > 0, that is k < n/2, has e_k(y) > 0, and k is not 0. So this half load is not orthogonal to all of u_1, ..., u_(n/2-1). In the sense of the source, the first index k with <x, u_k> not 0 is n/2 for the patterns and smaller for every other half load. QED

## 3. Proof of Theorem 2

Let y be the sign vector of a half load and s = Ay. Then s_i is 0, 2 or -2, and (Py)_i = (1 - 2q) y_i + q s_i. As y_i^2 = 1,

  (6) ((Py)_i)^2 = (1 - 2q + q y_i s_i)^2, with y_i s_i one of -2, 0, 2,

so each term is (1 - 4q)^2, (1 - 2q)^2 or 1.

*(d)* Let the patterns be best after M steps, and let y be another half load. By (2), V_M(y) >= n (1-2q)^(2M). By Lemma 5 with E = n, V_N(y) >= n (V_M(y)/n)^(N/M) >= n (1-2q)^(2N) = V_N(y*) for N >= M. If the first inequality is strict, so is the last one.

*(a)* Let q > 1/3. Then 4q - 1 > 1 - 2q >= 0, so every term in (6) is at least (1 - 2q)^2, with equality only if s_i = 0. So V_1(y) >= n(1-2q)^2 = V_1(y*), with equality only if Ay = 0, that is y = y* or -y*. So the patterns are the only best half loads after one step, and (d) gives all N.

Let q = 1/3. Then (1 - 4q)^2 = (1 - 2q)^2 = 1/9, so again V_1(y) >= n/9 = V_1(y*), and by (d) the patterns are best for all N. Suppose V_N(y) = n/9^N for some N >= 2. By Lemma 5 with M = 1, n/9^N = V_N(y) >= n (V_1(y)/n)^N >= n/9^N. So there is equality in the power mean inequality with N > 1, and V_1(y) = n/9. So l_k^2 = 1/9 for all k with e_k(y) > 0. As l_k = (1 + 2c_k)/3, this means c_k = 0 or c_k = -1. The value -1 does not occur for k <= n-1. So y is a multiple of u_(n/2), and y = y* or -y*.

*(b)* Let q < 1/3 and n >= 4. Then (1 - 4q)^2 < (1 - 2q)^2 < 1, because 4q - 1 < 1 - 2q. At the two ends y_0 s_0 = 1 + y_0 y_1 and y_(n-1) s_(n-1) = 1 + y_(n-1) y_(n-2) are 0 or 2. So V_1(y) >= 2(1 - 2q)^2 + (n - 2)(1 - 4q)^2, with equality only if y_i s_i = -2 for 1 <= i <= n-2, that is, if both neighbours of each inner cell have the other sign. This means that y alternates. Then the terms at the ends are (1 - 2q)^2, so there is equality.

*(c)* Let q < 1/3, and let y be a half load other than the patterns. As (1 + c_k)^2 <= 4 and the terms with c_k <= 0 in Lemma 6 are <= 0, the sum of e_k(y) c_k^3 over all k with c_k > 0 is at least 1/32. As e_0(y) = 0, all these modes count in (1). Put a = 2q/(1 - 2q). Then l_k = (1 - 2q)(1 + a c_k), and for c_k > 0 the binomial theorem gives (1 + a c_k)^(2N) >= C(2N, 3) a^3 c_k^3, where C(2N, 3) is the binomial coefficient. So

  (7) V_N(y) >= (1 - 2q)^(2N) C(2N, 3) a^3/32.

For N >= 2, C(2N, 3) = 2N(2N-1)(2N-2)/6 > (2N-2)^3/6. So V_N(y) > (1 - 2q)^(2N) (2N-2)^3 a^3/192, and this is at least n (1 - 2q)^(2N) = V_N(y*) as soon as 2N - 2 >= (192 n)^(1/3)/a = 4 (3n)^(1/3) (1 - 2q)/(2q), that is N >= 1 + (3n)^(1/3) (1 - 2q)/q. This number is larger than 1, so N >= 2 holds. QED

## 4. Proof of Theorem 3

Let x be a load with h = n/3 ones and s = Ax. The s_i are integers >= 0. Their sum is 2h, because A is symmetric and each row of A has the sum 2. So <s, s> >= 2h, and <x, s> >= 0. Hence

  |Px|^2 = (1-2q)^2 h + 2q(1-2q) <x, s> + q^2 <s, s> >= h [(1-2q)^2 + 2q^2],

and, as h^2/n = h/3,

  (8) V_1(x) = |Px|^2 - h^2/n >= h [(1-2q)^2 + 2q^2 - 1/3] = (2h/3)(1 - 3q)^2.

Here E = h - h^2/n = 2h/3, so Lemma 5 with M = 1 gives V_N(x) >= (2h/3)(1 - 3q)^(2N) for all N >= 1.

For x = 010 010 ... 010 let y = 3x - (1, ..., 1) = (-1, 2, -1, -1, 2, -1, ...). Then Ay = -y: at a cell with 2 both neighbours are -1; at a cell with -1 one neighbour is 2 and the other one, or the cell itself at an end of the row, is -1. So Py = (1 - 3q) y, and V_N(x) = |y|^2 (1 - 3q)^(2N)/9 = (6h/9)(1 - 3q)^(2N). This is the lower bound.

*Uniqueness for q < 1/2.* Let V_N(x) be equal to the lower bound for some N >= 1. Then V_1(x) is equal to the bound in (8): if 1 - 3q is not 0, by Lemma 5; and if 1 - 3q = 0, then V_N(x) = 0, so l_k = 0 whenever e_k(x) > 0 and k >= 1, and V_1(x) = 0. As q(1 - 2q) > 0, it follows that <x, s> = 0 and <s, s> = 2h = sum of the s_i, so each s_i is 0 or 1. The h cells with x_i = 1 have s_i = 0. So the other 2h cells carry the whole sum 2h, and each of them has s_i = 1. If x_0 = 1, then s_0 = x_0 + x_1 >= 1, a contradiction. So x_0 = 0 and 1 = s_0 = x_0 + x_1 gives x_1 = 1. Then s_1 = 0 gives x_2 = 0. Now s_2 = 1 gives x_3 = 0, because x_1 = 1; and s_3 = 1 gives x_4 = 1, because x_2 = 0. Then s_4 = 0 gives x_5 = 0, and so on with period 3. So x = 010 010 ... 010.

The complement of a load has the same V_N, which gives the last sentence of the theorem. QED

For q = 1/2 there are other best loads: for n = 3 the load 100 is as good as 010.

## 5. Proof of Theorem 4

On the circle let (Ay)_i = y_(i-1) + y_(i+1) with indices modulo n, and P = (1 - 2q) I + qA. P is symmetric, so there is an orthogonal basis of eigenvectors, one of them constant, and (1) and Lemma 5 hold with these. For the sign vector y of a half load (6) holds in every cell. The least of the three numbers (1-4q)^2, (1-2q)^2 and 1 is the first one if q <= 1/3 and the second one if q >= 1/3. So V_1(y) >= n(1-4q)^2 or V_1(y) >= n(1-2q)^2, and by Lemma 5 V_N(y) >= n(1-4q)^(2N) or V_N(y) >= n(1-2q)^(2N). The alternating vector has Ay = -2y and reaches the first bound. If 4 divides n, the vector of 0011 0011 ... has Ay = 0 and reaches the second one. Finally V_N(x) = V_N(y)/4. QED

So the row differs from the circle only by its two ends. For q < 1/3 the alternating load is best on the circle for all times. On the row it leaves slow components at the ends, and in the end 1001 1001 ... wins.

## 6. What is checked by program

`check_lemmas.py` moves the loads cell by cell from the definition of the chain and compares: the eigenvectors, (1), Lemma 5 and (2); identities (4) and (5) and the inequality of Lemma 6 for all sign vectors with n <= 11, also for odd n; all parts of Theorem 2 for all half loads with n <= 10 and several q, with fractions; (7); Theorem 3 for n = 3, 6, 9; Theorem 4 for n = 4, 6, 8. Eigenvectors and the numbers e_k are floating-point numbers, everything else is exact.

`verify.py` checks Theorem 1 for all even n <= 16 exactly, with polynomials modulo a cyclotomic polynomial, and the first steps of Theorem 2 for small n with integers.
