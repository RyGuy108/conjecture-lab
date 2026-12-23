# octahedron_ramsey_k222: the steps between the CNFs and the claim

Written out by account D on 2026-12-23. This is not a review verdict; see the Review section of
`problems/octahedron_ramsey_k222/RESULT.md`.

Setting. V = {0, ..., 29}. A colouring is a map c from the 435 pairs of V to {red, blue}. A
copy is a set of three disjoint pairs {a,a'}, {b,b'}, {c,c'} of V; its edges are the 12 pairs
that meet two different parts. c is *good* if no copy has all 12 edges of one colour. A
permutation g of V is an automorphism of c if c({gu, gv}) = c({u, v}) for all pairs. Aut(c)
is the group of these.

Remark on the definition. If "automorphism" were taken to include permutations that swap the
two colours, nothing changes for odd primes: if g swaps the colours and has odd order m, then
g^m is the identity and also swaps the colours, which is impossible since there are pairs.
So an element of odd prime order always preserves the colours.

### (i) From "a prime p >= 7 divides |Aut(c)|" to the listed cycle types

Claim. If a prime p >= 7 divides |Aut(c)|, or if Aut(c) has an element whose order is
divisible by such a p, then Aut(c) has an element whose cycle type is p^k 1^(30-kp) with
(p, k) one of
(7,1), (7,2), (7,3), (7,4), (11,1), (11,2), (13,1), (13,2), (17,1), (19,1), (23,1), (29,1).

Proof. If p divides |Aut(c)|, Cauchy's theorem gives g in Aut(c) of order p. If instead h in
Aut(c) has order m = p t, then g = h^t is in Aut(c) and has order exactly p (g^p = h^m = 1,
and g is not 1 because t < m). The cycles of g have lengths dividing p, so each has length 1
or p; let k be the number of length p. k >= 1 because g is not the identity, and k p <= 30
because the cycles are disjoint subsets of V. A prime p with 7 <= p <= 30 is one of 7, 11,
13, 17, 19, 23, 29 (8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24, 25, 26, 27, 28, 30 are
composite), and no prime above 30 can occur since p <= k p <= 30. The bound k <= floor(30/p)
gives k <= 4 for p = 7 (28 <= 30 < 35), k <= 2 for p = 11 (22 <= 30 < 33) and p = 13
(26 <= 30 < 39), and k = 1 for p = 17, 19, 23, 29 (2p >= 34 > 30). That is the list: 12
types. QED.

Until 2026-12-23 RESULT.md argued this for elements only and left out Cauchy's theorem and the
bound on k for p = 11 and p = 13. Both were omissions in the write-up, not errors.

The same argument with p = 5 gives k = 1, ..., 6. The record has k = 2, 3, 4, 5 only, so an
automorphism of order 5 is not excluded, and neither is any group order of the form
2^a 3^b 5^c (including 1). Orders such as 8, 9, 10, 12, 15 are not screened.

### (iii) One permutation per cycle type is enough

Let sigma be the encoded permutation of type p^k 1^(30-kp): it sends jp + i to
jp + (i+1 mod p) for 0 <= j < k, 0 <= i < p, and fixes kp, ..., 29.

Claim. If some good colouring c has an automorphism g of type p^k 1^(30-kp), then some good
colouring c' has sigma as an automorphism.

Proof. Two permutations of V with the same cycle type are conjugate in Sym(V): list the
cycles of g and of sigma in matching order and let tau send the i-th point of the j-th cycle
of sigma to the i-th point of the j-th cycle of g, and the fixed points of sigma bijectively
to those of g. Then tau sigma = g tau. Put c'({u,v}) = c({tau u, tau v}). Then
c'({sigma u, sigma v}) = c({tau sigma u, tau sigma v}) = c({g tau u, g tau v})
= c({tau u, tau v}) = c'({u,v}), so sigma is an automorphism of c'. tau maps copies to
copies bijectively (three disjoint pairs go to three disjoint pairs, and the 12 cross pairs
to the 12 cross pairs), and a copy K is one colour under c' exactly when tau K is one colour
under c. So c' is good. QED.

So "no good colouring has sigma as an automorphism" implies "no good colouring has any
automorphism of that cycle type".

### (ii) The CNF, and why the shortcut loses nothing

The CNF. Let O be the set of orbits of the group <sigma> on pairs, one Boolean variable per
orbit (true = red). A colouring has sigma as an automorphism iff it is constant on each
orbit (if c is sigma-invariant it is invariant under every power, so constant on orbits;
conversely sigma maps each pair into its own orbit). So assignments of the variables
correspond one to one with sigma-invariant colourings. For a copy K let S(K) be the set of
orbits of its 12 edges. K is all red iff every variable in S(K) is true, all blue iff every
one is false. Hence the sigma-invariant colouring is good iff the assignment satisfies, for
every copy K, the two clauses (OR of negated variables of S(K)) and (OR of the variables of
S(K)). The CNF F_full is the set of these clauses over ALL copies K of K_30; it is
satisfiable iff a good colouring with automorphism sigma exists. Repeated edges of one orbit
inside a copy collapse to one literal, which does not change the clause's meaning; no clause
is a tautology because each is all-negative or all-positive.

The shortcut. The record's builder takes only (a) for each cycle j, every 6-set that
contains the first vertex jp of that cycle and five vertices greater than jp, and (b) every
6-set inside the fixed points; each with all 15 ways to split it into three pairs.

Claim. The set of clauses so obtained equals F_full.

Proof. It is a subset, since every 6-set with a split is a copy. Conversely let K be any
copy with vertex set W. For every i, sigma^i K is a copy, and S(sigma^i K) = S(K), because
sigma^i maps each edge to an edge of the same orbit. So K and sigma^i K give the same two
clauses. If W meets no cycle, W lies in the fixed points and K is in family (b). Otherwise
let j be the least index of a cycle meeting W and w a point of W in cycle j. Some power
sigma^i maps w to jp. sigma^i maps every cycle onto itself and fixes the fixed points, so
sigma^i W meets exactly the cycles W meets: none below j. So every vertex of sigma^i W other
than jp lies in cycle j (hence is > jp, as jp is its first point), in a later cycle, or among
the fixed points (all > jp). Thus sigma^i W is a 6-set of family (a), and the split of
sigma^i K is one of its 15 splits. QED.

Because the two clause sets are equal (not merely equivalent), this can be tested exactly: a
CNF built from all 8,906,625 copies with the same canonical text must have the same SHA-256.
`octahedron_ramsey_k222_check.py` does this for all 16 cyclic instances and they agree.

### What the three steps give

For each of the 12 types with p >= 7 the CNF F_full is unsatisfiable (LRAT proofs, checked as
described in RESULT.md). By (ii) no good colouring of K_30 has sigma as an automorphism, by (iii)
none has an automorphism of that type, and by (i) the order of Aut(c) of any good colouring
c of K_30 has no prime factor >= 7. Nothing is said about whether a good colouring exists.
