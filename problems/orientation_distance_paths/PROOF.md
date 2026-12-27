# Proof: colourings of orientation distance graphs

The source is W. Goddard, K. Kanakadandi, "Orientation distance graphs revisited", Discuss. Math. Graph Theory 27 (2007) 125-136, section 6 (p. 136), items 2 and 3.

Let G be a finite simple graph. The orientation distance graph D_o(G) has as vertices the orientations of G, where isomorphic ones count as one. Two different vertices are joined if reversing one edge in an orientation of the one class gives an orientation of the other. An isomorphism between two orientations of G is an automorphism of G. P_m is the path
with m vertices.

**Theorem A.** The chromatic number of D_o(P_2k) is 1 for k = 1, 3 for k = 2 and 4 for every k >= 3.

The source conjectures that it is 3 "when n is odd". For odd n the graph D_o(P_n) is bipartite (Corollary 1.1 of the source), and the sentence before speaks of clique number 3, which occurs for even n >= 4. So the conjecture is meant for even n. By Theorem A it is false for every even n >= 6.

**Theorem B.** If some orientation D of G is isomorphic to no other orientation of G, that is, g(D) = D for every automorphism g of G, then D_o(G) is bipartite.

The source quotes a claim of Chartrand, Erwin, Raines and Zhang that such a D lies on no odd cycle of D_o(G), says that the printed proof is incomplete, and leaves it open. Theorem B proves the claim and more.

## 1. Set-up for paths

P_2k has 2j + 1 edges with j = k - 1. Read from one end, an orientation is a string of 2j + 1 digits, 1 for an edge that points away from the start. Read from the other end the string is reversed and every digit x becomes 1 - x. This is the only automorphism besides the identity. Let a_i be the digit of the i-th edge from the left and b_i that of the i-th edge from
the right, 1 <= i <= j. The other reading has the pairs (1 - b_i, 1 - a_i), and the digit of the middle edge changes. So every class has exactly one string with middle digit 0, and we name it by the pairs (a_i, b_i). Let t be the map that sends every pair (a, b) to (1 - b, 1 - a): it swaps 00 and 11 and fixes 01 and 10. Then the neighbours of x in
D_o(P_2k) are

  - the names that differ from x in one digit, and
  - t(x), if t(x) is not x (reverse the middle edge and read from the other end).

Put s_i = a_i + b_i - 1, which is -1, 0 or 1, and s = (s_1, ..., s_j). Changing a digit changes one s_i by 1 or -1. The map t changes s to -s, and t(x) = x exactly if s = 0.

## 2. Four colours are enough

Give x the colour (s_1 + ... + s_j mod 2, sign of the first s_i that is not 0), with the sign + if s = 0. Neighbours that differ in a digit have different first parts. If t(x) is not x, then s is not 0, and x and t(x) have different second parts.

## 3. Three colours are not enough for k >= 3

Now j >= 2. Take the nine names with (s_1, s_2) in {-1, 0, 1}^2, where s_i = -1, 0, 1 is given by the pair 00, 01, 11, and with all other pairs equal to 01. Among these, two names are joined if their (s_1, s_2) differ by 1 in one place and agree in the other, and also if (s_1, s_2) is not (0, 0) and they are opposite, because t fixes 01 and swaps 00 and 11. Suppose
that f is a proper colouring of these nine points with the elements of Z/3.

Let v_0, ..., v_7 be the eight points other than (0,0) in cyclic order round the square, with indices mod 8. So v_i and v_(i+1) are joined, and v_(i+4) = -v_i is joined to v_i. For joined points u and w let d(u, w) in {1, -1} be f(w) - f(u) mod 3, so d(w, u) = -d(u, w), and let d_i = d(v_i, v_(i+1)). Round each of the four unit squares, all in the same sense, the four steps add up to an even number between -4 and 4 that is divisible by 3, so
to 0. Adding the four squares, where the inner steps cancel, we get d_0 + ... + d_7 = 0.

Let E_i = d_i + d_(i+1) + d_(i+2) + d_(i+3). It is even, lies between -4 and 4, and is not 0 mod 3, because it is f(v_(i+4)) - f(v_i) mod 3. So E_i is 2, -2, 4 or -4. As E_(i+1) - E_i = d_(i+4) - d_i is 0, 2 or -2, and a change of sign needs a jump of at least 4, all E_i have the same sign. But E_0 + E_4 = 0. This is a contradiction, and Theorem A holds for k >= 3.

(This is the argument behind the theorem of Youngs that a quadrangulation of the projective plane never has chromatic number 3.)

**k = 1 and 2.** P_2 has one orientation up to isomorphism. For P_4 the four names 00, 01, 10, 11 have the edges between {00, 11} and {01, 10} and the edge from 00 to 11. This is K_4 without an edge, with chromatic number 3. QED

## 4. Proof of Theorem B

The hypothesis says that every automorphism g of G maps D to itself. For an orientation X let d(X) be the number of edges on which X and D differ. The map g carries these edges to the edges on which g(X) and g(D) = D differ. So d(g(X)) = d(X), and d is defined on the vertices of D_o(G). Reversing one edge changes d by exactly 1. So neighbours have d of different
parity. QED

**A more general form.** Fix any orientation D and let c(g) be the number of edges on which g(D) and D differ, mod 2. Reversing an edge e of D changes the set of these edges in e and in g(e), or not at all if g(e) = e, so c(g) does not depend on D. The set for gh is the symmetric difference of the set for g and the image under g of the set for h, so c is a homomorphism from the automorphism
group to Z/2. If c = 0, then d(g(X)) = d(X) mod 2 for all g and X, as in the proof above, and D_o(G) is bipartite. For the path P_m, c of the turn is m - 1 mod 2, which gives Corollary 1.1 of the source for odd m.
