# Proof: the closest pair gives the least variance of the time to ruin

The question is problem (7) of I. Grigorescu and Y.-C. Yao, "Maximizing the variance of the time to ruin in a multiplayer game with selection", Adv. Appl. Probab. 48 (2016) 610-630, doi:10.1017/apr.2016.17.

**Game.** K >= 2 players hold fortunes that are integers >= 0, with N units in all. In each round a *strategy* chooses two players with positive fortunes, a fair coin is flipped, and the loser gives one unit to the winner. The strategy may use the past and extra randomness, but not
the coming flips. The game ends at the time T when one player has all N units.

A *state* is written a = (a_1, ..., a_K) with a_1 >= ... >= a_K >= 0; who holds which fortune does not matter. A pair of players with positive fortunes is a *closest pair* if no other such pair has a smaller difference of fortunes. An integer sequence x_1 >= ... >= x_K >= 0 with sum N *majorizes* a if
x_1 + ... + x_k >= a_1 + ... + a_k for every k.

For M >= 1 let

    C_M(a) = max ( N^2 - sum_i x_i^2 - 2M sum_i (i - 1) x_i )   over all x that majorize a.

**Theorem 1.** For every start a, a strategy that always plays a closest pair has the least variance of T among all strategies. This least variance is

    V(a) = sum_{M >= 1} M C_M(a).

**Theorem 2.** Let d_t be the difference of the two fortunes that play in round t, before the flip, and s_M(d) = [d >= M] + [d >= M + 1], where [..] is 1 if the condition holds and 0 if not. For every strategy and every M >= 1, the mean of sum_{t <= T} s_M(d_t) is at least C_M(a), with equality if a closest pair always plays.

Theorem 1 answers the question. Example: V(2, 2, 1) = 22, the value that the source finds for another strategy; always playing the two smallest fortunes gives 24 there.

## 1. From the variance to Theorem 2

*The game ends.* If in each round the richer of the two wins (either one, if they are equal), the sum of the squares of the fortunes grows by at least 2 each time, so the game is over within N^2 rounds. So from every state and for every strategy the game ends within N^2 rounds with probability at
least 2^(-N^2), and T has moments of all orders.

*Theorem 1 follows from Theorem 2.* Let Q_t be the sum of the squares of the fortunes after round t. If fortunes p and q play, Q changes by 2(p - q) + 2 or by -2(p - q) + 2. So Q_t - 2t is a martingale up to T, and its step in round t is 2 d_t or -2 d_t. At the end Q_T = N^2. So the mean of T is
(N^2 - Q_0)/2 for every strategy, and as Q_T - 2T = N^2 - 2T,

    4 Var(T) = Var(Q_T - 2T) = E sum_{t <= T} 4 d_t^2.                                  (1)

The second equality holds because |Q_t - 2t| <= N^2 + 2T for t <= T, and N^2 + 2T has a finite second moment: so the stopped martingale is bounded in mean square, its steps are orthogonal, and the variance is the sum of their mean squares. (The source has the change of Q_t in one round and the mean of T, as (3) and (4).) Also d^2 = sum_{M >= 1} M s_M(d) for every integer d >= 0, because the right side is d(d + 1)/2 + (d - 1)d/2. All weights M are positive, so by Theorem 2 a closest pair makes each part of Var(T) = sum_M M E sum_t s_M(d_t) as small as possible, and the sum is V(a). For M >= N both sides in Theorem 2 are 0. QED

## 2. Heights

Fix M >= 1. The *heights* of a state a are b_k = a_1 + ... + a_k for k = 0, ..., K. So b_0 = 0 and b_K = N. For an integer sequence x = (x_0, ..., x_K) with x_0 = 0 and x_K = N, which need not be monotone, let

    step_k(x) = x_k - x_(k-1)                                       for 1 <= k <= K,
    bend_k(x) = step_k(x) - step_(k+1)(x) = 2 x_k - x_(k-1) - x_(k+1)   for 1 <= k <= K - 1,
    H(x) = N^2 - 2M sum_{k=1}^{K-1} (N - x_k) - sum_{k=1}^{K} step_k(x)^2,
    X(b) = the set of all such x with b_k <= x_k <= N for all k,
    c(b) = max of H over X(b).

As sum_i (i - 1) step_i(x) = sum_{k<K} (N - x_k), H(x) is the expression in C_M for the steps of x. A set D of places in {1, ..., K - 1} falls into *runs* of consecutive places; 1_D is the sequence that is 1 on D and 0 elsewhere. If D has r runs, then

    H(x + 1_D) - H(x) =  2M|D| - 2 sum_{k in D} bend_k(x) - 2r,                        (2)
    H(x - 1_D) - H(x) = -2M|D| + 2 sum_{k in D} bend_k(x) - 2r.                        (3)

Indeed, for a run p, ..., q - 1 the bends add up to step_p(x) - step_q(x), and x + 1_D has step_p larger by 1 and step_q smaller by 1, so the sum of the squares grows by 2 (step_p - step_q) + 2. The place q is not in D, so the next run starts after q, and different runs change different steps. The same holds for x - 1_D with the signs exchanged.

**Lemma 1.** Let x be a maximizer of H on X(b), where b are the heights of a state.

- (i) bend_k(x) >= M - 1 whenever x_k < N, and bend_k(x) >= 0 always.
- (ii) The steps of x are decreasing and >= 0, so they majorize a. Hence c(b) = C_M(a).
- (iii) If x_k = b_k, then bend_k(x) <= bend_k(b).
- (iv) If b <= b' at every place, then c(b) >= c(b').

*Proof.* (i) If x_k < N, then x + 1_{k} is in X(b), and (2) gives 2M - 2 bend_k(x) - 2 <= 0. If x_k = N, then bend_k(x) = 2N - x_(k-1) - x_(k+1) >= 0. (ii) By (i) the steps decrease, and the last one is N - x_(K-1) >= 0. Conversely, the partial sums of a sequence that majorizes a are in X(b).
(iii) x_(k-1) >= b_(k-1) and x_(k+1) >= b_(k+1). (iv) X(b') is a part of X(b). QED

## 3. What a round does to the heights

Let the players at the places i < j play, a_j >= 1, and d = a_i - a_j. Players with equal fortunes can be exchanged, so let i be the first place with the fortune a_i and j the last place with the fortune a_j (if d = 0, the first and the last place with this fortune). Let i' be the last place with the fortune a_i and j' the first place with the fortune a_j. Let b^+ be the heights
after the player at i wins, and b^- the heights after the player at j wins.

- b^+ = b + 1_I with I = {i, ..., j - 1}.
- If d >= 2, then b^- = b - 1_{I'} with I' = {i', ..., j' - 1}, a non-empty part of I.
- If d = 1, the state after a win of the player at j is the old one, so b^- = b. If d = 0, both results are the same state, so b^- = b^+.

For k in I we have b_k <= N - a_j < N. The bends of b are >= 0, and those in I add up to d.

**Lemma 2.** For every pair that may play, c(b) <= (c(b^+) + c(b^-))/2 + s_M(d).

*Proof.* Let x be a maximizer for b. Call k a *contact* if x_k = b_k.

(a) *d <= M.* Let D be the set of the contacts in I. If D is empty, then x is in X(b^+) and c(b^+) >= c(b). If not, let D have r >= 1 runs. Then x + 1_D is in X(b^+), because x_k = b_k < N on D. By (2) and Lemma 1 (iii), and since |D| >= r,

    H(x + 1_D) - H(x) >= 2M|D| - 2d - 2r >= 2(M - 1) - 2d.

This is >= 0 if d <= M - 1, and >= -2 if d = M. So c(b^+) >= c(b) - 2 s_M(d). If d >= 1, then b^- <= b, so c(b^-) >= c(b) by Lemma 1 (iv), and the claim follows. If d = 0, then b^- = b^+ and s_M(0) = 0, and the claim follows too.

(b) *d >= M + 1.* Then d >= 2 and s_M(d) = 2. Let J = {k in I : x_k < N}. As x increases, J = {i, ..., q - 1} for some q with i <= q <= j. If J is empty, then x_k = N > b_k on I, so x is in X(b^+), c(b^+) >= c(b), and c(b^-) >= c(b) as before. Let J be non-empty. Then x + 1_J is in X(b^+): it is at most N, and on I outside J we have x_k = N >= b_k + 1.

We now look for a set J' = {p', ..., q' - 1} with x - 1_{J'} in X(b^-).

*Contacts among equal fortunes at i.* Suppose that there is a contact k with i <= k <= i' - 1. Then bend_k(b) = 0 and x_k < N, so 0 <= M - 1 <= bend_k(x) <= bend_k(b) = 0 by Lemma 1. So M = 1, and equality in Lemma 1 (iii) means x_(k-1) = b_(k-1) and x_(k+1) = b_(k+1). Then the places next to k are contacts too, and we can go on as long as the place is one of i, ..., i' - 1. So x = b
on i - 1, ..., i'. It follows that step_i(x) = step_(i')(x), and that x_(i') = b_(i') < N, so q > i'. In this case let p' = i'. If there is no such contact, let p' = i.

*Contacts among equal fortunes at j.* In the same way, if there is a contact k with j' <= k <= j - 1, then x = b on j' - 1, ..., j. So step_(j')(x) = step_j(x), and x_(j-1) = b_(j-1) < N, so q = j. In this case let q' = j'. If there is no such contact, let q' = q.

J' is non-empty: p' <= i' < j', and p' < q, because p' = i < q or p' = i' < q. It is a part of J.

*x - 1_{J'} is in X(b^-).* On I' it is at least b_k - 1 = b^-_k. The places of J' that are not in I' are in {p', ..., i' - 1} or in {j', ..., q' - 1}, and by the choice of p' and q' there is no contact there, so x_k - 1 >= b_k. At all other places nothing has changed.

By (2) and (3), each with one run, and because the bends in J add up to step_i(x) - step_q(x) and those in J' to step_(p')(x) - step_(q')(x), which is the same number,

    [H(x + 1_J) - H(x)] + [H(x - 1_{J'}) - H(x)] = 2M(|J| - |J'|) - 4 >= -4 = -2 s_M(d).

So c(b^+) + c(b^-) >= 2 c(b) - 2 s_M(d). QED

## 4. The closest pair

**Lemma 3.** If the pair that plays is a closest pair, with difference g, then c(b) = (c(b^+) + c(b^-))/2 + s_M(g).

*Proof.* By Lemma 2 it is enough to show c(b^+) + c(b^-) <= 2 c(b) - 2 s_M(g).

(a) *g <= M - 1, so s_M(g) = 0.* If g <= 1, each of b^+ and b^- is b or b + 1_I, and Lemma 1 (iv) is enough. Let g >= 2. Then the positive fortunes are different, a closest pair stands at neighbouring places k and k + 1, and b^+ = b + 1_{k}, b^- = b - 1_{k}. Let y and y' be maximizers for b^+ and b^-, let z be (y + y')/2 rounded up at each place and w the same rounded down. Since (y + y')/2 >= b, both
are in X(b). The linear parts of H(z) + H(w) and H(y) + H(y') are the same. For each l, step_l(z) + step_l(w) = step_l(y) + step_l(y'), and step_l(z) and step_l(w) differ by at most 1, so the sum of their squares is the least possible for this sum. So c(b^+) + c(b^-) = H(y) + H(y') <= H(z) + H(w) <= 2 c(b).

(b) *g >= M.* Then the positive fortunes a_1 > ... > a_m are different, neighbouring ones differ by at least g >= M, b_l = N for l >= m, and a closest pair stands at places k and k + 1 <= m. For the heights b* of a state and an integer sequence h >= 0 with h_0 = h_K = 0, expanding the squares gives

    H(b* + h) - H(b*) = 2 sum_l h_l (M - bend_l(b*)) - sum_{l=1}^{K} (h_l - h_(l-1))^2.              (4)

Every element of X(b*) is b* + h with such an h, and h_l = 0 wherever b*_l = N. Only places l with h_l > 0 count in the first sum. For b* = b these have l < m and bend_l(b) >= M. So (4) is <= 0, and c(b) = H(b).

Below, u, v and the bounds are for the part of (4) near k. Because h goes in integer steps from 0 to h_(k-1), the squares with l <= k - 1 add up to at least h_(k-1), and in the same way those with l >= k + 2 to at least h_(k+1). Write R for (4) with b* = b^+ or b* = b^-.

*The richer wins.* Here bend_k(b^+) = bend_k(b) + 2 >= M + 2, the bends at k - 1 and k + 1 are smaller by 1 than before, so >= M - 1, and the others are >= M (at the places that count). With u = h_(k-1) - h_k and v = h_(k+1) - h_k,

    R <= 2 h_(k-1) + 2 h_(k+1) - 4 h_k - h_(k-1) - h_(k+1) - u^2 - v^2 = -2 h_k + (u - u^2) + (v - v^2) <= 0.

So c(b^+) = H(b^+) = H(b) + 2M - 2g - 2, by (2) and bend_k(b) = g.

*The poorer wins, g >= M + 1.* Here g >= 2, bend_k(b^-) = g - 2 >= M - 1, the bends at k - 1 and k + 1 are >= M + 1, and the others are >= M. With u = h_k - h_(k-1) and v = h_k - h_(k+1),

    R <= 2 h_k - 2 h_(k-1) - 2 h_(k+1) - h_(k-1) - h_(k+1) - u^2 - v^2 <= (u - u^2) + (v - v^2) <= 0.

So c(b^-) = H(b^-) = H(b) - 2M + 2g - 2 by (3), and c(b^+) + c(b^-) = 2 H(b) - 4 = 2 c(b) - 2 s_M(g).

*The poorer wins, g = M >= 2.* Now bend_k(b^-) = M - 2, and with the same u and v

    R <= 4 h_k - 2 h_(k-1) - 2 h_(k+1) - u^2 - v^2 = (2u - u^2) + (2v - v^2) <= 2.

So c(b^-) <= H(b^-) + 2 = H(b). With c(b^+) = H(b) - 2 the sum is at most 2 c(b) - 2 = 2 c(b) - 2 s_M(M).

*g = M = 1.* Here b^- = b and c(b^+) = H(b) - 2, and the sum is again 2 c(b) - 2.

If k - 1 = 0 or b*_(k+1) = N, the number h_(k-1) or h_(k+1) is 0. If b*_k = N, which happens for b^+ when k + 1 = m and a_m = 1, then h_k = 0. The bounds hold in these cases as they stand. QED

## 5. Proof of Theorem 2

Follow a strategy from the start a. By Lemma 2, C_M(state after round t) + sum_{r <= t} s_M(d_r) is a submartingale up to T, and by Lemma 3 it is a martingale if a closest pair always plays. The first part is bounded, and the second is at most 2T, which has a finite mean. So the process can be stopped at T. In the final state only x = (N, 0, ..., 0) majorizes the state, so
C_M = 0. Hence the mean of the sum up to T is at least C_M(a), with equality for the closest pair. QED

## 6. What is not shown

- Which other strategies reach the minimum. For four or more players a closest pair is not always the only best choice.
- Whether the closest pair also makes the mean of min(T, t) as large as possible for every t. This would say that T is the smallest in the convex order, and would contain Theorem 1. It held in every case that was computed (RESULT.md), but there is no proof here.
- The constrained problem of the source, where a chosen pair plays on until one of the two is ruined.

## 7. What the programs check

verify.py finds the least variance for all states with N <= 16 from the rules of the game alone and compares it with the formula of Theorem 1. check_lemmas.py computes the objects from their definitions on small cases and tests (1) to (4), every part of Lemmas 1, 2 and 3 with the sets D, J, J' and the sequences z, w that the proof uses, and Theorems 1 and 2 on all stationary strategies for N <= 6.
