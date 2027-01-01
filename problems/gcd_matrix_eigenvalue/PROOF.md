# Proof: a lower bound for the largest eigenvalue of the gcd matrix

The question is from J. K. Merikoski, "Lower bounds for the largest eigenvalue of the gcd matrix on {1, 2, ..., n}", Czechoslovak Math. J. 66 (2016) 1027-1038.

Let G_n be the n x n matrix with the entries gcd(i,j), lambda_n its largest eigenvalue, s_n the sum of its entries, and v_n = (6/pi^2) n log n.

**Theorem.** For every n >= 1, s_n/n > v_n. Hence lambda_n > v_n.

The source conjectures lambda_n > v_n for all n (p. 1029) and mentions the stronger inequality s_n/n > v_n as suggested by examples (p. 1037). The second follows from the first because lambda_n is at least the Rayleigh quotient s_n/n of the vector of ones.

For n <= 2000 the inequality is checked by verify.py with whole numbers. The proof below is for n >= 2000. log is the natural logarithm, {t} the fractional part of t, gamma Euler's constant, tau(m) the number and sigma(m) the sum of the divisors of m, mu and phi are the functions of Moebius and Euler, and Z = zeta(2) = pi^2/6. All sums over m, k and e run over positive integers.

## 1. The sum of the divisor function

Let x >= 1 be real and D(x) the sum of tau(m) over m <= x. Then

**(1)** D(x) = x log x + (2 gamma - 1)x + Delta(x) with |Delta(x)| <= x^(1/2) + 1/4.

*Proof.* Put s = x^(1/2) and M = floor(s). Counting the pairs (a,b) with ab <= x gives D(x) = 2 sum_{k <= M} floor(x/k) - M^2. For the harmonic sum we have

  sum_{k <= s} 1/k = log s + gamma - ({s} - 1/2)/s + rho,  rho = integral from s to infinity of ({t} - 1/2) t^(-2) dt.

The function P(t) = ({t}^2 - {t})/2 is continuous, has the derivative {t} - 1/2 except at the integers, and lies between -1/8 and 0. Integrating by parts, rho = -P(s)/s^2 + 2 times the integral of P(t) t^(-3); the first term lies between 0 and 1/(8 s^2) and the second between -1/(8 s^2) and 0. So |rho| <= 1/(8x). With M = s - {s}

  D(x) = 2x(log s + gamma - ({s} - 1/2)/s + rho) - 2 sum_{k <= M} {x/k} - (s - {s})^2 = x log x + (2 gamma - 1)x + s - {s}^2 + 2x rho - 2 sum_{k <= M} {x/k}.

So Delta(x) = s - {s}^2 + 2x rho - 2 sum_{k <= M} {x/k}. Here 2x rho is at most 1/4 in absolute value, and the terms with {s}^2 and {x/k} are not positive. So Delta(x) <= s + 1/4, and since the last sum is at most M, Delta(x) >= s - {s}^2 - 1/4 - 2(s - {s}) >= -s - 1/4. QED

## 2. Two more sums

**(2)** For x >= 1 the sum of m tau(m) over m <= x differs from (x^2/2) log x + (gamma - 1/4)x^2 by at most (5/3)x^(3/2) + x/2.

*Proof.* The sum is x D(x) minus the integral of D from 1 to x. The main terms of (1) give x^2 log x + (2 gamma - 1)x^2 - (x^2/2) log x + x^2/4 - 1/4 - (2 gamma - 1)(x^2 - 1)/2, which is the expression in (2) plus gamma - 3/4. The terms with Delta are at most x(x^(1/2) + 1/4) + (2/3)(x^(3/2) - 1) + (x - 1)/4 = (5/3)x^(3/2) + x/2 - 11/12 in absolute value, and
|gamma - 3/4| < 11/12. QED

**(3)** For x >= 1 the sum of sigma(m) over m <= x differs from (Z/2)x^2 by at most (x/2)(3 + log x).

*Proof.* The sum is the sum over k <= x of N(N+1)/2 with N = floor(x/k). For y >= 1, floor(y)(floor(y) + 1)/2 lies between y(y-1)/2 and y(y+1)/2. So the sum differs from (x^2/2) sum_{k <= x} k^(-2) by at most (x/2) sum_{k <= x} 1/k <= (x/2)(1 + log x). As k^(-2) is at most the integral of t^(-2) from k - 1/2 to k + 1/2, the sum of k^(-2) over k > x is at most 1/(x - 1/2) <= 2/x, which changes the main
term by at most x. QED

## 3. The function g

For x >= 1 let g(x) be the sum of e floor(x/e)^2 over e <= x. As K^2 is the sum of 2k - 1 over k <= K, g(x) is the sum of e(2k - 1) over the pairs with ek <= x, that is, twice the sum in (2) minus the sum in (3). With c = 2 gamma - 1/2 - Z/2

**(4)** g(x) = x^2(log x + c) + E(x) with |E(x)| <= (10/3)x^(3/2) + (x/2)(5 + log x).

## 4. The sum s_n

Since gcd(i,j) is the sum of phi(d) over the common divisors d of i and j, s_n is the sum of phi(d) floor(n/d)^2 over d <= n. With phi(d) = sum of mu(m)e over the pairs with me = d

**(5)** s_n = sum over m <= n of mu(m) g(n/m).

We insert (4).

*The main terms.* We have sum mu(m)/m^2 = 1/Z and sum mu(m)(log m)/m^2 = zeta'(2)/Z^2 over all m >= 1; the second is minus the derivative of 1/zeta at 2. So the sum of mu(m)(n/m)^2(log(n/m) + c) over all m >= 1 is (n^2/Z)(log n + c - zeta'(2)/Z) = (6/pi^2)n^2 log n + kappa n^2 with kappa = (c - zeta'(2)/Z)/Z. The terms with m > n are together at most
n^2 sum_{m > n} (log(m/n) + |c|)/m^2. Here sum_{m > n} 1/m^2 <= 1/n, and as log(t/n)/t^2 grows up to its largest value 1/(2e n^2) and then falls, sum_{m > n} log(m/n)/m^2 is at most the integral 1/n plus 1/(2e n^2). With |c| < 0.17 these terms are at most 1.17n + 0.2 <= 2n.

*The error terms.* The sum of |E(n/m)| over m <= n is at most (10/3) zeta(3/2) n^(3/2) + (n/2)(5 + log n)(1 + log n).

With kappa > 0.244 and zeta(3/2) < 2.613 we get

**(6)** s_n - (6/pi^2) n^2 log n > n^2 (0.244 - 8.71 n^(-1/2) - (5 + log n)(1 + log n)/(2n) - 2/n).

The terms that are subtracted fall as n grows: the derivative of (5 + L)(1 + L)/n with L = log n has the sign of 1 - 4L - L^2. At n = 2000 their sum is less than 0.195 + 0.028 + 0.001 = 0.224. So the right side is positive for n >= 2000, and s_n/n > v_n. QED

## 5. The constants

c = -0.16803..., zeta'(2) = -0.93754..., zeta(3/2) = 2.61237..., kappa = 0.24434... (digits cut off, not rounded). `check_lemmas.py` computes them with bounds for the rest of each series.

## 6. Remark

The proof gives s_n = (6/pi^2) n^2 log n + kappa n^2 + O(n^(3/2)), with an explicit error. The asymptotic formula itself is known (Haukkanen and Toth, arXiv:1707.09473, with a better error term); the explicit bound is what the question needs.
