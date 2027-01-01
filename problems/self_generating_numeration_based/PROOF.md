# Proof: the Garth-Palmer-Ta numeration system is based and greedy, and when S_{F_d} is based

The conjecture is in Section 5, p. 14, of D. Garth, J. Palmer, H. Ta, "Self generating sets and numeration systems", INTEGERS 9 Supplement (2009), Article 4 (GPT below). Notation and definitions are those of STATEMENT.md. In short: S_F is the smallest set of non-negative integers that contains 0 and is closed under the maps in F; elements are identified with their binary words (most significant letter first; 0 is the empty word here, while GPT take the word 0, and nothing depends on this); the radix order is shorter first, then lexicographic; N(w) is the index of w in S_F in this order, from 0; pi_b(w) = sum_i b_i w_i, where w_i is the letter of weight 2^i (the last letter is w_0). S_F is *based* if pi_b = N on S_F for some strictly increasing b with b_0 = 1, and a based system is *greedy* if each w in S_F - {0} is the largest, in radix order, of all binary words v that start with 1 and have pi_b(v) = pi_b(w). (GPT do not say "start with 1", but 0v has the value of v and is longer, so words without leading zeros are meant.)

## Setting

Let d = t_1 ... t_m be a binary word with m >= 2 and t_1 = t_m = 1 that satisfies the *Parry condition*

    t_{s+1} ... t_m 0^s  <  t_1 ... t_m   (lexicographically)   for 1 <= s <= m - 1.

(These d are the expansions d_beta(1) of the simple Parry numbers beta in (1, 2); nothing below uses beta.) Comparisons of words are lexicographic between words of the same length. Put

- d* = (t_1 ... t_{m-1} 0)(t_1 ... t_{m-1} 0)..., an infinite word, and d*_{1..n} its first n letters;
- L_d = the set of finite binary words w such that every suffix u of w satisfies u <= d*_{1..|u|};
- U_0 = 1; U_n = sum_{j=1}^{n} t_j U_{n-j} + 1 for 1 <= n <= m - 1; U_n = sum_{j=1}^{m} t_j U_{n-j} for n >= m;
- F_d = { x -> 2^j x + c_j : 1 <= j <= m, t_j = 1 }, with c_j = sum_{i=1}^{j-1} t_i 2^{i-1} (j = 1 gives 2x);
- Phi(d) = { t_1 ... t_k 1 : 1 <= k <= m - 2, t_{k+1} = 0 } together with d itself.

U is strictly increasing: U_n >= U_{n-1} + 1 for n <= m - 1, and U_n >= U_{n-1} + U_{n-m} for n >= m, since t_1 = t_m = 1.

For d = 11011: F_d = {2x, 4x + 1, 16x + 3, 32x + 11}, U = 1, 2, 4, 7, 13, 23, 42, ... with U_n = U_{n-1} + U_{n-2} + U_{n-4} + U_{n-5} for n >= 5, and Phi(d) = {111, 11011}. These are the maps and the base of the conjecture.

A word is a *factor* of w if it occurs in w as a block of consecutive letters. A *forbidden word* is a word not in L_d; it is *minimal* if all its proper factors are in L_d.

## Lemmas

**Lemma 1.** A word is not in L_d if and only if it has a factor in Phi(d). The minimal forbidden words are the minimal elements of Phi(d) for the factor order. L_d is closed under taking factors and under adding a 0 at either end.

*Proof.* A word u is larger than d*_{1..|u|} exactly when, at the first place k + 1 where they differ, u has 1 and d* has 0, that is, when u starts with d*_{1..k} 1 for some k with d*_{k+1} = 0. For k <= m - 2 this word is t_1 ... t_k 1 with t_{k+1} = 0. For k = m - 1 it is t_1 ... t_{m-1} 1 = d (d*_m = 0). For k >= m, d*_{k+1} = d*_{k+1-m} and d*_{m+1..k} = d*_{1..k-m}, so the word ends with d*_{1..k-m} 1 where d*_{k-m+1} = 0; here k - m >= 1 because d*_1 = 1. By induction on k, every such word has a factor in Phi(d). So a word with a suffix that breaks the condition has a factor in Phi(d). Conversely, if phi in Phi(d) occurs in w, the suffix of w that starts there begins with d*_{1..k} 1 with d*_{k+1} = 0, so it breaks the condition.

So L_d is the set of words without a factor in Phi(d). A minimal forbidden word contains some phi in Phi(d), which is forbidden, so it is phi; and phi has no other element of Phi(d) as a factor, else that factor would be a forbidden proper factor. A minimal element of Phi(d) is forbidden and its proper factors contain no element of Phi(d), so they are in L_d.

Factors: a factor of w is a prefix of a suffix of w, and a prefix of a word that is <= d*_{1..n} is <= the prefix of d* of its own length. Adding 0 at the end: each suffix u0 is <= d*_{1..|u|+1}, since u <= d*_{1..|u|} and 0 is the smallest letter. Adding 0 at the front: 0w < d*_{1..|w|+1} because d*_1 = 1. QED

**Lemma 2 (first-block decomposition).** Let C = { t_1 ... t_{j-1} 0 : 1 <= j <= m, t_j = 1 } (the *blocks*), Pref = { t_1 ... t_i : 0 <= i <= m - 1 }, and P = { t_1 ... t_r : 1 <= r <= m - 1, t_r = 1 }. Then every word of L_d can be written in exactly one way as c_1 ... c_q p with c_i in C and p in Pref, every such product is in L_d, and the words of L_d that end with 1 are exactly the products c_1 ... c_q p with p in P.

*Proof.* (i) Let w be in L_d and not in Pref. Compare w with d*. If w and d* differ among the first min(|w|, m - 1) letters, let j be the first place: since w <= d*_{1..|w|}, w_j = 0 and t_j = d*_j = 1, so w = (t_1 ... t_{j-1} 0) w' with the block for j. If they do not differ there, then |w| >= m (else w would be in Pref), and w_m <= d*_m = 0, so w starts with t_1 ... t_{m-1} 0, the block for j = m (t_m = 1). In both cases w' is a suffix of w, so w' is in L_d by Lemma 1, and induction on the length gives a product. The first block is forced: it is fixed by the first place where w differs from d* (or by w agreeing with d* for m - 1 letters), and a word in Pref starts with no block, because a block t_1 ... t_{j-1} 0 has t_j = 1 at its last place, and the block for j = m is longer than the words of Pref. So the product is unique.

(ii) Pref is in L_d: a suffix t_s ... t_i of t_1 ... t_i is a prefix of t_s ... t_m 0^{s-1}, which by the Parry condition is < t_1 ... t_m, so t_s ... t_i <= t_1 ... t_{i-s+1} = d*_{1..i-s+1} (here i - s + 1 <= m - 1). Now let w' be in L_d and c = t_1 ... t_{j-1} 0 be a block; we show c w' in L_d. Suffixes of w' are fine. The suffix 0 w' is fine (Lemma 1). The suffix c w' itself: its first j - 1 letters equal d*, and its j-th letter 0 is below d*_j = 1 if j < m; if j = m it equals d*_m = 0, and then w' <= d*_{m+1..} = d*_{1..} because w' is in L_d. A suffix t_s ... t_{j-1} 0 w' with 2 <= s <= j - 1: by the Parry condition t_s ... t_{j-1} <= t_1 ... t_{j-s}. If the inequality is strict, the suffix is below d*. If it is an equality, then t_{j-s+1} = 1, because otherwise t_s ... t_j = t_1 ... t_{j-s} 1 > t_1 ... t_{j-s+1}, which makes t_s ... t_m 0^{s-1} > t_1 ... t_m against the Parry condition; so the suffix has 0 where d* has d*_{j-s+1} = t_{j-s+1} = 1 (note j - s + 1 <= m - 1), and is below d*. By induction every product is in L_d.

(iii) Blocks end with 0, so a product ends with 1 exactly when p is non-empty and ends with 1, that is, p in P. QED

**Lemma 3 (counting).** For every i >= 0 the number of words of length i in L_d is U_i.

*Proof.* Let a_i be that number. By Lemma 2 a word of length i in L_d is either the word of Pref of length i (one word if i <= m - 1, none otherwise) or, in exactly one way, a block of length j (t_j = 1, j <= min(i, m)) followed by a word of length i - j in L_d. So a_0 = 1 and a_i = sum_{j <= min(i, m), t_j = 1} a_{i-j} + [i <= m - 1], which is the recurrence of U. QED

**Lemma 4 (the greedy language).** Write pi_U(v) = sum_i U_i v_i (the last letter has weight U_0).

(a) For every i, pi_U restricted to the words of length i in L_d is strictly increasing in lexicographic order, its largest value is U_i - 1, and it is a bijection onto {0, ..., U_i - 1}.

(b) Let G be the set of words of L_d that start with 1, together with the empty word. Then pi_U: G -> N is a bijection that preserves the radix order.

(c) Call a binary word *U-greedy* if each of its suffixes u satisfies pi_U(u) < U_{|u|}. A U-greedy word w without leading zeros is the largest word in radix order among all binary words v without leading zeros with pi_U(v) = pi_U(w). The U-greedy words without leading zeros are exactly the words of G.

*Proof.* (a) By induction on i. Let v < w be words of length i in L_d that first differ at the letter of weight U_k: v has 0 and w has 1 there. The last k letters of v form a suffix in L_d, so by induction their value is at most U_k - 1, while w gets U_k from that letter alone; the letters before agree. So pi_U(v) < pi_U(w). Every word of length i in L_d is <= d*_{1..i} (it is a suffix of itself), and d*_{1..i} is in L_d, because it is a product of blocks t_1 ... t_{m-1} 0 followed by a word of Pref (Lemma 2). Its value is U_i - 1: for i <= m - 1 it is sum_{j=1}^{i} t_j U_{i-j} = U_i - 1 by definition; for i >= m, d*_{1..i} = t_1 ... t_{m-1} 0 d*_{1..i-m}, so its value is sum_{j=1}^{m-1} t_j U_{i-j} + (U_{i-m} - 1) = sum_{j=1}^{m} t_j U_{i-j} - 1 = U_i - 1 (t_m = 1). So pi_U maps the U_i words (Lemma 3) injectively into {0, ..., U_i - 1}, hence onto.

(b) By Lemma 1, the words of length i in L_d that start with 0 are 0 followed by the words of length i - 1 in L_d, and by (a) they take the values 0, ..., U_{i-1} - 1. So the words of length i in L_d that start with 1 take exactly the values U_{i-1}, ..., U_i - 1, in lexicographic order. Taking i = 1, 2, ... in turn gives the claim, with the empty word for 0.

(c) Let w be U-greedy and v != w a word (both without leading zeros) with pi_U(v) = pi_U(w); suppose v is larger in radix order. If |v| > |w|, then pi_U(v) >= U_{|v|-1} >= U_{|w|} > pi_U(w), as w is its own suffix. If |v| = |w|, at the first place where they differ, of weight U_k, v has 1 and w has 0; the last k letters of w have value < U_k, so pi_U(w) < pi_U(v). Both cases contradict pi_U(v) = pi_U(w). So two different U-greedy words without leading zeros have different values. The words of G are U-greedy by (a), since their suffixes are in L_d, and by (b) they take every value in N. So a U-greedy word w without leading zeros equals the word of G with the value pi_U(w). QED

Lemma 4 is a form of a theorem of A. Bertrand-Mathis (Acta Math. Hungar. 54 (1989) 237-241, cited, not read), proved here in full because E. Charlier, C. Cisternino and M. Stipulanti (arXiv:2202.04938) show that her characterization of Bertrand numeration systems needs a correction; nothing below depends on her paper.

**Lemma 5 (the words of S_{F_d}).** The binary words of the non-zero elements of S_{F_d} are exactly the reverses of the words of L_d that end with 1. That is, S_{F_d} - {0} = rev(L_d) intersected with the words that start with 1.

*Proof.* For t_j = 1 let beta_j be the word of j letters that writes c_j in binary with leading zeros: since c_j = sum_{i<j} t_i 2^{i-1} < 2^{j-1}, beta_j = 0 t_{j-1} t_{j-2} ... t_1. If x != 0 has the word w, then 2^j x + c_j has the word w beta_j. The image of 0 is c_j, whose word is beta_j without its leading zeros; c_j = 0 only for j = 1, where it gives 0 again, and c_j >= t_1 = 1 for j >= 2. So the non-zero elements of S_{F_d} are exactly the words i beta_{j_1} ... beta_{j_q} (q >= 0) with i in I = { beta_j without leading zeros : j >= 2, t_j = 1 }. Now rev(beta_j) = t_1 ... t_{j-1} 0 is the block for j, and rev(i) for i in I is t_1 ... t_r, where r < j is the last place before j with t_r = 1. As j runs over the places >= 2 with t_j = 1, r runs over all places 1 <= r <= m - 1 with t_r = 1 (for such r take for j the next place with t_j = 1, which exists since t_m = 1). So rev(I) = P, and the reverses of the non-zero elements are the products c_1 ... c_q p with c_i in C and p in P, which by Lemma 2 are the words of L_d that end with 1. QED

## The theorem

**Theorem.** For a word d as in the setting, the following are equivalent:

- (a) S_{F_d} is based;
- (b) L_d is closed under reversal;
- (c) every minimal element of Phi(d) for the factor order is a palindrome.

When they hold, the base is U and S_{F_d} is greedy; in fact the words of S_{F_d} are exactly the U-greedy words without leading zeros.

*Proof.* (b) <=> (c). By Lemma 1, L_d is the set of words with no factor in the set M of minimal forbidden words, and M is the set of minimal elements of Phi(d). Reversal maps factors to factors, so rev(L_d) is the set of words with no factor in rev(M), and the minimal forbidden words of rev(L_d) are rev(M). If rev(M) = M, then rev(L_d) = L_d. If L_d = rev(L_d), their sets of minimal forbidden words agree: M = rev(M). The elements of Phi(d) have pairwise different lengths (t_1 ... t_k 1 has k + 1 <= m - 1 letters and d has m), so M has at most one word of each length, and rev(phi) in M forces rev(phi) = phi.

(b) => (a). By Lemma 5 and (b), S_{F_d} - {0} = rev(L_d) intersected with the words that start with 1 = L_d intersected with them = G - {empty word}. By Lemma 4 (b), N = pi_U on S_{F_d}: it is based with base U. By Lemma 4 (c) every element is U-greedy, so S_{F_d} is greedy.

(a) => (b). Let S = S_{F_d} be based with base b. The word 1 is in S (by Lemma 5, as 1 is in L_d) and S is closed under x -> 2x, so 1 0^i is in S for every i. Hence b_i = pi_b(1 0^i) = N(1 0^i), the number of elements of S with at most i letters, the empty word for 0 included. By Lemma 5 and Lemma 1 (adding and removing zeros at the end of words of L_d), these elements correspond, by adding leading zeros, to the words of length i in rev(L_d), so b_i is the number of words of length i in L_d, which is U_i (Lemma 3). Now let w be in S and u a suffix of w with k letters. rev(L_d) is closed under factors, so u without its leading zeros is in S (or is empty, which is 0, in S). It has at most k letters, so it comes before 1 0^k in the radix order, and pi_U(u) = pi_b(u) = N(u) < N(1 0^k) = U_k. So every element of S is U-greedy, and by Lemma 4 (c) every element of S is in G. For each length l >= 1, S and G have the same number of words of length l, U_l - U_{l-1} (for S by the count just made, for G by Lemma 4 (b)). So S = G, that is, rev(L_d) and L_d contain the same words that start with 1. Words that start and end with 1 are then in rev(L_d) exactly when they are in L_d. Every word is 0^a v 0^c with v empty or starting and ending with 1, and both L_d and rev(L_d) are closed under adding and removing zeros at either end (Lemma 1). So L_d = rev(L_d). QED

**Corollary 1 (the conjecture of GPT, Section 5).** For F = {2x, 4x + 1, 16x + 3, 32x + 11}, S_F is based with base b_0 = 1, b_1 = 2, b_2 = 4, b_3 = 7, b_4 = 13 and b_n = b_{n-1} + b_{n-2} + b_{n-4} + b_{n-5} for n >= 5, and it is greedy: the binary expansions of its elements are exactly the greedy representations of N with respect to b. Moreover S_F - {0} is the set of binary words that start with 1 and contain neither 111 nor 11011.

*Proof.* d = 11011 satisfies the Parry condition: 10110, 01100, 11000 and 10000 are all below 11011. F = F_d and b = U (Setting). Phi(d) = {111, 11011}; neither is a factor of the other, and both are palindromes. The theorem applies. In Section 1 of GPT the greedy representation of n >= 1 is the word that the division algorithm gives: n = q_k b_k + r_k with b_k <= n < b_{k+1} and 0 <= r_k < b_k, then r_k is divided by b_{k-1}, and so on. This is the same word: if every suffix u of w_k ... w_0 has pi_b(u) < b_{|u|}, then for each i the suffix w_i ... w_0 has the value w_i b_i + pi_b(w_{i-1} ... w_0) with pi_b(w_{i-1} ... w_0) < b_i, so w_i and pi_b(w_{i-1} ... w_0) are its quotient and remainder on division by b_i. The last sentence is Lemma 1 with Lemma 5, as L_d is closed under reversal. QED

**Corollary 2 (GPT Theorem 2 is greedy too).** For k >= 2 and n >= 1, the maps f_0(x) = 2x and f_i(x) = 2^{k-1} f_{i-1}(x) + 1 (1 <= i <= n) of GPT Theorem 2 are F_d for d = (1 0^{k-2})^n 1, and this S_F is based (GPT Theorem 2) and also greedy, with base U.

*Proof.* d has ones at the places 1, k, 2k - 1, ..., n(k - 1) + 1. For the place j = i(k - 1) + 1, c_j = sum_{q=0}^{i-1} 2^{q(k-1)}, and f_i(x) = 2^{i(k-1)+1} x + sum_{q=0}^{i-1} 2^{q(k-1)} by induction on i, so F = F_d. The Parry condition holds: a proper suffix t_{s+1} ... t_m that starts with 0 gives a smaller word at once; one that starts with 1 is (1 0^{k-2})^{n'} 1 with n' < n, and followed by 0^s it agrees with d up to its last 1 and then has at least k - 1 zeros, where d has k - 2 zeros and then a 1 (for k = 2: a 1 at once), so it is smaller. For k = 2, d = 1^{n+1} and Phi(d) = {d}. For k >= 3, Phi(d) consists of the words 1 0^{s-1} 1 for 1 <= s <= k - 2 and longer words that contain one of them, and of d; d contains none of them, as its runs of zeros have exactly k - 2 letters. So the minimal elements are 1 0^{s-1} 1 (1 <= s <= k - 2) and d, all palindromes. QED

**Example.** d = 1101 satisfies the Parry condition and gives F = {2x, 4x + 1, 16x + 3}; Phi(d) = {111, 1101}, and 1101 is minimal and not a palindrome, so this S_F is not based.

## What is checked by program

check_lemmas.py takes every d with m <= 8 that satisfies the Parry condition (69 words) and all words of at most 11 letters, and computes L_d from the suffix condition, U from its recurrence, S_{F_d} from the maps, and greedy representations by listing all binary words:

- Lemma 1 (both directions, the minimal forbidden words, the closure properties); Lemma 2 (each word of L_d has exactly one factorization, and words outside have none; the last factor of a word ending in 1 is in P); Lemma 3; Lemma 4 (a) to (c), including that the U-greedy words are exactly G and that radix-largest representations are the words of G; Lemma 5; the theorem, with "based" tested on all elements below 2^11 with the only possible base b_i = N(1 0^i), and the base and greediness when it holds; Corollary 1; Corollary 2 for 2 <= k <= 5, 1 <= n <= 3; the example.
- verify.py checks Corollary 1 on all 173244 elements of S_F below 2^20, greediness for all n < b_16 by listing all words of at most 16 letters, and that S_F - {0} below 2^20 is the set of words avoiding 111 and 11011.
- Not checked by program: the statements for longer d and longer words; they rest on the proofs above.
