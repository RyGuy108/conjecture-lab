# The split-block lemma (no K4 in colours 2, 3)

**Setting.** T is a 2-colouring (colours 2, 3) of the pairs of a finite set X ("blocks") with no monochromatic K4; here X = Z_17,
T(x,y) = 2 if x-y is a non-zero square, else 3 (Paley). For c in {2,3} let c' = 5-c and N_c(x) = {y : T(x,y) = c}.
V is a disjoint union of non-empty sets B_x (x in X). S is a set of blocks, and each x in S carries

- a pair {u_x, w_x} of distinct vertices of B_x (the split pair) and a colour c(x) in {2,3};
- a set I_x of blocks, contained in N_{c(x)}(x) ("full" blocks). The blocks of N_{c(x)}(x) outside I_x are "thin for x".

A colouring f : pairs of V -> {0,1,2,3} is **admissible** for this design if

1. f(u_x w_x) = c(x) for x in S, and every other pair inside a block has colour 0 or 1;
2. a pair p in B_x, q in B_y with x != y has colour T(x,y), or 0, or 1 (then it is "recoloured");
3. for x in S, y thin for x and p in B_y: at least one of the pairs p u_x, p w_x is recoloured.

Nothing else is assumed: more pairs may be recoloured, the choice between 0 and 1 is free, and one recoloured pair may serve two
split blocks. Block sizes are arbitrary.

**Theorem.** Suppose

- (A) for every x in S, no two blocks of I_x are joined by colour c(x) in T (all pairs in I_x have colour c(x)');
- (B) there are no two distinct x, y in S with c(x) = c(y) = T(x,y), y in I_x and x in I_y.

Then no admissible colouring has a K4 in colour 2 or in colour 3.

*Proof.* Let K be a K4 of colour c in {2,3}. Vertices of K in different blocks x, y are joined by colour T(x,y) (by 2, as c is not 0 or
1), so T(x,y) = c. The blocks met by K are therefore pairwise joined by c in T, and there are at most three of them. So two vertices of K
lie in one block x; by 1, x is in S, c(x) = c and the two vertices are u = u_x, w = w_x. By 1 again no third vertex of K is in B_x (a
third vertex p would make pu a pair inside B_x of colour 2 or 3 other than uw). Let p, q be the other two vertices of K, in blocks y and z,
both different from x. T(x,y) = T(x,z) = c, and neither of pu, pw, qu, qw is recoloured, so by 3 neither y nor z is thin for x: both are in I_x.

Case y != z. Then f(pq) = c gives T(y,z) = c, against (A).

Case y = z. Then pq is a pair of colour c inside B_y, so by 1 y is in S, c(y) = c and {p,q} = {u_y, w_y}. Now u, w lie in block x,
T(y,x) = c, and none of the pairs from u or w to u_y, w_y is recoloured; by 3 (applied to y) x is not thin for y, so x is in I_y.
Together with y in I_x and c(x) = c(y) = T(x,y) this contradicts (B). QED

**Converse (the conditions are sharp).** Assume each block has at least 5 vertices (3 suffice). If (A) or (B) fails, some admissible colouring
contains a K4 of colour 2 or 3; so (A) and (B) together hold exactly when every admissible colouring is free of such K4's.

*Proof.* Recolour only pairs demanded by 3. If (A) fails for x, with y, z in I_x and T(y,z) = c(x) = c, take p in B_y and q in B_z outside
the split pairs. Condition 3 demands something of a pair only if the pair joins a split pair to a block that is thin for it; y and z
are not thin for x, and p, q are in no split pair. So u_x, w_x, p, q are pairwise joined by c. If (B) fails for x, y, the same holds for u_x, w_x, u_y, w_y. QED

**Remarks.**

1. *How many blocks can be full.* By (A), I_x with x is a clique of colour c' inside N_c(x), so |I_x| <= 3. For Paley(17) each
   colour class on N_c(x) is regular of degree 3 (colour c) and there are exactly 8 choices of an I_x of size 3, for each x and c (checked by computer). So at least
   8 - 3 = 5 blocks are thin for each split block, and at least 25 vertices p need a recoloured pair.
2. *Two split blocks of the same colour c joined by c*: condition (B) forbids "full in both directions". "Thin in both directions" is fine for the K4's but always
   forces a 4-cycle in colour 0 or 1 (computer check on the 12 vertices with two solvers, no proof log kept; not used here), so in a valid colouring exactly one direction is full.
   Split blocks of different colours, or joined by the other colour, put no condition on each other here.
3. *What the theorem does not do*: it says nothing about 4-cycles in colours 0 and 1. Those need a search, and the output needs a check.
4. *Per-colouring version.* For a colouring with 1 and 2 only, let F_x be the set of common c(x)-neighbours of u_x and w_x. Then
   there is no K4 in colours 2, 3 if and only if no pair inside any F_x has colour c(x) (same first step of the proof). This is weaker than
   (A)+(B)+3 because a c-pair inside F_x may be missing as it was recoloured for another reason.
5. *Generalisation.* With T free of a K_{k} in colour 2 and K_{l} in colour 3 the same argument handles R(C4,C4,K_k,K_l), but (A) must become "no
   K_{k-2} of colour c among I_x" and split pairs may combine; not worked out or tested here.

**Tests.** A test program (not in the repository) counted K4's from the colour matrix only. 4762 random admissible colourings with (A) and (B), bases Paley(17)
and random K4-free 2-colourings on 9..14 blocks, block sizes 2..6, minimal and enlarged sets of recoloured pairs: 0 with a K4.
800 designs that break exactly one condition, minimal recolouring: all 800 contain a K4.
