# Second proof of the 17 periodic free-fall orbits: Krawczyk on multiple shooting

Written by a helper that did not open ../verify.py, ../search.py, ../RESULT.md, ../STATEMENT.md or docs/. Only the numbers x, y, T,
the orbit names and the symmetry type were taken from result.json (seeds.tsv). Line numbers refer to cap.c in this
folder (sha256 in logs/SOURCE_SHA256).

## 0. Setting

G = 1, masses 1. r1(0) = (x,y), r2(0) = (-1/2,0), r3(0) = (1/2,0), all at rest.
d1 = r3-r2, d2 = r1-r3, d3 = r2-r1 (sum 0), v_k = d_k'. F_k = d_k/|d_k|^3. From r1''=F3-F2, r2''=F1-F3, r3''=F2-F1:

    d_k'' = F1+F2+F3 - 3 F_k.                                                         (ODE)

State u = (d1,d2,v1,v2) in R^8; d3 = -(d1+d2), v3 = -(v1+v2). Total momentum is 0, so the centre of mass is fixed and
r1 - c = (d2-d3)/3, r2 - c = (d3-d1)/3, r3 - c = (d1-d2)/3. So solutions of (ODE) and of the three-body
problem with fixed centre of mass correspond one to one. Phi(t,u) = flow of (ODE).

L := sum d_k x v_k is conserved: L' = (sum d_k) x (F1+F2+F3) - 3 sum d_k x F_k = 0. For a free fall L = 0.
In (d1,d2): L = d1 x (2v1+v2) + d2 x (v1+2v2).                                        (L)

## 1. Symmetry lemmas

Lemma T (time reversal). If all velocities vanish at time s and the solution exists on [0,s], then r(s+t) = r(s-t) for
all t for which one side exists. Proof: t -> r(s-t) solves the same equations with the same state at t=0. QED

Lemma B (brake). Free fall from (x,y), solution exists without collision on [0,Theta]. Suppose at Theta
v1 = 0 and one component of v2 is 0: (a) v2x = 0 and (d1+2d2)_x != 0, or (b) v2y = 0 and (d1+2d2)_y != 0.
Then all velocities vanish at Theta, the solution exists for all time without collision and has period 2 Theta.
Proof. By (L), 0 = L = (d1+2d2) x v2 = (d1+2d2)_x v2y - (d1+2d2)_y v2x. In case (a) v2y = 0 follows, in (b) v2x = 0.
Then v1=v2=v3=0, and as the centre of mass is at rest all r_i' = 0. Lemma T at Theta gives the solution on
[0,2Theta] with state at 2Theta = (positions of time 0, velocities 0) = state at 0. So it continues periodically. QED
(Needed: velocities exactly 0 at t=0, for L=0. Equal masses are used only for the form of (L).)

Lemma R (reversing symmetry). Free fall from (x,y), solution exists without collision on [0,Theta]. Suppose at Theta
one of these holds.
 (syzygy)    d1 != 0, d1 x d2 = 0, d1.v1 = 0, d1.v2 = 0.
 (isosceles, apex k) with b = d_k, a = d_{k+1}-d_{k+2} (indices mod 3): a != 0, b != 0, a.b = 0, b.b' = 0, a.a' = 0.
Then r(2Theta) is at rest and is the image of r(0) under a reflection of the plane in a line through the centre of
mass c (syzygy), or that reflection followed by the exchange of the two bodies other than k (isosceles). The solution
exists for all time without collision and has period 4 Theta.
Proof. Put c = 0.
Syzygy: d2, d3 are multiples of d1 != 0, so by the formulas for r_i all bodies lie on the line l = R d1 through c. v2 and v1
are perpendicular to d1, hence so are v3 and all r_i'. Let R be the reflection in l. Then R r_i = r_i, R r_i' = -r_i' at
Theta. The curve s -> R r_i(Theta - s) solves the equations (R is an isometry, time reversal) and at s=0 has position r_i and velocity
-R r_i' = r_i'. By uniqueness r_i(Theta+s) = R r_i(Theta-s).
Isosceles: let {i,j} be the other two, i=k+1, j=k+2. Up to sign a = 3 r_k (e.g. d2-d3 = 3 r1) and b = r_j - r_i,
r_i + r_j = -r_k. Let l = R a, a line through c, R = reflection in l. a.b=0 gives R b = -b, R r_k = r_k; so
R r_i = R((-r_k - b)/2) = (-r_k + b)/2 = r_j. In the plane a.a' = 0 gives R a' = -a', b.b' = 0 gives b' parallel to a, so
R b' = b'. So -R r_k' = r_k' and -R r_i' = -R((-r_k' - b')/2) = (-r_k' + b')/2 = r_j'. The curves q_k(s) = R r_k(Theta-s),
q_i(s) = R r_j(Theta-s), q_j(s) = R r_i(Theta-s) solve the equations BECAUSE bodies i and j HAVE EQUAL MASS, and have
the state of r at s=0. So r_k(Theta+s) = R r_k(Theta-s), r_i(Theta+s) = R r_j(Theta-s), r_j(Theta+s) = R r_i(Theta-s).
In both cases put s = Theta: velocities are 0 at 2Theta. Lemma T at 2Theta gives period 4Theta. No collision on [0,Theta]
carries over by the symmetries to all time. QED

Lemma P (least period). Let the kinetic energy K be > 0 on (0,Theta) (brake) resp. on (0,Theta] (Lemma R), and let the
configuration at T/2 (T = 2Theta resp. 4Theta) differ from the one at 0. Then T is the least period, and the orbit is
not an equilibrium.
Proof. By the symmetries K = 0 on [0,T] only at 0, T/2, T. The least period P <= T has K(P)=K(0)=0, so P is T/2 or T, and T/2
is excluded by the configurations. QED
For syzygy the configuration at T/2 is R r(0): equal to r(0) only if all bodies lie on l, so only if y = 0. For
isosceles, equality gives |r_k-r_i| = |r_k-r_j| at t=0. For brake the vectors d1,d2 at Theta and at 0 are compared.
(No equilibria exist at all: sum r_i . grad U = -U != 0.)

## 2. Lemma S (one segment, complex-time bound instead of a real a-priori box)

Let u^ = (d1^,d2^,v1^,v2^) be real, r_k = |d_k^| > 0, V_k = |v_k^|, k=1,2,3. H > 0, s_q > 0, s_v = s_q/H, eta_k > 0. Put
sigma_1=sigma_2 = sqrt2 s_q, sigma_3 = 2 sqrt2 s_q, tau_k likewise with s_v,
kappa_k = (1+eta_k)/(1-2eta_k-eta_k^2)^{3/2},  A_k = 2 kappa_k/r_k^2 + sum_{j != k} kappa_j/r_j^2. Assume
 (S1) 1 - 2 eta_k - eta_k^2 > 0,
 (S2) sigma_k + H (V_k + tau_k) + H^2 A_k/2 < eta_k r_k,   k = 1,2,3.
Let D = {(t,w) in C x C^8: |t| <= H, |w_l| <= s_l}, s_l = s_q for l<=4, s_v for l>4. Then Phi(t,u^+w) exists and is holomorphic
on a neighbourhood of D, and on D
   |d_k(t)-d_k^| <= sigma_k + |t|(V_k+tau_k) + |t|^2 A_k/2  (< eta_k r_k),   |v_k(t) - v_k^| <= tau_k + |t| A_k.
In particular, with B_j = eta_k r_k for the components of d_k and B_j = tau_k + H A_k for those of v_k (k=1,2):
|Phi_j(t,u^+w) - u^_j| <= B_j on D. For real t,w: |d_k(t)| >= (1-eta_k) r_k > 0, no collision (eta_k < sqrt2-1).
Proof. |.| is the Hermitian norm of C^2, z.z the bilinear square. If |d-d^| <= eta r then |d.d - r^2| <= 2 eta r^2+eta^2 r^2, so
d.d is in the disc about r^2 of radius < r^2, (d.d)^{-3/2} (principal branch) is holomorphic there, and
|d (d.d)^{-3/2}| <= kappa/r^2. So on the tube {|d_k-d_k^| <= eta_k r_k} the right side of (ODE) is holomorphic and
|d_k''| = |-2F_k + F_i + F_j| <= A_k. The initial values satisfy |d_k-d_k^| <= sigma_k, |v_k - v_k^| <= tau_k (k=3 from the sum of the other two).
Go along a ray t = s e^{i phi}. As long as the solution stays in the tube, integrating twice gives the two bounds;
by the strict inequality (S2) it cannot reach the boundary of the tube for s <= H, nor for s slightly larger. So it exists there
(right side bounded and holomorphic on the closed tube). Holomorphy in (t,w) is the standard theorem on holomorphic ODEs;
the disc |t|<=H is simply connected, so the ray values are one function. QED

Consequences (Cauchy estimates; B_j as above, q = h/H < 1, 0 < h):
 (S3) Taylor coefficients in t at w=0: |c_m(Phi_j - u^_j)| <= B_j/H^m; so the tail from order n at t=h is <= B_j q^n/(1-q).
 (S4) d Phi_j/d w_k at w=0: |c_m| <= B_j/(s_k H^m) (m>=1), tail from order n_v <= (B_j/s_k) q^{n_v}/(1-q).
 (S5) On |t|<=H, |w_l|<=s_l/2: |d^2 Phi_j/dw_k dw_l| <= 8 B_j/(s_k s_l) (radii s/2 are left: 4B for k!=l, 2*4B = 8B for k=l).
      Treating t as a further variable with s_t = H the same holds on |t|<=H/2, |w_l|<=s_l/2.
So for real w with |w_l| <= Delta_l <= s_l/2:  |D Phi_{jk}(h,w) - D Phi_{jk}(h,0)| <= (8 B_j/s_k) sum_l Delta_l/s_l.

Taylor coefficients at w=0 come from the recursions of the (ODE) and of its linearisation (function taylor): rho = d.d,
g = rho^{-3/2}, q = rho^{-5/2} by  m rho_0 g_m = -sum_{j=1}^m (m+(p-1)j) rho_j g_{m-j}  (p = 3/2, 5/2; from rho g' = -p rho' g), F = g d,
DF = g I - 3 q d d^T. All in Arb balls with exact starting values, so rounding is enclosed.

## 3. The system and the Krawczyk theorem

Certificate (made by floating computation, not trusted): exact dyadic x^,y^,Theta^; exact steps h_0..h_{N-1} with sum exactly Theta^;
exact nodes u_0^..u_N^ with u_0^ = (1,0,x^-1/2,y^,0,0,0,0); exact 8x8 matrices Psi_0 = I,..,Psi_N
(approximate fundamental matrices); a 3x3 matrix M; radii rho, R_i = r0 i/N.
Unknowns Y = (dx,dy,dTheta, w_1,..,w_N) in R^{3+8N}. Node states u_i = u_i^ + Psi_i(iota(dx,dy) + w_i), w_0 := 0, where iota puts dx,dy in
components 3,4 (d2x,d2y). As Psi_0 = I this is the exact free-fall initial state for x = x^+dx, y = y^+dy.
Equations: u_{i+1} = Phi(h_i,u_i) for i=0..N-1 (8N equations) and Gamma(Phi(dTheta,u_N)) = 0 (3 equations), Gamma being
(v1x,v1y,v2x or v2y), (d1xd2, d1.v1, d1.v2), or (a.b, b.b', a.a').
If Psi_i and M are invertible the system is equivalent to Y = G(Y), where
 G_{w_{i+1}} = Psi_{i+1}^{-1}[Phi(h_i, u_i^+Psi_i(iota dp + w_i)) - u_{i+1}^] - iota dp,
 G_{(dx,dy,dTheta)} = (dx,dy,dTheta) - M Gamma(Phi(dTheta, u_N)).
This is Y - A F(Y) with the block preconditioner A = diag(Psi_1^{-1},..,Psi_N^{-1},M) after the change of variables, i.e. the
Krawczyk/Newton-Kantorovich map for all node states and x,y,Theta together.

Theorem K. Let B = {|Y_l| <= R_l}, R_l > 0, G in C^1 on a neighbourhood of B, and let the numbers
 k_l >= |G_l(0)| + sum_m sup_B |d_m G_l| R_m satisfy k_l < R_l for all l. Then G has exactly one fixed point in B, and it is interior.
Proof. Mean value theorem on the convex box: |G_l(Y)| <= k_l < R_l, so G(B) is in int B. Also |G_l(Y)-G_l(Y')| <=
sum_m sup|d_mG_l| |Y_m-Y'_m| <= (k_l/R_l) R_l max_m |Y_m-Y'_m|/R_m, so G is a contraction in the norm max|Y_m|/R_m. Banach. QED
(Since B is closed and G(B) in B this gives existence and uniqueness; Brouwer is not needed.)
The diagonal entry 1 of w_{i+1} on w_i is why the radii R_i grow linearly.

Bound used for the row w_{i+1} (theta = iota dp + w_i, |theta_m| <= th_m = R_i + rho[m in {3,4}]; Delta = |Psi_i| th):
 |G_w| <= |P e| + |P W - I| th + R_i, P = Psi_{i+1}^{-1} (Arb enclosure of the exact inverse), e = Phi(h_i,u_i^) - u_{i+1}^ enclosed
by polynomial +- (S3), W = enclosure of DPhi(h_i,.)Psi_i on the box: columns of the variational polynomial +- (S4)|Psi_i| +- (S5)|Psi_i|.
Row (dx,dy,dTheta): |M Gamma(u_N^)| + |I - M J| (rho,rho,rho) + |M J_w| R_N, J = DGamma(box) [f(u_N^)|I] +- (S5), chained with Psi_N.
The final state of dTheta is handled by one more application of Lemma S at u_N^ with t as a ninth variable.
Each segment is checked by itself from the certificate, in any order. No enclosure is passed from one step to the next.

## 4. Hypotheses and where they are checked (cap.c)

| hypothesis | function, line |
|---|---|
| certificate shape, all numbers exact and finite, u_0^ exact free fall, Psi_0 = I | check, 643-656 |
| sum of steps = Theta^ exactly | check, 657 |
| (S1), r_k > 0, eta_k > 0 | chk_apriori, 430-437 |
| (S2) strict | chk_apriori, 443-447 |
| h_i > 0 exact, h_i/H_i < 0.999 | chk_segment 511, 513 |
| Delta_l < s_l/2 | chk_segment 522; chk_end 574 |
| rho < H_N/2 | chk_end 567 |
| Psi_{i+1} invertible | arb_mat_inv succeeds, 534 |
| M invertible | chk_end 603 |
| k_l < R_l for w-rows | chk_segment 543 |
| k_l < R_l for x,y,Theta rows | chk_end 613 |
| every segment and the end were checked and passed | check: good == N && eok |
| Lemma B: (d1+2d2)_c != 0 | chk_end 620-621 |
| Lemma R syzygy: d1 != 0 | dmin > 0, 628 |
| Lemma R isosceles: a != 0; b != 0 | chk_end 622-625; dmin > 0, 628 |
| no collision on [0,Theta] | (S1),(S2) of all nodes; also dmin > 0 at 679 and 628 |
| equal masses, L = 0 | built into (ODE), and velocities of u_0^ exactly 0 and not varied (iota has no velocity part) |
| K > 0 | chk_tube 464 (|v_k^| > tau_k + h A_k on a segment) and sign chains 685-691 |
| configuration at T/2 != at 0 | check 692-712 |
| centre +- rho within 2^-90 of the printed seed (x, y and T) | main 758-761 |

Sign chains: near t=0 the velocity is small, so "moving" fails. There one fixed component of (d1'',d2'') has one strict sign
on the tubes of segments 0..a-1; since that velocity component is 0 at t=0 it is != 0 on (0,t_a]. The same
backwards from Theta for brake orbits (segments b..N-1 and the tube |t|<=rho about node N). All segments between must be moving.

## 5. What is and is not proved

For each orbit marked PROVED with radius rho = 2^-130 (logs/) about the printed centre (x^,y^,T^), |x^-x_seed| etc. < 2^-90:
1. There are x,y with |x-x^|,|y-y^| <= rho and T with |T-T^| <= 2 rho (brake) or 4 rho (syzygy, isosceles) such that the free fall
   from (x,y) is collision-free for all time and periodic with period T, and T is the least period.
2. Uniqueness is only this: (x,y,Theta) is the only point of the box |.|<=rho for which Gamma = 0 at time Theta. An earlier
   run (logs not in the repository) gives the same with rho = 2^-110, for selfdual_5 with 2^-118. (By induction over i the box for w_i contains every solution whose (dx,dy) is in the box,
   so uniqueness in Y gives uniqueness in (x,y,Theta).) For self-dual orbits this is
   uniqueness among orbits having the SAME symmetry at Theta near T/4. Nothing is said about other free-fall
   orbits outside the box, or about periodic orbits near by of long period or without the symmetry.
3. The 17 orbits are pairwise different, also after rotation, reflection, relabelling, time shift, time reversal and
   scaling, if the enclosures of J = T_min |E|^{3/2} are disjoint (summarize.py): J is invariant under all of these, since
   r -> lambda r, t -> lambda^{3/2} t gives E -> E/lambda, T -> lambda^{3/2} T.
Not proved: that the numbers belong to "the" orbits meant in arXiv:2308.16159 beyond agreement with the seed numbers taken from
result.json (I did not open the paper); free-group words, stability, completeness of any list, orders of the
catalogue, same-orbit remarks ("i.c. 1 = i.c. 2"), other masses.
Trust: FLINT/Arb 3.0.1 (Ubuntu package), GMP, gcc, hardware. The double-precision parts only propose certificates.

## 6. A remark found by the tests: the isosceles equations have a degenerate zero

For selfdual_1 the three equations a.b = b.b' = a.a' = 0 (apex body 1) at Theta near T/4 have an isolated zero, and the Krawczyk part passes,
but the checker rejects (why=8) because the enclosure of a contains 0: the apex body sits at the midpoint of the other two (Euler configuration).
Lemma R does not apply there, so the test a != 0 is needed; a checker without it would use the lemma outside
its hypotheses. (If a = 0 and b.b' = 0, then L = 0 gives b x b' = 0, so b' = 0; then r_k(Theta+s) = -r_k(Theta-s),
r_i(Theta+s) = -r_j(Theta-s) with the point reflection, and the orbit is still periodic with period 4 Theta. This case is not used:
selfdual_1 is proved by Lemma B.)

## 7. Tests
- test_seg.c: true Taylor coefficients against the Cauchy bounds (max ratio 0.81 for the state, 0.15 for the columns over all 17), second-order
  remainder against (S5), conservation of energy (2^-227) and L (2^-244), boundary gradients against finite differences.
- ext.py: one segment against mpmath odefun on the full equations for r1,r2,r3 (1e-62), half period against DOP853 (1e-11, 6e-10).
- negatives.sh -> negatives.txt.
- chk.py: second checker written from sections 2-3, python-flint with FLINT 3.6.0 -> logs_second_checker. It checks existence and the lemma
  hypotheses, not least period or distinctness.
- selfdual_4 and selfdual_5 also pass with the other test (brake at T/2, syzygy at T/4).

## 8. State
All 17 proved with 2^-130 (SUMMARY.txt), again with 2^-110 (selfdual_5: 2^-118; logs not in the repository), J values pairwise disjoint. The second checker chk.py accepted
all 17 (logs_second_checker/; 5 to 25 min each, ./run_chk.sh repeats them).
