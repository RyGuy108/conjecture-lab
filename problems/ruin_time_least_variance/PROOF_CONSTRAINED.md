# Proof: in the constrained game the least variance is hard to find

Section 8 of I. Grigorescu and Y.-C. Yao (Adv. Appl. Probab. 48 (2016) 610-630, doi:10.1017/apr.2016.17) treats a second game, "where a pair, once chosen, continues to play until one of them is broke". For the largest variance they solve it: the two largest fortunes again. On the least variance they write in section 9: "Even in the constrained case, the minimization problem (1.9) does not seem to admit a simple solution." This file supports that remark. It gives an identity that says what a good strategy has to do, and shows that the least variance is strongly NP-hard to find when the number of players is part of the input. It does not use the other proofs of this folder.

## 1. The constrained game

K >= 2 players hold fortunes x_1, ..., x_K, positive integers with sum N. While at least two players have something, a strategy picks two of them, using the past and extra randomness if it likes. The two play fair rounds for one unit until one of them has nothing. This is a *duel* (a, b), if they start it with a and b. The winner then has a + b. T is the number of rounds of all duels together, until one player has everything.

**One duel.** The duel (a, b) has a random number tau of rounds with

    E tau = ab,    Var tau = U(a, b) = ab (a^2 + b^2 - 2)/3.                                                      (1)

*Proof.* This is classical (it is (1.7) in the source). tau has moments of all orders, and mean and variance are determined by the equations for the first round together with the value 0 when a = 0 or b = 0. The mean m(a, b) = ab satisfies m(a, b) = 1 + (m(a + 1, b - 1) + m(a - 1, b + 1))/2, as the two products are ab - 1 - (a - b) and ab - 1 + (a - b). The variance is the mean of the variance after the first round plus the variance of the conditional mean, which is (a - b)^2. So we need U(a, b) = (a - b)^2 + (U(a + 1, b - 1) + U(a - 1, b + 1))/2. With n = a + b and q = ab, U = q(n^2 - 2q - 2)/3. After the round q is q - 1 - (a - b) or q - 1 + (a - b); the mean of q has gone down by 1, and the mean of q^2 is (q - 1)^2 + (a - b)^2. So U minus the mean after the round is ((n^2 - 2) - 2(q^2 - (q - 1)^2 - (a - b)^2))/3 = (n^2 - 4q + 2(a - b)^2)/3 = (a - b)^2, because n^2 - 4q = (a - b)^2. QED

**Merging trees.** If the pairs are fixed in advance, a play is a binary tree: the fortunes are at the leaves, every other node is a duel between the amounts of its two branches, and its own amount is the sum. We call it a *merging tree* of x_1, ..., x_K.

**Lemma 1.** The mean of T is (N^2 - sum x_i^2)/2 for every strategy. For every strategy, Var T is the mean, over some random choice of a merging tree, of the sum of U(a, b) over its duels (a, b). So the least variance over all strategies is attained by a fixed merging tree, and it is the least value of this sum over all merging trees.

*Proof.* By (1), a duel raises the sum of the squares by 2ab = 2 E tau. So the mean of T does not depend on the strategy, and the same holds for the time that is left at any moment between two duels: its mean depends only on the multiset of the fortunes. We use induction on K. Let the strategy first choose the pair (a, b), and let tau be the length of this duel. After it the multiset of the fortunes is the same whoever has won and however long the duel took. So the conditional mean of T, given everything up to the end of the first duel, is tau plus a fixed number, and

    Var T = Var tau + E Var(T - tau | the first duel) = U(a, b) + E Var(T - tau | the first duel).

What is left is a constrained game with K - 1 players, and the strategy for it may depend on the first duel. By induction its conditional variance is a mean of sums over merging trees. If the first pair is chosen at random, the conditional mean of T given the choice is always the same number, so Var T is the mean of the conditional variances. QED

## 2. An identity

**Proposition 2.** For every merging tree of x_1, ..., x_K, the sum of U(a, b) over the duels is

    c(x) + (1/7) sum over the duels of ab(a - b)^2,    c(x) = (N^4 - sum x_i^4)/21 - (N^2 - sum x_i^2)/3.          (2)

*Proof.* Let e(a, b) = (a + b)^4 - a^4 - b^4 = 4ab(a^2 + b^2) + 6a^2 b^2. Over the duels of a tree this telescopes to N^4 - sum x_i^4, and in the same way 2ab = (a + b)^2 - a^2 - b^2 adds up to N^2 - sum x_i^2. Now

    ab(a - b)^2 = ab(a^2 + b^2) - 2a^2 b^2 = ab(a^2 + b^2) - (e(a, b) - 4ab(a^2 + b^2))/3 = (7/3) ab(a^2 + b^2) - e(a, b)/3.        (3)

So ab(a^2 + b^2)/3 = ab(a - b)^2/7 + e(a, b)/21, and U(a, b) = ab(a^2 + b^2)/3 - 2ab/3. QED

So a strategy with the least variance wants duels between equal amounts at every stage, and Var T >= c(x), with equality exactly if all duels are between equals. Let

    cost(a, b) = ab(a - b)^2,    D(tree) = the sum of the costs of its duels.

To find the least variance is the same as to find the least D. We also note, from (3) and ab(a^2 + b^2) <= e(a, b)/4,

    cost(a, b) <= (7/12 - 1/3) e(a, b) = e(a, b)/4,                                                              (4)

so a merging tree of positive integers with the sum B has D <= B^4/4.

## 3. The theorem

**Theorem 3.** The following problem is strongly NP-complete. Given positive integers x_1, ..., x_K and a rational number V, is there a strategy of the constrained game from x_1, ..., x_K with Var T <= V?

So, unless P = NP, no algorithm finds the least variance in a time that is polynomial in N, and no rule that can be evaluated in polynomial time is optimal for all starts. (For a fixed number K of players all merging trees can be tried, and the time is polynomial.)

*The problem is in NP.* By Lemma 1 a merging tree is a certificate, and its sum of U(a, b) is a number of polynomial size.

**The problem that we reduce from.** *Equal split:* given m = 2^q with q >= 1 and positive integers s_1, ..., s_n with the sum S = mB, B an integer, can they be divided into m sets of sum B? This is strongly NP-complete. Indeed 3-PARTITION asks whether 3k integers strictly between B/4 and B/2 with the sum kB can be divided into k sets of three with the sum B each, and it is strongly NP-complete (Garey and Johnson 1979). A set of such numbers with the sum B has three members in any case. Add further numbers equal to B until the number of sets is a power of 2 and at least 2. In an equal split of the longer list each number B is alone in its set. So the two questions have the same answer.

**The reduction.** Let S = mB >= 2, H = 10 S^4, and take the fortunes H (m times; we call these *big*) and s_1, ..., s_n (the *small* ones). All numbers are polynomial in the numbers given, so this is a reduction for strong NP-hardness. Let

    Theta = mHB(H - B)^2 + mB^4/4.

**Proposition 4.** There is an equal split exactly if some merging tree of these m + n fortunes has D <= Theta.

With V = c(x) + Theta/7, (2) and Lemma 1, this proves Theorem 3.

## 4. Proof of Proposition 4

**If there is an equal split:** merge the numbers of each set among themselves, at a cost <= B^4/4 for each set by (4). Merge each of the m results B with one big fortune, at the cost HB(H - B)^2 each. Now there are m = 2^q equal amounts H + B. Merge them in q rounds, always equals, at the cost 0. So D <= Theta.

**If there is none,** we take any merging tree and show D > Theta. For a node let h be the number of big fortunes among its leaves and A the sum of the small ones, so its amount is hH + A, 0 <= A <= S. Note first that

    Theta <= S H^3 + S^4/4,    since mHB(H - B)^2 <= SH^3.                                                        (5)

*(a) Some duel joins two parts with h > h' >= 1.* The amounts are at least 2H and H, and they differ by at least H - S. So its cost is at least 2H^2 (H - S)^2 >= 2H^4 - 4SH^3. As H = 10 S^4, this is larger than Theta.

From now on, *whenever two parts with big fortunes are joined, they have the same number h of them.* So each h >= 1 that occurs is a power of 2, and for each i <= q there are exactly m/2^i nodes with h = 2^i at which two parts with big fortunes have been joined (for i = 0: m big fortunes).

Every small number joins a part with big fortunes exactly once, as a member of a part with h = 0. So the amounts b of the parts with h = 0 that join parts with h >= 1 add up to S.

*(b) Some part with h = 0 joins a part with h >= 2.* A duel of b (with h = 0) against hH + A costs at least hH b (hH - S)^2, which is at least bH(H - S)^2 in any case, and at least 2bH(2H - S)^2 if h >= 2. The second number is larger than the first. At least one unit belongs to a b of the second kind. So

    D >= (S - 1)H(H - S)^2 + 2H(2H - S)^2 >= (S + 7)H^3 - 2(S - 1)SH^2 - 8SH^2.

This is larger than Theta by (5), because 7H^3 > (2S^2 + 6S)H^2 + S^4/4 for H = 10 S^4 and S >= 2.

*(c) All parts with h = 0 join parts with h = 1.* Let b_1, b_2, ... be the amounts that join the big fortune number j, in this order, and s_j their sum (0 if there are none). (From now on s_1, ..., s_m are these sums and not the given numbers.) The sum of all s_j is S. When b = b_i joins, the big fortune has become H + A with A = b_1 + ... + b_(i-1), and the cost is

    (H + A) b (H + A - b)^2 = H^3 b + H^2 (3Ab - 2b^2) + H b(A - b)(3A - b) + bA(A - b)^2
                           >= H^3 b + H^2 (3Ab - 2b^2) - H b^3/3,                                                 (6)

because (A - b)(3A - b) = 3A^2 - 4Ab + b^2 has its least value -b^2/3 at A = 2b/3. A duel of two parts with the same h >= 1 and the small sums A and A' costs (hH + A)(hH + A')(A - A')^2 >= h^2 H^2 (A - A')^2. All b together have the sum S, so the sum of their cubes is at most S^3. So

    D >= H^3 S + H^2 R - H S^3/3,    R = sum over j and i of (3 A b_i - 2 b_i^2) + sum over the duels of parts with big fortunes of h^2 (A - A')^2.        (7)

R is an integer. For one j, sum_i 3Ab_i = 3 sum_{i < i'} b_i b_(i'), and sum_i b_i^2 = s_j^2 - 2 sum_{i < i'} b_i b_(i'). So the first part of R is the sum over j of -2 s_j^2 + 7 sum_{i < i'} b_i b_(i').

For 0 <= i <= q let L_i be the sum of the squares of the small sums of the m/2^i parts with h = 2^i, just before they are joined with another such part (for i = q: at the end). So L_0 = sum s_j^2 and L_q = S^2. For i >= 1 no small number joins such a part, so its small sum is the sum of those of its two halves. As (A - A')^2 = 2A^2 + 2A'^2 - (A + A')^2, the second part of R is

    sum_{i=0}^{q-1} 4^i (2 L_i - L_(i+1)) = 2 L_0 + sum_{i=1}^{q-1} 7 * 4^(i-1) L_i - 4^(q-1) S^2.

Here 2 L_0 cancels the -2 s_j^2. So

    R = 7 sum_j sum_{i < i'} b_i b_(i') + sum_{i=1}^{q-1} 7 * 4^(i-1) L_i - 4^(q-1) S^2.                            (8)

There are 2^(q-i) parts with h = 2^i and their small sums add up to S, so L_i >= S^2/2^(q-i). So R >= R_0 with

    R_0 = sum_{i=1}^{q-1} 7 * 4^(i-1) S^2/2^(q-i) - 4^(q-1) S^2 = S^2 (m^3 - 8)/(4m) - m^2 S^2/4 = -2S^2/m = -2mB^2.          (9)

(For q = 1 the sums over i are empty, and R_0 = -S^2 = -2mB^2.) Also Theta = H^3 S + H^2 R_0 + mB^3 H + mB^4/4.

- *If R > R_0*, then R >= R_0 + 1, as both are integers. So D - Theta >= H^2 - HS^3/3 - mB^3 H - mB^4/4. As mB^3 <= S^3 and mB^4 <= S^4 < H, this is at least H(H - S^3/3 - S^3 - 1) > 0.

- *If R = R_0*, then both inequalities are equalities. So for every j at most one b joins, and for 1 <= i <= q - 1 all parts with h = 2^i have the same small sum S/2^(q-i). In particular every part with h = 2 has the small sum 2B. (For q = 1 there is only one such part, and its small sum is S = 2B.) So the big fortunes are put into pairs, and the two of a pair have s_j = B + d and B - d, where d is an integer with |d| <= B. We now use the exact costs. For one pair, the two joining steps (a step with s_j = 0 does not take place and costs 0) and the duel between the two big ones cost together

      H(B + d)(H - B - d)^2 + H(B - d)(H - B + d)^2 + (H + B + d)(H + B - d)(2d)^2
          = 2HB(H - B)^2 + 14HB d^2 + 4d^2 (B^2 - d^2)  >=  2HB(H - B)^2 + 14HB d^2.                              (10)

  If all d were 0, then every s_j would be B, and the small numbers that have gone to the big fortune number j, for j = 1, ..., m, would be an equal split. So some d is not 0, and D >= mHB(H - B)^2 + 14HB. This is larger than Theta, because 14HB > mB^4/4; indeed mB^3 <= S^3 < 56H.

So D > Theta in every case. QED

*Proof of (10).* The first two terms are H[H^2 * 2B - 2H((B + d)^2 + (B - d)^2) + (B + d)^3 + (B - d)^3] = 2H^3 B - 4H^2 (B^2 + d^2) + H(2B^3 + 6Bd^2). The third is 4d^2 (H^2 + 2HB + B^2 - d^2). The sum is 2H^3 B - 4H^2 B^2 + 2HB^3 + 14HBd^2 + 4d^2 (B^2 - d^2), and the first three terms are 2HB(H - B)^2. QED

## 5. What it means, and what is not shown

- The unconstrained least variance is easy to find (PROOF.md: the closest pair), and so is the largest variance in both games (Grigorescu and Yao). The least variance in the constrained game is not, unless P = NP.
- Not shown: how well the least variance can be approximated, and whether a simple rule is right for three or four players or for special fortunes. The convex order in the constrained game is not treated.

## 6. What the programs check

`verify_constrained.py` finds the least variance for all states with at most 20 units, and it tests Proposition 4 for all lists of small numbers with the sum mB and m = 2 (B <= 8), m = 4 (B <= 4) and m = 8 (B = 1), by going through all lists that duels can lead to. `check_constrained.py` tests the rest on small cases: (1) from the law of a duel; Lemma 1 by linear equations for the game round by round, with strategies that look at the winner and the length of a duel; (2), (3) and (4); and for random merging trees with big fortunes the cases (a), (b), (c), the bounds (5) to (7), formula (8), (9) and (10). Membership in NP and the strong NP-completeness of 3-PARTITION are not checked by a program.
