# Boxes tiled by cubes of side at least 2: proofs

## 1. Definitions and two lemmas

All sides are positive integers. A **tiling** of the box x × y × z is a partition of its unit cells into cubes k × k × k with k ≥ 2,
each made of whole unit cells and parallel to the axes. (Integer positions are no restriction for axis-parallel cubes with integer sides:
going along an axis, the near face of each cube lies on the wall or on the far face of a cube that starts earlier, so its coordinate is
a sum of integer sides.) A box is **tileable** if it has a tiling. T is the set of tileable boxes; the order of the sides does not matter.

One side h is singled out as the **thickness**. The other two sides span the **face**, y × z, whose cells are (i, j) with 0 ≤ i < y, 0 ≤ j < z.
The **line** over a face cell is the column of h unit cells above it. The cubes that a line meets have sides that add up to h.

**Lemma 1 (prime sides).** A tileable box has a tiling in which every cube has a prime side.
*Proof.* A cube of side k = pm, p prime, is cut into m³ cubes of side p. ∎

For a finite set R of face cells put P_R(u, v) = Σ u^i v^j over (i, j) in R, and [n](u) = 1 + u + … + u^(n-1). If R is a disjoint union of k × k squares, we say
R is **k-tiled**; then [k](u)[k](v) divides P_R. For the whole face, P = [y](u)[z](v).

**Lemma 2.** Let ζ_p be a primitive p-th root of unity, p prime. Then [n](ζ_p) = 0 exactly when p divides n. So P_R(ζ_p, v) = 0 = P_R(u, ζ_p) for
every p-tiled R and all u, v.
*Proof.* [n](ζ_p) = (ζ_p^n − 1)/(ζ_p − 1). ∎

For a cube of prime side p that starts at height t (its lowest cells have height t), its projection to the face is a p × p square. If R is a set of face cells
such that the cubes of side p starting at height t lie over R and cover, at height t, exactly the cells over R, then R is p-tiled. This is used throughout.

For coprime p, q ≥ 2 let **S(p, q)** be the condition on (y, z):
(i) p | y and p | z, or (ii) q | y and q | z, or (iii) pq | y and z = pa + qb with integers a, b ≥ 0, or (iv) the same with y and z exchanged.
Under S(p, q) the face y × z is tiled by p × p and q × q squares: clear in cases (i) and (ii), and in case (iii) by a strips pq × p and b strips pq × q.

## 2. Thickness 2, 3, 4, 5, 6 and 8

**Theorem 1.** Let y, z ≥ 2. The box h × y × z is tileable exactly when

| h | condition |
| --- | --- |
| 2, 4 | y and z are even |
| 3 | 3 divides y and z |
| 5 | S(5, 6) |
| 6 | S(2, 3) |
| 8 | S(2, 15) |

*Sufficiency.* It is enough to tile h × s × s for the squares s × s that tile the face. 2 × 2 × 2 and 3 × 3 × 3 are cubes; 4 × 2 × 2, 6 × 2 × 2 and 8 × 2 × 2 are stacks of
cubes of side 2, 6 × 3 × 3 is a stack of two; 5 × 5 × 5 is a cube; 5 × 6 × 6 is a layer of cubes of side 2 on a layer of cubes of side 3; 8 × 15 × 15
is a layer of cubes of side 3 below a layer of cubes of side 5.

*Necessity.* Take a tiling with prime sides (Lemma 1).

**h = 2, 3, 4.** The only ways to write h as a sum of primes are 2, 3 and 2 + 2. So all cubes have side 2 (h = 2, 4) or 3 (h = 3), and an edge of the box in the direction of y
or z is cut into pieces of that length.

**h = 6.** A line meets 2, 2, 2 or 3, 3. Let N be the cells of the first kind and M the others. The cubes at height 0 show that N is 2-tiled and M is 3-tiled. At
(u, v) = (−1, ζ_3) both P_N and P_M vanish by Lemma 2, so [y](−1)[z](ζ_3) = 0: 2 | y or 3 | z. In the same way 2 | z or 3 | y. The four combinations are
2 | y, z; 6 | y; 6 | z; 3 | y, z. As y, z ≥ 2, each is of the form 2a + 3b, so S(2, 3) holds.

**h = 5.** A line meets one cube of side 5 (cells A), or a 2 below a 3 (cells B), or a 3 below a 2 (cells C). A is 5-tiled. The cubes of side 2 that start at height 0 cover B, those of side 3
that start at height 2 cover B as well, so B is 2-tiled and 3-tiled. The same holds for C with heights 3 and 0. By Lemma 2, P_A, P_B and P_C all vanish at (ζ_5, −1) and at (ζ_5, ζ_3). Hence
(5 | y or 2 | z) and (5 | y or 3 | z), that is, 5 | y or 6 | z. By symmetry 5 | z or 6 | y. This leaves four cases: 5 | y, z; 6 | y, z; 30 | y; 30 | z.

If 30 | y, look at the row i = 0 of the face, along z. Every projected square that meets the row meets it in its full side, because the row lies on the border. So the number of A-cells in the row is a multiple of 5,
and the numbers of B-cells and of C-cells are multiples of 2 and of 3. Therefore z = 5a + 6b, and S(5, 6) holds. The case 30 | z is the same.

**h = 8.** The sums are 2+2+2+2, 2+3+3 in some order and 3+5 in some order. Reading upwards, name the cells N (2,2,2,2), A (2,3,3), B (3,2,3), C (3,3,2), D (3,5), E (5,3). Sorting the cubes by side and starting height gives

| side | height 0 | height 2 | height 3 | height 4 | height 5 | height 6 |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | A ∪ N | N | B | N | – | C ∪ N |
| 3 | B ∪ C ∪ D | A | C | – | A ∪ B ∪ E | – |
| 5 | E | – | D | – | – | – |

and each entry is k-tiled for the side k of its row. (*)

Put u = −1. By the first row of (*), P_N, P_B, P_A = P_(A∪N) − P_N and P_C = P_(C∪N) − P_N vanish at (−1, v) for every v. At v = ζ_3 also P_(B∪C∪D) and P_(A∪B∪E) vanish, so
P_D and P_E do. At v = ζ_5, P_D and P_E vanish by the last row. So the polynomial of the whole face vanishes at (−1, ζ_3) and (−1, ζ_5): (2 | y or 3 | z) and (2 | y or 5 | z), that is, 2 | y or 15 | z. By symmetry 2 | z or 15 | y.
This leaves: 2 | y, z; 15 | y, z; 30 | y; 30 | z.

Let 30 | y, and again count cells in the row i = 0, along z; write a, …, e, n for the numbers of cells of each kind. If z is even, z = 2 · (z/2). Let z be odd. By (*) n, b, a + n, c + n are even, so a and c are even, and d + e is odd.
Also 3 divides a, c, b + c + d and a + b + e, so d ≡ −b ≡ e (mod 3). Finally d = 5d′ and e = 5e′. So d′ ≡ e′ (mod 3) and d′ + e′ is odd, hence d′ ≠ e′, |d′ − e′| ≥ 3 and z ≥ d + e ≥ 15. An odd z ≥ 15 is 15 + 2k. So S(2, 15) holds. ∎

## 3. Three prime divisors are never enough

**Theorem 2.** Let p, q, r be distinct primes with p ∤ x, q ∤ y, r ∤ z. Every tiling of x × y × z contains a cube whose side is divisible by none of p, q, r.
In particular, if 2 ∤ x, 3 ∤ y and 5 ∤ z, some cube has a side coprime to 30, so at least 7.

*Proof.* Sum u^i v^j w^k over the cells of the box: the result is [x](u)[y](v)[z](w), and a cube of side s contributes a monomial times [s](u)[s](v)[s](w). At (ζ_p, ζ_q, ζ_r) the first is not 0, by Lemma 2,
while every cube with a side divisible by p, q or r contributes 0. ∎

So cubes of sides 2, 3 and 5 miss boxes with three arbitrarily large sides. (For rectangles, sides 2, 3 and 5 are enough once both sides are at least 10: O. Tal, arXiv:2612.02855.) Theorem 3 (b) shows that one more side, 7, is enough.

## 4. All large boxes

**Gluing.** If x × y × z′ and x × y × z″ are tileable, so is x × y × (z′ + z″); the same in the other directions.

**Pinwheel.** Let 0 < a < d < y and 0 < c < b < z. The rectangle [0, y] × [0, z] is the union of the five rectangles
[0, a] × [0, b], [a, y] × [0, c], [d, y] × [c, z], [0, d] × [b, z] and [a, d] × [c, b], which do not overlap. So h × y × z is tileable if the five boxes of thickness h over them are:
h × a × b, h × (y − a) × c, h × (y − d) × (z − c), h × d × (z − b), h × (d − a) × (b − c).

**Theorem 3.** (a) Every box with all three sides at least 38 is tileable. (b) Every box with all three sides at least 40 is tiled by cubes of sides 2, 3, 5 and 7.

*Proof.* Let n = 38 or 40. A program builds every box with sides from n to 2n − 1, starting from the cubes of prime side (of sides 2, 3, 5, 7 for (b)), by gluing and pinwheels; the pinwheels are recorded in `result.json` ("pinwheels" for (a), "small_cubes" for (b)), and `verify.py`
checks both. Every integer m ≥ n is a sum of integers from n to 2n − 1 (for m ≥ 2n take away n and repeat). Split each side in this way and glue. ∎

**Theorem 4.** For h ≥ 2 the following are equivalent: (1) there is an N such that h × y × z is tileable for all y, z ≥ N; (2) h = 7 or h ≥ 9. For h ≥ 38 one can take N = 38, and for the others the values N_h in the table of `result.json` ("faces"), for example N_7 = 100, N_10 = 56 and N_30 = 10.

*Proof.* For h = 2, 3, 4, 5, 6, 8 let y = z be a prime above 30: every condition in Theorem 1 fails. For h ≥ 38 use Theorem 3. For h = 7 and 9 ≤ h ≤ 37 the program builds all boxes h × y × z with N_h ≤ y, z ≤ 2N_h − 1, and the rest follows by gluing as above. ∎

The bounds 38, 40 and N_h are what this construction gives. Nothing here says that they are least.

## 5. Exact lists for a fixed cross-section

Fix h and y. L(h, y) is the set of z with h × y × z tileable, together with 0. It is closed under addition (gluing), so it has a least finite set of generators.

**Lemma 3.** L(h, y) is the set of lengths of closed walks at node 0 in a finite graph with weighted edges, as follows. A node is a function that gives each of the hy cells of a slice an integer ≥ 0, with at least one 0. Node 0 is the function 0.
From a node, cover the set of cells with value 0 in any way by squares of prime side, give the cells of a square of side s the value s, let m be the least value now, and subtract m everywhere: this is an edge of weight m.

*Proof.* Take a tiling with prime sides and move a slice from z = 0 upwards. Just before the cubes that start at height t are placed, let each cell carry the distance from t to the far end of the cube through it, if that cube starts below t, and 0 if no cube reaches beyond t. The cubes
that start at t cover the cells with 0, by squares of their sides. The next height at which a cube ends is t + m. This gives a walk, which ends at node 0 at height z. Conversely a closed walk of length z at node 0 says where to put cubes, and they fill the box: no cube
reaches beyond z, because the last node is 0. The graph is finite because the values are smaller than min(h, y). ∎

The programs explore the nodes that can be reached. To show that the generators g₁, …, g_r give all of L(h, y), they follow the pairs (node, class of the length), where the classes are those of a finite automaton that recognises the semigroup of g₁, …, g_r. This
is a finite search, and it covers all z.

**Results.** `result.json` ("strips") lists the generators. `strip.cpp` found them. `verify_strips.py` with `strip_check.cpp` proves all of them with separate code, and `verify.py` proves the entries marked "ci" once more. Examples of thickness 7: L(7, 13) is generated by 30 and 42, L(7, 16) by 30, and 7 × 8, 7 × 9, 7 × 11 and 7 × 15 allow no z at all.

## 6. What is not proved

- The exact set of tileable boxes of thickness 7 is known for y ≤ 36 with every z, and for y, z ≥ 100. Between these, for 37 ≤ y ≤ 99, the construction gives many tilings, and nothing shows that the other boxes are not tileable.
- The same gap is open for every thickness h ≥ 9.
- The least n in Theorem 3 is not known.

## 7. Which statements are tested by program

`check_lemmas.py` tests on small cases, from the definitions: Lemma 1, Lemma 2, the table of Theorem 1 against a SAT solver that knows only the definition of a tiling, the table (*) and the row counts on
tilings found by that solver, the case h = 5 in the same way, Theorem 2, and the pinwheel identity cell by cell. Lemma 3 is tested by comparing `verify.py` with the same SAT solver.
