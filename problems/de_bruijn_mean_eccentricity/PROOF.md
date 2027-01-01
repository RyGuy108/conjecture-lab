# Proof: constant words are the worst placed vertices of a de Bruijn network

The question is the conjecture of J.-C. Bermond, Z. Liu and M. Syska, "Mean eccentricities of de Bruijn networks", Networks 30 (1997) 187-203. STATEMENT.md quotes it. The article was read in the authors' copy of August 1993, to which the page numbers below refer.

## 0. Definitions and results

A is an alphabet of d >= 2 letters, D >= 1 is a whole number, and P = {0, 1, ..., D - 1}. The vertices are the n = d^D words x = x_0 x_1 ... x_(D-1) with letters in A. A word is **constant** if all its letters are equal; a...a is the constant word with the letter a.

The **undirected de Bruijn network** UB(d, D) joins x to the words x_1 ... x_(D-1) b (a left shift) and b x_0 ... x_(D-2) (a right shift), for every b in A. Loops and double edges do not change distances. In at most D left shifts one gets from any word to any other, so the network is connected and its diameter is at most D. The **mean eccentricity** e(x) is the mean of the distances from x to the n - 1 other vertices.

**Theorem 1 (the conjecture).** Let d >= 2 and D >= 2. In UB(d, D) the mean eccentricity is largest exactly for the d constant words.

(For D = 1 the network is a complete graph, every word is constant, and there is nothing to prove.)

Theorem 1 is a case of a statement about all networks of words whose arcs move letters and write free letters. A **move** is a pair (S, f) of a subset S of P and an injective map f : S -> P. It takes x to every word y with

  y_p = x_(f(p)) for all p in S;

the letters y_p with p not in S are arbitrary. The left shift is the move S = P \ {D - 1}, f(p) = p + 1, and the right shift is S = P \ {0}, f(p) = p - 1. Other examples: a permutation of the places (S = P); rewriting the letter at one place q (S = P \ {q}, f the identity). A **word network** is given by a set of moves, with an arc from x to every word that one of the moves makes from x. De Bruijn networks (directed or undirected), the shuffle-exchange network and the Hamming graph are word networks. B_k(x) is the set of the words that can be reached from x in at most k arcs.

**Theorem 2.** In every word network, |B_k(x)| >= |B_k(a...a)| for every word x, every letter a and every k >= 0. So if Y is a uniformly random word, the distance from a...a to Y is stochastically at least as large as the distance from x to Y. More generally, let the letters of Y be independent with one common law, and let a be a letter of least probability. Then P(Y in B_k(x)) >= P(Y in B_k(a...a)) for all x and k.

(The distance is infinite if Y cannot be reached.)

**Theorem 3 (the largest value in the limit).** Let a be a letter and let a random word be infinite to the right, with independent uniform letters. For r >= 1 let q_r be the probability that there is no i >= 0 such that the letter a is at all places i, i + 1, ..., r + 2i - 1. Put c_d = sum over r >= 1 of (1 - q_r^2). Then, for fixed d and D -> infinity,

  max over x of e(x) = e(a...a) = D - c_d + o(1).

The numbers q_r are the only solution of

  q_r = sum_(j=0)^(r-1) (1 - 1/d) d^(-j) q_(r+j+1) for r >= 1, q_r -> 1 as r -> infinity.  (1)

The values are c_2 = 2.199706..., c_3 = 1.096052..., c_4 = 0.723600..., c_5 = 0.537525... and c_10 = 0.232043... (verify.py encloses them with fractions; the digits are cut off, not rounded). **Credit.** That D - e(a...a) has a limit, and a recursion for it with two indices, are in the source (Proposition 3.4, p. 21, and p. 22 to 24), with the values for d = 2 to 7 (Table 4, p. 26, and Proposition 3.6, p. 27); they agree with c_2, ..., c_5 here, except that the source prints 0.72359 for d = 4, one unit of the last digit too low. What Theorem 3 adds, through Theorem 1, is that this number belongs to the largest mean eccentricity. The recursion (1) has one index and is proved in section 4 for completeness.

**The idea.** The words that are reached from x by one fixed sequence of moves are those with prescribed letters at certain places. The places depend on the sequence only, and the prescribed letters are letters of x. So a ball is a union of such sets, and for x = a...a all prescribed letters are a. Sets with prescribed letters overlap most when the prescriptions agree. This last step (Lemma 1) is a standard compression argument, one letter at a time. Its two-letter form says that among the disjunctive normal forms with given sets of variables the one without negations has the fewest satisfying assignments.

## 1. Sets with prescribed letters

For S in P and w : S -> A let C(S, w) = {y : y_p = w(p) for all p in S}.

**Lemma 1.** Let S_1, ..., S_m be subsets of P, let w_i : S_i -> A, and let a be a letter. For every place p let mu_p be a function on A with values >= 0 and mu_p(a) = min over b of mu_p(b). Give the word y the weight mu(y) = product over p of mu_p(y_p). Then the weight of the union of the sets C(S_i, w_i) is at least the weight of the union of the sets C(S_i, a), where a stands for the map with the one value a. In particular (all mu_p = 1) the first union has at least as many elements as the second.

*Proof.* Let q be a place. Replace w_i(q) by a for all i with q in S_i, and change nothing else. We show that the weight of the union does not grow. Doing this for each q in turn proves the lemma.

Fix the letters of y at all places other than q. Call i *active* if y_p = w_i(p) for all p in S_i \ {q}. This does not depend on y_q or on w_i(q). There are three cases.

- No i is active. Then y is not in the union for any choice of y_q, before and after the replacement.
- Some active i has q not in S_i. Then y is in the union for every choice of y_q, before and after.
- There are active i, and all of them have q in S_i. Then the choices of y_q that put y into the union are the letters w_i(q) with i active before the replacement, and the letter a alone after it. The first set is not empty, so its mu_q-weight is at least min mu_q = mu_q(a), the weight of the second.

Multiply by the weights of the fixed letters, which are >= 0, and add over all ways to fix them. QED

## 2. Balls of word networks

**Lemma 2.** Let s be a finite sequence of moves. There are a subset U_s of P and an injective map h_s : U_s -> P, depending on s only, such that for every word x the words that can be made from x by carrying out s are exactly the words of C(U_s, p -> x_(h_s(p))).

*Proof.* For the empty sequence take U = P and the identity. Suppose the statement holds for s, with (U, h), and let (T, g) be a further move. The words z made from x by s and then (T, g) are those for which there is a word y with

  y_p = x_(h(p)) for p in U, and z_p = y_(g(p)) for p in T.

Put U' = {p in T : g(p) in U} and h'(p) = h(g(p)) for p in U'. Then z_p = x_(h'(p)) for p in U'. Conversely, let z be any word with this property. We look for y. The letters y_p with p in U are prescribed, and for p in U' they give the right letter z_p. For p in T \ U' the place g(p) is not in U, and these places g(p) are different from each other because g is injective. So we can put y_(g(p)) = z_p for them, and choose the other letters of y at will. The letters z_p with p not in T are free. So z can be made. The map h' is injective, since g and h are. QED

*Proof of Theorem 2.* By Lemma 2, B_k(x) is the union of the sets C(U_s, p -> x_(h_s(p))) over all sequences s of at most k moves, and B_k(a...a) is the union of the sets C(U_s, a) over the same sequences. There are only finitely many different pairs (U_s, h_s). So Lemma 1 applies, with mu_p = 1 or with mu_p the common law of the letters. The distance from x to Y is larger than k exactly if Y is not in B_k(x). QED

## 3. Proof of the conjecture

*Proof of Theorem 1.* Let D >= 2. For a word x, adding up the distances gives

  (n - 1) e(x) = sum over k >= 0 of |{y : dist(x, y) > k}| = sum over k >= 0 of (n - |B_k(x)|),  (2)

and only the terms with k < D can be different from 0. By Theorem 2 no term is larger than the term for a...a. So e(x) <= e(a...a), and equality holds only if |B_1(x)| = |B_1(a...a)|.

Write L(x) for the set of the d words x_1 ... x_(D-1) b and R(x) for the set of the d words b x_0 ... x_(D-2).

*The constant word.* L(a...a) and R(a...a) both contain a...a, and they have no other common word, because in a...ab = b'a...a with D >= 2 the first letter gives b' = a and the last gives b = a. So |B_1(a...a)| = 2d - 1.

*Other words.* Let x be not constant. A common word x_1 ... x_(D-1) b = b' x_0 ... x_(D-2) has b' = x_1 (first letter) and b = x_(D-2) (last letter), so there is at most one. The word x itself is not in L(x), because x = x_1 ... x_(D-1) b means x_i = x_(i+1) for all i < D - 1, and it is not in R(x) for the same reason. So |B_1(x)| >= (2d - 1) + 1 = 2d.

So e(x) < e(a...a) if x is not constant. All constant words have the same mean eccentricity, since renaming the letters is a symmetry of the network. QED

*Remarks.* (i) No formula for the distance was used. (ii) In the same way, for every nondecreasing function F the mean of F(dist(x, y)) over all y is largest for the constant words. (iii) For Theorem 2 alone nothing better than ">=" can be expected: in the network with no moves all balls are equal.

## 4. The largest value in the limit

Lemmas 3 and 4 are known: compare Proposition 3.2 (p. 11) and Lemma 3.3 (p. 19) of the source.

**Lemma 3.** Let 0 <= k < D. The distance from a...a to y in UB(d, D) is at most k if and only if there are alpha, gamma >= 0 with

  alpha + gamma + min(alpha, gamma) <= k

such that y has the letter a at all places alpha, alpha + 1, ..., D - 1 - gamma.

*Proof.* Follow a walk of shifts by its displacement: it starts at 0, a left shift adds 1, a right shift subtracts 1. At displacement t the letter at place p is x_(p+t) if it has not been overwritten. Let M >= 0 be the largest and -m <= 0 the least displacement, and let t be the last one. The letters x_i with i < M or i > D - 1 - m have been pushed out. So the word at the end keeps x_(p+t) at the places p with M <= p + t <= D - 1 - m, that is at alpha <= p <= D - 1 - gamma, where alpha = M - t and gamma = t + m, and by Lemma 2 its other letters are arbitrary. (If alpha + gamma >= D, nothing is kept.) Here M + m = alpha + gamma.

The walk visits M and -m and ends at t. If it visits -m first, its length is at least m + (M + m) + (M - t) >= 2 alpha + gamma. Otherwise it is at least M + (M + m) + (t + m) >= alpha + 2 gamma. Both numbers are at least alpha + gamma + min(alpha, gamma). If alpha <= gamma, this length is reached with m = 0: go up to alpha + gamma and then down by alpha. If alpha > gamma, it is reached with M = 0: go down to -(alpha + gamma) and then up by gamma.

Now let the distance from a...a to y be at most k. Then a walk of at most k < D steps leads to y, it has alpha + gamma <= k < D, and y has the letter a at the places that are kept. Conversely, if y has these letters, the shortest walk for alpha and gamma, with the right letters written in, leads from a...a to y. QED

**Lemma 4.** Let 1 <= r <= D. The distance from a...a to y is at most D - r if and only if there is an i >= 0 with r + 2i <= D such that y has the letter a at all places i, i + 1, ..., r + 2i - 1, or the same holds for y read from right to left.

*Proof.* Suppose alpha and gamma are as in Lemma 3 with k = D - r, and let alpha <= gamma. Then 2 alpha + gamma <= D - r, so the last kept place D - 1 - gamma is at least r + 2 alpha - 1, and i = alpha has the property. If alpha > gamma, read from the right. Conversely, if i has the property, take alpha = i and gamma = D - r - 2i >= 0. The kept places are i, ..., r + 2i - 1, and alpha + gamma + min(alpha, gamma) <= 2 alpha + gamma = D - r. The case of reading from the right is the mirror image. QED

**Lemma 5.** Let Y be a uniformly random word of length D, let p_(D,r) be the probability that the distance from a...a to Y is more than D - r, and let I >= 0 be a whole number with 2r + 4I <= D. Then

  |p_(D,r) - q_r^2| <= 2 h with h = d^(-(r+I)) / (d - 1),

and for all r with 1 <= r <= D we have 1 - p_(D,r) <= 2 d^(1-r) / (d - 1). Also 1 - q_r <= d^(1-r) / (d - 1).

*Proof.* Let E_i be the event that a is at all places i, ..., r + 2i - 1. These are r + i places, so P(E_i) = d^(-(r+i)). The sum over all i >= 0 is d^(1-r)/(d-1), and the sum over i > I is h. With Lemma 4 this gives the last two bounds.

Let q be the probability that none of E_0, ..., E_I happens. They concern only the places below r + 2I. So q_r <= q <= q_r + h. In a word of length D >= 2r + 4I the events E_0, ..., E_I and their mirror images concern disjoint sets of places. So the probability that none of these 2I + 2 events happens is q^2. By Lemma 4, p_(D,r) is at most q^2 and at least q^2 - 2h. Together: p_(D,r) <= q^2 <= q_r^2 + h(q + q_r) <= q_r^2 + 2h, and p_(D,r) >= q^2 - 2h >= q_r^2 - 2h. QED

*Proof of Theorem 3.* The first equation is Theorem 1. All distances are at most D. So the mean distance from a...a to all n words (itself included) is

  sum_(k=0)^(D-1) P(dist > k) = D - sum_(r=1)^(D) (1 - p_(D,r)).

For fixed r, Lemma 5 with I = floor((D - 2r)/4) gives p_(D,r) -> q_r^2. The terms are at most 2 d^(1-r)/(d-1), which has a finite sum over r. So the sum tends to c_d. Dividing by n - 1 in place of n multiplies the mean distance, which is at most D, by 1 + 1/(d^D - 1), and this changes it by o(1).

*The recursion.* Let the infinite word begin with exactly j letters a, which has the probability (1 - 1/d) d^(-j). If j >= r, then i = 0 has the property in the definition of q_r. Let j < r. The place j does not hold a. For i <= j it is one of the places i, ..., r + 2i - 1, because j < r. So only i = j + 1 + i' with i' >= 0 is possible. Counted from the place j + 1, where a fresh random word begins, the places i, ..., r + 2i - 1 are the places i', ..., (r + j + 1) + 2i' - 1. So some such i exists if and only if the fresh word has the property for r + j + 1. This is (1). By Lemma 5, q_r -> 1.

*Only one solution.* Let z_r be the difference of two solutions of (1) that tend to 1. Then z_r -> 0, and by (1) |z_r| is at most the supremum of |z_t| over t > r, because the coefficients are positive with sum 1 - d^(-r) < 1. Repeating this t times, |z_r| is at most the supremum of |z_u| over u >= r + t, for every t. So z_r = 0. QED

## 5. What the programs check

- verify.py: for 19 networks (d = 2 with D <= 10, d = 3 with D <= 6, d = 4 with D <= 4, d = 5 with D <= 3) the statement of Theorem 1 and the inequality of Theorem 2, by breadth-first search from every vertex; and the enclosures of c_d from (1) and the bounds on q_r.
- check_lemmas.py: Lemma 1 on random weighted families; Lemma 2 and Theorem 2 on random word networks; the counts of section 3 and equation (2); Lemmas 3 and 4 for all words of small networks; Lemma 5 and (1) against probabilities found by listing all words.
- By hand only: the passage to the limit in Theorem 3, and that (1) has only one solution.
