# Proof: the two largest fortunes make the time to ruin largest in the convex order

This file is the counterpart of PROOF_CONVEX.md. I. Grigorescu and Y.-C. Yao (Adv. Appl. Probab. 48 (2016) 610-630, doi:10.1017/apr.2016.17, Theorem 1) show that always playing the two largest fortunes gives the largest variance of T, and that no other rule does. Here the same rule is shown to give the largest mean of phi(T) for every convex phi, and the law of T under it is found. Nothing is said about other rules that may be as good. The file can be read alone.

**Game.** As in STATEMENT.md. K >= 2 players hold fortunes that are integers >= 0, N units in all. A player is *alive* if the fortune is positive. While at least two players are alive, a *strategy* picks two alive players, using the past and extra randomness if it likes, but not the coming flips; a fair coin is flipped, and the loser gives one unit to the winner. T is the number of rounds until one player has all N units.

A *top pair* is a pair of alive players who hold the two largest fortunes (with ties: no player outside the pair is richer than a player of the pair). T^ is the time T when a top pair plays in every round, ties being broken in any way at all.

**Theorem 1.** For every start, every strategy and every t >= 0, E min(T, t) >= E min(T^, t). Hence E phi(T) <= E phi(T^) for every convex function phi for which the means exist: T^ is the largest in the convex order.

**Theorem 2.** Let 0 < z < 1 and let theta > 0 be the number with cosh(2 theta) = 1/z. From the start, let the richest player beat the second richest in every round until one player has everything, and let g_1, ..., g_L be the differences of the pairs that play. Then

    E z^(T^) = product over i of cosh(g_i theta) / cosh((g_i + 2) theta).

So T^ has the law of a sum of independent times tau_(g_1) + ... + tau_(g_L), where tau_h is the first time at which a walk with steps +2 and -2, each with probability 1/2, started at h, is at h + 2 or at -(h + 2).

*It is enough to show the first sentence of Theorem 1 for whole t,* since T and T^ are whole numbers and so both sides are linear in t between two neighbouring whole numbers.

*The second sentence of Theorem 1 follows from the first.* This is as in PROOF_CONVEX.md. A round in which fortunes p and q play changes the sum of the squares by 2(p - q) + 2 or by -2(p - q) + 2, so by 2 in the mean. From every state and for every strategy the game ends within N^2 rounds with probability at least 2^(-N^2), because the sum of the squares grows by at least 2 as long as the richer of the two wins (either one, if they are equal). So T has moments of all orders, and E T = (N^2 - sum x_i^2)/2 for every strategy. With (T - t)^+ = T - min(T, t) the first sentence says that E (T - t)^+ is largest for T^, for every t. For a convex phi on {0, 1, 2, ...}

    phi(T) = phi(0) + (phi(1) - phi(0)) T + sum_{t >= 1} (phi(t+1) - 2 phi(t) + phi(t-1)) (T - t)^+ ,

and the coefficients in the sum are >= 0. QED

## 1. Notation

**States.** x = (x_1, ..., x_K) gives the fortunes player by player. All functions of states below are symmetric, so only the multiset of the fortunes matters, and whenever it is convenient we number the players so that x_1 >= x_2 >= ... >= x_K. After a move the numbers of the players are kept, and the state need not be sorted any more. e_u is the unit vector of player u. For an ordered pair p = (u, v) of different players, x + p means x + e_u - e_v and x - p means x - e_u + e_v. Q(x) is the sum of the squares; if x_u >= x_v then Q(x + p) >= Q(x) + 2. A state is *final* if only one player is alive; final states have the largest Q, namely N^2. "y maj x" means that y majorizes x: the sum of the k largest entries of y is at least that of x, for every k, and the totals are the same.

**Functions of z.** C(k) = cosh(k theta) and S(k) = sinh(k theta), so C(2) = 1/z. For every integer h let

    r_h = C(h) / C(h + 2)   and   delta_h = r_(h-1) - r_h.      So r_(-1) = 1, r_0 = z, r_(-2) = 1/z.

As C(h + 2) + C(h - 2) = 2 C(2) C(h),

    2 C(2) = 1/r_h + r_(h-2)                       for every h.                          (1)

As C(h - 1) C(h + 2) - C(h) C(h + 1) = (C(3) - C(1))/2 = S(1) S(2), we have delta_h = S(1) S(2)/(C(h + 1) C(h + 2)), and dividing this equation for h + 1 by the one for h gives

    delta_(h+1) = r_(h+1) delta_h,   that is   r_h - r_(h+1) = r_(h+1) (r_(h-1) - r_h),   for every h.          (2)

**Hitting times.** Let 0 <= A <= B with A = B mod 2, B >= 1, and let W be the walk with steps +2 and -2 from A. z^n C(W_n) is a martingale, because the mean of C(w + 2) and C(w - 2) is C(2) C(w) = C(w)/z. It is bounded up to the first time at which |W| = B. So C(A)/C(B) is the generating function (the mean of z^time) of that time. With A = h and B = h + 2: r_h is the generating function of tau_h, for h >= 0.

**Orders.** For every whole number k >= 0 let P_k be the set of the power series F in z, convergent on (0, 1), such that F/(1 - z)^k has only coefficients >= 0. Sums of members of P_k are in P_k. P_k is a part of P_(k+1), because dividing by 1 - z means taking partial sums. The product of a member of P_j and a member of P_k is in P_(j+k). If F and G are the generating functions of times U and V, then F - G is in P_1 exactly if P(U <= t) >= P(V <= t) for all t. We need:

- (a) r_h is in P_0 and 1 - r_h is in P_1, for h >= -1. For h >= 0, r_h is the generating function of a time that is at least 1, so r_h is divisible by z, and r_h/z is in P_0.
- (b) delta_h is in P_1, for h >= 0. Hence r_h - r_l = delta_(h+1) + ... + delta_l is in P_1 for -1 <= h <= l.

(a) is clear (for h = -1 the time is 0). For (b), S(1) S(2) = 2 S(1)^2 C(1) = (C(2) - 1) C(1) = ((1 - z)/z) C(1). Let o be the odd and e the even one of the numbers h + 1 and h + 2. Then delta_h/(1 - z) = (1/z) (C(1)/C(o)) (C(0)/C(e)). Both quotients are generating functions of hitting times, and as e >= 2 the second time is at least 1, so its generating function is divisible by z.

*A warning.* A product of three members of P_1 is only in P_3, and P_3 is not a part of P_2. So no such product is used below as a member of P_2.

## 2. The function Phi

Let x be a state that is not final, and take out one richest player. The others are called the *rest*. A player with the fortune f has one unit of each of the heights 1, ..., f. Let m_0 >= m_1 >= ... be the heights of all units of the rest in decreasing order. Define

    Phi(x) = product over s >= 0 of r_(x_1 + s - m_s),      and Phi = 1 at final states.

In words: the richest player beats the second richest in every round; before the round number s + 1 the richest has x_1 + s and the second richest has m_s; and r_g is the factor of a round that is played with the difference g. So Phi is the product in Theorem 2. All factors have an index >= 0, as x_1 + s >= m_s.

**Lemma 1.** If (u, v) is a pair that holds the two largest values of x, v is alive and h = x_u - x_v >= -1, then Phi(x) = r_h Phi(x + e_u - e_v).

*Proof.* For h >= 0, u is a richest player, and m_0 = x_v. The rest of x + e_u - e_v has the heights m_1, m_2, ..., and its richest player has x_1 + 1. So the product for x + e_u - e_v is that for x without its first factor r_h. For h = -1, x + e_u - e_v is x with the fortunes of u and v exchanged, and r_(-1) = 1. QED

**Proposition 2.** Let c be a top pair of a state x that is not final. Then

    Phi(x + c) + Phi(x - c) = 2 C(2) Phi(x),                                                                 (3)

and E_x z^(T^) = Phi(x). In particular Theorem 2 holds, and the law of T^ does not depend on how ties are broken.

*Proof.* Both sides of (3) stay the same if the two players of c are exchanged, so let c = (1, 2) and g = x_1 - x_2 >= 0. By Lemma 1, Phi(x + c) = Phi(x)/r_g. We show Phi(x - c) = r_(g-2) Phi(x); then (3) is (1). If g = 0, x - c and x + c are the same multiset, and 1/r_0 = 1/z = r_(-2). If g >= 1, the players 1 and 2 have x_1 - 1 >= x_2 and x_2 + 1 in x - c, and all others have at most x_2. So they hold the two largest values there, with the difference g - 2 >= -1, and Lemma 1 for x - c gives Phi(x - c) = r_(g-2) Phi(x).

As C(2) = 1/z, the mean of z Phi after a round in which a top pair of x plays is Phi(x). So z^n Phi(state after n rounds), stopped at T^, is a bounded martingale, whichever top pair plays each time. At the end Phi = 1. So Phi(x) = E_x z^(T^). QED

We write D_p f(x) = f(x + p) + f(x - p). Then (3) says D_c Phi(x) = 2 C(2) Phi(x) for every top pair c. It does not matter which player of c is written first.

*Example.* K players with one unit each. The rest has K - 1 units of height 1, so Phi = r_0 r_1 ... r_(K-2) = C(0) C(1)/(C(K - 1) C(K)). So T^ is the sum of two independent hitting times: that of a walk from 1 to plus or minus the odd one of K - 1 and K, and that of a walk from 0 to plus or minus the even one.

**Lemma 3 (paths).** For a state v with a marked richest player, let v^(n) be the state after n steps "the marked player takes the highest unit of the rest" (as long as the rest has units). If v' arises from v by moving any n units from the rest to the marked player, then v' maj v^(n). Also v^(n+1) maj v^(n).

*Proof.* The marked player has the same fortune in v' and in v^(n) and is the richest in both. Let w_i and w*_i be the fortunes of the others in v' and in v^(n), and y_i those in v. The totals are the same, so it is enough to show that sum (w_i - c)^+ >= sum (w*_i - c)^+ for every integer c >= 0 (for vectors of integers with the same total this is the same as majorization). The sum of (y_i - c)^+ is the number of units of height > c. The n highest units are taken away in v^(n). So either no unit of height > c is left there, or all n units that were taken had a height > c, and then the sum for w* is smaller than that for y by n. For w it is smaller by at most n. The second statement is clear: one unit goes from a player to one who is at least as rich. QED

## 3. T^ is stochastically smaller from more unequal states

**Lemma 4.** If y maj x (same K and N), then Phi(y) - Phi(x) is in P_1.

*Proof.* **Step 1: y = x + e_i - e_j with x_i >= x_j >= 1, and no player has a fortune strictly between x_j and x_i.** Induction from large Q(x) to small Q(x). Sort x, let c = (1, 2) and g = x_1 - x_2.

1. *x_i and x_j are the two largest values.* Then Phi(y) - Phi(x) = (1 - r_g) Phi(y) by Lemma 1 with the difference x_i - x_j = g, and this is in P_1.
2. *x_i < x_2.* Then i and j are neither 1 nor 2. In y the player i has x_i + 1 <= x_2. So c holds the two largest values of x and of y, with the same difference g, and Phi(y) - Phi(x) = r_g (Phi(y + c) - Phi(x + c)). Here y + c = (x + c) + e_i - e_j, and in x + c there is still no fortune strictly between x_j and x_i, because player 2 has x_2 - 1 >= x_i. The induction applies.
3. *x_i = x_2, and we are not in case 1.* We number the players so that i = 2, and then j >= 3. In y the players 1 and 2 have x_1 and x_2 + 1 and hold the two largest values, with the difference g - 1 >= -1 for (1, 2). So Phi(y) = r_(g-1) Phi(y + c) by Lemma 1, and

       Phi(y) - Phi(x) = (r_(g-1) - r_g) Phi(y + c) + r_g (Phi(y + c) - Phi(x + c)).

   The first term is in P_1 by (b). In y + c the fortunes of 1, 2, j are x_1 + 1, x_2, x_j - 1, and in x + c they are x_1 + 1, x_2 - 1, x_j. If x_j = x_2, the two states are the same multiset, and the second term is 0. If x_j <= x_2 - 1, then y + c = (x + c) + e_2 - e_j, where player 2 has x_2 - 1 >= x_j in x + c. Nothing is strictly between these two values, as nothing was between x_j and x_2. The induction applies.
4. *x_i = x_1 > x_2, and we are not in case 1.* Then j >= 3 and x_j <= x_2 < x_i. As nothing is strictly between, x_j = x_2. Then x_i and x_j are the two largest values, which is case 1. So this does not occur.

**Step 2: y = x + e_i - e_j with x_i >= x_j >= 1.** Induction on x_i - x_j. If a player l has x_j < x_l < x_i, then y is reached from x by the moves (i, l) and (l, j): the difference of i and l is smaller than x_i - x_j, and in x + e_i - e_l the player l has x_l - 1 >= x_j, so the difference of l and j is again smaller and >= 0. The two members of P_1 add up. If there is no such player, this is Step 1.

**Step 3: every y.** Sort both states. If y is not x, let k be the first place with y_k not equal to x_k, so y_k > x_k, and let l > k be the first place with y_1 + ... + y_l = x_1 + ... + x_l. Then y_l < x_l. Also x_(k-1) = y_(k-1) >= y_k > x_k if k > 1, and x_(l+1) < x_l if l < K, because otherwise y_(l+1) <= y_l < x_l = x_(l+1), against majorization. So x + e_k - e_l is sorted. It is majorized by y, and x_k >= x_l >= 1. Its Q is larger than Q(x), so finitely many such steps lead to y, and each of them is Step 2. QED

## 4. What remains: Lemma 5

Let f_t(x) = E_x min(T^, t). Then f_0 = 0, f_t = 0 at final states, and f_(t+1)(x) = 1 + D_c f_t(x)/2 for every top pair c of a state x that is not final. *Theorem 1 follows if*

    D_p f_t(x) >= D_c f_t(x)    for all x that are not final, c a top pair, p any pair of alive players, t >= 0.          (4)

Indeed then f_(t+1) = 1 + (1/2) min_p D_p f_t, and E_x min(T, t) >= f_t(x) for all strategies and all starts x at once, by induction on t: after the first round, whatever pair was chosen and by whatever rule, what is left of the strategy is a strategy from the new state.

As f_t = sum_{s < t} P(T^ > s), the sum of f_t z^t over all t >= 0 is z (1 - Phi)/(1 - z)^2. Let

    G_p(x) = 2 C(2) Phi(x) - D_p Phi(x).

By (3) this is D_c Phi(x) - D_p Phi(x), and

    sum_{t >= 0} (D_p f_t(x) - D_c f_t(x)) z^t = z G_p(x)/(1 - z)^2.                                              (5)

So (4), and with it Theorem 1, follows from

**Lemma 5.** G_p(x) is in P_2 for every state x that is not final and every pair p of alive players.

(G_p(x) is a power series in z, because it is the difference of D_c Phi and D_p Phi.)

## 5. Proof of Lemma 5: where the cases are

Sort x, and let p = (i, j) with x_i >= x_j >= 1, c = (1, 2) and g = x_1 - x_2 >= 0. G_p does not change if the players of p are exchanged. *If p holds the two largest values, then G_p(x) = 0 by (3).* If not, exactly one of these holds:

- Case 1: x_i < x_2.
- Case 2: x_i = x_1 > x_2. Then we may take i = 1, and x_j < x_2, j >= 3.
- Case 3: x_i = x_2. Then we may take i = 2, j >= 3, and x_j <= x_2. This contains the states with x_i = x_1 = x_2.

*Order of the proof.* First Case 2 is proved for all states, by induction from large Q to small Q; it uses Lemma 4 and Case 2 at states with a larger Q. Then Case 3 is proved for all states; it uses Case 2 and no induction. At last Case 1 is proved by induction from large Q to small Q; it uses all three cases at a state with a larger Q.

### Case 1: x_i < x_2

The pair c holds the two largest values of x, of x + p and of x - p, always with the difference g, because in these states i and j have at most x_i + 1 <= x_2. So by Lemma 1, G_p(x) = r_g G_p(x + c). In x + c the players i and j have the same fortunes as in x, and its Q is larger. So G_p(x + c) is in P_2: p does not hold the two largest values of x + c, because there player 1 alone is the richest and is not in p.

### Case 2: x_i = x_1 > x_2, i = 1, j >= 3, x_j < x_2

Here g >= 1 and x_2 >= 2. Let y = x + c. In x + p the pair c holds the two largest values with the difference g + 1. In x - p the players 1, 2, j have x_1 - 1 >= x_2, x_2 and x_j + 1 <= x_2, so c holds the two largest values with the difference g - 1. By Lemma 1, Phi(x) = r_g Phi(y), Phi(x + p) = r_(g+1) Phi(y + p) and Phi(x - p) = r_(g-1) Phi(y - p). So

    G_p(x) = r_g G_p(y) + (r_g - r_(g+1)) Phi(y + p) - (r_(g-1) - r_g) Phi(y - p),

and as r_g - r_(g+1) = r_(g+1) delta_g by (2),

    G_p(x) = r_g G_p(y) + delta_g [ r_(g+1) Phi(y + p) - Phi(y - p) ].                                                (6)

In y player 1 is the only richest player, so p holds the two largest values of y or is in Case 2 again. So G_p(y) is 0, or in P_2 by induction. As delta_g is in P_1, it remains to show that *the bracket in (6) is in P_1*.

In y - p the players 1, 2, j have x_1, x_2 - 1 and x_j + 1 <= x_2, and all others have at most x_2 < x_1. So player 1 is the only richest, and y + p arises from y - p by moving two units from j to player 1. By Lemma 3, y + p maj (y - p)^(2) maj (y - p)^(1). The rest of y - p has at least x_2 - 1 + x_j + 1 >= 3 units. Let h be the difference of player 1 and a richest player of the rest of y - p. This player has x_2 or x_2 - 1, so h is g or g + 1.

- *h = g + 1.* With w = (y - p)^(1) we have Phi(y - p) = r_(g+1) Phi(w), and the bracket is r_(g+1) (Phi(y + p) - Phi(w)). This is in P_1 by Lemma 4.
- *h = g.* Let w = (y - p)^(2). Here some player of the rest of y - p has x_2. This is not player 2, who has x_2 - 1. So in (y - p)^(1) player 1 has x_1 + 1, player 2 still has x_2 - 1, and the richest of the rest has x_2 or x_2 - 1. So the second difference h' is g + 1 or g + 2, and Phi(y - p) = r_g r_(h') Phi(w). The bracket is

      r_(g+1) (Phi(y + p) - Phi(w)) + (r_(g+1) - r_g r_(h')) Phi(w),   where   r_(g+1) - r_g r_(h') = (r_(g+1) - r_(h')) + r_(h') (1 - r_g).

  The first term is in P_1 by Lemma 4, and the second by (a) and (b).

### Case 3: x_i = x_2, i = 2, j >= 3, x_j <= x_2

In x + p the players 1 and 2 have x_1 and x_2 + 1 and hold the two largest values, and (1, 2) has the difference g - 1 >= -1. Let n >= 0 be the number of players other than 1, 2 and j with the fortune x_2. (If x_1 = x_2, more players with this fortune count here, too.) There are four parts.

**Case 3a: x_j = x_2.** Then x + p and x - p are the same multiset, and x + p + c is the same multiset as x + c: in both, 1, 2 and j have x_1 + 1, x_2 and x_2 - 1 in some order. Let A = Phi(x + c). By Lemma 1, Phi(x) = r_g A and Phi(x + p) = r_(g-1) A. By (1), 2 C(2) r_g = 1 + r_g r_(g-2), and by (2) for h = g - 1, r_g r_(g-2) = r_(g-1) - r_g + r_g r_(g-1). So

    G_p(x) = A [ 2 C(2) r_g - 2 r_(g-1) ] = A (1 - r_(g-1)) (1 - r_g),                                              (7)

and this is in P_2 by (a).

**Case 3b: n = 0 and x_j <= x_2 - 2.** We reduce this to Cases 3c, 3d and 2. In x - p the players 1, 2, j have x_1, x_2 - 1 and x_j + 1 <= x_2 - 1, and as n = 0 all others have at most x_2 - 1. So c is a top pair of x, of x + p and of x - p, and (3) holds at these three states. Let p = (2, j) be fixed. As D_p D_c = D_c D_p,

    2 C(2) G_p(x) = 2 C(2) D_c Phi(x) - D_p D_c Phi(x) = D_c (2 C(2) Phi - D_p Phi)(x) = G_p(x + c) + G_p(x - c).      (8)

That is, G_p(x) = (z/2) (G_p(x + c) + G_p(x - c)). Consider the states x + kc for integers k. As long as player 1 is not poorer than player 2, and player 2 has more than x_j + 1 and more than every player other than 1, 2 and j, the state is in Case 3b, and (8) holds there. Let k change by +1 or -1 with probability 1/2 each until the state leaves this range, which is finite. It leaves the range at one of two states.

- *End 1: player 2 has come down* to x_j + 1, or to the fortune of a player other than 1, 2 and j, and player 1 is not poorer. Then p = (2, j) is in Case 3c or 3d below.
- *End 2: player 1 has become poorer than player 2.* One step before, the difference of player 1 and player 2 was 0 or 1, and player 2 had some b with x_j <= b - 2 and all others at most b - 1. So now it is -2 or -1. If it is -1, player 2 has b + 1 and player 1 has b. If it is -2, player 2 has b + 1 and player 1 has b - 1. In both cases player 2 is the only richest, player 1 holds the second largest value, perhaps with others, and x_j is smaller than this value. So p = (2, j) is in Case 2.

By the equation G_p = (z/2)(G_p + G_p) on the range, z^(number of steps) G_p(state) is a bounded martingale, for every z. So G_p(x) = u G_p(end 1) + v G_p(end 2), where u and v are the means of z^(number of steps) on the events that the walk ends at end 1 and at end 2. They are in P_0. So it is enough to treat Cases 3c and 3d.

**Case 3c: x_j = x_2 - 1.** Then x - p is the same multiset as x, so G_p(x) = (2 C(2) - 1) Phi(x) - Phi(x + p). Let s = g + n + 1. We compare the heights of the units of all players but player 1. For x they are: x_2, n + 1 times; x_2 - 1, n + 2 + k times, where k is the number of other players with the fortune x_2 - 1; and then lower ones. For x + p they are: x_2 + 1, once; x_2, n + 1 times; x_2 - 1, n + 1 + k times; and then the same lower ones. So, with the same product P in P_0,

    Phi(x) = P r_g r_(s+1),    Phi(x + p) = P r_(g-1) r_s,                                                       (9)

where P is the product of r_(g+1), ..., r_(g+n), of r_(s+2), ..., r_(s+n+k+2), and of the factors of the lower units. For g >= 1 this is the definition of Phi. For g = 0 player 2 is the only richest player of x + p, and Lemma 1 with h = -1 gives the same formula.

Write a = r_(g-1), b = r_g, c' = r_(g+1). By (1) and (2), 2 C(2) b = 1 + b r_(g-2) = 1 + a - b + ab, and r_s = r_(s+1) (1 + delta_s). So

    G_p(x) = P r_(s+1) [ 1 - 2b + ab - a delta_s ].

By (2), b - c' = c' (a - b), so a c' = b - c' + b c'. Hence 1 - 2b + ab - a delta_(g+1) = 1 - 2b + ab - a(b - c') = 1 - 2b + a c' = (1 - b)(1 - c'), and

    G_p(x) = P r_(s+1) [ (1 - r_g)(1 - r_(g+1)) + r_(g-1) (delta_(g+1) - delta_s) ].                             (10)

Here delta_(g+1) - delta_s is the sum of delta_h - delta_(h+1) over h = g + 1, ..., s - 1, and delta_h - delta_(h+1) = delta_h (1 - r_(h+1)) by (2). This is in P_2. So G_p(x) is in P_2.

**Case 3d: n >= 1 and x_j <= x_2 - 2.** Let e = g + n, let M be the product of r_h over h = g + 1, ..., e - 1 (M = 1 for n = 1), and let v be the state in which player 1 has x_1 + n + 1, player 2 and the n others with the fortune x_2 have x_2 - 1, and all others, j among them, have what they have in x. Let p' = (1, j). Again we compare heights.

- From x the richest player first takes n + 1 units of height x_2, at the differences g, ..., e, and this leads to v.
- From x + p the units have the heights x_2 + 1 (once) and x_2 (n + 1 times), at the differences g - 1, g + 1, ..., e + 1, and this leads to v + p'. (For g = 0 we use Lemma 1 with h = -1 for the first step.)
- From x - p there are n units of height x_2, as x_j + 1 <= x_2 - 1, at the differences g, ..., e - 1, and this leads to v - p'.

So

    Phi(x) = M r_g r_e Phi(v),   Phi(x + p) = M r_(g-1) r_e r_(e+1) Phi(v + p'),   Phi(x - p) = M r_g Phi(v - p').        (11)

At v player 1 is the only richest, the second largest value is x_2 - 1, and x_j < x_2 - 1. So p' is in Case 2 at v, and G_(p')(v) is in P_2. In v - p' player 1 has x_1 + n, the next n + 1 >= 2 players have x_2 - 1, and j has x_j + 1 <= x_2 - 1. So the first two differences there are e + 1 and e + 2, and with w = (v - p')^(2), Phi(v - p') = r_(e+1) r_(e+2) Phi(w). Let

    d = r_(e+1) r_(e+2) ( Phi(v + p') - Phi(w) ).

The state v + p' arises from v - p' by moving two units from j to player 1, so d is in P_1 by Lemmas 3 and 4. Now put 2 C(2) Phi(v) = G_(p')(v) + Phi(v + p') + Phi(v - p') and (11) into G_p(x), and then Phi(v - p') = r_(e+1) r_(e+2) Phi(v + p') - d:

    G_p(x) = M [ r_g r_e G_(p')(v) + r_g (1 - r_e) d + X Phi(v + p') ],                                           (12)
    X = r_g r_e (1 - r_(e+1)) - r_g r_(e+1) r_(e+2) (1 - r_e) - r_e r_(e+1) delta_g.

The first two terms in the bracket are in P_2. What is left is

**Lemma 6.** X is in P_2 for e > g >= 0.

*Proof.* By (2), r_e = r_(e+1) (1 + delta_e), so r_g r_e (1 - r_(e+1)) = r_(e+1) r_g (1 + delta_e - r_e), and

    X/r_(e+1) = r_g (1 - r_(e+2)) (1 - r_e) + r_g delta_e - r_e delta_g.

By (2), delta_h = r_h delta_(h-1) for every h; here also h = 0 is used, with delta_(-1) = r_(-2) - r_(-1) = (1 - z)/z. So delta_e = r_e delta_(e-1), delta_g = r_g delta_(g-1), and

    X/r_(e+1) = r_g [ (1 - r_(e+2)) (1 - r_e) - r_e (delta_(g-1) - delta_(e-1)) ].

Again by (2), delta_(h-1) - delta_h = delta_(h-1) (1 - r_h) = (1 - r_e) delta_(h-1) - delta_(h-1) (r_h - r_e). Add this over h = g, ..., e - 1. The sum of the delta_(h-1) is r_(g-2) - r_(e-2). So

    X/r_(e+1) = r_g (1 - r_e) J + r_e sum_{h=g}^{e-1} r_g delta_(h-1) (r_h - r_e),                                 (13)
    J = 1 - r_(e+2) - r_e r_(g-2) + r_e r_(e-2).

By (1), r_e r_(e-2) = (2/z) r_e - 1, so J = (r_e - r_(e+2)) + r_e (2/z - 1 - r_(g-2)).

*g >= 1.* 2/z - 1 - r_(g-2) = 2(1 - z)/z + (1 - r_(g-2)), and r_e/z is in P_0 by (a). So J is in P_1. In the sum, delta_(h-1) with h >= 1 and r_h - r_e are in P_1. So both parts of (13) are in P_2.

*g = 0.* As r_(-2) = 1/z, 2/z - 1 - r_(-2) = (1 - z)/z, and J is in P_1 again. In the sum the term for h = 0 is r_0 delta_(-1) (r_0 - r_e) = (1 - z) (r_0 - r_e), and this is in P_2. The terms with h >= 1 are as before.

So X/r_(e+1) is in P_2, and so is X. QED

With Lemma 6, G_p(x) is in P_2 in Case 3d. This proves Lemma 5, and with it (4) and Theorem 1. QED

## 6. Remarks

- Theorem 1 with phi(t) = t^2 contains the statement of Grigorescu and Yao that the two largest fortunes give the largest variance, because E T is the same for all strategies. Their Theorem 1 says more about the variance: no other rule attains it. That part is not shown here.
- Together with PROOF_CONVEX.md: for every start and every strategy T lies, in the convex order, between the times of the two rules "closest pair" and "two largest fortunes", and both laws are those of sums of independent hitting times.
- G_p(x) is often not in P_1. So P(T^ <= t) is in general not the largest or the smallest chance over all strategies for a fixed t; the convex order is the right statement.

## 7. What the programs check

`verify_top_pair.py` goes back to the rules of the game: for all states with N <= 16 and all t <= 101 it finds the smallest value of E min(T, t) over all strategies by dynamic programming, and it checks that every top pair attains it and that the law of T^ is that of Theorem 2. `check_top_pair.py` tests (1) to (13), Lemmas 1 to 6, Proposition 2, the example and every case of the proofs of Lemmas 4 and 5 on small cases. It takes r_h from the walk of tau_h, and the law of T^ from the rules of the game; both are power series with integer coefficients after multiplying by 2^t, and they are compared up to a fixed power of z. So the memberships in P_1 and P_2 are tested for the first coefficients only.
