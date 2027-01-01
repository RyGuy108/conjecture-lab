# Proof: claw-free graphs inside minimal claw-free graphs

The question is item 5 on p. 798 of P. Dankelmann, H. C. Swart, P. van den Berg, W. Goddard, M. D. Plummer, "Minimal claw-free graphs", Czech. Math. J. 58 (2008) 787-798: "Is every claw-free graph an induced subgraph of an m.c.f. graph?"

Graphs are simple. "a ~ b" means that a and b are adjacent. A claw is an induced star with a centre and three leaves. A graph is *minimal claw-free* (m.c.f.) if it is claw-free, has no isolated vertex, and G - e has a claw for every edge e.

## 1. The form of the definition used here

Let G be claw-free and ab an edge. A claw of G - ab is not a claw of G, so a and b are both in it and not adjacent in it: they are two leaves. With the centre w and the third leaf x we get

    (1)   w ~ a, b, x   and   x is not adjacent to a or b (and not equal to them).

Conversely, such w and x give a claw in G - ab. So a claw-free graph without isolated vertices is m.c.f. if and only if every edge ab has w and x as in (1).

## 2. Theorem A: the answer is no

Let F be the graph with the vertices 0, ..., 8 and the neighbourhoods

    0: 3 6 7 8      1: 4 5 6 7 8    2: 4 5
    3: 0 6 7        4: 1 2 5 6 8    5: 1 2 4 7 8
    6: 0 1 3 4 8    7: 0 1 3 5 8    8: 0 1 4 5 6 7

**Theorem A.** *F is claw-free and is not an induced subgraph of any m.c.f. graph, finite or infinite.*

*Proof.* F is claw-free (finite check). Exchanging 4 with 5 and 6 with 7 is an automorphism of F that fixes 0 and 8.

Let G be claw-free with F as an induced subgraph, and suppose that the edge 08 has w and x as in (1). We write [c; p, q, r] for "p, q, r are neighbours of c and not a claw with it, so two of them are adjacent".

*Case 1: w is in F.* The common neighbours of 0 and 8 in F are 6 and 7. By the automorphism let w = 6. The neighbours 0, 1, 3, 4, 8 of 6 are all equal or adjacent to 0 or 8, so x is not in F. Now [6; 0, 1, x] gives x ~ 1; [6; 0, 4, x] gives x ~ 4; [6; 3, 8, x] gives x ~ 3; [4; 2, 8, x] gives x ~ 2. But 1, 2, 3 are pairwise not adjacent, so x with 1, 2, 3 is a claw.

*Case 2: w is not in F.* From [0; 6, 7, w] and the automorphism we may assume w ~ 6.

*Case 2a: w ~ 4.* First [w; 0, 4, x] gives x ~ 4 or x = 4, and x = 4 is impossible since 4 ~ 8. By [4; 1, 2, w], w ~ 1 or w ~ 2. If w ~ 2, then [w; 0, 1, 2] and [w; 2, 3, 8] show that w is adjacent neither to 1 nor to 3, against [6; 1, 3, w]. So w ~ 1, and w is not adjacent to 2. In F only the vertex 2 is adjacent neither to 0 nor to 8, so x is not in F. Now [w; 0, 1, x] gives x ~ 1 and [4; 2, 8, x] gives x ~ 2. As x with 1, 2, 3 is not a claw, x is not adjacent to 3. By [6; 3, 8, x], x is not adjacent to 6. So [1; 6, 7, x] gives x ~ 7, and [7; 3, 8, x] gives x ~ 3, a contradiction.

*Case 2b: w is not adjacent to 4.* Now [8; 4, 7, w] gives w ~ 7, and [6; 3, 4, w] gives w ~ 3. Then [w; 3, 8, x] gives x ~ 3 or x = 3, and x = 3 is impossible since 3 ~ 0. So x is not 2, and as before x is not in F. By [w; 6, 7, x] and the automorphism we may assume x ~ 6. The automorphism fixes 0, 3 and 8, so it keeps that x ~ 3, that x is not in F and that x is adjacent to neither 0 nor 8. (It turns "w is not adjacent to 4" into "w is not adjacent to 5", but from here on only these facts on x are used.) As in case 1, [6; 0, 1, x] gives x ~ 1, [6; 0, 4, x] gives x ~ 4, and [4; 2, 8, x] gives x ~ 2. Again x with 1, 2, 3 is a claw. QED

## 3. Theorem B: graphs without three independent vertices

**Theorem B.** *Every graph with no three pairwise non-adjacent vertices is an induced subgraph of an m.c.f. graph with the same property.*

*Proof.* The complement H of the graph has no triangle. We may add to H an isolated vertex z and, if H has no edge, two more new vertices joined by an edge. Let V be the vertex set. For each independent set I of H, also for the empty set, add two vertices y(I, 0) and y(I, 1). Join y(I, e) to all vertices of I, and join y(I, 0) to y(J, 1) if and only if I and J are disjoint. Call the result H'. It contains H as an induced subgraph.

*H' has no triangle.* Two adjacent vertices of V are not both in an independent set I. If y(I, 0) and y(J, 1) are both joined to v, then v is in I and in J, so they are not joined. The vertices y(I, e) with the same e are not joined.

So the complement of H' has no three independent vertices and is claw-free. By (1), read in the complement, it is m.c.f. if any two non-adjacent vertices p, q of H' have a common neighbour x and there is a vertex w, different from p, q and x, that is adjacent to none of the three in H'. (Then w is the centre and x the third leaf. No vertex of the complement is isolated, that is, none is joined to all others in H': y(0, 0) and y(0, 1) are joined to each other but not to y({z}, 0) and y({z}, 1), in this order, and any other vertex joined to both would give a triangle.) We write 0 for the empty set as an index.

- *p = u and q = v in V.* Take x = y({u, v}, 0) and w = y(0, 0).
- *p = u in V, q = y(I, e), u not in I.* Take x = y({u}, 1 - e). If I has an element i, take w = y({i}, 1 - e). It is not joined to y(I, e), since i is in both sets, nor to u. If I is empty, take w = z, or any other vertex of V if u = z: it is not joined to u, x or y(0, e).
- *p = y(I, e), q = y(J, e), I and J different.* Take x = y(0, 1 - e). If some v in V is neither in I nor in J, take w = v. Otherwise neither set is empty, because V has an edge and so is not independent. Say z is in I, and let j be in J. Then {z, j} is independent, and w = y({z, j}, 1 - e) meets both I and J.
- *p = y(I, 0), q = y(J, 1), with v in both.* Take x = v. If J has another element j, take w = y({j}, 0). It is not joined to y(J, 1), and not to v. If I has another element i, take w = y({i}, 1). If I = J = {v}, take w = z, or any other vertex of V if v = z. It is not joined to v, since z is isolated in H, and it is not in I or J. QED

## 4. Theorem C: line graphs

**Theorem C.** *Every line graph is an induced subgraph of an m.c.f. graph.*

*Proof.* Let R be the root graph. Join every vertex of R to four vertices of a new K5 of its own. In the new graph R' all degrees are at least 4, and R is an induced subgraph, so L(R) is an induced subgraph of L(R'). Line graphs are claw-free. Take an edge of L(R'), that is, two edges ab and ac of R'. As a has degree at least 4, there is an edge ad with d not in {b, c}. As d has degree at least 4, there is an edge dg with g not in {a, b, c}. Then w = ad meets ab, ac and dg, and x = dg meets neither ab nor ac. So (1) holds, and L(R') has no isolated vertex. QED

## 5. Nine is the least order

**Theorem D (by program).** *Every claw-free graph with at most 8 vertices is an induced subgraph of an m.c.f. graph.*

*Reductions.* The reductions are used by induction on the number of vertices; an induced subgraph of a claw-free graph is claw-free. (a) If all components have hosts, the disjoint union of the hosts is a host of the graph. (b) Let u and v be adjacent with the same closed neighbourhood. If G - v is an induced subgraph of an m.c.f. graph M, then add to M a vertex v' adjacent to u and to all neighbours of u. The new graph M' is claw-free: a claw does not contain two adjacent vertices with the same closed neighbourhood, except perhaps as centre and leaf, and then another leaf is adjacent to both; so v' or u could be left out. The edge uv' has w and x as in (1): take these for an edge ub of M, which exists since M has no isolated vertex; then w is adjacent to u, v' and x, and x is not adjacent to u or v'. Edges v'b have the same w and x as ub. All other edges keep theirs. So M' is m.c.f., and G is an induced subgraph of it. (This is one direction of Lemma 1 of the source, the duplication of a vertex.)

So it is enough to look at connected claw-free graphs without two such vertices u, v. By Theorems B and C we may also leave out line graphs and graphs without three independent vertices. With at most 8 vertices, 60 graphs are left: 6 with 7 vertices and 54 with 8. verify.py lists them again and checks for each one a host with 11 to 16 vertices. QED

## 6. What is checked by program

verify.py tries all possible neighbourhoods of w and x in Theorem A, without use of the proof above, and checks Theorem D from the reductions on. check_lemmas.py tests (1) for all graphs with at most 5 vertices, the facts on F used in the proof, reduction (b), the construction of Theorem B for all triangle-free graphs with at most 4 vertices before z is added, and Theorem C for some graphs.
