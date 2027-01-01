# The damage number of Kneser graphs

Status: written on 2026-12-26 by one agent and read line by line by one other agent of the same model. `check_lemmas.py` tests the numbered statements on small
cases from the definitions, `certificate.py` checks the signs in section 6 for all k and n, `verify.py` recomputes small values from the game.

## 1. The game and the results

k >= 2 and n >= 2k+1 are integers, and C(a, b) is a binomial coefficient, 0 unless 0 <= b <= a. KG(n, k) has the k-subsets of an n-set as vertices; two are adjacent if they are disjoint.
One cop and one robber play, both see everything. The cop chooses a vertex, then the robber does. In each round first the cop and then the robber moves to a neighbour or stays. The cop
catches the robber when both are on the same vertex. A vertex is *damaged* if the robber is on it at the end of a round (or after the choice of the start) and is not caught in the next cop move.
dmg(KG(n, k)) is the number of damaged vertices if the cop plays to make it small and the robber to make it large.

Always m = n - k, d = n - 2k = m - k, c = C(n-2, k-1).

**Theorem A.** dmg(KG(n, k)) = 2 C(n-2, k-1) for all k >= 2 and n >= 2k+2.

**Theorem B.** C(2k+1, k)/2 <= dmg(KG(2k+1, k)) <= 2 C(2k-1, k-1) for all k >= 2.

In Theorem B the quotient of the two bounds is (2k+1)/(2k+2). For k = 2, the Petersen graph, the lower bound is attained (5 against 6), so Theorem A does not extend to n = 2k+1 as it stands.
For k >= 3 we do not know a case in which the upper bound fails; see section 8.

## 2. Upper bound, n >= 2k+1

**Lemma 1.** The cop can play so that at most 2c vertices are damaged.

*Proof.* The cop starts at any C. If the robber starts on C or next to it, it is caught at once and nothing is damaged. Otherwise C ∩ R is not empty, C != R, and the cop stays.
We describe the cop's answer in a state (R, C) with C ∩ R nonempty, C != R, and the robber to move. Put X = R \ C and Y = C \ R; then 1 <= |X| = |Y| <= k-1.

If the robber stays, the cop stays. Let the robber move to R', so R' ∩ R is empty. If R' ∩ C is empty, the cop catches the robber on R', and R' is not damaged. Otherwise Y' = R' ∩ C is a nonempty subset of Y.
Choose X' in X with |X'| = |Y'|, and let the cop move to C' = (R' \ Y') ∪ X'. This is a k-set, because X' lies in R and R' misses R. It is disjoint from C, because X' misses C. So it is a legal move.
The new differences are R' \ C' = Y' and C' \ R' = X', and C' ∩ R' = R' \ Y' is not empty, since |Y'| <= k-1. So the play goes on in a state of the same kind, and the new pair of differences (Y', X') satisfies
Y' ⊂ Y and X' ⊂ X, both nonempty.

So at every time the two differences are a pair of disjoint sets, one inside each of the two differences at any earlier time. The sizes do not increase, hence the pair of sets is constant from some time on (up to its order). Take p in one of the final sets and
q in the other. At every time one of p, q is in R \ C and the other in C \ R. So each damaged vertex contains exactly one of p, q, and there are 2 C(n-2, k-1) such vertices. ∎

For k = 2 this bound is older: |V| - Δ - 1 = C(n, 2) - C(n-2, 2) - 1 = 2(n-2), which is Theorem 2.9 of D. Cox and A. Sanaei, "The damage number of a graph", Australas. J. Combin. 75(1) (2019), 1-16. So Theorem A for k = 2 says that KG(n, 2) attains their bound for every n >= 6.

## 3. Reduction of the lower bound to closed families

For a k-set R and y not in R, the *star* of (R, y) is the set of all k-sets F with y in F and F ∩ R empty.

**Lemma 2.** Let n >= 2k+1. There is a nonempty set 𝒟 of vertices with |𝒟| <= dmg(KG(n, k)), such that each R in 𝒟 is of one of two types:

- *near:* there is y = y(R) not in R such that the star of (R, y) is contained in 𝒟;
- *far*, only if n >= 3k: there is a k-set C = C(R) disjoint from R such that 𝒟 contains every F != C with F ∩ R empty and F ∩ C not empty.

*Proof.* Fix an optimal strategy of the cop, and among all plays against it a finite one that damages as many vertices as any play does. (The robber can start at distance 2, so something is damaged.)
Cut the play off right after the cop move that makes its last damaged vertex damaged, and let W be the set of damaged vertices at that moment; |W| <= dmg, and no continuation against the same strategy damages a vertex outside W.
At that moment the robber is on a vertex R in W and the cop on C != R. Suppose the robber moves to R', adjacent to R, with R' != C and
R' not adjacent to C. Then the cop cannot catch it in the next move, so R' is damaged, and hence R' is in W. After the cop's move the state is of the same kind. Let 𝒟 be the set of all vertices
on which the robber can be, from this moment on, by moves of this kind (R included). Then 𝒟 is nonempty and contained in W, and for each R in 𝒟 there is a cop position C != R such that
𝒟 contains all F with F ∩ R empty, F != C, F ∩ C nonempty.

If C ∩ R is not empty, take y in C \ R. A set F in the star of (R, y) meets C in y and is not C, since it misses R. So R is near. If C ∩ R is empty and n < 3k, take y outside R ∪ C, which is possible because n > 2k. A set F in the star of (R, y)
is not C, and it meets C, because F and C are k-subsets of the complement of R, which has n-k < 2k points. So R is near again. If C ∩ R is empty and n >= 3k, R is far. ∎

## 4. A quadratic form

From here on n >= 2k+2, so d >= 2 and m >= k+2 >= 4. Let 𝒫 be the set of pairs (R, y), R a k-set and y not in R; |𝒫| = m C(n, k). We use the following symmetric matrices indexed by 𝒫. Rows are (R, y), columns are (F, z).

- J: all entries 1. I: the identity.
- E: the entry is [R ∩ F = ∅] ([y in F] + [z in R]).
- N: the entry is 1 if R ∩ F = ∅, y not in F, z not in R, y != z, and 0 otherwise.
- B: the entry is 1 if R = F and y != z, and 0 otherwise.
- P_j (0 <= j <= k-1), not symmetric: the entry is 1 if y in F, z not in R ∪ F, |R ∩ F| = j, and 0 otherwise.

Put s = C(m-1, k-1), the size of a star, and b = C(m-2, k-1). With numbers D > 0 and X < 1 and a function M(j) >= 0 on 0..k-1, all to be chosen,

    S = J - 2c I - μ (E - 2s I) - p N - T + q B,                                                                    (4.1)
    μ = c (2-X)/b,   p = c d/((m-1) b),   q = 2c (k-1)(2-X)/d,   T = (c/D) Σ_j M(j) (P_j + P_j^t).

**Lemma 3.** If S is positive semidefinite, and 𝒟 is a family as in Lemma 2 without far members, then |𝒟| >= 2c.

*Proof.* Let u be the indicator function of the pairs (R, y(R)), R in 𝒟. Then u'Ju = |𝒟|² and u'Iu = |𝒟|. For each R in 𝒟 the whole star of (R, y(R)) is in 𝒟, so

    u'Eu = 2 #{(R, F) in 𝒟 x 𝒟 : R ∩ F = ∅, y(R) in F} = 2s |𝒟|.                                                   (4.6)

The matrices N and T have entries >= 0 and coefficients -p < 0 and -1, and u'Bu = 0, since each R has one label. So 0 <= u'Su <= |𝒟|² - 2c |𝒟|. ∎

**The kernel.** For 0 <= e <= k let π_e >= 0 with Σ π_e = 1, and put

    M(j) = Σ_e π_e C(j, k-e) / (C(k, e) C(m+e, e)),   0 <= j <= k-1.                                                 (4.2)

(The term e = 0 is zero.) With (x)_i = x(x-1)...(x-i+1), let θ_i = Σ_e π_e (k-e)_i (m)_i / ((k)_i (m+e)_i) for 0 <= i <= k. To define the weights, let t >= 1 and A > 0 be numbers with t an integer and A + t = d + 1, and

    w_e(t) = C(t, e) (m+e)! / ((k-e)! e! · A(A+1)...(A+e-1)),   0 <= e <= min(t, k).                                   (4.3)

Let π(t) be w(t) divided by its sum. For even d take π = π(d/2). For odd d take π = ((d+1) π((d-1)/2) + (d-1) π((d+1)/2)) / (2d). In all cases A = d+1-t > 0, so π_e >= 0.

**Lemma 4.** θ_i = λ_i (k)_i / (m)_i for 0 <= i <= k, where λ_i = 1 for even d and, for odd d,

    λ_i = ((d+1)(n+1)² + (d-1)(n+1-2i)²) / (2d (n+1)(n+1-2i)).                                                       (4.4)

*Proof.* For the weights w(t),

    Σ_e w_e(t) (k-e)_i (m)_i / ((k)_i (m+e)_i) = ((m)_i/(k)_i) Σ_e C(t, e) (m+e-i)! / ((k-e-i)! e! A(A+1)...(A+e-1))
                                              = (m!/k!) · 3F2(-t, -(k-i), m-i+1; 1, A; 1).

Since 1 + A = 1 + (-t) + (-(k-i)) + (m-i+1), the Pfaff-Saalschütz sum applies and gives

    (k-i+1)(k-i+2)...(k-i+t) · (m-i)(m-i-1)...(m-i-t+1) / (t! · d(d-1)...(d-t+1)).

So for π(t) the number θ_i is g(i)/g(0) with g(i) = (k-i+1)...(k-i+t) · (m-i-t+1)...(m-i). If d = 2t, this is the product of all integers from k-i+1 to m-i, that is (m-i)!/(k-i)!, and θ_i = (k)_i/(m)_i. Let d be odd. Then
the integers from k-i+1 to m-i have the middle term ζ_i = (n+1-2i)/2. For t = (d-1)/2 the product g(i) misses ζ_i, and for t = (d+1)/2 it contains ζ_i twice. So θ_i (m)_i/(k)_i is ζ_0/ζ_i in the first case and ζ_i/ζ_0 in the second, and the mixture is
((d+1) ζ_0² + (d-1) ζ_i²)/(2d ζ_0 ζ_i), which is (4.4). ∎

Finally D and X are given by, with U = k² - km + m² - k - m, and with the convention that the term with θ_3 is 0 for k = 2,

    D   = km(m-1)/(n(n-1)(n-2)) + (m-1)U θ_1/(n(n-2)(n-3)) - (m-1)U θ_2/((n-1)(n-2)(n-4)) - (k-2)(m-1)(m-2) θ_3/((n-2)(n-3)(n-4)),
    X D = km/(n(n-1)) - kd θ_1/(n(n-2)) - k(k-1) θ_2/((n-1)(n-2)).                                                    (4.5)

(They are Σ_j M(j) C(k-2, j-1) C(m-1, k-j) and Σ_j M(j) C(k, j) C(m-2, k-j-1). The proof does not use this, nor that the choices were made such that S annihilates the indicator
functions of the extremal families of Lemma 1.) For even d this gives X = (n-4)(k² + m² - 2m) / (2(m-1)(k² - k + m² - 3m)).

**Theorem 5.** With these choices S is positive semidefinite for all k >= 2, n >= 2k+2.

Sections 5 and 6 prove this. Together with Lemmas 2 and 3 it gives the lower bound of Theorem A for n < 3k. Section 7 deals with the far members.

## 5. The components of S

The symmetric group S_n acts on 𝒫, and S commutes with it. By Young's rule for the composition (m-1, k, 1), the space of functions on 𝒫 is the direct sum of

- one copy of the trivial module,
- two copies of the irreducible module (n-i, i) for each 1 <= i <= k; call their sum A_i,
- one copy A_(k+1) of (n-k-1, k+1),
- one copy B_i of (n-i-1, i, 1) for each 1 <= i <= k.

Distinct types are orthogonal for S, so it is enough to know S on each of them, and there on one nonzero vector of each copy.

**Test functions.** Let u = (x_1 - x_2)(x_3 - x_4)...(x_(2i-1) - x_(2i)), a polynomial in the variables x_1, ..., x_n. For a set F, u(F) is the value at the indicator vector of F. We write u_z for the partial derivative by x_z. Then
u is multilinear and homogeneous of degree i, Σ_z u_z = 0, and Σ_(z in F) u_z(F) = i u(F). For Q a set of q points in a ground set of N points that contains all points of the i pairs,

    Σ_(F ⊃ Q, |F| = K) u(F) = C(N-q-i, K-q) u(Q),                                                                   (5.1)
    Σ_(F ∩ Q = ∅, |F| = K) u(F) = (-1)^i C(N-q-i, K-i) u(Q).                                                        (5.2)

Indeed, if Q contains both points of a pair, or none of them, then u(Q) = 0, and the left sides are 0, because all terms are 0 or because exchanging the two points changes the sign of each term. If Q contains exactly one point of each pair,
then in (5.1) the terms that are not 0 are those with F disjoint from the other i points, and they are equal to u(Q). In (5.2) they are those with F containing the other i points, and they are equal to (-1)^i u(Q). The same formulas hold for u_z
with i-1 in place of i, on the ground set without z, since u_z is 0 or ± a product of i-1 differences.

Put φ_1(R, y) = u(R) and φ_2(R, y) = u_y(R), and ψ = φ_2 + (i/m) φ_1. The maps from u to φ_1, φ_2 extend to S_n-maps on the module (n-i, i) spanned by the images of u.
We have Σ_R u(R)² = 2^i C(n-2i, k-i) =: ν, and |φ_1|² = mν. Since Σ_(y not in R) u_y(R) = -i u(R), ⟨φ_1, φ_2⟩ = -iν. Counting the R with exactly one point of each of the other pairs, |φ_2|² = 2i · 2^(i-1) C(n-2i+1, k-i+1) = i ν (n-2i+1)/(k-i+1) for i <= k. So for 1 <= i <= k

    ⟨φ_1, ψ⟩ = 0,   |ψ|²/|φ_1|² = ρ² := i(m-i)(n-i+1) / (m²(k-i+1)) > 0,                                              (5.3)

and φ_1, ψ generate two copies whose sum is A_i; they are orthogonal by Schur's lemma, since ⟨φ_1, ψ⟩ = 0. For i = k+1, φ_1 = 0 and φ_2 != 0.

**E, N and B.** Write σ = (-1)^i and h = C(m-1-i, k-i). By (5.2) the sum of u(F) over F disjoint from R is σ C(m-i, k-i) u(R). Over F disjoint from R ∪ {y} it is σ h (u(R) + u_y(R)). For z in R, the sum of u_z(F) over F disjoint from R is, on the ground set
without z, -σ C(m-i+1, k-i+1) u_z(R). Using Σ_(z not in F) u_z(F) = -i u(F) we get

    E φ_1 = σ (m C(m-1-i, k-i-1) + k C(m-i, k-i)) φ_1 - σ m h φ_2,
    E φ_2 = -i σ (C(m-1-i, k-i-1) + C(m-i+1, k-i+1)) φ_1 + i σ h φ_2,                                               (5.4)
    N φ_1 = σ (d-1) h (φ_1 + φ_2),   N φ_2 = σ i C(m-1-i, k-i+1) (φ_1 + φ_2),
    B φ_1 = (m-1) φ_1,   B φ_2 = -i φ_1 - φ_2.                                                                     (5.5)

For N φ_1: the number of z outside R ∪ F ∪ {y} is m-1-k = d-1. For N φ_2: the sum over these z of u_z(F) is -i u(F) - Σ_(z in R ∪ {y}) u_z(F). For fixed z in R' = R ∪ {y}, the sum of u_z(F) over F disjoint from R' is -σ C(m-i, k-i+1) u_z(R'), again without the point z, and
Σ_(z in R') u_z(R') = i u(R'). So N φ_2 = σ i (C(m-i, k-i+1) - h) u(R').

For i <= k, C(m-1-i, k-i-1) = h(k-i)/d, C(m-i, k-i) = h(m-i)/d, C(m-1-i, k-i+1) = h(d-1)/(k-i+1). So in the orthogonal basis φ_1, ψ, with coefficients of the images,

    E φ_1 = σ h (2k(m-i)/d) φ_1 - σ m h ψ,    E ψ has ψ-coefficient 0,
    N φ_1 = σ(d-1) h ((m-i)/m φ_1 + ψ),      N ψ has ψ-coefficient σ(d-1) h i(n-i+1)/(m(k-i+1)),   B φ_1 = (m-1) φ_1,   B ψ = -ψ.

**T.** Let K_r = Σ_j C(j, r) P_j, so that T = (c/D) Σ_e π_e (K_r + K_r^t)/(C(k, r) C(n-r, k-r)) with r = k-e. Explicitly
(K_r g)(R, y) = Σ_(F ∋ y) C(|R ∩ F|, r) Σ_(z not in R ∪ F) g(F, z), and C(|R ∩ F|, r) is the number of r-subsets W of R ∩ F. With L_r(R, y) = Σ_(F ∋ y) C(|R ∩ F|, r) u(F), (5.1) for Q = W ∪ {y} and u(W ∪ {y}) = u(W) + u_y(W) give

    L_r = C(n-r-1-i, k-r-1) (C(k-i, r-i) φ_1 + C(k-i+1, r-i+1) φ_2),   K_r φ_1 = (d+r) L_r + (r+1) L_(r+1),
    K_r φ_2 = -C(n-r-1-i, k-r-1) (i C(k-i+1, r-i+1) φ_1 + (i C(k-i+1, r-i+1) + (i-1) C(k-i+1, r-i+2)) φ_2).          (5.6)

For K_r φ_1, note that n - |R ∪ F| = d + |R ∩ F| and j C(j, r) = r C(j, r) + (r+1) C(j, r+1). For K_r φ_2, the inner sum is -i u(F) - Σ_(z in R \ F) u_z(F). For z in R \ W the sum of u_z(F) over F ⊃ W ∪ {y} without z is C(n-r-1-i, k-r-1) u_z(W ∪ {y}), by (5.1) without the point z.
Then sum over W, for fixed z in R: Σ_(W ⊂ R \ z) u_z(W) = C(k-i, r-i+1) u_z(R) and Σ_(W ⊂ R \ z) u_zy(W) = C(k-i+1, r-i+2) u_zy(R), and sum over z in R.

Let 1 <= i <= k, G = n-i-r, Q(r) = (r-i+1)(r-i+2) G (G-1), and Θ_i(r) = (r)_i (m)_i / ((k)_i (n-r)_i). Expressing all binomials by C(k-i, r-i) and C(n-r-i, k-r), (5.6) reads

    K_r φ_a / (C(k, r) C(n-r, k-r)) = Θ_i(r) (k-r)/Q(r) · (a_1a φ_1 + a_2a φ_2),
    a_11 = (d+r)(r-i+1)(r-i+2)(G-1) + (r+1)(r-i+2)(k-r)(k-r-1),   a_12 = -i(k-i+1)(r-i+2)(G-1),
    a_21 = (k-i+1)((d+r)(r-i+2)(G-1) + (r+1)(k-r)(k-r-1)),        a_22 = -(k-i+1)(G-1)(i(r-i+2) + (i-1)(k-r)).      (5.7)

Here Θ_i(r)/((r-i+1)(r-i+2)) stands for (r)_(i-2) (m)_i/((k)_i (n-r)_i), also when r = i-1 or i-2, with (r)_(-1) = 1/(r+1), and Θ_i(r)/(r-i+1) for this times r-i+2; the same is meant in (5.8) and (5.12). For 0 <= r <= k, G - 1 >= d - 1 >= 1.
Going over to φ_1, ψ and adding the transpose, the matrix of K_r + K_r^t, divided by C(k, r) C(n-r, k-r), has the entries Θ_i(r) N_*(r)/Q(r), where N_11, N_12/ρ, N_22 are
polynomials in r of degree at most 4. (By the entry 12/ρ we mean the coefficient of ψ in the image of φ_1. For the transpose of a matrix it is the coefficient of φ_1 in the image of ψ divided by ρ².)

The averages over r = k-e with the weights π_e are found from Lemma 4. For 0 <= i <= k the average of Θ_i is θ_i, and Θ_(k+1) = Θ_(k+2) = 0 is a convention. We have

    Θ_i (r-i)/G = ((k-i)/(m-i)) Θ_(i+1),    Θ_i (r-i)(r-i-1)/(G(G-1)) = ((k-i)(k-i-1)/((m-i)(m-i-1))) Θ_(i+2),
    Θ_i (G+1)/(r-i+1) = ((m-i+1)/(k-i+1)) Θ_(i-1),    Θ_i (G+1)(G+2)/((r-i+1)(r-i+2)) = ((m-i+1)(m-i+2)/((k-i+1)(k-i+2))) Θ_(i-2).   (5.8)

Each quotient N_*(r)/Q(r) is a combination of 1 and the four rational functions of r in (5.8):

    N_*/Q = c_0 + c_1 (r-i)/G + c_2 (r-i)(r-i-1)/(G(G-1)) + c_-1 (G+1)/(r-i+1) + c_-2 (G+1)(G+2)/((r-i+1)(r-i+2)).     (5.9)

With g = n-2i: c_2 = N_*(n-i-1)/(g(g+1)(g-1)(g-2)), c_1 = -N_*(n-i)/(g(g+1)(g+2)) + (g-1) c_2, c_-2 = N_*(i-2)/((g+1)(g+2)(g+3)(g+4)), c_-1 = N_*(i-1)/(g(g+1)(g+2)) - (g+3) c_-2, and c_0 follows from r = i. For i = 1, c_-2 = 0.
(5.9) is an identity of rational functions, checked by `certificate.py`. For i < k all denominators are positive. For i = k we put c_1 = c_2 = 0. Then (5.9), multiplied by Θ_k, still holds for the values r = 0, ..., k that are needed: both sides are 0 for r < k-2,
and for r = k-2, k-1, k they agree by the choice of c_-2, c_-1, c_0. So for all i the entries of T/c are 1/D times

    Σ_e π_e Θ_i N_*/Q = ((k)_i/(m)_i) (c_0 λ_i + c_1 ((k-i)/(m-i))² λ_(i+1) + c_2 (((k-i)(k-i-1))/((m-i)(m-i-1)))² λ_(i+2)
                        + c_-1 ((m-i+1)/(k-i+1))² λ_(i-1) + c_-2 (((m-i+1)(m-i+2))/((k-i+1)(k-i+2)))² λ_(i-2)).      (5.10)

(A factor (k-i)/(m-i) comes from (5.8) and another one from (k)_(i+1)/(m)_(i+1), and so on. A term with the factor k-i or k-i-1 equal to 0 is left out.)

**A_(k+1).** For i = k+1, φ_1 = 0. From (5.4), (5.5) and (5.6), E φ_2 = 0, N φ_2 = (-1)^(k+1) (k+1) φ_2, B φ_2 = -φ_2, and K_r φ_2 = 0 except K_(k-1) φ_2 = -k φ_2. The weight of K_(k-1) is π_1/(k(m+1)). So

    T φ_2 = -(2c/D) (π_1/(m+1)) φ_2.                                                                               (5.11)

**B_i.** Take the points a, b, c' and i-1 disjoint pairs outside them, let P be the product of the differences of the pairs, and w_c' = (x_a - x_b)P, w_a = (x_b - x_c')P, w_b = (x_c' - x_a)P, w_y = 0 for the other y. Let χ(R, y) = w_y(R).
This is the product of the determinant with the rows (1, x_j, [y = j]), j = a, b, c', and of i-1 determinants with the rows (1, x_j), so it generates a copy of (n-i-1, i, 1). As polynomials Σ_y w_y = 0 and Σ_y x_y w_y = 0. So for every set F, Σ_(z in F) w_z(F) = 0 and Σ_(z not in F) w_z(F) = 0. Each w_z is a product of i differences without the variable x_z.
Therefore

- E χ = 0: the first sum over z vanishes, and the second is, by (5.2) without the point z, a multiple of Σ_(z in R) w_z(R) = 0;
- N χ = 0: the sum over z outside R' ∪ F, R' = R ∪ {y}, is -Σ_(z in R') w_z(F), and by (5.2) the sum over F gives a multiple of Σ_(z in R') w_z(R') = 0;
- B χ = -χ;
- K_r χ = C(n-r-2-i, k-r-1) C(k-i, r-i+1) χ. The inner sum is -Σ_(z in R \ F) w_z(F), which gives -C(n-r-2-i, k-r-1) Σ_(z in R) Σ_(W ⊂ R \ z) w_z(W ∪ {y}). Here w_z(W ∪ {y}) = w_z(W) + (∂_y w_z)(W), and the
  sums over W are C(k-1-i, r-i) w_z(R) and C(k-i, r-i+1) (∂_y w_z)(R). Now Σ_(z in R) w_z(R) = 0, and the derivative of Σ_z x_z w_z = 0 by x_y gives Σ_(z in R) (∂_y w_z)(R) = -w_y(R).

So (K_r + K_r^t)/(C(k, r) C(n-r, k-r)) has on B_i the value

    Θ_i(r) · 2(k-r)²(m-i) / ((r-i+1) G (G-1)),                                                                     (5.12)

and its average is computed as in (5.9), (5.10), with c_-2 = 0.

**Constants.** Every row of E has the sum 2ms, every row of N the sum (d-1) C(m-1, k), every row of B the sum m-1. The row sums of K_r and of K_r^t are both Σ_(F ∋ y) C(|R ∩ F|, r) (d + |R ∩ F|), which divided by C(k, r) C(n-r, k-r) is
(k-r)((d+r)(n-r-1) + (k-r)(k-r-1))/((n-r)(n-r-1)). This is again a combination of 1, r/(n-r) and r(r-1)/((n-r)(n-r-1)). `certificate.py` checks as an identity in k, m that

    S 1 = 0.                                                                                                       (5.13)

## 6. S is positive semidefinite

We divide S by c. For i >= 1 put β_i = C(m-1-i, k-i)/C(m-2, k-1) = (k-1)_(i-1)/(m-2)_(i-1); then (k)_i/(m)_i = β_i k(m-i)/(m(m-1)). With μ s/c = (2-X)(m-1)/d the coefficient of I in S/c, minus that of B, is
-2 + 2(2-X)(m-1)/d - 2(k-1)(2-X)/d = 2 - 2X. So on A_i, 1 <= i <= k, with σ = (-1)^i, T_* the numbers (5.10) divided by D, and the orthonormal basis φ_1/|φ_1|, ψ/|ψ|,

    S_11   = 2 - 2X + qm/c - σ β_i (m-i) (2k(2-X)/d + d(d-1)/(m(m-1))) - T_11,
    S_12/ρ = σ β_i (m(2-X) - d(d-1)/(m-1)) - T_12/ρ,                                                               (6.1)
    S_22   = 2 - 2X - σ β_i d(d-1) i(n-i+1)/(m(m-1)(k-i+1)) - T_22,

and on B_i

    S = 2 - 2X - T_B,   T_B = the average of (5.12) divided by D.                                                   (6.2)

T_* and T_B have the factor β_i. So for fixed k, m, i and a fixed sign σ the expressions (6.1) and (6.2) are affine in β, where we now regard β = β_i as a variable. If S is positive semidefinite for β = 0 and for some β̄ >= β_i, it is so for β_i.

**Upper bounds for β_i.** 1/β_i = Π_(l=1..i-1) (1 + x/(k-l)) with x = d-1. This is a convex function of x >= 0. It is 1 for x = 0, k/(k-i+1) for x = 1, and k(k+1)/((k-i+1)(k-i+2)) for x = 2. By convexity

    β_i <= (k-i+1)/(k-i+1 + (i-1)(d-1))   for d >= 2, with equality for i = 1, i = 2 and for d = 2;                  (6.3)
    β_i <= 2P/(2P + (d-1)(k(k+1) - P)),   P = (k-i+1)(k-i+2),   for d >= 3.                                          (6.4)

**Signs.** `certificate.py` does the following in the field of rational functions over the integers. It sets d = 2+e for even d and d = 3+e for odd d, and

- k = 2+b for i = 1; k = 3+b for i = 2 < k; i = k = 2;
- i = 3+a, k = 4+a+b for 3 <= i < k; i = k = 3+a; on B_i the same with 2 in place of 3,

and m = k+d. All cases of the statement are values of a, b, e >= 0. It uses e as a free variable, not only the even values, since the formulas make sense for all of them. A rational function is accepted as positive if all coefficients of the numerator and of the denominator are positive integers and both have a constant term; for >= 0 the numerator needs no constant term. It finds:

| | statement | cases |
| --- | --- | --- |
| (a) | D > 0, X > 0 and X <= (n-2)/(2(m-1)), that is 2 - 2X >= d/(m-1) | both parities, k >= 2 |
| (b) | S 1 = 0 | both parities, k >= 2 |
| (c) | S_11 > 0, S_22 > 0, S_11 S_22 = S_12² | i = 1 (σ = -1) and i = 2 (σ = 1) |
| (d) | S_11 > 0, S_22 > 0, S_11 S_22 > S_12² for β = the bound (6.3) and both signs σ | 3 <= i <= k |
| (e) | (6.2) is >= 0 for β = the bound (6.3) if d is even or i = 1, and (6.4) if d is odd and i >= 2 | 1 <= i <= k |

By (a), 2 - 2X > 0 and q > 0. So for β = 0 the matrix (6.1) is diagonal with positive entries, and (6.2) is positive. By (6.3), (6.4), (c), (d), (e) and the remark on affine functions, S is positive semidefinite on all A_i and B_i with 1 <= i <= k.

**A_(k+1).** By (5.11) and the values before it, S/c is on A_(k+1)

    2 - 2X - (-1)^(k+1) (k+1) d/((m-1) b) + 2π_1/((m+1) D).

If d >= 3, then b = C(m-2, k-1) >= C(k+1, 2) >= k+1, so by (a) this is >= d/(m-1) - d/(m-1) + 2π_1/((m+1)D) >= 0. If d = 2, then m = k+2 and t = 1, A = 2. By (4.3), π_1 = k(m+1)/(k(m+1)+2) = k(k+3)/((k+1)(k+2)), and (4.5) gives
D = 1/(k+2) and X = k/(k+1) (checked by `certificate.py`). So the first and the last term add up to 2/(k+1) + 2k/(k+1) = 2, and the middle term has absolute value 2/k <= 1, since b = k. ∎ (Theorem 5)

## 7. Far members

Let n >= 3k, that is m >= 2k and d >= k, and let 𝒟 be a family as in Lemma 2. Put u(R, y(R)) = 1 for near R, and u(R, y) = 1/k for each y in C(R) for far R; u = 0 for all other pairs. Let f be the number of far members.
Then u'Ju = |𝒟|², u'Iu = |𝒟| - f(1 - 1/k), u'Bu = f(1 - 1/k). For far R and y in C(R), 𝒟 contains the star of (R, y) except possibly C(R), so

    u'Eu = 2 Σ_(R, y) u(R, y) #{F in 𝒟 : F ∩ R = ∅, y in F} >= 2s|𝒟| - 2f.                                           (7.1)

If S is positive semidefinite (for some M >= 0, D > 0, X < 1 in (4.1)), then

    0 <= u'Su <= |𝒟|² - 2c|𝒟| + f ((1 - 1/k)(2c - 2μs + q) + 2μ) = |𝒟|² - 2c|𝒟| - c f ((1 - 1/k)(2 - 2X) - 2(2-X)/b).

So |𝒟| >= 2c follows if

    (1 - 1/k)(2 - 2X) >= 2(2-X)/C(m-2, k-1).                                                                       (7.2)

*k >= 4.* By (a), 1 - X >= d/(2(m-1)) = d/(2(d+k-1)) > 1/4, as d >= k. (7.2) says C(m-2, k-1) >= (k/(k-1)) (1 + 1/(1-X)), and the right side is less than 5k/(k-1) <= 20/3. The left side is at least C(2k-2, k-1) >= 20.

*k = 3.* The right side is less than 15/2. For m >= 7 the left side is at least C(5, 2) = 10. For m = 6, d = 3 we have X = 43/65 and b = 6, and (7.2) says 88/195 >= 87/195.

*k = 2, n >= 9.* Here we use another matrix S, with M(0) = 0, M(1) = 1, D = m-1 and X = 2/(m-1). It is positive semidefinite for all m >= 4: only K_1 = P_1 occurs, and (5.4) to (5.6) hold as before.
On A_1 and A_2, `certificate.py` finds S_11, S_22 > 0 and S_11 S_22 = S_12² for m = 4+e, and S 1 = 0. On B_1 and B_2, K_1 has the value C(n-3-i, 0) C(2-i, 2-i) = 1, so S/c = 2 - 2X - 2/(m-1) = 2(m-4)/(m-1) >= 0. On A_3,
S/c = 2(m-3)/(m-1) + 3/(m-1) + 4/(m-1) > 0. Now (7.2) reads (m-3)/(m-1) >= 2(2m-4)/((m-1)(m-2)) = 4/(m-1), that is m >= 7.

*k = 2, n = 6, 7, 8.* `verify.py` goes through all families as in Lemma 2 (with every cop position C) and finds that the smallest ones have 8, 10 and 12 = 2(n-2) members.

This proves the lower bound in Theorem A for n >= 3k, and with Section 4 for all n >= 2k+2. ∎ (Theorem A)

## 8. The case n = 2k+1

*Proof of Theorem B.* The upper bound is Lemma 1. Let 𝒟 be as in Lemma 2. Since 2k+1 < 3k for k >= 2 (for k = 2: 5 < 6), all members are near. R has k+1 neighbours, the k-subsets of its complement, and k of them contain y(R). So each R in 𝒟 has at most one neighbour outside 𝒟, and
at most |𝒟| edges leave 𝒟. The graph is regular of degree k+1 on V = C(2k+1, k) vertices, with the eigenvalues (-1)^i (k+1-i), 0 <= i <= k; the second largest is k-1. So at least (k+1 - (k-1)) |𝒟| (V - |𝒟|)/V edges leave 𝒟. Hence V - |𝒟| <= V/2. ∎

The eigenvalues: by Young's rule the functions on the k-sets are the sum of the modules (n-i, i), 0 <= i <= k, each once. Take u as in section 5. By (5.2) with Q = R, N = n and K = k, the sum of u(F) over the k-sets F disjoint from R is (-1)^i C(n-k-i, k-i) u(R). As u is not zero on the
k-sets and generates the module (n-i, i), this number is the eigenvalue on it. For n = 2k+1 it is (-1)^i (k+1-i).

The edge bound: let a graph with adjacency matrix A be regular of degree r on V vertices, let all eigenvalues of A on the vectors orthogonal to 1 be at most λ, and let x be the indicator vector of 𝒟 minus (|𝒟|/V) 1. Then x is orthogonal to 1, |x|² = |𝒟|(V - |𝒟|)/V, and since (rI - A) 1 = 0,
the number of edges that leave 𝒟 is x'(rI - A)x >= (r - λ) |𝒟|(V - |𝒟|)/V.

For k = 2 the lower bound is 5, and the cop can keep the damage at 5 (Theorem 4.2 of Cox and Sanaei, cited in section 2, and found again by `verify.py`). For k = 3 the value is 20 = 2 C(5, 2), by `verify.py`. RESULT.md says what is known for k = 4. We have no proof of the value for any k >= 4.
No positive semidefinite matrix of the form (4.1) can settle this case for all k at once, since it would give the false bound 6 for the Petersen graph.

## 9. What was checked by program, and what was not

- `check_lemmas.py`, from the definitions, with exact arithmetic: the game on KG(5, 2) and KG(6, 2); Lemma 1 for every state and answer in eight graphs; Lemma 2 in eleven graphs; Lemma 4 and (4.5) for k <= 15, d <= 23; for eleven pairs (n, k) up to (11, 4) all matrices of section 4,
  their images on the test functions of all components, the values (5.3), (5.11), (5.13), (6.1) to (6.4), and that the dimensions add up to |𝒫|; the matrix of section 7 for k = 2; (4.6) and (7.1) on random closed families; (7.2) for k <= 12.
- `certificate.py`: the signs in section 6, for all k and n, the identities (5.9) and (5.13), the values of D and X for d = 2, and the signs for the matrix of section 7 with k = 2.
- The formulas (5.1) to (5.8), (5.11) and (5.12) are derived by hand for general n and k; `certificate.py` starts from them, and `check_lemmas.py` compares them with the definitions in the cases listed.
- Not checked by program: the uses of Young's rule and of the Pfaff-Saalschütz sum beyond these cases, and the convexity argument for (6.3) and (6.4) beyond these cases.
- For odd d the statements of `certificate.py` also hold with λ_i = 1 for all i. So for odd d Theorem 5 depends on formula (4.4) only through the proof of Lemma 4 and the comparison of Lemma 4 with the definitions for k <= 15, d <= 23 in `check_lemmas.py`. The formulas (6.1) and (6.2) are inputs of the certificate.
