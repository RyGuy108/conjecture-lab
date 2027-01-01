# Proof: which consecutive-type systems preserve an increasing failure rate

The question for the first family of systems is that of F. K. Hwang and Y.-C. Yao, Probab. Engrg. Inform. Sci. 4 (1990) 57-71, L. Cui, A. G. Hawkes and A. Jalali, same journal 9 (1995) 217-225, and L. Cui, Statist. Probab. Lett. 59 (2002) 405-414. The second family is that of I. S. Triantafyllou and M. V. Koutras, IEEE Trans. Reliability 60 (2011) 315-322. The paper of 1995 was read in full. Of the other three only abstracts and a preview were read; STATEMENT.md has the details. Nothing below rests on any of them.

## 1. Definitions and results

**Systems.** Let 2 <= k <= n. A system has n parts, in a line or in a circle. At any time each part works or has failed.

- The *consecutive-k-out-of-n:F system* fails as soon as some k neighbouring parts have all failed.
- The *2-within-consecutive-k-out-of-n:F system* fails as soon as some k neighbouring parts contain two failed ones.

For k = 2 the two systems are the same. A *state* is a set of failed parts with which the system still works. N_i is the number of states with i failed parts, and d is the largest i with N_i > 0. A subset of a state is a state, so N_i > 0 exactly for 0 <= i <= d. One failed part is a state, as k >= 2, and the set of all parts is not, so 1 <= d <= n - 1. Let N_(d+1) = 0.

**Lives.** The parts have independent lives with the same law. Let S(t) = exp(-R(t)) be the chance that a part lives longer than t, with R(0) = 0 and R(t) in [0, infinity]. The life is *IFR* (it has an increasing failure rate) if R is convex. If the life has a density f, its failure rate is f/S = R', and IFR says that the failure rate does not decrease. A failed part stays failed, so the system lives longer than t if and only if the parts that have failed by the time t form a state. A system *preserves IFR* if its life is IFR whenever the life of its parts is IFR. The results are the same if only lives with a density are allowed, because every example of a loss below has parts with exponential lives.

**Theorem 1.** For all n >= k >= 2, in a line or in a circle, the consecutive-k-out-of-n:F system preserves IFR if and only if N_(d-1) <= d N_d.

That IFR is lost if N_(d-1) > d N_d is known: it is Theorem 2 in the paper of 1995 (p. 219), which takes it from the paper of 1990. That IFR is lost in no other case is Conjecture 5 in the paper of 1995 (p. 225). So the rule is due to its authors, and only the proof is given here. Corollary 3 treats all their conjectures.

For q >= 1 let

    G_q(x) = (x + k + 1)(x + k + 2) ... (x + k + q + 1) / ((x + 1)(x + 2) ... (x + q)).

**Theorem 2.** *Line.* Write n = qk + r with 0 <= r < k, and let x = k - 1 - r. The consecutive-k-out-of-n:F system preserves IFR exactly in these cases:

- q = 1 and r <= (k - 1)/2;
- q = 2 and G_2(x) <= x + 9k + 3;
- q = 3 and G_3(x) <= x + 16k + 4;
- (n, k) = (8, 2).

*Circle.* For n = k it does. For n > k write n = qk + s with 1 <= s <= k, and let x = k - s. It preserves IFR exactly in these cases:

- q = 1 and x^2 - (4k - 3)x + (k - 1)(k - 2) <= 0;
- q = 2 and G_2(x) <= 12k;
- q = 3 and G_3(x) <= 20k;
- n = 4k + 1 and k <= 12;
- (n, k) = (11, 2).

For q = 1, 2, 3 and fixed k the values r (or s) that are allowed form an interval that starts at r = 0 (or s = 1).

**Corollary 1.** The largest n for which the consecutive-k-out-of-n:F system preserves IFR is as follows.

- In a line: 8 for k = 2, and 3k + r for k >= 3, where r is the largest number with 0 <= r < k and G_3(k - 1 - r) <= 17k + 3 - r. This is 3k exactly for 3 <= k <= 14. For large k it is (4 - tau)k + O(1) = 3.0543...k + O(1), where tau = 0.9457... is the root of 12t^3 - 6t^2 - 4t - 1 between 0 and 1.
- In a circle: 11 for k = 2, 4k + 1 for 3 <= k <= 12, and 3k + s for k >= 13, where s is the largest number with 1 <= s <= k and G_3(k - s) <= 20k. For large k it is (4 - sigma)k + O(1) = 3.1835...k + O(1), where sigma = 0.8165... is the root of (1 + t)^4 = 20t^3 between 0 and 1.

**Theorem 3.** For all n >= k >= 2, in a line or in a circle, the 2-within-consecutive-k-out-of-n:F system preserves IFR if and only if N_(d-1) <= d N_d. In numbers:

- in a line, with n + k - 1 = kd + l and 0 <= l < k: if and only if (l + 1)(l + 2) ... (l + k) >= (l + d + 1)(l + d + 2) ... (l + d + k - 1);
- in a circle, with n = kd + l and 0 <= l < k: if and only if d = 1 or (l + 1)(l + 2) ... (l + k) >= (l + d)(l + d + 1) ... (l + d + k - 2).

If the parts have exponential lives, the failure rate of this system either increases for ever, or it first increases and then decreases.

**Corollary 2.** Let D be the largest d >= 1 with (k + d)(k + d + 1) ... (2k + d - 2) <= k(k + 1) ... (2k - 1). The largest n for which the 2-within-consecutive-k-out-of-n:F system preserves IFR is kD in a line and k(D + 2) - 1 in a circle, and D = log_2 k + O(1).

Examples: Corollary 1 gives 305 and 319 for k = 100, and 3054 and 3184 for k = 1000. Corollary 2 gives 8 and 11 for k = 2, 12 and 17 for k = 3, 50 and 69 for k = 10, 700 and 899 for k = 100.

**Corollary 3 (the five conjectures of 1995).** On p. 225 of their paper Cui, Hawkes and Jalali state five conjectures on the consecutive-k-out-of-n:F system. Let L(n,k) be this system in a line and C(n,k) the one in a circle, with n >= k >= 2. As in that paper, write n = kq + r for L(n,k) and n = kq - r for C(n,k), with 0 <= r < k. So q >= 1, and in a circle q = 1 only for n = k. Let q(k,r) be the least number such that IFR is lost for all q >= q(k,r).

1. *In a line, q(k,r) <= 4 for all k >= 3 and all r.* This is true. For r = 0 and every k >= 3 there is equality.
2. *In a circle, q(k,r) <= 6 for all k >= 3 and all r, and q(k,r) <= 4 for all k >= 13.* The first half is true, with equality exactly for 3 <= k <= 12 and r = k - 1. The second half is false for every k >= 13. For these k, q(k,r) = 5 if G_3(r) <= 20k, and this holds at least for r = k - 1; and q(k,r) <= 4 for all other r. So the second half is true with 5 in place of 4, and C(3k + 1, k) preserves IFR for every k.
3. *If L(kq_0 + r_0, k) loses IFR, so does L(kq + r, k) for all q >= q_0 and r >= r_0. If it preserves IFR, so does L(kq + r, k) for all q <= q_0 and r <= r_0.* This is true for all k >= 2.
4. *If C(kq_0 - r_0, k) loses IFR, so does C(kq - r, k) for all q >= q_0 and r <= r_0. If it preserves IFR, so does C(kq - r, k) for all q <= q_0 and r >= r_0.* This is true for all k >= 2, for all sizes kq - r >= k.
5. *IFR is lost if and only if Delta > 0, where Delta = N_(n-q-1) - (n - q) N_(n-q).* This is true for all k >= 2, in a line and in a circle.

The smallest system that contradicts the second half of 2 is C(40,13). In 1 and 2 the case k = 2 has to be left out, as the authors do: L(8,2) has q = 4 and C(11,2) has q = 6, and both preserve IFR.

## 2. Reduction to one function of one variable

This step is known; see the criterion in J. Navarro, Y. del Aguila, M. A. Sordo and A. Suarez-Llorens, Appl. Stoch. Models Bus. Ind. (2013), doi:10.1002/asmb.1985. Here is the proof. Let

    h(p) = sum_{i=0}^{d} N_i p^(n-i) (1 - p)^i

be the chance that the system works if each part works with probability p, independently of the others. Then h(0) = 0, as d < n, h(1) = 1, and h(p) > 0 for p > 0. For u >= 0 let H(u) = -log h(e^(-u)), and H(infinity) = infinity. At the time t each part works with probability exp(-R(t)), so the system lives longer than t with probability exp(-H(R(t))). Put

    eta(p) = p h'(p)/h(p),    so that H'(u) = eta(e^(-u)).

The function h does not decrease (formula (2) below shows h' >= 0), so H does not decrease.

*The system preserves IFR if and only if H is convex.* If H is convex and R is convex, then H(R(.)) is convex, because H does not decrease. Conversely, R(t) = t is the exponential life. It is IFR, and the system then has the function H itself.

So the system preserves IFR if and only if eta(p) does not increase in p. We use z = (1 - p)/p instead of p. It runs through (0, infinity), and it increases with u, since z = e^u - 1. So the condition is that eta does not decrease as a function of z. If the parts are exponential with rate a, the failure rate of the system at the time t is a times eta at z = e^(at) - 1.

## 3. Critical parts

A working part is *critical* in a state if the system fails when this part fails too. Let b_i be the mean number of critical parts in a uniformly random state with i failed parts, 0 <= i <= d.

Take the pairs (state with i failed parts, working part that is not critical). Letting the part fail gives a state with i + 1 failed parts and one of its failed parts, and every such pair arises exactly once. There are (n - i - b_i) N_i pairs of the first kind and (i + 1) N_(i+1) of the second, so

    b_i = n - i - (i + 1) N_(i+1)/N_i,    in particular b_d = n - d.                    (1)

Differentiate h term by term. The derivative of (1 - p)^i in the term with i failed parts, multiplied by p, gives -i N_i p^(n-i+1) (1 - p)^(i-1), which goes with the term i - 1. So by (1)

    p h'(p) = sum_i [(n - i) N_i - (i + 1) N_(i+1)] p^(n-i) (1 - p)^i = sum_i b_i N_i p^(n-i) (1 - p)^i.    (2)

As b_i >= 0, h' >= 0. Division by p^n gives eta = C/M with M(z) = sum_i N_i z^i and C(z) = sum_i b_i N_i z^i. Hence eta' = (C'M - CM')/M^2 as a function of z, and

    C'(z)M(z) - C(z)M'(z) = sum_{i < j} (j - i)(b_j - b_i) N_i N_j z^(i+j-1).                    (3)

Indeed, the left side is the sum of (j - i) b_j N_i N_j z^(i+j-1) over all ordered pairs (i, j), and the pairs (i, j) and (j, i) together give the term on the right.

**Lemma 1.** (a) If b_0 <= b_1 <= ... <= b_d, the system preserves IFR. (b) If b_(d-1) > b_d, it does not. (c) b_(d-1) <= b_d if and only if N_(d-1) <= d N_d.

*Proof.* (a) All terms of (3) are >= 0 for z > 0. (b) The highest power of z in (3) is z^(2d-2), and it comes only from i = d - 1, j = d, with the coefficient (b_d - b_(d-1)) N_(d-1) N_d < 0. So eta decreases for large z. (c) By (1), b_(d-1) = n - d + 1 - d N_d/N_(d-1), and b_d = n - d. QED

So Theorem 1 and the first part of Theorem 3 follow if we show, for these systems: *if b_(d-1) <= b_d, then b_0 <= b_1 <= ... <= b_d.* Sections 4 to 9 do this for the consecutive-k-out-of-n:F system, and section 11 for the other one.

## 4. The consecutive-k-out-of-n:F system and compositions

Let a_M(v) be the number of compositions of v into M parts from {1, ..., k}, that is, of sequences (f_1, ..., f_M) of such numbers with sum v. Let a_M(v) = 0 for v < 0. So a_M(v) > 0 if and only if M <= v <= kM (for M >= 1). For m >= 1 and v with a_(m+1)(v) > 0, let pi_m(v) be the chance that f_0 + f_1 >= k + 1 for a uniformly random composition f_0 + ... + f_m = v into m + 1 such parts. The order of the parts does not matter for this law, so any other two parts could be taken in place of f_0 and f_1.

**Lemma 2.** Put c = 0 and v = n + 1 for a line, and c = 1 and v = n for a circle with n > k. For a state with i failed parts let m = n - i - c. Then

    b_i = (m + c) pi_m(v).

As i runs from d down to 0, m runs through all numbers with m + 1 <= v <= k(m + 1), that is, from the least such number up to v - 1.

*Proof.* *Line.* There are m = n - i working parts, and m >= 1. Let g_0, ..., g_m >= 0 be the numbers of failed parts before the first working part, between consecutive working parts, and after the last one. The system works if and only if all g_j <= k - 1. So with f_j = g_j + 1 the states with i failed parts correspond to the compositions of (n - m) + (m + 1) = n + 1 into m + 1 parts from {1, ..., k}. If the working part between g_(j-1) and g_j fails, a run of g_(j-1) + g_j + 1 failed parts arises. So this part is critical if and only if f_(j-1) + f_j >= k + 1. There are m such places j, each with the probability pi_m(n + 1).

*Circle, n > k.* There are m + 1 = n - i working parts. If there is only one, the other n - 1 >= k parts form a run, and the system has failed. So m >= 1. Choose a state with i failed parts and then one of its working parts w, both uniformly. Let g_0, ..., g_m be the numbers of failed parts in the gaps between consecutive working parts, read around the circle from w. With f_j = g_j + 1 this is a composition of n into m + 1 parts from {1, ..., k}. The pairs (state, w) correspond to the pairs (place of w, composition), so the composition is uniformly random. The gaps next to w are g_0 and g_m, and w is critical if and only if g_0 + g_m + 1 >= k, that is f_0 + f_m >= k + 1. (For m = 1 these are the two gaps of the circle, f_0 + f_1 = n >= k + 1, and both working parts are critical: if w fails, only one part works.) So w is critical with the probability pi_m(n), and b_i is m + 1 times this.

*The range.* States with i failed parts exist if and only if a_(m+1)(v) > 0. QED

*The circle with n = k.* The system fails only when all parts have failed. So d = k - 1, b_i = 0 for i < k - 1 and b_(k-1) = 1. By Lemma 1 it preserves IFR, and N_(d-1) <= d N_d. This is the claim of Theorems 1 and 2 for n = k. From now on we leave this case aside.

So v > k in all other cases. For v >= 1 write

    v = qk + s with 1 <= s <= k,    x = k - s,    so v = (q + 1)k - x and 0 <= x <= k - 1.

For v > k we have q >= 1. The least m with v <= k(m + 1) is q, and it belongs to i = d. As b_d = n - d = q + c, Lemma 2 gives pi_q(v) = 1. If v > k, then v >= q + 2, so m = q + 1 is in the range too, and belongs to i = d - 1. (For v >= q + 2: qk + s >= 2q + 1 >= q + 2.)

For c = 0 or 1 call v > k *good* if

    (q + 1 + c) pi_(q+1)(v) <= q + c.

This is b_(d-1) <= b_d. Good for c = 0 implies good for c = 1, because (q + c)/(q + 1 + c) increases with c. With Lemma 2, what we have to show is this:

**Proposition.** Let v > k be good for c. Then (m + c) pi_m(v) does not increase with m, for q <= m <= v - 1.

## 5. A recursion from v - k to v

For m >= 1 and every v >= 1 with a_(m+1)(v) > 0, also if v <= k,

    m a_(m+1)(v) (1 - pi_m(v)) = (v - m) a_m(v),                    (4)
    m a_(m+1)(v) pi_m(v) = (m(k + 1) + k - v) a_m(v - k).                    (5)

*Proof.* The left side of (4) counts the pairs (composition of v into m + 1 parts, place j in {1, ..., m}) with f_(j-1) + f_j <= k. Replace these two parts by their sum g. This gives a composition of v into m parts with one marked part g, and g comes from g - 1 pairs. The sum of g - 1 over the m parts of a composition of v is v - m.

The left side of (5) counts the pairs with f_(j-1) + f_j >= k + 1. Replace the two parts by h = f_(j-1) + f_j - k, which is in {1, ..., k}. This gives a composition of v - k into m parts with one marked part h. There are k + 1 - h pairs of numbers from {1, ..., k} with the sum h + k. The sum of k + 1 - h over the m parts of a composition of v - k is m(k + 1) - (v - k). If v <= k, both sides of (5) are 0. QED

If m > v - k, then a_m(v - k) = 0, so pi_m(v) = 0 by (5).

Now let q <= m <= v - k - 1, and put

    A = v - m,    B = m(k + 1) + k - v,    K_m = (A - 1)B / ((A - k)(B + k + 1)),    F_m = K_m (1 - pi_m(v - k)).

(A, B, K_m and F_m depend on v; if we need this, we say for which v.) Since v - k <= mk we have B >= m >= 1, and A - k = v - k - m >= 1. Also m + 1 <= v - k <= mk, so a_m(v - k), a_(m+1)(v - k), a_(m+1)(v) and a_(m+2)(v) are positive, and pi_m(v - k) is defined. By (5), pi_m(v) > 0 and pi_(m+1)(v) > 0. Going from m to m + 1 changes A to A - 1 and B to B + k + 1. We divide (4) by (5), both for m + 1 and v, then use (5) for m and v, and then (4) for m and v - k:

    1/pi_(m+1)(v) - 1 = (A - 1) a_(m+1)(v) / ((B + k + 1) a_(m+1)(v - k)),
    a_(m+1)(v) = B a_m(v - k) / (m pi_m(v)),
    a_m(v - k) / a_(m+1)(v - k) = m (1 - pi_m(v - k)) / (A - k).

Together, 1/pi_(m+1)(v) - 1 = F_m/pi_m(v), that is

    pi_(m+1)(v) = pi_m(v) / (pi_m(v) + F_m)    for q <= m <= v - k - 1.                    (6)

The step (m + 1 + c) pi_(m+1)(v) <= (m + c) pi_m(v) of the Proposition is trivial for m >= v - k, because then pi_(m+1)(v) = 0. For q <= m <= v - k - 1 it is, by (6), the same as

    pi_m(v) + F_m >= 1 + 1/(m + c).                    (7)

If q <= v - k - 1, then v is good if and only if (7) holds for m = q. As pi_q(v) = 1, this says F_q >= 1/(q + c).

## 6. The factor K_m

**Lemma 3.** Let v > k and q <= m <= v - k - 1.

- (a) K_m does not decrease with m.
- (b) K_m >= 1 if and only if 2v <= (k + 1)(m + 1) + k - 1.                    (8)
- (c) If q >= 2, then q <= v - k - 1 and K_q <= 1.

*Proof.* (a) K_m = (1 + (k - 1)/(A - k)) (1 - (k + 1)/(B + k + 1)). As m grows, A - k > 0 falls and B > 0 grows, so both factors are positive and do not decrease.

(b) (A - 1)B - (A - k)(B + k + 1) = (k - 1)B + k(k + 1) - (k + 1)A. As A + B = k(m + 1), this is (k - 1)k(m + 1) + k(k + 1) - 2kA, which is k times (k - 1)(m + 1) + (k + 1) - 2(v - m) = (k + 1)(m + 1) + k - 1 - 2v. The same computation shows that K_m > 1 if and only if 2v < (k + 1)(m + 1) + k - 1.

(c) First, v - k - 1 - q = (q - 1)k + s - 1 - q >= 2(q - 1) - q = q - 2 >= 0. If K_q > 1, then 2qk + 2s < (k + 1)(q + 1) + k - 1 = qk + 2k + q, that is (q - 2)k + 2s < q. But the left side is at least 2 if q = 2, and at least 2(q - 2) + 2 = 2q - 2 >= q if q >= 3. QED

## 7. Two lemmas on going from one case to the next

**Lemma 4.** Let v > k, q <= m and m + 2 <= v - k. Suppose that (7) holds for v and m, and that (m + 1 + c) pi_(m+1)(v - k) <= (m + c) pi_m(v - k). Then (7) holds for v and m + 1, if one of these two conditions is true:

- (i) K_(m+1) >= 1;
- (ii) m = q and K_(q+1) (1 + 1/K_q) >= 2.

*Proof.* As m + 2 <= v - k, all quantities for m and for m + 1 are defined. Put e = m + c >= 1 and W = e(1 - pi_m(v - k)) >= 0. Then e F_m = K_m W, and by the second assumption

    (e + 1) F_(m+1) = K_(m+1) (e + 1 - (e + 1) pi_(m+1)(v - k)) >= K_(m+1) (e + 1 - e pi_m(v - k)) = K_(m+1) (1 + W).

*Claim: K_(m+1) (1 + W) >= 1 + e F_m = 1 + K_m W.* In case (i) this holds because K_(m+1) >= 1 and K_(m+1) >= K_m. In case (ii) pi_q(v) = 1, so (7) for m = q says e F_q >= 1, that is K_q W >= 1. By Lemma 3 (a), K_(q+1) - K_q >= 0, so (K_(q+1) - K_q) W >= (K_(q+1) - K_q)/K_q = K_(q+1)/K_q - 1, and this is at least 1 - K_(q+1) by (ii). This is the claim.

Let T = pi_m(v) + F_m. By (7), T >= (e + 1)/e. By (6), pi_(m+1)(v) = pi_m(v)/T = 1 - F_m/T >= 1 - e F_m/(e + 1). With the claim,

    pi_(m+1)(v) + F_(m+1) >= 1 - e F_m/(e + 1) + (1 + e F_m)/(e + 1) = 1 + 1/(e + 1). QED

**Lemma 5.** If q >= 2 and v is good for c, then v - k is good for c.

*Proof.* By Lemma 3 (c), q <= v - k - 1 and K_q <= 1. As v is good, 1/(q + c) <= F_q = K_q (1 - pi_q(v - k)) <= 1 - pi_q(v - k). So (q + c) pi_q(v - k) <= q + c - 1. As v - k = (q - 1)k + s, this says that v - k is good. QED

## 8. The list of good numbers

**Lemma 6.** Let v = qk + s > k and x = k - s. Then v is good if and only if

    c = 0:    G_q(x) <= x + (q + 1)^2 k + q + 1,                    (9)
    c = 1:    G_q(x) <= (q + 1)(q + 2)k.                    (10)

*Proof.* Good means (q + c)(1 - pi_(q+1)(v)) >= pi_(q+1)(v). Multiply by (q + 1) a_(q+2)(v) > 0 and use (4) and (5) for m = q + 1. With v = (q + 1)k - x we have v - m = (q + 1)(k - 1) - x and m(k + 1) + k - v = x + k + q + 1. So good means

    (q + c) ((q + 1)(k - 1) - x) a_(q+1)(v) >= (x + k + q + 1) a_(q+1)(v - k).

A composition into q + 1 parts is written as (k - e_0, ..., k - e_q) with 0 <= e_j <= k - 1. For v the e_j add up to x <= k - 1, so a_(q+1)(v) is the binomial coefficient C(x + q, q). For v - k they add up to x + k < 2k. Of the C(x + k + q, q) sequences of numbers e_j >= 0 with this sum we have to leave out those with some e_j >= k. There is at most one such j in a sequence, and for each j there are C(x + q, q) of them. So a_(q+1)(v - k) = C(x + k + q, q) - (q + 1) C(x + q, q). Now divide by C(x + q, q) and note that (x + k + q + 1) C(x + k + q, q)/C(x + q, q) = G_q(x). So v is good if and only if

    G_q(x) <= (q + c)((q + 1)(k - 1) - x) + (q + 1)(x + k + q + 1).

For c = 0 the right side is x + (q + 1)^2 k + q + 1, and for c = 1 it is (q + 1)(q + 2)k. QED

*G_q falls strictly on [0, k - 1].* The logarithmic derivative of G_q is

    1/(x + k + q + 1) - sum_{j=1}^{q} k/((x + j)(x + k + j)) < (1/(x + k + q + 1)) (1 - sum_{j=1}^{q} k/(x + j)) <= 0,

because already k/(x + 1) >= 1. The right side of (9) grows with x, and that of (10) does not depend on x. So for fixed q and k, if x satisfies (9) or (10), then so does every larger x <= k - 1. In other words, the good s form an interval 1, ..., s_q, or there are none.

*q = 1, 2, 3: s = 1 is good.* For s = 1, that is x = k - 1,

    G_1 = 2(2k + 1) <= 5k + 1,    G_2 = 4(2k + 1) <= 10k + 2,    G_3 = 4(2k + 1)(2k + 3)/(k + 2) = 16k + 12/(k + 2) <= 17k + 3,

and the numbers on the right are the right sides of (9). So s = 1 is good for c = 0, and then also for c = 1.

*q = 1.* Multiply by x + 1. Then (9) is (x + k + 1)(x + k + 2) <= (x + 1)(x + 4k + 2), which is k^2 - k <= 2kx, or x >= (k - 1)/2. And (10) is (x + k + 1)(x + k + 2) <= 6k(x + 1), which is x^2 - (4k - 3)x + (k - 1)(k - 2) <= 0.

*q = 4.* For s = 1, G_4(k - 1) = 8(2k + 1)(2k + 3)/(k + 3). For c = 0 the condition is G_4 <= 26k + 4, which is (k - 1)(k - 2) <= 0, so k = 2. For c = 1 it is G_4 <= 30k, which is (k - 1)(k - 12) <= 0, so k <= 12. For s = 2, x = k - 2,

    G_4(k - 2) = 4(4k^2 - 1)(2k + 3)/((k - 1)(k + 2)) > 30k,

because (32k^3 + 48k^2 - 8k - 12) - 30k(k^2 + k - 2) = 2k^3 + 18k^2 + 52k - 12 > 0. So s = 2 is not good for c = 1, hence not for c = 0 either, and no larger s is good.

*q = 5.* By Lemma 5 and the case q = 4, only s = 1 is possible, with k = 2 for c = 0 and k <= 12 for c = 1. We have G_5(k - 1) = 8(2k + 1)(2k + 3)(2k + 5)/((k + 3)(k + 4)). For c = 1 the condition G_5 <= 42k is 22k^3 - 6k^2 - 136k + 120 = (k - 1)(k - 2)(22k + 60) <= 0, so k = 2. For c = 0 and k = 2 the condition is 84 <= 79, which is false.

*q >= 6.* For q = 6, by Lemma 5, only c = 1, k = 2, s = 1 is possible, and there G_6(1) = 120 > 112. So nothing is good for q = 6, and by Lemma 5 nothing is good for q > 6.

So these are all good v: those with q = 1, 2, 3 and (9) or (10); for c = 0 also v = 9 with k = 2; for c = 1 also v = 4k + 1 with k <= 12, and v = 11 with k = 2.

## 9. Proof of the Proposition and of Theorems 1 and 2

*Proof of the Proposition.* We use induction on q. For 1 <= v <= k, that is q = 0, let us note that pi_m(v) = 0 for all m >= 1 in its range, because f_0 + f_1 <= v <= k. So (m + c) pi_m(v) does not increase with m >= 1 in this case either.

Let q >= 1, let v = qk + s be good, and suppose that the Proposition holds for smaller q. If q >= 2, then v - k is good by Lemma 5. So in all cases (m + c) pi_m(v - k) does not increase with m >= 1, over its whole range. By section 5 we have to show (7) for all m with q <= m <= v - k - 1. If there is no such m (this happens only for q = 1, s = 1), we are done. Otherwise (7) holds for m = q, because v is good. By Lemma 4 it remains to show that (i) or (ii) holds for all m with q <= m and m + 2 <= v - k. By (8), condition (i) is

    2v <= (k + 1)(m + 2) + k - 1,

and if this holds for some m, it holds for all larger m.

- *q = 1.* For m = 1 the right side is 4k + 2, and 2v = 2k + 2s <= 4k. So (i) holds for all m.
- *q = 2.* For m = 2 the right side is 5k + 3, and 2v = 4k + 2s. So (i) holds for all m if s <= (k + 3)/2. Suppose that s > (k + 3)/2. Then 0 <= x < x_0 with x_0 = (k - 3)/2, so k >= 4, and

        G_2(x) > G_2(x_0) = 3(9k^2 - 1)/(2(k - 1)) > 27(k + 1)/2 > 12k.

    So v is not good for c = 1, hence not for c = 0 either, a contradiction.
- *q = 3, m >= 4.* For m = 4 the right side is 7k + 5, and 2v = 6k + 2s. As v - k is good, s <= (k + 3)/2 by the case q = 2, so (i) holds.
- *q = 3, m = 3.* We show (ii). Here K_3 = (3k + s - 4)(k + 3 - s)/((2k + s - 3)(2k + 4 - s)) and K_4 = (3k + s - 5)(2k + 4 - s)/((2k + s - 4)(3k + 5 - s)). Write s = 1 + u and k = 1 + u + w with u, w >= 0 and u + w >= 1. Then K_4(1 + K_3) - 2K_3 is a quotient with the denominator (3u + 2w)(u + 2w + 5)(2u + 3w + 7)(3u + 2w - 1) > 0 and the numerator

        12u^4 + 33u^3 w + 38u^2 w^2 + 23u w^3 + 6w^4 + 21u^3 + 68u^2 w + 80u w^2 + 31w^3 + 42u^2 + 102uw + 56w^2 + 33u + 31w > 0.    (11)

    Division by K_3 > 0 gives (ii).
- *q = 4.* By section 8, s = 1, so v = 4k + 1. For m = 5 the right side of (i) is 8k + 6, and 2v = 8k + 2. So (i) holds for m >= 5. For m = 4 we show (ii). Here K_4 = 2(k + 3)/(3(k + 2)) and K_5 = (4k - 5)(2k + 4)/((3k - 4)(3k + 5)), so 1 + 1/K_4 = (5k + 12)/(2(k + 3)). Condition (ii) is (4k - 5)(k + 2)(5k + 12) >= 2(3k - 4)(3k + 5)(k + 3), and the difference of the two sides is 2k^3 + 3k^2 + 8k > 0.
- *q = 5.* By section 8, c = 1, k = 2 and v = 11. For m = 5 the right side of (i) is 22 = 2v. So (i) holds for all m.
- *q >= 6.* There is no good v. QED

*Proof of Theorem 1.* The circle with n = k was treated in section 4. In all other cases let v and c be as in Lemma 2. If N_(d-1) > d N_d, the system does not preserve IFR by Lemma 1 (b), (c). If N_(d-1) <= d N_d, then b_(d-1) <= b_d by Lemma 1 (c), so v is good for c. By the Proposition and Lemma 2, b_0 <= b_1 <= ... <= b_d, and by Lemma 1 (a) the system preserves IFR. QED

*Proof of Theorem 2.* By the proof of Theorem 1, the system preserves IFR if and only if v is good for c. The good v are listed at the end of section 8. In a line v = n + 1 = qk + (r + 1), so s = r + 1 and x = k - 1 - r. The right side of (9) is x + 4k + 2, x + 9k + 3 and x + 16k + 4 for q = 1, 2, 3, and for q = 1 the condition x >= (k - 1)/2 is r <= (k - 1)/2. The case v = 9, k = 2 is n = 8. In a circle v = n. The right side of (10) is 6k, 12k and 20k. The statement on intervals is in section 8. QED

## 10. Proof of Corollary 1

By Theorem 2, n = 3k (line, q = 3, r = 0) and n = 3k + 1 (circle, q = 3, s = 1) always preserve IFR. So the largest n has q >= 3, and Theorem 2 gives the formulas: in a line there is a case with q >= 4 only for k = 2, and it is n = 8; in a circle there are such cases only for k <= 12, and they are 4k + 1, and 11 for k = 2. In a line with q = 3 the condition is G_3(k - 1 - r) <= (k - 1 - r) + 16k + 4 = 17k + 3 - r.

*When is it 3k?* As the allowed r form an interval, this is so if and only if r = 1 is not allowed. For r = 1, G_3(k - 2) = 4(4k^2 - 1)/(k - 1), and G_3(k - 2) <= 17k + 2 is k^2 - 15k + 2 >= 0. For k >= 3 this holds if and only if k >= 15.

*Large k.* For 0 < t <= 1 let f(t) = (1 + t)^4/t^3. Its logarithmic derivative is 4/(1 + t) - 3/t = (t - 3)/(t(1 + t)) < 0. So f falls strictly from infinity to f(1) = 16.

In a line, x = k - 1 - r is allowed if and only if E(x) = (x + 16k + 4)(x + 1)(x + 2)(x + 3) - (x + k + 1)(x + k + 2)(x + k + 3)(x + k + 4) >= 0. For x = tk this is k^4 P(t) + O(k^3), uniformly for t in [0, 1], where P(t) = t^4 + 16t^3 - (1 + t)^4 = 12t^3 - 6t^2 - 4t - 1. For t > 0, P(t) = t^3 (t + 16 - f(t)). Here t + 16 - f(t) grows strictly, with a derivative of at least 1. It is negative for small t and equal to 1 for t = 1. So P has exactly one root tau in (0, 1), and P'(tau) >= tau^3 > 0. Here the constant in O(k^3) does not depend on t. For a constant L > 0 we have k^4 P(tau + L/k) = L P'(tau) k^3 + O(k^2), and the same with -L for L. So if L is chosen large enough, E(tau k + L) > 0 > E(tau k - L) for all large k. As the allowed x are those from some number on, the least allowed x is tau k + O(1), and the largest n is 3k + r = 4k - 1 - x = (4 - tau)k + O(1).

In a circle, x = k - s is allowed if and only if 20k(x + 1)(x + 2)(x + 3) - (x + k + 1) ... (x + k + 4) >= 0, which is k^4 t^3 (20 - f(t)) + O(k^3) for x = tk. As f(1) = 16 < 20, f takes the value 20 at exactly one point sigma in (0, 1), and f'(sigma) < 0. In the same way the least allowed x is sigma k + O(1), and the largest n is 4k - x = (4 - sigma)k + O(1). QED

## 10a. Proof of Corollary 3

In this section q and r are those of Corollary 3.

*The change of notation.* In a line v = n + 1 = qk + (r + 1). So the q of section 4 is the same q, and x = k - 1 - r. In a circle with n > k, v = n = (q - 1)k + (k - r) with 1 <= k - r <= k. So the q of section 4 is q - 1 >= 1, and x = r. By section 4, b_d = n - d is then equal to q in both cases. For the circle with n = k we have q = 1, r = 0 and d = k - 1 = n - q. So d = n - q always: q is the least number of working parts with which the system can still work.

*Conjecture 5.* As d = n - q, Delta = N_(d-1) - d N_d. So Delta > 0 says that N_(d-1) > d N_d, and the conjecture is Theorem 1.

*Conjecture 1.* By Theorem 2 a line with q >= 4 preserves IFR only for (n, k) = (8, 2). So q(k,r) <= 4 for k >= 3. By Corollary 1 or section 8 (s = 1 is good for q = 3) the line with n = 3k preserves IFR, so q(k,0) >= 4.

*Conjecture 2.* We read Theorem 2 for a circle with q - 1 in place of q and with x = r. For q >= 6 only (11, 2) preserves IFR. For q = 5 only the sizes n = 4k + 1 = 5k - (k - 1) with k <= 12 do. For q = 4 those with G_3(r) <= 20k do. Let k >= 3. The first statement gives q(k,r) <= 6. The second one gives q(k,r) = 6 if k <= 12 and r = k - 1, and q(k,r) <= 5 in all other cases. Now let k >= 13. Then q(k,r) <= 5 for all r, and the third statement says that q(k,r) = 5 if G_3(r) <= 20k and q(k,r) <= 4 if not. For r = k - 1, section 8 gives

    G_3(k - 1) = 4(2k + 1)(2k + 3)/(k + 2) = 16k + 12/(k + 2) <= 20k

for every k >= 2. So C(4k - (k - 1), k) = C(3k + 1, k) preserves IFR for every k >= 2, and q(k, k - 1) = 5 for every k >= 13.

*How often the second half of conjecture 2 fails.* As G_3 falls, the r with G_3(r) <= 20k are those from some number on. By section 10 this number is sigma k + O(1) with sigma = 0.8165.... So for large k the bound 4 fails for (1 - sigma)k + O(1) = 0.1835...k + O(1) of the k values of r. For k = 13 it fails for r = 10, 11 and 12, that is, for n = 42, 41 and 40, because G_3(9) = 271.8... > 260 = 20k and G_3(10) = 245.4... < 260. This also shows that C(40,13) is the smallest example: for k >= 14, q = 4 means n >= 3k + 1 >= 43.

*Conjectures 3 and 4.* In each of them the two sentences say the same, because one is the contrapositive of the other. So let the system with q_0 and r_0 preserve IFR, and take a system with q <= q_0 and with r <= r_0 in a line, r >= r_0 in a circle. By section 9 a system other than the circle with n = k preserves IFR if and only if its number v is good. We go in two steps.

- *From q_0 to q, with r_0 kept.* This lowers v by k a number of times. Lemma 5 allows each step as long as the q of section 4 is at least 2 before the step. So we reach every q >= 1 in a line, and every q >= 2 in a circle.
- *From r_0 to r, with q kept.* In a line x = k - 1 - r does not become smaller, and in a circle x = r does not become smaller. By section 8, if x satisfies (9) or (10), so does every larger x <= k - 1. So the system with q and r preserves IFR.

In a circle q = 1 is left. There only r = 0 gives a system, as n >= k, and C(k,k) preserves IFR by section 4. QED

## 11. The 2-within-consecutive-k-out-of-n:F system

Let c = k - 1 >= 1 in this section. (It has nothing to do with the c of the sections before.) By (1), b_i = n - i - g_i with g_i = (i + 1) N_(i+1)/N_i.

*The numbers N_i.* In a line, a set of failed parts is a state if and only if any two of them are at a distance of at least k. Taking out c parts behind each failed part but the last gives N_i = C(n - (i - 1)c, i) = C(w - ci, i) with w = n + c, as long as w - ci >= i, and N_i = 0 otherwise. In a circle, for i >= 2, the i gaps between consecutive failed parts, each counted with one of its ends, are at least k and add up to n. The pairs (state, one of its failed parts) correspond to the pairs (place, composition of n into i parts >= k), so N_i = (n/i) C(n - ci - 1, i - 1) if n >= ki, and N_i = 0 otherwise. This also gives N_1 = n. So d is the integer part of w/k in a line and of n/k in a circle.

*The numbers g_i.* Let z = w - ki, y = w - ci = z + i in a line, and z = n - ki, y = n - ci = z + i in a circle. We have N_(i+1) > 0 if and only if z >= k. In this case, cancelling factorials gives

    line, 0 <= i < d:      g_i = z(z - 1) ... (z - c) / (y(y - 1) ... (y - c + 1)),                    (12)
    circle, 1 <= i < d:    g_i = z(z - 1) ... (z - c) / ((y - 1)(y - 2) ... (y - c)).                    (13)

Indeed, in a line (i + 1) C(y - c, i + 1)/C(y, i) = [z!/(z - c - 1)!] [(y - c)!/y!]. In a circle it is i C(y - c - 1, i)/C(y - 1, i - 1) = [z!/(z - c - 1)!] [(y - c - 1)!/(y - 1)!]. Both numerators have k = c + 1 factors and both denominators c. In a circle g_0 = n. In both cases g_d = 0.

**Lemma 7.** Let g(i) be the right side of (12) for real i >= 0, or of (13) for real i >= 1, with z and y as above, as long as z > c, and let g(i) = 0 if z <= c. Then g is convex and does not increase.

*Proof.* Let z > c. Put s_j = 1/(z - j) for j = 0, ..., c. Put t_j = 1/(y - j) in a line and t_j = 1/(y - 1 - j) in a circle, for j = 0, ..., c - 1. In a line y >= z, and in a circle y >= z + 1. So 0 < t_j <= s_j for j = 0, ..., c - 1. Let S1 and S2 be the sums of s_j and s_j^2 over the k values of j, and T1 and T2 the sums of t_j and t_j^2 over the c values of j. As functions of i, z has the slope -k and y the slope -c. So

    (log g)' = -k S1 + c T1,    (log g)'' = -k^2 S2 + c^2 T2,                    (14)
    g''/g = E,    E = (k S1 - c T1)^2 - k^2 S2 + c^2 T2.                    (15)

As S1 >= T1 + s_c and s_c >= s_j >= t_j, we have k S1 - c T1 - c t_j >= k T1 + k s_c - c T1 - c s_c = T1 + s_c > 0. In particular (log g)' < 0. For fixed s_j, look at E as a function of the numbers t_j in the box 0 < t_j <= s_j. Its derivative with respect to t_j is -2c(k S1 - c T1 - c t_j) < 0. So E is least for t_j = s_j, j = 0, ..., c - 1. There, with s = s_c, S1 = T1 + s and S2 = T2 + s^2, so

    E = (T1 + ks)^2 - k^2 T2 - k^2 s^2 + c^2 T2 = T1^2 + 2ks T1 - (2k - 1) T2 >= T1^2 + s T1 > 0,

because k^2 - c^2 = 2k - 1, and T2 <= s T1 as all s_j <= s. So g is positive, falling and convex as long as z > c. For z -> c, g tends to 0, because of the factor z - c in the numerator; the factors of the denominator stay at least 1. A convex function that does not increase and reaches 0 stays convex if it is continued by 0. QED

**Lemma 8.** In a line, b_(i+1) - b_i does not increase with i for 0 <= i <= d - 1. In a circle, this holds for 1 <= i <= d - 1, and b_1 >= b_0 = 0.

*Proof.* We have b_(i+1) - b_i = g_i - g_(i+1) - 1. At the integers from 0 (line) or 1 (circle) to d, g_i is the value g(i) of Lemma 7: for i < d we have z >= k > c, and for i = d we have z < k, so z <= c. As g is convex, g_i - g_(i+1) does not increase. In a circle b_0 = n - n = 0. QED

*Proof of Theorem 3.* By Lemma 8 the sequence b_0, ..., b_d first does not decrease and then does not increase, and it is nondecreasing if and only if b_(d-1) <= b_d. (In a circle with d = 1 both are true.) So Lemma 1 gives the first statement.

*In numbers.* In a circle with d = 1 IFR is preserved, as b_0 = 0 <= b_1. In all other cases b_(d-1) <= b_d means g_(d-1) >= 1, as g_d = 0, and (12) or (13) applies to i = d - 1. In a line w = n + k - 1 = kd + l, and in a circle n = kd + l. So for i = d - 1 we have z = l + k and y = l + k + d - 1. The numerator is (l + 1)(l + 2) ... (l + k). The denominator is (l + d + 1) ... (l + d + k - 1) in a line and (l + d) ... (l + d + k - 2) in a circle.

*The failure rate for exponential parts.* By section 2 it is a constant times eta at z = e^(at) - 1, so we look at eta = C/M as a function of z > 0. It is not constant, because its limit for z -> 0 is b_0 = 0 and its limit for z -> infinity is b_d = n - d > 0. (b_0 = 0 because one failed part never stops the system.) Suppose that eta decreases somewhere and increases somewhere later. Then there are z_1 < z_2 < z_3 with eta(z_2) < eta(z_1) and eta(z_2) < eta(z_3). Choose a number y with eta(z_2) < y < eta(z_1), eta(z_3). The polynomial C - yM = sum_i (b_i - y) N_i z^i has the signs +, -, + at z_1, z_2, z_3, so it has at least two positive roots. By Descartes' rule its coefficients change sign at least twice. As b_i first does not decrease and then does not increase, the coefficients change sign at most twice, and if they do so twice, the signs are -, +, - in this order. So C - yM is negative for small z > 0 and for large z, and with the signs at z_1, z_2, z_3 it has at least four positive roots. This contradicts Descartes' rule. So eta increases for ever, or first increases and then decreases; it cannot decrease from the start, because it tends to b_0 = 0 for z -> 0 and is >= 0. As eta' has only finitely many zeros, "increases" and "decreases" are strict. QED

*Proof of Corollary 2.* Let g_(d-1) be the quotient of the two sides of the inequality in Theorem 3, numerator over denominator. For fixed d it grows with l: each factor l + j of the numerator, j = 1, ..., k - 1, can be paired with a factor of the denominator that is at least as large, so the quotient of the two does not decrease, and the factor l + k that is left over grows. (In a circle this uses d >= 2: the factors l + d + j - 1 are larger than l + j.) For fixed l it falls strictly with d.

For l = k - 1 the inequality for a line is k(k + 1) ... (2k - 1) >= (k + d) ... (2k + d - 2), which holds if and only if d <= D. The number D exists, because the inequality holds for d = 1 and fails for large d. So if n = kd + l - k + 1 preserves IFR in a line, then d <= D and n <= kd <= kD; and n = kD, with d = D and l = k - 1, does preserve IFR.

For l = k - 1 the inequality for a circle is k(k + 1) ... (2k - 1) >= (k + d - 1) ... (2k + d - 3), which holds if and only if d - 1 <= D. So if n = kd + l preserves IFR in a circle and d >= 2, then d <= D + 1 and n <= k(D + 1) + k - 1; and this value does preserve IFR. For d = 1 we have n <= 2k - 1, which is smaller.

*Size of D.* Division by k(k + 1) ... (2k - 2) and logarithms show that D is the largest d with sum_{j=0}^{k-2} log(1 + d/(k + j)) <= log(2k - 1). As a - a^2/2 <= log(1 + a) <= a for a >= 0, and sum_{j=0}^{k-2} 1/(k + j) = log 2 + O(1/k), the sum is d log 2 + O((d + d^2)/k). For an integer d between log_2 k + 2 and log_2 k + 3 it is at least log k + 2 log 2 - o(1) > log(2k - 1), if k is large. For the integer part d of log_2 k it is at most log k + o(1) < log(2k - 1). The sum grows with d, so D is between log_2 k - 1 and log_2 k + 3 for all large k. QED

## 12. What is not shown

- For the consecutive-k-out-of-n:F system, the shape of the failure rate when IFR is lost. In all cases computed b_i first rises and then falls, but there is no proof (RESULT.md). The argument of section 11 does not carry over: there it is essential that g_i is convex, and for this system g_i = n - i for i < k - 1, so that b_i = 0, with a sudden drop afterwards.
- Anything on parts with different laws or on dependent parts, or on other classes of lives.

## 13. What the programs check

verify.py decides for each system with 2 <= k <= 16 and k <= n <= 8k whether IFR is preserved, from numbers N_i that it counts by the definition, and with an exact value of z at which eta falls for each system that loses IFR. check_lemmas.py computes the objects from their definitions on small cases and tests (1) to (15), every lemma with the inequalities of its proof, the Proposition, the three theorems and the three corollaries for finitely many k. For Corollary 3 it counts the numbers N_i part by part and decides without Theorem 1 whether IFR is preserved: for all k <= 16 and q <= 7, and in a circle also for 13 <= k <= 30 and q = 4, 5. It also compares the answers with the lists that the paper of 1995 prints for k = 4 and 5. Not tested by a program: the statements O(1) in Corollaries 1 and 2 and in section 10a, apart from the values of the two roots and of the largest n for k up to 40 and for k = 100 and 1000 (Corollary 2: up to 40 and 100).
