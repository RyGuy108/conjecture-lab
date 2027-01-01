# Proof: the geometric median is not the only rule with the axioms of May's theorem

The question is from R. L. Brady and C. P. Chambers, "A spatial analogue of May's theorem", Social Choice and Welfare 49 (2017) 657-669, who proved the case of three agents. STATEMENT.md quotes it.

## 0. Definitions and results

There are n agents, and agent i has an ideal point z_i in R^d with the Euclidean norm |.|. Agents may share a point. The list Z = (z_1, ..., z_n) is a **profile**. It is collinear if all z_i lie on one line. A **rule** phi gives a point phi(Z) for every profile Z. A **set-valued rule** gives a non-empty set phi(Z) of points, and we say that it is single-valued at Z if this set has one element. The axioms are:

- **Anonymity:** phi(Z) does not change when the agents are renamed.
- **Neutrality:** phi(f(z_1), ..., f(z_n)) = f(phi(Z)) for every isometry f of R^d.
- **Maskin monotonicity (MM):** if x = phi(Z), and z'_i is on the closed segment from z_i to x for every i, then x = phi(Z').

For set-valued rules, MM reads: if x is in phi(Z) and every z'_i is on the segment from z_i to x, then x is in phi(Z'). (By Lemma 2.3.1 of the source these Z' are exactly the profiles that Maskin's condition compares with Z at x. The source states the axioms for single-valued rules and speaks of the natural counterparts for the others.)

**The geometric median.** GM(Z) is the set of the minimizers of the convex function x -> sum_i |z_i - x|. For a vector y let D(y) be the subdifferential of the norm at y, that is, D(y) = {y/|y|} if y is not 0, and D(0) is the closed unit ball. Then

  (1) x is in GM(Z) if and only if there are p_i in D(z_i - x) with p_1 + ... + p_n = 0.

We use two standard facts. GM(Z) is a single point if Z is not collinear or if n is odd, and on the non-collinear profiles this point depends continuously on Z. A collinear profile with n odd has the middle one of its points as geometric median; for n even GM(Z) is the segment between the two middle ones.

**Theorem 1.** Let n >= 5 and d >= 2. There is a set-valued rule phi with the three axioms that is single-valued at every non-collinear profile, equals GM at every collinear profile, and differs from GM at some non-collinear profile. In particular, for every **odd n >= 5** and every d >= 2 there is a rule with the three axioms, single-valued on all profiles, that is not the geometric median. Moreover phi(Z) is in the convex hull of Z, phi commutes with similarities, phi is continuous on the non-collinear profiles (for odd n on all profiles), and x is in phi(Z) whenever more than half of the agents have the ideal point x.

**Theorem 2.** Let n = 4 and d >= 2. A set-valued rule with the three axioms that is single-valued at every non-collinear profile equals GM at every non-collinear profile.

**Theorem 3.** (a) Let d = 1 and n odd. The median is the only rule with the three axioms. (b) Let n be even and d >= 1. No rule that is single-valued on all profiles has the three axioms.

**Theorem 4.** For n >= 3 and d >= 2 the set-valued rule phi(Z) = {z_1, ..., z_n} has the three axioms, and there is a non-collinear profile Z for which phi(Z) does not contain the point GM(Z).

**What this says about the question.** Brady and Chambers proved that for n = 3 the geometric median is the only rule with the three axioms, in every dimension. They assume n odd and ask about larger n; Theorem 1 answers this for every odd n >= 5: it is not the only one, and a higher dimension does not help. For d >= 2 and among all n >= 3, uniqueness holds for n = 3 and n = 4 and for no other n. Here the statement for n = 4, and that for even n >= 6, is about set-valued rules that are single-valued off the collinear profiles, because by Theorem 3(b) no other rules are available for even n. For set-valued rules they conjecture that, in sufficiently many dimensions, every rule with the axioms contains the set of geometric medians. Theorem 4 shows that this fails as it is stated, for a simple reason. Theorem 1 with even n >= 6 shows that it also fails for rules that give one point at every non-collinear profile.

**The idea of Theorem 1.** By (1) the geometric median is the point at which unit forces towards the ideal points balance. We give agent i the force w_i p_i, where the weight w_i depends only on the directions p_1, ..., p_n. Such a rule is Maskin monotonic for free: when agents move towards the outcome x, the directions from x stay the same. The difficulty is that there must be exactly one point of balance. It is overcome by weights that are close to 1 and get very close to 1 when two of the directions are nearly parallel.

## 1. The rule

For p = (p_1, ..., p_n) in (R^d)^n let

  s_jk = |p_j|^2 |p_k|^2 - (p_j.p_k)^2,  chi = product over all j < k of s_jk^2,  a_i = sum_j (p_i.p_j)^2,

  w_i = 1 + eps chi a_i,  F(p) = sum_i w_i p_i = sum_i p_i + eps G(p),  G(p) = chi sum_i a_i p_i.

Here eps > 0 is a number that depends only on n and d and is fixed after Lemma 1. By the Cauchy-Schwarz inequality s_jk >= 0, and s_jk = 0 if and only if p_j and p_k are linearly dependent. All w_i are at least 1. The **rule** is

  (2) x is in phi(Z) if and only if there are p_i in D(z_i - x) with F(p) = 0.

**Anonymity and neutrality.** F does not change when the vectors p_i are renumbered, and F(Qp_1, ..., Qp_n) = Q F(p) for every orthogonal matrix Q. Also D(Qy) = Q D(y). So phi is anonymous and neutral. As D(ty) = D(y) for t > 0, phi commutes with all similarities.

**Maskin monotonicity.** Let p_i in D(z_i - x) with F(p) = 0, and let z'_i be on the segment from z_i to x. If z'_i is not x, then z_i is not x, the vectors z'_i - x and z_i - x have the same direction, and D(z'_i - x) = D(z_i - x). If z'_i = x, then D(z'_i - x) is the whole closed unit ball, and it contains p_i. So the same p_1, ..., p_n show that x is in phi(Z').

**The convex hull.** Let x be outside the convex hull of Z. Then there is a vector v with v.(z_i - x) > 0 for all i. So all p_i are unit vectors with v.p_i > 0, and v.F(p) = sum_i w_i v.p_i > 0. So phi(Z) is in the convex hull of Z.

**Collinear profiles.** Let Z lie on a line L. A point x that is not on L is outside the convex hull of Z, so it is neither in phi(Z) nor in GM(Z). Let x be on L. If at least two of the z_i differ from x, then every admissible choice of p has two parallel unit vectors. So chi = 0 and F(p) = sum_i p_i, and by (1) and (2) x is in phi(Z) if and only if it is in GM(Z). If at most one z_i differs from x, then there are p_i in D(z_i - x), all parallel to L, with sum 0: one of them is the given unit vector e (or any unit vector e parallel to L), and the n - 1 others are -e/(n - 1). For this choice chi = 0, so x is in GM(Z) and in phi(Z). So phi(Z) = GM(Z) for collinear Z.

**Majorities.** Let m > n/2 agents have the ideal point x. The other n - m agents have unit vectors p_i. Give each of the m agents the vector p = -(the sum of these unit vectors)/m. Its norm is at most (n - m)/m < 1, so it is in D(0). The sum of all vectors is 0, and as m >= 2 two of the vectors are equal, so chi = 0. So F = 0, and x is in phi(Z).

It remains to show that phi(Z) has exactly one element for every non-collinear Z (sections 2 to 4), and that phi differs from GM for n >= 5 (section 5).

## 2. The main inequality

For a matrix |.| is the operator norm. Let B_i = B_i(p) be the d x d matrix of the partial derivatives of G with respect to p_i.

**Lemma 1.** There is a constant K >= 1 that depends only on n and d with the following property. Let 0 < eps <= 1/(16 n K). Let |p_i| <= 1 and t_i > 0 for i = 1, ..., n, and put

  A_i = I - p_i p_i^T,  T = sum_i t_i A_i,  M = sum_i t_i (I + eps B_i) A_i.

Then there is a matrix N with det N > 0 and |N| <= 2 such that v.(N M v) >= (1/2) v.(T v) for all v in R^d.

*Proof.* Let j < k. The polynomial chi has the factor s_jk^2. So every first partial derivative of every coordinate of G = chi sum_i a_i p_i has the factor s_jk, and the other factor is a polynomial in the coordinates of p. On the set where all |p_i| <= 1 these other factors are bounded. So there is K >= 1, depending on n and d, with

  (3) |B_i(p)| <= K s_jk for all i and all pairs j < k, if |p_1|, ..., |p_n| <= 1.

We take this K. Number the agents so that t_1 >= t_2 >= t_k for all k >= 3, and write s = s_12. Then 0 <= s <= 1, so eps K s <= 1/2. The matrix I + eps B_1 is invertible, and we let N be its inverse. Then |N| <= 2 and |N - I| = |N eps B_1| <= 2 eps K s. The determinant of I + eps' B_1 is not 0 for 0 <= eps' <= eps and is 1 for eps' = 0. So det N > 0. We have

  N M = t_1 A_1 + sum over k >= 2 of t_k N (I + eps B_k) A_k,

and |N (I + eps B_k) - I| <= |N - I| + eps |N| |B_k| <= 4 eps K s. As 0 <= A_k <= I,

  (4) |N M - T| <= 4 (n - 1) eps K s t_2 <= s t_2/4.

On the other hand, all A_i are positive semidefinite and t_1 >= t_2, so

  v.(T v) >= t_2 v.((A_1 + A_2) v) = t_2 (2|v|^2 - (p_1.v)^2 - (p_2.v)^2).

The largest eigenvalue of p_1 p_1^T + p_2 p_2^T is that of the 2 x 2 Gram matrix of p_1 and p_2. This matrix has trace q <= 2 and determinant s, so its largest eigenvalue is q/2 + sqrt(q^2/4 - s) <= 1 + sqrt(1 - s) <= 2 - s/2. So

  (5) v.(T v) >= (s/2) t_2 |v|^2.

By (4) and (5), |v.(N M v) - v.(T v)| <= (s t_2/4)|v|^2 <= (1/2) v.(T v). QED

From now on K is the constant of Lemma 1 and eps = 1/(16 n K).

## 3. A smoothed problem

For lambda > 0 and y in R^d let

  P_lambda(y) = y/sqrt(|y|^2 + lambda^2).

Its derivative is (I - p p^T)/sqrt(|y|^2 + lambda^2) with p = P_lambda(y), and |p| < 1. For a profile Z let

  f(x) = f_{Z,lambda}(x) = F(P_lambda(z_1 - x), ..., P_lambda(z_n - x)).

**Lemma 2.** Let lambda > 0. For every profile Z (collinear or not) and every c in R^d with |c| < 1 there is exactly one x with f(x) = c. We call it X_lambda(Z, c). The map X_lambda is continuously differentiable.

*Proof.* By the chain rule -Df(x) = M, the matrix of Lemma 1 with p_i = P_lambda(z_i - x) and t_i = (|z_i - x|^2 + lambda^2)^(-1/2). Since |p_i| < 1, the matrices A_i and T are positive definite. By Lemma 1 the symmetric part of N M is positive definite. So for 0 <= r <= 1 the matrix r N M + (1 - r) I is invertible, hence det(N M) > 0, and det M > 0.

Let h(x) = c - f(x). When |x| tends to infinity, each p_i gets close to -x/|x|, uniformly in the direction of x, and w_i >= 1. So the lower limit of h(x).x/|x| is at least n - |c| > 0. So on a large sphere with centre 0 the field h(x) can be deformed to the field x by r h(x) + (1 - r) x, 0 <= r <= 1, without a zero on the sphere. So the Brouwer degree of h on the large ball, with respect to 0, is 1, and h has no zero outside the ball. At each zero of h the derivative is M, with det M > 0. So the zeros are isolated, each has index 1, and there is exactly one. As the derivative of f is invertible there, the implicit function theorem shows that the zero is a continuously differentiable function of (Z, c). QED

## 4. Exactly one outcome

**Lemma 3.** If Z is not collinear, phi(Z) has exactly one element.

*Existence.* Let x_lambda = X_lambda(Z, 0). The argument for the convex hull in section 1 applies to the vectors P_lambda(z_i - x), which are positive multiples of z_i - x. So x_lambda is in the convex hull of Z. Choose a sequence of numbers lambda that tends to 0 such that x_lambda tends to a point x and P_lambda(z_i - x_lambda) tends to a vector p_i for every i. If z_i is not x, then p_i = (z_i - x)/|z_i - x|. If z_i = x, we know |p_i| <= 1. So p_i is in D(z_i - x), and F(p) = 0 since F is continuous. So x is in phi(Z).

*Uniqueness.* Suppose that x and x' are two different elements of phi(Z), with the vectors p_i and p'_i. For 0 < lambda < 1 we define a profile Z^lambda close to Z. If z_i is not x, then z_i^lambda = z_i. If z_i = x, then

  z_i^lambda = x + lambda q/sqrt(1 - |q|^2) with q = (1 - lambda) p_i.

In the second case P_lambda(z_i^lambda - x) = q, and

  |z_i^lambda - x| <= lambda/sqrt(1 - (1 - lambda)^2) = sqrt(lambda/(2 - lambda)) <= sqrt(lambda).

So Z^lambda tends to Z for lambda -> 0, and P_lambda(z_i^lambda - x) tends to p_i for every i. So c^lambda := F(P_lambda(z_1^lambda - x), ..., P_lambda(z_n^lambda - x)) tends to F(p) = 0, and X_lambda(Z^lambda, c^lambda) = x for small lambda. In the same way we get Z'^lambda -> Z and c'^lambda -> 0 with X_lambda(Z'^lambda, c'^lambda) = x'.

Join (Z^lambda, c^lambda) to (Z'^lambda, c'^lambda) by a straight segment (Z(r), c(r)), 0 <= r <= 1. Its length L_lambda tends to 0 with lambda, and |c(r)| < 1 if lambda is small. By Lemma 2, x(r) = X_lambda(Z(r), c(r)) is a continuously differentiable path from x to x'.

Choose numbers 0 < rho_1 < rho_2 < |x - x'| such that the shell W = {y : rho_1 <= |y - x| <= rho_2} contains none of the points z_i. For y in W let u_i = (z_i - y)/|z_i - y|. The matrix T_0(y) = sum_i (I - u_i u_i^T)/|z_i - y| is positive definite: v.(T_0(y) v) = 0 with v not 0 would mean that all u_i are parallel to v, so that all z_i lie on one line through y. As W is compact, there is kappa > 0 with T_0(y) >= 2 kappa I for all y in W. The points z_i(r) tend to z_i, uniformly in r, and W has a positive distance from the z_i. So for small lambda the matrix T of Lemma 1 for y, Z(r) and lambda satisfies T >= kappa I, for all y in W and all r. By Lemma 1, v.(N M v) >= (kappa/2)|v|^2. So |(N M)^(-1)| <= 2/kappa and |M^(-1)| <= |N| 2/kappa <= 4/kappa.

Differentiate f_{Z(r),lambda}(x(r)) = c(r) with respect to r. This gives

  M x'(r) = sum_i t_i (I + eps B_i) A_i z_i'(r) - c'(r).

While x(r) is in W, the numbers t_i are bounded by a constant that does not depend on lambda and r, and so are the matrices. So |x'(r)| <= C |(Z'(r), c'(r))| with such a constant C. But |x(r) - x| goes from 0 to |x - x'| > rho_2, so there is an interval of r in which x(r) stays in W and |x(r) - x| goes from rho_1 to rho_2. Hence rho_2 - rho_1 <= C L_lambda for all small lambda. As L_lambda tends to 0, this is a contradiction. QED

**Continuity.** The set of all (Z, x) with x in phi(Z) is closed, because a limit of vectors in D(z_i - x) is in D of the limit (as in the proof of existence) and the unit ball is compact. Also phi(Z) is in the convex hull of Z. So phi is continuous on every set of profiles on which it is single-valued: on the non-collinear profiles, and for odd n on all profiles, since GM is single-valued at collinear profiles for odd n.

## 5. The rule is not the geometric median

Let n >= 5, and let u_1, ..., u_n be unit vectors in a plane of R^d, of which no two are parallel. Identify the plane with the complex numbers, u_i = exp(i theta_i) with i^2 = -1 in the exponent, and let S_k = sum_j exp(i k theta_j).

**Lemma 4.** If S_1 = 0, then sum_i a_i u_i = (1/4) S_3 conj(S_2), where a_i = sum_j (u_i.u_j)^2.

*Proof.* We have (u_i.u_j)^2 = (1 + cos 2(theta_i - theta_j))/2. So the sum is (n/2) S_1 + (1/4)(S_3 conj(S_2) + conj(S_1) S_2). QED

Suppose that S_1 = 0, S_2 is not 0 and S_3 is not 0. Take the profile Z = (u_1, ..., u_n), which is not collinear: a line that contains all u_i contains their centroid 0, and then the u_i would be parallel. By (1), GM(Z) = {0}. At x = 0 the only possible vectors are p_i = u_i. For them chi > 0, and F(u) = eps chi S_3 conj(S_2)/4 is not 0. So 0 is not in phi(Z), and phi(Z) is not GM(Z).

**Lemma 5.** For every n >= 5 there are unit vectors u_1, ..., u_n in the plane, no two of them parallel, with S_1 = 0, S_2 != 0 and S_3 != 0.

*Proof.* Let n = 2m + b with b = 0 or 1. Take the m pairs exp(+-i theta_j) with c_j = cos theta_j, and also the vector 1 if b = 1. Since cos 2t = 2 cos^2 t - 1 and cos 3t = 4 cos^3 t - 3 cos t,

  S_1 = b + 2 sum c_j,  S_2 = b - 2m + 4 sum c_j^2,  and if S_1 = 0, then S_3 = 4b + 8 sum c_j^3.

Let E be the set of all (c_1, ..., c_m) in R^m with sum c_j = -b/2. Here m >= 2 if b = 1, and m >= 3 if b = 0. On E neither S_2 nor S_3 is constant. To see this, choose c_3, ..., c_m such that g = c_1 + c_2 is not 0 (if m = 2, then b = 1 and g = -1/2). With these values fixed, c_1^2 + c_2^2 = g^2 - 2 c_1 c_2 and c_1^3 + c_2^3 = g^3 - 3 g c_1 c_2, and the product c_1 c_2 is not constant for c_1 + c_2 = g. So the zeros of S_2 and of S_3 on E are nowhere dense. No two of the vectors are parallel if no c_j is 0, 1 or -1 and no c_i is equal to c_j or -c_j for i != j. Each of these finitely many equations holds on a proper affine subspace of E or on no point of E; for c_i = -c_j this is so because m >= 3 or b = 1. So there is a point of E in the open cube (-1, 1)^m (which meets E, for example in the point with all c_j = -b/(2m)) where all conditions hold. QED

This proves Theorem 1. For n = 5 one can take cos theta_1 = 1/4 and cos theta_2 = -3/4: then S_1 = 0, S_2 = -1/2 and S_3 = 3/4.

**Examples with whole numbers.** The five vectors

  (-7, -1, 0), (-7, 0, -1), (3, -4, 5), (4, 5, -3), (7, 0, -1)

of R^3 all have squared length 50, and their sum is 0. So the unit forces towards them balance at 0, and 0 is their geometric median. No two are parallel. The five sums over j of the numbers (u_i.u_j)^2, with these integer vectors in place of unit vectors, are 8680, 8506, 4250, 5704 and 8422, and with these weights the vectors add up to (-25782, 2840, -12790), which is not 0. So the rule phi does not choose 0 for this profile. (Here the vectors are not in one plane, so Lemma 4 does not apply, but the argument above uses only that the sum of the a_i u_i is not 0.) In the plane x + y + z = 0 the same is true of

  (-48, 23, 25), (-47, 15, 32), (8, 37, -45), (40, -43, 3), (47, -32, -15),

with squared length 3458 and the weighted sum (-302192448, -835445082, 1137637530). result.json has these and ten more profiles, with up to 12 agents, and verify.py checks them.

**Why n >= 5.** For three unit vectors with sum 0, and for four, all a_i are equal by symmetry (section 6), so that F(u) = 0. This is as it must be by the result of Brady and Chambers and by Theorem 2.

**How far apart.** For the small eps of Lemma 1 the two outcomes are very close. Section 5 of check_lemmas.py computes the outcome of (2) also for larger eps, for which we have not proved that it is unique.

## 6. Four agents

*Proof of Theorem 2.* Let phi be as in the theorem and Z a non-collinear profile of four points.

**Step A.** *Let x be a point, and let u_1, ..., u_4 be unit vectors with sum 0 such that u_i = (z_i - x)/|z_i - x| for every i with z_i != x. Then phi(Z) = {x}.*

Translate so that x = 0. From u_1 + u_2 = -(u_3 + u_4) we get |u_1 + u_2| = |u_3 + u_4|, so u_1.u_2 = u_3.u_4. In the same way u_1.u_3 = u_2.u_4 and u_1.u_4 = u_2.u_3. So each of the permutations (12)(34), (13)(24), (14)(23) of the indices keeps all products u_i.u_j. Hence for each such permutation s there is a linear isometry g_s of the span V of the u_i with g_s(u_i) = u_s(i). We extend it to R^d by the identity on the orthogonal complement of V.

The vectors u_i with z_i != 0 are not all parallel, since otherwise Z would be on a line through 0. Let R > 0. The profile Z_R = (R u_1, ..., R u_4) is not collinear, because its centroid is 0: a line that contains the four points would contain 0, and the u_i would all be parallel. So phi(Z_R) is a single point y. By neutrality y is fixed by the isometry that is the identity on V and -1 on the complement. So y is in V, say y = sum_i c_i u_i. By neutrality and anonymity y is also fixed by the three maps g_s. The group that consists of the identity and the three permutations takes each index to each index exactly once. So the mean of y and its three images, which is y, is

  sum_i c_i (u_1 + u_2 + u_3 + u_4)/4 = 0.

So phi(Z_R) = {0}. Now let R >= |z_i| for all i. Each z_i is on the segment from R u_i to 0. By MM, 0 is in phi(Z), and as Z is not collinear, phi(Z) = {0}.

**Step B.** Suppose that phi(Z) = {y} and GM(Z) is not {y}. We look for a contradiction. Translate so that y = 0. Let m be the number of agents with z_i != 0; number them first, and let v_i = z_i/|z_i| for i <= m. The v_i are not all parallel, because Z is not collinear. For every r > 0 the rule Z -> phi(rZ)/r has the same axioms and is single-valued at the same profiles. So we can scale, and we assume that the smallest of the numbers |z_1|, ..., |z_m| is 1. For 0 <= r_i <= 1 (i <= m) let Z_r be the profile of the points r_i v_i for i <= m and 0 for i > m. By MM,

  (6) phi(Z_r) = {0} for every r for which Z_r is not collinear.

We find r and a point x != 0 for which Z_r is not collinear and Step A gives phi(Z_r) = {x}. This contradicts (6).

*Case 1: two of the v_i are equal*, say v_1 = v_2 = a. Some other v_i is not parallel to a, say v_3. Let Z_r consist of a/2, a, v_3 and 0 (that is, r = (1/2, 1, 1) and r_4 = 0 if m = 4). This is not collinear. Let x = a/2. From x the directions to a and to 0 are a and -a. Let u be the direction from x to v_3. For agent 1, who is at x, take the vector -u. The four vectors have the sum 0, so Step A gives phi(Z_r) = {a/2}.

*Case 2: the v_i are different.* Since 0 is not in GM(Z), (1) shows that |v_1 + ... + v_m| > 4 - m. The left side is at most m, so m >= 3. By the same inequality 0 is not in GM(Z_r) for any r in (0, 1]^m. Let Omega be the set of the r in (0, 1]^m for which Z_r is not collinear.

Omega is connected and dense in (0, 1]^m. For m = 3, agent 4 is at 0, so a collinear Z_r would lie on a line through 0, against the v_i being not all parallel. So Omega = (0, 1]^3. For m = 4 let v_i and v_j be not parallel, and let l be the linear form on their span with l(r_i v_i) = l(r_j v_j) = 1. The line through r_i v_i and r_j v_j is the set of the points P of this span with l(P) = 1. So Z_r is collinear if and only if for both other indices k the vector v_k is in the span, say v_k = alpha_k v_i + beta_k v_j, and r_k l(v_k) = 1, that is,

  1/r_k = alpha_k/r_i + beta_k/r_j.

In the coordinates 1/r_1, ..., 1/r_4 these are no points, or the points of an affine subspace of dimension 2, in the convex set [1, infinity)^4. Two points outside such a subspace can be joined, inside the convex set, over a third point such that both segments avoid the subspace: the third point has to avoid two sets of dimension at most 3. So Omega is connected, and it is dense.

For r in Omega let g(r) be the point GM(Z_r). It is not 0 and depends continuously on r. The points r_k v_k are different from each other and from 0. If g(r) is none of them, then by (1) the unit vectors from g(r) to the four points of Z_r have the sum 0, and Step A gives phi(Z_r) = {g(r)}, a contradiction to (6). So g(r) = r_k v_k for some k <= m. Let sigma_k(r) be the sum of the unit vectors from r_k v_k to the other three points of Z_r. By (1), |sigma_k(r)| <= 1. If |sigma_k(r)| = 1, Step A with u_k = -sigma_k(r) gives phi(Z_r) = {r_k v_k}, a contradiction to (6). So |sigma_k(r)| < 1. Conversely, if |sigma_k(r)| < 1, then g(r) = r_k v_k by (1). So for every r in Omega there is exactly one k with |sigma_k(r)| < 1. For each k the set of these r is open in Omega. As Omega is connected, k is the same for all r in Omega. When r_k tends to 1 and the other r_i tend to 0, the other three points of Z_r tend to 0 and sigma_k(r) tends to -3 v_k. As Omega is dense, there are r in Omega with |sigma_k(r)| > 2, a contradiction. QED

GM itself has the three axioms (by (1), with the argument for MM in section 1), so Theorem 2 describes a rule that exists.

## 7. The line, and even numbers of agents

*Proof of Theorem 3.* (b) Let n be even, and suppose that phi is single-valued on all profiles. Let c be a point, e a unit vector, and let Z consist of n/2 agents at c - e and n/2 at c + e. The reflection that exchanges the two places, and all isometries that fix each point of the line through them, take Z to itself up to the names of the agents. So phi(Z) is a point of this line that is fixed by the reflection, which is c. By MM, phi(Z') = c for every profile Z' with n/2 agents on the segment from c - e to c and n/2 on the segment from c to c + e. So the profile with n/2 agents at 0 and n/2 at e has the outcome 0 (take c = 0) and the outcome e (take c = e). This is a contradiction.

(a) Let d = 1, let n be odd, and suppose that x = phi(Z) is not the median of Z. Then k >= (n + 1)/2 agents are strictly on one side of x, and by a reflection we may assume that it is the right side. Choose s > 0 such that these k agents are at x + s or farther to the right. By MM we can move them to x + s, and all other agents to x, and the outcome is still x. By a translation,

  (7) the profile with n - k agents at 0 and k at s has the outcome 0.

Now consider the profile with n - k agents at 0, 2k - n at s and n - k at 2s. Here 2k - n >= 1, and the numbers add up to n. The reflection with centre s takes the profile to itself up to names, so its outcome is s. By MM we can move the agents at 2s to s. So the profile with n - k agents at 0 and k at s has the outcome s, against (7). The median has the three axioms, since it is GM. QED

K. Yamaguchi, "May's theorem in a rectilinear spatial model", Social Choice and Welfare 65 (2025) 701-719, has the corresponding statements for the distance |x_1 - y_1| + ... + |x_d - y_d|: by its abstract the median for this distance is the only rule for odd n in every dimension, and there is no rule for even n.

## 8. The conjecture for set-valued rules

*Proof of Theorem 4.* The rule phi(Z) = {z_1, ..., z_n} is anonymous and neutral. If x = z_i is in phi(Z) and z'_i is on the segment from z_i to x, then z'_i = x. So x is in phi(Z'), and MM holds. Let Z consist of the corners of a regular n-gon with centre 0 in a plane of R^d. By (1) the geometric median is 0, and 0 is not in phi(Z). QED

## 9. What the proof uses

Besides the cited result for n = 3 and the standard facts on the geometric median in section 0, the proof uses the Brouwer degree, the implicit function theorem and the spectral theorem. No step rests on a computation. check_lemmas.py compares both sides of (3) to (5), of Lemmas 2, 4 and 5 and of the steps of sections 6 and 7 on examples, and computes outcomes of the rule from several starting points. Lemma 3 is tested only through its statement. Theorem 4 has no check by program.
