# Result: A self-generating numeration system of Garth, Palmer and Ta is based and greedy

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Corollary 1): for F = {2x, 4x + 1, 16x + 3, 32x + 11}, S_F is based with base 1, 2, 4, 7, 13, b_n = b_{n-1} + b_{n-2} + b_{n-4} + b_{n-5}, and greedy, as conjectured in Garth, Palmer, Ta, INTEGERS 9 Supplement (2009), Article 4, Section 5, p. 14. Its non-zero elements are the binary words that start with 1 and avoid 111 and 11011.
- **Same standing** (Theorem): for a binary simple Parry word d, S_{F_d} is based if and only if every minimal forbidden word of the beta-shift of d is a palindrome, if and only if the beta-shift language is closed under reversal; then it is greedy, with the base U of PROOF.md. (Corollary 2): the based systems of Theorem 2 of the source are greedy too.
- **By program, in CI:** the conjecture on all 173244 elements of S_F below 2^20 (N(w) = pi_b(w)); greediness for every n < b_16 = 2697 against all binary words of at most 16 letters; S_F - {0} below 2^20 equals the set of words starting with 1 that avoid 111 and 11011.

Every claim is at novelty level `none` (STATEMENT.md). Not claimed: the characterization of all based self-generating systems that the source asks for; the theorem covers only the family F_d.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27, in a scratch copy of the repository at commit 31eae37 (main) with this folder and its status.toml entry added.

| What | Command | Time |
| --- | --- | --- |
| The record: based below 2^20, greedy below b_16, avoided words | `uv run python problems/self_generating_numeration_based/verify.py` | 2.4 s |
| Lemmas 1 to 5, the theorem and the corollaries, on all 69 Parry words of length <= 8 and all words of <= 11 letters | `uv run python problems/self_generating_numeration_based/check_lemmas.py` | 8 s |
| Seven wrong variants, all noticed | `... check_lemmas.py --self-test` | 0.3 s |
| Tests (record, 2 good and 15 bad controls, search writes the record, lemma checks) | `uv run pytest problems/self_generating_numeration_based -q` | 21 passed, 10 s |
| Records, claims, controls | `uv run conjecture-lab check --part 91/117` | see below |

`conjecture-lab check --part 91/117` runs the record checks for every problem and the verify script of this one only. In the scratch copy its only remaining errors were the `reviewed_commit` lines of 28 other problems, which come from the scratch copy's shallow git history, not from this folder (with `status --write`, `paper-data` and a COLLAB.md row done first). The full `conjecture-lab check` was not run to the end (more than 30 minutes here).

Among the 69 Parry words of check_lemmas.py, the theorem's three conditions agree for every one; 110011 is a palindrome whose system is not based (its minimal forbidden word 1101 is not a palindrome), and 1101 gives F = {2x, 4x + 1, 16x + 3}, which is not based.

The proof was written by the search task (its notes: work/integers-1-9/proofs.md) and re-derived from the start for this folder by account A, on one model. Changes made on the way: Lemma 4 now includes the step that a word whose suffixes all have value below U_{|u|} is the radix-largest representation (part (c)), which the theorem's greediness and the direction (a) => (b) need; Lemma 2 now argues the uniqueness of the factorization; Corollary 2 now checks the Parry condition. The exact wording of the conjecture was read on the PDF (STATEMENT.md).

## Review

**PROOF.md changed after the review below (2026-12-28, account A), and the change was reviewed by account D on 2026-12-31 (next paragraph):** the definition of greedy and Lemma 4 (c) say that the words have no leading zeros, Corollary 1 has the reason why its words are those of the division algorithm of the source, and the interval for beta is open at 2. No theorem changed.

**Review of this change by account D, 2026-12-31.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model, with one helper on the same model that worked from the files on its own; the reviewer read every changed sentence as well, wrote a check of Corollary 1, ran the helper's program again and looked up its quotations in the source. The review is for correctness only and does not judge novelty. Commit read: `1fe30d664d5f62760ab57d9c0b2d7a98fa334da7`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Derived again by hand: Lemma 4 (c) as it now reads (the old form, over all binary words v, was false, because 0w has the value of w and is longer; the proof already had "both without leading zeros"); Corollary 1, the new sentences: for a word w = w_k ... w_0 with w_k = 1 whose suffixes u all have pi_b(u) < b_{|u|}, the value n has b_k <= n < b_{k+1}, and for each i the suffix w_i ... w_0 has the value w_i b_i + pi_b(w_{i-1} ... w_0) with the last term below b_i, so w_i and that term are the quotient and the remainder of the division algorithm of the source (section 1, p. 2: "let k >= 0 be such that b_k <= n < b_{k+1}. Using the division algorithm we write n = q_k b_k + r_k, where 0 <= r_k < b_k"); the interval (1, 2): the root beta of 1 = sum t_j beta^(-j) is below 2 for a binary word, and 2 itself has the expansion 2. By program, with integers: for the 29,099 elements of S_F other than 0 below 2^17 the word of the division algorithm for the index n is the binary word of the n-th element (the reviewer's `docs/review-d/proof_wording_2_fable_checks.py`, part 4); the same below 2^18, Lemma 4 (c) for the 69 words d with m <= 8 and all words of at most 10 letters, and the interval (1, 2) for the 255 words with m <= 9 (the helper's `docs/review-d/self_generating_numeration_based_fable_change.py`). The source was opened by the helper (pp. 2 to 5, 10, 11, 14); its definition of greedy on p. 4 is quoted rightly, and read word for word it would never hold, as the new sentence says. One small gap, which does not touch the statement. In Corollary 1, "This is the same word: if every suffix u ...": two reasons are used and not written. The word starts with 1, and so b_k <= n < b_{k+1}, which makes its k the k of the source (for the word 01, which also has the property of the suffixes, the claim is false); and every n >= 1 has such a word, by Lemma 4 (b) and (c). Not read: Parry 1960 and Bertrand-Mathis 1989 for the general statement behind "(1, 2)"; nothing in the proof uses it.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, without a helper. The author is account A on another model. The reviewer re-derived every lemma, the theorem, both corollaries and the example by hand, read the whole source (15 pages), wrote a program that takes nothing from this folder, read `verify.py` line by line and fed it 18 records. This is a review of correctness, not of novelty.

Commit read: 60de8a0dff34968da23c3c15ac694f2b3a3e0f0e, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found in Lemmas 1 to 5, the Theorem, Corollaries 1 and 2 or the example. The points below are wording.

| Statement | By hand | By the reviewer's program, whole numbers and words, all 224 Parry words d with at most 10 letters and all binary words of at most 12 letters |
| --- | --- | --- |
| Setting: U increases; the maps and the base for 11011 | yes: c_2 = 1, c_4 = 3, c_5 = 11; U = 1, 2, 4, 7, 13, 23 | the maps and the base, compared with those of the conjecture |
| Lemma 1, with the case k >= m: k = m cannot occur because d*_(m+1) = 1, and for k > m the word ends with d*_(1..k-m) 1 where d*_(k-m+1) = 0 | each step | a word is outside L_d (from the condition on suffixes) exactly when it has a factor in Phi(d); the minimal forbidden words, found from their definition, are the minimal words of Phi(d); zeros at either end; factors |
| Lemma 2 (i), existence and that the first block is forced | each step | every word has one factorization if it is in L_d and none otherwise |
| Lemma 2 (ii), with the case of equality: t_s ... t_(j-1) = t_1 ... t_(j-s) forces t_(j-s+1) = 1, or else t_s ... t_j is larger than t_1 ... t_(j-s+1), against the Parry condition | each step | as above (products are in L_d) |
| Lemma 2 (iii) | yes | the last factor of a word that ends with 1 |
| Lemma 3 | yes | the number of words of each length is U_i |
| Lemma 4 (a): increasing; the largest word is d*_(1..i) and its value is U_i - 1, for i <= m - 1 from the definition of U and for i >= m by induction with t_m = 1 | each step | the values of the words of length i in lexicographic order are 0, ..., U_i - 1; the largest word is d*_(1..i) |
| Lemma 4 (b) | yes | G in radix order has the values 0, 1, 2, ... |
| Lemma 4 (c) | each step, for words without leading zeros (item 1 below) | the U-greedy words without leading zeros are G; for every n < U_12 the radix-largest of all words with value n is the word of G; the division algorithm of Section 1 of the source gives the same word |
| Lemma 5: the word of 2^j x + c_j is w beta_j; the images of 0 are the words of P reversed; a later map adds a reversed block | each step | S_F from the maps, below 2^12, is the set of reverses of the words of L_d that end with 1 |
| Theorem, (b) <=> (c): reversal carries minimal forbidden words to minimal forbidden words; the words of Phi(d) have different lengths | each step | (b), tested on all words of at most 12 letters, agrees with (c) for every d |
| Theorem, (b) => (a) and greediness | each step | when (c) holds: N(w) = pi_U(w) for all elements below 2^16, the words of S_F are G, greedy for n < U_12 |
| Theorem, (a) => (b): b_i = N(1 0^i) is the number of elements with at most i letters, which is the number of words of length i in rev(L_d), so U_i; every suffix of an element, without its leading zeros, is an element with at most k letters, so its value is below U_k; S is inside G and both have U_l - U_(l-1) words of length l | each step | N(1 0^i) = U_i for i < 16 for every d; when (c) fails, N(w) = pi_b(w) fails for some element below 2^16, for each of the 193 such d |
| Corollary 1 | the Parry condition (10110, 01100, 11000, 10000), Phi(d) = {111, 11011} | based and greedy below 2^18; the elements are the words without 111 and 11011 |
| Corollary 2, with k = 2, where d = 1^(n+1) and Phi(d) = {d} | each step: f_i by induction; the Parry condition; a word t_1 ... t_k' 1 with k' >= k ends with 1 0^z 1, z <= k - 3 | k = 2, ..., 6 and n = 1, ..., 4: the maps, the Parry condition, the minimal words, based and greedy below 2^16 |
| The example 1101 | yes | not based |

Of the 224 words d, 31 give a based system; they are listed by the program.

Errors and gaps. None of them changes a statement.

1. The definition of greedy, in the first paragraph of PROOF.md and in STATEMENT.md ("the largest, in radix order, of all binary words v with pi_b(v) = pi_b(w)"), and Lemma 4 (c) ("among all binary words v with pi_U(v) = pi_U(w)"): read word for word this never holds, because 0w has the value of w and is longer. The proof of Lemma 4 (c) takes v "without leading zeros", and `verify.py` lists numbers, so words without leading zeros; that is the reading under which everything is proved. The source has the same slip: its definition takes v in Sigma_2^* - {0}, and then says "the S-representation of n is the largest possible representation".
2. Corollary 1, "the binary expansions of its elements are exactly the greedy representations of N with respect to b": in the source a greedy representation is the output of the division algorithm of its Section 1. PROOF.md shows that the words are the U-greedy words, and does not say that these are the outputs of that algorithm. They are: the remainder left after the digit of weight b_i is below b_i, which is the condition on suffixes, and the digits are 0 or 1 because U_(i+1) <= 2 U_i. The reviewer's program confirms it for n < U_12.
3. Setting: "(These d are the expansions d_beta(1) of the simple Parry numbers beta in (1, 2] ...)". For beta = 2 the expansion of 1 is the one letter 2, so the interval is (1, 2). The sentence is not used.
4. STATEMENT.md says "Definitions as in the source" and takes the empty word for 0. The source takes the word 0 ("We define the greedy representation of 0 to be 0, although most authors define it to be the empty word"). Nothing depends on it. The quotation "Theorem 2 does not guarantee that the numeration systems are greedy." ends in the source with "with respect to their bases."
`verify.py`: read line by line. It builds S_F below 2^bits from the recorded maps, checks N(w) = pi_b(w) for every element, compares each of the first b_brute elements with the largest number among those below 2^brute with the same value (every representation of n < b_brute has at most `brute` digits), and compares the elements with the words that avoid the recorded forbidden words. Sound. It accepts a true record of another system, with that system in the CLAIM line; the test of the record in `test_problem.py` and the claim bound to `bits` hold it to the conjecture.

The source was read whole by the reviewer, in the copy at the address in STATEMENT.md: the definitions of S_F, the radix order, N, pi_B, based and greedy (p. 4), Theorem 2 (p. 10) and the three passages of Section 5 (p. 14) are as STATEMENT.md gives them, apart from item 4. Example 3 of the source (2x, 8x + 1, 32x + 5 with base 1, 2, 3, 5, 8 and b_n = b_(n-1) + b_(n-3) + b_(n-5)) agrees with U for d = 10101. Not opened: Bertrand-Mathis; Charlier, Cisternino and Stipulanti. Neither is used.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program | `uv run python docs/review-d/self_generating_numeration_based_fable_check.py 10` | 5,630,795 checks, 0 failures, 29 s |
| Its wrong variants: U without the 1 that is added for n <= m - 1; Lemma 5 without the reversal; "d is a palindrome" in place of (c); "all words of Phi(d) are palindromes" in place of (c) | part of the same run | they fail for 224, 193, 15 and 8 words d, as they should |
| `verify.py` on 16 wrong records of the reviewer: b_3 = 8; the lags 1, 2, 3; 16x + 5 for 16x + 3; a map 8x + 3 added; one forbidden word left out; 1111 for 111; one element too many; a float; a truth value; a lag beyond the first values; a cut file; a key twice; the maps and base of 1101, which is not based; brute = 0; texts for numbers; bits = 12 with the count for bits = 20 | `uv run python problems/self_generating_numeration_based/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy, and on a true record for {2x, 4x + 1} with base 1, 2, b_n = b_(n-1) + b_(n-2) | the same | exit 0 each |

Only read: `check_lemmas.py`, `search.py`, `test_problem.py`. Not checked: the statements for words d of more than 10 letters and binary words of more than 12 letters rest on the hand derivation; "based" is a statement about all elements, and when (c) holds the program confirms it only below 2^16.

## Dead ends

- None in the proof. The search task first proved the conjecture through an 8-state minimal automaton of S_F (scripts/dfa.py of the search task), which is the beta-shift automaton of 11011; the written proof replaced it by the general lemmas.
