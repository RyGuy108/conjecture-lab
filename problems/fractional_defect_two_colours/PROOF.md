# Proof: two conjectures of Goddard and Xu on two-colourings with fractional defect

The statements are Conjecture 1 (p. 6) and Conjecture 3(b) (p. 16) of W. Goddard and H. Xu, "Colorings with fractional defect", arXiv:1702.01442v2.

G is a finite simple graph. A *colouring* gives each vertex v a number r(v) in [0, 1], the share of colour 1; the share of colour 2 is 1 - r(v). The *overlap* of v and w is

    (1)   min(r(v), r(w)) + min(1 - r(v), 1 - r(w))  =  1 - |r(v) - r(w)|,

the *defect* of v is the sum of its overlaps with its neighbours, and D(G, 2) is the least possible largest defect. (The least value exists, since the largest
defect is a continuous function on a compact set.)

**Theorem 1.** D(G, 2) < 2 for every outerplanar graph G.

**Theorem 2.** D(K_m [] K_n, 2) < (m + n)/2 - 1 for all odd m, n >= 3 with mn > 9.

For odd m and n, (m + n)/2 - 1 = ceil(m/2) + ceil(n/2) - 2, so Theorem 2 is Conjecture 3(b) as printed.

## 1. Outerplanar graphs

The defect of a vertex is computed inside its component, and a component with one vertex has defect 0. So let G be connected with n >= 2 vertices. Outerplanar means that the
vertices can be put on a circle, in the order 0, 1, ..., n-1, so that the edges are chords no two of which cross. (This is the usual definition, a drawing in the plane with every vertex on the outer face, in another form: for n >= 3 one can add edges until the outer face is bounded by a cycle through all vertices, and the other edges are chords of this cycle.) Let d(v) be the distance from vertex 0, and call the set of
vertices at distance i *layer* i. A *child* of v is a neighbour in layer d(v) + 1, a *parent* a neighbour in layer d(v) - 1. All other neighbours are in the layer of v.

**Lemma 1.** If ab is an edge and a < x < b, then d(x) >= min(d(a), d(b)) + 1.

*Proof.* 0 is not strictly between a and b. No edge crosses ab, so a path from x to 0 passes through a or b, and x is neither. QED

**Lemma 2.** Each vertex v has at most one neighbour u < v and at most one neighbour w > v in its own layer. If w exists, every child of v is less than w. If u exists, every child of v is
greater than u.

*Proof.* If v < w < w' and both w and w' are neighbours of v in its layer, the edge vw' and Lemma 1 give d(w) >= d(v) + 1, which is false. The same holds on the other side. If x > w is a child of v, the edge
vx has w strictly inside it, and d(w) >= min(d(v), d(v) + 1) + 1, which is false. The same holds for u. QED

Call v *full* if both u and w exist. Let key(y) be the least element of the set of y and its children, and order the vertices by the pairs (key(y), y); write y << z if y comes first.

**Lemma 3.** Let v be full, with u < v < w as above. Then v << w, and x << w for every neighbour x of v in another layer.

*Proof.* The lower neighbour of w in its layer is v. By Lemma 2 for w, every child of w is greater than v, so key(w) > v.

- v: key(v) <= v < key(w).
- A parent x of v: v is a child of x, so key(x) <= v < key(w).
- A child x of v: x < w by Lemma 2, and x is not v. If x < v, then key(x) <= x < key(w). If v < x < w, then no child x' of w has v < x' < x, since the edges vx and x'w would cross. So key(w) >= x >= key(x), and if key(w) = key(x),
  the pair of x is smaller, because x < w. QED

*Proof of Theorem 1.* Let D >= 1 be the largest degree and K = 2D + 2. Let rk(y) in {1, ..., n} be the position of y in the order <<, and

    (2)   s(y) = K^(rk(y) - n) / (4D),   so 0 < s(y) <= 1/(4D).

Put r(y) = s(y) if d(y) is even and r(y) = 1 - s(y) if d(y) is odd. By (1), two neighbours in one layer overlap by 1 - |s(y) - s(z)|, and two neighbours in adjacent layers by s(y) + s(z).

If v is not full, it has at most one neighbour in its layer, and its defect is at most 1 + D * 2/(4D) = 3/2.

If v is full, let b be the number of its neighbours in other layers; b <= D - 2. By Lemma 3, s(v) and all s(x) with x such a neighbour are at most s(w)/K. The overlap with u is at most 1. So the defect of v is at most

    (3)   1 + (1 - s(w) + s(v)) + sum over x of (s(v) + s(x))  <=  2 - s(w) (1 - (1 + 2b)/K)  <  2,

because 1 + 2b <= 2D - 3 < K. QED

The bound (3) can come arbitrarily close to 2 as n grows. Theorem 1 says nothing about a gap below 2 that would hold for all outerplanar graphs.

## 2. Rook's graphs

A vertex of K_m [] K_n is a cell of an m x n board, and two cells are adjacent if they share a row or a column. A colouring is an m x n matrix M with entries in [0, 1]. Let rho_i be the sum of row i and sigma_j the
sum of column j. Let m, n >= 3 be odd. M has *property P(m, n)* if

- (a) every defect is less than (m + n)/2 - 1;
- (b) |rho_i - n/2| < 3/2 for every row and |sigma_j - m/2| < 3/2 for every column;
- (c) at least (m + 1)/2 rows have |rho_i - n/2| < 1/2, and at least (n + 1)/2 columns have |sigma_j - m/2| < 1/2. Such rows and columns are called *balanced*.

**Lemma 4.** This matrix, with all entries divided by 69, has P(3, 5). Its largest defect is 206/69 < 3.

    1  69   1   4  69
    69  1  69  11  28
    0   0   0  69  69

*Proof.* A finite computation (check_lemmas.py; verify.py checks that every defect is below 3). The row sums are 144, 178, 138 and the column sums 70, 70, 70, 84, 166, all over 69; 5/2 is 172.5/69 and 3/2 is 103.5/69. So rows 1 and 2 are balanced, at the distances 28.5/69 and 5.5/69 from 5/2 (row 3 is not: its distance is 1/2), and the
first four columns are. That is what (c) asks for. QED

**Lemma 5.** If some M has P(m, n), then some matrix has P(m, n + 2).

*Proof.* Choose a set R of (m + 1)/2 balanced rows. Append a column y with 1 in the rows of R and 0 in the others, and then the column 1 - y. Let M' be the new matrix. Its bound in (a) is (m + n)/2.

An old cell with entry x gains the overlaps 1 - |x - 0| and 1 - |x - 1|, together 1, so its defect is still less than the bound. For a new cell, the entry 1 overlaps an entry x by x, the entry 0 by 1 - x, and
the two new cells of a row do not overlap. So the defects are

- in column y, row i in R (entry 1): rho_i + (m+1)/2 - 1 < (n+1)/2 + (m-1)/2 = (m+n)/2;
- in column y, row i not in R (entry 0): n - rho_i + (m-1)/2 - 1 < (n+3)/2 + (m-3)/2 = (m+n)/2;
- in column 1 - y, row i in R (entry 0): n - rho_i + (m+1)/2 - 1 < (m+n)/2;
- in column 1 - y, row i not in R (entry 1): rho_i + (m-1)/2 - 1 < (m+n)/2.

So M' has (a). All row sums grow by 1, and so does n/2, so the rows keep (b) and (c). The old column sums do not change, and the two new ones are (m+1)/2 and (m-1)/2, which gives (b).

For (c) one more balanced column is enough: M has (n+1)/2 of them, and (n+3)/2 are needed; the step gives two. In one row of R replace the entry 1 of y by 1 - e and the 0 next to it by e. No row sum changes, and the new column sums are (m+1)/2 - e and
(m-1)/2 + e, so both columns are balanced for 0 < e < 1. All inequalities in (a), (b) and (c) are strict and finitely many, so they survive for small e > 0. QED

*Proof of Theorem 2.* Transposing a matrix with P(m, n) gives one with P(n, m), so Lemma 5 also leads from (m, n) to (m + 2, n). From (3, 5) one reaches (3, n) for every odd n >= 5 and then (m, n) for every odd m >= 3 and n >= 5. The
remaining case n = 3, m >= 5 is the transpose of (3, m). By (a), D(K_m [] K_n, 2) < (m+n)/2 - 1. QED

## 3. What is not shown

- Conjecture 3(a) of the source, the value (m + n - 3)/2 for m + n odd, is not treated.
- Conjecture 4 of the source, on 4-regular graphs, is not treated. Conjecture 2 was refuted by others (STATEMENT.md).

## 4. What the program checks

check_lemmas.py tests Lemmas 1 to 3, the overlap formulas and (3) on all connected outerplanar graphs with at most 5 vertices in a fixed cyclic order and on 400 random ones with 6 to 14 vertices, and Lemma 5 with its four defects on boards, always from the definitions. It also checks Lemma 4: the defect 206/69, (b) and (c). verify.py checks the
two theorems in a finite range, with a board for each size; for 3 x 5 it is the board of Lemma 4.
