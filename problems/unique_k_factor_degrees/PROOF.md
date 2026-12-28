# Proof: graphs with exactly one k-factor

The question is Problem 2.5 of S. Akbari, A. H. Ghodrati, M. A. Hosseinzadeh, "On the structure of graphs having a unique k-factor", Australas. J. Combin. 69 (2017) 63-73, p. 66: is there a graph with least degree k + 1 and a unique k-factor, for k >= 3?

Graphs are finite and simple. For a graph G let n_k be the number of its vertices of degree k. log is the logarithm to base 2.

**Theorem.** Let G be a graph that is not k-regular and has exactly one k-factor.

(i) If k is not 1, 2, 3 or 5, then n_k >= k - floor(log k).

(ii) For every k >= 4 there is such a G with n_k = k - floor(log k).

(iii) For k = 3 and k = 5 there is such a G with n_k = 0. (For k = 1 and k = 2 see Figure 1 of the source.)

**Answer to the question.** A graph with a unique k-factor and least degree k + 1 exists for k = 3 and k = 5, and for no other k >= 3. Indeed k - floor(log k) >= 1 for all k; and the graphs in (iii) have least degree at least k + 1, but at least k + 2 is impossible for k >= 2 by Corollary 2.3 of the source.

## 1. Colours

Colour the edges of the k-factor red and all others blue. For a vertex v of a subgraph H let red_H(v) and blue_H(v) be its numbers of red and blue edges in H; v *sees* a colour in H if this number is not 0. An *alternating closed trail* is a closed walk that uses no edge twice and changes colour at every step, also at its start. If another k-factor exists, then the edges in which it differs from the red one form a graph with red degree equal to blue degree at every vertex, which contains an alternating closed trail; and changing the colours along such a trail gives another k-factor. So:

    (1)   The k-factor is unique if and only if there is no alternating closed trail.

The argument does not use that all red degrees are k. So it holds in the same way for every coloured graph H and the f-factors of H, where f(v) = red_H(v).

All subgraphs of a coloured graph without alternating closed trail have none either.

**(E)** *If a coloured graph loses all its edges when, again and again, bridges and vertices that see only one colour are deleted, it has no alternating closed trail.* Such a trail contains no bridge, since it is closed and uses no edge twice, and all its vertices see both colours in it. So no deletion touches it.

## 2. The known theorem and leaf blocks

**(JW)** (B. Jackson, R. W. Whitty, "A note concerning graphs with unique f-factors", J. Graph Theory 13 (1989) 577-580; Theorem 1.4 of the source) *If a 2-edge-connected graph has exactly one f-factor, where all f(v) are positive, then some vertex v has degree f(v).* In terms of colours, with f(v) the red degree: a coloured 2-edge-connected graph in which every vertex sees both colours has an alternating closed trail.

Let C be a connected coloured graph without alternating closed trail in which every vertex sees both colours. By (JW) it has a bridge. So it has at least two *leaf blocks*: disjoint induced subgraphs B, connected and without bridge, that are joined to the rest of C by exactly one edge e = x'y, with x' in B. As x' sees two colours, B has more than one vertex. All vertices of B but x' see both colours in B. By (JW) x' does not. So one of these holds:

- type (R): e is red and red_C(x') = 1, all edges of x' in B are blue;
- type (B): e is blue, x' sees only red in B, and red_B = red_C on B.

## 3. The lower bound for k >= 6

For a number q with 1 < q < 2 put w(r) = q + q^2 + ... + q^r and w(0) = 0. Then q^r = 1 + (1 - 1/q) w(r).

**Lemma B.** Let k >= 1 and (2/q - 1) w(k - 1) >= k. Let H be a coloured graph without alternating closed trail in which all red degrees are at most k. Let x be a vertex with at least one red and no blue edge, and let every other vertex see blue. Then the sum of w(k - red_H(v)) over all v != x is at least w(k - 1).

*Proof.* By induction on the number of vertices. Let H1 = H - x. All its vertices see blue in H1. If red_H1(v) = 0 for some v, then red_H(v) <= 1, and v alone contributes at least w(k - 1). Otherwise all vertices of H1 see both colours in H1. Take a component and two leaf blocks of it. In one of type (R) the vertex x' has red_H1(x') = 1, and it contributes w(k - 1) to the sum W1 of w(k - red_H1(v)) over H1. One of type (B) satisfies the hypotheses of the lemma with x' in the place of x, because x' sees red there and no blue, and it contributes at least w(k - 1) by induction. So W1 >= 2w(k - 1).

Let y_1, ..., y_m be the red neighbours of x, m <= k, and let r_i = k - red_H1(y_i), which is at least 1. In H these numbers are lower by 1, and w(r_i) - w(r_i - 1) = q^(r_i). So the sum for H is W1 minus the sum of the q^(r_i), which is at least W1 - k - (1 - 1/q) W1 = W1/q - k >= 2w(k - 1)/q - k >= w(k - 1). QED

*Proof of (i) for k >= 6.* Let D be the set of vertices of degree k, that is, of those that see no blue, let d = |D| and s = floor(log k), and suppose d <= k - 1 - s. As G is not k-regular, G' = G - D is not empty. All its vertices see blue, in G' as well, and red_G'(v) >= k - d >= 1. If q satisfies the condition of Lemma B, then, exactly as for H1 in its proof, the sum W of w(k - red_G'(v)) over G' is at least 2w(k - 1).

On the other hand each number k - red_G'(v) is at most d, and together they count the red edges between D and G', of which there are at most kd. If d = 0, then W = 0, which is impossible. Otherwise w(r) <= (r/d) w(d) for 0 <= r <= d, because w is convex with w(0) = 0. So W <= k w(d) <= k w(k - 1 - s). This contradicts W >= 2w(k - 1) if

    (2)   (2/q - 1) w(k - 1) >= k   and   k w(k - 1 - s) < 2w(k - 1).

It remains to find such a q for each k >= 6. For k = 6, ..., 15 take q = 1.6, 1.82, 1.7, 1.8, 1.8, 1.9, 1.9, 1.9, 1.95, 1.97 (exact fractions, check_lemmas.py). For k >= 16 take q = (k/2)^(1/s). From 2^s <= k <= 2^(s+1) - 1 and s >= 4 we get 2^(3/4) <= 2^(1 - 1/s) <= q < 2.

*Second part of (2).* k q^(k-1-s) = 2 q^(k-1), so k(q^(k-1-s) - 1) < 2(q^(k-1) - 1), and w(r) = q(q^r - 1)/(q - 1).

*First part of (2).* We have q/2 = (k/2^(s+1))^(1/s) <= (1 - 2^(-s-1))^(1/s) <= 1 - 2^(-s-1)/s, so 2 - q >= 2^(-s)/s >= 1/(sk). Hence

    (2/q - 1) w(k - 1) = (2 - q)(q^(k-1) - 1)/(q - 1) >= (q^(k-1) - 1)/(sk) >= k,

where q - 1 < 1 was used, and in the last step q^(k-1) >= 2^(3(k-1)/4) >= k^2 log k + 1 >= s k^2 + 1. The middle inequality holds for k = 16, with 2435 against 1025; from k to k + 1 the left side grows by the factor 2^(3/4) > 1.68 and the right side by less than 1.16. QED

## 4. The lower bound for k = 4

**Lemma C.** Let H be as in Lemma B with k = 4 (without the condition on q). Then T(H), the sum of 4 - red_H(v) over all v including x, is at least 4.

*Proof.* T(H) is even, because the red degrees have an even sum. We use induction. Let H1 = H - x. If red_H1(v) = 0 for some v, then 4 - red_H(v) >= 3, so T(H) >= 4. Otherwise take two leaf blocks of a component of H1. With m = red_H(x) we have T(H1) = T(H) - (4 - m) + m = T(H) + 4 - 2(4 - m). As m <= 4, T(H) >= T(H1) - 4. A leaf block of type (B) contributes at least 4 to T(H1) by induction, one of type (R) at least 4 - 1 = 3 through x'.

- Two of type (B): T(H) >= 8 - 4 = 4.
- One of each type: T(H) >= 7 - 4 = 3, so T(H) >= 4.
- Two of type (R): the two vertices x' have red_H1 = 1 and red_H <= 2, so they contribute at least 2 + 2 to T(H). QED

*Proof of (i) for k = 4.* We have to show n_4 >= 2. Let D be the set of vertices of degree 4 and suppose d = |D| <= 1. In G' = G - D, which is not empty, all vertices see both colours, the numbers 4 - red_G'(v) are at most 1, and their sum is at most 4. Take two leaf blocks of a component of G'. Neither has type (R), since there 4 - red_G'(x') = 3. Two of type (B) contribute at least 4 + 4 = 8, by Lemma C. This is a contradiction. QED

## 5. Graphs with n_k = k - floor(log k)

Let k >= 4, s = floor(log k) and N = 2^s.

*Vertices and edges.* Take N terminals w_0, ..., w_(N-1). Take a set D of k - s vertices, each joined in red to all terminals. For j = 0, ..., s - 1 divide the terminals into blocks of 2^j consecutive ones, and for each block take a vertex x, joined in red to the terminals of the block; the x's of the two halves of a block of size 2^(j+1) are joined by a blue edge. Now each terminal has red degree (k - s) + s = k. For each terminal w add a set Q_w, all of it joined to w in blue.

*Missing red edges.* A vertex of D needs k - N more red edges; let them go to different vertices of Q_(w_0). A vertex x of level j needs k - 2^j more. If j = 1, let one of them go to Q_w for the first terminal w of its block, and the other k - 3 to different vertices of Q_w for the second. For j != 1 let all go to different vertices of Q_w for the first terminal w of the block. Inside each Q_w put a red graph that brings the red degree of all vertices of Q_w to k.

*Such a graph exists.* Let m be the number of red edges that come into Q_w from outside, and let p = |Q_w| be at least k + 1 and at least as large as the largest number of edges that one vertex sends into Q_w. Spread the ends evenly over Q_w, going round it, so that the ends of one vertex are different. Then the degrees still needed take at most two neighbouring values, none is above k <= p - 1, and they are not negative if p is large enough. A sequence of p numbers between 0 and p - 1 with at most two neighbouring values and an even sum 2e is the degree sequence of a graph: as e is at most p(p-1)/2, there are graphs with p vertices and e edges; take one in which the sum of the squares of the degrees is least. If deg u >= deg v + 2, then u has a neighbour w that is not v and not a neighbour of v, and with vw in place of uw the sum of the squares would be smaller. So the degrees of this graph take at most two neighbouring values, and with the sum 2e they are the given numbers. In our case the sum is pk - m. If k is odd, choose the parity of p so that it is even. If k is even, then m is even: the edges from level 0 are k - 1, those from level 1 are 1 or k - 3, and all other contributions, k - N each from D and k - 2^j each from level j >= 2, are even; and each terminal gets exactly one contribution from level 0 and one from level 1.

*Degrees.* All red degrees are k. The vertices of D see no blue, all others do. So n_k = k - s, and G is not regular.

*Uniqueness.* We use (E). Delete D, whose vertices see only red. The blue edge between the two x's of level s - 1 is now a bridge, because the parts for the two halves of the terminals are joined by nothing else. Delete it and then these two x's, which see only red now. The graph falls into two parts of the same kind, with s - 1 in place of s. After all levels each terminal sees only blue. Delete it; then Q_w is all red. So by (E) and (1) the k-factor is unique. QED

(Each time an x of level j is deleted, it sees only red, since its one blue edge has been deleted before.)

## 6. Graphs with n_k = 0 for k = 3 and k = 5

A *piece of type S*, where S is a multiset of numbers from 1 to k - 1, is a coloured graph with these properties. It has a root, with red degree k and no blue edge. All other vertices see blue. All red degrees are k, except for some *open* vertices, one for each number in S, whose red degrees are smaller by these numbers. It can be emptied by deletions as in (E), starting with the root. And it has a *hub*: a vertex that sees only blue when it is deleted.

*Start.* There is a piece of type {k - 1}: a root x, joined in red to w and to k - 1 vertices of a set Q of k + 1 vertices, on which all pairs are red except for a perfect matching on those k - 1 (k is odd); and w is joined in blue to all of Q. The vertex w is open and has red degree 1. Delete x, then w, then Q. The hub is w.

*Merging.* Let there be pieces of types S1 and S2, without a common vertex, and let S' arise from the union of S1 and S2, with multiplicities, by lowering t <= k of the numbers by 1 and leaving out zeros. Then there is a piece of type S': join the two roots by a blue edge, take a new root x, and join it in red to the t open vertices in question. The other k - t red edges of x go to a new set Q', which gets a red graph inside so that all its red degrees are k, and Q' is joined in blue to the hub of the first piece, which is also the hub of the new piece. If t = k, there is no Q'. (Such a graph exists for a suitable size of Q' of the right parity, as in section 5, since k is odd.) To empty the piece, delete x. The blue edge between the old roots is a bridge now. Delete it and empty both pieces as before; the set Q' hangs only on the hub, by blue edges, so it changes nothing until the hub is deleted, and then it is all red. If hubs get several such sets the same holds.

*End.* If a piece of type {} is reached, take two copies and join their roots by a blue edge. All red degrees are k and every vertex sees blue, so all degrees are at least k + 1. The blue edge is a bridge, and then both copies can be emptied. So the k-factor is unique.

*The steps*, where 322 stands for {3, 2, 2} and so on:

- k = 3: 2 + 2 -> 11; 11 + 2 -> 1; 1 + 11 -> {}.
- k = 5: 4 + 4 -> 33; 33 + 4 -> 322; 322 + 4 -> 3211; 3211 + 4 -> 321; 321 + 33 -> 2221; 2221 + 4 -> 3111; 3111 + 4 -> 32; 32 + 321 -> 2211; 2211 + 4 -> 311; 311 + 32 -> 221; 221 + 32 -> 2111; 2111 + 4 -> 31; 31 + 221 -> 211; 211 + 31 -> 21; 21 + 211 -> 11; 31 + 311 -> 22; 211 + 22 -> 111; 11 + 111 -> {}.

Every step lowers at most k numbers by 1. So there are graphs as wanted for k = 3 and k = 5. QED

*The recorded graphs.* With the smallest sets Q and Q' that are possible, the graphs described here have 88 vertices for k = 3 and 6,172 for k = 5. The graphs in result.json are smaller, with 72 and 4,668 vertices: search.py uses the same steps, but puts only one set on each hub, which takes the red edges of all roots that need this hub. verify.py checks these graphs with (E), without use of this section.

## 7. What is checked by program

check_lemmas.py tests, from the definitions: (JW) on all coloured graphs with 4 vertices and 6,000 random ones with 5 and 6; Lemma B (k = 6 and 7) and Lemma C on random graphs without alternating closed trail; the table of q and the inequality for large k up to 400; the Theorem for all graphs with k + 2 and k + 3 vertices for k = 4, 6, 7; and the degrees in section 5 for some k up to 17. verify.py checks uniqueness for graphs as in section 5 (k = 4, 6, 7, 8) and for the recorded graphs of section 6.
