# Proof: automorphisms of prime order without fixed vertices in products of graphs

A graph with n vertices is *palindromic* if it has an automorphism f with f^2 = 1 that has no fixed vertex (n even) or exactly one (n odd). R. H. Hammack and J. L. Shive ("Palindromic products", Art Discrete Appl. Math. 4 (2021)) found out when a Cartesian or strong product of two connected graphs is palindromic. Shive's thesis ("Palindromic Products", Virginia Commonwealth University, 2021), section 1.1, says: "At this time, we are only considering cases where the product is connected, and we leave any cases where the product is disconnected to conjecture."

Graphs are finite and simple, and may be disconnected. p is a prime. A *p-map* is an automorphism f with f^p = 1; the identity is one. A graph is *p-free* if it has a p-map without fixed vertex, and *odd-good* if it has a 2-map with exactly one fixed vertex. G * H is the Cartesian product or the strong product, the same one throughout.

**Theorem.** For all graphs G and H, connected or not, and all primes p:

(A) G * H is p-free if and only if G or H is p-free.

(B) G * H is odd-good if and only if G and H are both odd-good.

**Corollary 1.** G * H is palindromic if and only if both G and H are palindromic, or one of them is palindromic and has an even number of vertices.

*Proof.* If G * H has an odd number of vertices, so have G and H, and this is (B). Otherwise it is (A) for p = 2: if, say, G is 2-free, its order is even and it is palindromic. Conversely, if both are palindromic and one has even order, this one is 2-free. QED

**Corollary 2.** G * H has an automorphism, not the identity, all of whose cycles have the same length, if and only if G or H has one.

*Proof.* If all cycles of f have length n > 1 and p divides n, then f^(n/p) is a p-map without fixed vertex. QED

"If" is clear in (A) and (B): use f x id and f x g. There is no version of (B) for odd p: the product of 2K1 and 2K1 is 4K1, which has a 3-map with one fixed vertex, and 2K1 has none.

## 1. Known theorems on products

These are used; see R. Hammack, W. Imrich, S. Klavzar, Handbook of Product Graphs (2011), the chapters on Cartesian and strong products.

(P1) A connected graph is a product of prime graphs in only one way, up to order and isomorphisms (Cartesian: Sabidussi 1960, Vizing 1963; strong: Doerfler and Imrich 1970, McKenzie 1971). A product of connected graphs is connected.

(P2) Let T be the product of the connected prime graphs Q_i, i in I. For the strong product suppose also that no two vertices of T have the same closed neighbourhood. Then every automorphism s of T permutes the coordinates: there are a permutation pi of I and isomorphisms s_i from Q_i to Q_pi(i) with s(x)_pi(i) = s_i(x_i) (Cartesian: Imrich 1969, Miller 1970; strong: Doerfler and Imrich 1970).

## 2. Connected graphs: classes of vertices

Let C be connected. For the strong product call two vertices equivalent if they have the same closed neighbourhood; for the Cartesian product let every class have one vertex. Let T(C) be the quotient graph, with weights w(X) = |X|. For the strong product no two vertices of T(C) have the same closed neighbourhood. T(C1 * C2) is the product of T(C1) and T(C2), with w(X1, X2) = w(X1) w(X2).

For a p-map s of T(C) that keeps the weights let N(s) be the number of vertices X with s(X) = X whose weight is not divisible by p. Then

- C is p-free if and only if N(s) = 0 for some s;
- C is odd-good if and only if N(s) = 1 for some s, with p = 2.

Indeed, a p-map f of C gives such an s. The number of fixed vertices of f in a fixed class X is w(X) modulo p. So N(s) = 0 if f has no fixed vertex; and if p = 2 and f has one, then N(s) = 1. Conversely, given s, choose bijections between the classes in each cycle of length p whose composition around the cycle is the identity, and in each fixed class a permutation with cycles of length p and, if p does not divide the weight, some fixed points, one if p = 2. Every such map is an automorphism of C.

## 3. Connected graphs: the main lemma

**Lemma.** Let T = T1 x T2 be a product of two quotients as in section 2, with w = w1 w2, and let s be a p-map of T that keeps w. Then there are p-maps t1 of T1 and t2 of T2 that keep w1 and w2, numbers N1, N2 >= 0, and finitely many triples of integers m, k, l >= 1 with

    N(s) = N1 N2 (product of all m),   N(t1) = N1 (product of all m^k),   N(t2) = N2 (product of all m^l).

So N(s) = 0 implies N(t1) = 0 or N(t2) = 0, and N(s) = 1 implies N(t1) = N(t2) = 1. With section 2 this proves (A) and (B) for connected graphs.

*Proof.* Write T1 and T2 as products of prime graphs Q_i with i in I1 and i in I2, and let I be the union of I1 and I2. Take pi and s_i from (P2). As s^p = 1 and the Q_i have more than one vertex, the cycles of pi have length 1 or p, and around a cycle of length p the composition of the s_i is the identity. So we may identify the p factors of such a cycle in such a way that s only shifts their coordinates.

*Splitting functions.* Every real function f on T is in exactly one way a sum of functions f_A, for A a subset of I, where f_A(x) depends only on the coordinates in A and adds up to zero over each of these coordinates. If f(s(x)) = f(x) for all x, then by uniqueness f_A(x) = f_pi(A)(s(x)), so f_A = 0 if and only if f_pi(A) = 0. We use this for f = log w and for f = v, where v(x) is the exponent of p in w(x). Both are kept by s, and both are a function on T1 plus a function on T2. So f_A = 0 unless A is a subset of I1 or of I2.

*Mixed cycles.* Call a cycle of pi of length p mixed if it meets both I1 and I2. Let K be the set of all indices in mixed cycles, J1 = I1 - K and J2 = I2 - K. For i, j in K write i ~ j if for every t the indices pi^t(i) and pi^t(j) are both in I1 or both in I2. Suppose f_A is not zero and A contains an index i of K. Then for all t also f_pi^t(A) is not zero, so pi^t(A) lies in I1 or in I2. So every j in A is always on the same side as i. In particular j is in a mixed cycle too, and i ~ j. So A lies in one class of ~.

Two different indices i and pi^d(i), 0 < d < p, of a mixed cycle are not equivalent; otherwise the side would be the same all along the cycle, as d generates the integers modulo p. So pi permutes the classes of ~ in orbits of length p. Each class lies in I1 or in I2, and in each orbit O there are k >= 1 classes in I1 and l = p - k >= 1 classes in I2. By the identification, the product of the factors Q_i with i in a class is the same set R_O for all p classes in O.

*Form of the functions.* So on T1, with u1 for the coordinates in J1 and x_E for those in a class E,

    f1(u1, (x_E)) = a1(u1) + (sum over all classes E in I1 of b_O(x_E)),   O the orbit of E,

with one function b_O on R_O for all classes E in O; on T2 the same holds with a function a2(u2) and the same b_O. Here a1 is kept by s on the coordinates J1, and a2 by s on J2.

*The maps.* Let t1 act as s on the coordinates in J1 and as the identity on the others in T1; the same for t2. These are p-maps, and by the form for f = log w they keep the weights.

*Counting.* Take f = v, and move constants so that every b_O has the least value 0. As v1 and v2 are not negative, a1 and a2 are not negative. A fixed vertex of s consists of a fixed u1, a fixed u2, and one element r_O of R_O for each orbit O, the same in all p classes. There v = a1(u1) + a2(u2) + (sum over O of p b_O(r_O)). This is 0 if and only if all terms are 0. Let N1 be the number of fixed u1 with a1(u1) = 0, N2 the same for u2, and m_O >= 1 the number of r in R_O with b_O(r) = 0. Then N(s) = N1 N2 (product of the m_O). A fixed vertex of t1 is a fixed u1 with any elements x_E, so N(t1) = N1 (product of the m_O^k), and N(t2) = N2 (product of the m_O^l). QED

## 4. All graphs

Take one variable x_Q for every connected prime graph Q. By (P1), connected graphs correspond to monomials, and * to their product. Every graph G is a disjoint union of connected graphs, so it corresponds to a polynomial whose coefficients are the numbers of components of each type. Let [G] be this polynomial with coefficients modulo p, over the field F_p. As * distributes over disjoint unions, [G * H] = [G][H]. Let J be the ideal generated by all x_Q with Q p-free. By section 3, a connected graph is p-free if and only if its monomial is in J.

(i) *G is p-free if and only if [G] is in J.* A p-map permutes the m components of a type C, in orbits of size 1 and p. If it has no fixed vertex and p does not divide m, some component of type C is mapped to itself, so C is p-free. Conversely, if every type C whose number m is not divisible by p is p-free, use its map on all m components, and permute the components of the other types in cycles of length p. So G is p-free if and only if every monomial with a non-zero coefficient in [G] is in J. As J is generated by variables, this means that [G] is in J.

(ii) *Proof of (A).* The quotient of the polynomial ring by J is a polynomial ring in the other variables, so it has no zero divisors. So [G][H] is in J only if [G] or [H] is in J.

(iii) *Let p = 2. G is odd-good if and only if, modulo J, [G] is one monomial, and its type C is odd-good.* Let f be a 2-map with exactly one fixed vertex, in the component C0. Then C0 is mapped to itself, and it has an odd number of vertices, so it is not 2-free. All other components that are mapped to themselves are 2-free. So the type of C0 has odd multiplicity, all other types that are not 2-free have even multiplicity, and C0 is odd-good. Conversely, if [G] has this form, use the odd-good map on one component of type C, exchange the others of this type in pairs, use maps without fixed vertices on the 2-free ones, and exchange the rest in pairs.

(iv) *Proof of (B).* If G * H is odd-good, then [G][H] is one monomial modulo J. In a polynomial ring over F_2 a product is one monomial only if both factors are. So [G] and [H] are, modulo J, monomials of types C1 and C2, and C1 * C2 is the type of the product, which is odd-good. By section 3, C1 and C2 are odd-good. By (iii), so are G and H. QED

## 5. What is checked by program

check_lemmas.py tests section 2 for all connected graphs with at most 5 vertices, the count in section 3 for all small weights with one mixed cycle, and section 4 (i) and (iii) for random disjoint unions of small graphs, always with p = 2 and 3. verify.py checks the Theorem for p = 2, and (A) for p = 3, for all pairs of graphs with at most 12 vertices in the product. (P1) and (P2) are quoted.
