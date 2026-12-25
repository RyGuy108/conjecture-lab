# Representation numbers of rook graphs

The proof below was found in the scouting round for this repository and read line by line, with some steps added, by the author of
this file. Sections 1 to 3 and 6 were then read line by line by one other agent of the same model family, no error found in it. The whole file was then reviewed by account D on another model on 2026-12-25 with no error found (RESULT.md, Review; a review of correctness, not of novelty); not read by a person.
After that reading, l ≤ k − 1 and the remark at the end of Section 3 were added, Section 4 was rewritten and the 4 × 8 board was added in Section 5, partly on that reader's proposal. Parts that a script checks are named in the last section.

## Definitions

Graphs are finite and simple. In a word, two letters x ≠ y **alternate** if deleting all other letters leaves no factor xx and no factor yy. A
word over V(G) in which every vertex occurs exactly k times (**k-uniform**) **represents** G if x and y alternate exactly when xy is an
edge, for all x ≠ y. **R(G)** is the least k for which G has a k-uniform representing word.

Rook_{m,n} = K_m □ K_n has the vertices (r, c) with 0 ≤ r < m, 0 ≤ c < n. Two different vertices are adjacent if they have the same r (**row**)
or the same c (**column**).

**Theorem 1.** Let 2 ≤ m ≤ n. Then R(Rook_{m,n}) = m if m = n, and R(Rook_{m,n}) = m + 1 if m < n.

For m = 1 the graph is complete and R = 1.

## 1. Structure of representing words

Let m, n ≥ 2, let w be a k-uniform word that represents Rook_{m,n}, and let L = kmn be its length. Let W be the bi-infinite periodic word
...www..., with letters W_t, t ∈ Z, and W_1 ... W_L = w. For a letter x let N_x(t) be the number of occurrences of x at the positions 1, ..., t if t ≥ 0,
and for t < 0 let it be defined by the rule N_x(t) − N_x(t − 1) = 1 if W_t = x and 0 otherwise.

**Lemma 0.** Let x ≠ y be letters. They alternate in w if and only if they alternate in W, and if and only if N_x − N_y takes exactly two values. If they do
not alternate, N_x − N_y takes at least three values.

*Proof.* If x, y alternate in w, the restriction of w to {x, y} is (xy)^k or (yx)^k, and so they alternate in W. The converse is clear. The
function N_x − N_y changes by +1 at each x, by −1 at each y and not at other letters. It takes exactly two values if and only if no two consecutive changes have the
same sign, that is, if x and y alternate in W. It is not constant. ∎

For adjacent letters x, p and an integer t write x <_t p if the first occurrence of x after position t comes before the first occurrence of p after
position t. The bracket [A] is 1 if A is true and 0 if not. For adjacent x, p and all s ∈ Z,

(1)  (N_x − N_p)(s) − (N_x − N_p)(t) ∈ {0, 1} if x <_t p, and ∈ {−1, 0} if p <_t x,

because the two values differ by one and the next change after t is +1 in the first case and −1 in the second.

**Lemma 1 (rectangle rule).** Let r ≠ r', c ≠ c', x = (r, c), y = (r', c'), p = (r, c'), q = (r', c). For every t,
[x <_t p] + [p <_t y] = [x <_t q] + [q <_t y].

*Proof.* Let a be the left side, b the right side, and D(s) = (N_x − N_y)(s) − (N_x − N_y)(t). By (1) for the pairs x, p and p, y, D takes values in
{a − 2, a − 1, a}. By (1) for x, q and q, y it takes values in {b − 2, b − 1, b}. As x and y are not adjacent, D takes at least three values (Lemma 0). So both sets are
equal to the set of values of D, and a = b. ∎

**Lemma 2 (common cyclic orders).** The restriction of W to a row repeats one cyclic order of its n letters, that is, of the columns. This cyclic order
is the same for all rows. In the same way each column repeats a cyclic order of the rows, and it is the same for all columns.

*Proof.* The letters of a row alternate pairwise. So between two consecutive occurrences of any of them each other one occurs exactly once, and any n consecutive letters of
the restriction are different. Therefore the restriction has period n and repeats a cyclic order. Now fix t and two rows r ≠ r'. Write c <_r c' for (r, c) <_t (r, c'). This is
the linear order in which row r is read after t. Let C⁺ = {c : (r, c) <_t (r', c)} and C⁻ the set of the other columns. Lemma 1 says for c ≠ c'

[c <_r c'] + [c' ∈ C⁺] = [c ∈ C⁺] + [c <_{r'} c'].

If c and c' are both in C⁺ or both in C⁻, then c <_r c' holds exactly when c <_{r'} c' does. If c ∈ C⁺ and c' ∈ C⁻, then [c <_r c'] = 1 + [c <_{r'} c'], so c <_r c' and
c' <_{r'} c. Hence row r reads first C⁺ and then C⁻, row r' reads first C⁻ and then C⁺, and the orders inside C⁺ and C⁻ are the same in both rows. These are the same cyclic
order. The statement for the columns follows by exchanging the roles of rows and columns. ∎

Rename the rows and the columns so that every row is read in the cyclic order 0, 1, ..., n − 1 of the columns and every column in the cyclic order 0, 1, ..., m − 1 of the rows. This is an
automorphism of the graph. Row indices are taken mod m and column indices mod n.

For a position p with W_p = (r, c) let R(p) be the next position after p that holds a letter of row r. It holds (r, c + 1). Let D(p) be the next position after p that holds
a letter of column c. It holds (r + 1, c). Let S(p) be the next position that holds the same letter (r, c). The maps R, D and S are bijections of Z, and

(2)  R^n = D^m = S, and S^k(p) = p + L.

**Lemma 3.** R D = D R.

*Proof.* Let W_p = x = (r, c), t = p − 1, p' = (r, c + 1), q = (r + 1, c), y = (r + 1, c + 1). As m, n ≥ 2, these are four different letters as in Lemma 1. The first letter after t is x, so x <_t p' and
x <_t q, and Lemma 1 gives [p' <_t y] = [q <_t y]. Let y_1 < y_2 be the first two positions after t that hold y. The position R(p) is the first one after t that holds p', and D(R(p)) is the first
position after R(p) that holds y. If p' <_t y, then R(p) < y_1 and D(R(p)) = y_1. If y <_t p', then y_1 < R(p) < y_2, since y and p' alternate, and D(R(p)) = y_2. The same argument with
q in place of p' gives R(D(p)): it is y_1 if q <_t y and y_2 otherwise. So both are equal. ∎

Fix a position p_0 that holds (0, 0) and put T(i, j) = D^i R^j (p_0) for (i, j) ∈ Z². Let τ = (m, −n).

**Lemma 4.** (a) T(i, j) holds the letter (i mod m, j mod n), and T is strictly increasing in i and in j. (b) T(u + τ) = T(u) for u ∈ Z². If T(u) = T(v), then v − u is a multiple of τ. Every position
is a value of T. (c) T(i, j + n) = S(T(i, j)) and T(i, j + kn) = T(i, j) + L.

*Proof.* (a) and (c) follow from the definitions, (2) and Lemma 3. (b) T(i + m, j − n) = D^m R^{−n} T(i, j) = T(i, j) by (2). If T(i, j) = T(i', j'), the letters are equal, so i' − i = am and j' − j = bn, and
T(i', j') = S^{a+b}(T(i, j)). As S increases positions, a + b = 0. The positions that hold (r, c) are S^l(T(r, c)) = T(r, c + ln), l ∈ Z. ∎

Call (a, b) ∈ Z² a **corner** if T(a, b) > T(a − 1, b + n − 1). If (a, b) is a corner, so are (a, b) + τ and (a, b) + (0, kn), by Lemma 4. The **class** of (a, b) is (a mod m, b mod n).

**Lemma 5.** Every one of the mn classes contains a corner.

*Proof.* Let y = (r, c) and x = (r − 1, c − 1). They are different and not adjacent, so they do not alternate. In one period there are k occurrences of x, k gaps between consecutive occurrences of x and k
occurrences of y. If every gap contained a y, every gap would contain exactly one and x, y would alternate. So there is a position P that holds x such that no y stands between P and S(P). Write P = T(a − 1, b − 1). Then (a, b) is
in the class (r, c), S(P) = T(a − 1, b + n − 1), and T(a, b) is a position after P that holds y. So T(a, b) > S(P). ∎

For u, v ∈ Z² write u ≤ v if this holds in both coordinates.

**Lemma 6.** If (a, b) is a corner and T(v) ≥ T(a, b), then v + lτ ≥ (a, b) for some l ∈ Z.

*Proof.* Replace v by v + lτ = (e, f) with a ≤ e ≤ a + m − 1. This does not change T(v). If f ≥ b, we are done. Otherwise (e, f) ≤ (a + m − 1, b − 1) = (a − 1, b + n − 1) + τ, so
T(v) ≤ T(a − 1, b + n − 1) < T(a, b), a contradiction. ∎

## 2. Lower bound

**Proposition 7.** If m, n ≥ 2 and Rook_{m,n} has a k-uniform representing word, then lm + (k − l)n ≥ mn for some integer l with 1 ≤ l ≤ k − 1.

*Proof.* Let q_0 be a corner. Take all corners u with T(q_0) ≤ T(u) < T(q_0) + L, one for each value of T, in the order of T: q_0, q_1, ..., q_s. By Lemma 5 and since adding (0, kn) maps corners to corners of the same
class and adds L to T, these corners meet all classes. So s + 1 ≥ mn. Put q_{s+1} = q_0 + (0, kn), so that T(q_{s+1}) = T(q_0) + L. By Lemma 6, applied to q_0 and q_1, then to q_1 and q_2 and so on, we can add multiples of
τ to q_1, ..., q_{s+1}, one after the other, such that q_0 ≤ q_1 ≤ ... ≤ q_{s+1}. This changes neither the classes nor the values of T. Now q_{s+1} = q_0 + (lm, (k − l)n) for some l ∈ Z, and 0 ≤ l ≤ k because q_0 ≤ q_{s+1}. The values
T(q_i) are strictly increasing, so consecutive points are different, and each step raises the sum of the coordinates by at least 1. Hence lm + (k − l)n ≥ s + 1 ≥ mn. If l = 0, all q_i have the same first coordinate and meet at most n < mn
classes, a contradiction. If l = k, all q_i have the same second coordinate and meet at most m < mn classes, a contradiction. So 1 ≤ l ≤ k − 1. ∎

*Lower bound in Theorem 1.* Let 2 ≤ m ≤ n and let l be as in Proposition 7. Then kn ≥ lm + (k − l)n ≥ mn, so k ≥ m. If k = m, then lm + (m − l)n ≥ mn, that is, l(m − n) ≥ 0, and since l ≥ 1 this gives n ≤ m, so n = m. ∎

## 3. Upper bound: explicit words

Take a walk q_0 = (0, 0), q_1, ..., q_M = (lm, hn) in Z² in which each step adds (0, 1) (**right**) or (1, 0) (**down**), and suppose that its points meet every class. For a right step from (a, b) write the block
(a, b)(a + 1, b) ... (a + m − 1, b), and for a down step from (a, b) the block (a, b)(a, b + 1) ... (a, b + n − 1), with indices mod m and mod n. The word is the product of the blocks of the M steps.

**Proposition 8.** This word is (l + h)-uniform and represents Rook_{m,n}.

*Proof.* There are hn right steps. They are made from each column class h times, so each letter occurs h times in their blocks. In the same way each letter occurs l times in the blocks of the lm down steps. So the word is (l + h)-uniform.

The pointer of a row is the column after the last one that was read in this row, and 0 at the start. The pointer of a column is defined in the same way. *When the walk is at (a, b), the pointer of every row is b and the pointer of every column is a.* This is
true at the start. The block of a right step reads (r, b) once in every row r, where it is due, and the pointer of each row becomes b + 1. In column b it reads the rows a, a + 1, ..., a + m − 1 in the order in which they are due, and the pointer is a again. The
other columns are not read. The same holds for down steps with rows and columns exchanged. So each row is read as 0, 1, ..., n − 1, 0, 1, ... and each column as 0, 1, ..., m − 1, 0, .... The letters of a row occur equally often, so the reading of a row consists of whole
rounds and its letters alternate pairwise. The same is true for columns. So adjacent letters alternate.

Let x = (r, c) and y = (r', c') with r ≠ r' and c ≠ c', and p = (r, c'). When the walk is at a point of the class (r, c), row r reads c next, so x comes before the next p, and column c' reads r next, so p comes before the next y. So N_x − N_p and N_p − N_y both have the
smaller one of their two values. When the walk is at a point of the class (r + 1, c + 1), row r reads c last, so p comes before the next x, and column c' reads r last, so y comes before the next p. So both differences have the larger value. Hence N_x − N_y takes two values that differ by 2, and x and y do not
alternate. ("Next" refers to the periodic word; the differences are taken at the time when the walk is at the point.) ∎

*Upper bound in Theorem 1.* Write R for right and D for down.

- n = m: the walk (R^{m−1} D)^m. For i = 0, ..., m − 1 it visits m consecutive points in the row i of Z², so it meets all classes. It ends at (m, m(m − 1)). So l = 1, h = m − 1, and the word is m-uniform.
- n > m: the walk (R^{n−1} D)^m R^m. For i = 0, ..., m − 1 it visits n consecutive points in the row i. It ends at (m, m(n − 1) + m) = (m, mn). So l = 1, h = m, and the word is (m + 1)-uniform.

Together with Section 2 this proves Theorem 1. ∎

*Remark.* The converse of Proposition 7 also holds, but says no more than Theorem 1: if l, h ≥ 1 and lm + hn ≥ mn, then the last step of Section 2 gives l + h ≥ R(Rook_{m,n}), and a k-uniform representing word gives a (k + 1)-uniform one (proof of
Proposition 10). It is not claimed that a word with a chain of the given type (lm, hn) exists.

The upper bound m + 1 is not new: it is Theorem 10 of Broere and Zantema (arXiv:1808.01800) for the 2-uniform word (1 2 ... n)(1 2 ... n) of K_n. The proof above does not use it.

Example, m = n = 3 (letters rc): 00 10 20 | 01 11 21 | 02 00 01 | 12 22 02 | 10 20 00 | 11 12 10 | 21 01 11 | 22 02 12 | 20 21 22.

## 4. Bishop graphs

Bishop_{m,n} has the squares (r, c), 0 ≤ r < m, 0 ≤ c < n, as vertices, and two different squares are adjacent if they have the same sum r + c or the same difference r − c.

**Corollary 9.** Let 4 ≤ m ≤ n. Then ⌊m/2⌋ + 1 ≤ R(Bishop_{m,n}) ≤ ⌊(m + n)/2⌋.

*Proof.* Lower bound: let a = ⌊m/2⌋ and b = ⌈m/2⌉ + 1, so 2 ≤ a < b and a + b − 1 = m ≤ n. The squares (i + j, i − j + b − 1) with 0 ≤ i < a and 0 ≤ j < b lie on the board, since both coordinates are between 0 and a + b − 2. The sum is 2i + b − 1 and the
difference is 2j − b + 1. So the squares are different, and two of them are adjacent exactly when they have the same i or the same j: they induce Rook_{a,b}. By Theorem 1, R(Rook_{a,b}) = a + 1, and deleting letters from a word shows R(Bishop_{m,n}) ≥ a + 1.

Upper bound: let q = ⌊(m + n)/2⌋. Adjacent squares have r + c of the same parity, so the graph is the disjoint union of its two colour classes, with no edges between them. In one class all sums have one parity, and all differences have the same one. The sums take values among the m + n − 1 integers 0, ..., m + n − 2, and
the differences among the m + n − 1 integers −(n − 1), ..., m − 1. So each takes at most ⌈(m + n − 1)/2⌉ = q values in the class. A square is determined by its sum and its difference, so (r, c) ↦ (r + c, r − c) embeds the class as an induced subgraph in Rook_{q,q}, and by Theorem 1 the class has a q-uniform representing word. The product of the words for
the two classes represents the whole graph: a letter x of the first word and a letter y of the second one give x...xy...y with q ≥ 2 copies of each, and do not alternate. ∎

The lower bound is that of Kitaev and Pyatkin (arXiv:2609.22311, Proposition 9), with the value from Theorem 1 put in. Their upper bound is R(Rook_{n,n}), which is n by Theorem 1.

*Remark (on the printed proof of that proposition).* It says that for m ≤ n the graph Bishop_{m,n} is an induced subgraph of Rook_{n,n}. For 2 ≤ m ≤ n this is not so. Rook_{n,n} is the line graph of K_{n,n}. The first two rows of the board contain in each colour class an induced path on n vertices, one square in each column. A set of n edges of K_{n,n} whose line graph is a
path on n vertices forms a path with n edges, which has n + 1 vertices. There are no edges between the colour classes, so the two paths in K_{n,n} would have no vertex in common, and K_{n,n} would have at least 2n + 2 vertices. Only each colour class embeds. The statement of the proposition is not affected, since the two words can be written one after the other as above.

## 5. Knight graphs

Knight_{m,n} has the squares (r, c), 0 ≤ r < m, 0 ≤ c < n, as vertices, and two squares are adjacent if they differ by 1 in one coordinate and by 2 in the other one.

**Proposition 10 (computer-assisted).** Let B be the 5 × 6 board without its four corner squares. The knight graph on B has no 3-uniform representing word, and neither has Knight_{4,8}. Hence R(Knight_{m,n}) ≥ 4 for every
board that contains a 5 × 6 or a 4 × 8 board, that is, for all 4 ≤ m ≤ n except (4, 4), (4, 5), (4, 6), (4, 7) and (5, 5).

*Proof of the second statement from the first.* If n ≥ 8, the board contains 4 × 8; if 5 ≤ m ≤ n and n ≥ 6, it contains 5 × 6; the five pairs named are what is left. So Knight_{m,n} contains Knight_{4,8} or the knight graph on B as an induced subgraph. Deleting letters from a k-uniform representing word leaves one for the induced subgraph. It remains to go
from "no 3-uniform word" to R ≥ 4: if v is a k-uniform word that represents G and π is the word of the first occurrences in v in their order, then πv is a (k + 1)-uniform word that represents G. Indeed, if x and y alternate in v and x
occurs first, then π has x before y and πv restricts to xy(xy)^k. If they do not alternate in v, they do not in πv. So a graph without a 3-uniform word has no 1- or 2-uniform one. ∎

*Proof of the first statement.* By Lemma 12 it is equivalent to the unsatisfiability of the two CNFs printed by `gen_cnf.py 5 6 3 14 0 5 24 29`, with first letter (2, 2), and by `gen_cnf.py 4 8 3 12`, with first letter (1, 4). CaDiCaL 3.1.1 found both unsatisfiable, and the LRAT proofs were
accepted by cake_lpr and by lrat-check. This was done outside CI. The script verify_knight.py checks only that the CNFs are the right ones. ∎

**Corollary 11.** Let 4 ≤ m ≤ n. Then R(Knight_{m,n}) = 3 for (m, n) = (4, 4), (4, 5), (4, 6), (4, 7), (5, 5), and R(Knight_{m,n}) ≥ 4 for all other pairs. For n ≤ 8 the value for the other pairs is 4.

*Proof.* The word for Knight_{8,8} in result.json is 4-uniform and represents it (checked by verify.py). Deleting letters gives 4-uniform words for the smaller boards. The lower bound 4 is Proposition 10. For Knight_{5,5} and
Knight_{4,7}, result.json has 3-uniform words, and the second one gives 3-uniform words for (4, 4), (4, 5) and (4, 6). All five graphs contain Knight_{4,4}, which is not 2-representable (Kitaev and Pyatkin, arXiv:2609.22311, Section 2.5) and not complete. ∎

**Remark (boards of size at least 7 × 7).** For m, n ≥ 7 the bound R(Knight_{m,n}) ≥ 4 follows in one step from a published theorem. The 16 squares
(0, 3) + e_1(1, −2) + e_2(1, 2) + e_3(2, −1) + e_4(2, 1), e_i ∈ {0, 1}, lie on the 7 × 7 board, are different, and induce the 4-dimensional cube Q_4 (test_problem.py). Pyatkin and Safarova (Diskretn. Anal. Issled. Oper. 33(2) (2026) 97-114)
proved that Q_4 has no 3-uniform word; problems/representation_number_cube5 in this repository replays a short search for it. No board 5 × n with n ≤ 12 and none of the boards 4 × 8, 6 × 6, 6 × 7, 6 × 8 contains Q_4 as an induced
subgraph (a computer check with networkx, not repeated in CI). So Proposition 10 is needed for these boards.

## 6. Why the two searches are right

**Lemma 12 (gen_cnf.py).** Let G be a graph on a set of squares, z one of them and k ≥ 1. The CNF of gen_cnf.py is satisfiable if and only if G has a k-uniform representing word.

*Proof.* Write x_0, ..., x_{k−1} for the occurrences of x from left to right and a < b if a stands to the left of b. In a k-uniform word, x and y alternate if and only if one of the two patterns x_0 < y_0 < x_1 < y_1 < ... < x_{k−1} < y_{k−1} and
y_0 < x_0 < ... < y_{k−1} < x_{k−1} holds, because the restriction to {x, y} is then (xy)^k or (yx)^k.

If G has a k-uniform representing word, then it has one that begins with z: moving the first letter u of a representing word to the end keeps the word representing, since a restriction (uy)^k becomes (yu)^k and conversely. Give the variables for two occurrences of different letters
their values in this word and the variable of an edge xy the value that tells which pattern holds. The clauses on three occurrences and the clauses "x_i < y_j implies x_i < y_{j+1}" hold in a linear order. The clauses of an edge state all comparisons of its pattern, the two clauses
of a non-edge state that each pattern fails somewhere, and the unit clauses say that z comes first.

Conversely, a satisfying assignment together with x_i < x_j for i < j is a tournament on the occurrences. If it has a cycle, it has one of length 3. Three different letters are excluded by the first clauses. A 3-cycle with exactly two equal letters is, up to names, y_i < y_j < x_l < y_i with i < j, and the
clauses "x_l < y_h implies x_l < y_{h+1}" give x_l < y_j, a contradiction. Three equal letters form no cycle. So we have a linear order, that is, a k-uniform word, and by the clauses for edges and non-edges it represents G. ∎

**Lemma 13 (the search in verify.py).** If verify.py accepts an entry (m, n, k, tree) of "none", then Rook_{m,n} has no k-uniform representing word.

*Proof.* Suppose it has one. As above we can shift it so that it begins with (0, 0). A permutation of the columns 1, ..., n − 1 and a permutation of the rows 1, ..., m − 1 are automorphisms that fix (0, 0), so we can also assume that the squares (0, 0), (0, 1), ..., (0, n − 1) first occur in this order and
(0, 0), (1, 0), ..., (m − 1, 0) too. Let w be such a word. The script keeps partial orders on the occurrences and starts with the comparisons just named and x_0 < x_1 < ... < x_{k−1}. These hold in w. If a partial order holds in w, so does everything that `close` adds: consequences by transitivity; for an edge with one refuted pattern, the other
pattern; for a non-edge, the reverse of the only comparison of a pattern that is not yet known to hold. So `Contradiction` is not raised for it, and if `close` returns True the script stops with an error. When the script splits on two different occurrences a, b, one of a < b and b < a holds in w, so one of the two branches again holds in w and stays on the stack. So
the stack never becomes empty, and the script cannot finish without an error. The tree is not used in this argument, so a wrong tree cannot make a false statement pass. ∎

## 7. What is checked by program

- verify.py: the words for Rook_{m,n} with 2 ≤ m ≤ 6, m ≤ n ≤ m + 2, for Knight_{5,5}, Knight_{4,7}, Knight_{4,8}, Knight_{5,6} and Knight_{8,8}, on all pairs of letters; and by its own search that Rook_{2,2}, Rook_{2,3}, Rook_{3,4}, Rook_{4,5} have no k-uniform representing word for k = 1, 2, 3, 4.
- test_problem.py: the words of Section 3 for all 2 ≤ m ≤ 7, m ≤ n ≤ 9; Lemmas 2, 3 and 5 and the inequality of Proposition 7 on 40 representing words that come from Proposition 8 (random walks that meet all classes) with random exchanges of neighbours, so not on representing words of every kind; the two embeddings and the
  words of Section 4 for 4 ≤ m ≤ n ≤ 8, and the induced paths of the remark.
- verify_knight.py: that the CNFs are the two of Proposition 10, and that they are the ones whose proofs were accepted outside CI.
- check_lemmas.py (run by test_problem.py; written by the reviewer, 2026-12-25): from the definitions, on every representing word that begins with the square 0 of Rook_[2,2] (k = 2, 3), Rook_[2,3] (k = 3) and on 250 of the 2,124 of Rook_[2,4] (k = 3), found by a search over all words, and on shifted and exchanged words of Section 3 for five larger boards: Lemma 0, (1), Lemmas 1 to 6, (2) and the chain of Proposition 7; that no k-uniform word exists below the value of Theorem 1 for Rook_[2,2], Rook_[2,3], Rook_[2,4] and Rook_[3,3] (k ≤ 2); Proposition 8 with its pointers on all walks of nine types; the two walks of Theorem 1 for 2 ≤ m ≤ 6, m ≤ n ≤ 7 and the printed example; Corollary 9 for 4 ≤ m ≤ n ≤ 7 and its remark on five boards; the list of boards in Proposition 10 and the word πv; Corollary 11's words; Lemma 12 on 42 small formulas (21 satisfiable), against the same search; Lemma 13 on the two smallest entries and on boards that have a word. Its self-test replaces 17 statements by wrong ones and notices each.
- Not checked by program: the proofs of Lemmas 0 to 6, Propositions 7 and 8 for general m and n, Lemmas 12 and 13, Corollary 9 for general m and n; that Knight_[4,4] has no 2-uniform word (cited). Outside this repository the second reader tested the lemmas and the chain of Proposition 7 on 383 words found by a SAT solver, not made by the walks; no failure.
