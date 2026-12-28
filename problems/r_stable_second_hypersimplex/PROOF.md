# Proof: the h\*-polynomials of the r-stable second hypersimplices are log-concave

This proves Conjectures 4.16 and 4.17 of Braun and Solus (arXiv:1408.4713) for all parameters. Definitions are in STATEMENT.md. `check_lemmas.py` tests every
numbered statement on small cases from the definitions.

Throughout r >= 1 and n >= 2r + 1. P = P(n, r) is the convex hull of the points e_i + e_j of R^n where i and j have circular distance at least r mod n. A *window* is a
set of consecutive elements of Z_n. L(m) is the number of points of Z^n in mP, with L(0) = 1.

**Theorem A.** Let h_i be the number of sets S of 2i elements of Z_n such that every window of r + 1 elements contains at most i elements of S. Then
sum_{m >= 0} L(m) t^m = (sum_i h_i t^i) / (1 − t)^n, that is, h\*_i(P(n, r)) = h_i.

**Theorem B.** h_{i−1} h_{i+1} <= h_i^2 for all i >= 1, and h_i > 0 implies h_{i−1} > 0. So the h\*-polynomial of P(n, r) is log-concave without internal zeros, hence unimodal
(Conjecture 4.16).

**Theorem C.** The independence polynomials I(G_{n,r,l}; x) of Braun and Solus are log-concave without internal zeros, hence unimodal (Conjecture 4.17).

The idea: P has a triangulation whose simplices are lattice paths on a Möbius strip. Counting paths by their corners that point away from a fixed central path gives h\*. Moving each such corner
one step along the path turns the corner sets into the sets S of Theorem A. For fixed i these sets are the integer points of a system of bounds on differences, the bounds are linear in i,
and rounding midpoints down and up stays inside the system. Then a discrete Prékopa–Leindler inequality gives log-concavity.

## 1. Lattice points as chains on a strip

For p = (u, v) in Z^2 put d(p) = v − u and call u + v the *time* of p. E = (1, 0) and N = (0, 1) are the *steps*: E lowers d by 1 and N raises it by 1. Write p <= q if both coordinates of
q − p are >= 0, and p << q if both are > 0. Let g(u, v) = (v, u + n). Then g keeps the order, adds n to the time, replaces d by n − d, and g(p + E) = g(p) + N, g(p + N) = g(p) + E.

The *strip* is the set of p with r <= d(p) <= n − r. It is mapped to itself by g. A *chain of size m* is a sequence (p_k), k in Z, of points of the strip with p_k <= p_{k+1} and
p_{k+m} = g(p_k); sequences that differ by a shift of the index are the same chain. Equivalently, it is a g-invariant multiset of pairwise comparable points of the strip with m elements in every n consecutive times.

**Lemma 1.** For m >= 1, L(m) is the number of chains of size m.

*Proof.* Let x be a point of Z^n in mP. Then x >= 0, the sum of x is 2m, and x(W) <= m for every window W of r elements, since this holds for the generators e_i + e_j with factor 1. Let y_k, k in Z, be the weakly increasing
sequence that takes each value j exactly x_{j mod n} times; it is unique up to a shift of the index, and y_{k+2m} = y_k + n. Put p_k = (y_k, y_{k+m}). Then p_k <= p_{k+1} and p_{k+m} = g(p_k). If d(p_k) <= r − 1 for some k, the window
{y_k, ..., y_k + r − 1} would contain the m + 1 terms y_k, ..., y_{k+m}. So d(p_k) >= r for all k, and d(p_k) = n − d(p_{k+m}) <= n − r. This is a chain. Conversely let (p_k) be a chain, p_k = (y_k, z_k). From p_{k+m} = g(p_k) we get z_k = y_{k+m}
and y_{k+2m} = y_k + n, so the chain comes from the sequence y and from x with x_j = the number of k mod 2m with y_k = j mod n. And x = sum_{k=1}^{m} (e_{y_k} + e_{y_{k+m}}) is in mP, because r <= y_{k+m} − y_k <= n − r. ∎

## 2. Paths and the corners that point away from the centre

A *path* is a sequence of points with consecutive times in which each step is E or N. A path is the same as its *d-function*, the function of the time whose steps are ±1 and whose parity is that of the time. The pointwise maximum and minimum of
two such functions, and the median of three, are again such functions, since consecutive values differ by at most 1 and have different parity.

Fix a path λ, the *centre*, with d-function D, and two paths w_− <= D <= w_+, the *walls*. A point is *above* λ if its d is larger than D at its time, *below* if it is smaller. A point is *between the walls* if its d is, at its time. An *away corner* of a path X is a point of X that is above λ, reached by N and left by E, or
below λ, reached by E and left by N. In terms of d-functions: a strict local maximum above D or a strict local minimum below D.

We use two settings.

- **Closed.** w_+ takes at each time the largest value <= n − r of the right parity, w_− the smallest value >= r. So the points between the walls are those of the strip. A *closed path* is a path that is infinite in both directions, g-invariant and between the walls. (The walls are not g-invariant in general; g exchanges them.) For the centre, put s = floor(n/2). If n is odd let D take the values s and s + 1; if n is even let D be s at the
  times of the parity of s, and at the other times s + 1 for times in [0, n) + 2nZ and s − 1 for the rest. In both cases D(τ + n) = n − D(τ), so λ is g-invariant, and D stays in [r, n − r] because n >= 2r + 1. As g replaces d by n − d, it maps points above λ to points below λ and away corners to away corners.
- **Open.** Paths run from O = (0, 0) to Z = (a, b), and so do λ and the walls.

**Lemma 2.** Let A <= B be points between the walls. Exactly one path from A to B has no away corner strictly between its ends. It is d = med(lo, D, hi), where lo and hi are the smallest and the largest d-function of a path from A to B, and it stays between the walls.

*Proof.* Let A, B have times α <= β. Then lo(τ) = max(d(A) − (τ − α), d(B) − (β − τ)) and hi(τ) = min(d(A) + (τ − α), d(B) + (β − τ)), and lo <= hi. The function d = med(lo, D, hi) is a path from A to B. Suppose it has an away corner above λ at a time τ with α < τ < β. As d(τ) > D(τ), d(τ) = lo(τ). By the formula for lo, one of
lo(τ − 1), lo(τ + 1) is lo(τ) + 1. As d >= lo, d has no strict local maximum at τ, a contradiction. Below λ it is the same with hi.

*Uniqueness.* Let d' be a path from A to B without away corners strictly between. Suppose d'(τ) > D(τ), and let J be the largest interval of times in [α, β] that contains τ and on which d' > D. No time of J other than α, β is a strict local maximum of d', so if d' goes up in a step that ends in J, then it goes up in the next step, as long as that step exists, and so on until J is left or β is reached. If J does not begin at α, then
d' = D just before J and d' goes up in the step into J, so it goes up in all steps from there. If J does not end at β, then d' = D just after J and d' goes down in the step out of J. So J cannot do both. If J begins later than α, it ends at β and d'(τ) = d(B) − (β − τ) <= lo(τ). If J ends before β, it begins at α and d' goes down from α to the end of J, so d'(τ) = d(A) − (τ − α) <= lo(τ). If J = [α, β], then either
all steps from α to τ go down or all steps from τ to β go up, and again d'(τ) <= lo(τ). So d'(τ) = lo(τ) wherever d'(τ) > D(τ), and by symmetry d'(τ) = hi(τ) wherever d'(τ) < D(τ). Elsewhere d' = D. In each case d' is the median.

*Walls.* Where d > D, d = lo, and w_+(τ) >= max(w_+(α) − (τ − α), w_+(β) − (β − τ)) >= lo(τ) because w_+ has steps ±1 and A, B are below it. So D < d <= w_+ there. Below λ it is the same with w_−. ∎

For a point c not on λ put

φ(c) = c + E if c is above λ, φ(c) = c + N if c is below λ,

π(c) = c − N if c is above λ, π(c) = c − E if c is below λ.

If c is an away corner of a path, then φ(c) is the next point of the path and π(c) the previous one. In both cases φ(c) = π(c) + E + N.

**Lemma 3.** Let C be a set of points between the walls and not on λ; in the closed setting let C be g-invariant and not empty. C is the set of away corners of a path between the walls (from O to Z, or closed) if and only if any two different elements c, c' of C satisfy φ(c) << φ(c') or φ(c') << φ(c). The path is then unique. In the closed setting λ is the only closed path without away corners.

*Proof.* *Necessity.* Let c, c' be away corners of a path X, c' at a later time. The point φ(c) is on X. It is not c': otherwise their times are τ and τ + 1. If c is above λ, then d(c) >= D(τ) + 2 by parity, and c' = c + E is not reached by N, so it is below λ, and d(c') <= D(τ + 1) − 2 <= D(τ) − 1. But d(c') = d(c) − 1 >= D(τ) + 1. If c is below λ it is the same with signs changed. So c' has a later time than φ(c), and π(c') has the same or a later time
than φ(c). Both are on X, so φ(c) <= π(c') << φ(c').

*Sufficiency and uniqueness.* Order C by the relation << of the images φ(c). For neighbours c, c' in this order, φ(c) << φ(c') = π(c') + E + N gives φ(c) <= π(c'), so c <= c'. A path whose away corners are all in C and which contains C is made of the paths of Lemma 2 between neighbouring points of C. (In the open setting O and Z are added at the ends. The walls are paths from O to Z, so every point between them is >= O and <= Z. If c is above λ, the point of λ at the time of c has a
smaller v and a larger u than c. So v(c) >= 1 and u(c) <= a − 1, hence O <= π(c) and φ(c) <= Z. If c is below λ it is the same.) So there is exactly one such path X; in the closed setting it is g-invariant because C is, and it is between the walls. It remains to see that each c in C is an away corner of X. Let c be above λ at time τ, and let c' be the next element of C, or Z. On the segment from c to c', lo(τ + 1) is the larger of d(c) − 1 and the smallest value at time τ + 1 from which c' can be
reached, and c' can be reached from φ(c), whose d is d(c) − 1. So lo(τ + 1) = d(c) − 1. By parity D(τ + 1) <= D(τ) + 1 <= d(c) − 1. So the median is d(c) − 1, and X leaves c by E. In the same way, as π(c) can be reached from the previous element of C, or from O, X reaches c by N. For c below λ change the signs.

*No away corners, closed setting.* Let d' be the d-function of a closed path without away corners, other than λ. Then d' > D somewhere, because d'(τ) < D(τ) gives d'(τ + n) = n − d'(τ) > D(τ + n). Take the largest interval J of times with d' > D. As above, J cannot have a first and a last time. If it has a first time, d' goes up in every step from then on; if it has a last time, d' goes down in every step before it; if it has neither, d' goes down in all steps up to some time and up in all steps after it (one of the two may be missing). In all cases d' is not bounded, but a closed path is in the strip. ∎

## 3. Proof of Theorem A

In the closed setting there are only finitely many closed paths Q, since Q is determined by its d-function on n consecutive times. Let a(Q) be the number of away corners of Q in n consecutive times.

**Lemma 4.** For m >= 0, L(m) is the sum over all closed paths Q of C(m − a(Q) + n − 1, n − 1), where the binomial coefficient is 0 for m < a(Q).

*Proof.* For m = 0 only λ counts, by Lemma 3, and L(0) = 1. Let m >= 1 and let M be a chain of size m. By Lemma 2, applied between neighbouring different points of M, there is exactly one closed path Q that contains M and has all its away corners in M. So the chains of size m correspond to the pairs of a closed path Q and a g-invariant multiset M of points of Q with m elements in every n consecutive times that contains each away corner of Q
at least once. (Any points of Q are pairwise comparable.) For given Q there are C(m − a(Q) + n − 1, n − 1) of these, because Q has n points in n consecutive times. ∎

So sum L(m) t^m = (sum_Q t^{a(Q)}) / (1 − t)^n, and h\*_i is the number of closed paths with a(Q) = i. This uses that P has dimension n − 1, which is seen as follows. The points e_i + e_j lie in the hyperplane where the coordinates have the sum 2, so it is enough that they span R^n. Join i and j if their circular distance is at least r. If n = 2r + 1, this graph is one cycle of odd length n. If n >= 2r + 2, both r and r + 1 occur as distances, so i and i + 1 are joined by a walk of two
steps, through i + r + 1. In both cases any two elements i, j of Z_n are joined by a walk with an even number of steps, and the sum of its edge vectors with alternating signs is e_i − e_j up to the sign. So all e_i − e_j are in the span, and with one e_i + e_j also 2e_i, and then every e_l.

**Lemma 5.** φ is a bijection from the points of the strip not on λ to the points q with r + 1 <= d(q) <= n − r − 1, and φ(g(c)) = g(φ(c)).

*Proof.* If c is above λ, then D + 2 <= d(c) <= n − r at its time, and d(φ(c)) = d(c) − 1 is between r + 1 and n − r − 1. For c below λ it is the same. Now let q have d(q) = δ with r + 1 <= δ <= n − r − 1 and time τ + 1. The points c with φ(c) = q can only be q − E, if it is above λ, and q − N, if it is below λ. Both have time τ, and their d are δ + 1 and δ − 1, which are in [r, n − r]. D(τ) has the parity of δ + 1. If D(τ) <= δ − 1, then q − E is above λ
and q − N is not below. If D(τ) >= δ + 1, then q − N is below λ and q − E is not above. So there is exactly one c. The last statement follows from g(c + E) = g(c) + N and the fact that g exchanges above and below. ∎

*Proof of Theorem A.* By Lemmas 3 and 5, the closed paths with a(Q) = i >= 1 correspond to the g-invariant sets of points q with r + 1 <= d(q) <= n − r − 1 that are totally ordered by << and have i elements in n consecutive times. As in Lemma 1, write such a set as p_k = (y_k, y_{k+i}); it corresponds to a strictly increasing sequence y with y_{k+2i} = y_k + n and y_{k+i} − y_k >= r + 1 for all k (the upper bound follows from
this for k + i), up to a shift of the index. That is a set S of 2i elements of Z_n. The condition fails for some k exactly if a window of r + 1 elements contains i + 1 elements of S. For i = 0 there is one path, λ, and one set, the empty one. ∎

**Corollary.** h\*_i = C(n, 2i) for i > r, since a window of r + 1 elements has at most r + 1 <= i. For i = 1 the sets are the pairs at circular distance at least r + 1, so h\*_1 = n(n − 1 − 2r)/2.

## 4. Midpoints, and the proof of Theorem B

**Lemma 6** (Klartag–Lehec; Gozlan–Roberto–Samson–Tetali). Let f, g, h, k be functions from Z^N to [0, ∞) with finite support and f(x) g(y) <= h(⌊(x + y)/2⌋) k(⌈(x + y)/2⌉) for all x, y, where rounding is done in each coordinate. Then (sum f)(sum g) <= (sum h)(sum k).

This is a published theorem (references in STATEMENT.md). For completeness here is a short proof.

*Proof.* *Induction on N.* Let N >= 2 and let F(s) be the sum of f(x', s) over x' in Z^{N−1}, and G, H, K likewise. For fixed s, t the case N − 1 gives F(s) G(t) <= H(⌊(s + t)/2⌋) K(⌈(s + t)/2⌉), and the case N = 1 gives the claim.

*N = 1.* We may assume that f and g have sum 1 (divide h by the sum of f and k by the sum of g; if f = 0 or g = 0 there is nothing to show). Pair the masses of f and g in increasing order: there are pairs (x_1, y_1), ..., (x_M, y_M), all different, with x_l and y_l weakly increasing in l, and weights p_l > 0, such that f(z) is the sum of the p_l with x_l = z and g(z) the sum of those with y_l = z. Put s_l = x_l + y_l, which is strictly increasing, a_l = ⌊s_l/2⌋,
b_l = ⌈s_l/2⌉, and let α(z), β(z) be the sums of the p_l with a_l = z and with b_l = z. For a function ρ with values in [0, 1] and finite support put Φ(ρ) = sum of ρ(z) log ρ(z) over ρ(z) > 0. By Jensen's inequality log(sum h) >= sum_z α(z) log(h(z)/α(z)), over α(z) > 0, and the same for k and β. (There h(z) > 0, because h(a_l) k(b_l) >= f(x_l) g(y_l) > 0.) Adding,

log((sum h)(sum k)) >= sum_l p_l log(h(a_l) k(b_l)) − Φ(α) − Φ(β) >= sum_l p_l log(f(x_l) g(y_l)) − Φ(α) − Φ(β) = Φ(f) + Φ(g) − Φ(α) − Φ(β).

So it is enough that Φ(α) + Φ(β) <= Φ(f) + Φ(g). Let ϕ(t) = t log t and for an interval I of {1, ..., M} let p(I) be the sum of its weights and c(I) = ϕ(p(I)) − sum_{l in I} ϕ(p_l). For s, t > 0, ϕ(s + t) − ϕ(s) − ϕ(t) = s log((s + t)/s) + t log((s + t)/t) >= 0. As ϕ is convex, ϕ(u + w) − ϕ(u) increases with u, so removing the last element w from I (with last but one element w') gives
c(I) − c(I minus w) = ϕ(p(I)) − ϕ(p(I) − p_w) − ϕ(p_w) >= ϕ(p_{w'} + p_w) − ϕ(p_{w'}) − ϕ(p_w). By induction

(1) c(I) >= sum of c({l, l + 1}) over all l with l, l + 1 in I.

The sets on which x_l, y_l, a_l or b_l is constant are intervals. With Φ_0 = sum_l ϕ(p_l), Φ(f) − Φ_0 is the sum of c(I) over the intervals on which x_l is constant, and so on. As the s_l are different integers, a_l = a_{l+1} exactly if s_l is even and s_{l+1} = s_l + 1, and b_l = b_{l+1} exactly if s_l is odd and s_{l+1} = s_l + 1. So the intervals for a and b have at most two elements, and Φ(α) + Φ(β) − 2Φ_0 is the sum of c({l, l + 1}) over the l with
s_{l+1} = s_l + 1. For each such l exactly one of x_l = x_{l+1}, y_l = y_{l+1} holds. For no l do both hold. So by (1) and c >= 0 this sum is at most Φ(f) + Φ(g) − 2Φ_0. ∎

*Proof of Theorem B.* For i >= 0 let K_i be the set of all vectors (x_0, x_1, ..., x_n) in Z^{n+1} with x_0 = 0, x_n = 2i, 0 <= x_{j+1} − x_j <= 1 for 0 <= j < n, and for 0 <= j < n

x_{j+r+1} − x_j <= i if j + r + 1 <= n, and x_{j+r+1−n} − x_j <= −i if j + r + 1 > n.

The vector x with x_j = |S ∩ {1, ..., j}| is in K_i exactly if S has 2i elements and each window {j + 1, ..., j + r + 1} contains at most i of them; in the second case the number in the window is 2i − x_j + x_{j+r+1−n}. So |K_i| = h_i.

Let x be in K_{i+1} and y in K_{i−1}. Each condition above has the form x_b − x_a <= c(i) where c is an affine function of i with integer values. (The equations are two such conditions each.) So (x_b + y_b) − (x_a + y_a) <= c(i + 1) + c(i − 1) = 2c(i), and therefore ⌊(x_b + y_b)/2⌋ <= ⌊(x_a + y_a)/2⌋ + c(i), and the same with ⌈ ⌉. (For x_0 = 0 use that x_0 + y_0 = 0.) So ⌊(x + y)/2⌋ and ⌈(x + y)/2⌉ are in K_i.
Lemma 6 with the indicator functions of K_{i+1}, K_{i−1}, K_i, K_i gives h_{i+1} h_{i−1} <= h_i^2.

*No internal zeros.* Let S be a set counted by h_i, i >= 1, with elements y_1 < ... < y_{2i} in cyclic order. Remove y_1 and y_{1+i}. A window of r + 1 elements with i elements of S contains i cyclically consecutive elements of S, so exactly one of y_1, y_{1+i}. So the rest has at most i − 1 elements in every such window, and h_{i−1} > 0.

A sequence of nonnegative numbers without internal zeros and with h_{i−1} h_{i+1} <= h_i^2 is unimodal. ∎

## 5. The same for lattice paths between two walls

**Theorem D.** In the open setting let c_i be the number of paths from O to Z between the walls with exactly i away corners. Then c_{i−1} c_{i+1} <= c_i^2 for i >= 1, and c_i > 0 implies c_{i−1} > 0.

*Proof.* φ is injective on the points not on λ: as in the proof of Lemma 5, for each q at most one of "q − E is above λ" and "q − N is below λ" holds, by parity. So by Lemma 3, c_i is the number of sets of i points in T = φ(points between the walls, not on λ) that are totally ordered by <<. Subsets of such sets are again such sets, which gives the second statement.

*The set T.* For 1 <= u <= a let U(u) be the largest v such that (u − 1, v) is on w_+, and for 1 <= v <= b let V(v) be the largest u such that (u, v − 1) is on w_−. U and V are weakly increasing. Claim: T is the set of (u, v) with 1 <= u <= a, 1 <= v <= b, v <= U(u) and u <= V(v). Let q = (u, v) be in this rectangle with time τ + 1. Then v <= U(u) says that q − E is on or below w_+, and u <= V(v) says that q − N is on or above w_−. As in Lemma 5, either q − E is above λ and
q − N is not below λ, or q − N is below λ and q − E is not above. In the first case q − N is on or above λ, hence on or above w_−, so both inequalities hold exactly if q − E is between the walls, that is, if q is in T. The second case is the same. Conversely every q in T is in the rectangle: q = φ(c) = π(c) + E + N, with π(c) >= O and φ(c) <= Z as in the proof of Lemma 3.

*Counting.* A set of i points (u_1, v_1) << ... << (u_i, v_i) in the rectangle is the same as the pair of sets A = {u_j}, B = {v_j} of i elements each. Put X_j = |A ∩ {1, ..., j}| and Y_j = |B ∩ {1, ..., j}|. All points satisfy v_k <= U(u_k) if and only if X_j <= Y_{U(j)} for 1 <= j <= a: if v_k <= U(u_k) for all k, then the X_j elements u_k <= j have v_k <= U(u_k) <= U(j); and for j = u_k the condition says that at least k elements of B are <= U(u_k), so v_k <= U(u_k). In the same way
u_k <= V(v_k) for all k if and only if Y_j <= X_{V(j)} for 1 <= j <= b. So c_i is the number of integer vectors (X_0, ..., X_a, Y_0, ..., Y_b) with X_0 = Y_0 = 0, X_a = Y_b = i, steps 0 or 1, X_j <= Y_{U(j)} and Y_j <= X_{V(j)}. All conditions bound differences by affine functions of i with integer values, or fix a coordinate to 0, and Lemma 6 applies as in the proof of Theorem B. ∎

## 6. Proof of Theorem C

Let n >= 2r + 3 and 1 <= l <= n. (For n = 2r + 2 the source orders the simplices in another way. There a region with a path has t independent points for some t >= 0, by the proof of its Proposition 4.5, so its polynomial is (1 + x)^t and there is nothing to show. For n = 2r + 1 the source defines no graph G_{n,r,l}.) The l-region of the source (Definition 4.1, Remark 3.11) consists of the lattice paths with steps E and N from O = (0, 0) to Z = (n − r, r) that stay in the ladder 0 <= x − y <= n − 2r, where the point (t, t) has the label l + t and the point (n − 2r + t, t) the label l − r + t (Remark 3.11 prints the last point with its coordinates exchanged), both
taken mod n in 1, ..., n, and that contain no point with a label larger than l. The path λ⋆ of the source goes O, (1, 0), then (t + 2, t), (t + 2, t + 1) for t = 0, ..., r − 1, and then along y = r to Z. The minimal new face of the simplex of a path (proof of Theorem 3.14 in the source) consists of O, the other points of the path on y = x, and the points of the path that are reached by E, left by N and not on λ⋆. The vertices of G_{n,r,l} are the points that are not on λ⋆ and lie on such a path, and two of them are joined if they
do not occur together in such a face.

*Walls.* At each time the points that a path of the region may use are those with d = y − x in an interval, because the ladder is such a set, and only points on its two boundary lines are taken away. λ⋆ is a path of the region: x − y is 1 or 2 on it until y = r, and then it grows to n − 2r at Z, so as n − 2r >= 3 it meets the two boundary lines only in O and Z. Let w_+ and w_− be the pointwise maximum and minimum of the d-functions of all paths of the region. They are paths of the region. So the paths of the region are exactly the paths from O to Z between w_− and w_+.

*Corners.* Take λ = λ⋆. Until λ⋆ reaches y = r its d is −1 or −2, so by parity a point of the ladder is above λ⋆ only if its d is 0. At later times no point is above λ⋆, because y <= r. So the points above λ⋆ are the points of the ladder on y = x other than O, and a path of the region reaches such a point by N and leaves it by E. Points of a path that are reached by E and left by N and are not on λ⋆ are therefore below λ⋆. So the minimal new face consists of O and the away corners.

*Conclusion.* By Lemma 3 a set of vertices of G_{n,r,l} is the set of away corners of a path of the region if and only if any two of its elements have images under φ that are comparable by <<, and this holds for two points if and only if they occur together in such a set. (The condition does not depend on l. So G_{n,r,l} is the subgraph induced on its vertices of the graph for l = n, which is how the source introduces it.) So these sets are the independent sets of G_{n,r,l}. The path is determined by the set. So the coefficient of x^i in I(G_{n,r,l}; x) is the number c_i of Theorem D. ∎

## What is used from elsewhere

Nothing but the definition of the h\*-polynomial (Ehrhart series) for Theorems A and B; Lemma 6 is known and proved here again. Section 6 uses the description of the regions and of the minimal new faces in the source, because the graphs are defined by them; the source's shelling theorem itself is not needed. The case n = 2r + 2 there uses the count in the proof of the source's Proposition 4.5.
