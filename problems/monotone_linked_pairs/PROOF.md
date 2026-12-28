# Proof: k-linked pairs of points

The source is T. Nakamigawa, M. Watanabe, "Separating pairs of points in the plane by monotone subsequences", Australas. J. Combin. 30 (2004) 223-227, Conjectures 1 and 2 (p. 224).

S is a finite set of points in the plane. Two points of S are k-linked if some k + 1 points of S that go right, and always up or always down, have them as the two ends. In the source the sequences are weakly monotone, and points may have equal coordinates. Such points can be moved so slightly that every strict inequality between two coordinates stays as it is. Then no pair is linked that was not linked before, because a sequence that is monotone after the move was weakly monotone before it. So we may assume that all x-coordinates are different, and all y-coordinates; where points with equal x-coordinates were moved, "on its right" below is meant after the move. If the points go up the pair is *inc-linked*, if they go down *dec-linked*. "Right-below", "right-above" and so on are meant strictly in both coordinates. The *right end* of a linked pair is its point with the larger x-coordinate.

**Theorem 1.** For every k >= 1 there is a set R of at most k points of S such that every point that is the right end of some k-linked pair is k-linked to a point of R on its left.

**Corollary 2.** If |S| > k^2 + kD with D >= 0, then some point of S is k-linked to more than D points on its right.

**Corollary 3.** Conjectures 1 and 2 of the source hold: f(n, k) = t(n, k) for all n and k; and if n = mk + 1 with m >= k, every set of n points has a point that is k-linked to at least m - k + 1 others, which can all be taken on its right.

## 1. The corollaries follow from the theorem

Suppose no point has more than D partners on its right. By Theorem 1 there are at most kD right ends. Let inc(x) and dec(x) be the numbers of points in a longest rising and a longest falling sequence that ends at x. If x is no right end, both are at most k. The pairs (inc(x), dec(x)) are different for different points, since of two points the right one has the larger inc or the larger dec. So at most k^2 points are no right ends, and |S| <= k^2 + kD. This is Corollary 2.

With n = mk + 1 and D = m - k we have n > k^2 + kD, which gives Conjecture 2. Conjecture 1 follows as on p. 224 of the source: t(n, k) is the number of linked pairs in an example, so f(n, k) <= t(n, k). For the other bound use induction on n; for n <= k^2 the number t(n, k) is 0. Let mk + 1 <= n <= (m+1)k with m >= k. As n > k^2 + k(m - k), Corollary 2 gives a point with at least m - k + 1 partners. Without this point at least t(n-1, k) linked pairs are left, and t(n, k) - t(n-1, k) = m - k + 1.

## 2. The grid lemma

**Lemma A.** Let a, b >= 0 and k = a + b + 1. Let o be a point, let c_i^1, ..., c_i^(k+1) for i = 1, ..., a be rising sequences and d_i^1, ..., d_i^(k+1) for i = 1, ..., b falling sequences, all going right and all to the right of o, and let y be a point to the right of o, such that

  (1) c_1^1 and c_1^2 are right-below o; c_(i+1)^j for 1 <= j <= k and c_(i+1)^(j+1) for 1 <= j <= k - 1 are right-below c_i^j; and y is right-below c_a^k if a >= 1;

  (2) d_1^1 and d_1^2 are right-above o; d_(i+1)^j for 1 <= j <= k and d_(i+1)^(j+1) for 1 <= j <= k - 1 are right-above d_i^j; and y is right-above d_b^k if b >= 1;

  (3) no rising sequence of k + 1 points runs from o to c_1^(k+1) or from c_i^1 to c_(i+1)^(k+1), and no falling one from o to d_1^(k+1) or from d_i^1 to d_(i+1)^(k+1).

Then y is k-linked to o, or inc-linked to some c_i^1, or dec-linked to some d_i^1. (All sequences and links are meant in one finite set that contains the points named.)

*Proof.* By induction on a + b. For a = b = 0 we have k = 1, and y is 1-linked to o. For b = 0 and a = k - 1 >= 1 the points o, c_1^2, c_2^3, ..., c_(k-1)^k, y fall, and there are k + 1 of them. The case a = 0 is the same, reflected.

Let a, b >= 1. By reflection let c_1^2 be to the right of d_1^2. Put o' = d_1^2 and k' = k - 1, and take the rows c_i^2, ..., c_i^(k+1) for i = 1, ..., a and d_i^2, ..., d_i^(k+1) for i = 2, ..., b. We check the hypotheses for a, b - 1.

- The point o' is to the left of all of them, because each c_i^2 is c_1^2 or to its right, and each d_i^2 with i >= 2 is to the right of d_1^2. Also y is to the right of c_a^k, so of o'.
- c_1^2 is right-below o', since it is below o and o is below d_1^2. c_1^3 is to the right of o'. If it were above o', then o, d_1^2, c_1^3, ..., c_1^(k+1) would rise, with 2 + (k - 1) = k + 1 points, against (3). So c_1^3 is right-below o'. By (2), d_2^2 and d_2^3 are right-above d_1^2 if b >= 2 (then k >= 4).
- The other parts of (1) and (2) are part of the old ones. If b = 1 there is no condition of type (2) left.
- For (3): put o in front of a rising sequence of k points from o' to c_1^(k+1), and d_1^1 in front of a falling one from o' = d_1^2 to d_2^(k+1), and c_i^1 or d_i^1 in front of one that starts at c_i^2 or d_i^2. Each would have k + 1 points, against the old (3).

So y is the end of a monotone sequence of k points that starts at o', rises from some c_i^2, or falls from some d_i^2. Put one more point in front: o if it rises from o', d_1^1 if it falls from o', c_i^1 or d_i^1 in the other cases. QED

## 3. Proof of Theorem 1

Let o be the leftmost point. For k = 1 take R = {o}. Let k >= 2.

**The greedy choice.** A *level sequence* of x is a rising sequence that runs through points with inc = 1, 2, ..., k and then to x. Points with the same value of inc fall from left to right. Let Y be the set of the points x with inc(x) >= k + 1 that are not k-linked to o. Each x in Y has a level sequence; let beta(x) be the rightmost first point of one. It is not o. If rho_1, ..., rho_i are chosen, look at the points of Y that are inc-linked to none of them. If there is none, stop. Otherwise let y_(i+1) be one of them with beta as far left as possible, and put rho_(i+1) = beta(y_(i+1)). This point is inc-linked to y_(i+1), so it is a new one, and as the sets shrink the points rho_1, rho_2, ... go right. They have inc = 1, so they also go down, and rho_1 is right-below o. Let c_i^1 = rho_i, c_i^2, ..., c_i^k, c_i^(k+1) = y_i be a level sequence.

In the same way, with dec in place of inc and up and down exchanged, we get gamma_1, gamma_2, ... and falling sequences d_i^1 = gamma_i, ..., d_i^(k+1).

**Fact 1.** Let x in Y have a level sequence e^1, ..., e^k, x with e^1 right-below rho_i, and let x not be inc-linked to rho_i. Then e^j is right-below c_i^j for j <= k, e^(j+1) is right-below c_i^j for j < k, and x is right-below c_i^k.

*Proof.* Let e^j be right-below c_i^j; this is given for j = 1. The next point, e^(j+1) or, for j = k, x, is to the right of c_i^j. If it were above c_i^j, then c_i^1, ..., c_i^j followed by the rest of the level sequence would link x to rho_i. So it is right-below c_i^j. For j < k it is therefore below c_i^(j+1), and as it has the same value of inc, it is to the right of c_i^(j+1). QED

Applied to x = y_(i+1), Fact 1 gives (1) for neighbouring rows. Condition (3) is the choice itself: y_(i+1) is not inc-linked to rho_i, and y_1 is in Y, so it is not k-linked to o. For the first row, c_1^2 is below o, since otherwise o, c_1^2, ..., c_1^(k+1) would link y_1 to o. The same holds for the rows d_i.

**Fact 2.** There are at most k - 1 points rho and at most k - 1 points gamma.

*Proof.* If rho_k existed, Lemma A with a = k - 1, b = 0, the rows c_1, ..., c_(k-1) and y = y_k would link y_k to o or inc-link it to some rho_i with i < k. QED

**The sets R_t.** For t = 0, ..., k - 1 let R_t consist of o, rho_1, ..., rho_t and gamma_1, ..., gamma_(k-1-t), where points that do not exist are left out. We show that one of them will do as R.

Suppose not. Then for each t there is a right end x_t that is k-linked to no point of R_t on its left. As a right end it has inc >= k + 1 (type I) or dec >= k + 1 (type D); choose one that holds. The point x_(k-1) is not of type I, because it would be in Y and inc-linked to no rho, and the greedy choice has stopped. In the same way x_0 is not of type D. So there is a t with 1 <= t <= k - 1 such that y = x_(t-1) is of type I and x = x_t is of type D. Put a = t and b = k - t. Then

- y is k-linked to none of the points o, rho_1, ..., rho_(a-1), gamma_1, ..., gamma_b that exist and are on its left, so the greedy choice does not stop before rho_a, and rho_1, ..., rho_a exist;
- x is k-linked to none of the points o, rho_1, ..., rho_a, gamma_1, ..., gamma_(b-1) that exist and are on its left, so in the same way gamma_1, ..., gamma_b exist.

Below, only links to points on the left of y or x are used.

By the greedy choice beta(y) is rho_a or to its right, so by Fact 1 y is right-below c_(a-1)^k if a >= 2. In the same way x is right-above d_(b-1)^k if b >= 2. Reflection exchanges the two types, so we may assume that x = y, or that x is to the left of y.

*Case 1: x = y, or x is above y.* Then x is not dec-linked to gamma_b. For x = y this is part of the choice of y. Otherwise put y at the end of a falling sequence of k + 1 points from gamma_b to x and leave out its second point; this would link y to gamma_b. When gamma_b was chosen, x was one of the points to choose from. So a level sequence of x with rightmost first point starts at gamma_b or to its right, and not at gamma_b itself, to which x is not dec-linked. By Fact 1, reflected, x is right-above d_b^k. So y is to the right of d_b^k. It is not below d_b^k, since otherwise d_b^1, ..., d_b^k, y would link y to gamma_b. So y is right-above d_b^k. Now Lemma A with the rows c_1, ..., c_(a-1) and d_1, ..., d_b, where a - 1 + b = k - 1, links y to o, or inc-links it to a rho_i with i < a, or dec-links it to a gamma_i with i <= b. This is a contradiction.

*Case 2: x is left-below y.*

2a. If x is not dec-linked to gamma_b, then, as in case 1, x is right-above d_b^k. So y is too, and Lemma A gives the same contradiction.

2b. Otherwise there is a falling sequence e^1 = gamma_b, e^2, ..., e^(k+1) = x. We use it as row b in place of d_b and check (2) and (3) for it. Let b >= 2, and write d^j for d_(b-1)^j. We claim that e^j is right-above d^j for j <= k and e^(j+1) is right-above d^j for j < k. For j = 1 the first part is clear. Let j <= k - 1 and let e^j be right-above d^j. Then e^(j+1) is to the right of d^j. It is above d^j, since otherwise d^1, ..., d^j, e^(j+1), ..., e^(k+1) would link x to gamma_(b-1). So it is above d^(j+1). If it were to the left of d^(j+1), then e^1, ..., e^(j+1), d^(j+1) would be a falling sequence of j + 2 points, but dec(d^(j+1)) = j + 1. So e^(j+1) is right-above d^(j+1), and the claim follows. Condition (3) holds for this row because x is not dec-linked to gamma_(b-1). If b = 1, then e^1 is right-above o, and e^2 is above o, since otherwise o, e^2, ..., e^(k+1) would link x to o; and (3) holds because x is not k-linked to o.

Finally y is to the right of x, so of e^k, and it is above e^k, because it is not dec-linked to gamma_b. Lemma A with this row gives the contradiction once more. QED

## 4. What is checked by program

check_lemmas.py tests Lemma A on random point sets with the pattern (1), (2) for a + b <= 3, keeping those that satisfy (3); and, for all permutations of up to 6 points with k = 1 and 2 and for 1,500 random sets with k = 2, 3 and 4, that the greedy choice gives at most k - 1 points of each kind, that one of the sets R_t works, and the corollaries. Fact 1 and the case distinction at the end are not checked one by one.
