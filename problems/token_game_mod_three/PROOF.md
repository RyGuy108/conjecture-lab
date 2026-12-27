# Proof: a token game in which 3 | T decides all but finitely many positions

The question is Remark 3.1 of J. McBee, hexagon:2612.01254v1 (12 December 2026), which repairs Conjecture 3.1 of A. Danai, P. Ellis and T. Thanatipanonda, arXiv:2605.23213.

**Game.** A position is a finite collection of piles of tokens. A move takes one token from one non-empty pile, or one token from each of two different non-empty piles. Two players move in turn, and who takes the last token wins. This is Moore's Nim with at most
two piles in its slow version, and Version C of the source. A position is P if the player to move loses, and N otherwise. So a position is P exactly when all its options are N.

T is the number of tokens and o the number of odd piles. Empty piles are ignored.

**Theorem 1.**

- (i) If o = 0, the position is P.
- (ii) If o = 1 or o = 2, the position is N.
- (iii) For each n, all but finitely many of the positions with o >= 3 and all piles at most n are P exactly when 3 divides T.

**Theorem 2.** There is a polynomial f such that for every n >= 1 a position with a_i piles of size i for i = 1, ..., n and no other piles, where all a_i >= f(n), is P exactly when 3 divides T. One such f is f(n) = 16 n^10 + 3.

Theorem 2 answers the question of the remark: a threshold function exists. McBee shows that Conjecture 3.1, where the threshold is 2, is false.

## 1. Few odd piles

*Proof of (i) and (ii).* Let all piles be even. After any move the moved piles are odd, so non-empty, and the opponent can repeat the move, after which all piles are even again. The game ends, so the player who starts from all even piles loses. With one or two odd piles, one move leads to all even piles. QED

## 2. The step from layer to layer

Fix n >= 2 and look at positions with all piles at most n. *Layer* j is the set of those with exactly j piles of size n. A move leads from layer j to one of the layers j, j - 1, j - 2, because no pile grows. Call a position with o >= 3 *regular* if it is P exactly when 3 | T, and an *exception* otherwise.

**Lemma 1.** Let j >= 1 and t >= 4n, and let all positions with o >= 3 and T > t in the layers 0, ..., j - 1 be regular. Put c = 3 if n is even and c = 6 if n is odd. Then all positions with o >= 3 and T > t + c in layer j are regular.

*Proof.* All positions below are in layer j and have o >= 3, unless something else is said.

(a) *If T = 2 mod 3 and T > t + 2, the position is N.* Take a token from a pile of size n and one from another pile, chosen as follows. If n is even, choose an odd pile. One pile becomes odd and one even (or empty, if it had one token), so o does not change. If n is odd, choose a non-empty even pile if there is one; again o does not change. If there is none, all piles are odd, and as T > 4n there
are at least five, so o >= 5; choose any other pile, and o falls by 2 to at least 3. The new position is in a lower layer, has o >= 3 and T - 2 > t tokens, and 3 | T - 2. So it is regular and P.

(b) *If T = 1 mod 3, T > t + 1, and n is even or o >= 4, the position is N.* Take one token from a pile of size n. Then o grows by 1 if n is even and falls by 1 if n is odd, so it is still at least 3. The new position is in a lower layer with T - 1 > t and 3 | T - 1, so it is P.

(c) *If n is odd, 3 | T, o = 4 and T > t + 3, the position is P.* An option after taking one token has T' = T - 1 = 2 mod 3 and o in {3, 5}. If it is in a lower layer, it is regular and so N; if it is in layer j, it is N by (a). An option after taking two tokens has T' = T - 2 = 1 mod 3 and o in {2, 4, 6}. If o = 2, it is N by (ii). Otherwise it is N because it is regular, or by (b).

(d) *If n is odd, T = 1 mod 3, o = 3 and T > t + 4, the position is N.* The three odd piles have at most 3n < T tokens, so there is a non-empty even pile, and its size is not n. Take one token from it. The new position is in layer j, has o = 4, T - 1 > t + 3 and 3 | T - 1, and is P by (c).

(e) *If 3 | T and T > t + c, the position is P.* Every option has o >= 1. If o is 1 or 2, it is N by (ii). If the option has o >= 3 and is in a lower layer, it is regular, and T - 1 and T - 2 are not divisible by 3, so it is N. Let it be in layer j. If T' = T - 1 = 2 mod 3, it is N by (a). If T' = T - 2 = 1 mod 3, it is N by (b), or, for n odd and o = 3, by (d), since then
T - 2 > t + 4.

By (a), (b), (d) and (e) all positions with o >= 3 and T > t + c in layer j are regular. QED

**Lemma 2.** Let j >= 5, or let n be even and j >= 1. If all positions with o >= 3 in the layers j - 1 and j - 2 (if j >= 2) are regular, then so are all in layer j.

*Proof.* The proof of Lemma 1 works without any condition on T. Moves lead only to the layers j, j - 1 and j - 2. The size of T was used apart from the layers in two places. In (a) for n odd, if there is no even pile, all piles are odd and there are at least j >= 5 of them, so o >= 5. In (d), n odd and j >= 5 give o >= 5, so (c) and (d) are not needed. For n even neither place occurs. QED

## 3. Finitely many exceptions

Let A_n be the largest total T of an exception with all piles at most n, and 0 if there is none. We show by induction that the exceptions are finitely many, so that A_n is a number.

*n = 1.* The number of piles goes down by 1 or 2 in each move, so a position is P exactly when 3 | T. There is no exception, and A_1 = 0.

*n = 2.* Layer 0 is the case n = 1. By Lemma 2, n being even, all layers are regular, and A_2 = 0.

*n >= 3.* Let B = max(A_(n-1), 4n). Layer 0 consists of the positions with all piles at most n - 1, so it is regular for T > B. By Lemma 1 and induction on j,

    (1)   all positions with o >= 3 and T > B + cj in layer j are regular.

*n >= 4 even, or n >= 7 odd.* Then c < n. An exception in layer j has nj <= T <= B + cj, so j <= B/(n - c), and

    (2)   A_n <= B + cB/(n - c) = max(A_(n-1), 4n) * n/(n - c).

*n = 3 and n = 5.* Here c = 6 > n, and (1) alone is not enough. Suppose that two layers J and J + 1 with J >= 3 have no exception with T <= B + 6(J + 1). By (1) they have none at all, and by Lemma 2 no layer after them has one. The exceptions are then in the layers j < J and have T <= B + 6j, so a computation up to T = B + 6(J + 1) shows all of them. verify.py computes all outcomes from the rules and finds:

| n | B | all T up to | exceptions | A_n | layers J, J + 1 without exception |
| --- | --- | --- | --- | --- | --- |
| 3 | 12 | 54 = 12 + 6 * 7 | 15 | 18 | 6, 7 |
| 4 | 18 | 72 = 18 * 4 | 49 | 24 | not needed, by (2) |
| 5 | 24 | 96 = 24 + 6 * 12 | 557 | 54 | 11, 12 |

This proves (iii) for all n. QED

## 4. The threshold

**Lemma 3.** A_n <= 8 n^12 for all n >= 1.

*Proof.* A_1 = A_2 = 0, A_3 = 18, A_4 = 24, A_5 = 54, and (2) gives A_6 <= 108, A_7 <= 756, A_8 <= 1209, A_9 <= 3627, A_10 <= 5181 and A_11 <= 11398, so the bound holds for n <= 11. For n >= 12 use (2) with c <= 6. If the maximum is 4n, then A_n <= 4n * n/(n - 6) <= 8n. Otherwise A_n <= 8(n - 1)^12 n/(n - 6), and this is at most 8 n^12, because (n/(n - 1))^12 >= 1 + 12/(n - 1) >= 1 + 6/(n - 6) = n/(n - 6) for n >= 11. QED

*Proof of Theorem 2.* Let f(n) = 16 n^10 + 3. If all a_i >= f(n), then T >= f(n) n(n + 1)/2 > 8 n^12 >= A_n, and o >= a_1 >= 3. So the position is not an exception. QED

The exponent is not the best that this method gives, and the truth is probably much smaller.

## 5. What is not shown

- Whether a linear f is enough. The largest exceptions have T = 18, 24 and 54 for n = 3, 4, 5.
- Anything about moves that take one token from each of up to k piles, k >= 3.

## 6. What the program checks

verify.py computes the outcomes from the rules for the ranges in the table and compares the complete lists of exceptions. check_lemmas.py tests (i), (ii), the statements (a) to (e) of Lemma 1, and Lemma 2 on computed outcomes for n <= 5, (2) for n = 4, and the inequalities of Lemma 3.
