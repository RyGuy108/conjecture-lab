# Proof: maps that preserve a polynomial and are not linear

P is a homogeneous polynomial in n variables over a field F. L_P is the span of the gradients of P at the points of F^n. rad P is the set of all u in F^n with P(a + cu) = P(a) for all a in F^n and c in F. A map phi: F^n -> F^n preserves P if

  P(x + cy) = P(phi(x) + c phi(y)) for all x, y in F^n and c in F.

Yurkov's Theorem 5.5 says that such a phi is linear modulo rad P, if deg P < |F| and dim L_P + dim rad P = n. (There two maps phi and psi are allowed.)

**Theorem 1.** The condition on dim L_P cannot be dropped. For every prime p and every perfect field F of characteristic p with more than 2p - 1 elements there are a homogeneous polynomial P of degree 2p - 1 in 2p + 2 variables with rad P = 0 and a map that preserves P and is not additive.

**Theorem 2.** The condition deg P < |F| cannot be dropped. For every finite field F there are a homogeneous polynomial P with rad P = 0 and dim L_P equal to the number of variables, and a map that preserves P and is not additive.

For p = 2 the polynomial of Theorem 1 is the determinant of symmetric 3 x 3 matrices.

## 1. Theorem 2

*|F| = 2.* P = x_1 x_2 x_3. Let phi exchange (1, 0, 0) and (0, 1, 1) and fix the other six vectors. P(z) = 1 only for z = u = (1, 1, 1). phi is a bijection with phi(u) = u and phi(x + u) = phi(x) + u. So P(phi(x)) = P(x), which is the case c = 0. For c = 1: P(phi(x) + phi(y)) = 1 means phi(y) = phi(x) + u = phi(x + u), so y = x + u, so P(x + y) = 1. phi is not additive: (1, 0, 0) + (0, 1, 0) = (1, 1, 0), but the sum of the images is (0, 0, 1). The gradients (x_2 x_3, x_1 x_3, x_1 x_2) span F^3. If u is in rad P, then P(a + u) = P(a) for all a, and only u = 0 has this property, because P is 1 at one point only.

*|F| = q >= 3.* Let N be a quadratic form in 2 variables over F without zeros other than 0. There is one: let K be the field with q^2 elements and 1, w a basis of K over F, and N(x_1, x_2) = z^(q+1) for z = x_1 + x_2 w. This is z times z^q = x_1 + x_2 w^q, so it is a quadratic form, its coefficients 1, w + w^q and w^(q+1) are in F because they do not change when they are raised to the power q, and it is 0 only for z = 0. Let P = N^(q-1), of degree 2(q-1) >= q. Then P(0) = 0 and P(x) = 1 for x != 0. Fix k in F other than 0 and 1 and a vector e != 0, and let phi(x) = kx on the line F e and phi(x) = x elsewhere. phi is a bijection with phi(cx) = c phi(x). So phi(x) + c phi(y) = 0 means phi(x) = phi(-cy), so x + cy = 0. So phi preserves P. It is not additive: take v not in F e; then phi(e + v) = e + v, but phi(e) + phi(v) = ke + v. The gradient of P at x != 0 is (q-1) N(x)^(q-2) times the gradient of N, and x -> gradient of N at x is an invertible linear map, since N has no zeros other than 0 (for even q, N = x^2 + rxy + sy^2 with r != 0). So dim L_P = 2. And rad P = 0: take a = 0. QED

## 2. Theorem 1: the polynomial

The variables are x_1, x_2, x_3, a_1, ..., a_(p-1), b_0, ..., b_(p-1), and

  P = x_1^(p-1) x_2^(p-1) x_3 + x_3 * sum over j = 1..p-1 of x_1^(p-1-j) x_2^(j-1) a_j^p - sum over j = 0..p-1 of x_1^(p-1-j) x_2^j b_j^p.

For p = 2 it is x_1 x_2 x_3 + x_3 a_1^2 + x_1 b_0^2 + x_2 b_1^2, the determinant of [[x_1, a_1, b_1], [a_1, x_2, b_0], [b_1, b_0, x_3]] in characteristic 2.

For z in F^3 put L(z; a, b) = sum over j = 1..p-1 of z_1^(p-1-j) z_2^(j-1) z_3 a_j - sum over j = 0..p-1 of z_1^(p-1-j) z_2^j b_j. For v in F^3 let s(v) = (a, b) with a_j = v_1^j v_2^(p-j) and b_j = v_1^j v_2^(p-1-j) v_3, and H(z; v) = L(z; s(v)). In H(z; z) all terms are M = z_1^(p-1) z_2^(p-1) z_3 up to the sign, so H(z; z) = (p-1)M - pM = -M. F is perfect, so p-th roots exist and are unique, and taking them is additive. With z_i = x_i^(1/p) we get

**(1)** P(x, a, b) = ( L(z; a, b) - H(z; z) )^p.

**(2)** If z = v + mw, with v, w in F^3 and m in F, then H(z; v) + m^p H(z; w) = H(z; z).

*Proof of (2).* This is an identity of polynomials in v, w and m. Put l(v) = z_2 v_1 - z_1 v_2 and g(v) = z_3 v_2 - z_2 v_3. In characteristic p the binomial coefficient C(p-1, j) is (-1)^j, so (A - B)^(p-1) is the sum of A^j B^(p-1-j) over j = 0..p-1. For A = z_2 v_1 and B = z_1 v_2 this gives

  sum over j = 0..p-1 of z_1^(p-1-j) z_2^j b_j = v_3 l(v)^(p-1),  z_2 * sum over j = 1..p-1 of z_1^(p-1-j) z_2^(j-1) a_j = v_2 (l(v)^(p-1) - (z_1 v_2)^(p-1)).

So z_2 H(z; v) = z_3 v_2 (l(v)^(p-1) - (z_1 v_2)^(p-1)) - z_2 v_3 l(v)^(p-1) = l(v)^(p-1) g(v) - z_3 z_1^(p-1) v_2^p. The functions l and g are linear and l(z) = g(z) = 0. So l(v) = -m l(w) and g(v) = -m g(w), and

  l(v)^(p-1) g(v) + m^p l(w)^(p-1) g(w) = ((-1)^p + 1) m^p l(w)^(p-1) g(w) = 0

in characteristic p. As v_2^p + m^p w_2^p = z_2^p, z_2 times the left side of (2) is -z_3 z_1^(p-1) z_2^p = z_2 H(z; z). Cancel z_2. QED

## 3. Theorem 1: the map

Let k be in F, k != 0, 1. With v_i = x_i^(1/p) let

  phi_k(x, (a, b)) = (x, k(a, b) + (1 - k) s(v)).

Let X = (x, a, b), Y = (y, a', b'), c in F, m = c^(1/p), v_i = x_i^(1/p), w_i = y_i^(1/p) and z = v + mw, so z_i = (x_i + c y_i)^(1/p). By (1), the linearity of L in (a, b), and (2),

  P(phi_k(X) + c phi_k(Y))^(1/p) = k L(z; (a, b) + c(a', b')) + (1 - k)[H(z; v) + m^p H(z; w)] - H(z; z)
   = k [L(z; (a, b) + c(a', b')) - H(z; z)] = k P(X + cY)^(1/p).

Let D be the linear map that multiplies x_3 by k^(-p) and every b_j by k^(-1) and fixes the other coordinates. Each term of P gets the factor k^(-p). So phi = D phi_k preserves P. Its coordinate a_1 is k a_1 + (1 - k)(x_1 x_2^(p-1))^(1/p), and x_1 x_2^(p-1) is not additive. So phi is not additive: the point with x_1 = 1 and the point with x_2 = 1, all other coordinates 0, have images with a_1 = 0, and the image of their sum has a_1 = 1 - k, which is not 0.

## 4. Theorem 1: rad P

The degree of P is 2p - 1 < |F|. Let u = (x', a', b') be in rad P. Write P(x, a, b) = e(x) + (sum of d_j(x) a_j^p) - (sum of c_j(x) b_j^p). For all x, comparing the change of P(X + u) = P(X) when b_j goes from 0 to 1, we get c_j(x + x') = c_j(x), and in the same way d_j(x + x') = d_j(x). The case c_0 = x_1^(p-1) at x_1 = 0 gives x'_1 = 0. The case c_(p-1) = x_2^(p-1) gives x'_2 = 0. The case d_1 = x_3 x_1^(p-2) at x_1 = 1, x_3 = 0 gives x'_3 = 0. So x' = 0. Then (1) with a = b = 0 gives L(z; a', b') = 0 for all z in F^3. The monomials in L are different and have degree at most p - 1 in each variable, less than |F|. So a' = b' = 0, and rad P = 0.

As P depends on a_j and b_j only through p-th powers, its gradients have at most three entries other than 0, so dim L_P <= 3 < 2p + 2. The condition that was dropped fails, as it must. QED
