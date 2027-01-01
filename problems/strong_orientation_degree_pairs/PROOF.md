# Proof: graphs without a strong orientation in which all degree pairs are different

The conjecture is from M. Harminc, "On strongly connected orientations of graphs", Discuss. Math. Graph Theory 19 (1999) 249: "Let G be an undirected graph and let n_d < d for every positive integer d. Then there exists a strongly connected orientation D of G with pairwise different degree pairs of vertices."

Graphs are finite and simple, and n_d is the number of vertices of degree d. The degree pair of a vertex of D is [outdegree, indegree]. As printed, the conjecture fails for two isolated vertices: there n_d = 0 for every positive d, and there is no strongly connected orientation. Graphs that are not connected or have a bridge never have one, so they have to be left out. The graphs below show that this is not enough, and that more connectivity does not help: for every b there are b-connected ones (for odd b take those of the Theorem for b + 1).

**Theorem.** For every even b >= 2 there is a b-connected graph with n_d < d for all d that has no strongly connected orientation with pairwise different degree pairs.

## 1. Counting

Let D be a strongly connected orientation of a graph G with at least two vertices, in which all degree pairs are different. No vertex has outdegree 0 or indegree 0. So the vertices of degree d have different outdegrees from 1 to d - 1. (This is why n_d < d is needed.) We call d *full* if n_d = d - 1. Then these outdegrees are 1, ..., d - 1, and

    (1)   the outdegrees of all vertices of a full degree d add up to d(d - 1)/2, half of the sum of their degrees.

Let X be a set of vertices, not empty and not all, with e(X) edges inside and r edges to the rest. Let c of these leave X in D. As D is strongly connected, 1 <= c <= r - 1. Each edge inside X counts once, so

    (2)   the outdegrees in X add up to e(X) + c with 1 <= c <= r - 1.

## 2. An example with 14 vertices

Let G have the vertices 0, ..., 13 and these 33 edges:

- 5 edges on B = {0, 1, 2, 3}: 0-1, 0-2, 0-3, 1-2, 1-3;
- 26 edges on the other vertices: 4-7, 4-11, 4-12, 4-13, 5-6, 5-7, 5-10, 5-13, 6-10, 6-11, 6-12, 6-13, 7-8, 7-9, 7-11, 8-10, 8-11, 8-12, 8-13, 9-10, 9-11, 9-12, 9-13, 10-11, 10-12, 12-13;
- 2 edges between them: 0-5 and 2-9.

G is 2-connected (finite check). Its degrees are 2 (once), 3 (twice), 4 (twice: the vertices 0 and 4), 5 (four times) and 6 (five times). So n_d < d for all d, and 2, 3, 5 and 6 are full.

Suppose that there is an orientation as in section 1. By (2) with X = B and r = 2, the outdegrees in B add up to 6. By (1) those of degree 2 and 3 in B, which are all of these degrees, add up to 1 + 3. So vertex 0 has outdegree 2. All outdegrees add up to 33, and by (1) those of degree 5 and 6 to 10 + 15. So vertex 4 has outdegree 33 - 6 - 25 = 2. The vertices 0 and 4 have the same pair [2, 2], a contradiction.

## 3. Proof of the Theorem

*Construction.* Let b >= 2 be even and d = b + 2. For i = 1, ..., b let p = 2b + 2i and make a blob B_i.

- Start with the circulant graph on the integers modulo 2p - 1 in which a is adjacent to a + s for s = 1, ..., p/2 and s = -1, ..., -p/2. It is p-regular.
- Add the (p - d - b)/2 = i - 1 edges {a, a + p - 1} for a = 0, ..., i - 2. They are new: p - 1 > p/2, and 2p - 1 - (p - 1) = p > p/2. They have no common ends, since i - 2 < p - 1 and the larger ends are below 2p - 1.
- There are 2p - 1 - (p - d - b) = p - 1 + d + b vertices without such an edge. Join a new vertex v_i to d of them, and call b others ports.

Put the blobs in a ring B_1, ..., B_b, and join neighbours in the ring by b/2 edges between ports, so that each port is used once. (For b = 2 there are two blobs, joined by two edges.)

*Degrees.* In B_i, there are p - d - b vertices with an added edge, d neighbours of v_i and b ports, together p vertices of degree p + 1. The other p - 1 vertices of the circulant have degree p, and v_i has degree d. The numbers 2b + 2i and 2b + 2i + 1 for i = 1, ..., b are all different and larger than d. So n_p = p - 1 and n_(p+1) = p, both numbers are full, and n_d = b = d - 2.

*Connectivity.* Remove fewer than b vertices. The circulant in B_i is p-connected: if the removal of some vertices separates two others, then on each of the two arcs between them p/2 neighbouring vertices of the circle are removed, because otherwise one can go on along the arc by steps of at most p/2. As p > b, what is left of each circulant is connected. The vertex v_i, if left, has a neighbour left, since d > b. A removed vertex is an end of at most one of the edges in the ring. If the rest were not connected, all edges between neighbouring blobs would be destroyed in at least two places of the ring, and these are b edges (for b = 2 the two edges between the two blobs). This needs b vertices. So G is b-connected.

*No orientation.* Suppose that there is one as in section 1. All vertices of degrees p and p + 1 are in B_i, for p = 2b + 2i. By (1) their outdegrees add up to half the sum of their degrees, which is e(B_i) + b/2 - d/2, because the sum of all degrees in B_i is 2e(B_i) + b. By (2) with X = B_i and r = b, the outdegrees in B_i add up to e(B_i) + c with 1 <= c <= b - 1. So the outdegree of v_i is d/2 - b/2 + c, one of b - 1 values. There are b vertices v_i, all of degree d. So two of them have the same degree pair, a contradiction. QED

The graphs have 28 vertices for b = 2, 104 for b = 4 and 228 for b = 6.

## 4. What is checked by program

verify.py checks the graph of section 2 and those of section 3 for b = 2 and 4: the degrees, the connectivity, and that the counting leaves no orientation. check_lemmas.py tests (1) and (2) on all strongly connected orientations of random small graphs, shows for the 14 vertices without the choice of B that no outdegrees fit all sets of vertices, and checks degrees and edges of the construction for b = 2, 4, 6, 8.
