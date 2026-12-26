# Proof, part 3: the ground states below h*, and only one jump

Written 2026-12-25. Read once by a second agent of the same model on 2026-12-25: no wrong step, small repairs, which are in this text. Account D read it on another model on
2026-12-25 and found no error in the text; the code of the interval programs was then read line by line by a helper of account D on that model, and every recorded box and patch was proved again in ball arithmetic with separate code (RESULT.md, Review). It has been read by no person. The proof uses a rigorous computation of about 12 minutes, which is not run in CI.

Parts 1 and 2 are in PROOF.md. They show that the magnetization jumps at one field h*, and find all ground states above h*. This part finds all ground
states at the fields 0 < h < h* and with that excludes every other jump.

**[C]** marks a fact that a program establishes with interval arithmetic that rounds outwards; the program is named, and all of them are in
`single_jump/`. Everything else is proved here or in PROOF.md. The last section says what has to be trusted.

## Not checked by program

`check_lemmas.py` (with `check_lowfield.py`) computes both sides of the statements and displayed formulas below on explicit states and points, from
the definitions, in floating point, and changes each formula in turn to see that the test notices it. It is a test at finitely many points, not a
proof. These steps it does not test:

- Propositions X, T and P for all points of their domains. The programs in `single_jump/` do that; the test looks at about a hundred points.
- Lemma L5 for power series. The test uses it at single points t, where the series are numbers. That the algebra W is complete, and that its elements
  are analytic, is standard.
- Lemma L6, that a quotient of determinants without a zero keeps its sign on a patch, and Lemma L7, that the class is a manifold near s*. The test
  compares Phi' and Phi'' with difference quotients, and computes the rank of the three functionals.
- Lemma L9: the O(h^6) is seen as a quotient that stays bounded at five fields, and the ring of invariants is tested through averages of monomials.
  The implicit function theorem in (ii) and the contraction in (v) are used numerically, not tested as statements.
- "Use of Lemma L9" (coefficients that vanish as functions), the convexity argument along a segment near the axis, and the closure argument in section
  5.
- The rounding analysis in "Second check of the boxes". The section on trust.

# 1. Setting and result

## Notation

The states are those of STATEMENT.md. The letters below have the meaning given here, also where PROOF.md uses the same letter for something else.

- r = sqrt 5 and phi = (1 + r)/2.
- A is the adjacency matrix of the icosahedron graph. The dot is the usual inner product, in R^3 or in R^12, and 1 is the vector of ones in R^12.
- A state is a 12 x 3 matrix s with rows s_v = (x_v, y_v, z_v) of length 1. Its columns are x, y, z in R^12. So

      H_h(s) = (x.Ax + y.Ay + z.Az)/2 - h 1.z,    M(s) = 1.z,    E(h) = min over the states of H_h.

- N is the 12 x 3 matrix whose rows N_v are the cyclic shifts of (0, +-1, +-phi), divided by sqrt(phi^2 + 1). They are the vertices of a regular
  icosahedron on the unit sphere. The vertices of the graph are labelled by them.
- h* is the field of PROOF.md, part 1. Three facts from there are used.
  - (P1) 2.93806 < h* < 2.93808, and every ground state at every h < h* has M < a := 4.7228 (Theorem, part (b)).
  - (P2) E is differentiable at every h > h*, and E(h*) = E_u(h*) with E_u(h) = -5r - 2h - 5(h - 1)^2/(4 + r) (Corollary 11 (a), Theorem 10 (c)).
  - (P3) E is not differentiable at h*, and M jumps there (Theorem, part (c)).

**Facts [C, exact arithmetic in Z[phi]: exact.py].**

- (F1) A_uv = 1 exactly if N_u.N_v = -1/r, and the graph given by this rule is the icosahedron graph. All other products N_u.N_v are 1, -1 or 1/r.
- (F2) AN = -r N, N^T N = 4 I and 1^T N = 0. The eigenvalues of A are 5, r, -1, -r. The multiplicity of -r is 3, so its eigenspace is the column space
  of N, and N has rank 3.
- (F3) The matrices N_v N_v^T span the space Sym(3) of symmetric 3 x 3 matrices.
- (F4) The reflections in the planes with normals (1,0,0), (0,1,0) and (phi^2, phi, -1) permute the vectors N_v. For e = (u,w,t) let the chamber be
  the cone u >= 0, w >= 0, u phi^2 + w phi <= t. Its outward unit normals have the inner products 0, -phi/2, -1/2, so its dihedral angles are pi/2,
  pi/5 and pi/3. Hence the three reflections generate the group I_h of order 120, the symmetry group of the icosahedron, and the chamber is a
  fundamental domain for it. I_h permutes the N_v and so, by (F1), acts by automorphisms of the graph. It contains -1.
- (F5) Let e3 = (phi^-2, 0, 1), a 3-fold axis. The numbers N_v.e3 take four values c_1 < c_2 < c_3 < c_4 with c_4 = -c_1 and c_3 = -c_2 > 0, each on
  three vertices; these triples are the layers 1 to 4. The unit azimuth vector of v is the projection of N_v to the plane orthogonal to e3, divided by
  its length, as a vector in R^2 whose first axis lies in the mirror plane w = 0. A vertex v of layer i has J_ij neighbours in layer j, and the sum of
  their unit azimuth vectors is K_ij times that of v, with

      J = [0 1 2 2; 1 2 0 2; 2 0 2 1; 2 2 1 0],    K = [0 -1 -1 1; -1 -1 0 -1; -1 0 -1 -1; 1 -1 -1 0].

  The three azimuth vectors of a layer are 120 degrees apart, so they add up to 0.

**The triangle of axes.** D = {(u,w): u >= 0, w >= 0, u phi^2 + w phi <= 1}. Its corners are (0,0), a 2-fold axis; (phi^-2, 0), which is e3; and (0,
1/phi), a 5-fold axis. For (u,w) in D write e = (u,w,1) and m = m_e = Ne, a vector in R^12. Eight of the numbers m_v are never 0, those with N_v a
multiple of (0, +-1, +-phi) or (+-phi, 0, +-1), because w < phi and u phi < 1. "e in D" means (u,w) in D.

**The class of an axis.** C(e) is the set of the states s with m.x = 0 and m.y = 0. For s in C(e) let alpha(s) = m.z. Let

    Phi(h,e,alpha) = the minimum of H_h(s) over all s in C(e) with alpha(s) = alpha,

for those alpha for which there is such a state.

**4-theta states.** For angles t_1, ..., t_4 the 4-theta state gives a vertex v in layer i the spin with z_v = cos t_i and (x_v, y_v) = sin t_i times
the unit azimuth vector of v. By (F5) it lies in C(e3), its magnetization is 3 sum cos t_i, and its energy is

    g_h(t) = (3/2) sum over i, j of (J_ij cos t_i cos t_j + K_ij sin t_i sin t_j) - 3h sum over i of cos t_i.

At each h in [0, TOP], TOP = 24069/8192 = 2.93811..., one critical point of g_h is singled out in section 4: the analytic branch that starts at h = 0
with cos t_i = c_i/|e3|. Its state is called s3(h), and F_3(h) = H_h(s3(h)) and M_3(h) = M(s3(h)).

## Result

**Theorem L.**

- (i) E(h) = F_3(h) for 0 <= h <= h*.
- (ii) For 0 < h < h* the ground states are exactly the images of the 4-theta state s3(h) under the automorphisms of the graph and under O(2), that
  is, rotations about the field and reflections in planes that contain it. In particular they all have the same magnetization M_3(h).
- (iii) E is differentiable at every h > 0 except at h*, and it is not differentiable at h*. So there is exactly one field h > 0 at which the
  magnetization of the ground states jumps.

**Corollary L10 [C: corollary.cpp].** M_3' lies between 1.524 and 2.273 on [0, TOP], so the magnetization of the ground states increases strictly on
(0, h*). Further

    2.93806899745 < h* < 2.93806899747,    4.71461490 < M_3(h*) < 4.71461491,    5.10783815 < mu(h*) < 5.10783816,

where mu(h) = 2 + 10 (h - 1)/(4 + r) is the magnetization above h* (PROOF.md, Theorem 10). The magnetization jumps from M_3(h*) to mu(h*), and the
size of the jump lies between 0.39322324 and 0.39322325.

## Plan

A state is put into a class C(e) (Lemma L1). In a class, a diagonal matrix of multipliers gives a lower bound for the energy (Lemma L2). Section 2
uses it to exclude all (h, e, alpha) outside a thin tube around one value of alpha. In the tube, section 3 shows that Phi is the energy of a critical
point and strictly convex in alpha. So its minimum over alpha is one number F(h,e), and section 4 shows F(h,e) > F(h,e3) = F_3(h) for every other
axis. Section 5 checks that the pieces fit together, and section 6 draws the conclusion.

## Two lemmas on classes

**Lemma L1 (every state has an axis).** Every state is mapped by an automorphism of the graph to a state that lies in C(e) for some e in D and has
alpha >= 0. For every state in a class C(e) with e in D, |alpha| <= sum over v of |m_v| < 9.

Proof. N^T x and N^T y are two vectors in R^3, so some e other than 0 is orthogonal to both; if there are several, take any. Then Ne.x = Ne.y = 0. Let
g be in I_h, N_pi(v) = g N_v, and let s' be the state with s'_pi(v) = s_v. Then N^T x' = sum of x_v N_pi(v) = g N^T x, and the same for y. So ge is
orthogonal to N^T x' and N^T y'. By (F4) we can choose g with ge in the chamber. There t > 0, because t = 0 forces u = w = 0. Scaling gives e =
(u,w,1) with (u,w) in D. Now take g = -1. It maps N^T z to -N^T z and so changes the sign of alpha = e.N^T z, and it keeps N^T x and N^T y orthogonal
to e. So alpha >= 0 can be reached.

The bound |alpha| <= sum |m_v| holds since |z_v| <= 1. Its right side is a convex function of (u,w), and at the corners (0,0), (49/128, 0), (0, 5/8)
of a triangle that contains D it is less than 9 ([C]: x.cpp). QED

**Lemma L2 (dual bound).** Let L be a real diagonal 12 x 12 matrix, C = A + L, and s in C(e) with alpha(s) = alpha. Suppose p.Cp >= 0 for all p in
R^12 orthogonal to m. Then

    H_h(s) >= D_L(h,e,alpha) := -(tr L)/2 + inf over all z in R^12 with m.z = alpha of (z.Cz/2 - h 1.z).

Proof. As |s_v| = 1, H_h(s) = (x.Cx + y.Cy + z.Cz)/2 - (tr L)/2 - h 1.z. Here x and y are orthogonal to m, so x.Cx >= 0 and y.Cy >= 0. QED

*Addition (when the bound is attained).* Suppose moreover that Cx = -n1 m, Cy = -n2 m and Cz = h1 - n3 m for real numbers n1, n2, n3. Then H_h(s) =
D_L(h,e,alpha) = Phi(h,e,alpha). If in addition p.Cp > 0 for all p orthogonal to m that are not in span(x,y), then the states s' in C(e) with
alpha(s') = alpha and H_h(s') = H_h(s) are exactly those with x', y' and z' - z in span(x,y).

Proof. x.Cx = -n1 m.x = 0, and y.Cy = 0 in the same way. The function k(z) = z.Cz/2 - h 1.z is convex on the affine space m.z = alpha, since C >= 0 on
the vectors orthogonal to m. Its gradient at z is -n3 m, which is orthogonal to that space, so z is a minimum of k on it. This gives H_h(s) = D_L, and
by the first part no state of the class with the same alpha has less energy. For a state s' of the same class and alpha, k(z') - k(z) = (z' - z).C(z'
- z)/2, so

    H_h(s') - H_h(s) = (x'.Cx' + y'.Cy' + (z' - z).C(z' - z))/2,

and x', y', z' - z are orthogonal to m. All three terms are >= 0. So equality means that all three are 0, that is, x', y', z' - z lie in span(x,y).
Conversely p.Cp = 0 for p in span(x,y), because Cx and Cy are multiples of m. QED

# 2. Exclusion outside a tube

Let m* = N(0,0,1)^T and dm = N(u,w,0)^T, so m = m* + dm. By (F2) |m*|^2 = 4, dm.m* = 0 and 1.m* = 0. A box is a product of four intervals for p =
(h,u,w,alpha).

**Lemma L3 (boxes).** Let L be a real diagonal matrix, C = A + L, kappa = m*.Cm*, q = Cm*, and let U be an affine function of h. For p = (h,u,w,alpha)
and y in R^12 orthogonal to m* let b = alpha - dm.y and

    psi(p,y) = y.Cy/2 + (b/4) q.y + kappa b^2/32 - h 1.y - (tr L)/2 - U(h).

Let p_c be the centre of a box, b_c = alpha_c - dm_c.y, and let psi_1 be psi with kappa b^2 replaced by kappa (2 b b_c - b_c^2). Put psi~ = psi if
kappa <= 0, and psi~ = psi_1 if kappa >= 0. If psi~(p,y) > 0 at the 16 corners p of the box for all y orthogonal to m*, then H_h(s) > U(h) for all
points (h,u,w,alpha) of the box and all states s in C(e), e = (u,w,1), with alpha(s) = alpha.

Proof. The vectors z with m.z = alpha are exactly z = (b/4) m* + y with y orthogonal to m* and b = alpha - dm.y, and for them z.Cz/2 - h 1.z - (tr
L)/2 - U(h) = psi(p,y). Fix y. Then b is an affine function of p, and b_c is constant. If kappa <= 0, psi is an affine function of p plus a concave
function of b. If kappa >= 0, psi_1 is affine in p, and psi_1 <= psi because b^2 >= 2 b b_c - b_c^2. In both cases psi~(.,y) is concave on the box, so
it is at least the smallest of its values at the 16 corners, and

    psi(p,y) >= psi~(p,y) > 0    for all p in the box and all y orthogonal to m*.

Now fix p. The quadratic function psi(p,.) is bounded below, so its quadratic part is >= 0. That part is p'.Cp'/2 with p' = y - (dm.y/4) m*. These p'
are orthogonal to m, since m.p' = dm.y - (dm.y/4) 4 = 0, and y -> p' is injective from the 11-dimensional space orthogonal to m* to the 11-dimensional
space orthogonal to m, so it is onto. Hence C >= 0 on the vectors orthogonal to m, and Lemma L2 gives H_h(s) - U(h) >= inf over y of psi(p,y). A
quadratic function that is bounded below attains its infimum, so this infimum is positive. QED

**The function U.** For a box with centre field h_c let s_c be a 4-theta state in which all tan(t_i/2) are floating-point numbers, so that it is an
exact state, close to s3(h_c). Let F_c = H_{h_c}(s_c) and M_c = M(s_c). Then

    E(h) <= H_h(s_c) = F_c - (h - h_c) M_c =: U(h).

**Proposition X [C: x.cpp].** Let HX = 1485/512 = 2.900390625. For 0 <= h <= HX, e in D and 0 <= alpha <= 9 at least one of the following holds.

- (h,u,w,alpha) lies in an accepted box: H_h(s) > U(h) >= E(h) for all s in C(e) with alpha(s) = alpha, so there is no ground state among them;
- alpha > sum |m_v|, so there is no such state (Lemma L1);
- (h,u,w,alpha) lies in one of finitely many boxes called tube boxes.

A second cover, of the slab [HX - 1/2048, HX], which is used at h = HX only, has the same three kinds of boxes, and for its accepted boxes H_h(s) > U(h) + 0.0036.

How it is shown. The program bisects the boxes [slab of h] x [0, 49/128] x [0, 5/8] x [0, 9], which contain D since 49/128 > phi^-2 and 5/8 > 1/phi.
All ends are dyadic numbers, hence exact. The record is the bisection tree with a letter for each leaf: S, the box is certainly outside D; A, alpha >
max of sum |m_v|, which is the maximum of a convex function and so taken at the corners; T, a tube box; O or Q, an accepted box, with 12 multipliers,
the diagonal of L, in 2^-10 Z or 2^-20 Z. At an accepted box the program encloses the 16 symmetric 12 x 12 matrices of the quadratic forms

    (eta, 1) -> 2 psi~(p, Q eta),    eta in R^11,

in intervals, where the columns of Q are an orthonormal basis of the space orthogonal to m*, and shows by Cholesky decomposition in interval
arithmetic that they are positive definite. If the interval of kappa contains 0 the box is refused. There are 63 slabs with 1,235,906 accepted boxes
and 114,468 tube boxes. Which boxes are called tube boxes is a free choice; section 5 deals with all of them.

**Lemma L4 (fields between HX and the jump).** Let s be a ground state at h with HX <= h < h*, in C(e) with e in D, and alpha = alpha(s) >= 0. Then
(HX,u,w,alpha) lies in a tube box of the second cover.

Proof. By (P1) M(s) < a. For the test state s_c of the box of the second cover that contains (HX,u,w,alpha),

    H_HX(s) = H_h(s) + (h - HX) M(s) <= H_h(s_c) + (h - HX) a = H_HX(s_c) + (h - HX)(a - M_c) <= U(HX) + 0.0036,

because h < h* < 2.93808 and (2.93808 - HX)(a - M_c) <= 0.0036 for every s_c that is used ([C]: x.cpp; the largest value is 0.0034943). So the box is
not accepted. It is not of the second kind either, since alpha <= sum |m_v|. QED

**Second check of the boxes.** `check_x.py` tests every accepted box again by another method, in doubles rounded to nearest with an error bound. It
writes y = P eta with another basis P of the space orthogonal to m*, which is not orthogonal, and uses the matrix V with the columns (P - m* (dm^T
P)/4) and alpha m*/4. Instead of psi~ it takes psi - kappa' (b - b_c)^2/32 with a number kappa' >= max(kappa, 0). This is <= psi, and it is concave in
p, because

    kappa b^2 - kappa' (b - b_c)^2 = kappa' (2 b b_c - b_c^2) - (kappa' - kappa) b^2.

The matrix of twice this form is V^T C V - (kappa'/16) k k^T, with k the coefficients of b - b_c, plus the linear and constant terms. Each entry is a
sum of products whose absolute values add up to less than K = 60 Lambda + 300 with Lambda = 5 + max |lam_v|, since |V_ij| <= 1.92, the column sums of
|V| are <= 15.8, |U| <= 22 and h |1^T V| <= 70. Each term goes through fewer than 100 roundings. So the error of the matrix has norm at most 12 * 100
u K with u = 2^-53. If the Cholesky decomposition of a symmetric n x n matrix X succeeds in floating point, then its least eigenvalue is at least
-gamma_{n+1} tr(X)/(1 - gamma_{n+1}), gamma_k = k u/(1 - k u) (N. Higham, Accuracy and Stability of Numerical Algorithms, 2nd ed., Theorem 10.5; S.
Rump, 2006). The program first subtracts twice the sum of these bounds, less than 5 * 10^-10, from the diagonal. All boxes pass.

# 3. The tube

## Critical points as zeros of a polynomial map

Fix e and h, and vectors x^, y^ in R^12 (they only fix the rotation about the field). The Lagrangian of the class problem at fixed alpha is

    Lag(X) = (sum over the edges uv of s_u.s_v) - h 1.z + (1/2) sum over v of lam_v (|s_v|^2 - 1)
             + n1 m.x + n2 m.y + n3 (m.z - alpha) + om (x.y^ - y.x^),

a function of the 52 unknowns X = (x, y, z, lam, n1, n2, n3, om). *System 3* is G(X) = 0, where G = grad Lag. *System 2* is the same without the
unknown n3 and its term, so alpha is free; it has 51 unknowns. G is a polynomial map of degree 2 in X. Its Jacobian DG is the Hessian of Lag, a
symmetric matrix. A zero consists of a state s with m.x = m.y = 0 (and m.z = alpha), the gauge condition x.y^ = y.x^, and multipliers with

    (A + L) x + n1 m + om y^ = 0,    (A + L) y + n2 m - om x^ = 0,    (A + L) z + n3 m = h 1,    L = diag(lam)

(n3 = 0 for system 2).

A *patch* is a box for the parameters, written with t_i in [-1,1] as (h,u,w) = centre + (radii times (t_0,t_1,t_2)), and for system 3 also alpha = A_0
+ g.(t_0,t_1,t_2) + q_0 t_3. On a patch the coefficients of G are polynomials of degree <= 1 in t, and those of its quadratic part Q are constants.

**Lemma L5 (Newton-Kantorovich).** Let W be the algebra of the power series in t with absolutely summable coefficients, with the l1 norm |.|_1 of the
coefficients. (It is a Banach algebra; its elements are continuous for |t_i| <= 1 and analytic inside.) Let X~ be a vector of n polynomials in t, J a
real n x n matrix and w_i > 0 weights. For v in W^n put |v| = max over i of |v_i|_1/w_i, and use the corresponding operator norm for matrices. Let

    Y >= |J G(X~)|,    Z1 >= |I - J DG(X~)|,    Z2 >= |J Q(d,d')| for all d, d' with |d|, |d'| <= 1,

where Q(d,d') is the symmetric bilinear map with Q(d,d) = Q(d). If rho > 0 satisfies Y + Z1 rho + Z2 rho^2 <= rho and Z1 + 2 Z2 rho < 1, then there is
exactly one X* in W^n with |X* - X~| <= rho and G(X*) = 0, and DG(X*(t)) is invertible for every t with all |t_i| <= 1. If moreover rho' >= rho and Z1
+ 2 Z2 rho' < 1, then for each fixed such t the map G has at most one zero in the ball of radius rho' around X~(t).

Proof. As G has degree 2 in X, G(X~ + d) = G(X~) + DG(X~) d + Q(d) exactly. Let T(d) = d - J G(X~ + d) = -J G(X~) + (I - J DG(X~)) d - J Q(d). For |d|
<= rho, |T(d)| <= Y + Z1 rho + Z2 rho^2 <= rho. And Q(d) - Q(d') = Q(d - d', d + d'), so T has the Lipschitz constant Z1 + 2 Z2 rho < 1 on this ball.
So T has exactly one fixed point in it. A fixed point satisfies J G = 0. As |I - J DG(X~)| < 1, J DG(X~) is invertible, hence the matrix J is, and G =
0. Next, DG(X*) d' = DG(X~) d' + 2 Q(X* - X~, d'), so |I - J DG(X*)| <= Z1 + 2 Z2 rho < 1, at each t as well, and DG(X*(t)) is invertible. The last
statement is the same contraction for numbers instead of power series, at one t. QED

(In the programs Z2 is computed with the absolute values of the coefficients of Q, which bounds |J Q(d,d')| as required.)

**Lemma L6 (what is checked on a patch of system 3, and what follows).** Let tau = 3/8. Suppose that on a patch

- (a) Lemma L5 applies to system 3 and gives X* = (x, y, z, lam, n1, n2, n3, om), with state s*;
- (b) x.x^ + y.y^ > 0;
- (c) A + L + tau (m m^T + x x^T + y y^T) is positive definite, L = diag(lam);
- (d) DG(X*) with the row and column of n3 deleted is invertible, and the (n3,n3) entry of DG(X*)^-1 is negative at t = 0.

Then om = 0 and Phi(h,e,alpha) = H_h(s*) on the patch, A + L is positive on the vectors orthogonal to m that are not in span(x,y), and for fixed (h,e)
Phi is an analytic function of alpha for |t_3| < 1 with Phi'' > 0.

Proof. Multiply the first equation of the zero by y, the second by x, and subtract. As m.x = m.y = 0 and A + L is symmetric, om (y.y^ + x.x^) = 0, so
om = 0 by (b). With C = A + L the equations are now Cx = -n1 m, Cy = -n2 m, Cz = h1 - n3 m.

Let p be orthogonal to m and write p = p_0 + p_1 with p_0 in span(x,y) and p_1 orthogonal to x and y. Then p_1 is orthogonal to m too, and C p_0 is a
multiple of m. So p_0.Cp_0 = p_1.Cp_0 = 0 and

    p.Cp = p_1.Cp_1 = p_1.(C + tau (m m^T + x x^T + y y^T)) p_1,

which is > 0 if p_1 is not 0. So Lemma L2 with its addition gives Phi(h,e,alpha) = H_h(s*). This equals Lag(X*), because all constraints hold.

Lag is stationary in X, so dPhi/dalpha = dLag/dalpha = -n3. Differentiating G(X*) = 0 with respect to alpha gives DG(X*) dX*/dalpha = the unit vector
of the coordinate n3. So with Cramer's rule

    Phi'' = -(DG(X*)^-1)_{n3,n3} = -det(DG(X*) without the row and column n3)/det DG(X*).

By (a) and (d) neither determinant has a zero on the patch, so Phi'' keeps its sign, and it is positive at t = 0. QED

*How (c) is checked.* The matrix is a power series in t with matrix coefficients, plus the effect of the error of X*, whose components are at most rho
(rho times the largest weight). For vectors with |x|^2, |y|^2 <= 12 that effect has norm at most rho (1 + tau (48 + 24 rho)). The constant coefficient
minus the sum of the norms of the others minus this number is shown to be positive definite by an interval Cholesky decomposition. *How (d) is
checked.* For the matrix D_2, which is DG without row and column n3, and an approximate inverse J_2 the program shows |I - J_2 D_2| < 1 in a weighted
norm for all X within the error of X~.

**Proposition T [C: t.cpp].** There are 1689 columns. A column is a box for (h,u,w), written with t_0, t_1, t_2 as above, together with an interval lo
+ g.(t_0,t_1,t_2) <= alpha <= hi + g.(t_0,t_1,t_2). The boxes cover [0, TOP] x D. Each column is covered by patches of system 3, 21,797 in all, which
satisfy (a) to (d) of Lemma L6 and overlap in alpha.

So for every column and every (h,e) in its box, Phi(h,e,.) is differentiable and strictly convex on the interval of the column.

# 4. Comparison of the axes

**Lemma L7 (alpha free).** Let X* be a zero of system 2 at (h,e) with (b) and (c) of Lemma L6, let s* be its state and alpha_0 = m.z. Suppose that
alpha_0 is not 0 and is an inner point of the interval of a T column whose box contains (h,e), and that (x_v,y_v) is not (0,0) for some v with m_v not
0. Then alpha_0 is the minimum point of Phi(h,e,.) on that interval. Put F(h,e) = H_h(s*).

Proof. As in Lemma L6, om = 0, and s* satisfies the hypotheses of Lemma L2 and its addition with n3 = 0. So H_h(s*) = Phi(h,e,alpha_0). Since Phi is
strictly convex, it is enough to show that its derivative is 0 at alpha_0.

Claim: there is a smooth curve s(q) in C(e) with s(0) = s* and (d/dq) alpha(s(q)) not 0 at q = 0. On the tangent space of (S^2)^12 at s* consider the
three linear functionals ds -> m.dx, m.dy, m.dz. Suppose that c_1 m.dx + c_2 m.dy + c_3 m.dz vanishes on it for a vector c = (c_1,c_2,c_3) other than
0. Then for each v the vector m_v c is parallel to s_v, so s_v = +-c/|c| whenever m_v is not 0. Let k be the sum over these v of +-m_v/|c|, with the
same signs. Then 0 = m.x = c_1 k, 0 = m.y = c_2 k and alpha_0 = c_3 k, which is not 0. So k is not 0, c_1 = c_2 = 0, and x_v = y_v = 0 whenever m_v is
not 0. This contradicts the hypothesis. So the three functionals are linearly independent, C(e) is a manifold near s*, and the curve exists.

s* is a critical point of H_h on C(e), because n3 = 0. So H_h(s(q)) has derivative 0 at q = 0. Now Phi(h,e,alpha(s(q))) <= H_h(s(q)), with equality at
q = 0, and Phi is differentiable. So the difference has a minimum at q = 0, and Phi'(alpha_0) times the derivative of alpha(s(q)) is 0. QED

So F(h,e) = min of Phi(h,e,.) over the interval of the column. By section 5 this holds for every column whose box contains (h,e). As this minimum does
not mention X*, F(h,e) depends only on (h,e), not on the patch of system 2 or the vectors x^, y^ that were used to find it, and the same is true of
alpha_0.

**The family s3(h) [C: f3.hpp, p.cpp, corollary.cpp].** On each of 47 slabs of h that cover [0,TOP] the system for the 12 numbers (cos t_i, sin t_i,
mu_i),

    gradient of  g_h/3 + (1/2) sum over i of mu_i (cos^2 t_i + sin^2 t_i - 1)  = 0,

with cos t_i and sin t_i treated as independent variables, has a zero given by Lemma L5. The programs also check that the pieces are one analytic
branch on [0,TOP], that it starts at h = 0 with cos t_i = c_i/|e3|, and that

    0 < cos t_3 < cos t_4,    sin t_3 > 0,    sin t_4 > 0.

The state of this zero is s3(h). With lam_v = mu_i for v in layer i and n1 = n2 = om = 0 it solves system 2 at e = e3, by (F5), if the vectors x^, y^
are in each layer proportional to the azimuth vectors. It satisfies (c), and its alpha lies inside the intervals of the T columns. As om = 0, Lemma L7
applies, and

    F_3(h) = H_h(s3(h)) = F(h,e3).

**Lemma L8 (energy of a critical point).** Let X* be the zero of Lemma L5 and d_i = w_i rho. Then

    |Lag(X*) - Lag(X~)|_1 <= (1/2) sum over i, j of |DG(X~)_ij|_1 d_i d_j + 2 Lag_3(d),

where Lag_3 is the cubic part of Lag in X with all coefficients replaced by their absolute values.

Proof. Let d' = X* - X~, so |d'_i|_1 <= d_i, and let c(d') be the cubic part of Lag. Taylor's formula is exact: Lag(X*) = Lag(X~) + G(X~).d' +
d'.DG(X~)d'/2 + c(d'). From G(X*) = 0 we get G(X~) = -DG(X~) d' - Q(d'), and Q(d').d' = 3 c(d') by Euler's formula, as Q is the gradient of c. So
Lag(X*) - Lag(X~) = -d'.DG(X~)d'/2 - 2 c(d'). QED

## Small fields

For small h the axes differ very little: F(h,e) - F(h,e3) is of the size h^6. A fixed numerical error would hide that. The next lemma shows that all
lower powers cancel exactly, so that one may divide by h^6.

**Lemma L9.** There is an even polynomial c of degree at most 4 such that for each e in D

    F(h,e) = c(h) + O(h^6)    as h -> 0+.

c does not depend on e; the constant in O(h^6) may.

Proof. (i) *The field 0.* For every state H_0(s) = (x.Ax + y.Ay + z.Az)/2 >= -(r/2)(|x|^2 + |y|^2 + |z|^2) = -6r, as -r is the least eigenvalue of A.
Equality holds exactly if x, y, z lie in the column space of N, that is s = NB with a 3 x 3 matrix B. Then N_v.(BB^T)N_v = 1 = N_v.N_v for all v, so
BB^T = I by (F3). A state NB with B orthogonal lies in C(e) exactly if (NB)^T Ne = 4 B^T e is parallel to the z axis, and then alpha = +-4|e|. Such
states with alpha = 4|e| exist, and this alpha lies inside the intervals of the T columns at h = 0 ([C]: glue.py). There Phi(0,e,.) has its minimum
-6r, so F(0,e) = -6r and alpha_0(0,e) = 4|e| by Lemma L7. Let s*(h,e) be the states of system 2 on a patch that contains (0,e). By what was just said,
s*(0,e) = NB with B^T e = |e| z^, where z^ = (0,0,1) (as a column). If det B = -1, change the sign of all x components of all s*(h,e). This changes
neither H_h, nor the class, nor alpha. So we may take B to be a rotation.

(ii) *A slice.* For a state s let P(s) = sum over v of s_v N_v^T = s^T N, a 3 x 3 matrix, and let S be the set of the states s for which P(s) is
symmetric. N itself is a state in S, with P(N) = 4I. The second variation of H_0 at N, with the multipliers lam_v = r that belong to AN = -rN, is the
sum over the three columns col of ds of col.(A + r)col/2. It is >= 0, and it vanishes only if ds = NB' with a 3 x 3 matrix B'. As ds is tangent,
N_v.B'N_v = 0 for all v, and by (F3) B' is antisymmetric. So the kernel is the 3-dimensional tangent space of the orbit of N under rotations. For such
ds, dP = B'^T N^T N = 4B'^T is antisymmetric. Hence the derivative of the antisymmetric part of P at N is onto, even on the kernel; S is a manifold
near N of codimension 3, and its tangent space at N meets the kernel only in 0. So N is a nondegenerate strict local minimum of H_0 on S. By the
implicit function theorem, for small b in R^3 the function H_0(s) - b.(sum of the s_v) has exactly one critical point sigma(b) on S near N; it is the
minimum there, and sigma(b) and the value f(b) depend analytically on b.

(iii) *Symmetry.* Let g be in I_h, N_pi(v) = gN_v. The map s -> s' with s'_pi(v) = g s_v fixes N, and P(s') = g P(s) g^T, so it maps S to S. Also
H_0(s') = H_0(s), and b.(sum of the s'_v) = (g^T b).(sum of the s_v). So f(gb) = f(b). Hence each homogeneous part of the Taylor series of f is an
invariant polynomial of I_h. The ring of these polynomials is generated by invariants of the degrees 2, 6 and 10. So the parts of degree at most 5 are
multiples of 1, |b|^2 and |b|^4, and

    f(b) = c(|b|) + O(|b|^6),    c(t) = c_0 + c_2 t^2 + c_4 t^4.

(iv) *Lower bound.* Let s = s*(h,e), h -> 0. Then P(s) -> (NB)^T N = 4B^T. By the polar decomposition there is for small h a rotation R near B for
which R P(s) is symmetric. Let t be the state with t_v = R s_v. Then P(t) = R P(s), so t is in S, and t -> N. Hence

    F(h,e) = H_h(s) = H_0(t) - (h R z^).(sum of the t_v) >= f(h R z^) = c(h) + O(h^6).

(v) *Upper bound.* P(sigma(b)) = 4I + O(|b|), so for small h the map b -> h P(sigma(b))e/|P(sigma(b))e| is a contraction of a small ball. Let b' be
its fixed point. Then |b'| = h. Let R be a rotation with R b' = h z^ and s'' the state with s''_v = R sigma(b')_v. Then P(s'')e = R P(sigma(b'))e =
|P(sigma(b'))e| z^. As P(s'')e = (m.x'', m.y'', m.z''), this says that s'' is in C(e) with alpha(s'') = |P(sigma(b'))e|, which tends to 4|e| and so
lies in the interval of the T column for small h. Therefore

    F(h,e) <= Phi(h,e,alpha(s'')) <= H_h(s'') = H_0(sigma(b')) - b'.(sum of the sigma(b')_v) = f(b') = c(h) + O(h^6). QED

**Use of Lemma L9 (why one may divide by h^6).** On a patch with centre h = 0 the function Delta = F - F_3 is in the algebra W: Delta = sum over k of
t_0^k a_k(t_1,t_2). Lemma L9 for e and for e3 says that Delta = O(h^6) as h -> 0+ at each fixed e. So for k < 6 a_k vanishes at the points of D in the
patch. The lower left corner of the tile is a point of D with u phi^2 + w phi < 1 (else the tile is skipped), so these points contain an open set, and
a_k, analytic for |t_1|, |t_2| < 1, is 0. This is an identity of power series on the whole patch, so what follows holds for all |t_0| <= 1, not only
for small h. The programs compute a polynomial p with |Delta - p|_1 <= err. Deleting from Delta - p all monomials with k < 6 does not increase the
norm, and it leaves Delta unchanged. Dividing by t_0^6 is an isometry on what is left. With p_6 the part of p with k >= 6,

    |Delta/t_0^6 - p_6/t_0^6|_1 <= err.

So no further error term is needed.

## Every other axis is worse

**Proposition P [C: p.cpp].** F(h,e) > F_3(h) for 0 < h <= TOP and all e in D other than e3.

How it is shown. There are 47 slabs of h with 2411 patches of system 2; the first slab is [0, 19/64]. D is covered by tiles in the (u,w) plane. The
patch of a tile has 3/2 times its radii, so |t_1|, |t_2| <= 2/3 on the tile. On each patch Lemma L5 (polynomials of degree 6), (b) and (c) are
checked, and that (x_v,y_v) is not 0 for one of the eight vertices v with m_v never 0. Always alpha_0 > 2.7, and alpha_0 is inside the interval of
every T column that meets the patch, with a margin of at least 0.245 ([C]: glue.py). So Lemma L7 applies.

*Away from the axis e3.* On the tile F - F_3 > 0, and in the first slab (F - F_3)/t_0^6 > 0. The program evaluates the polynomial at the centres of
small cells and subtracts the l1 norm of its derivative times the cell radius, and the error of Lemma L8.

*Near the axis e3.* Let V = [49/128 - v, 49/128] x [0, v] with v = 3/32 or 3/64, a square that contains e3. It is covered by tiles on which the
Hessian in (t_1,t_2) of F - F_3 (in the first slab: of its quotient by t_0^6) is positive definite. An error with l1 norm err changes a second
derivative on |t_1|, |t_2| <= 2/3 by at most err times the maximum of sup_n n(n-1)(2/3)^(n-2) and (sup_n n (2/3)^(n-1))^2, and this is subtracted.

In the patch that contains e3, the zero X* at e3 is s3(h). Indeed the vectors x^, y^ of these patches are chosen proportional in each layer to the
azimuth vectors, so s3(h) with its multipliers solves system 2; and the program shows that it lies in the ball of Lemma L5 in which there is only one
zero. So n1 = n2 = 0 at e3. As F(h,e) = Lag(X*) and Lag is stationary in X,

    dF/de = n1 (dm/de).x + n2 (dm/de).y = 0    at e = e3.

The intersection of V with D is convex. On the segment from e3 to a point e of it, the function F(h,.) - F_3(h) is smooth, because the patches overlap
and each patch function equals F on D. It starts with the value 0 and the derivative 0, and its second derivative is positive. So it is positive at e,
if e is not e3. For the quotient by t_0^6 the same argument applies at each t_0 > 0. QED

# 5. The pieces fit together

[C: glue.py. The ends of all boxes are dyadic and are compared exactly; the values of alpha are compared with a margin.]

- The boxes of the T columns cover [0,TOP] x D, and the alpha patches of a column overlap and cover its interval.
- The tiles of Proposition P cover D in every slab, and those used near the axis cover V. (All distinct ends give a raster; a cell of it that is not
  covered is outside D.)
- *P patches in T columns.* The test that alpha_0 is inside the intervals was run over all closed columns that meet a P patch, also those that only
  touch it: 23,884 pairs, and the distance from the ends is at least 0.245. So for every (h,e) in [0,TOP] x D, every P patch and every T column whose
  boxes contain (h,e), alpha_0 is an inner point of the interval. Hence F(h,e) in Lemma L7 does not depend on the patch, also at the borders of slabs.
- *Tube boxes in T columns.* For every tube box of Proposition X and every T column that meets it in a set of positive volume, the alpha range of the
  tube box is inside the interval of the column, with a margin of 0.052. These closed columns cover the part of the tube box over D. For a box that is
  not of the kind S has a point with u phi^2 + w phi < 1 (equality is impossible for the rational numbers u, w that occur), so its part over D is the
  closure of its interior. For the second cover, at h = HX, the h range of the box is replaced by [HX, TOP].

So every point of a tube box over D lies in a T column: its (h,e) in the box and its alpha in the interval. For the second cover this holds for
(h,e,alpha) with every h in [HX,TOP], not only for h = HX.

# 6. Proof of Theorem L

Let 0 < h < h* and let s be a ground state at h. By Lemma L1 we may replace s by its image under an automorphism so that s is in C(e) with e in D, and
0 <= alpha = alpha(s) < 9. If h <= HX, (h,u,w,alpha) lies in a tube box by Proposition X. If h > HX, (HX,u,w,alpha) lies in a tube box of the second
cover by Lemma L4. By section 5, (h,e,alpha) lies in a T column. Therefore

    E(h) = H_h(s) >= Phi(h,e,alpha) >= F(h,e) >= F_3(h) = H_h(s3(h)) >= E(h),

by the definition of Phi, by Lemma L7, by Proposition P and by the definition of E. So all these numbers are equal. This proves (i) for 0 < h < h*,
and at 0 and h* it follows by continuity.

**(ii).** The equalities give e = e3 by Proposition P and alpha = alpha_0 by strict convexity. So s and s3(h) are states in C(e3) with the same alpha
and the same energy, and the addition to Lemma L2 applies to s3(h) = (x,y,z), by condition (c) as in the proof of Lemma L6. It says that the columns
x', y' and z' - z of s lie in span(x,y). So there is a matrix

    B = [C 0; c^T 1],    C a 2 x 2 matrix, c in R^2,

with s'_v = B s_v for all v, where s'_v are the spins of s and s_v those of s3(h). Let R = B^T B - I, a symmetric matrix. As |s'_v| = |s_v| = 1, s_v.R
s_v = 0 for all v. We show R = 0.

Write S_i = sin t_i and, from here on, c_i = cos t_i. In layer i the spins are (S_i cos f, S_i sin f, c_i) with f = f_i, f_i + 120, f_i - 120 degrees.
For v with the angle f this gives, with real a_0, b_0 and complex k, l that depend on R only,

    s_v.R s_v = a_0 S_i^2 + b_0 c_i^2 + Re(k c_i S_i e^{if} + l S_i^2 e^{2if}),
    a_0 = (R_11 + R_22)/2,  b_0 = R_33,  k = 2 (R_13 - i R_23),  l = (R_11 - R_22)/2 - i R_12.

The sum over a layer gives a_0 S_i^2 + b_0 c_i^2 = 0. As S_i^2 = 1 - c_i^2, this says a_0 + (b_0 - a_0) c_i^2 = 0. For i = 3, 4 the numbers c_i^2 are
different, since 0 < c_3 < c_4, so a_0 = b_0 = 0. What is left is, after division by S_i > 0,

    Re((k c_i e^{i f_i} + l' S_i e^{-2i f_i}) zeta) = 0    for the three cube roots of unity zeta,    l' = the conjugate of l,

because Re(l e^{2if}) = Re(l' e^{-2if}) and zeta^-2 = zeta. So k c_i + l' S_i e^{-3i f_i} = 0 for i = 3, 4. The number eps_i = e^{-3i f_i} is 1 or -1:
the mirror plane w = 0 contains e3 and maps each layer, three vertices, to itself, so each layer has a vertex whose azimuth is 0 or 180 degrees.
Therefore

    k c_3/S_3 = -eps_3 l',    k c_4/S_4 = -eps_4 l',    so    k (c_3/S_3 - eps_3 eps_4 c_4/S_4) = 0.

Since 0 < c_3/S_3 < c_4/S_4, the bracket is not 0. So k = 0, and then l' = 0. So R = 0. Hence B is orthogonal, c = 0, and C is in O(2). So every
ground state at h is an image of s3(h) under an automorphism and an element of O(2). Conversely these images have the same energy E(h), so they are
ground states. They have the same M, as neither operation changes it.

**(iii).** On (0,h*) all ground states at one field have the same magnetization, by (ii). E is the minimum over a compact set of the functions h ->
H_h(s), which are affine with slope -M(s). So its one-sided derivatives at h are -M for the largest and for the smallest M of the ground states at h
(Danskin's theorem). These agree on (0,h*), so E is differentiable there, with E' = -M_3. For h > h* E is differentiable by (P2), and at h* it is not
by (P3). QED

*Remark.* At h = 0 all ground states are of the form NB with B orthogonal, by (i) in the proof of Lemma L9, and have M = 0 by (F2). So E is
differentiable at 0 as well. With the reflection z -> -z, which maps the ground states at h to those at -h, the fields at which M jumps are exactly h*
and -h*.

# 7. Proof of Corollary L10

[C: corollary.cpp.] M_3 = -F_3', and the bounds for M_3' = -F_3'' come from the energy polynomials of the family on 48 slabs that cover [0,TOP]. E(h*)
= E_u(h*) by (P2), and E(h*) = F_3(h*) by (i). So h* is a zero of F_3 - E_u. On [2.93806, 2.93808] this function increases strictly, because its
derivative is mu(h) - M_3(h) and M_3 < 4.8 < mu there. The program encloses the zero, then M_3 and mu at the zero; mu(h*) is the upper end of the jump
by PROOF.md, Corollary 11 (b), and M_3(h*) is the lower end, because M_3 is continuous and increasing. QED

*Remark (a bound for the energy at fixed magnetization).* For every state and every h in [0,h*], H_0(s) = H_h(s) + h M(s) >= F_3(h) + h M(s). So
H_0(s) >= phi_0(M(s)) with phi_0(M) = the maximum over [0,h*] of F_3(h) + hM. This function is strictly convex on [0, M_3(h*)], and there it is the
least value of H_0 at magnetization M, attained by the 4-theta state with M_3(h) = M.

# 8. What has to be trusted

- *Arithmetic and compiler.* IEEE 754 double arithmetic with the rounding mode set to upward (the programs test at the start that it is), and that the
  compiler respects it: g++ 13.3.0 with -O2 -mavx -frounding-math -ffp-contract=off, and no option that changes the arithmetic. One slab each of T, P
  and X gives identical files with -O0.
- *No exceptions.* No invalid operation, overflow or division by zero occurs in any run (sticky flags tested at the end of each program), so no NaN or
  infinity arises. The maximum in core.hpp could hide a NaN, so this matters.
- *The code itself*, in particular core.hpp (interval operations, Lemmas L5 and L8), checkI in x.cpp, column in t.cpp, patch in p.cpp, and glue.py.
  The solvers in these files only propose numbers; what they propose is then checked.
- *Second checks* with other code and other arithmetic: check_x.py for all boxes of X, and check_tp.py (python-flint, balls of 100 bits) for all
  patches of P and for every second patch of T. In check_tp.py the polynomials are balls, but its norms are sums of doubles made safe by factors such as
  1 + 10^-12, and its grid for Proposition P is evaluated in doubles with an allowance, so it is not ball arithmetic throughout. Both share the records
  and the author with the programs. exact.py uses integers only. A third check, by a helper of account D with code of its own and Arb balls of 128 bits
  (docs/review-d/icosahedron_spin_jump_helper_arb.py), proved again every accepted box of X and every patch of T and P (RESULT.md, Review).
- *PROOF.md* for (P1) to (P3): the definition and the bounds of h*, M < 4.7228 below h*, and everything at and above h*.
- *Cited*: the fundamental chamber of a finite reflection group, the degrees 2, 6, 10 of the invariants of I_h, the polar decomposition, the implicit
  function theorem, Danskin's theorem, and the error bound for the Cholesky decomposition, which only the second check uses. All of these are textbook
  results.

## Not shown

- The exact value of h*. It is enclosed in an interval of length 3 * 10^-12, as the zero of an analytic function.
- A closed formula for the angles t_i(h).
- Anything about positive temperature, hysteresis, or quantum spins.
