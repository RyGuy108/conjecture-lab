# Proof: the closest pair makes the time to ruin smallest in the convex order

This file is a second proof beside PROOF.md. It shows more than Theorem 1 there (all convex functions of T at once, not only the square) and finds the law of T under the closest pair. It does not use PROOF.md, except for the closed formula in section 8.

**Game.** As in STATEMENT.md. K >= 2 players hold fortunes that are integers >= 0, N units in all. A player is *alive* if the fortune is positive. While at least two players are alive, a *strategy* picks two alive players, using the past and extra randomness if it likes, but not the coming flips; a fair coin is flipped, and the loser gives one unit to the winner. T is the number of rounds until one player has all N units. A pair of alive players is *closest* if no other pair of alive players has a smaller difference of fortunes. T* is the time T when a closest pair plays in every round, ties being broken in any way at all.

**Theorem 1.** For every start, every strategy and every t >= 0, E min(T, t) <= E min(T*, t). Hence E phi(T*) <= E phi(T) for every convex function phi for which the means exist: T* is the smallest in the convex order.

**Theorem 2.** Let 0 < z < 1 and let theta > 0 be the number with cosh(2 theta) = 1/z. From the start, let the richer player of a closest pair win every round until one player has everything, and let g_1, ..., g_L be the differences of the pairs that play. Then

    E z^(T*) = product over i of cosh(g_i theta) / cosh((g_i + 2) theta).

So T* has the law of a sum of independent times tau_(g_1) + ... + tau_(g_L), where tau_h is the first time at which a walk with steps +2 and -2, each with probability 1/2, started at h, is at h + 2 or at -(h + 2).

*The second sentence of Theorem 1 follows from the first.* A round in which fortunes p and q play changes the sum of the squares by 2(p - q) + 2 or by -2(p - q) + 2, so by 2 in the mean. From every state and for every strategy the game ends within N^2 rounds with probability at least 2^(-N^2), because the sum of the squares grows by at least 2 as long as the richer of the two wins (either one, if they are equal). So T has moments of all orders, and E T = (N^2 - sum x_i^2)/2 for every strategy. With (T - t)^+ = T - min(T, t) the first sentence says that E (T - t)^+ is smallest for T*, for every t >= 0. For a convex phi on {0, 1, 2, ...}

    phi(T) = phi(0) + (phi(1) - phi(0)) T + sum_{t >= 1} (phi(t+1) - 2 phi(t) + phi(t-1)) (T - t)^+ ,

and the coefficients in the sum are >= 0. QED

## 1. Notation

**States.** x = (x_1, ..., x_K) gives the fortunes player by player. It is *not* sorted. All functions of states below are symmetric, so only the multiset of the fortunes matters. e_u is the unit vector of player u. For an ordered pair p = (u, v) of different players, x + p means x + e_u - e_v and x - p means x - e_u + e_v. Q(x) is the sum of the squares; if x_u >= x_v then Q(x + e_u - e_v) >= Q(x) + 2. A state is *final* if only one player is alive. Final states have the largest Q, namely N^2. For a state that is not final, m(x) is the least difference |x_a - x_b| over all pairs of alive players.

**Functions of z.** C(k) = cosh(k theta) and S(k) = sinh(k theta), so C(2) = 1/z. For every integer h let

    r_h = C(h) / C(h + 2).      So r_(-1) = 1, r_0 = z, r_(-2) = 1/z.

As C(h + 2) + C(h - 2) = 2 C(2) C(h),

    2 C(2) = 1/r_h + r_(h-2)                       for every h.                          (1)

As C(h - 1) C(h + 2) - C(h) C(h + 1) = (C(3) - C(1))/2 = S(1) S(2),

    r_(h-1) - r_h = S(1) S(2) / (C(h + 1) C(h + 2))   for every h,                       (2)
    r_h - r_(h+1) = r_(h+1) (r_(h-1) - r_h)           for every h.                       (3)

(3) is (2) for h + 1, divided by (2).

**Hitting times.** Let 0 <= A <= B with A = B mod 2, B >= 1, and let W be the walk with steps +2 and -2 from A. z^n C(W_n) is a martingale, because the mean of C(w + 2) and C(w - 2) is C(2) C(w) = C(w)/z. It is bounded up to the first time at which |W| = B. So C(A)/C(B) is the generating function (the mean of z^time) of that time. With A = h and B = h + 2: r_h is the generating function of tau_h, for h >= 0.

**Orders.** For k = 0, 1, 2 let P_k be the set of the power series F in z, convergent on (0, 1), such that F/(1 - z)^k has only coefficients >= 0. Sums of members of P_k are in P_k. P_k is a part of P_(k+1), because dividing by 1 - z means taking partial sums. The product of a member of P_j and a member of P_k is in P_(j+k). If F and G are the generating functions of times U and V, then F - G is in P_1 exactly if P(U <= t) >= P(V <= t) for all t. We need:

- (a) r_h is in P_0 and 1 - r_h is in P_1, for h >= -1.
- (b) r_(h-1) - r_h is in P_1, for h >= 0.

(a) is clear, as r_h is the generating function of a time (for h = -1 of the time 0). For (b), S(1) S(2) = 2 S(1)^2 C(1) = (C(2) - 1) C(1) = ((1 - z)/z) C(1). Let o be the odd and e the even one of the numbers h + 1 and h + 2. By (2),

    (r_(h-1) - r_h)/(1 - z) = (1/z) (C(1)/C(o)) (C(0)/C(e)).

Both brackets are generating functions of hitting times. As e >= 2, the second time is at least 1, so its generating function is divisible by z.

**Two facts about moves.**

- **(U)** If u and v are alive in x and x_u >= x_v, then in x + e_u - e_v every pair of players that are alive in x has a difference >= m(x) - 1. Indeed the difference of u and v grows by 2, and all others change by at most 1.
- **(W)** Let two states differ only in the fortunes of three players, (a_1, a_2, a_3) and (b_1, b_2, b_3), with the same sum. If max a >= max b and min a <= min b, then the first state majorizes the second. This is majorization for triples, and it is kept when the same entries are added on both sides.

## 2. The function Phi

**Lemma 1.** There is exactly one function Phi on the states with N units such that Phi = 1 at final states and

    Phi(x) = r_g Phi(x + e_u - e_v)    for *every* closest pair (u, v) of x, where x_u - x_v = g >= 0.        (4)

*Proof.* There is at most one, by going down from the largest Q. For existence we show, by induction from large Q to small Q, that r_g Phi(x + c) has the same value for all closest pairs c of x. (We always write c with the richer player first.) So let c and c' be closest pairs of x, and assume that Phi is defined at all states with a larger Q and that (4) holds there. Phi is symmetric at these states: (4) and the value at final states do not change when the players are numbered in another way, and Phi is determined by them. We show Phi(x + c) = Phi(x + c').

*g = 0.* If both pairs have the same fortune, x + c and x + c' are the same multiset, and Phi is symmetric there. If not, the four players are different, and c' has the difference 0 in x + c, c has the difference 0 in x + c'. So Phi(x + c) = r_0 Phi(x + c + c') = Phi(x + c').

*g >= 1.* The fortunes of the alive players are different, and the players of a closest pair are neighbours in the order of the fortunes. A *run* is a sequence a_0, a_1, ..., a_n of alive players with n >= 1 and x_(a_(k-1)) - x_(a_k) = g for all k, as long as possible. Let c_k = (a_(k-1), a_k).

- *Neighbouring pairs of one run.* In x + c_k the player a_k has the fortune x_(a_k) - 1 >= x_(a_(k+1)) >= 1, so the pair c_(k+1) is a pair of alive players there with the difference g - 1 >= 0. By (U) no difference is smaller. In x + c_(k+1) the pair c_k has the difference g - 1, again the least, and both players are alive. So by (4) Phi(x + c_k) = r_(g-1) Phi(x + c_k + c_(k+1)) = Phi(x + c_(k+1)). So all pairs of one run give the same value.
- *Two different runs* a_0, ..., a_n and b_0, ..., b_l. By the first point we may take for c the lowest pair (a_(n-1), a_n) of the first run and for c' the lowest pair of the second. From x + c play c_(n-1), ..., c_1 in this order. The states on the way are x + e_(a_k) - e_(a_n). All differences are >= g - 1 by (U), and there the next pair (a_(k-1), a_k) has the difference g - 1. So Phi(x + c) = r_(g-1)^(n-1) Phi(w) with w = x + e_(a_0) - e_(a_n). In w all differences are >= g: only pairs of a_0 with a player above it and pairs of a_n with a player below it have become smaller, by 1, and they were >= g + 1 because the run is as long as possible. The second run is as before, so its lowest pair is closest in w. Playing it, and then the other pairs of the second run upwards in the same way, gives Phi(w) = r_g r_(g-1)^(l-1) Phi(w') with w' = x + e_(a_0) - e_(a_n) + e_(b_0) - e_(b_l). So Phi(x + c) = r_g r_(g-1)^(n+l-2) Phi(w'), and this is symmetric in the two runs. QED

An ordered pair (u, v) of players is called **h-tight** at x, for an integer h >= -1, if x_u - x_v = h, all pairs of alive players of x have a difference >= h, and, in case h >= 0, u and v are alive. *Playing* the pair (u, v) means going from x to x + e_u - e_v.

**Lemma 2.** If (u, v) is h-tight at x, then Phi(x) = r_h Phi(x + e_u - e_v).

*Proof.* For h >= 0 this is (4). For h = -1, x + e_u - e_v is x with the fortunes of u and v exchanged, and r_(-1) = 1. QED

**Proposition 3.** For every state, x is not final,

    Phi(x + c) + Phi(x - c) = 2 C(2) Phi(x)    for every closest pair c of x,                                    (5)

and E_x z^(T*) = Phi(x). In particular Theorem 2 holds, and the law of T* does not depend on how ties are broken.

*Proof.* Let c = (u, v) have the difference g. By (4) Phi(x + c) = Phi(x)/r_g. We show Phi(x - c) = r_(g-2) Phi(x); then (5) is (1). If g = 0, x - c and x + c are the same multiset, and 1/r_0 = 1/z = r_(-2). If g >= 1, the pair (u, v) is (g - 2)-tight at x - c: its difference there is g - 2, the other differences are >= g - 1, and for g >= 2 both players are alive, as x_u - 1 >= 1. Playing it leads to x, and Lemma 2 applies.

By (5) and C(2) = 1/z, the mean of z Phi after a round in which a closest pair of x plays is Phi(x). So z^n Phi(state after n rounds), stopped at T*, is a bounded martingale, whichever closest pair plays each time. At the end Phi = 1. So Phi(x) = E_x z^(T*). Theorem 2 is (4) along the path that it describes. QED

*The idea behind this.* If the poorer player of a closest pair wins, the same pair is still closest. So the pair plays on until its difference is g + 2. This takes the time tau_g, and it always ends in the same state.

*Example.* From (2, 2, 2, 2) the path is 3221, 3311, 3320, 4220, 4310, 5210, 5300, 6200, 7100, 8000, with the differences 0, 0, 0, 0, 0, 1, 1, 2, 4, 6.

## 3. T* is stochastically smaller from more unequal states

**Lemma 4.** If the state y majorizes the state x (same K and N), then Phi(y) - Phi(x) is in P_1. In other words, P_y(T* <= t) >= P_x(T* <= t) for all t.

*Proof.* **Step 1: y = x + p with p = (i, j), x_i >= x_j >= 1, and no player has a fortune strictly between x_j and x_i.** Induction from large Q(x) to small Q(x). Let g = m(x) and q = x_i - x_j.

1. *q = g.* Then Phi(x) = r_g Phi(x + p), and Phi(x + p) - Phi(x) = (1 - r_g) Phi(x + p) is in P_1. From now on q > g.
2. *Some pair c = (w, i) with w not j and x_w >= x_i is closest.* In x + p the player i has one unit more, so x_w - x_i is g - 1 there, and c is (g - 1)-tight by (U). So Phi(x) = r_g Phi(x + c) and Phi(x + p) = r_(g-1) Phi(x + c + p). In x + c the player i has x_i - 1 >= x_j, and no fortune is strictly between the two. By induction,

       Phi(x + p) - Phi(x) = (r_(g-1) - r_g) Phi(x + c + p) + r_g (Phi(x + c + p) - Phi(x + c))

   is in P_1.
3. *Some pair c = (j, w) with w not i and x_j >= x_w >= 1 is closest.* The same argument. In x + p the pair c has the difference g - 1; if g >= 1, then j is alive there, as x_j - 1 >= x_w. In x + c the player j has x_j + 1 <= x_i.
4. *Neither.* Then no closest pair contains i or j. (Suppose that (i, w) is closest with x_w < x_i and w not j. Then x_w <= x_j, so the difference is >= q > g. The same for j.) Let c = (a, b) be a closest pair. In x + p all differences are >= g: only pairs (w, i) with x_w >= x_i and (j, w) with x_w <= x_j become smaller, by 1, and they were >= g + 1. So Phi(x) = r_g Phi(x + c) and Phi(x + p) = r_g Phi(x + p + c). In x + c there is still no fortune strictly between x_j and x_i: a has got one unit, and it would have to come from x_a = x_j; b has lost one, and it would have to come from x_b = x_i. In both cases there are two alive players with equal fortunes, one of them i or j, so g = 0 and they are a closest pair with i or j. By induction Phi(x + c + p) - Phi(x + c) is in P_1.

**Step 2: y = x + p with p = (i, j) and x_i >= x_j >= 1.** Induction on x_i - x_j. If a player l has x_j < x_l < x_i, then y is reached from x by the moves (i, l) and (l, j): the difference of i and l is smaller than x_i - x_j, and in x + e_i - e_l the player l has x_l - 1 >= x_j, so the difference of l and j is again smaller and >= 0. The two members of P_1 add up. If there is no such player, this is Step 1.

**Step 3: every y.** Sort both states. If y is not x, let k be the first place with y_k not equal to x_k, so y_k > x_k, and let l > k be the first place with y_1 + ... + y_l = x_1 + ... + x_l. Then y_l < x_l. Also x_(k-1) = y_(k-1) >= y_k > x_k, and x_(l+1) < x_l, because otherwise y_(l+1) <= y_l < x_l = x_(l+1), against majorization. So x + e_k - e_l is sorted. It is majorized by y, and x_k >= x_l >= 1. Its Q is larger than Q(x), so finitely many such steps lead to y, and each of them is Step 2. QED

## 4. What remains: Lemma 5

For a pair p of alive players and a function f of states let D_p f(x) = f(x + p) + f(x - p). Let f_t(x) = E_x min(T*, t). Then f_0 = 0, f_t = 0 at final states, and f_(t+1)(x) = 1 + D_c f_t(x)/2 for every closest pair c. *Theorem 1 follows if*

    D_c f_t(x) >= D_p f_t(x)    for all x that are not final, c closest, p any pair of alive players, t >= 0.          (6)

Indeed then f_(t+1)(x) = 1 + (1/2) max_p D_p f_t(x) at every x that is not final, and E_x min(T, t) <= f_t(x) for every strategy, by induction on t; at a final x both sides are 0. The induction is over all strategies and all starts at once: given the first round, what is left of the strategy is again a strategy, with the past and extra randomness as before, from the new state, so after that round the mean of min(T, t) for the rest of the game is at most f_t of the new state. The coming flip is fair and does not depend on the pair that was chosen. So if the strategy lets the pair p play first, E_x min(T, t + 1) <= 1 + D_p f_t(x)/2 <= f_(t+1)(x), and if it chooses p at random, the same holds for the mean over p. (This is for whole t. Between whole numbers both sides of Theorem 1 are linear in t, since T is a whole number.)

As f_t = sum_{s < t} P(T* > s), the sum of f_t z^t over all t >= 0 is z (1 - Phi)/(1 - z)^2. Let

    E_p(x) = D_p Phi(x) - 2 C(2) Phi(x) = D_p Phi(x) - D_c Phi(x)      (by (5)).

Then

    sum_{t >= 0} (D_c f_t(x) - D_p f_t(x)) z^t = z E_p(x)/(1 - z)^2.                                              (7)

So (6), and with it Theorem 1, follows from

**Lemma 5.** E_p(x) is in P_2 for every state x that is not final and every pair p of alive players.

(E_p(x) is a power series in z, because C(2) = 1/z and Phi(x) is divisible by z if x is not final.)

## 5. Proof of Lemma 5: the first two cases

Write p = (i, j) with x_i >= x_j >= 1, q = x_i - x_j, g = m(x) and y = x - p. The proof is by induction from large Q(x) to small Q(x), and for the same x from small q to large q. If q = g, then p is closest and E_p(x) = 0 by (5). So let q >= g + 1.

### Case A: g >= 1, and there is a closest pair (i, l) or (l, j) with x_j < x_l < x_i

*c = (i, l) is closest.* Let p' = (l, j). Its difference is q - g < q, and it is >= g. In x + p' = x + e_l - e_j the pair c has the difference g - 1 and is (g - 1)-tight, by (U). Playing it leads to x + e_i - e_j = x + p. In y = x - e_i + e_j the pair c has the difference g - 1, too, and it is (g - 1)-tight: p has the difference q - 2 >= 2g - 2 >= g - 1 there, and the other differences are >= g - 1. Playing it leads to x - e_l + e_j = x - p'. So

    Phi(x + p') = r_(g-1) Phi(x + p),    Phi(x - p) = r_(g-1) Phi(x - p'),
    E_p(x) - E_(p')(x) = (1 - r_(g-1)) (Phi(x + p) - Phi(x - p')).

By (W) x + p majorizes x - p': the triples of i, l, j are (x_i + 1, x_l, x_j - 1) and (x_i, x_l - 1, x_j + 1). So by Lemma 4 the right side is a product of two members of P_1, and it is in P_2. E_(p')(x) is in P_2 by induction.

*c = (l, j) is closest.* Let p' = (i, l). In x + p' the pair c has the difference g - 1; it is (g - 1)-tight, as l has x_l - 1 >= x_j >= 1. Playing it leads to x + p. In y it is (g - 1)-tight as before, and playing it leads to x - e_i + e_l = x - p'. So the same formula holds, and (x_i + 1, x_l, x_j - 1) majorizes (x_i - 1, x_l + 1, x_j).

### Preparations for the other cases

From now on we are not in Case A. Then a closest pair that contains i is a pair of i and a player w with x_w = x_i + g, and one that contains j is a pair of j and a player w with x_w = x_j - g. Indeed, any other closest pair of i has its second player below i. If this player is strictly between x_j and x_i, we are in Case A if g >= 1, and g = 0 is impossible. If its fortune is at most x_j, the difference is >= q > g. The same for j.

**The groups at i and j.** Let w_0 = i, and let w_1, ..., w_n be the alive players that continue upwards from i in steps of g, x_(w_k) - x_(w_(k-1)) = g, as far as possible. (If g = 0, these are all other players with the fortune x_i, in any order.) Let R1 = {w_1, ..., w_n}; it can be empty. In the same way let v_0 = j, and let R2 = {v_1, ..., v_l} be the alive players that continue downwards from j in steps of g. A closest pair with a player in {i} u R1 has both players there, and the same holds for {j} u R2. A player of the first group and one of the second differ by at least q > g.

**(8)** *If q >= g + 2, then m(y) >= g, and every closest pair (w, i) or (j, w) of x has the difference g + 1 in y.* Only these pairs become smaller from x to y: p, by 2, and it is q - 2 >= g now; pairs (i, l) and (l, j) with x_j < x_l < x_i, by 1, and they were >= g + 1; and pairs of i with a player at or below x_j other than j, or of j with a player at or above x_i other than i, which were >= q >= g + 2.

**(9)** *If q = g + 1, then no player is strictly between x_j and x_i, p is (g - 1)-tight at y, and Phi(y) = r_(g-1) Phi(x).* A player strictly between would have two differences >= g + 1 that add up to g + 1. (They are >= g + 1 outside Case A if g >= 1; if g = 0 they would add up to 1 and be positive.) In y the pair p has the difference q - 2 = g - 1, the other differences are >= g - 1, and if g >= 1 then x_i - 1 >= x_j >= 1.

### Case B: there is a closest pair c = (a, b) with a and b outside {i, j} u R1 u R2

We show E_p(x) = r_g E_p(x + c). The fortunes of i and j are the same in x + c, so induction gives the claim. Three equations are needed.

- *Phi(x) = r_g Phi(x + c).* This is (4).
- *Phi(x + p) = r_g Phi(x + p + c).* From x + p play (w_1, w_0), (w_2, w_1), ..., (w_n, w_(n-1)) and then (v_0, v_1), ..., (v_(l-1), v_l). The states on the way are x + e_w - e_v with w in {i} u R1 and v in {j} u R2. By (U) all differences are >= g - 1, and the pair that plays has the difference g - 1. So all these pairs are (g - 1)-tight. (If g = 0 they are exchanges.) The last state is s = x + e_(w_n) - e_(v_l). In s all differences are >= g, because no alive player is at the distance g above w_n or below v_l. So c is g-tight at s.
  Now play the same pairs from x + p + c. The states on the way are x + c + e_w - e_v. Compared with x, a pair loses at most 1 through c and at most 1 through e_w - e_v, and it loses 2 only if it joins a or b with a player of the two groups. Such a pair is not closest in x, so it was >= g + 1. So all differences are >= g - 1, and the pairs that play are (g - 1)-tight again. The last state is s + c. Together Phi(x + p) = r_(g-1)^(n+l) Phi(s) = r_(g-1)^(n+l) r_g Phi(s + c) = r_g Phi(x + p + c).
- *Phi(y) = r_g Phi(y + c).* If q >= g + 2, then m(y) >= g by (8), and c is g-tight at y. If q = g + 1, then Phi(y) = r_(g-1) Phi(x) by (9). In y + c the pair p is (g - 1)-tight, too. Indeed, a pair that loses 2 from x to y + c is a pair (i, a) with x_a < x_i or a pair (b, j) with x_b > x_j. No player is strictly between x_j and x_i, and a and b are not in the two groups, so x_a <= x_j or x_b >= x_i, the difference was >= q = g + 1, and it is >= g - 1 now. Playing p leads from y + c to x + c. So Phi(y + c) = r_(g-1) Phi(x + c), and the claim follows from the first equation.

## 6. Proof of Lemma 5: the other cases

Now every closest pair of x lies in {i} u R1 or in {j} u R2, so n >= 1 or l >= 1.

**The mirror image.** In what follows we write out the case n >= 1, with a player t = w_n who wins. The case l >= 1 is its mirror image. There "above" and "below" change places, winning a unit and losing a unit change places, i and j change places, and w_k is replaced by v_k. A pair is still written with the richer player first, so (w_1, i) becomes (j, v_1), (w_k, w_(k-1)) becomes (v_(k-1), v_k), and p stays p. Every statement below on differences is about "the players above" or "the players below" and turns into the other one. The states of the proof become

| here | mirror image |
| --- | --- |
| t = w_n, x' = x + e_t - e_i | t = v_l, x' = x + e_j - e_t |
| x' + p = x + e_t - e_j | x' + p = x + e_i - e_t |
| x' - p = y + e_t - e_i | x' - p = y + e_j - e_t |
| zeta = y + e_w - e_(l_1) in Case E1 | zeta = y + e_(l_(m-1)) - e_v |
| y* = y + e_(l_s) - e_j in Case E3 | y* = y + e_i - e_(l_s) |

The one thing that has no mirror image is that a player at 0 is out. It does no harm. A player who is not alive puts no condition on differences. And a pair that plays at a difference h >= 0 consists of alive players: it is a pair of neighbours at or below j, or between i and j. If h = g - 1 >= 0, the lower player of the pair is alive in x and has lost nothing so far, and the upper one is not poorer than the lower one. If h >= g, the same holds. In x' the player j has x_j + 1 and i has x_i, so both are alive.

**First steps.** Let n >= 1, t = w_n, x' = x + e_t - e_i, A = Phi(x' + p), B = Phi(x' - p). From x play (w_1, i), which is g-tight, and then (w_2, w_1), ..., (w_n, w_(n-1)); the states are x + e_(w_k) - e_i, and these pairs are (g - 1)-tight by (U). From x + p play (w_1, i), ..., (w_n, w_(n-1)); the states are x + e_(w_k) - e_j, and all of them are (g - 1)-tight by (U). So

    Phi(x) = r_g r_(g-1)^(n-1) Phi(x'),    Phi(x + p) = r_(g-1)^n A.                                              (10)

In x' the player i has x_i - 1 >= x_j >= 1, so p is a pair of alive players with the difference q - 1 there, and Q(x') > Q(x). So E_p(x') is in P_2 by induction. The states x' + p and x' - p differ only at i and j, where they have (x_i, x_j - 1) and (x_i - 2, x_j + 1). As x_j + 1 <= x_i, the first majorizes the second, and A - B is in P_1 by Lemma 4.

### Case C: q = g + 1

In x' the pair p has the difference g, and no difference is smaller: only pairs of t with a player above and pairs of i with a player at or below x_j other than j have become smaller, by 1, and they were >= g + 1. So Phi(x') = r_g A. By (10) and (9), Phi(x) = r_g^2 r_(g-1)^(n-1) A and Phi(y) = r_(g-1) Phi(x). So

    E_p(x) = r_(g-1)^(n-1) A ( r_(g-1) + r_(g-1) r_g^2 - 2 C(2) r_g^2 ).

By (1), 2 C(2) r_g^2 = r_g + r_g^2 r_(g-2). So the bracket is (r_(g-1) - r_g) - r_g^2 (r_(g-2) - r_(g-1)), and by (3) for h = g - 1, r_g (r_(g-2) - r_(g-1)) = r_(g-1) - r_g. So

    E_p(x) = r_(g-1)^(n-1) (r_(g-1) - r_g) (1 - r_g) A,

and this is in P_2 by (a) and (b).

### Case D: q >= g + 2 and n >= 2

By (8), in y all differences are >= g, (w_1, i) has the difference g + 1, and (w_2, w_1) has g. Play (w_2, w_1), which is g-tight, and then (w_3, w_2), ..., (w_n, w_(n-1)); the states are y + e_(w_k) - e_(w_1), and these pairs are (g - 1)-tight by (U). In the last state y + e_t - e_(w_1) the pair (w_1, i) has the difference g, and all differences are >= g. From y to this state two kinds of pairs become smaller, by 1: pairs of t with a player above, which were >= g + 1, and pairs of w_1 with a player who has less than w_1 in y. Such a player is i, with g + 1 in y; or j, with g + q - 1 >= g + 1 in y; or a player l whose fortune is the same in x and y and below x_i, and then the difference is g + x_i - x_l >= g + 1. So (w_1, i) is g-tight, and playing it leads to y + e_t - e_i = x' - p. So Phi(y) = r_g^2 r_(g-1)^(n-2) B, and with (10)

    E_p(x) = r_g r_(g-1)^(n-1) E_p(x') + r_(g-1)^(n-2) (r_(g-1) - r_g) (r_(g-1) A - r_g B).

Here r_(g-1) A - r_g B = (r_(g-1) - r_g) A + r_g (A - B) is in P_1, so E_p(x) is in P_2.

### Case E: q >= g + 2, and R1 and R2 have at most one player each

Let w = w_1 = t and c = (w, i), so x' = x + c. By (10), Phi(x) = r_g Phi(x') and Phi(x + p) = r_(g-1) A, so

    E_p(x) = r_g E_p(x') + (r_(g-1) - r_g) A + Phi(y) - r_g B,    where B = Phi(x' - p) = Phi(y + c).                (11)

We need Phi(y). Let i = l_0, l_1, ..., l_m = j be the player i, then the players with a fortune strictly between x_j and x_i, richer ones first, and then j. (Two equal fortunes strictly between would give g = 0 and a closest pair outside the groups, which is Case B.) Let e_k be the difference of l_(k-1) and l_k in y. If m = 1, then e_1 = q - 2 >= g. If m >= 2, then e_1 >= g and e_m >= g, and e_k >= g + 1 for 1 < k < m, because only pairs in the two groups are closest in x. The other differences of neighbours in y are >= g + 1; (w, i) has exactly g + 1; and j and the next alive player below j have g + 1 if R2 is not empty and at least g + 2 if R2 is empty.

(*Neighbours* are players next to each other in the order ..., w, i, l_1, ..., l_(m-1), j, ... of the fortunes in y. In all states below this order stays weakly right, or, if g = 0, one pair has the difference -1, and this is the pair that plays next. So whether a pair is tight can be read off the differences of neighbours.)

**Choice of the side.** If R1 and R2 have one player each, e_m = g and e_1 >= g + 1, we pass to the mirror image, where e_1 and e_m change places. So we may assume: *if R2 is not empty and e_m = g, then e_1 = g.*

**Case E1: m >= 2 and e_1 = g.** Let zeta = y + e_w - e_(l_1), which is x' + e_j - e_(l_1), and Z = Phi(zeta).

- *Phi(y) = r_g^2 Z.* The pair (i, l_1) is g-tight at y and leads to y_1 = y + e_i - e_(l_1). There (w, i) has the difference g and (l_1, l_2) has e_2 - 1. If e_2 >= g + 1, all differences in y_1 are >= g, so (w, i) is g-tight and leads to zeta. If e_2 = g, then m = 2 and l_2 = j. Then (l_1, j) is (g - 1)-tight at y_1 and leads to y + e_i - e_j = x, so Phi(y) = r_g r_(g-1) Phi(x) = r_g^2 r_(g-1) Phi(x'). At zeta (w, i) has g + 2, (i, l_1) has g + 1 and (l_1, j) has g - 1; the difference above w is >= g, and those below j are as in y. So (l_1, j) is (g - 1)-tight at zeta and leads to y + e_w - e_j = x', and Z = r_(g-1) Phi(x').
- *B = r_(g-1) Z.* In y + c the pair (w, i) has g + 3, (i, l_1) has g - 1, the difference above w is >= g, and the others are >= g. So (i, l_1) is (g - 1)-tight, and it leads to zeta.

So Phi(y) - r_g B = -r_g (r_(g-1) - r_g) Z, and by (11)

    E_p(x) = r_g E_p(x') + (r_(g-1) - r_g) (A - r_g Z).

x' + p majorizes zeta by (W): with (a, b, c) = (x_i - 1, x_(l_1), x_j), the fortunes of i, l_1 and j in x', we have a >= b >= c + 1, and the triples are (a + 1, b, c - 1) and (a, b - 1, c + 1). So A - r_g Z = (A - Z) + (1 - r_g) Z is in P_1.

**Case E2: e_m = g and e_1 = ... = e_(m-1) = g + 1** (for m = 1 this says e_1 = g). For m >= 2, R2 is empty by the choice of the side.

- *Phi(y) = r_g^(m+1) Phi(x').* Play (l_(m-1), l_m), (l_(m-2), l_(m-1)), ..., (l_0, l_1). The state before the step (l_(k-1), l_k) with k < m is y + e_(l_k) - e_j. There this pair has the difference e_k - 1 = g, the difference below j is >= g, and no other difference of neighbours is smaller than in y. (For the difference below j nothing more is needed here: it is >= g + 1 in y by what was said above, and j has lost one unit. As R2 is empty for m >= 2, it is even >= g + 1 after that, which is used in Case E3.) So all m steps are g-tight. The last state is y + e_i - e_j = x, and Phi(x) = r_g Phi(x').
- *B = r_g^(m-1) r_(g-1) Phi(x').* Play the same pairs from y + c. If m = 1, then (i, j) has the difference g - 1 in y + c and all others are >= g, so one (g - 1)-tight step leads to x + c = x'. If m >= 2, then (i, l_1) has the difference g in y + c. The steps with k >= 2 are g-tight as before: until the end of the step k = 2 the player l_1 has not changed, so (i, l_1) still has g; the difference above w is >= g and the one below j is >= g + 1. Before the last step the state is y + c + e_(l_1) - e_j, where (i, l_1) has g - 1 and the others are >= g. So the last step is (g - 1)-tight, and it leads to x'.

So Phi(y) - r_g B = -r_g^m (r_(g-1) - r_g) Phi(x'), and by (11)

    E_p(x) = r_g E_p(x') + (r_(g-1) - r_g) (A - r_g^m Phi(x')).

As x' + p majorizes x', A - r_g^m Phi(x') = (A - Phi(x')) + (1 - r_g^m) Phi(x') is in P_1.

**Case E3: the rest.** Then e_1 >= g + 1. Either e_m >= g + 1, and we put s = m. Or e_m = g; then m >= 2, R2 is empty, and some e_k with k < m is >= g + 2, and we let s be the largest such k, so 1 <= s <= m - 1.

- *Phi(y) = r_(g+1) B.* Let y* = y + e_(l_s) - e_j, so y* = y if s = m. The m - s steps (l_(m-1), l_m), ..., (l_s, l_(s+1)) lead from y to y*, and all of them are g-tight as in Case E2. So Phi(y) = r_g^(m-s) Phi(y*). They also lead from y + c to y* + c, and all of them are g-tight there: the only difference of neighbours between i and j that is smaller than from y is that of (i, l_1), which is e_1 - 1 >= g, and it becomes smaller once more only at the end, if s = 1, and then e_1 >= g + 2. So B = r_g^(m-s) Phi(y* + c).
  At y* all differences of neighbours are >= g + 1. For s = m this is the assumption. For s < m, (l_(s-1), l_s) has e_s - 1 >= g + 1; the pair (l_s, l_(s+1)) has e_(s+1) + 1 >= g + 1, or e_(s+1) + 2 if s + 1 = m; the pairs (l_(k-1), l_k) with s + 1 < k < m have g + 1 as in y; (l_(m-1), j) has e_m + 1 = g + 1 or more; and the difference below j is at least (g + 2) - 1. The pair (w, i) has exactly g + 1. So (w, i) is (g + 1)-tight at y*, and Phi(y*) = r_(g+1) Phi(y* + c).

By (3), Phi(y) - r_g B = -(r_g - r_(g+1)) B = -(r_(g-1) - r_g) r_(g+1) B, and by (11)

    E_p(x) = r_g E_p(x') + (r_(g-1) - r_g) (A - r_(g+1) B),

where A - r_(g+1) B = (A - B) + (1 - r_(g+1)) B is in P_1.

In every case E_p(x) is in P_2. This proves Lemma 5, and with it (6) and Theorem 1. QED

## 7. Remarks

- Theorem 1 contains the statement of PROOF.md that a closest pair gives the least variance, because E T is the same for all strategies and phi(t) = t^2 is convex.
- For K >= 4 a closest pair is not always the only best choice. At (4, 3, 1, 1) the closest pair has the difference 0, and playing 4 against 3 is exactly as good for all t: this is Case B with E_p(x) = r_0 E_p(4, 3, 2, 0), and in (4, 3, 2, 0) the pair (4, 3) is closest.

## 8. A closed formula for the differences

For M >= 1 let C_M(x) be the maximum over partitions in PROOF.md, and let C_0(x) = N^2 - sum x_i^2 (the same maximum for M = 0).

**Corollary 6.** The number of i with g_i = h in Theorem 2 is n_h(x) = (C_h(x) - 2 C_(h+1)(x) + C_(h+2)(x))/2, for every h >= 0.

*Proof.* Let s_M(d) = [d >= M] + [d >= M + 1]. By Theorem 2 of PROOF.md, C_M(x) is the mean of the sum of s_M(d_t) over the rounds when a closest pair always plays, d_t being the difference before round t. Let a pair play on until its difference has grown from h to h + 2 (this is always a closest pair). In this passage d_t = |W_t| for the walk W of tau_h. Let psi(d) = -(|d| - M)^2/2 for |d| >= M, and for |d| < M let psi(d) = 0 if d = M mod 2 and -1/2 if not. Then psi(d) - (psi(d + 2) + psi(d - 2))/2 = s_M(|d|) for every integer d. So the mean of the sum over a passage is psi(h) - psi(h + 2) = 2 max(h + 1 - M, 0), and

    C_M(x) = 2 sum_h n_h max(h + 1 - M, 0)      for M >= 1.

For M = 0 the same holds: C_0(x) = 2 E T* and E tau_h = h + 1, because W_n^2 - 4n is a martingale. Second differences in M give n_h. QED

## 9. What is not shown

- Which other strategies are best, for one t or for all t.
- That the two largest fortunes make E min(T, t) smallest. It held in every case computed (RESULT.md).
- The constrained problem of the source, where a chosen pair plays on until one of the two is ruined.

## 10. What the programs check

`verify_convex.py` goes back to the rules of the game: for all states with N <= 16 and all t <= 101 it finds the largest value of E min(T, t) over all strategies by dynamic programming, and it checks that every closest pair attains it and that the law of T* is that of Theorem 2. `check_convex.py` tests (1) to (11), Lemmas 1, 2, 4 and 5 and Corollary 6 on small cases. For Lemma 5 it goes through the cases as they are written here, on both sides of the mirror image, and asserts that every pair that plays is tight, that every path ends in the state named here, every majorization, and the final formula for E_p(x). Powers of the r_h are compared exactly, by their exponents; the formulas for E_p(x) are tested at three random points modulo the prime 2^61 - 1, and the membership in P_1 and P_2 by the first coefficients.
