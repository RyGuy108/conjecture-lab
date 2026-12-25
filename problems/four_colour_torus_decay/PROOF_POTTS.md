# The antiferromagnetic Potts model with 4 and 5 colours at every temperature, and with 3 colours down to exp(-beta) = 61/256: decay on all tori, and uniqueness among translation-invariant Gibbs measures

**Credit and scope.** The method is known; what is done here is to run it for this model, uniformly in the
temperature. The doubling criterion for torus partition functions is taken from T. Grover, arXiv:2611.07400,
and S. Lu, arXiv:2611.11049 (who gives the squaring inequality, Lemma 2 below, in its sharp form); both go
back to OpenAI's proof of the periodic spin-one Haldane gap. The step from a small free-energy error to
uniqueness in the translation-invariant class follows H. Tasaki, arXiv:2610.34330. The whole scheme (one
finite inequality on doubled boxes gives a gap, one limit of all periodic boxes, and a unique periodic Gibbs
state, with chessboard estimates) is already in the manuscript of Sussman and Alpoge on
three-dimensional SU(2) lattice gauge theory (GitHub, ethanwsussman/Yang--Mills-LLM-experiment, file
YM3/YM3_II.tex, section "A finite-lattice criterion for confinement"). Its own README calls that manuscript
largely machine written and not vetted. It is credited here for the scheme, and nothing below rests on it. For
part of the range a stronger property is published: strong spatial mixing, which gives uniqueness among all
Gibbs measures, for q = 4 and w >= 0.262, q = 5 and w >= 0.127, q = 3 and w >= 0.393, and for q >= 6 and all w
(L. A. Goldberg, M. Jalsenius, R. Martin, M. Paterson, arXiv:math-ph/0507067, Theorem 3).

This file extends PROOF.md, which treats proper 4-colourings (w = 0, q = 4). It can be read alone. Status:
written 2026-12-24. `verify_potts.py` checks the numbers in Lemma 5 and every numerical inequality in Section
2; RESULT.md says which coefficients of which polynomials it recomputes. Sections 3 to 6 rest on the text
alone. Read once by a second agent of the same model on 2026-12-24 and reviewed for correctness by account D on
another model on 2026-12-25 (RESULT.md, "Review"); no person has read it.

## Not checked by program

`check_lemmas.py` computes both sides of the numbered statements and displayed formulas below on small tori, from the definitions, in
floating point, and changes each formula in turn to see that the test notices it. It is a test on finitely many
cases, not a proof. It does not test:

- Statements for all w in U: they are tested at single weights, among them the lower ends 0 and 61/256 of the three ranges and 3/32 and 19/64 of
  the shorter ones. The covering by cells in Lemma 5 is the work of `verify_potts.py`.
- Lemma 5 at q = 3 for q_8, which needs N_9/N_7 on C_16 (too slow here; `verify_potts.py` has it), and q_(N_0) itself, which needs
  Z(2N_0,2N_0). The seed inequality (2.1) is tested on rings of length 4, 6 and 8.
- Theorem A for all widths on spectra: these are computed for q^W up to 1100 (at w = 0 up to 1100 proper words). For the other widths the inequalities behind the
  three cases of the proof are recomputed.
- The bounds of Theorem B and Theorem C(a) on actual tori: C(r) is more than 9 * 10^8, so no torus in reach could violate them. Tested
  instead: (3.2), the four terms and the errors of Case 1, the general form 2e/(1-e) of Lemma 10, and the arithmetic of every
  constant. Lemma 10 and (4.1) themselves need W >= 4000.
- Theorem C(a), (b): that the limit mu_w exists and is a Gibbs measure on Z^2. The Gibbs property is tested on tori, and C(c) for rows on
  C_2 and C_4, not for mu_w.
- Theorem D (a) and (5.6), whose constants c, l_0 and C(N,r,q) the text does not give; (b) and (c), which are statements about measures on Z^2.
- Steps that pass to a limit: the definition of F, where the test uses the upper bound (log L_W)/W at the widths it has, and the limits N to infinity in Corollary E, and everything in 5.4 to 5.6 that starts with "for all
  large l". For the finite steps inside them (counts of windows and sites, the exponents, the inequalities for
  entropies) both sides are computed.
- The bound k for phi_N'' in Corollary E (the count of edges and the formula phi_N'' = Var(M)/N^2 are tested), and results quoted from other papers.

## 0. Model and results

Q is a set of q colours and w = exp(-beta) is in [0,1]. A colouring s of a finite graph is any map to Q; its
weight is w^(number of edges whose two ends have the same colour), with 0^0 = 1. So w = 0 is the uniform
measure on proper colourings and w = 1 gives independent colours. For n, m >= 2, Z(n,m;w) is the total weight
of the colourings of the torus C_n x C_m, where the cycle C_2 is a **double** edge, and P_{n,m} (expectation
E_{n,m}) is the probability measure proportional to the weight. (For w = 0 a double edge and a single edge are
the same.) Z(n,m) = Z(m,n) > 0.

T_W, for W >= 2, is the matrix on Q^W

    T_W = D^(1/2) B D^(1/2),   D = diag(w^(e(s))),   B(s,t) = w^(#{i : s_i = t_i}),

with e(s) the number of edges of C_W whose ends have equal colours in s (for W = 2: 0 or 2). T_W is real,
symmetric, with entries >= 0. L_W is its largest eigenvalue, which is also its spectral radius
(Perron-Frobenius).

Three cases are treated. U is the interval of the weights w; the other numbers are used below.

| q | U | N_0 | rho_e | rho | a |
|---|---|---|---|---|---|
| 4 | [0, 1] | 8 | 0.94 | 0.96 | 1/100 |
| 5 | [0, 1] | 6 | 0.74 | 0.77 | 1/100 |
| 3 | [61/256, 1] | 8 | 0.97 | 0.973 | 1/125 |

**All constants below depend on the case, and never on w in U.**

**Theorem A.** For all w in U and W >= 2, L_W is a simple eigenvalue of T_W, and every other eigenvalue lambda
satisfies |lambda| <= rho L_W. If W is even, |lambda| <= rho_e L_W.

**Theorem B.** Let w in U, n, m >= 2, r >= 1. Let I x J and I' x J' be boxes in Z_n x Z_m whose sides are arcs
of at most r points, at distance d in the l-infinity metric of the torus. If A depends only on the colours in
the first box and B only on those in the second, then

    |E_{n,m}[AB] - E_{n,m}[A] E_{n,m}[B]| <= C(r) |A|_inf |B|_inf exp(-a d),   C(r) = 2 exp(max(20, 2ar)).

**Theorem C.** For every w in U there is a probability measure mu_w on Q^(Z^2) such that

(a) if f depends on an r x r box and n, m >= r, then |E_{n,m}[f] - mu_w(f)| <= C(r) |f|_inf exp(-a
min(n,m)/2);

(b) mu_w is a Gibbs measure for the weight w (Section 4), invariant under all symmetries of Z^2 and all
permutations of the colours;

(c) if A and B are square integrable and depend on the colours in {x_1 <= 0} and in {x_1 >= d}, d >= 0, then
|Cov(A,B)| <= rho_e^d (Var A Var B)^(1/2) under mu_w. The same holds for x_2.

**Theorem D.** (a) For every r, every function V of the colours in an r x r window and every eps > 0 there are
c > 0 and l_0 such that for all w in U, all l >= l_0 and EVERY boundary condition xi in Q^(Z^2 minus the box),
the Gibbs measure in the box [1,l]^2 with boundary condition xi gives probability at most exp(-c l^2) to the
event |A_l V - mu_w(V)| > eps. Here A_l V is l^(-2) times the sum of V over all windows in the box.

(b) For every w in U, mu_w is the only translation-invariant Gibbs measure, and the only Gibbs measure that is
invariant under some subgroup of finite index of Z^2.

(c) For every w in U, mu_w is the only translation-invariant probability measure that maximizes h(nu) + log(w)
e(nu), where h is the entropy per site and e(nu) = nu(s_0 = s_(1,0)) + nu(s_0 = s_(0,1)) is the mean number of
equal pairs per site (the only equilibrium state). For w = 0, log(w) e(nu) means 0 if e(nu) = 0 and minus
infinity otherwise, so mu_0 is the only measure of maximal entropy on the proper colourings.

**Corollary E.** Let F(beta) be the free energy per site, the limit of l^(-2) log(partition function) for
boxes, which is the same for all boundary conditions and for square tori (Sections 5 and 6). On the interval of all beta >=
0 with exp(-beta) in U, F is continuously differentiable, F'(beta) = -2 mu_w(s_0 = s_(1,0)), and F' is
Lipschitz with one finite constant. For q = 4 and 5 this interval is [0, infinity).

NOT shown: uniqueness among all Gibbs measures, for q = 4 when w < 0.262, for q = 5 when w < 0.127, for q = 3
when w < 0.393; decay of correlations in a box with given boundary colours, or mixing of Glauber dynamics, in
the same ranges; anything for q = 3 when w < 61/256; that F is analytic; ferromagnetic weights w > 1.

## 1. Traces

Splitting the weight w^(e(s)) of every row evenly between the two matrices next to it gives

    Z(n,W;w) = tr T_W^n    for n, W >= 2.      (1.1)

For n = 2 there are two factors B(s,t) between the two rows, which is the double edge. B is the W-fold tensor
power of J + (w-1) Id with eigenvalues q - 1 + w > 0 and w - 1 <= 0, so T_W can have negative eigenvalues; for
even n, tr T_W^n is the sum of |lambda|^n over the eigenvalues with multiplicity.

Z(n,m;w), and the total weight N_h(w) of the colourings of C_{2N_0} x P_h (P_h the path on h sites), are
polynomials in w with nonnegative integer coefficients. So they do not decrease on [0,1].

We use that for a_i >= 0

    sum a_i^c <= (sum a_i^b)^(c/b)   for c >= b > 0.      (1.2)

If L_W is simple, S_W(k) is the sum of (|lambda|/L_W)^k over all other eigenvalues with multiplicity, k > 0
real. It does not increase in k.

**Lemma 1 (one starting state per orbit).** Let A be a symmetric matrix on a finite set and G a group of
permutations with A(gs,gt) = A(s,t). Then tr A^(2k) is the sum over orbits O of |O| |A^k e_s|^2, s any element
of O.

Proof. tr A^(2k) = sum_s |A^k e_s|^2, and g is an orthogonal matrix that commutes with A. QED

For T_W we take the colour permutations with the rotations and reflections of C_W, for paths the colour
permutations with the reversal. With y = B (D B)^(k-1) D^(1/2) e_s one has |T_W^k e_s|^2 = sum_t D(t) y(t)^2,
so tr T_W^(2k) = sum over s, t of D(s) D(t) G(s,t)^2 with G = B (D B)^(k-1). This is what the programs
evaluate.

## 2. Theorem A

f(u) = u^2/(2(1-u)^2), which increases on [0,1). N is always even. For w in U put

    q_N = 1 - Z(2N,2N)/Z(N,2N)^2,      p_N = 1 - Z(N,2N)/Z(N,N)^2.

By (1.1) and Z(n,m) = Z(m,n), 1 - q_N is the sum of the squares of the normalized weights
|lambda|^N/Z(N,2N) of T_{2N}, and 1 - p_N the same for T_N. So both are in [0,1).

**Lemma 2 (squaring; Lu).** If w_i >= 0, sum w_i = 1 and sum w_i^2 = 1 - u, u < 1, then 1 - (sum w_i^4)/(sum
w_i^2)^2 <= f(u).

Proof. sum_{i<j} w_i w_j = u/2, so (sum w_i^2)^2 - sum w_i^4 = 2 sum_{i<j} (w_i w_j)^2 <= u^2/2. QED

**Lemma 3 (one purity controls the spectrum).** If Z(2N,W)/Z(N,W)^2 >= 1 - u with u < 1/2, then L_W is simple,
S_W(N) <= u/(1-u), and |lambda|/L_W <= (u/(1-u))^(1/N) for every other eigenvalue.

Proof. The weights |lambda|^N/Z(N,W) of T_W sum to 1 and their squares to at least 1 - u. The largest is at
least the sum of the squares, so it is at least 1 - u > 1/2 and belongs to one eigenvalue only, which must be
L_W. The others sum to at most u, and S_W(N) <= u/(1-u). QED

**Lemma 4 (doubling).** If f(q_N) < 1 then p_{2N} <= f(q_N) and q_{2N} <= f(1 - (1 - f(q_N))(1 - q_N)^2).

Proof. The numbers |lambda|^N/Z(N,2N) for T_{2N} and Lemma 2 give the first bound, since Z(4N,2N)/Z(2N,2N)^2 =
(sum w^4)/(sum w^2)^2. For the second, the weights |lambda|^N/Z(N,4N) of T_{4N} have the sum of squares

    Z(2N,4N)/Z(N,4N)^2 = [Z(2N,4N)/Z(2N,2N)^2] [Z(2N,2N)/Z(N,4N)]^2.

The first factor is 1 - p_{2N} >= 1 - f(q_N). By (1.2) Z(N,4N) = tr T_N^(4N) <= (tr T_N^(2N))^2 = Z(N,2N)^2,
so the second factor is at least (1 - q_N)^2. Apply Lemma 2 again; f increases. QED

Lemmas 2 to 4 do not mention w or q.

**Lemma 5 (finite input, by computer).** For all w in U

| q | q_{N_0} at most | p_{N_0} at most | through |
|---|---|---|---|
| 4 | 0.1765 | 0.104 | N_7/N_5 on C_16 |
| 5 | 0.067 | 0.037 | N_5/N_3 on C_12 |
| 3 | 0.193 | 0.116 | N_9/N_7 on C_16 |

More exactly, (N_h/N_{h-2})^(N_0) >= (1 - q^) Z(N_0,2N_0)^2 with q^ the first number and h as in the last
column. Also Z(2N_0,W) (1 + g^(N_0)) >= Z(N_0,W)^2 for 2 <= W < N_0, with g = rho_e for even W and g = rho for
odd W.

Proof. Write T = T_{2N_0} and x = D^(1/2) 1, where 1 is the vector of ones. Then <x, T^(h-1) x> = <1, D (B
D)^(h-1) 1> = N_h. For odd h >= 3 and y = T^((h-3)/2) x we get <y,y> = N_{h-2} > 0 and <y, T^2 y> = N_h, so by
the Rayleigh principle

    L_{2N_0}^2 >= N_h/N_{h-2},   and   Z(2N_0,2N_0) >= L_{2N_0}^(2N_0) >= (N_h/N_{h-2})^(N_0),      (2.1)

as all terms of the trace of an even power are >= 0. So all three assertions are inequalities (constant) *
prod P_i(w)^(e_i) <= prod R_j(w)^(f_j) between products of polynomials with nonnegative coefficients. On a
cell [b,c] of [0,1] the right side is at least its value at b and the left side at most its value at c. The
script cuts U into dyadic cells that cover it without a gap and on each of them checks, in integers, that the
value of the right side at b is at least that of the left side at c. QED

(The binding case for q = 4 is w = 0, where the two bounds are 0.176490 and 0.103933. That they decrease in w
is seen in the numbers and used nowhere. No limit w -> 0 or w -> 1 is taken: the closed cells contain both end
points.)

**Lemma 6 (even widths).** If W is even and N <= W <= 2N, then Z(2N,W)/Z(N,W)^2 >= (1 - q_N)(1 - p_N)^2.

Proof. By (1.2) Z(2N,W) = tr T_{2N}^W >= Z(2N,2N)^(W/2N) and Z(N,W) = tr T_N^W <= Z(N,N)^(W/N). So the
quotient is at least R^(W/2N), R = Z(2N,2N)/Z(N,N)^4 = (1-q_N)(1-p_N)^2 <= 1, and W/2N <= 1. QED

**Lemma 7 (all widths).** Let q_N, p_N < 1/2 and W >= N, of any parity.

(a) Z(2N,W)/Z(N,W)^2 >= [(1-q_N)(1-p_N)]^(W/N) (1-2q_N)/(1-q_N) (1-p_N)^2, and L_{2N}^N >= (1-q_N)(1-p_N)
L_N^(2N).

(b) Let 0 < x <= 1 with L_{2N}^(2N) >= x Z(N,2N)^2, let s = (1/x - 1)/2 < 1, and W <= 2N. Then
Z(2N,W)/Z(N,W)^2 >= x (1-s) (1-p_N)^2. One may take x = (1-q_N)(1-p_{2N}); for N = N_0 also x = 1 - q^.

Proof. As W may be odd and eigenvalues negative, we use Z(2N,W) = tr T_{2N}^W >= L_{2N}^W (1 - S_{2N}(W)),
Z(N,W) <= L_N^W (1 + S_N(W)). Lemma 3 for T_N (width N, u = p_N) gives S_N(W) <= S_N(N) <= p_N/(1-p_N), so 1 +
S_N(W) <= 1/(1-p_N).

(a) Lemma 3 for T_{2N} (u = q_N) gives S_{2N}(W) <= q_N/(1-q_N). Its proof gives L_{2N}^N >= (1-q_N) Z(N,2N),
and Z(N,2N) = (1-p_N) Z(N,N)^2 >= (1-p_N) L_N^(2N). So (L_{2N}/L_N^2)^W >= [(1-q_N)(1-p_N)]^(W/N).

(b) L_N^(4N) <= (tr T_N^(2N))^2 = Z(N,2N)^2, so (L_{2N}/L_N^2)^(2N) >= x and, as W <= 2N and x <= 1,
(L_{2N}/L_N^2)^W >= x. Next S_{2N}(W) <= S_{2N}(N) = Z(N,2N)/L_{2N}^N - 1 <= x^(-1/2) - 1 <= s, since
(1+2s)^(1/2) <= 1 + s. The first choice of x is right because the largest of the weights
|lambda|^(2N)/Z(2N,2N) of T_{2N} is at least the sum of their squares, 1 - p_{2N}, so L_{2N}^(2N) >=
(1-p_{2N}) Z(2N,2N) = (1-p_{2N})(1-q_N) Z(N,2N)^2. The second is (2.1) with Lemma 5. QED

All these bounds decrease in q_N and p_N, so they stay true when upper bounds are put in their place. From
Lemma 5 and Lemma 4 the script computes upper bounds for N = N_0, 2N_0, 4N_0, ..., rounded up, until q_N <=
1/1000 at a level N = K. The tables (rounded up here) are

| q = 4: N | 8 | 16 | 32 | 64 | 128 = K |
|---|---|---|---|---|---|
| q_N | .1765 | .1297 | .0562 | .00775 | .000124 |
| p_N | .104 | .0230 | .0111 | .00177 | .0000305 |

| q = 5: N | 6 | 12 | 24 = K |
|---|---|---|---|
| q_N | .067 | .0116 | .000277 |
| p_N | .037 | .00258 | .0000679 |

| q = 3: N | 8 | 16 | 32 | 64 | 128 | 256 = K |
|---|---|---|---|---|---|---|
| q_N | .193 | .169 | .114 | .0404 | .00377 | .0000288 |
| p_N | .116 | .0286 | .0206 | .00826 | .000883 | .00000714 |

**Lemma 8 (tail).** Let y = 2.1 q_K with the bound of the table. For N = 2^j K, j >= 0: q_N <= y^(2^j)/2.1 and
p_N <= y^(2^j), and p_N <= 0.12 y^(2^j) if j >= 1.

Proof. For 0 <= u <= 1/1000: 1 - (1-f(u))(1-u)^2 <= 2u - u^2 + f(u) <= 2u, and f(2u) = 2u^2/(1-2u)^2 <= 2.1
u^2, f(u) <= 0.51 u^2. By Lemma 4, 2.1 q_{2N} <= (2.1 q_N)^2, and q_N stays below 1/1000. Then p_{2N} <= 0.51
q_N^2 <= (0.51/4.41) y^(2^(j+1)). The script checks p_K <= y. QED

**Proof of Theorem A.** Lemma 3 is applied to a lower bound 1 - u of Z(2N,W)/Z(N,W)^2 with u < 1/2 and u/(1-u)
<= rho^N, or rho_e^N for even W.

1. 2 <= W < N_0, N = N_0: by Lemma 5, 1 - u = 1/(1 + g^(N_0)).
2. N <= W <= 2N, N = N_0, 2N_0, ..., K: Lemma 6 for even W and Lemma 7(b) for all W (x = 1 - q^ for N = N_0, x
   = (1-q_N)(1-p_{2N}) for N > N_0). The script checks both inequalities at every level.
3. W >= 2K. Let N = 2^j K <= W <= 2N, j >= 1, z = y^(2^j) <= y^2. For even W, Lemma 6 gives u <= q_N + 2p_N <=
   0.72 z, so u/(1-u) <= z <= rho_e^N because y <= rho_e^K. For any W, Lemma 7(a) with W/N <= 2 gives 1 - u >=
   (1-q_N)(1-2q_N)(1-p_N)^4, u <= 3q_N + 4p_N <= 1.91 z and u/(1-u) <= 2z. This is <= rho^N because 2y^2 <=
   rho^(2K) and y <= rho^K. The script checks the three inequalities between y and powers of rho_e and rho.
   The two bounds of u/(1-u) hold because z <= y^2 < 10^-5. QED

**Two shorter ranges.** The same argument starts from N_0 = 6, through N_5/N_3 on C_12, for q = 4, U = [3/32, 1],
with q_6 <= 0.17, p_6 <= 0.098, rho_e = 0.91, rho = 0.94, and for q = 3, U = [19/64, 1], with q_6 <= 0.185,
p_6 <= 0.108, rho_e = 0.94, rho = 0.96; in both K = 96. Lemmas 5 to 8 and the proof of Theorem A hold word for
word. The script recomputes all coefficients of these two records (claims potts_q4_upper_* and
potts_q3_upper_*). Theorems B to E use only the three cases of Section 0.

In every case the N that was used, call it N'(W), is N_0 for W < N_0 and can be taken as the largest N_0 2^j
<= W otherwise. So N'(W) <= max(N_0, W), and S_W(N'(W)) <= 1.

**Lemma 9 (trace bound).** S_W(k) <= exp(-a k) for all w in U and all integers k >= 1, W >= 2 with W <= exp(a
k).

Proof. The script checks y <= exp(-4aK) and rho <= exp(-2a) (with 11/4 in place of e). So q_N, p_N <=
exp(-4aN) for N = 2^j K. As W >= 2, k >= (log 2)/a > 69.

(i) k < K. This does not occur for q = 5. Otherwise W <= exp(aK) < 8 = N_0 (aK is 1.28 for q = 4 and 2.048 for
q = 3), so S_W(8) <= 1 and S_W(k) <= rho^(k-8) <= exp(-2a(k-8)) <= exp(-ak).

(ii) k >= K. Let N = 2^j K <= k < 2N. If W >= N, Lemma 7(a) and Bernoulli's inequality give, with X = W/N >=
1, u <= X(q_N + p_N) + 2q_N + 2p_N <= 3X(q_N + p_N) <= (6/N) W exp(-4aN) <= (6/N) exp(-2aN), as W <= exp(ak)
<= exp(2aN). N >= 24, so u <= 1/4 and S_W(k) <= S_W(N) <= u/(1-u) <= (8/N) exp(-2aN) <= exp(-ak). If W < N,
then N'(W) is N_0 times a power of 2, and it is less than N or equal to N_0 <= N/2, so N'(W) <= N/2 <= k/2 and
S_W(k) <= rho^(k-N'(W)) S_W(N'(W)) <= rho^(k/2) <= exp(-ak). QED

## 3. Theorem B

Fix w and W, let t = T_W/L_W, v >= 0 the unit eigenvector for L_W and R = t - |v><v|. Then t^s = |v><v| + R^s
for s >= 1, the operator norm of R^s is at most rho^s and its trace norm is S_W(s). For a function A of b
consecutive rows x_1, ..., x_b let

    A^(s,s') = sum over x_1 = s, x_2, ..., x_b = s' of A(x) t(x_1,x_2) ... t(x_{b-1},x_b),

the diagonal matrix of A if b = 1. (A diagonal matrix commutes with D^(1/2), so it does not matter that the
weight of a row is split.) Entry by entry |A^| <= |A|_inf t^(b-1), and a matrix dominated in this way by a
nonnegative matrix has at most its norm. So

    |A^| <= |A|_inf in operator norm.      (3.1)

On Z_n x Z_W with rows {i} x Z_W, let A depend on b rows and B on b' other rows, with s_1 >= 1 steps from the
last row of A to the first of B and s_2 >= 1 from the last of B to the first of A. Then (b-1) + (b'-1) + s_1 +
s_2 = n and

    E[AB] = tr(A^ t^(s_1) B^ t^(s_2))/tr t^n,      E[A] = tr(A^ t^(n-b+1))/tr t^n.      (3.2)

**Lemma 10 (short arcs).** Let W >= 40/a, m >= 2W, and let g be a function of at most W consecutive rows of
Z_m x Z_W. Then |E_{m,W}[g] - <v,g^ v>| <= 4 |g|_inf exp(-aW).

Proof. With b <= W rows, m - b + 1 > W. As W <= exp(aW), Lemma 9 gives S_W(m-b+1), S_W(m) <= S_W(W) <=
exp(-aW) =: e < 1/2. So E = (<v,g^ v> + z)/(1 + z') with z and z' of absolute value at most |g|_inf e and e,
and |E - <v,g^ v>| <= 2e|g|_inf/(1-e). QED

**Proof of Theorem B.** Let |A|_inf = |B|_inf = 1. The distance is the larger of d_1 = dist(I,I') in Z_n and
d_2 = dist(J,J') in Z_m; by symmetry let d = d_1 >= d_2. So d <= n/2. For d = 0 the bound is trivial. Let n_0
= max(40/a, 4r). If n < n_0, then d < n_0/2 and |Cov| <= 2 = C(r) exp(-a n_0/2) <= C(r) exp(-ad). Now let n >=
n_0, d >= 1. Then

    exp(an/4) >= 2n,      (3.3)

since e^10 > 22000 > 80/a and an/4 - log(2n) increases for n >= 4/a.

*Case 1: m <= exp(an/4).* Take rows {i} x Z_m, so W = m. A and B depend on b, b' <= r rows and s_1, s_2 >= d.
As s_1 + s_2 >= n - 2r >= n/2 we may assume s_2 >= n/4. By Lemma 9 S_m(k) <= exp(-ak) for k >= n/4. Put alpha
= <v,A^ v>, beta = <v,B^ v>. Then

    tr(A^ t^(s_1) B^ t^(s_2)) = alpha beta + <v,A^ R^(s_1) B^ v> + <v,B^ R^(s_2) A^ v> + tr(A^ R^(s_1) B^ R^(s_2)) = alpha beta + e_1,

|e_1| <= 2 rho^d + rho^d S_m(s_2) <= 3 exp(-2ad). In the same way tr(A^ t^(n-b+1)) = alpha + e_2, tr(B^
t^(n-b'+1)) = beta + e_3, tr t^n = 1 + e_0, where |e_0|, |e_2|, |e_3| <= exp(-3an/4) <= exp(-ad) and < 10^-10,
as n - r >= 3n/4 >= d. Hence

    |Cov| = |(alpha beta + e_1)(1 + e_0) - (alpha + e_2)(beta + e_3)|/(1 + e_0)^2 <= 4(2|e_1| + |e_0| + |e_2| + 2|e_3|) <= 40 exp(-ad).

*Case 2: m > exp(an/4).* Then m >= 2n. Take rows Z_n x {j}, so W = n. As d_2 <= d <= n/2, the arcs J, J' lie
in one arc of at most 2r + n/2 <= n points. Lemma 10 applies to A, B and AB on the torus with m rows and on
the torus with 2n rows, with the same <v,g^ v>. So the three expectations differ by at most 8 exp(-an) and the
covariances by at most 24 exp(-an) <= 24 exp(-2ad). In Z_n x Z_{2n} the distance of I and I' is still d and 2n
<= exp(an/4), so Case 1, which uses only the first coordinate, applies. Together |Cov| <= 64 exp(-ad) <= C(r)
exp(-ad). QED

## 4. Theorem C

**The specification.** For a finite K in Z^2 and xi in Q^(Z^2) let gamma_K(. | xi) be the measure on the
colourings that agree with xi outside K, with probabilities proportional to w^(number of edges with at least
one end in K and equal colours). For w > 0 it is defined for all xi. For w = 0 it is defined if xi has an
extension without equal pairs at the edges that meet K. A probability measure nu is a Gibbs measure for w if
for each finite K, nu-almost all xi allow gamma_K(. | xi) and it is the conditional law of nu given the
colours outside K; for w = 0 we also require that nu gives probability 1 to the proper colourings. gamma_K(g |
xi), g local, depends on finitely many colours of xi.

**Convergence.** Let g depend on an r x r box, n_0 = max(40/a, 4r), W >= n_0 and m >= W - 1. The proof of
Lemma 10 with b <= r rows, m - b + 1 >= W - r >= 3W/4 and W <= exp(3aW/4) gives

    |E_{m,W}[g] - <v,g^ v>| <= 4 |g|_inf exp(-3aW/4).      (4.1)

So two tori with rows of length W and at least W - 1 rows differ by at most 8 |g|_inf exp(-3aW/4). Rows of
length n: E_{m,n} and E_{n+1,n} are both close to E_{n,n}, m >= n. Rows of length n + 1, read in the other
direction: E_{n+1,n} is close to E_{n+1,n+1} (there are n = W - 1 rows). So |E_{n,n}[g] - E_{n+1,n+1}[g]| <=
16 |g|_inf exp(-3an/4) for n >= n_0. As 1 - exp(-3a/4) >= a/2, the sum over all n' >= n is at most (32/a)
|g|_inf exp(-3an/4). So E_{n,n}[g] has a limit mu_w(g), and for m >= n >= n_0

    |E_{m,n}[g] - mu_w(g)| <= (32/a + 8) |g|_inf exp(-3an/4) <= |g|_inf exp(-an/2),

because exp(-an/4) <= e^-10 and 32/a + 8 <= 4008. E_{n,m} is treated by exchanging the coordinates; P_{n,n} is
invariant under this. For n = min(n,m) < n_0 the difference is at most 2|g|_inf = C(r) exp(-a n_0/2) |g|_inf.
This is (a). By Kolmogorov's theorem the numbers mu_w(g) define a measure.

**(b)** The symmetries hold on Z_n x Z_n and pass to the limit. For finite K and local g and large n,
E_{n,n}[g] = E_{n,n}[gamma_K(g | .)], where gamma_K(g | .) is local; let n -> infinity. For w = 0 each edge
has equal ends with probability 0 on every torus, so also under mu_0.

**(c)** Let W be even and m -> infinity in E_{m,W}. By (3.2) and Theorem A the limit is the measure mu_{w,W}
under which rows x_1, ..., x_b have probability v(x_1) t(x_1,x_2) ... t(x_{b-1},x_b) v(x_b): a stationary
Markov chain on {v > 0} with one-row law v^2 and transition matrix t(s,s') v(s')/v(s). Let A depend on rows <=
0 and B on rows >= d, both of mean 0 and local, g(s) = E[A | row 0 = s], h(s) = E[B | row d = s]. Then E[AB] =
<gv, t^d hv>, and gv, hv are orthogonal to v, so by Theorem A for even W |E[AB]| <= rho_e^d |gv| |hv| <=
rho_e^d (E A^2 E B^2)^(1/2). By (a), with m -> infinity first, mu_{w,W} -> mu_w on local functions as W ->
infinity through even numbers. So the bound holds for local A, B under mu_w. These are dense in the L^2 spaces
of the two half planes. For x_2 use the symmetry. QED

## 5. Theorem D

**5.1 Free energy.** For even M, W: L_M^W <= tr T_M^W = Z(M,W) = tr T_W^M <= q^W L_W^M. Take logarithms,
divide by M and let M -> infinity: log L_W >= W limsup (log L_M)/M. So F = F(w) = lim (log L_M)/M over even M
exists and L_W >= exp(F W) for even W. Here 0 <= F <= log q: the upper bound is clear from T_W <= J entrywise,
and L_W >= 1 for even W, because the two states s = 1212..., s' = 2121... have T_W(s,s') = T_W(s',s) = 1. For
even M

    Z(M,M;w) >= L_M^M >= exp(F M^2).      (5.1)

For N = N_0 2^j, Lemma 7(a) gives (log L_N)/N - (log L_{2N})/(2N) <= -log((1-q_N)(1-p_N))/(2N^2). Summing over
N, 2N, 4N, ... and with S_N(N) <= p_N/(1-p_N),

    Z(N,N;w) = L_N^N (1 + S_N(N)) <= exp(F N^2 + delta_N),   delta_N = p_N/(1-p_N) + sum_{i>=0} 4^(-i) (1/2) (-log((1-q)(1-p)))_{2^i N}.      (5.2)

With the bounds of Section 2 for q_N, p_N, which do not depend on w, delta_N is a number that does not depend
on w and tends to 0 as N = N_0 2^j -> infinity.

**5.2 Lower bound for every boundary condition.** Let Z_xi(l) be the sum over the colourings of [1,l]^2 of
w^(number of equal pairs at edges inside the box and between the box and its outer neighbours, coloured by
xi), and c_l the same without the outer neighbours (free box). *There is a constant kappa, independent of w in
U, with*

    Z_xi(l) >= exp(F l^2 - kappa l)   for all l >= 5 and ALL xi in Q^(Z^2 minus the box).      (5.3)

Proof. First, c_M >= Z(M,M), as the torus has the same sites and more edges, and w <= 1. Also c_{l+1} >= c_l:
add the new sites one after the other; each has at most two coloured neighbours, and as q >= 3 it can be given
a colour that makes no equal pair.

*q = 4, 5.* Let sigma be ANY colouring of the inner box [2,l-1]^2, equal pairs allowed. The ring [1,l]^2 minus
[2,l-1]^2 is a cycle of even length 4(l-1). A corner of the ring has two outer neighbours and no neighbour in
the inner box; any other site of the ring has one of each. So for each site of the ring at least q - 2 >= 2
colours differ from the colours of its neighbours outside the ring. An even cycle can be properly coloured
from lists of size 2 (if all lists are equal, alternate; otherwise take neighbours u, u' with different lists,
give u a colour that is not in the list of u', and go around the cycle from u away from u', ending at u'). So
sigma extends to the box in such a way that no edge outside the inner box, those to xi included, has equal
ends. This needs nothing from xi. So Z_xi(l) >= c_{l-2} >= c_{l-3}, and with M the even one of l-2, l-3 and
(5.1), Z_xi(l) >= exp(F (l-3)^2) >= exp(F l^2 - 6 l log q).

*q = 3.* There are 4l edges between the box and its outer neighbours, so Z_xi(l) >= w_0^(4l) c_l with w_0 =
61/256, and c_l >= Z(M,M) for the even M in {l, l-1}. So Z_xi(l) >= exp(F l^2 - (2 log 3 + 4 log(1/w_0)) l).
QED

**5.3 Reflecting cells.** Let V be a function of an r x r window, |V| <= 1, 0 <= t <= 1. Let N = N_0 2^j, N' =
N/2 >= r, K >= 2 even, L = K N'. (This K is a number of cells, not the level K of Section 2.) Cut the box
[0,L]^2, which has (L+1)^2 sites, into the K^2 closed cells Q_{ij} = [iN',(i+1)N'] x [jN',(j+1)N']; neighbours
share a line of sites. phi, a function of the colours in a cell, is the sum of V over the (N'-r+1)^2 windows
that lie in the half-open cell [iN',(i+1)N'-1] x [jN',(j+1)N'-1]. So no window is counted in two cells. Let
Phi be the sum of phi over the cells, and

    W_free = sum over all colourings of the box of w^(number of equal pairs) exp(t Phi).

An edge on a line shared by two cells is in both. **Each of the two cells gets the factor w^(1/2) for an equal
pair on it.** An edge on the outer boundary of the box is in one cell; we give it the factor w^(1/2) >= w as
well. This only increases the sum; call the new sum W'. So now in every cell an edge on the boundary of the
cell has the weight w^(1/2) for an equal pair, any other edge w. Only w^(1/2) >= 0 is used.

*Rows.* Let G be the matrix, indexed by the q^(L+1) colourings of a row, whose entry G(s,s') is the sum over
the strip of rows 0, ..., N' with row 0 = s and row N' = s' of the product of all cell weights and exp(t phi)
for the K cells of the strip. Then W' = <1, G^K 1> <= q^(L+1) |G|^K, and |G|^K = |G G^T|^(K/2) <= tr (G
G^T)^(K/2). G^T belongs to the strip that is reflected in the row direction. In the product G G^T G ... the
two half weights of an edge on a shared row multiply to w. So tr (G G^T)^(K/2) is a sum of the same kind over
Z_L x [0,L], periodic in the row index, in which the cells with odd i are reflected before phi is taken; edges
on the first and the last column still have weight w^(1/2).

*Columns.* Read this sum by columns, which are colourings of C_L. All K column strips carry the same weights,
so it is <1, H^K 1> with H the matrix of one column strip, in which the edges on the two outer columns have
weight w^(1/2). It is at most q^L tr (H H^T)^(K/2) <= q^L (tr H H^T)^(K/2), as H H^T >= 0 and by (1.2). Now tr
H H^T is a sum over the torus with L rows and N = 2N' columns, all edges with weight w. Read by rows again it
is tr (G' G'^T)^(K/2) <= (tr G' G'^T)^(K/2), where G' is the matrix of the strip with i even, indexed by
colourings of C_N, and G'^T that of the strips with i odd. And tr G' G'^T = Z^, the sum over the colourings of
the torus Z_N x Z_N of w^(number of equal pairs) exp(tY), with Y the sum of phi over its four cells, each
reflected as described. With (K/2)^2 = L^2/N^2

    W_free <= W' <= q^(2L+1) (Z^)^(L^2/N^2).      (5.4)

P_{N,N} is invariant under translations and under reflections in lines of sites, so each of the four terms of
Y has the expectation (N'-r+1)^2 mu_N(V), mu_N(V) = E_{N,N}[V], and |E Y - N^2 mu_N(V)| <= 4(N'^2 -
(N'-r+1)^2) <= 4Nr. As |Y| <= N^2, Hoeffding's lemma, E exp(tY) <= exp(t E Y + t^2 N^4/2), and (5.2) give

    log Z^ <= F N^2 + delta_N + t N^2 mu_N(V) + 4tNr + t^2 N^4/2.      (5.5)

**5.4 Proof of (a).** Let |V| <= 1, eps <= 1. Let l >= N + 1, and L = KN' with K even the largest such number
with L + 1 <= l. Then l - L <= N and l^2 - L^2 <= 2Nl. Let S = l^2 A_l V be the sum of V over all windows in
[1,l]^2, and place [0,L]^2 in this box. At most l^2 - K^2 (N'-r+1)^2 <= 2Nl + 4L^2 r/N windows are not counted
in Phi, and at most 2Nl sites are outside the smaller box; the edges at these sites have weight <= 1. So by
(5.4), (5.5) and 0 <= F <= log q there is C = C(N,r,q) with

    sum over the colourings of [1,l]^2 of w^(equal pairs inside) exp(tS) <= exp( l^2 [F + delta_N/N^2 + t mu_N(V) + 8tr/N + t^2 N^2/2] + C l ).      (5.6)

The equal pairs between the box and xi only make weights smaller. So with (5.3) and Markov's inequality, for
the Gibbs measure P_xi in the box (at w = 0 it exists for every xi, as Z_xi(l) > 0),

    P_xi( A_l V >= mu_w(V) + eps ) <= exp( l^2 [delta_N/N^2 + t(mu_N(V) - mu_w(V) + 8r/N) + t^2 N^2/2 - t eps] + (C + kappa) l ).

By Theorem C(a), |mu_N(V) - mu_w(V)| <= C(r) exp(-aN/2) for all w in U. Choose N so large that mu_N(V) -
mu_w(V) + 8r/N <= eps/2 and delta_N <= eps^2/16 for all w in U, and t = eps/(2N^2). The bracket is at most
(1/16 - 1/4 + 1/8) eps^2/N^2 = -eps^2/(16N^2). N, C and kappa do not depend on w, xi or l. So the probability
is at most exp(-eps^2 l^2/(32N^2)) for l >= l_0. Apply this to V and -V; the sum
of the two bounds is at most exp(-c l^2) with c = eps^2/(64N^2) for l >= l_0, after l_0 is enlarged. QED

**5.5 Proof of (b).** Let nu be a translation-invariant Gibbs measure. nu(|A_l V - mu_w(V)| > eps) is the
nu-average of the same probability under P_xi, so it tends to 0, and nu(A_l V) -> mu_w(V). By translation
invariance nu(A_l V) = ((l-r+1)/l)^2 nu(V). So nu(V) = mu_w(V) for every local V.

Let nu be a Gibbs measure invariant under a subgroup G of finite index k. The average of its k translates over
Z^2/G is a translation-invariant Gibbs measure, so it is mu_w. Hence nu <= k mu_w, and nu has a bounded
density h with respect to mu_w, which is G-invariant mu_w-almost surely. By Theorem C(c), mu_w(A times B moved
by x) -> mu_w(A) mu_w(B) as |x| -> infinity, first for local and then for all square-integrable A, B. So every
G-invariant set E has mu_w(E) = mu_w(E)^2, h is constant, and nu = mu_w. QED

**5.6 Proof of (c).** Let w > 0. For a translation-invariant nu let H_nu(l) be the entropy of the colours in
[1,l]^2 and e_l the number of equal pairs inside [1,l]^2; nu(e_l) = l(l-1) e(nu). For a set E of colourings of
the box write c_l(E) for its total weight, so c_l = c_l(all). By the inequality between the arithmetic and
geometric mean (Gibbs' inequality)

    H_nu(l) + log(w) nu(e_l) = sum_s nu(s) log( w^(e_l(s))/nu(s) ) <= log c_l.

(5.6) with t = 0 gives limsup (log c_l)/l^2 <= F + delta_N/N^2 for every N, so <= F. Hence h(nu) + log(w)
e(nu) <= F for all nu.

mu_w attains F. Given xi outside the box, the entropy of the Gibbs measure P_xi is log Z_xi(l) - log(w)
E_xi[equal pairs inside and to xi] >= log Z_xi(l) - log(w) E_xi[e_l], since log(w) <= 0. Average over xi:
H_mu(l) + log(w) mu_w(e_l) >= F l^2 - kappa l by (5.3).

Let nu be translation invariant and nu != mu_w. There are a local V, |V| <= 1, and eps in (0,1] with nu(V) >
mu_w(V) + 2 eps. Let E be the set of colourings of the box with A_l V >= mu_w(V) + eps. As in 5.4, but with no
division by Z_xi, c_l(E) <= exp((F - 2c) l^2) for some c > 0 and all large l. Let pi = nu(E). As A_l V <= 1,
nu(A_l V) <= mu_w(V) + eps + 2 pi, so pi >= eps/4 for large l. Splitting the sum over E and its complement,

    H_nu(l) + log(w) nu(e_l) <= log 2 + pi log c_l(E) + (1 - pi) log c_l <= F l^2 - 2c pi l^2 + o(l^2),

so h(nu) + log(w) e(nu) <= F - c eps/2 < F. For w = 0 the same proof works for measures on proper colourings,
with the terms log(w) e left out; for all other nu the value is minus infinity. QED

## 6. Corollary E

(5.3) and (5.6) with t = 0 show that l^(-2) log Z_xi(l) and l^(-2) log c_l tend to F(w), uniformly in xi. For
the l x l torus, Z(l,l;w) <= c_l as in 5.2. For l >= 6 colour row 0 and column 0 of the torus without equal
pairs; this is possible because they are two cycles with one common site and q >= 3. The other sites form an
(l-1) x (l-1) box all of whose outer neighbours are coloured, so by (5.3) Z(l,l;w) >= exp(F (l-1)^2 - kappa
(l-1)). Hence l^(-2) log Z(l,l;w) tends to F(w) for all l -> infinity, uniformly in w. Let beta >= 0 with w = exp(-beta) in U, and
phi_N(beta) = N^(-2) log Z(N,N;exp(-beta)). With M the number of equal pairs on the torus, phi_N' =
-E_{N,N}[M]/N^2 = -2 P_{N,N}(s_0 = s_(1,0)), which by Theorem C(a) tends to -2 mu_w(s_0 = s_(1,0)) uniformly
in beta. So F is continuously differentiable with this derivative. Further phi_N'' = Var(M)/N^2 is N^(-2)
times the sum over pairs of edges of the covariances of the events "equal ends". For a given edge there are at
most 100(d+1) edges at distance d, so by Theorem B with r = 2 phi_N'' <= 2 C(2) sum_{d>=0} 100(d+1) exp(-ad)
=: k for all N and beta. So all phi_N', and their limit F', are Lipschitz with the constant k. QED

(So there is no first-order transition in the temperature. The corollary says nothing about higher
derivatives.)

## 7. What the proof uses from outside, and remarks

Perron-Frobenius for nonnegative matrices; the Rayleigh principle; Hoeffding's lemma; Kolmogorov's extension
theorem; density of local functions in L^2; the numbers checked by `verify_potts.py`. No theorem on
equilibrium states (Dobrushin, Lanford and Ruelle) is used.

1. For q = 3 the ring argument of 5.2 is not available, since a site of the ring may keep only one colour.
   This is why the constants degenerate as w -> 0 there even if the finite input held. At q = 3, w = 0
   correlations are expected to decay only algebraically, so no uniform statement can be expected down to w =
   0.
2. For q = 5, w = 0, contraction on two-row strips is in J. Platnick and D. Randall, arXiv:2611.35288, Lemma
   3.1; other work of December 2026 on uniqueness for five colours is listed in STATEMENT.md. The case q = 5
   is recorded here because the same argument covers all w at once.
3. The rates are far from sharp. Floating-point spectra at q = 4, w = 0 suggest a ratio near 0.61, against
   0.94 here.
