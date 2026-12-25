# Uniform 4-colourings of the square lattice: decay on all tori, and uniqueness among translation-invariant Gibbs measures

**Credit and scope.** The engine of this proof is a doubling criterion for partition functions of
tori ("purity bootstrap"). It comes from OpenAI's proof of the periodic spin-one Haldane gap
(preprint of 24 September 2026, not opened; read through the next two papers). T. Grover,
arXiv:2611.07400, Section VI, applies it to two-dimensional tensor-network norms, including one with
classical Ising weights, and S. Lu, arXiv:2611.11049, gives the sharp form of the squaring
inequality (Lemma 2 below) and an asymmetric recursion. Both papers were opened. The argument for
uniqueness in the translation-invariant class (Theorem D) follows a scheme that H. Tasaki,
arXiv:2610.34330 (opened), used for ground states of the spin-one chain: a free-energy error that
tends to zero on large blocks, together with a bound on exponential moments per block. The whole
scheme, with one limit of all periodic boxes, chessboard estimates and a unique periodic Gibbs state
from one finite inequality, is already in the manuscript of Sussman and Alpoge on three-dimensional
SU(2) lattice gauge theory (GitHub, ethanwsussman/Yang--Mills-LLM-experiment, YM3/YM3_II.tex, section
"A finite-lattice criterion for confinement"; statements read, proofs not). Its repository calls it
largely machine written and not vetted, so it is credited for the scheme and nothing here rests on
it. What is done here is to carry this out for 4-colourings, with an exact finite input.
PROOF_POTTS.md extends the result to positive temperature and to 3 and 5 colours.

**What this answers of Sokal's Problem 3.2.** A. D. Sokal (arXiv:cond-mat/0004231, Problem 3.2,
opened) asks to prove "uniqueness of the infinite-volume Gibbs measure and exponential decay of
correlations" for several colouring models, among them q = 4 on the square lattice. Shown here for
q = 4: exponential decay on all periodic tori and in the limit measure, and uniqueness among Gibbs
measures that are invariant under a finite-index group of translations. NOT shown: uniqueness among
all Gibbs measures. NOT shown: decay in a finite box with arbitrary boundary colours, triviality of
the tail field, or anything about Glauber dynamics. So the problem is answered only in part, and the
uniqueness half of it stays open for q = 4.

Status: written 2026-12-24. Read in full by a second agent of the same model family on 2026-12-24
(RESULT.md, "Second reading") and reviewed for correctness by account D on another model on 2026-12-25
(RESULT.md, "Review"); no person has read it. Sections 1 and 2 use numbers that `verify.py`
recomputes and checks; Sections 3 to 5 (Theorems B, C, D) rest on the text alone.

## Not checked by program

`check_lemmas.py` computes both sides of the numbered statements and displayed formulas below on small tori, from
the definitions, in floating point (the four large counts of Section 1 also modulo two primes), and changes each
formula in turn to see that the test notices it. It is a test on finitely many cases, not a proof. Where the text
needs sizes that no program lists, the same step is tested at N = 2 and 4 in the Potts model, for q = 2 to 5 and
several weights, since the lemmas on doubling do not depend on the model. It does not test:

- Theorem A for W >= 8 on a spectrum: the spectra are computed for W = 2 to 7. For the larger widths the inequalities
  between q_N, p_N, y and the powers of 0.96 and 0.94 are recomputed. The bounds q_N, p_N for N >= 16 and Z(16,16) are out of
  reach; the seed inequalities are tested on rings of length 4, 6 and 8.
- The bounds of Theorem B and Theorem C(a) on actual tori: C(r) is more than 9 * 10^8, so no torus in reach could violate them.
  Tested instead: the trace formulas (3.2), the four terms and the errors of Case 1, the general form 2e/(1-e) of Lemma 9, and
  the arithmetic of every constant. Lemma 9 and (4.1) themselves need W >= 4000.
- Theorem C(a), (b): that the limit mu exists and is a Gibbs measure on Z^2. The Gibbs property is tested on tori, and C(c) for rows on
  C_2 and C_4, not for mu.
- Theorem D (a) and (5.6), whose constants c, l_0 and C(N,r) the text does not give; (b) and (c), which are statements about
  measures on Z^2.
- Steps that pass to a limit: the definition of F, where the test uses the upper bound (log L_W)/W at W = 4 or 6, and everything in 5.4 to 5.6 that starts with "for all
  large l". For the finite steps inside them (counts of windows and sites, the exponents, the inequalities for
  entropies) both sides are computed.
- The remark on the asymmetric recursion of Lu (Section 6, (1)), and results quoted from other papers.

## 0. Notation and results

A colouring is always a proper colouring with the colours {0,1,2,3}. For n >= 2 let C_n be the cycle
on Z_n; C_2 is a single edge. The torus Z_n x Z_m (n, m >= 2) has x joined to x + e_1 and to
x + e_2; double edges for n = 2 or m = 2 count once. Let Z(n,m) be its number of colourings and
P_{n,m} (expectation E_{n,m}) the uniform measure on them. Clearly Z(n,m) = Z(m,n) > 0. X is the set
of colourings of Z^2.

Omega_W is the set of colourings of C_W, and T_W is the matrix on Omega_W with T_W(s,t) = 1 if s_i
!= t_i for all i and 0 otherwise. T_W is real and symmetric, so its eigenvalues are real. Reading
the torus row by row,

    Z(n,W) = tr T_W^n   for n, W >= 2.      (0.1)

(For n = 2 both row conditions are the same, and tr T_W^2 counts the pairs s, t with T_W(s,t) = 1.)
Let L_W be the spectral radius of T_W. As T_W is a nonnegative matrix, L_W is an eigenvalue
(Perron-Frobenius); T_W is not zero (T(s,s+1) = 1), so L_W > 0, and it has a nonnegative unit
eigenvector v = v_W.

Sum over the eigenvalues with multiplicity. For even k, tr T_W^k = sum |lambda|^k. If L_W is a
simple eigenvalue let

    S_W(k) = sum over all eigenvalues lambda other than L_W of (|lambda|/L_W)^k,   real k > 0.

All ratios are at most 1, so S_W(k) decreases in k. We use throughout that for a_i >= 0

    sum a_i^b <= (sum a_i^a)^(b/a)   for b >= a > 0.      (0.2)

**Theorem A.** For every W >= 2, L_W is a simple eigenvalue of T_W and every other eigenvalue lambda
satisfies |lambda| <= 0.96 L_W. If W is even, |lambda| <= 0.94 L_W.

**Theorem B.** Let n, m >= 2 and r >= 1. Let I x J and I' x J' be boxes in Z_n x Z_m, where I, I'
are arcs of Z_n and J, J' arcs of Z_m with at most r points each, and let d be their distance in the
l-infinity metric of the torus. If the real function A depends only on the colours in the first box
and B only on those in the second, then

    |E_{n,m}[AB] - E_{n,m}[A] E_{n,m}[B]| <= C(r) |A|_inf |B|_inf exp(-d/100),   C(r) = 2 exp(max(20, r/50)).

There is no condition on parity or on n/m.

**Theorem C.** There is a probability measure mu on X with the following properties.

(a) If f depends on an r x r box of Z^2, and n, m >= r, then |E_{n,m}[f] - mu(f)| <= C(r) |f|_inf
exp(-min(n,m)/200).

(b) mu is a Gibbs measure for the uniform specification (defined in Section 4), and is invariant
under all symmetries of Z^2 and all permutations of the colours.

(c) If A is measurable for the colours in the half plane {x_1 <= 0}, B for those in {x_1 >= d},
where d >= 0, and both are square integrable, then |Cov_mu(A,B)| <= 0.94^d (Var_mu A Var_mu
B)^(1/2). The same holds for x_2.

**Theorem D.** (a) For every r >= 1, every function V of the colours in an r x r box and every eps >
0 there are c > 0 and l_0 such that for all l >= l_0 and EVERY xi in X, the uniform measure on the
colourings that agree with xi outside the box [1,l]^2 gives probability at most exp(-c l^2) to the
event |A_l V - mu(V)| > eps. Here A_l V = l^(-2) sum V_x, over the x for which the window x +
[0,r-1]^2 lies in [1,l]^2, and V_x is V moved to this window.

(b) mu is the only translation-invariant Gibbs measure, and the only Gibbs measure that is invariant
under some subgroup of finite index in Z^2.

(c) mu is the only translation-invariant probability measure on X of maximal entropy.

## 1. The counts

**Lemma 1 (reduction by symmetry).** Let A be a symmetric matrix on a finite set S of words and G a
group of permutations of S with A(gs,gt) = A(s,t). Then for k >= 1, tr A^(2k) = sum over orbits O of
|O| |A^k e_s|^2, with any s in O.

Proof. tr A^(2k) = sum_s (A^(2k))(s,s) = sum_s |A^k e_s|^2 because A is symmetric. The permutation
matrix of g is orthogonal and commutes with A, so |A^k e_{gs}| = |A^k e_s|. QED

For T_W we use G generated by the 24 colour permutations and the 2W rotations and reflections of
C_W. For the matrix M_h on colourings of the path P_h with h vertices (M_h(s,t) = 1 iff s_i != t_i
for all i) we use the colour permutations and the reversal. All of them preserve "s_i != t_i for all
i". Let N_h be the number of colourings of C_16 x P_h. Reading along C_16 and along P_h,

    N_h = tr M_h^16 = <1, T_16^(h-1) 1>.      (1.1)

`verify.py` computes, in exact integers and without rounding or modular arithmetic, Z(W,8) and
Z(W,16) for W = 2,...,8 and

    Z(8,8)  = 424518796977565508499204
    Z(8,16) = 161485832045949677571622409088047299983902219364
    N_5     = 16093427036586048393372508629924
    N_7     = 9957281160574025947553252961665493116682036.

(Applying A to a vector is done one site at a time: the sum over the old colour c' != c equals the
full sum minus the term c' = c. The entries for all starting words are held in one long integer, in
fields of more than log2(4 * 3^(kW)) bits. An entry after j site steps is at most 3^j and an
intermediate sum at most 4 * 3^j, so no carry passes between fields.) `crosscheck.c` finds the same
integers without using symmetry, and N_5, N_7 from the right side of (1.1).

## 2. Theorem A

Put f(u) = u^2/(2(1-u)^2); f increases on [0,1).

**Lemma 2 (squaring; Lu, eq. (5)).** Let w_i >= 0, sum w_i = 1, sum w_i^2 = 1 - u with u < 1. Then
1 - (sum w_i^4)/(sum w_i^2)^2 <= f(u).

Proof. sum_{i<j} w_i w_j = u/2. So (sum w_i^2)^2 - sum w_i^4 = 2 sum_{i<j} (w_i w_j)^2 <= 2
(u/2)^2 = u^2/2. Divide by (1-u)^2. QED

**Lemma 3 (one purity controls the spectrum).** Let N be even and Z(2N,W)/Z(N,W)^2 >= 1 - u with u <
1/2. Then L_W is a simple eigenvalue, S_W(N) <= u/(1-u), and |lambda|/L_W <= (u/(1-u))^(1/N) for
every other eigenvalue.

Proof. The weights w_i = |lambda_i|^N/Z(N,W) sum to 1 and sum w_i^2 >= 1 - u. The largest weight w
satisfies w >= sum w_i^2 >= 1 - u > 1/2, so it belongs to a single eigenvalue, which must be L_W.
The others sum to 1 - w, so S_W(N) = (1-w)/w <= u/(1-u), and each term of the sum has the same
bound. QED

For even N let

    q_N = 1 - Z(2N,2N)/Z(N,2N)^2,      p_N = 1 - Z(2N,N)/Z(N,N)^2.

By (0.1), 1 - q_N is the sum of the squares of the weights |lambda|^N/Z(N,2N) of T_{2N}, and 1 - p_N
the same for T_N. So both are in [0,1).

**Lemma 4 (doubling).** For even N: p_{2N} <= f(q_N) and, if f(q_N) < 1, q_{2N} <=
f(1 - (1 - f(q_N))(1 - q_N)^2).

Proof. 1 - p_{2N} = Z(4N,2N)/Z(2N,2N)^2 = (sum w^4)/(sum w^2)^2 for the weights
w = |lambda|^N/Z(N,2N) of T_{2N}. Lemma 2 gives the first bound. For the second, take the weights
|lambda|^N/Z(N,4N) of T_{4N} and let 1 - u = Z(2N,4N)/Z(N,4N)^2 be the sum of their squares. Lemma 2
gives q_{2N} = 1 - Z(4N,4N)/Z(2N,4N)^2 <= f(u). Next, by the symmetry of Z,

    1 - u = [Z(4N,2N)/Z(2N,2N)^2] * [Z(2N,2N)/Z(N,4N)]^2.

The first factor is 1 - p_{2N} >= 1 - f(q_N). For the second, Z(N,4N) = Z(4N,N) = tr T_N^(4N) <= (tr
T_N^(2N))^2 = Z(N,2N)^2 by (0.2), so Z(2N,2N)/Z(N,4N) >= Z(2N,2N)/Z(N,2N)^2 = 1 - q_N. Now use that
f increases. QED

**Seed.** T_16^2 is symmetric with largest eigenvalue L_16^2. With x = T_16^2 1 the Rayleigh
quotient and (1.1) give L_16^2 >= <x, T_16^2 x>/<x,x> = N_7/N_5 =: g. Also Z(16,16) = tr T_16^16 >=
L_16^16 >= g^8. So

    q_8 <= 1 - g^8/Z(8,16)^2 < 0.17649,       p_8 = 1 - Z(8,16)/Z(8,8)^2 < 0.10394.

From these numbers Lemma 4 gives, with each step rounded up to 12 decimals (the exact fractions are
in result.json, and `verify.py` checks every inequality), upper bounds for q_N and p_N, which we now
also call q_N and p_N:

| N | 8 | 16 | 32 | 64 | 128 |
|---|---|---|---|---|---|
| q_N | 0.176490 | 0.129652 | 0.056090 | 0.007733 | 0.00012290 |
| p_N | 0.103933 | 0.022966 | 0.011096 | 0.001766 | 0.00003037 |

(The map q -> f(1 - (1 - f(q))(1 - q)^2) has a repelling fixed point near 0.2061. The seed must be
below it, and is.)

**Lemma 5 (even widths).** Let N be even, W even, N <= W <= 2N. Then Z(2N,W)/Z(N,W)^2 >=
(1 - q_N)(1 - p_N)^2.

Proof. By (0.2) with exponents W <= 2N, Z(2N,W) = tr T_{2N}^W >= (tr
T_{2N}^(2N))^(W/2N) = Z(2N,2N)^(W/2N), and with exponents N <= W, Z(N,W) = tr T_N^W <= Z(N,N)^(W/N).
So the quotient is at least R^(W/2N) with R = Z(2N,2N)/Z(N,N)^4 = (1 - q_N)(1 - p_N)^2, by
Z(N,2N) = Z(2N,N). As R <= 1 and W <= 2N, R^(W/2N) >= R. QED

**Lemma 6 (all widths).** Let N be even, q_N, p_N < 1/2, and W >= N, W of any parity. Then

    Z(2N,W)/Z(N,W)^2 >= [(1 - q_N)(1 - p_N)]^(W/N) * (1 - 2q_N)/(1 - q_N) * (1 - p_N)^2.

Proof. Lemma 3 applied to T_{2N} and to T_N gives S_{2N}(N) <= q_N/(1-q_N) < 1 and S_N(N) <=
p_N/(1-p_N). As W >= N, also S_{2N}(W) <= q_N/(1-q_N) and S_N(W) <= p_N/(1-p_N). Eigenvalues may be
negative and W odd, so

    Z(2N,W) = tr T_{2N}^W >= L_{2N}^W (1 - S_{2N}(W)),     Z(N,W) = tr T_N^W <= L_N^W (1 + S_N(W)).

The largest weight of T_{2N} is L_{2N}^N/Z(N,2N) >= 1 - q_N, and Z(N,2N) = Z(2N,N) = (1 - p_N)
Z(N,N)^2 >= (1 - p_N) L_N^(2N) (here q_N, p_N are the exact quantities; the result is monotone in
them). So L_{2N}^N >= (1 - q_N)(1 - p_N) L_N^(2N), and

    (L_{2N}/L_N^2)^W >= [(1 - q_N)(1 - p_N)]^(W/N).      (2.1)

Finally 1 - q_N/(1-q_N) = (1-2q_N)/(1-q_N) and 1 + p_N/(1-p_N) = 1/(1-p_N). QED

For N = 8 we use the numbers directly. Let s = Z(8,16)/g^4 - 1 and t = p_8/(1 - p_8). Then
S_16(8) = Z(8,16)/L_16^8 - 1 <= s and S_8(8) <= t. Further, L_16^16 >= g^8 and L_8^16 <= tr
T_8^16 = Z(8,16), so (L_16/L_8^2)^16 >= g^8/Z(8,16)^2 >= 1 - q_8 (the bound in the table). Let k be
1 or 2 and 8k <= W <= 16k. By (0.2), S_16(W) <= S_16(8)^(W/8) <= s^k and S_8(W) <= t^k (s, t < 1),
and (L_16/L_8^2)^W >= (1 - q_8)^(W/16) >= (1 - q_8)^k. As in Lemma 6,

    Z(16,W)/Z(8,W)^2 >= (1 - q_8)^k (1 - s^k)/(1 + t^k)^2     for 8k <= W <= 16k, any parity.      (2.2)

**Lemma 7 (tail).** Let y = 2.1 q_128 with the table value, so y < 2.6 * 10^-4. For N = 128 * 2^j, j
>= 0,

    q_N <= y^(N/128)/2.1,      p_N <= y^(N/128),      and p_N <= 0.12 y^(N/128) if j >= 1.

Proof. For 0 <= q <= 1/1000, (1-q)^2 >= 1/2, so f(q) <= q^2 and 1 - (1 - f(q))(1-q)^2 <=
f(q) + 2q - q^2 <= 2q. Hence f(1 - (1-f(q))(1-q)^2) <= f(2q) = 2q^2/(1-2q)^2 <= 2.1 q^2, and f(q) <=
0.51 q^2. By Lemma 4, 2.1 q_{2N} <= (2.1 q_N)^2 while q_N <= 1/1000; as 2.1 q_128 = y this holds for
all j by induction. Then p_{2N} <= 0.51 q_N^2 <= (0.51/4.41) y^(2N/128) <= 0.12 y^(2N/128). The
bound p_128 <= y is read off the table. QED

**Proof of Theorem A.** In each case Lemma 3 is applied to a lower bound 1 - u for Z(2N,W)/Z(N,W)^2,
and one needs u < 1/2 and u/(1-u) <= rho^N, with rho = 0.96, or 0.94 for even W. `verify.py` checks
this in exact fractions in cases 1 to 4, and the two inequalities needed in case 5.

1. W = 2,...,8, N = 8: 1 - u = Z(W,16)/Z(W,8)^2 is an exact number.
2. W even in [N,2N], N = 8, 16, 32, 64, 128: Lemma 5. The resulting ratios (rounded up) are .9199,
   .9054, .9253, .9325, .9351.
3. 8 <= W <= 32, any parity: (2.2) with N = 8 and k = 1, 2. Ratios .9537 and .9238.
4. W in [N,2N], N = 32, 64, 128, any parity: Lemma 6 with W/N <= 2, that is
   1 - u = (1-q_N)(1-2q_N)(1-p_N)^4. Ratios .9574, .9472, .9423.
5. W >= 256. Let N = 128 * 2^j <= W <= 2N, j >= 1, and k = 2^j = N/128 >= 2. For even W, Lemma 5
   gives u <= q_N + 2p_N <= (0.477 + 0.24) y^k <= 0.72 y^k, and u/(1-u) <= 0.72 y^k/(1 - 0.72 y^2)
   <= y^k. So it is enough that y <= 0.94^128. For any W, Lemma 6 gives u <= 3q_N + 4p_N <=
   (1.43 + 0.48) y^k = 1.91 y^k and u/(1-u) <= 2y^k (as y < 0.1). So it is enough that 2y^k <=
   0.96^(128k) for all k >= 2, which follows from 2y^2 <= 0.96^256 and y <= 0.96^128. `verify.py`
   checks these inequalities. QED

**Corollary (used below).** For every W >= 2 there is N'(W) in {8, 16, 32, ...} with S_W(N'(W)) <= 1
and N'(W) <= max(8, W): take 8 for W <= 32, and the largest 8 * 2^j <= W for W > 32. Indeed Lemma 3
was applied with this N in cases 1, 3, 4, 5, and u/(1-u) < 1 there.

**Lemma 8 (trace bound).** S_W(k) <= 100 exp(-k/100) for all integers k >= 1 and W >= 2 with W <=
exp(k/100).

Proof. As y <= exp(-7.68) (checked by `verify.py` in the form y^25 (11/4)^192 <= 1, with e < 11/4),
Lemma 7 gives q_N, p_N <= exp(-0.06 N) for N = 128 * 2^j.

(i) k < 128. Then W <= exp(1.28) < 4, so W is 2 or 3 and T_W has at most 24 eigenvalues. S_W(k) <=
23 <= 100 exp(-1.28).

(ii) k >= 128. Let N be the largest 128 * 2^j <= k; so N > k/2. If W >= N, Lemma 6 applies. Write
x = W/N >= 1. Bernoulli's inequality gives [(1-q)(1-p)]^x >= 1 - x(q+p), and (1-2q)/(1-q) >= 1 - 2q,
(1-p)^2 >= 1 - 2p. So u <= x(q_N + p_N) + 2q_N + 2p_N <= 3x(q_N + p_N) <= 6x exp(-0.06 N). As x <= W
<= exp(k/100) <= exp(0.02 N), u <= 6 exp(-0.04 N) <= 6 exp(-5.12) < 0.04, and by Lemma 3 S_W(k) <=
S_W(N) <= u/(1-u) <= 7 exp(-0.04 N) <= 7 exp(-0.02 k).

(iii) k >= 128 and W < N. By the corollary N'(W) <= max(8,W), and N'(W) is a dyadic multiple of 8
below N or equal to 8, so N'(W) <= N/2 <= k/2. By Theorem A, S_W(k) <= 0.96^(k - N'(W)) S_W(N'(W))
<= 0.96^(k/2) <= exp(-0.02 k), since log 0.96 < -0.04. QED

## 3. Theorem B

**Observables as operators.** Fix W and let t = T_W/L_W, v the nonnegative unit eigenvector for L_W,
R = t - |v><v|. By Theorem A, t^s = |v><v| + R^s for s >= 1, the operator norm of R^s is at most
0.96^s, and the trace norm of R^s is S_W(s). Let A be a function of a consecutive rows x_1,...,x_a
in Omega_W, a >= 1. Define the matrix

    A^(s,s') = L_W^-(a-1) * sum over rows x_1 = s, x_2, ..., x_a = s' of A(x) T_W(x_1,x_2) ... T_W(x_{a-1},x_a),

which for a = 1 is the diagonal matrix of A. Entry by entry |A^| <= |A|_inf t^(a-1) (with t^0 the
identity), and a matrix that is dominated entrywise in absolute value by a nonnegative matrix has at
most its operator norm. So

    |A^| <= |A|_inf  in operator norm, for every W and a.      (3.1)

On the torus Z_n x Z_W, whose rows are {i} x Z_W, let A depend on a rows and B on b other rows, let
s_1 be the step from the last row of A to the first row of B and s_2 the step from the last row of B
to the first row of A. Then (a-1) + (b-1) + s_1 + s_2 = n, s_1, s_2 >= 1, and

    E[AB] = tr(A^ t^(s_1) B^ t^(s_2))/tr t^n,      E[A] = tr(A^ t^(n-a+1))/tr t^n   (a <= n).      (3.2)

**Lemma 9 (short arcs).** Let W >= 4000, m >= 2W and let f be a function of at most W consecutive
rows of Z_m x Z_W. Then |E_{m,W}[f] - <v,f^ v>| <= 400 |f|_inf exp(-W/100).

Proof. If f depends on a <= W rows then k = m - a + 1 > W. By Lemma 8, S_W(k) and S_W(m) are at most
S_W(W) <= 100 exp(-W/100) =: e, because W <= exp(W/100) for W >= 4000. The numerator in (3.2) is
<v,f^ v> + z with |z| <= |f|_inf e, the denominator is 1 + z' with |z'| <= e < 1/2, so the
difference from <v,f^ v> is at most (|f|_inf e + |f|_inf e)/(1-e) <= 4 e |f|_inf. QED

**Proof of Theorem B.** We may assume |A|_inf = |B|_inf = 1. The l-infinity distance of the two
boxes is the larger of d_1 = dist(I,I') in Z_n and d_2 = dist(J,J') in Z_m, because the two
coordinates can be chosen independently. By symmetry let d = d_1 >= d_2. So d <= n/2. If d = 0 the
bound is trivial, as |Cov| <= 2. Put n_0 = max(4000, 4r). If n < n_0 then d < n_0/2 and |Cov| <= 2
<= 2 exp(n_0/200) exp(-d/100) = C(r) exp(-d/100). Now let n >= n_0 and d >= 1. Then

    exp(n/400) >= 2n      (3.3)

(true at n = 4000, where e^10 > 22000, and n/400 - log(2n) increases for n >= 400).

*Case 1: m <= exp(n/400).* Take the rows {i} x Z_m and W = m. The row sets of A and B are the arcs I
and I', of a, b <= r points, and s_1, s_2 >= d. As s_1 + s_2 >= n - 2r, one of them, say s_2, is at
least n/4 (r <= n/4; exchange A and B otherwise). By Lemma 8, for every k >= n/4, S_m(k) <= 100
exp(-k/100), as m <= exp(k/100). Write alpha = <v,A^ v>, beta = <v,B^ v>, both at most 1 in absolute
value. Expanding both powers of t,

    tr(A^ t^(s_1) B^ t^(s_2)) = alpha beta + <v,A^ R^(s_1) B^ v> + <v,B^ R^(s_2) A^ v> + tr(A^ R^(s_1) B^ R^(s_2)).

By (3.1) the error e_1 of the first term is at most 2 * 0.96^d + 0.96^d S_m(s_2) <= 3 * 0.96^d <= 3
exp(-0.04 d), as S_m(s_2) <= 100 exp(-10) < 1. Similarly tr(A^ t^(n-a+1)) = alpha + e_2, tr(B^
t^(n-b+1)) = beta + e_3 and tr t^n = 1 + e_0 with |e_0|, |e_2|, |e_3| at most 100 exp(-3n/400) <=
100 exp(-d/100), all below 10^-10, because the exponents n, n-a+1, n-b+1 are at least n - r >= 3n/4
and d <= n/2. So

    |Cov| = |(alpha beta + e_1)(1 + e_0) - (alpha + e_2)(beta + e_3)|/(1 + e_0)^2 <= 4(2|e_1| + |e_0| + |e_2| + 2|e_3|) <= 1700 exp(-d/100).

*Case 2: m > exp(n/400).* Then m >= 2n by (3.3). Now read the torus the other way: rows Z_n x {j},
W = n. As d_2 <= d <= n/2, the arcs J and J' lie together in an arc of Z_m with at most 2r + n/2 <=
n points. So A, B and AB are functions of at most n consecutive rows, and Lemma 9 applies to the
torus with m rows and also to the torus with 2n rows, where the same functions are placed on an arc
of the same shape. The number <v,f^ v> is the same for both. So for f = A, B, AB the two
expectations differ by at most 800 exp(-n/100), and the two covariances by at most 2400 exp(-n/100)
<= 2400 exp(-2d/100). In Z_n x Z_{2n} the distance of I and I' is still d, and 2n <= exp(n/400), so
Case 1 applies there (it used only the first coordinate). Together |Cov| <= 4100 exp(-d/100) <= C(r)
exp(-d/100), as 2 e^20 > 4100. QED

(A gap alone would not do in Case 1: tr |R|^(s_2) has exponentially many terms in m. The purity
bound of Lemma 8 controls their sum.)

## 4. Theorem C

**The specification.** For a finite set K in Z^2 and xi in X let gamma_K(. | xi) be the uniform
measure on the colourings of Z^2 that agree with xi outside K. A probability measure nu on X is a
Gibbs measure if for all finite K and all local functions f, nu(f) = integral of gamma_K(f | xi)
nu(d xi). By the usual argument this says that gamma_K(. | xi) is a version of the conditional law
of nu given the colours outside K. Note that gamma_K(f | xi), for f local, depends only on the
colours of xi at finitely many sites.

**Convergence.** Let f depend on an r x r box, n_0 = max(4000, 4r), W >= n_0 and m >= W - 1. Then

    |E_{m,W}[f] - <v_W, f^ v_W>| <= 400 |f|_inf exp(-3W/400).      (4.1)

This is the proof of Lemma 9 with a <= r rows: k = m - a + 1 >= W - r >= 3W/4, and W <= exp(3W/400).
Consequently, for m, m' >= W - 1, |E_{m,W}[f] - E_{m',W}[f]| <= 800 |f|_inf exp(-3W/400). We apply
this three times. In rows of length W = n: E_{m,n} is close to E_{n,n} (m >= n), and E_{n+1,n} is
close to E_{n,n}. In rows of length n + 1, along the other coordinate: E_{n+1,n} is close to
E_{n+1,n+1} (this uses m = n = W - 1; the function f is read in the other direction, which is
allowed since (4.1) holds for every function of an r x r box). So |E_{n,n}[f] - E_{n+1,n+1}[f]| <=
1600 |f|_inf exp(-3n/400) for n >= n_0. The sum over all n' >= n is at most 1600
exp(-3n/400)/(1 - exp(-3/400)) <= 215000 exp(-3n/400). So E_{n,n}[f] converges; call the limit
mu(f). For m >= n >= n_0

    |E_{m,n}[f] - mu(f)| <= 2.2 * 10^5 |f|_inf exp(-3n/400) <= 10 |f|_inf exp(-n/200) <= C(r) |f|_inf exp(-n/200),

because exp(-n/400) <= exp(-10). The same holds for E_{n,m}, by exchanging the coordinates: the
limit of E_{n,n}[f] does not change when f is transposed, as P_{n,n} is invariant under
transposition. If min(n,m) = n < n_0 the difference is at most 2|f|_inf <= 2 exp(n_0/200)
exp(-n/200)|f|_inf = C(r)|f|_inf exp(-n/200). This is (a). The numbers mu(f) define a probability
measure on the compact space {0,1,2,3}^(Z^2) (Kolmogorov), and mu(X) = 1 because each edge is
violated with probability 0 on tori.

**(b).** Invariance under translations, rotations, reflections and colour permutations holds for
P_{n,n} and passes to the limit. Let K be finite and f local, and let n be so large that K, its
neighbours and the support of f embed in Z_n x Z_n. Under P_{n,n} the conditional law of the colours
in K given all other colours is uniform on the allowed colourings of K, and it depends only on the
colours next to K. So E_{n,n}[f] = E_{n,n}[gamma_K(f | .)], where gamma_K(f | .) is a local function
(set it to 0 where no allowed colouring exists). Let n -> infinity.

**(c).** Let W be even and let m -> infinity in E_{m,W}. By (3.2) and Theorem A the limit is the
measure mu_W on Z x Z_W with mu_W(f) = <v,f^ v> for functions of finitely many rows. Written out,
the rows x_1,...,x_a have probability v(x_1) t(x_1,x_2)...t(x_{a-1},x_a) v(x_a). On the set {v > 0},
which carries all the mass, this is a stationary Markov chain with one-row law v^2 and transition
matrix K(s,s') = t(s,s') v(s')/v(s); its rows sum to 1 since tv = v. Let A depend on finitely many
rows with index <= 0 and B on finitely many rows with index >= d, both of mean 0. Put g(s) = E[A |
row 0 = s], h(s) = E[B | row d = s]. By the Markov property E[AB] = E[g(row 0) h(row d)] = <gv, t^d
hv>. Both gv and hv are orthogonal to v (mean 0), so t^d may be replaced by R^d for d >= 1, and by
Theorem A for even W |E[AB]| <= 0.94^d |gv| |hv| <= 0.94^d (E A^2 E B^2)^(1/2). For d = 0 this is
the Cauchy-Schwarz inequality. Now let A, B be local functions on Z^2 in the two half planes. For W
large their supports embed in Z x Z_W, and letting m -> infinity in (a), mu_W(f) -> mu(f) as W ->
infinity, for f = A, B, AB, A^2, B^2. So the bound holds for mu and local functions. Bounded local
functions on a half plane are dense in L^2 of its sigma-algebra, so it holds in general. For x_2 use
the invariance of mu under transposition. QED

## 5. Theorem D

**5.1 Free energy.** For even M, W >= 2, L_M^W <= tr T_M^W = Z(M,W) = tr T_W^M <= |Omega_W| L_W^M.
Take logarithms, divide by M, and let M -> infinity: log L_W >= W limsup_M (log L_M)/M. So F = lim
(log L_M)/M over even M exists, and L_W >= exp(F W) for every even W. F >= 0 since L_W >= 1 (each
row of the nonnegative integer matrix T_W has a nonzero entry). For even M

    Z(M,M) >= L_M^M >= exp(F M^2).      (5.1)

Let N be one of 8, 16, 32, .... Taking W = N in (2.1), L_{2N}^N >= (1-q_N)(1-p_N) L_N^(2N), that is
log L_N/N - log L_{2N}/(2N) <= -log((1-q_N)(1-p_N))/(2N^2). Sum over N, 2N, 4N, ...: N log L_N - F
N^2 <= sum_{j>=0} 4^(-j) (1/2)(-log((1-q)(1-p)))_{2^j N}. With S_N(N) <= p_N/(1-p_N) this gives

    Z(N,N) = L_N^N (1 + S_N(N)) <= exp(F N^2 + delta_N),     delta_N -> 0 as N = 8 * 2^j -> infinity,      (5.2)

because q_N, p_N -> 0 by Lemma 7.

**5.2 Filling a ring.** *Every cycle of even length can be coloured properly from lists of size at
least 2 at its vertices.* Proof: shrink the lists to size 2. If all are equal, alternate. If not,
there are neighbours u, w with different lists; give u a colour that is not in the list of w, and
colour the other vertices one after the other around the cycle, starting next to u on the side away
from w and ending with w. Each vertex before w has one coloured neighbour, and w has two but the
colour of u is not in its list. QED

Let l >= 5, xi in X, and let sigma be any colouring of the inner box [2,l-1]^2. The ring [1,l]^2
minus [2,l-1]^2 induces a cycle of even length 4(l-1). A corner of the ring has two neighbours
outside [1,l]^2 and none in the inner box; every other vertex of the ring has one neighbour outside
and one in the inner box. So each has at least 2 colours left, and the ring can be coloured to fit
both xi and sigma. Hence the number of colourings that agree with xi outside [1,l]^2 is at least the
number c_{l-2} of colourings of an (l-2) x (l-2) box. (This is a special case of the strong
irreducibility of X; see Alon, Briceno, Chandgotia, Magazinov, Spinka, arXiv:1903.11685, Theorem
4.4(2), opened, whose hypothesis d + 2 <= q <= 2d holds for d = 2, q = 4. It is not needed here.) A
colouring of a box extends to a box with one more row and column: add the new vertices one by one,
each has at most two coloured neighbours. So c_l increases in l. If M is even, the restriction of a
torus colouring to an M x M box is injective, so c_M >= Z(M,M). With M in {l-2, l-3} even and (5.1),

    number of colourings that agree with xi outside [1,l]^2 >= exp(F (l-3)^2) >= exp(F l^2 - 6Fl),   for all xi in X, l >= 5.      (5.3)

**5.3 Reflecting cells.** Fix r and a function V of an r x r window, |V| <= 1, and 0 <= t <= 1. Let
N = 8 * 2^j, N' = N/2 >= r, K >= 2 even and L = KN'. Cut the box B = [0,L]^2 into K^2 closed cells
Q_{ij} = [iN',(i+1)N'] x [jN',(j+1)N'], 0 <= i, j < K. Neighbouring cells share a line of sites. For
a colouring of a cell let phi be the sum of V_x over the windows that lie in the half-open cell
[iN',(i+1)N'-1] x [jN',(j+1)N'-1]. So phi has (N'-r+1)^2 terms, and no window is counted for two
cells. Put

    Phi(sigma) = sum_{i,j} phi(sigma on Q_{ij}),       W_free = sum over all colourings sigma of the box B of exp(t Phi(sigma)).

*Rows.* Let G be the matrix, indexed by colourings of a path with L+1 vertices, whose entry G(s,s')
is the sum over the colourings of rows 0,...,N' (of length L+1) with row 0 equal to s and row N'
equal to s', of exp(t sum_j phi(cell j)). Then W_free = <1, G^K 1> <= 4 * 3^L |G|^K, and |G|^K = |G
G^T|^(K/2) <= tr (G G^T)^(K/2), as G G^T >= 0. The entry G^T(s,s') is the sum over the same strips
read from top to bottom, with s now the first row. So tr (G G^T)^(K/2) is the sum over the
colourings of Z_L x [0,L] (periodic in the row index) of the exponential of t times the sum of phi
over all cells, where in the strips with odd i the cell is reflected in the row direction before phi
is taken.

*Columns.* Read the same sum by columns, which are colourings of C_L. All K column strips carry the
same weights, so the sum is <1, H^K 1>, where H(c,c') is the sum over one column strip from column c
to column c'. As |Omega_L| <= 4 * 3^(L-1), it is at most 4 * 3^L tr (H H^T)^(K/2) <= 4 * 3^L (tr H
H^T)^(K/2); the last step holds because H H^T >= 0 and (0.2). Now tr H H^T is the sum over the
colourings of the torus with L rows and N = 2N' columns, where in the second column strip the cells
are also reflected in the column direction. Read it by rows again (rows are colourings of C_N): the
strips with even i give a matrix G', those with odd i give its transpose, so tr H H^T = tr (G'
G'^T)^(K/2) <= (tr G' G'^T)^(K/2), and tr G' G'^T = Z^ := sum over the colourings of the torus Z_N x
Z_N of exp(tY), where Y is the sum of phi over its four cells, each reflected as described. With
(K/2)^2 = L^2/N^2,

    W_free <= 16 * 9^L * (Z^)^(L^2/N^2).      (5.4)

*The torus.* |Y| <= 4N'^2 = N^2. Reflections in lines of sites and translations preserve P_{N,N}, so
each of the four terms of Y has expectation (N'-r+1)^2 mu_N(V), where mu_N(V) = E_{N,N}[V]. So |E
Y - N^2 mu_N(V)| <= 4(N'^2 - (N'-r+1)^2) <= 8N'r = 4Nr. Hoeffding's lemma, E exp(tY) <= exp(t E
Y + t^2 (2N^2)^2/8), and (5.2) give

    log Z^ <= F N^2 + delta_N + t N^2 mu_N(V) + 4tNr + t^2 N^4/2.      (5.5)

**5.4 Proof of (a).** We may assume |V| <= 1 and eps <= 1. Let l >= N + 1 and let L = KN' with K
even be the largest such number with L + 1 <= l. Then l - L <= 2N' = N, so l^2 - L^2 <= 2Nl. Place B
inside [1,l]^2. Let S = l^2 A_l V be the sum of V_x over all windows in [1,l]^2. The number of these
windows that are not counted in Phi is at most l^2 - K^2(N'-r+1)^2 <= 2Nl + 2K^2 N' r = 2Nl + 4L^2
r/N, and at most 2Nl sites of [1,l]^2 are outside B. So for the free box

    sum over all colourings of [1,l]^2 of exp(tS) <= 4^(2Nl) exp(2Nl + 4 l^2 t r/N) W_free.

By (5.4), (5.5) and F >= 0, and since replacing L^2 by l^2 in the remaining terms costs at most a
constant (depending on N, r) times l, there is C = C(N,r) with

    sum over all colourings of [1,l]^2 of exp(tS) <= exp( l^2 [F + delta_N/N^2 + t mu_N(V) + 8tr/N + t^2 N^2/2] + C l ),   0 <= t <= 1.     (5.6)

Let now xi in X. The colourings that agree with xi outside the box are among those on the left side.
By (5.3) and Markov's inequality, for the uniform measure P_xi on them,

    P_xi( A_l V >= mu(V) + eps ) <= exp( l^2 [delta_N/N^2 + t(mu_N(V) - mu(V) + 8r/N) + t^2 N^2/2 - t eps] + (C + 6F) l ).

By Theorem C(a) mu_N(V) -> mu(V). Choose N = 8 * 2^j with N' >= r so large that
mu_N(V) - mu(V) + 8r/N <= eps/2 and delta_N <= eps^2/16, and t = eps/(2N^2). The bracket is at most
(eps^2/16 + eps^2/8 - eps^2/4)/N^2 = -eps^2/(16N^2). As C + 6F does not depend on xi or l, the
probability is at most exp(-c l^2) for l >= l_0, with c = eps^2/(32N^2) and l_0 independent of xi.
Apply this to V and to -V; the sum of the two bounds is at most exp(-c' l^2) for any c' < c and l
large. QED

**5.5 Proof of (b).** mu is a translation-invariant Gibbs measure by Theorem C(b). Let nu be another
one, V as above. By the Gibbs property nu(|A_l V - mu(V)| > eps) is the nu-average of P_xi(|A_l
V - mu(V)| > eps), so it tends to 0. As A_l V is bounded, nu(A_l V) -> mu(V). By translation
invariance nu(A_l V) = ((l-r+1)/l)^2 nu(V) -> nu(V). So nu(V) = mu(V) for every local V, and
nu = mu.

Let nu be a Gibbs measure that is invariant under a subgroup G of finite index k. The average of the
k translates of nu over Z^2/G is a translation-invariant Gibbs measure (the conditions that define
Gibbs measures are linear in nu and the specification is translation invariant), so it is mu. Hence
nu <= k mu, and nu has a density h <= k with respect to mu, which is G-invariant mu-almost surely
because nu and mu are. By Theorem C(c), mu(A * B moved by x) -> mu(A) mu(B) as |x| -> infinity for
local A, B (separate the supports by a line in one of the two directions), hence for all
square-integrable A, B. G is infinite, so every G-invariant set E has mu(E) = mu(E)^2 and h is
constant. So nu = mu. QED

**5.6 Proof of (c).** For a translation-invariant nu on X let H_nu(l) be the Shannon entropy of the
colours in [1,l]^2; the entropy of nu is h(nu) = lim H_nu(l)/l^2. Let c_l be the number of
colourings of [1,l]^2. By (5.6) with t = 0, limsup (log c_l)/l^2 <= F + delta_N/N^2 for every N, so
limsup (log c_l)/l^2 <= F, and h(nu) <= F for all nu as H_nu(l) <= log c_l. For mu, H_mu(l) is at
least the conditional entropy given the colours outside the box. By the Gibbs property and (5.3)
this is at least F l^2 - 6Fl. So h(mu) = F, and F is the maximal entropy.

Let nu be translation invariant with nu != mu. There are a local V with |V| <= 1 and eps in (0,1]
with nu(V) > mu(V) + 2 eps (take -V if needed). Let E_l be the set of colourings of [1,l]^2 with A_l
V >= mu(V) + eps. The computation in 5.4, with counting instead of (5.3), gives |E_l| <=
exp((F - 2c) l^2) for some c > 0 and all large l. Let pi = nu(E_l). As A_l V <= 1, nu(A_l V) <=
mu(V) + eps + 2 pi, and nu(A_l V) -> nu(V) > mu(V) + 2 eps, so pi >= eps/4 for large l. Therefore

    H_nu(l) <= log 2 + pi log|E_l| + (1 - pi) log c_l <= F l^2 - 2c pi l^2 + o(l^2),

and h(nu) <= F - c eps/2 < F. So mu is the only measure of maximal entropy. (That measures of
maximal entropy of such systems are Gibbs measures is a theorem going back to Lanford and Ruelle,
see Burton and Steif, Ergodic Theory Dynam. Systems 14 (1994) 213-235. With it (c) would follow from
(b). It is not used, and the paper was not opened.) QED

## 6. What the proof uses from outside

Perron-Frobenius for nonnegative matrices (the spectral radius is an eigenvalue with a nonnegative
eigenvector); the Rayleigh principle; Hoeffding's lemma for bounded variables; the Kolmogorov
extension theorem; martingale (or Stone-Weierstrass) density of local functions in L^2; the numbers
checked by `verify.py`. No unrefereed result is used: Lemmas 2 to 5 restate the doubling argument of
the papers named at the top with full proofs.

Remarks. (1) The recursion here has one number q_N instead of the two purities of Grover and Lu,
because Z(n,m) = Z(m,n) and both transfer matrices are the same function of the width. In Lu's
two-number recursion the seed (p,q) = (0.1040, 0.1765) at N = 8 does not converge (a floating-point
run by the scout, not checked here), so the symmetric form matters. (2) For arbitrary Gibbs measures
nu, 5.4 still shows that box averages of local functions tend to mu(V) in nu-probability. It does
not control the local limits themselves. (3) The proof gives decay lengths of 100 (Theorem B) and
1/|log 0.94| < 17 (Theorem C(c)); floating-point spectra for W <= 12 suggest a true value near 2.
(4) The notion of strong spatial mixing for all regions is false for q = 4 (the system is not
topologically strong spatial mixing, Theorem 4.4(2) of arXiv:1903.11685), so no such statement
should be expected.
