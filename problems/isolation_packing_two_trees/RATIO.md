# MOPs with gamma > (3/2) rho

Definitions are in STATEMENT.md: gamma is the domination number, rho the packing number, a MOP is a triangulated polygon. The sun is the MOP
on 6 vertices with gamma = 2 and rho = 1. This page is not part of the review of PROOF.md (RESULT.md, Review).

**Why.** Conjecture 3 of R. Gómez and J. Gutiérrez, "Domination and packing in graphs", Discrete Math. 348 (2025) 114393, p. 8, reads

> For any maximal outerplanar graph G distinct from the sun graph, gamma(G) <= (3/2) rho(G).

**It is false: the graphs below are counterexamples, and the smallest ones have 17 vertices.** The paper tested all MOPs with at most 14 vertices, and says that an infinite family (its Figure 5(b))
attains the bound; both agree with the counts here. Ryan's browser agent copied the conjecture out of the published PDF, opened through UT Austin, on 2026-12-26; the sentences around it are known here in its paraphrase only.
Boyer, Goddard and Henning (arXiv:2606.18172v1, p. 15) describe the conjecture of the journal version differently: the sun is the only MOP with gamma = 2 rho. That weaker statement is true (Theorem B of PROOF.md).

## 1. A family: for every k >= 2 a MOP on 7k - 4 vertices with gamma >= 2k - 1 and rho <= k

It is family B of PROOF.md, section 7, with one vertex less. Start with the vertices b, c0, y, z and the edges c0 b, c0 y, y b, y z, z b.
For i = 1, ..., k - 1 add a block p, q, r, s, u, v (index i left out), where c' stands for c(i-1): the triangle p r s, u joined to p and s, v joined to s and r,
q joined to p and r, and c' joined to q and p. If i < k - 1, add also c(i), joined to p, c' and b. In the last block join p to b instead.

*It is a MOP on 7k - 4 vertices.* Add the vertices of a block one at a time on outer edges: before the last block c(i) on c' b, p on c' c(i), q on p c',
r on p q, s on p r, u on p s, v on s r, and the outer edge c(i) b is left for the next block; in the last block p on c' b, then q, r, s, u, v in the same way.
The order is 4 + 7(k - 2) + 6.

*gamma >= 2k - 1.* N[u] = {u, p, s}, N[v] = {v, s, r} and N[q] = {q, p, r, c'} have no common vertex, so a dominating set has at least two vertices in their union
{u, v, q, p, r, s, c'}. These unions are disjoint for different i, and disjoint from N[z] = {z, y, b}, which needs one more vertex.

*rho <= k.* The vertices b, y, z, c0, ..., c(k-2) all lie in N[b], so a packing has at most one of them. The six vertices of a block span a sun, so any two are at
distance at most 2 and a packing has at most one of them.

Hence gamma / rho >= 2 - 1/k, and this uses neither Theorem B nor a computer. (Theorem B gives gamma <= 2 rho - 1, so in fact gamma = 2k - 1 and rho = k.) For k = 3
the graph has 17 vertices, gamma >= 5 and rho <= 3, so gamma > (3/2) rho. As k grows, gamma - c rho is unbounded for every c < 2: no bound gamma <= c rho + d with
c < 2 holds for MOPs, also if finitely many graphs are left out.

## 2. The least order is 17

**No MOP with at most 16 vertices other than the sun has gamma > (3/2) rho, and exactly 15 with 17 vertices do; each has gamma = 5 and rho = 3.** One of them was public before (section 3). They are listed in
`ratio.json` by their diagonals, on the corners 0, ..., 16 of the polygon. This is a computation, done by two programs that share no code and no method:

| Program | Method | Range | Time |
| --- | --- | --- | --- |
| `verify_ratio.py` (in CI) | Tables for the two ends of a side, glued along triangles; counts the triangulations of a polygon with labelled corners by (rho, gamma). The tables are compared with the definitions for all 196 cases with at most 8 corners. The 15 graphs are checked by exhaustive search, are pairwise not isomorphic, and have together the 510 labellings that the count gives for 17 corners, so none is missing. | 17 | 2 s |
| `ratio_census.cpp` (off CI; to 15 in the tests) | Makes every MOP once up to isomorphism by adding ears, and finds gamma and rho of each from the definitions by branching. | 18 | 14 s |

The two agree on the number of labelled triangulations for every pair (rho, gamma) and every order from 3 to 18 (compared on 2026-12-26). The numbers of MOPs in the census are 24,834, 83,898, 285,357 and
983,244 for 15 to 18 vertices; with 18 vertices 84 of them have gamma > (3/2) rho. At 16 vertices or fewer, equality gamma = (3/2) rho occurs from 10 vertices on, with rho = 2 and gamma = 3.

**Further, off CI, by the first method only:** the least order of a MOP with rho = k and gamma = 2k - 1 is 10, 17, 24 for k = 2, 3, 4, which is the order 7k - 4 of the family
(orders to 26 counted with the recursion of `verify_ratio.py`, 5 minutes). Whether 7k - 4 is least for every k >= 2 is not shown here.

## 3. Has anyone done this before?

**The counterexamples, yes; that they are counterexamples, not found.** The public repository github.com/FlareZ123/sniper (an AI project), read on 2026-12-26 at commit 45f5eec7cb99, has in
`problems/maximal-outerplanar-domination-equality/im-results/equality-certificate-agent47.md`, committed on 30 Nov 2026, MOPs E_j on 7j + 3 vertices with gamma = 2j + 1 and rho = j + 1 for every j >= 1, and says that gamma / rho tends to 2.
These are the orders and values of section 1 with k = j + 1. Its E_2 has 17 vertices; rebuilt here from its expression, with gamma = 5 and rho = 3 from the definitions, it is the 14th graph of `ratio.json`
(the graph of section 1 with k = 3 is the 4th). So a counterexample to Conjecture 3 was public 24 days before this folder. The authors did not have the text of the journal version and do not mention the bound 3/2.

Not found, there or in the other places of STATEMENT.md: that Conjecture 3 is false, that 17 is the least order, and that there are 15 graphs. Nothing here is called new.
